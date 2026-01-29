"""
Конфигурация приложения.
Все настройки читаются из переменных окружения.
"""

import os
from dotenv import load_dotenv

# Загружаем переменные из .env файла (если есть)
load_dotenv()


class Settings:
    """Класс с настройками приложения."""
    
    def __init__(self):
        # Database
        self.database_url = os.getenv(
            "DATABASE_URL",
            "postgresql://postgres:postgres@localhost:5432/groups_db"
        )
        
        # External API
        self.external_api_base_url = os.getenv(
            "EXTERNAL_API_BASE_URL",
            "https://eios.kosgos.ru"
        )
        
        # API settings
        self.api_host = os.getenv("API_HOST", "0.0.0.0")
        self.api_port = int(os.getenv("API_PORT", "8000"))
        
        # Timeouts
        self.external_api_timeout = int(os.getenv("EXTERNAL_API_TIMEOUT", "30"))
        self.external_api_retries = int(os.getenv("EXTERNAL_API_RETRIES", "3"))


# Создаём единственный экземпляр настроек
settings = Settings()
