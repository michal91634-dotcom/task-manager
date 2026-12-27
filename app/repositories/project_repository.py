from sqlalchemy import select

from app.models import Project


class ProjectRepository:
    def __init__(self, session):
        self.session = session

    async def get_all(self):
        result = await self.session.scalars(select(Project))
        return result.all()

    async def add(self, project):
        self.session.add(project)
        await self.session.commit()
        return project

    async def get_by_name(self, name):
        return await self.session.scalar(select(Project).where(Project.name == name))

    async def get_by_id(self, project_id):
        return await self.session.get(Project, project_id)