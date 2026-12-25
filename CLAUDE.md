# KnowFlow

KnowFlow is a multi-tenant document knowledge platform. Organizations upload documents, organize them, search them in natural language, and ask questions answered by an AI assistant that cites its sources.

It is a **portfolio project** meant to demonstrate backend and AI engineering. It is built in stages, and each stage ends in something that works on its own.

## Current status

**Stage:** 1, Backend foundation (not started)
**Done so far:** repository and project docs only, no application code
**Next step:** scaffold the FastAPI app with Docker Compose and PostgreSQL

Development moves between several PCs through git, so this file is the only shared memory. After finishing a piece of work, update this section, tick the roadmap boxes, and record any lasting choice under Decisions, in the same commit as the code.

## Working rules

- Build the stages in order. Do not add features or dependencies from a later stage early.
- No AI code before Stage 3, and no chatbot before Stage 4.
- A stage is finished when its deliverable works and has been run, not when the code is written.
- Never commit secrets. Real values go in `.env` (ignored by git); every variable also gets a placeholder in `.env.example`.
- Change the database schema only through Alembic migrations.
- Everything needed to run the project must be in the repo, so a fresh clone works on another PC.

## Tech stack

| Area | Choice | From stage |
|---|---|---|
| API | Python, FastAPI | 1 |
| Database | PostgreSQL, SQLAlchemy 2.0 async, Alembic | 1 |
| Auth | JWT, RBAC permissions | 1 |
| Local environment | Docker Compose | 1 |
| File storage | MinIO | 2 |
| Background jobs | Celery + Redis | 2 |
| PDF extraction | PyMuPDF or pypdf (undecided) | 3 |
| Vector search | pgvector | 3 |
| Embedding model | undecided | 3 |
| LLM provider | undecided | 4 |

## Roadmap

### Stage 1: Backend foundation (no AI)
Deliverable: a working multi-user backend.
- [ ] FastAPI architecture
- [ ] Docker Compose
- [ ] PostgreSQL with SQLAlchemy 2.0 async
- [ ] Alembic migrations
- [ ] Users and organizations
- [ ] JWT authentication
- [ ] RBAC permissions

### Stage 2: Document management
Deliverable: users can upload, organize and manage documents.
- [ ] PDF, DOCX and TXT uploads
- [ ] MinIO object storage
- [ ] Document metadata
- [ ] Document versions
- [ ] Collections and folders
- [ ] Background processing with Celery + Redis
- [ ] Document processing status

### Stage 3: Introduce AI engineering
Deliverable: users can search documents using natural language.
- [ ] PDF text extraction
- [ ] Text cleaning and preprocessing
- [ ] Document chunking
- [ ] Embeddings
- [ ] Vector storage with pgvector
- [ ] Semantic similarity search

### Stage 4: RAG
Deliverable: a document-aware AI assistant.
- [ ] Accept a user question
- [ ] Retrieve relevant chunks
- [ ] Rank results
- [ ] Construct the LLM prompt
- [ ] Generate an answer
- [ ] Return source citations
- [ ] Handle questions without sufficient evidence

### Stage 5: Advanced AI engineering
Deliverable: an intelligent research system.
- [ ] Hybrid search (keyword + vector)
- [ ] Reranking
- [ ] Query rewriting
- [ ] Conversation memory
- [ ] Structured output with Pydantic
- [ ] Tool calling
- [ ] Document comparison
- [ ] AI evaluation and hallucination testing

### Stage 6: Production engineering
- [ ] Rate limiting
- [ ] LLM cost tracking
- [ ] Token usage monitoring
- [ ] Prompt injection protection
- [ ] Tenant isolation: audit and tests (queries should already be scoped by organization from Stage 1)
- [ ] AI observability
- [ ] Automated testing: full coverage in CI
- [ ] CI/CD and deployment

## Decisions

Record lasting choices here as `date: decision, reason`.

None yet.
