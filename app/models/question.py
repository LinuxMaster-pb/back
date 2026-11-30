from sqlalchemy.orm import relationship
from sqlalchemy import Column, Integer, Text, DateTime, String, func, ForeignKey, JSON
from app.models.base import Base


class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    content = Column(Text, nullable=False)
    choices = Column(JSON, nullable=False)
    answer = Column(Integer, nullable=False)
    explanation = Column(Text, nullable=False)
    category_id = Column(
        ForeignKey("categories.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    category = relationship("Category", back_populates="questions")
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)
    
    question_type = Column(String(50), nullable=False, default="TRANSFORMED")
    source_url = Column(Text, nullable=True)
    exam_period = Column(String(20), nullable=True)
    generation_batch_id = Column(String(50), nullable=True)
    validation_status = Column(String(20), nullable=False, default="PENDING")
    content_hash = Column(String(64), unique=True, nullable=True, index=True)
    topic = Column(String(120), nullable=True, index=True)
    difficulty = Column(String(20), nullable=True, index=True)

    def __repr__(self) -> str:
        return f"Question(id={self.id!r})"
