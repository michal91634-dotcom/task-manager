from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm

from app.routers.user_router import get_service

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login")
async def login(form: OAuth2PasswordRequestForm = Depends(), service=Depends(get_service)):
    token = await service.login(form.username, form.password)
    return {"access_token": token, "token_type": "bearer"}