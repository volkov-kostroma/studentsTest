"""
Главный файл приложения FastAPI.
Точка входа для запуска сервера.
"""

from fastapi import FastAPI

from app.routers import sync_router, groups_router, periods_router, health_router


# Создаём приложение FastAPI
app = FastAPI(
    title="Integration Data Service",
    description="Микросервис синхронизации справочника учебных групп",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)


# Подключаем роутеры
app.include_router(health_router)
app.include_router(sync_router)
app.include_router(groups_router)
app.include_router(periods_router)


@app.get("/")
def root():
    """
    Корневой эндпоинт.
    Возвращает информацию о сервисе.
    """
    return {
        "service": "Integration Data Service",
        "version": "1.0.0",
        "docs": "/docs"
    }


# Для запуска через python app/main.py
if __name__ == "__main__":
    import uvicorn
    from app.config import settings
    
    uvicorn.run(
        "app.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=True
    )
