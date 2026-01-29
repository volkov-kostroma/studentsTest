"""
Модель учебной группы.
"""

from datetime import datetime
from sqlalchemy import Column, BigInteger, Integer, Text, DateTime, ForeignKey, Index
from sqlalchemy.orm import relationship

from app.database import Base


class Group(Base):
    """
    Таблица учебных групп.
    Хранит данные о группах, полученные из внешнего API.
    """
    
    __tablename__ = "groups"
    
    # Первичный ключ
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    
    # Внешний ключ на период
    period_id = Column(BigInteger, ForeignKey("academic_periods.id", ondelete="CASCADE"), nullable=False)
    
    # Внешний идентификатор группы (из API)
    external_id = Column(BigInteger, nullable=False)
    
    # Название группы (например, "20-ИОбз-4")
    name = Column(Text, nullable=False)
    
    # Курс (может быть NULL)
    kurs = Column(Integer, nullable=True)
    
    # Факультет/институт (например, "ИГНИСТ")
    facul = Column(Text, nullable=True)
    
    # ID факультета из API
    faculty_id = Column(Integer, nullable=True)
    
    # Время создания записи
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    # Время последнего обновления
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Связь с периодом
    period = relationship("AcademicPeriod", back_populates="groups")
    
    # Составной уникальный индекс: одна группа может быть только один раз в периоде
    __table_args__ = (
        Index("ix_groups_period_external", "period_id", "external_id", unique=True),
        Index("ix_groups_period_id", "period_id"),
        Index("ix_groups_kurs", "kurs"),
        Index("ix_groups_facul", "facul"),
    )
    
    def __repr__(self):
        return f"<Group(id={self.id}, name='{self.name}', external_id={self.external_id})>"
