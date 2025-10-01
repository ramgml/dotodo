from contextlib import asynccontextmanager

from fastapi import FastAPI, APIRouter

from app.db import db_manager


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        await db_manager.init_db()
        yield
    finally:
        await db_manager.close_db()


app = FastAPI(lifespan=lifespan)

router = APIRouter(prefix="")

app.include_router(router=router)
