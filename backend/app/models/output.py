from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum as SAEnum
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.models.base import Base
import enum


class OutputCategory(str, enum.Enum):
    DOCUMENT = "document"
    CODE = "code"
    DESIGN = "design"
    MEETING = "meeting"
    OTHER = "other"


class Output(Base):
    __tablename__ = "outputs"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, default="")
    category = Column(SAEnum(OutputCategory), default=OutputCategory.OTHER, nullable=False)
    task_id = Column(Integer, ForeignKey("tasks.id", ondelete="SET NULL"), nullable=True)
    url = Column(String(500), default="")  # link to external artifact
    value_note = Column(Text, default="")  # user's reflection on the value
    created_at = Column(DateTime, server_default=func.now())

    task = relationship("Task", backref="outputs")
