from fastapi import HTTPException, Request


def require_role(*roles):
    def check(request: Request):
        if request.state.user["role"] not in roles:
            raise HTTPException(status_code=403, detail="You do not have permission")
    return check