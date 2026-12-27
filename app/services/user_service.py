from fastapi import HTTPException

from app.models import User
from app.security import create_token, hash_password, verify_password

class UserService:
    def __init__(self, repository):
        self.repository = repository

    async def create(self, data):
        if await self.repository.get_by_username(data.username):
            raise HTTPException(status_code=409, detail="Username already exists")
        user = User(
            username=data.username,
            hashed_password=hash_password(data.password),
            role=data.role,
        )
        return await self.repository.add(user)

    async def login(self, username, password):
        user = await self.repository.get_by_username(username)
        if user is None or not verify_password(password, user.hashed_password):
            raise HTTPException(status_code=401, detail="Wrong username or password")
        return create_token(user.username, user.role)

    async def get_all(self):
        return await self.repository.get_all()

    async def update(self, user_id, data):
        user = await self.repository.get_by_id(user_id)
        if user is None:
            raise HTTPException(status_code=404, detail="User not found")
        user.role = data.role
        await self.repository.save()
        return user

    async def delete(self, user_id, current_username):
        user = await self.repository.get_by_id(user_id)
        if user is None:
            raise HTTPException(status_code=404, detail="User not found")
        if user.username == current_username:
            raise HTTPException(status_code=400, detail="You cannot delete yourself")
        await self.repository.delete(user)