"""
Эндпоинты для работы с группами.
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.group_service import GroupService
from app.schemas.group import (
    GroupCreate,
    GroupUpdate,
    GroupResponse,
    GroupSearchParams,
    GroupSearchResponse,
)


router = APIRouter(prefix="/api/v1", tags=["Groups"])


@router.get("/groups/search", response_model=GroupSearchResponse)
def search_groups(
    from_year: int = Query(..., description="Начальный год периода"),
    to_year: int = Query(..., description="Конечный год периода"),
    name_fragment: Optional[str] = Query(None, description="Фрагмент названия группы"),
    kurs: Optional[int] = Query(None, description="Фильтр по курсу"),
    facul: Optional[str] = Query(None, description="Фильтр по факультету"),
    limit: int = Query(50, ge=1, le=500, description="Максимум записей"),
    offset: int = Query(0, ge=0, description="Смещение"),
    sort: str = Query("name", description="Поле сортировки"),
    order: str = Query("asc", description="Направление: asc или desc"),
    db: Session = Depends(get_db)
):
    """
    Поиск групп с фильтрацией и пагинацией.
    
    Обязательные параметры:
    - from_year: Начальный год (start_year периода)
    - to_year: Конечный год (start_year периода)
    
    Фильтры:
    - name_fragment: Поиск по фрагменту названия (без учёта регистра)
    - kurs: Точное совпадение по курсу
    - facul: Точное совпадение по факультету
    """
    # Валидация
    if from_year > to_year:
        raise HTTPException(
            status_code=400,
            detail="from_year должен быть меньше или равен to_year"
        )
    
    # Формируем параметры поиска
    params = GroupSearchParams(
        from_year=from_year,
        to_year=to_year,
        name_fragment=name_fragment,
        kurs=kurs,
        facul=facul,
        limit=limit,
        offset=offset,
        sort=sort,
        order=order
    )
    
    # Выполняем поиск
    group_service = GroupService(db)
    result = group_service.search(params)
    
    return result


@router.get("/periods/{year_name}/groups", response_model=list)
def get_period_groups(
    year_name: str,
    name_fragment: Optional[str] = Query(None, description="Фрагмент названия"),
    kurs: Optional[int] = Query(None, description="Фильтр по курсу"),
    facul: Optional[str] = Query(None, description="Фильтр по факультету"),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    """
    Получить группы периода с фильтрацией.
    """
    # Разбираем year_name для получения from_year и to_year
    try:
        parts = year_name.split("-")
        start_year = int(parts[0])
    except (ValueError, IndexError):
        raise HTTPException(
            status_code=400,
            detail="Неверный формат year_name. Ожидается YYYY-YYYY"
        )
    
    params = GroupSearchParams(
        from_year=start_year,
        to_year=start_year,
        name_fragment=name_fragment,
        kurs=kurs,
        facul=facul,
        limit=limit,
        offset=offset,
        sort="name",
        order="asc"
    )
    
    group_service = GroupService(db)
    result = group_service.search(params)
    
    return result.items


@router.get("/periods/{year_name}/groups/{external_id}", response_model=GroupResponse)
def get_group(
    year_name: str,
    external_id: int,
    db: Session = Depends(get_db)
):
    """
    Получить одну группу по external_id.
    """
    group_service = GroupService(db)
    result = group_service.get_one(year_name, external_id)
    
    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Группа не найдена"
        )
    
    return result


@router.post("/periods/{year_name}/groups", response_model=GroupResponse)
def create_group(
    year_name: str,
    group_data: GroupCreate,
    db: Session = Depends(get_db)
):
    """
    Создать новую группу в периоде.
    """
    group_service = GroupService(db)
    
    # Проверяем, не существует ли уже такая группа
    existing = group_service.get_one(year_name, group_data.external_id)
    if existing is not None:
        raise HTTPException(
            status_code=409,
            detail="Группа с таким external_id уже существует в периоде"
        )
    
    result = group_service.create(
        year_name=year_name,
        external_id=group_data.external_id,
        name=group_data.name,
        kurs=group_data.kurs,
        facul=group_data.facul,
        faculty_id=group_data.faculty_id
    )
    
    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Период не найден"
        )
    
    return result


@router.put("/periods/{year_name}/groups/{external_id}", response_model=GroupResponse)
def update_group(
    year_name: str,
    external_id: int,
    group_data: GroupUpdate,
    db: Session = Depends(get_db)
):
    """
    Обновить группу.
    """
    group_service = GroupService(db)
    
    result = group_service.update(
        year_name=year_name,
        external_id=external_id,
        name=group_data.name,
        kurs=group_data.kurs,
        facul=group_data.facul,
        faculty_id=group_data.faculty_id
    )
    
    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Группа или период не найдены"
        )
    
    return result


@router.delete("/periods/{year_name}/groups/{external_id}")
def delete_group(
    year_name: str,
    external_id: int,
    db: Session = Depends(get_db)
):
    """
    Удалить группу.
    """
    group_service = GroupService(db)
    deleted = group_service.delete(year_name, external_id)
    
    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Группа или период не найдены"
        )
    
    return {"status": "deleted"}
