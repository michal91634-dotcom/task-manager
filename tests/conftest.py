import asyncio

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from app.database import Base, get_session
from app.main import app
from app.security import create_token

test_engine = create_async_engine("sqlite+aiosqlite:///./test.db", poolclass=NullPool)
TestSession = async_sessionmaker(test_engine, expire_on_commit=False)


async def get_test_session():
    async with TestSession() as session:
        yield session


async def reset_tables():
    async with test_engine.begin() as connection:
        await connection.run_sync(Base.metadata.drop_all)
        await connection.run_sync(Base.metadata.create_all)


@pytest.fixture
def client():
    asyncio.run(reset_tables())
    app.dependency_overrides[get_session] = get_test_session
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def admin():
    return {"Authorization": f"Bearer {create_token('michal', 'admin')}"}


@pytest.fixture
def developer():
    return {"Authorization": f"Bearer {create_token('ruti', 'developer')}"}