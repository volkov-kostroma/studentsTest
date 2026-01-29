"""
Pydantic схемы для синхронизации.
"""

from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel


class SyncRequest(BaseModel):
    """Схема запроса на синхронизацию."""
    
    from_year: int
    to_year: int


class SyncResultItem(BaseModel):
    """Результат синхронизации одного периода."""
    
    year_name: str
    status: str  # 'success' или 'failed'
    items_received: int
    started_at: datetime
    finished_at: datetime
    error: Optional[str] = None


class SyncResponse(BaseModel):
    """Схема ответа на запрос синхронизации."""
    
    results: List[SyncResultItem]
