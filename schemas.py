from pydantic import BaseModel, Field
from typing import List, Optional

# --- Входящие данные (Точка 1) ---

class DocumentCreate(BaseModel):
    """Схема для создания документа через POST /documents"""
    title: str = Field(..., min_length=1, description="Заголовок документа")
    text: str = Field(..., min_length=1, max_length=30000, description="Текст ТЗ")

# --- Структура ИИ-рецензии (Требование №4) ---

class RiskItem(BaseModel):
    """Элемент списка рисков"""
    severity: str = Field(..., pattern="^(low|medium|high)$")
    description: str

class ReviewJSON(BaseModel):
    """Строгая схема ответа ИИ"""
    summary: str = Field(..., description="Краткое резюме документа (2-6 предложений)")
    risks: List[RiskItem] = Field(..., min_items=3, description="Список рисков")
    missing_requirements: List[str] = Field(..., description="Чего не хватает для разработки")
    questions_to_client: List[str] = Field(..., description="Вопросы к заказчику")
    acceptance_criteria: List[str] = Field(..., description="Критерии 'готово'")
    confidence: str = Field(..., pattern="^(low|medium|high)$")
    needs_review: bool = Field(..., description="Флаг ручной проверки")

# --- Исходящие данные для Витрины (Точка 2) ---

class ReviewResponse(BaseModel):
    """Схема ответа для фронтенда из таблицы reviews"""
    id: int
    document_id: int
    review_json: str  # В БД хранится как текст, на фронте парсится
    needs_review: bool
    error: Optional[str] = None
    created_at: str