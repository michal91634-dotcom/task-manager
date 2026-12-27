from fastapi import HTTPException

from app.models import Comment


class CommentService:
    def __init__(self, repository, task_repository, user_repository):
        self.repository = repository
        self.task_repository = task_repository
        self.user_repository = user_repository

    async def get_by_task(self, task_id):
        if await self.task_repository.get_by_id(task_id) is None:
            raise HTTPException(status_code=404, detail="Task not found")
        return await self.repository.get_by_task(task_id)

    async def create(self, task_id, data, username):
        if await self.task_repository.get_by_id(task_id) is None:
            raise HTTPException(status_code=404, detail="Task not found")
        user = await self.user_repository.get_by_username(username)
        comment = Comment(content=data.content, task_id=task_id, author_id=user.id)
        return await self.repository.add(comment)