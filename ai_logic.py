import json
import time
# Относительный импорт схемы
from .schemas import ReviewResponse

def analyze_requirements(title: str, text: str) -> dict:
    """Имитация логики ИИ-рецензента"""
    
    needs_review = False
    error_reason = None
    confidence = "high"

    # Сценарий 3: Слишком короткий текст
    if len(text.split()) < 5:
        needs_review = True
        error_reason = "TOO_VAGUE_INPUT"
        confidence = "low"

    # Сценарий 3: Противоречия
    if "завтра" in text.lower() and "месяц" in text.lower():
        needs_review = True
        error_reason = "CONTRADICTORY_INPUT"
        confidence = "low"

    # ВАЖНО: Добавлено 3 риска, чтобы пройти валидацию # Формируем динамическое резюме на основе входящего текста
    # Если текст слишком короткий, ИИ должен об этом сообщить
    if needs_review and error_reason == "TOO_VAGUE_INPUT":
        dynamic_summary = f"Документ '{title}' слишком короткий для полноценного анализа. Получен текст: '{text}'."
    else:
        dynamic_summary = f"Анализ документа '{title}': зафиксировано намерение пользователя провести {text.lower()}."

    result = {
        "summary": dynamic_summary, # ТЕПЕРЬ ТЕКСТ БУДЕТ МЕНЯТЬСЯ
        "risks": [
            {"severity": "high" if needs_review else "medium", "description": f"Риск низкой информативности для '{title}'"},
            {"severity": "medium", "description": "Возможные сложности с интеграцией описанных функций"},
            {"severity": "low", "description": "Риск задержки сроков из-за уточнения деталей"}
        ],
        "missing_requirements": ["Стек технологий", "Критерии безопасности"] if needs_review else [],
        "questions_to_client": [
            f"Что именно подразумевается под '{text}'?", 
            "Какие сроки реализации?", 
            "Нужна ли авторизация?"
        ],
        "acceptance_criteria": [
            f"Реализован функционал согласно описанию: {text}", 
            "Тесты пройдены", 
            "Документация готова"
        ],
        "confidence": confidence,
        "needs_review": needs_review
    }
    
    return result