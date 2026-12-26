# KnowFlow

A multi-tenant document knowledge platform: upload documents, organize them, search them in natural language, and ask questions answered with source citations.

**Status:** early development, Stage 1 of 6 (backend foundation).

| Stage | Result |
|---|---|
| 1. Backend foundation | Multi-user backend with organizations, JWT auth and RBAC |
| 2. Document management | Upload, organize and version documents |
| 3. Semantic search | Search documents using natural language |
| 4. RAG | AI assistant that answers from documents and cites sources |
| 5. Advanced AI | Hybrid search, reranking, memory, tool calling, evaluation |
| 6. Production | Rate limiting, cost tracking, observability, CI/CD |

Built with FastAPI, PostgreSQL, SQLAlchemy and Docker. The detailed roadmap and progress are in [CLAUDE.md](CLAUDE.md).


docker compose up --build
docker compose logs -f api   # watch API logs
docker compose down          # stop, keep data
docker compose down -v       # stop and DELETE all database data
uv run alembic upgrade head  # apply database migrations
uv run alembic revision --autogenerate -m "create users"   # write the migration
uv run alembic upgrade head                                # apply it
uv run alembic downgrade -1                                # undo the last one
uv add --dev pytest pytest-asyncio
uv run pytest -v