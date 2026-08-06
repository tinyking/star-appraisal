from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import date, timedelta
import json

from app.models.base import get_db
from app.models.task import Task, TaskStatus, TaskPriority
from app.models.output import Output, OutputCategory
from app.models.value_metric import ValueMetric
from app.schemas.value_metric import DashboardData, ValueMetricResponse

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


def _compute_daily_metric(db: Session, target_date: str) -> ValueMetric:
    tasks = db.query(Task).all()
    outputs = db.query(Output).all()

    total = len(tasks)
    done = sum(1 for t in tasks if t.status == TaskStatus.DONE)
    in_progress = sum(1 for t in tasks if t.status == TaskStatus.IN_PROGRESS)
    high_done = sum(
        1 for t in tasks
        if t.status == TaskStatus.DONE and t.priority == TaskPriority.HIGH
    )
    rate = round(done / total * 100, 1) if total > 0 else 0.0

    metric = ValueMetric(
        date=target_date,
        total_tasks=total,
        completed_tasks=done,
        in_progress_tasks=in_progress,
        completion_rate=rate,
        total_outputs=len(outputs),
        high_priority_completed=high_done,
    )
    return metric


def _metric_to_response(m: ValueMetric) -> ValueMetricResponse:
    return ValueMetricResponse(
        id=m.id,
        date=m.date,
        total_tasks=m.total_tasks,
        completed_tasks=m.completed_tasks,
        in_progress_tasks=m.in_progress_tasks,
        completion_rate=m.completion_rate,
        total_outputs=m.total_outputs,
        high_priority_completed=m.high_priority_completed,
        created_at=m.created_at,
    )


@router.get("", response_model=DashboardData)
def get_dashboard(db: Session = Depends(get_db)):
    today_str = date.today().isoformat()

    # today stats
    today_metric = _compute_daily_metric(db, today_str)

    # trend: last 14 days
    trend = []
    for i in range(13, -1, -1):
        d = (date.today() - timedelta(days=i)).isoformat()
        existing = db.query(ValueMetric).filter(ValueMetric.date == d).first()
        if existing:
            trend.append(_metric_to_response(existing))
        else:
            m = _compute_daily_metric(db, d)
            db.add(m)
            trend.append(_metric_to_response(m))
    db.commit()

    # task status distribution
    tasks = db.query(Task).all()
    task_dist = {
        "todo": sum(1 for t in tasks if t.status == TaskStatus.TODO),
        "in_progress": sum(1 for t in tasks if t.status == TaskStatus.IN_PROGRESS),
        "done": sum(1 for t in tasks if t.status == TaskStatus.DONE),
        "cancelled": sum(1 for t in tasks if t.status == TaskStatus.CANCELLED),
    }

    # output category distribution
    outputs = db.query(Output).all()
    output_dist = {cat.value: sum(1 for o in outputs if o.category == cat) for cat in OutputCategory}

    # recent completions
    recent_done = (
        db.query(Task)
        .filter(Task.status == TaskStatus.DONE)
        .order_by(Task.updated_at.desc())
        .limit(10)
        .all()
    )
    recent = []
    for t in recent_done:
        tags = json.loads(t.tags) if t.tags else []
        recent.append({
            "id": t.id,
            "title": t.title,
            "priority": t.priority.value,
            "tags": tags,
            "updated_at": t.updated_at.isoformat() if t.updated_at else None,
        })

    return DashboardData(
        today_stats=_metric_to_response(today_metric),
        trend=trend,
        task_status_distribution=task_dist,
        output_category_distribution=output_dist,
        recent_completions=recent,
    )
