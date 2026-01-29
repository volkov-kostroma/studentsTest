"""
Репозиторий для работы с академическими периодами.
"""

from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_

from app.models.academic_period import AcademicPeriod


class PeriodRepository:
    """Класс для работы с таблицей academic_periods."""
    
    def __init__(self, db: Session):
        """
        Инициализация репозитория.
        
        Args:
            db: Сессия базы данных
        """
        self.db = db
    
    def get_by_id(self, period_id: int) -> Optional[AcademicPeriod]:
        """
        Получить период по ID.
        
        Args:
            period_id: ID периода
            
        Returns:
            Период или None
        """
        result = self.db.query(AcademicPeriod).filter(
            AcademicPeriod.id == period_id
        ).first()
        return result
    
    def get_by_year_name(self, year_name: str) -> Optional[AcademicPeriod]:
        """
        Получить период по названию (например, "2025-2026").
        
        Args:
            year_name: Название периода
            
        Returns:
            Период или None
        """
        result = self.db.query(AcademicPeriod).filter(
            AcademicPeriod.year_name == year_name
        ).first()
        return result
    
    def get_all(self) -> List[AcademicPeriod]:
        """
        Получить все периоды.
        
        Returns:
            Список периодов
        """
        result = self.db.query(AcademicPeriod).order_by(
            AcademicPeriod.start_year.desc()
        ).all()
        return result
    
    def get_by_year_range(self, from_year: int, to_year: int) -> List[AcademicPeriod]:
        """
        Получить периоды в диапазоне годов.
        
        Args:
            from_year: Начальный год (start_year)
            to_year: Конечный год (start_year)
            
        Returns:
            Список периодов
        """
        result = self.db.query(AcademicPeriod).filter(
            and_(
                AcademicPeriod.start_year >= from_year,
                AcademicPeriod.start_year <= to_year
            )
        ).order_by(AcademicPeriod.start_year).all()
        return result
    
    def create(self, start_year: int, end_year: int) -> AcademicPeriod:
        """
        Создать новый период.
        
        Args:
            start_year: Год начала
            end_year: Год окончания
            
        Returns:
            Созданный период
        """
        year_name = f"{start_year}-{end_year}"
        
        period = AcademicPeriod(
            start_year=start_year,
            end_year=end_year,
            year_name=year_name
        )
        
        self.db.add(period)
        self.db.commit()
        self.db.refresh(period)
        
        return period
    
    def get_or_create(self, start_year: int, end_year: int) -> AcademicPeriod:
        """
        Получить существующий период или создать новый.
        
        Args:
            start_year: Год начала
            end_year: Год окончания
            
        Returns:
            Период
        """
        year_name = f"{start_year}-{end_year}"
        
        # Пробуем найти существующий
        period = self.get_by_year_name(year_name)
        
        if period is not None:
            return period
        
        # Создаём новый
        return self.create(start_year, end_year)
    
    def delete(self, period_id: int) -> bool:
        """
        Удалить период по ID.
        
        Args:
            period_id: ID периода
            
        Returns:
            True если удалён, False если не найден
        """
        period = self.get_by_id(period_id)
        
        if period is None:
            return False
        
        self.db.delete(period)
        self.db.commit()
        
        return True
    
    def delete_by_year_name(self, year_name: str) -> bool:
        """
        Удалить период по названию.
        
        Args:
            year_name: Название периода
            
        Returns:
            True если удалён, False если не найден
        """
        period = self.get_by_year_name(year_name)
        
        if period is None:
            return False
        
        self.db.delete(period)
        self.db.commit()
        
        return True
