from fastapi import HTTPException

from app.models import Project


class ProjectService:
    def __init__(self, repository):
        self.repository = repository

    async def get_all(self):
        return await self.repository.get_all()

    async def create(self, data):
        if await self.repository.get_by_name(data.name):
            raise HTTPException(status_code=409, detail="Project name already exists")
        project = Project(name=data.name, description=data.description)
        return await self.repository.add(project)