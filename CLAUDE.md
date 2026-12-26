# KnowFlow

KnowFlow is a multi-tenant document knowledge platform. Organizations upload documents, organize them in workspaces, search them in natural language, and ask questions answered by an AI assistant that cites its sources.

It is a **portfolio project** meant to demonstrate backend and AI engineering. It is built in stages, and each stage ends in something that works on its own.

**Contents:** [Current status](#current-status) · [Working rules](#working-rules) · [Tech stack](#tech-stack) · [How the product works](#how-the-product-works) · [Data model](#data-model) · [Roles and permissions](#roles-and-permissions) · [Code structure](#code-structure) · [Build order](#build-order) · [Decisions](#decisions)

## Current status

**Stage:** 1, Backend foundation (in progress)
**Done so far:** the app and PostgreSQL run in Docker Compose with health checks; Alembic is set up for the async engine (no migrations yet)
**Next step:** Step 1.2, set up pytest with a separate test database

Development moves between several PCs through git, so this file is the only shared memory. After finishing a piece of work, update this section, tick the boxes under Build order, and record any lasting choice under Decisions, in the same commit as the code.

## Working rules

- Build the stages and steps in order. Do not add features or dependencies from a later stage early.
- No AI code before Stage 3, and no chatbot before Stage 4.
- A step is finished when its "Done when" check has been run and passes, not when the code is written.
- Never commit secrets. Real values go in `.env` (ignored by git); every variable also gets a placeholder in `.env.example`.
- Change the database schema only through Alembic migrations.
- Every query for tenant data filters by `organization_id`, from the first tenant table onward.
- Everything needed to run the project must be in the repo, so a fresh clone works on another PC.

## Tech stack

| Area | Choice | From stage |
|---|---|---|
| API | Python 3.14, FastAPI, uv for packages | 1 |
| Database | PostgreSQL, SQLAlchemy 2.0 async, Alembic | 1 |
| Auth | JWT, RBAC permissions | 1 |
| Local environment | Docker Compose | 1 |
| Tests | pytest | 1 |
| File storage | MinIO | 2 |
| Background jobs | Celery + Redis | 2 |
| PDF extraction | PyMuPDF or pypdf (undecided) | 3 |
| Vector search | pgvector | 3 |
| Embedding model | undecided | 3 |
| LLM provider | undecided | 4 |

## How the product works

The path of one customer through the finished product. The build order follows the same path.

1. **Register:** a person creates an account and logs in.
2. **Create an organization:** they become its owner.
3. **Invite people:** the owner invites teammates by email and gives each a role.
4. **Create workspaces:** the organization splits its work into spaces such as "Legal" or "HR", and adds members to each.
5. **Upload documents:** members upload files to a workspace and sort them into collections.
6. **Processing:** a background job extracts the text and prepares it for search.
7. **Search:** members find passages by meaning, only in workspaces they can access.
8. **Ask:** the assistant answers from those documents and cites them, or says it lacks evidence.

## Data model

```text
User ──< OrganizationMember >── Organization
  │                                  │
  │                                  ├──< Invitation
  │                                  │
  └──< WorkspaceMember >───────── Workspace
                                     │
                                     ├──< Collection (can be nested)
                                     │
                                     └──< Document ──< DocumentVersion ──< Chunk
```

`──<` means "has many".

| Entity | Purpose | Main fields | Stage |
|---|---|---|---|
| User | A person's account, shared across organizations | email (unique), password_hash, full_name, is_active | 1 |
| RefreshToken | Keeps a login alive and allows logout | user_id, token_hash, expires_at, revoked_at | 1 |
| Organization | The tenant: the boundary no data crosses | name, slug (unique) | 1 |
| OrganizationMember | Puts a user in an organization | organization_id, user_id, role | 1 |
| Invitation | A pending invite | organization_id, email, role, token_hash, expires_at, accepted_at | 1 |
| Workspace | A team or project space | organization_id, name, description | 1 |
| WorkspaceMember | Gives a user access to a workspace | organization_id, workspace_id, user_id, role | 1 |
| Collection | A folder inside a workspace | organization_id, workspace_id, parent_id, name | 2 |
| Document | The logical document | organization_id, workspace_id, collection_id, title, created_by | 2 |
| DocumentVersion | One uploaded file | organization_id, document_id, version_number, storage_key, mime_type, size, status | 2 |
| Chunk | A searchable piece of text | organization_id, workspace_id, document_version_id, content, page_number, embedding | 3 |

Every table has a UUID `id` and a `created_at`; tables whose rows change also have `updated_at`.

## Roles and permissions

A user has one role per organization, and one role in each workspace they are added to.

| Organization role | Can do |
|---|---|
| owner | Everything, including deleting the organization and managing owners |
| admin | Invite and manage members, create and manage every workspace |
| member | Open only the workspaces they were added to |

| Workspace role | Can do |
|---|---|
| manager | Edit the workspace, manage its members, everything an editor can do |
| editor | Upload, edit and delete documents and collections |
| viewer | Read, search and ask questions |

- Owners and admins act as manager in every workspace of their organization.
- An organization always keeps at least one owner.
- Return 404, not 403, when the user is not in the organization or workspace, so its existence is not revealed. Return 403 when they are in it but their role is too low.

## Code structure

The target layout. Create each file when its step needs it, not before.

```text
app/
  main.py            app creation, router registration
  core/              settings, security (hashing, JWT), permissions
  dependencies/      database session, current user, tenant access checks
  models/            SQLAlchemy models, one file per entity
  schemas/           Pydantic request and response models
  routers/           HTTP endpoints: validate input, call a service, return
  services/          business rules and queries
  workers/           Celery tasks (Stage 2)
migrations/          Alembic
tests/
docker-compose.yml
.env.example
```

Resources are nested so the tenant is always explicit in the URL:
`/api/v1/organizations/{organization_id}/workspaces/{workspace_id}/documents`

## Build order

For each feature work in this order: **model → migration → schemas → service → router → tests**.

### Stage 1: Backend foundation (no AI)
Deliverable: a working multi-user backend.

**Step 1.1: Make the app start**
- [X] Fix `pool_per_ping` to `pool_pre_ping` in `app/dependencies/database.py`
- [X] Use absolute imports (`from app.core.setting import settings`) so the app runs from the repo root
- [X] Remove `sqlmodel`, which is unused; the models use SQLAlchemy directly
- [X] Docker Compose with PostgreSQL, then the API itself
- [X] `.env.example` with a placeholder `DATABASE_URL`
- [X] `GET /health`, which also checks the database
- [X] Setup commands in `README.md`

Done when: a fresh clone starts by following the README, and `/health` returns 200.

**Step 1.2: Migrations**
- [X] Set up Alembic for the async engine
- [X] Remove `Base.metadata.create_all` from `app/main.py`
- [X] Set up pytest with a separate test database

Done when: `alembic upgrade head` runs on an empty database, and a first test passes.

**Step 1.3: Users and authentication**
- [ ] User and RefreshToken models
- [ ] Register, with a hashed password
- [ ] Login, returning a short-lived access token and a refresh token
- [ ] Refresh (each refresh token works once) and logout
- [ ] `get_current_user` dependency
- [ ] View and update own profile

Endpoints: `POST /auth/register`, `/auth/login`, `/auth/refresh`, `/auth/logout`; `GET` and `PATCH /users/me`

Done when: a user can register, log in and read `/users/me`, and a missing, expired or revoked token gets 401.

**Step 1.4: Organizations**
- [ ] Organization and OrganizationMember models
- [ ] Create an organization; the creator becomes owner in the same transaction
- [ ] List only the organizations the user belongs to
- [ ] View, update and delete an organization
- [ ] Dependency that loads the user's membership from `organization_id`

Done when: a user in organization A gets 404 for every endpoint of organization B.

**Step 1.5: Organization members and permissions**
- [ ] Role to permission mapping in one place, and a `require_permission` dependency
- [ ] Invite by email; return the invite link in the API response, since there is no email sending yet
- [ ] Accept an invitation, only when logged in with the invited email
- [ ] List members, change a role, remove a member
- [ ] Protect the last owner from removal or demotion

Done when: tests cover each organization role against each action, allowed and denied.

**Step 1.6: Workspaces**
- [ ] Workspace and WorkspaceMember models
- [ ] Create, list, view, update and delete workspaces
- [ ] Add members (only people already in the organization), change roles, remove
- [ ] Workspace access check, including the automatic access of owners and admins
- [ ] Removing someone from the organization also removes them from its workspaces

Done when: a member sees only their own workspaces, an admin sees all of them, and the whole flow from register to workspace works through `/docs`.

### Stage 2: Document management
Deliverable: users can upload, organize and manage documents.

**Step 2.1: Collections**
- [ ] Create, rename, move and delete collections, nested inside a workspace

**Step 2.2: Uploads**
- [ ] MinIO in Docker Compose
- [ ] Upload PDF, DOCX and TXT, checking size and real file type
- [ ] Document metadata in PostgreSQL, file in MinIO
- [ ] List, download, move and delete documents

**Step 2.3: Versions**
- [ ] Upload a new version, list versions, download an older one

**Step 2.4: Background processing**
- [ ] Redis and a Celery worker in Docker Compose
- [ ] Status on each version: `pending → processing → ready` or `failed`
- [ ] Retry a failed version

Done when: an uploaded file reaches `ready` through the worker, and a viewer can download but not upload. The job only checks the file at this stage; text extraction arrives in Stage 3.

### Stage 3: Introduce AI engineering
Deliverable: users can search documents using natural language.

- [ ] 3.1 Text extraction from PDF, DOCX and TXT, keeping page numbers where they exist
- [ ] 3.2 Text cleaning and preprocessing
- [ ] 3.3 Document chunking
- [ ] 3.4 Embeddings, created in the worker
- [ ] 3.5 Vector storage with pgvector
- [ ] 3.6 Semantic search endpoint, limited to workspaces the user can access

Done when: a question worded differently from the document still finds the right passage, and never returns one from an inaccessible workspace.

### Stage 4: RAG
Deliverable: a document-aware AI assistant.

- [ ] 4.1 Accept a user question
- [ ] 4.2 Retrieve relevant chunks, using the Stage 3 search and its access rules
- [ ] 4.3 Rank results
- [ ] 4.4 Construct the LLM prompt
- [ ] 4.5 Generate an answer
- [ ] 4.6 Return source citations: document, version and page
- [ ] 4.7 Handle questions without sufficient evidence

Done when: answers cite passages that support them, and a question the documents do not cover is declined.

### Stage 5: Advanced AI engineering
Deliverable: an intelligent research system.

Evaluation comes first, so each later improvement can be measured.

- [ ] 5.1 AI evaluation and hallucination testing
- [ ] 5.2 Hybrid search (keyword + vector)
- [ ] 5.3 Reranking
- [ ] 5.4 Query rewriting
- [ ] 5.5 Conversation memory
- [ ] 5.6 Structured output with Pydantic
- [ ] 5.7 Tool calling
- [ ] 5.8 Document comparison

Done when: evaluation scores are recorded before and after each retrieval change.

### Stage 6: Production engineering
Deliverable: a deployed, monitored system.

- [ ] 6.1 Automated testing: full coverage in CI
- [ ] 6.2 Tenant isolation: audit and tests
- [ ] 6.3 Rate limiting
- [ ] 6.4 Token usage monitoring
- [ ] 6.5 LLM cost tracking
- [ ] 6.6 Prompt injection protection
- [ ] 6.7 AI observability
- [ ] 6.8 CI/CD and deployment

Done when: a push to `main` is tested and deployed automatically, and usage and cost are visible per organization.

## Decisions

Record lasting choices here as `date: decision, reason`.

- 2026-12-26: workspaces sit between organizations and documents, so access can be limited to a team or project.
- 2026-12-26: one user account can belong to several organizations, so roles live on the membership and not on the user.
