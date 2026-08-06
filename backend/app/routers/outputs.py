from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session, joinedload
from typing import Optional

from app.models.base import get_db
from app.models.output import Output, OutputCategory
from app.models.task import Task
from app.schemas.output import OutputCreate, OutputUpdate, OutputResponse, OutputStats

router = APIRouter(prefix="/api/outputs", tags=["outputs"])


def output_to_response(output: Output) -> OutputResponse:
    return OutputResponse(
        id=output.id,
        title=output.title,
        description=output.description or "",
        category=output.category,
        task_id=output.task_id,
        task_title=output.task.title if output.task else None,
        url=output.url or "",
        value_note=output.value_note or "",
        created_at=output.created_at,
    )


@router.get("", response_model=list[OutputResponse])
def list_outputs(
    category: Optional[OutputCategory] = None,
    task_id: Optional[int] = None,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
):
    query = db.query(Output).options(joinedload(Output.task))
    if category:
        query = query.filter(Output.category == category)
    if task_id is not None:
        query = query.filter(Output.task_id == task_id)
    if search:
        query = query.filter(Output.title.ilike(f"%{search}%"))
    outputs = query.order_by(Output.created_at.desc()).all()
    return [output_to_response(o) for o in outputs]


@router.get("/stats", response_model=OutputStats)
def get_output_stats(db: Session = Depends(get_db)):
    outputs = db.query(Output).all()
    total = len(outputs)
    by_category = {}
    for cat in OutputCategory:
        by_category[cat.value] = sum(1 for o in outputs if o.category == cat)
    return OutputStats(total=total, by_category=by_category)


@router.get("/{output_id}", response_model=OutputResponse)
def get_output(output_id: int, db: Session = Depends(get_db)):
    output = db.query(Output).options(joinedload(Output.task)).filter(Output.id == output_id).first()
    if not output:
        raise HTTPException(status_code=404, detail="Output not found")
    return output_to_response(output)


@router.post("", response_model=OutputResponse, status_code=201)
def create_output(payload: OutputCreate, db: Session = Depends(get_db)):
    if payload.task_id:
        task = db.query(Task).filter(Task.id == payload.task_id).first()
        if not task:
            raise HTTPException(status_code=404, detail="Task not found")
    output = Output(
        title=payload.title,
        description=payload.description,
        category=payload.category,
        task_id=payload.task_id,
        url=payload.url,
        value_note=payload.value_note,
    )
    db.add(output)
    db.commit()
    db.refresh(output)
    # re-fetch with relationship
    output = db.query(Output).options(joinedload(Output.task)).filter(Output.id == output.id).first()
    return output_to_response(output)


@router.put("/{output_id}", response_model=OutputResponse)
def update_output(output_id: int, payload: OutputUpdate, db: Session = Depends(get_db)):
    output = db.query(Output).options(joinedload(Output.task)).filter(Output.id == output_id).first()
    if not output:
        raise HTTPException(status_code=404, detail="Output not found")
    update_data = payload.model_dump(exclude_unset=True)
    if "task_id" in update_data and update_data["task_id"]:
        task = db.query(Task).filter(Task.id == update_data["task_id"]).first()
        if not task:
            raise HTTPException(status_code=404, detail="Task not found")
    for key, value in update_data.items():
        setattr(output, key, value)
    db.commit()
    db.refresh(output)
    output = db.query(Output).options(joinedload(Output.task)).filter(Output.id == output.id).first()
    return output_to_response(output)


@router.delete("/{output_id}", status_code=204)
def delete_output(output_id: int, db: Session = Depends(get_db)):
    output = db.query(Output).filter(Output.id == output_id).first()
    if not output:
        raise HTTPException(status_code=404, detail="Output not found")
    db.delete(output)
    db.commit()
    return None
