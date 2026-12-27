from sqlalchemy import URL
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

url = URL.create(
    "mssql+aioodbc",
    host=r"(localdb)\MSSQLLocalDB",
    database="TaskManager",
    query={"driver": "ODBC Driver 17 for SQL Server"},
)

engine = create_async_engine(url)


class Base(DeclarativeBase):
    pass
SessionLocal = async_sessionmaker(engine, expire_on_commit=False)


async def get_session():
    async with SessionLocal() as session:
        yield session