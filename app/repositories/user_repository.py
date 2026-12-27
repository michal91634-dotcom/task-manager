from sqlalchemy import select, update

from app.models import Comment, Task, User


class UserRepository:
    def __init__(self, session):
        self.session = session

    async def get_by_username(self, username):
        return await self.session.scalar(select(User).where(User.username == username))

    async def add(self, user):
        self.session.add(user)
        await self.session.commit()
        return user

    async def get_all(self):
        result = await self.session.scalars(select(User))
        return result.all()

    async def get_by_id(self, user_id):
       return await self.session.get(User, user_id)

    async def save(self):
        await self.session.commit()

    async def delete(self, user):
        await self.session.execute(update(Task).where(Task.assignee_id == user.id).values(assignee_id=None))
        await self.session.execute(update(Comment).where(Comment.author_id == user.id).values(author_id=None))
        await self.session.delete(user)
        await self.session.commit()