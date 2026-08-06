from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.sql import func
from app.models.base import Base


class ValueMetric(Base):
    """Pre-computed daily snapshot of personal effectiveness metrics."""
    __tablename__ = "value_metrics"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    date = Column(String(10), nullable=False, index=True)  # YYYY-MM-DD
    total_tasks = Column(Integer, default=0)
    completed_tasks = Column(Integer, default=0)
    in_progress_tasks = Column(Integer, default=0)
    completion_rate = Column(Float, default=0.0)  # 0-100
    total_outputs = Column(Integer, default=0)
    high_priority_completed = Column(Integer, default=0)
    created_at = Column(DateTime, server_default=func.now())
