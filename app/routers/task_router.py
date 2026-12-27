from fastapi import APIRouter, Depends, Request
from app.repositories.user_repository import UserRepository
from app.database import get_session
from app.permissions import require_role
from app.repositories.project_repository import ProjectRepository
from app.repositories.task_repository import TaskRepository
from app.schemas import TaskCreate, TaskOut, TaskUpdate
from app.services.task_service import TaskService

router = APIRouter(prefix="/tasks", tags=["tasks"])


def get_service(session=Depends(get_session)):
    return TaskService(TaskRepository(session), ProjectRepository(session), UserRepository(session))


@router.post("", response_model=TaskOut, status_code=201, dependencies=[Depends(require_role("admin"))])
async def create_task(data: TaskCreate, service=Depends(get_service)):
    return await service.create(data)

@router.put("/{task_id}", response_model=TaskOut, dependencies=[Depends(require_role("admin"))])
async def update_task(task_id: int, data: TaskUpdate, service=Depends(get_service)):
    return await service.update(task_id, data)

@router.post("/{task_id}/take", response_model=TaskOut, dependencies=[Depends(require_role("developer"))])
async def take_task(task_id: int, request: Request, service=Depends(get_service)):
    return await service.take(task_id, request.state.user["sub"])

@router.post("/{task_id}/finish", response_model=TaskOut, dependencies=[Depends(require_role("developer"))])
async def finish_task(task_id: int, request: Request, service=Depends(get_service)):
    return await service.finish(task_id, request.state.user["sub"])

@router.post("/{task_id}/approve", response_model=TaskOut, dependencies=[Depends(require_role("admin"))])
async def approve_task(task_id: int, service=Depends(get_service)):
    return await service.approve(task_id)

@router.get("", response_model=list[TaskOut])
async def get_tasks(
    title: str | None = None,
    status: str | None = None,
    priority: str | None = None,
    assignee_id: int | None = None,
    service=Depends(get_service),
):
    return await service.search(title, status, priority, assignee_id)

@router.get("/my", response_model=list[TaskOut], dependencies=[Depends(require_role("developer"))])
async def get_my_tasks(request: Request, service=Depends(get_service)):
    return await service.get_my_tasks(request.state.user["sub"])