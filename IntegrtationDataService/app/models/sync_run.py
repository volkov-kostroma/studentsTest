"""
Модель журнала синхронизаций.
"""

from datetime import datetime
from sqlalchemy import Column, BigInteger, Integer, Text, DateTime, ForeignKey, CheckConstraint
from sqlalchemy.orm import relationship

from app.database import Base


class SyncRun(Base):
    """
    Таблица журнала синхронизаций.
    Хранит историю запусков синхронизации данных.
    """
    
    __tablename__ = "sync_runs"
    
    # Первичный ключ
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    
    # Внешний ключ на период
    period_id = Column(BigInteger, ForeignKey("academic_periods.id", ondelete="CASCADE"), nullable=False)
    
    # Время начала синхронизации
    started_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    # Время окончания синхронизации (NULL если ещё идёт)
    finished_at = Column(DateTime, nullable=True)
    
    # Статус: running, success, failed
    status = Column(Text, nullable=False, default="running")
    
    # Количество полученных записей
    items_received = Column(Integer, nullable=True)
    
    # Сообщение об ошибке (если была)
    error_message = Column(Text, nullable=True)
    
    # Связь с периодом
    period = relationship("AcademicPeriod", back_populates="sync_runs")
    
    # Ограничение на допустимые значения статуса
    __table_args__ = (
        CheckConstraint("status IN ('running', 'success', 'failed')", name="check_status"),
    )
    
    def __repr__(self):
        return f"<SyncRun(id={self.id}, status='{self.status}', period_id={self.period_id})>"
