from contextlib import asynccontextmanager
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.engine.url import URL

from app.config import settings


def make_dsn() -> URL:
    dsn = URL.create(
        drivername="postgresql+asyncpg",
        username=settings.db.postgres_user,
        password=settings.db.postgres_password,
        host=settings.db.postgres_host,
        port=settings.db.postgres_port,
        database=settings.db.postgres_db,
    )
    return dsn


class Base(DeclarativeBase):
    pass


class DBManager:
    def __init__(
        self,
        pool_size=10,
        max_overflow=20,
        pool_pre_ping=True,
        pool_recycle=1800,
        echo=True,
    ):
        self.pool_size = pool_size
        self.max_overflow = max_overflow
        self.pool_pre_ping = pool_pre_ping
        self.pool_recycle = pool_recycle
        self.echo = echo

        self.engine = None
        self.async_session_maker = None
        self.dsn = make_dsn()

    async def init_db(self):
        self.engine = create_async_engine(
            self.dsn,
            pool_size=self.pool_size,
            max_overflow=self.max_overflow,
            pool_pre_ping=self.pool_pre_ping,
            pool_recycle=self.pool_recycle,
            echo=self.echo,
        )
        self.async_session_maker = async_sessionmaker(
            self.engine,
            expire_on_commit=False,
            class_=AsyncSession,
        )

    async def close_db(self):
        if self.engine:
            await self.engine.dispose()

    @asynccontextmanager
    async def get_session(self):
        if not self.async_session_maker:
            raise RuntimeError("Database not initialized")

        async with self.async_session_maker() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise
            finally:
                await session.close()


db_manager = DBManager()


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with db_manager.get_session() as session:
        yield session
