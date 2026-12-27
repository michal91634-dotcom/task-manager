from sqlalchemy import select

from app.models import Comment

class CommentRepository:
    def __init__(self, session):
        self.session = session

    async def add(self, comment):
        self.session.add(comment)
        await self.session.commit()
        return comment

    async def get_by_task(self, task_id):
        result = await self.session.scalars(select(Comment).where(Comment.task_id == task_id))
        return result.all()