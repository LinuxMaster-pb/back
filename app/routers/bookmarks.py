"""Bookmark router — HTTP concerns only.

Endpoints:
- POST /api/v1/bookmarks (bookmark a question)
- GET /api/v1/bookmarks (list user's bookmarks)
- DELETE /api/v1/bookmarks/{questionId} (remove bookmark)
"""

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.dependencies import get_current_user, get_db
from app.models.user import User
from app.schemas.base import paginate
from app.schemas.bookmark import BookmarkOut
from app.services import bookmark_service

router = APIRouter(prefix="/bookmarks", tags=["bookmarks"])


def _envelope(data) -> dict:
    return {"success": True, "data": data}


@router.post("/", status_code=status.HTTP_201_CREATED)
def add_bookmark(
    question_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    result = bookmark_service.add_bookmark(db, current_user.id, question_id)
    return _envelope(BookmarkOut.model_validate(result))


@router.get("/", status_code=status.HTTP_200_OK)
def list_bookmarks(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    page: int = Query(1, alias="page"),
    page_size: int = Query(20, alias="pageSize"),
):
    items, total = bookmark_service.list_bookmarks(
        db, current_user.id, page, page_size
    )
    return _envelope(
        {
            "items": items,
            "pagination": paginate(items, page, page_size, total),
        }
    )


@router.delete("/{question_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_bookmark(
    question_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    bookmark_service.remove_bookmark(db, current_user.id, question_id)
    return None