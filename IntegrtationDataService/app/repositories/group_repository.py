"""
Репозиторий для работы с учебными группами.
"""

from typing import List, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import and_, func

from app.models.group import Group
from app.models.academic_period import AcademicPeriod


class GroupRepository:
    """Класс для работы с таблицей groups."""
    
    def __init__(self, db: Session):
        """
        Инициализация репозитория.
        
        Args:
            db: Сессия базы данных
        """
        self.db = db
    
    def get_by_id(self, group_id: int) -> Optional[Group]:
        """
        Получить группу по ID.
        
        Args:
            group_id: ID группы
            
        Returns:
            Группа или None
        """
        result = self.db.query(Group).filter(
            Group.id == group_id
        ).first()
        return result
    
    def get_by_external_id(self, period_id: int, external_id: int) -> Optional[Group]:
        """
        Получить группу по внешнему ID в рамках периода.
        
        Args:
            period_id: ID периода
            external_id: Внешний ID группы
            
        Returns:
            Группа или None
        """
        result = self.db.query(Group).filter(
            and_(
                Group.period_id == period_id,
                Group.external_id == external_id
            )
        ).first()
        return result
    
    def get_by_period(self, period_id: int) -> List[Group]:
        """
        Получить все группы периода.
        
        Args:
            period_id: ID периода
            
        Returns:
            Список групп
        """
        result = self.db.query(Group).filter(
            Group.period_id == period_id
        ).order_by(Group.name).all()
        return result
    
    def search(
        self,
        period_ids: List[int],
        name_fragment: Optional[str] = None,
        kurs: Optional[int] = None,
        facul: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
        sort: str = "name",
        order: str = "asc"
    ) -> Tuple[List[Group], int]:
        """
        Поиск групп с фильтрацией и пагинацией.
        
        Args:
            period_ids: Список ID периодов
            name_fragment: Фрагмент названия (без учёта регистра)
            kurs: Фильтр по курсу
            facul: Фильтр по факультету
            limit: Максимум записей
            offset: Смещение
            sort: Поле сортировки
            order: Направление сортировки (asc/desc)
            
        Returns:
            Кортеж (список групп, общее количество)
        """
        # Базовый запрос
        query = self.db.query(Group).filter(
            Group.period_id.in_(period_ids)
        )
        
        # Фильтр по фрагменту имени (без учёта регистра)
        if name_fragment is not None:
            search_pattern = f"%{name_fragment}%"
            query = query.filter(
                func.lower(Group.name).like(func.lower(search_pattern))
            )
        
        # Фильтр по курсу
        if kurs is not None:
            query = query.filter(Group.kurs == kurs)
        
        # Фильтр по факультету
        if facul is not None:
            query = query.filter(Group.facul == facul)
        
        # Считаем общее количество
        total = query.count()
        
        # Сортировка
        sort_column = getattr(Group, sort, Group.name)
        if order == "desc":
            sort_column = sort_column.desc()
        else:
            sort_column = sort_column.asc()
        
        query = query.order_by(sort_column)
        
        # Пагинация
        groups = query.offset(offset).limit(limit).all()
        
        return groups, total
    
    def create(
        self,
        period_id: int,
        external_id: int,
        name: str,
        kurs: Optional[int] = None,
        facul: Optional[str] = None,
        faculty_id: Optional[int] = None
    ) -> Group:
        """
        Создать новую группу.
        
        Args:
            period_id: ID периода
            external_id: Внешний ID
            name: Название
            kurs: Курс
            facul: Факультет
            faculty_id: ID факультета
            
        Returns:
            Созданная группа
        """
        group = Group(
            period_id=period_id,
            external_id=external_id,
            name=name,
            kurs=kurs,
            facul=facul,
            faculty_id=faculty_id
        )
        
        self.db.add(group)
        self.db.commit()
        self.db.refresh(group)
        
        return group
    
    def update(
        self,
        group: Group,
        name: Optional[str] = None,
        kurs: Optional[int] = None,
        facul: Optional[str] = None,
        faculty_id: Optional[int] = None
    ) -> Group:
        """
        Обновить группу.
        
        Args:
            group: Группа для обновления
            name: Новое название
            kurs: Новый курс
            facul: Новый факультет
            faculty_id: Новый ID факультета
            
        Returns:
            Обновлённая группа
        """
        if name is not None:
            group.name = name
        if kurs is not None:
            group.kurs = kurs
        if facul is not None:
            group.facul = facul
        if faculty_id is not None:
            group.faculty_id = faculty_id
        
        self.db.commit()
        self.db.refresh(group)
        
        return group
    
    def upsert(
        self,
        period_id: int,
        external_id: int,
        name: str,
        kurs: Optional[int] = None,
        facul: Optional[str] = None,
        faculty_id: Optional[int] = None
    ) -> Group:
        """
        Создать или обновить группу.
        
        Args:
            period_id: ID периода
            external_id: Внешний ID
            name: Название
            kurs: Курс
            facul: Факультет
            faculty_id: ID факультета
            
        Returns:
            Группа
        """
        # Ищем существующую группу
        group = self.get_by_external_id(period_id, external_id)
        
        if group is not None:
            # Обновляем
            group.name = name
            group.kurs = kurs
            group.facul = facul
            group.faculty_id = faculty_id
            self.db.commit()
            self.db.refresh(group)
            return group
        
        # Создаём новую
        return self.create(
            period_id=period_id,
            external_id=external_id,
            name=name,
            kurs=kurs,
            facul=facul,
            faculty_id=faculty_id
        )
    
    def delete(self, group_id: int) -> bool:
        """
        Удалить группу по ID.
        
        Args:
            group_id: ID группы
            
        Returns:
            True если удалена, False если не найдена
        """
        group = self.get_by_id(group_id)
        
        if group is None:
            return False
        
        self.db.delete(group)
        self.db.commit()
        
        return True
    
    def delete_by_external_id(self, period_id: int, external_id: int) -> bool:
        """
        Удалить группу по внешнему ID.
        
        Args:
            period_id: ID периода
            external_id: Внешний ID
            
        Returns:
            True если удалена, False если не найдена
        """
        group = self.get_by_external_id(period_id, external_id)
        
        if group is None:
            return False
        
        self.db.delete(group)
        self.db.commit()
        
        return True
    
    def delete_stale(self, period_id: int, current_external_ids: List[int]) -> int:
        """
        Удалить группы, которых нет в списке актуальных ID.
        Используется при синхронизации для удаления устаревших записей.
        
        Args:
            period_id: ID периода
            current_external_ids: Список актуальных external_id
            
        Returns:
            Количество удалённых записей
        """
        if len(current_external_ids) == 0:
            # Если список пустой, удаляем все группы периода
            deleted_count = self.db.query(Group).filter(
                Group.period_id == period_id
            ).delete()
        else:
            # Удаляем группы, которых нет в списке
            deleted_count = self.db.query(Group).filter(
                and_(
                    Group.period_id == period_id,
                    Group.external_id.notin_(current_external_ids)
                )
            ).delete()
        
        self.db.commit()
        return deleted_count
