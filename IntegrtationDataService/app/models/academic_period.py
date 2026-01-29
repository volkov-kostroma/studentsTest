"""
Модель академического периода.
"""

from datetime import datetime
from sqlalchemy import Column, BigInteger, Integer, Text, DateTime
from sqlalchemy.orm import relationship

from app.database import Base


class AcademicPeriod(Base):
    """
    Таблица академических периодов.
    Пример: 2025-2026 учебный год.
    """
    
    __tablename__ = "academic_periods"
    
    # Первичный ключ
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    
    # Год начала периода (например, 2025)
    start_year = Column(Integer, nullable=False)
    
    # Год окончания периода (например, 2026)
    end_year = Column(Integer, nullable=False)
    
    # Название периода в формате "YYYY-YYYY" (например, "2025-2026")
    year_name = Column(Text, nullable=False, unique=True)
    
    # Время создания записи
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    # Время последнего обновления
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Связь с группами (один период - много групп)
    groups = relationship("Group", back_populates="period", cascade="all, delete-orphan")
    
    # Связь с журналом синхронизаций
    sync_runs = relationship("SyncRun", back_populates="period", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<AcademicPeriod(id={self.id}, year_name='{self.year_name}')>"
