"""
Сервис для работы с группами.
"""

from typing import List, Optional, Tuple
from sqlalchemy.orm import Session

from app.repositories.period_repository import PeriodRepository
from app.repositories.group_repository import GroupRepository
from app.models.group import Group
from app.schemas.group import GroupResponse, GroupSearchParams, GroupSearchResponse, PageInfo


class GroupService:
    """Сервис для работы с учебными группами."""
    
    def __init__(self, db: Session):
        """
        Инициализация сервиса.
        
        Args:
            db: Сессия базы данных
        """
        self.db = db
        self.period_repo = PeriodRepository(db)
        self.group_repo = GroupRepository(db)
    
    def search(self, params: GroupSearchParams) -> GroupSearchResponse:
        """
        Поиск групп по параметрам.
        
        Args:
            params: Параметры поиска
            
        Returns:
            Результат поиска с пагинацией
        """
        # Получаем периоды в диапазоне
        periods = self.period_repo.get_by_year_range(
            params.from_year,
            params.to_year
        )
        
        # Если периодов нет, возвращаем пустой результат
        if len(periods) == 0:
            return GroupSearchResponse(
                items=[],
                page=PageInfo(
                    limit=params.limit,
                    offset=params.offset,
                    total=0
                )
            )
        
        # Получаем ID периодов
        period_ids = []
        for period in periods:
            period_ids.append(period.id)
        
        # Выполняем поиск
        groups, total = self.group_repo.search(
            period_ids=period_ids,
            name_fragment=params.name_fragment,
            kurs=params.kurs,
            facul=params.facul,
            limit=params.limit,
            offset=params.offset,
            sort=params.sort,
            order=params.order
        )
        
        # Преобразуем в схему ответа
        items = []
        for group in groups:
            item = self._group_to_response(group)
            items.append(item)
        
        return GroupSearchResponse(
            items=items,
            page=PageInfo(
                limit=params.limit,
                offset=params.offset,
                total=total
            )
        )
    
    def get_by_period(self, year_name: str) -> List[GroupResponse]:
        """
        Получить все группы периода.
        
        Args:
            year_name: Название периода
            
        Returns:
            Список групп
        """
        # Находим период
        period = self.period_repo.get_by_year_name(year_name)
        
        if period is None:
            return []
        
        # Получаем группы
        groups = self.group_repo.get_by_period(period.id)
        
        # Преобразуем в схему ответа
        items = []
        for group in groups:
            item = self._group_to_response(group)
            items.append(item)
        
        return items
    
    def get_one(self, year_name: str, external_id: int) -> Optional[GroupResponse]:
        """
        Получить одну группу.
        
        Args:
            year_name: Название периода
            external_id: Внешний ID группы
            
        Returns:
            Группа или None
        """
        # Находим период
        period = self.period_repo.get_by_year_name(year_name)
        
        if period is None:
            return None
        
        # Получаем группу
        group = self.group_repo.get_by_external_id(period.id, external_id)
        
        if group is None:
            return None
        
        return self._group_to_response(group)
    
    def create(
        self,
        year_name: str,
        external_id: int,
        name: str,
        kurs: Optional[int] = None,
        facul: Optional[str] = None,
        faculty_id: Optional[int] = None
    ) -> Optional[GroupResponse]:
        """
        Создать группу.
        
        Args:
            year_name: Название периода
            external_id: Внешний ID
            name: Название
            kurs: Курс
            facul: Факультет
            faculty_id: ID факультета
            
        Returns:
            Созданная группа или None если период не найден
        """
        # Находим период
        period = self.period_repo.get_by_year_name(year_name)
        
        if period is None:
            return None
        
        # Создаём группу
        group = self.group_repo.create(
            period_id=period.id,
            external_id=external_id,
            name=name,
            kurs=kurs,
            facul=facul,
            faculty_id=faculty_id
        )
        
        return self._group_to_response(group)
    
    def update(
        self,
        year_name: str,
        external_id: int,
        name: Optional[str] = None,
        kurs: Optional[int] = None,
        facul: Optional[str] = None,
        faculty_id: Optional[int] = None
    ) -> Optional[GroupResponse]:
        """
        Обновить группу.
        
        Args:
            year_name: Название периода
            external_id: Внешний ID
            name: Новое название
            kurs: Новый курс
            facul: Новый факультет
            faculty_id: Новый ID факультета
            
        Returns:
            Обновлённая группа или None если не найдена
        """
        # Находим период
        period = self.period_repo.get_by_year_name(year_name)
        
        if period is None:
            return None
        
        # Находим группу
        group = self.group_repo.get_by_external_id(period.id, external_id)
        
        if group is None:
            return None
        
        # Обновляем
        updated_group = self.group_repo.update(
            group=group,
            name=name,
            kurs=kurs,
            facul=facul,
            faculty_id=faculty_id
        )
        
        return self._group_to_response(updated_group)
    
    def delete(self, year_name: str, external_id: int) -> bool:
        """
        Удалить группу.
        
        Args:
            year_name: Название периода
            external_id: Внешний ID
            
        Returns:
            True если удалена, False если не найдена
        """
        # Находим период
        period = self.period_repo.get_by_year_name(year_name)
        
        if period is None:
            return False
        
        # Удаляем группу
        return self.group_repo.delete_by_external_id(period.id, external_id)
    
    def _group_to_response(self, group: Group) -> GroupResponse:
        """
        Преобразовать модель группы в схему ответа.
        
        Args:
            group: Модель группы
            
        Returns:
            Схема ответа
        """
        return GroupResponse(
            id=group.id,
            year_name=group.period.year_name,
            external_id=group.external_id,
            name=group.name,
            kurs=group.kurs,
            facul=group.facul,
            faculty_id=group.faculty_id,
            created_at=group.created_at,
            updated_at=group.updated_at
        )
