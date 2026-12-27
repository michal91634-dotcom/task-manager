from app.permissions import require_role
from fastapi import APIRouter, Depends

from app.database import get_session
from app.repositories.project_repository import ProjectRepository
from app.schemas import ProjectCreate, ProjectOut
from app.services.project_service import ProjectService

router = APIRouter(prefix="/projects", tags=["projects"])


def get_service(session=Depends(get_session)):
    return ProjectService(ProjectRepository(session))


@router.get("", response_model=list[ProjectOut])
async def get_projects(service=Depends(get_service)):
    return await service.get_all()


@router.post("", response_model=ProjectOut, status_code=201, dependencies=[Depends(require_role("admin"))])
async def create_project(data: ProjectCreate, service=Depends(get_service)):
    return await service.create(data)