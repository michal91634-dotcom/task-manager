from sqlalchemy import select

from app.models import Task


class TaskRepository:
    def __init__(self, session):
        self.session = session

    async def get_all(self):
        result = await self.session.scalars(select(Task))
        return result.all()

    async def add(self, task):
        self.session.add(task)
        await self.session.commit()
        return task

    async def get_by_id(self, task_id):
       return await self.session.get(Task, task_id)

    async def save(self):
        await self.session.commit()

    async def get_by_assignee(self, user_id):
        result = await self.session.scalars(select(Task).where(Task.assignee_id == user_id))
        return result.all()

    async def search(self, title, status, priority, assignee_id):
        query = select(Task)
        if title:
            query = query.where(Task.title.contains(title))
        if status:
            query = query.where(Task.status == status)
        if priority:
            query = query.where(Task.priority == priority)
        if assignee_id:
            query = query.where(Task.assignee_id == assignee_id)
        result = await self.session.scalars(query)
        return result.all()