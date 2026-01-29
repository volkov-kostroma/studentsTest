"""
Эндпоинты синхронизации данных.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.sync_service import SyncService
from app.schemas.sync import SyncRequest, SyncResponse


router = APIRouter(prefix="/api/v1", tags=["Sync"])


@router.post("/sync", response_model=SyncResponse)
def sync_data(request: SyncRequest, db: Session = Depends(get_db)):
    """
    Синхронизация данных из внешнего API.
    
    Параметры:
    - from_year: Начальный год (start_year периода)
    - to_year: Конечный год (start_year периода)
    
    Для каждого года в диапазоне будет синхронизирован период:
    - from_year -> синхронизация периода "from_year-(from_year+1)"
    - to_year -> синхронизация периода "to_year-(to_year+1)"
    """
    # Валидация параметров
    if request.from_year > request.to_year:
        raise HTTPException(
            status_code=400,
            detail="from_year должен быть меньше или равен to_year"
        )
    
    if request.from_year < 2000 or request.to_year > 2100:
        raise HTTPException(
            status_code=400,
            detail="Год должен быть в диапазоне 2000-2100"
        )
    
    # Выполняем синхронизацию
    sync_service = SyncService(db)
    results = sync_service.sync_year_range(request.from_year, request.to_year)
    
    return SyncResponse(results=results)
