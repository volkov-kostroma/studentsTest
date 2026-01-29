"""
Сервис для работы с периодами.
"""

from typing import List, Optional
from sqlalchemy.orm import Session

from app.repositories.period_repository import PeriodRepository
from app.models.academic_period import AcademicPeriod
from app.schemas.academic_period import PeriodResponse, PeriodListResponse


class PeriodService:
    """Сервис для работы с академическими периодами."""
    
    def __init__(self, db: Session):
        """
        Инициализация сервиса.
        
        Args:
            db: Сессия базы данных
        """
        self.db = db
        self.period_repo = PeriodRepository(db)
    
    def get_all(self, from_year: Optional[int] = None, to_year: Optional[int] = None) -> PeriodListResponse:
        """
        Получить список периодов.
        
        Args:
            from_year: Фильтр по начальному году (опционально)
            to_year: Фильтр по конечному году (опционально)
            
        Returns:
            Список периодов
        """
        # Если есть фильтры - используем их
        if from_year is not None and to_year is not None:
            periods = self.period_repo.get_by_year_range(from_year, to_year)
        else:
            periods = self.period_repo.get_all()
        
        # Преобразуем в схему ответа
        items = []
        for period in periods:
            item = self._period_to_response(period)
            items.append(item)
        
        return PeriodListResponse(
            items=items,
            total=len(items)
        )
    
    def get_by_year_name(self, year_name: str) -> Optional[PeriodResponse]:
        """
        Получить период по названию.
        
        Args:
            year_name: Название периода
            
        Returns:
            Период или None
        """
        period = self.period_repo.get_by_year_name(year_name)
        
        if period is None:
            return None
        
        return self._period_to_response(period)
    
    def create(self, start_year: int, end_year: int) -> PeriodResponse:
        """
        Создать период.
        
        Args:
            start_year: Год начала
            end_year: Год окончания
            
        Returns:
            Созданный период
        """
        period = self.period_repo.create(start_year, end_year)
        return self._period_to_response(period)
    
    def delete(self, year_name: str) -> bool:
        """
        Удалить период.
        
        Args:
            year_name: Название периода
            
        Returns:
            True если удалён, False если не найден
        """
        return self.period_repo.delete_by_year_name(year_name)
    
    def _period_to_response(self, period: AcademicPeriod) -> PeriodResponse:
        """
        Преобразовать модель периода в схему ответа.
        
        Args:
            period: Модель периода
            
        Returns:
            Схема ответа
        """
        return PeriodResponse(
            id=period.id,
            start_year=period.start_year,
            end_year=period.end_year,
            year_name=period.year_name,
            created_at=period.created_at,
            updated_at=period.updated_at
        )
