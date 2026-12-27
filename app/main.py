from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI
from fastapi.security import OAuth2PasswordBearer
from app import models
from app.database import Base, engine
from app.routers import auth_router, project_router, task_router, user_router, comment_router, report_router
from app.middlewares import auth_middleware
from app.middlewares import auth_middleware, log_middleware

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    yield


login_form = OAuth2PasswordBearer(tokenUrl="auth/login", auto_error=False)

app = FastAPI(lifespan=lifespan, dependencies=[Depends(login_form)])
app.middleware("http")(auth_middleware)
app.middleware("http")(log_middleware)
app.include_router(project_router.router)
app.include_router(user_router.router)
app.include_router(auth_router.router)
app.include_router(task_router.router)
app.include_router(comment_router.router)
app.include_router(report_router.router)
app.mount("/site", StaticFiles(directory="client", html=True))

