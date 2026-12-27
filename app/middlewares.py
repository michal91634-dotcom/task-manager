import jwt, logging
from fastapi.responses import JSONResponse

from app.security import read_token

logger = logging.getLogger("requests")
logger.setLevel(logging.INFO)
handler = logging.FileHandler("requests.log", encoding="utf-8")
handler.setFormatter(logging.Formatter("%(asctime)s | %(message)s"))
logger.addHandler(handler)
PUBLIC_PATHS = {"/docs", "/openapi.json", "/auth/login"}


async def auth_middleware(request, call_next):
    if request.url.path in PUBLIC_PATHS or request.url.path.startswith("/site"):
        return await call_next(request)

    token = request.headers.get("Authorization", "").removeprefix("Bearer ")
    try:
        request.state.user = read_token(token)
    except jwt.InvalidTokenError:
        return JSONResponse(status_code=401, content={"detail": "Invalid or missing token"})

    return await call_next(request)

async def log_middleware(request, call_next):
    try:
        response = await call_next(request)
    except Exception:
        logger.exception("Unexpected error")
        response = JSONResponse(status_code=500, content={"detail": "Something went wrong"})
    user = getattr(request.state, "user", {"sub": "anonymous"})
    logger.info(f"{user['sub']} | {request.method} {request.url.path} | {response.status_code}")
    return response