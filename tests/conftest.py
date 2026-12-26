import os
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from dotenv import load_dotenv
from httpx import ASGITransport, AsyncClient

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

test_url = os.environ["TEST_DATABASE_URL"]
if not test_url.endswith("_test"):
    raise RuntimeError("TEST_DATABASE_URL must point to a database ending in _test")

# Must happen before anything from app is imported.
os.environ["DATABASE_URL"] = test_url

from app.dependencies.database import engine  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def migrate_database():
    command.upgrade(Config(ROOT / "alembic.ini"), "head")


@pytest.fixture(scope="session")
async def client(migrate_database):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
    await engine.dispose()