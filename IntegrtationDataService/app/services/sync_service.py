"""
Сервис синхронизации данных.
"""

from datetime import datetime
from typing import List
from sqlalchemy.orm import Session

from app.repositories.period_repository import PeriodRepository
from app.repositories.group_repository import GroupRepository
from app.models.sync_run import SyncRun
from app.services.external_api_client import ExternalApiClient
from app.schemas.sync import SyncResultItem


class SyncService:
    """Сервис для синхронизации данных из внешнего API."""
    
    def __init__(self, db: Session):
        """
        Инициализация сервиса.
        
        Args:
            db: Сессия базы данных
        """
        self.db = db
        self.period_repo = PeriodRepository(db)
        self.group_repo = GroupRepository(db)
        self.api_client = ExternalApiClient()
    
    def sync_year_range(self, from_year: int, to_year: int) -> List[SyncResultItem]:
        """
        Синхронизировать данные за диапазон лет.
        
        Args:
            from_year: Начальный год (start_year)
            to_year: Конечный год (start_year)
            
        Returns:
            Список результатов синхронизации по каждому периоду
        """
        results = []
        
        # Проходим по каждому году в диапазоне
        current_year = from_year
        while current_year <= to_year:
            # Формируем название периода
            year_name = f"{current_year}-{current_year + 1}"
            
            # Синхронизируем один период
            result = self.sync_period(current_year, current_year + 1)
            results.append(result)
            
            current_year = current_year + 1
        
        return results
    
    def sync_period(self, start_year: int, end_year: int) -> SyncResultItem:
        """
        Синхронизировать данные за один период.
        
        Args:
            start_year: Год начала
            end_year: Год окончания
            
        Returns:
            Результат синхронизации
        """
        year_name = f"{start_year}-{end_year}"
        started_at = datetime.utcnow()
        
        # Получаем или создаём период
        period = self.period_repo.get_or_create(start_year, end_year)
        
        # Создаём запись о запуске синхронизации
        sync_run = SyncRun(
            period_id=period.id,
            started_at=started_at,
            status="running"
        )
        self.db.add(sync_run)
        self.db.commit()
        
        try:
            # Получаем данные из внешнего API
            api_data = self.api_client.fetch_groups(year_name)
            items_count = len(api_data)
            
            # Список external_id из API (для удаления устаревших)
            current_external_ids = []
            
            # Обрабатываем каждую группу
            for item in api_data:
                external_id = item.get("id")
                if external_id is None:
                    continue
                
                current_external_ids.append(external_id)
                
                # Upsert группы
                self.group_repo.upsert(
                    period_id=period.id,
                    external_id=external_id,
                    name=item.get("name", ""),
                    kurs=item.get("kurs"),
                    facul=item.get("facul"),
                    faculty_id=item.get("facultyID")
                )
            
            # Удаляем группы, которых больше нет в API
            self.group_repo.delete_stale(period.id, current_external_ids)
            
            # Обновляем статус синхронизации
            finished_at = datetime.utcnow()
            sync_run.finished_at = finished_at
            sync_run.status = "success"
            sync_run.items_received = items_count
            self.db.commit()
            
            return SyncResultItem(
                year_name=year_name,
                status="success",
                items_received=items_count,
                started_at=started_at,
                finished_at=finished_at,
                error=None
            )
            
        except Exception as e:
            # Ошибка синхронизации
            finished_at = datetime.utcnow()
            error_message = str(e)
            
            sync_run.finished_at = finished_at
            sync_run.status = "failed"
            sync_run.error_message = error_message
            self.db.commit()
            
            return SyncResultItem(
                year_name=year_name,
                status="failed",
                items_received=0,
                started_at=started_at,
                finished_at=finished_at,
                error=error_message
            )
