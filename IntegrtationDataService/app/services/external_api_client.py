"""
Клиент для работы с внешним API.
"""

import time
from typing import List, Dict, Any, Optional
import httpx

from app.config import settings


class ExternalApiClient:
    """Клиент для получения данных из внешнего API."""
    
    def __init__(self):
        """Инициализация клиента."""
        self.base_url = settings.external_api_base_url
        self.timeout = settings.external_api_timeout
        self.retries = settings.external_api_retries
    
    def fetch_groups(self, year_name: str) -> List[Dict[str, Any]]:
        """
        Получить список групп за указанный период.
        
        Args:
            year_name: Название периода (например, "2025-2026")
            
        Returns:
            Список групп из API
            
        Raises:
            Exception: Если не удалось получить данные после всех попыток
        """
        url = f"{self.base_url}/api/raspGrouplist"
        params = {"year": year_name}
        
        last_error = None
        
        # Пробуем несколько раз
        for attempt in range(self.retries):
            try:
                # Делаем HTTP запрос
                response = httpx.get(
                    url,
                    params=params,
                    timeout=self.timeout
                )
                
                # Проверяем статус ответа
                if response.status_code == 200:
                    data = response.json()
                    
                    # API возвращает {"data": [...], "state": 1, "msg": "..."}
                    if "data" in data:
                        return data["data"]
                    else:
                        return []
                
                # Если ошибка сервера (5xx), пробуем ещё раз
                if response.status_code >= 500:
                    last_error = f"Server error: {response.status_code}"
                    # Ждём перед повторной попыткой (экспоненциальный backoff)
                    wait_time = 2 ** attempt  # 1, 2, 4 секунды
                    time.sleep(wait_time)
                    continue
                
                # Для других ошибок сразу выбрасываем исключение
                raise Exception(f"API error: {response.status_code}")
                
            except httpx.TimeoutException:
                last_error = "Request timeout"
                # Ждём перед повторной попыткой
                wait_time = 2 ** attempt
                time.sleep(wait_time)
                continue
                
            except httpx.RequestError as e:
                last_error = f"Request error: {str(e)}"
                wait_time = 2 ** attempt
                time.sleep(wait_time)
                continue
        
        # Все попытки неудачны
        raise Exception(f"Failed to fetch data after {self.retries} attempts. Last error: {last_error}")
