from fastapi import APIRouter, Depends

from app.database import get_session
from app.repositories.task_repository import TaskRepository
from app.schemas import ReportOut
from app.services.report_service import ReportService

router = APIRouter(prefix="/reports", tags=["reports"])


def get_service(session=Depends(get_session)):
    return ReportService(TaskRepository(session))


@router.get("", response_model=ReportOut)
async def get_summary(service=Depends(get_service)):
    return await service.get_summary()