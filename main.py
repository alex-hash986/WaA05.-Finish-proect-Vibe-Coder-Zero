import time
import json
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from typing import List

# Импорты из ваших локальных файлов
try:
    from .database import init_db, log_audit, get_connection
    from .ai_logic import analyze_requirements
    from .schemas import DocumentCreate, ReviewResponse
except ImportError:
    from database import init_db, log_audit, get_connection
    from ai_logic import analyze_requirements
    from schemas import DocumentCreate, ReviewResponse

app = FastAPI(title="ИИ-рецензент документов")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup_event():
    init_db()

@app.get("/")
async def read_index():
    return FileResponse("index.html")

# ТОЧКА 1: СОЗДАНИЕ И АНАЛИЗ
@app.post("/documents", response_model=dict)
async def create_and_review(data: DocumentCreate):
    start_time = time.time()
    try:
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO documents (title, text) VALUES (?, ?)", (data.title, data.text))
            doc_id = cursor.lastrowid
            
            # Вызов логики из ai_logic.py (передаем 2 аргумента)
            review_data = analyze_requirements(data.title, data.text)
            
            cursor.execute(
                "INSERT INTO reviews (document_id, review_json, needs_review) VALUES (?, ?, ?)",
                (doc_id, json.dumps(review_data), review_data.get("needs_review", False))
            )
            conn.commit()
            
            duration = int((time.time() - start_time) * 1000)
            log_audit("CREATE_REVIEW", data.title, "SUCCESS", "ok", duration=duration)
            return {"status": "ok", "document_id": doc_id}
    except Exception as e:
        log_audit("CREATE_REVIEW", data.title, str(e), "ERROR")
        raise HTTPException(status_code=500, detail=str(e))

# ТОЧКА 2: СПИСОК (ВИТРИНА)
@app.get("/reviews", response_model=List[ReviewResponse])
async def get_reviews_list():
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, document_id, review_json, needs_review, created_at FROM reviews ORDER BY id DESC")
        return [dict(row) for row in cursor.fetchall()]

# ТОЧКА 3: ДЕТАЛИ (ДЛЯ ОТКРЫТИЯ ОТЧЕТА)
@app.get("/reviews/{review_id}")
async def get_single_review(review_id: int):
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, review_json, needs_review, created_at FROM reviews WHERE id = ?", (review_id,))
        row = cursor.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Не найдено")
        res = dict(row)
        res['review_json'] = json.loads(res['review_json'])
        return res

# ТОЧКА 4: АУДИТ
@app.get("/audit")
async def get_audit_logs():
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT action, status, duration_ms, created_at FROM audit_runs ORDER BY id DESC")
        return [dict(row) for row in cursor.fetchall()]