from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class ValueMetricResponse(BaseModel):
    id: Optional[int] = None
    date: str
    total_tasks: int
    completed_tasks: int
    in_progress_tasks: int
    completion_rate: float
    total_outputs: int
    high_priority_completed: int
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class DashboardData(BaseModel):
    """Aggregated dashboard data for the value kanban."""
    today_stats: ValueMetricResponse
    trend: List[ValueMetricResponse]
    task_status_distribution: dict
    output_category_distribution: dict
    recent_completions: List[dict]
