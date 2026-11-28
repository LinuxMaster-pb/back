from sqlalchemy.orm import relationship
from sqlalchemy import Column, Integer, String
from app.models.base import Base


class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    questions = relationship("Question", back_populates="category", cascade="none")

    def __repr__(self) -> str:
        return f"Category(id={self.id!r}, name={self.name!r})"
