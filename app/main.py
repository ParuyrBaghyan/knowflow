from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Depends
from app.dependencies.database import engine
from app.routers import health


def log_request(req: Request):
    print(f"{req.method} / {req.url.path}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    await engine.dispose()


app = FastAPI(
    lifespan=lifespan,
    dependencies=[Depends(log_request)],
    title="KnowFlow API",
    description="Workspace management",
    version="1.0.0",
    contact={"name": "Pro", "email": "test@gmail.com"},
)


app.include_router(health.router)
