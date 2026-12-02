from typing import List
from pydantic import BaseModel, Field


class QuizQuestionPublic(BaseModel):
    id: int
    content: str
    choices: List[str]
    category_id: int = Field(serialization_alias="categoryId")

    model_config = {"populate_by_name": True}


class QuizSubmitRequest(BaseModel):
    question_id: int = Field(serialization_alias="questionId", validation_alias="questionId")
    selected_choice: int = Field(
        ge=1, serialization_alias="selectedChoice", validation_alias="selectedChoice"
    )

    model_config = {"populate_by_name": True}


class QuizSubmitResponse(BaseModel):
    question_id: int = Field(serialization_alias="questionId")
    is_correct: bool = Field(serialization_alias="isCorrect")
    correct_answer: int = Field(serialization_alias="correctAnswer")
    explanation: str = Field(serialization_alias="explanation")

    model_config = {"populate_by_name": True}