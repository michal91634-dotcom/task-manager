from fastapi import APIRouter, Depends, Request

from app.database import get_session
from app.permissions import require_role
from app.repositories.comment_repository import CommentRepository
from app.repositories.task_repository import TaskRepository
from app.repositories.user_repository import UserRepository
from app.schemas import CommentCreate, CommentOut
from app.services.comment_service import CommentService

router = APIRouter(prefix="/tasks/{task_id}/comments", tags=["comments"])


def get_service(session=Depends(get_session)):
    return CommentService(CommentRepository(session), TaskRepository(session), UserRepository(session))


@router.get("", response_model=list[CommentOut])
async def get_comments(task_id: int, service=Depends(get_service)):
    return await service.get_by_task(task_id)


@router.post("", response_model=CommentOut, status_code=201, dependencies=[Depends(require_role("developer"))])
async def create_comment(task_id: int, data: CommentCreate, request: Request, service=Depends(get_service)):
    return await service.create(task_id, data, request.state.user["sub"])