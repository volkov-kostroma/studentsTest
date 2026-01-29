"""
Эндпоинты для работы с периодами.
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.period_service import PeriodService
from app.schemas.academic_period import PeriodCreate, PeriodResponse, PeriodListResponse


router = APIRouter(prefix="/api/v1", tags=["Periods"])


@router.get("/periods", response_model=PeriodListResponse)
def get_periods(
    from_year: Optional[int] = Query(None, description="Фильтр по начальному году"),
    to_year: Optional[int] = Query(None, description="Фильтр по конечному году"),
    db: Session = Depends(get_db)
):
    """
    Получить список периодов.
    
    Опциональные фильтры:
    - from_year: Фильтр по начальному году (start_year)
    - to_year: Фильтр по конечному году (start_year)
    """
    period_service = PeriodService(db)
    result = period_service.get_all(from_year, to_year)
    return result


@router.get("/periods/{year_name}", response_model=PeriodResponse)
def get_period(
    year_name: str,
    db: Session = Depends(get_db)
):
    """
    Получить период по названию.
    
    Параметры:
    - year_name: Название периода в формате "YYYY-YYYY" (например, "2025-2026")
    """
    period_service = PeriodService(db)
    result = period_service.get_by_year_name(year_name)
    
    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Период не найден"
        )
    
    return result


@router.post("/periods", response_model=PeriodResponse)
def create_period(
    period_data: PeriodCreate,
    db: Session = Depends(get_db)
):
    """
    Создать новый период вручную.
    
    Тело запроса:
    - start_year: Год начала периода
    - end_year: Год окончания периода
    
    Примечание: обычно периоды создаются автоматически при синхронизации.
    """
    # Валидация
    if period_data.end_year <= period_data.start_year:
        raise HTTPException(
            status_code=400,
            detail="end_year должен быть больше start_year"
        )
    
    period_service = PeriodService(db)
    
    # Проверяем, не существует ли уже такой период
    year_name = f"{period_data.start_year}-{period_data.end_year}"
    existing = period_service.get_by_year_name(year_name)
    
    if existing is not None:
        raise HTTPException(
            status_code=409,
            detail="Период с таким названием уже существует"
        )
    
    result = period_service.create(period_data.start_year, period_data.end_year)
    return result


@router.delete("/periods/{year_name}")
def delete_period(
    year_name: str,
    db: Session = Depends(get_db)
):
    """
    Удалить период и все связанные группы.
    
    Внимание: это действие удалит все группы, принадлежащие этому периоду!
    """
    period_service = PeriodService(db)
    deleted = period_service.delete(year_name)
    
    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Период не найден"
        )
    
    return {"status": "deleted", "year_name": year_name}
