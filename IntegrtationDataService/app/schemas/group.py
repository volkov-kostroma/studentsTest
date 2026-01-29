"""
Pydantic схемы для учебных групп.
"""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel


class GroupCreate(BaseModel):
    """Схема для создания группы."""
    
    external_id: int
    name: str
    kurs: Optional[int] = None
    facul: Optional[str] = None
    faculty_id: Optional[int] = None
    
    class Config:
        from_attributes = True


class GroupUpdate(BaseModel):
    """Схема для обновления группы."""
    
    name: Optional[str] = None
    kurs: Optional[int] = None
    facul: Optional[str] = None
    faculty_id: Optional[int] = None
    
    class Config:
        from_attributes = True


class GroupResponse(BaseModel):
    """Схема ответа с данными группы."""
    
    id: int
    year_name: str
    external_id: int
    name: str
    kurs: Optional[int] = None
    facul: Optional[str] = None
    faculty_id: Optional[int] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class GroupSearchParams(BaseModel):
    """Параметры поиска групп."""
    
    from_year: int
    to_year: int
    name_fragment: Optional[str] = None
    kurs: Optional[int] = None
    facul: Optional[str] = None
    limit: int = 50
    offset: int = 0
    sort: str = "name"
    order: str = "asc"


class PageInfo(BaseModel):
    """Информация о странице."""
    
    limit: int
    offset: int
    total: int


class GroupSearchResponse(BaseModel):
    """Схема ответа поиска групп."""
    
    items: List[GroupResponse]
    page: PageInfo
