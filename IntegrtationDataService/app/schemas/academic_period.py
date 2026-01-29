"""
Pydantic схемы для академических периодов.
"""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel


class PeriodCreate(BaseModel):
    """Схема для создания периода."""
    
    start_year: int
    end_year: int
    
    class Config:
        # Разрешаем создание из ORM объектов
        from_attributes = True


class PeriodResponse(BaseModel):
    """Схема ответа с данными периода."""
    
    id: int
    start_year: int
    end_year: int
    year_name: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class PeriodListResponse(BaseModel):
    """Схема ответа со списком периодов."""
    
    items: List[PeriodResponse]
    total: int
