from sqlalchemy.orm import relationship
from sqlalchemy import Column, Integer, Text, DateTime, func, ForeignKey, JSON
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

    def __repr__(self) -> str:
        return f"Question(id={self.id!r})"
