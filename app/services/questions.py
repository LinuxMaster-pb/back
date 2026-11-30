from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from math import ceil

from app.repositories.questions import QuestionRepository
from app.core.config import Settings
from app.core.exceptions import AppError, ConflictError, NotFoundError, BadRequestError
from app.models.question import Question
from app.repositories.categories import CategoryRepository


class QuestionService:
    def __init__(self, db: Session, settings: Settings) -> None:
        self.db = db
        self.settings = settings
        self.repo = QuestionRepository()
        self.cat_repo = CategoryRepository()

    # --- Create ---
    def create(self, payload) -> Question:
        # Validate category exists
        category = self.cat_repo.get(self.db, payload.category_id)
        if not category:
            from app.core.exceptions import NotFoundError as NFE
            raise NFE("CATEGORY_NOT_FOUND")
        
        # Cross-field validation: answer must be within choices range
        choices = payload.choices or []
        if payload.answer < 1 or payload.answer > len(choices):
            from app.core.exceptions import BadRequestError as BE
            raise BE("ANSWER_OUT_OF_RANGE")
        
        question = Question(
            content=payload.content,
            choices=payload.choices,
            answer=payload.answer,
            explanation=payload.explanation,
            category_id=payload.category_id,
        )
        self.repo.create(self.db, question)
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            from app.core.exceptions import ConflictError as CE
            raise CE("DATA_CONFLICT")
        return question

    # --- Get ---
    def get(self, question_id: int) -> Question:
        question = self.repo.get(self.db, question_id)
        if not question:
            from app.core.exceptions import NotFoundError as NFE
            raise NFE("QUESTION_NOT_FOUND")
        return question

    # --- List ---
    def list(self, page: int, limit: int, keyword: str | None = None, category_id: int | None = None) -> tuple:
        from app.models.question import Question as Q
        from sqlalchemy import select, or_
        
        query = self.db.query(Q).order_by(Q.id.asc())
        
        if keyword:
            query = query.filter(Q.content.ilike(f"%{keyword}%"))
        if category_id is not None:
            query = query.filter(Q.category_id == category_id)
        
        total = query.count()
        items = query.offset((page - 1) * limit).limit(limit).all()
        return items, total

    # --- Update ---
    def update(self, question_id: int, payload) -> Question:
        question = self.repo.get(self.db, question_id)
        if not question:
            from app.core.exceptions import NotFoundError as NFE
            raise NFE("QUESTION_NOT_FOUND")
        
        # Merge payload onto stored row (only provided fields)
        payload_dict = payload.model_dump(exclude_unset=True)
        if not payload_dict:
            from app.core.exceptions import BadRequestError as BE
            raise BE("EMPTY_UPDATE")
        
        # Apply changes
        for key, value in payload_dict.items():
            setattr(question, key, value)

        if "category_id" in payload_dict:
            category = self.cat_repo.get(self.db, question.category_id)
            if not category:
                raise NotFoundError("CATEGORY_NOT_FOUND")

        # Single revalidation: construct QuestionCreate from merged data
        from app.schemas.question import QuestionCreate
        try:
            merged = QuestionCreate(
                content=question.content,
                choices=question.choices,
                answer=question.answer,
                explanation=question.explanation,
                category_id=question.category_id,
            )
        except Exception as e:
            from app.core.exceptions import ValidationAppError as VE
            raise VE(422, "VALIDATION_ERROR", str(e))

        if merged.answer < 1 or merged.answer > len(merged.choices):
            raise BadRequestError("ANSWER_OUT_OF_RANGE")
        
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            from app.core.exceptions import ConflictError as CE
            raise CE("DATA_CONFLICT")
        return question

    # --- Delete ---
    def delete(self, question_id: int) -> dict:
        question = self.repo.get(self.db, question_id)
        if not question:
            from app.core.exceptions import NotFoundError as NFE
            raise NFE("QUESTION_NOT_FOUND")
        
        # Check if question is referenced elsewhere (e.g., in a quiz session)
        # For now, just delete - FK RESTRICT will prevent if there are dependencies
        self.repo.delete(self.db, question)
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            from app.core.exceptions import ConflictError as CE
            raise CE("DATA_CONFLICT")
        return {"id": question.id}
