from app.permissions import require_role
from fastapi import APIRouter, Depends, Request
from app.database import get_session
from app.repositories.user_repository import UserRepository
from app.schemas import UserCreate, UserOut, UserUpdate
from app.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["users"])


def get_service(session=Depends(get_session)):
    return UserService(UserRepository(session))

@router.get("", response_model=list[UserOut])
async def get_users(service=Depends(get_service)):
    return await service.get_all()

@router.post("", response_model=UserOut, status_code=201, dependencies=[Depends(require_role("admin"))])
async def create_user(data: UserCreate, service=Depends(get_service)):
    return await service.create(data)

@router.put("/{user_id}", response_model=UserOut, dependencies=[Depends(require_role("admin"))])
async def update_user(user_id: int, data: UserUpdate, service=Depends(get_service)):
    return await service.update(user_id, data)

@router.delete("/{user_id}", status_code=204, dependencies=[Depends(require_role("admin"))])
async def delete_user(user_id: int, request: Request, service=Depends(get_service)):
    await service.delete(user_id, request.state.user["sub"])