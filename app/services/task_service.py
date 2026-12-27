from datetime import datetime
from fastapi import HTTPException

from app.models import Task


class TaskService:
    def __init__(self, repository, project_repository, user_repository):
        self.repository = repository
        self.project_repository = project_repository
        self.user_repository = user_repository 
        self.repository = repository
        self.project_repository = project_repository

    async def get_all(self):
        return await self.repository.get_all()

    async def create(self, data):
        if await self.project_repository.get_by_id(data.project_id) is None:
            raise HTTPException(status_code=404, detail="Project not found")
        task = Task(**data.model_dump())
        return await self.repository.add(task)

    async def update(self, task_id, data):
        task = await self.repository.get_by_id(task_id)
        if task is None:
            raise HTTPException(status_code=404, detail="Task not found")
        for field, value in data.model_dump().items():
            setattr(task, field, value)
        await self.repository.save()
        return task

    async def take(self, task_id, username):
        task = await self.repository.get_by_id(task_id)
        if task is None:
            raise HTTPException(status_code=404, detail="Task not found")
        if task.status != "open":
            raise HTTPException(status_code=409, detail="Task is not open")
        user = await self.user_repository.get_by_username(username)
        task.status = "in_progress"
        task.assignee_id = user.id
        await self.repository.save()
        return task

    async def finish(self, task_id, username):
        task = await self.repository.get_by_id(task_id)
        if task is None:
            raise HTTPException(status_code=404, detail="Task not found")
        if task.status != "in_progress":
            raise HTTPException(status_code=409, detail="Task is not in progress")
        user = await self.user_repository.get_by_username(username)
        if task.assignee_id != user.id:
            raise HTTPException(status_code=403, detail="This is not your task")
        task.status = "done"
        await self.repository.save()
        return task

    async def approve(self, task_id):
        task = await self.repository.get_by_id(task_id)
        if task is None:
            raise HTTPException(status_code=404, detail="Task not found")
        if task.status != "done":
            raise HTTPException(status_code=409, detail="Task is not waiting for approval")
        task.status = "closed"
        task.closed_at = datetime.now()
        await self.repository.save()
        return task

    async def get_my_tasks(self, username):
        user = await self.user_repository.get_by_username(username)
        return await self.repository.get_by_assignee(user.id)

    async def search(self, title, status, priority, assignee_id):
        return await self.repository.search(title, status, priority, assignee_id)