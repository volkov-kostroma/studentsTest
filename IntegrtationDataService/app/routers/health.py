"""
Эндпоинты проверки здоровья сервиса.
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.database import get_db


router = APIRouter(tags=["Health"])


@router.get("/health")
def health_check():
    """
    Проверка работоспособности сервиса (liveness).
    Возвращает 200 если сервис запущен.
    """
    return {"status": "ok"}


@router.get("/ready")
def readiness_check(db: Session = Depends(get_db)):
    """
    Проверка готовности сервиса (readiness).
    Проверяет подключение к базе данных.
    """
    try:
        # Пробуем выполнить простой запрос к БД
        db.execute(text("SELECT 1"))
        return {"status": "ready", "database": "connected"}
    except Exception as e:
        return {"status": "not_ready", "database": "disconnected", "error": str(e)}
