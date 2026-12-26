from sqlalchemy import text

from app.dependencies.database import SessionLocal


async def test_ready(client):
    response = await client.get("/health/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


async def test_uses_test_database(client):
    async with SessionLocal() as session:
        name = await session.scalar(text("SELECT current_database()"))

    assert name.endswith("_test")