# TaskFlow API

TaskFlow is an asynchronous REST API for managing projects and tasks in a collaborative workspace. It provides user registration and JWT authentication, project membership-based access control, project CRUD operations, and task management.

**Status:** Active development. Project CRUD and task creation, listing and retrieval are implemented. Task updates, deletion, assignment, filtering, automated tests and deployment are planned.

## Tech Stack

| Technology | Purpose |
| --- | --- |
| Python | Application development |
| FastAPI | REST API and interactive OpenAPI documentation |
| PostgreSQL | Relational data storage |
| SQLAlchemy | Asynchronous ORM and database transactions |
| asyncpg | Asynchronous PostgreSQL driver |
| Alembic | Database schema migrations |
| Pydantic | Request validation and response serialization |
| PyJWT | JWT access tokens (HS256) |
| pwdlib / Argon2id | Password hashing |
| Uvicorn | ASGI server |
| uv | Dependency and environment management |

## Features

- User registration with validated input and hashed passwords.
- Login with JWT access tokens and authenticated user profiles.
- Project creation, listing, retrieval, partial updates and deletion.
- Project membership-based access control with owner and member roles.
- Atomic creation of a project and its owner membership using one database transaction.
- Offset-based pagination with deterministic ordering and validated query parameters.
- Cascade deletion of project memberships and tasks through PostgreSQL foreign keys and ORM configuration.
- Task creation and retrieval within a specific project, including status, priority and optional deadlines.

## Getting Started

### Prerequisites

- Python 3.14, as specified in `.python-version`.
- [uv](https://docs.astral.sh/uv/) installed.
- A running PostgreSQL server and an empty database for local development.

### 1. Install dependencies

Clone the repository and install the dependencies.

```bash
git clone https://github.com/shaurma314/taskflow-api.git
cd taskflow-api
uv sync
```

### 2. Configure environment variables

Copy `.env.example` to `.env` in the repository root.

PowerShell:

```powershell
Copy-Item .env.example .env
```

Bash:

```bash
cp .env.example .env
```

Set the PostgreSQL connection and JWT settings in `.env`.

```dotenv
DB_HOST=localhost
DB_PORT=5432
DB_NAME=taskflow_db
DB_USER=postgres
DB_PASSWORD=your_local_database_password
SECRET_KEY=replace_with_a_random_secret
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Generate a random JWT signing secret:

```bash
uv run python -c "import secrets; print(secrets.token_hex(32))"
```

Keep `.env`, actual credentials, access tokens and database backups out of version control.

### 3. Apply database migrations

Create the configured database in PostgreSQL if it does not exist, then run:

```bash
uv run alembic upgrade head
uv run alembic current
uv run alembic check
```

### 4. Run the API

```bash
uv run uvicorn main:app --reload
```

- API: <http://127.0.0.1:8000>
- Swagger UI: <http://127.0.0.1:8000/docs>
- ReDoc: <http://127.0.0.1:8000/redoc>

The `--reload` option is intended for local development.

## API Endpoints

### Health and authentication

| Method | Endpoint | Description | Auth required |
| --- | --- | --- | --- |
| GET | `/health` | Application health check | No |
| GET | `/health/db` | Database connectivity check | No |
| POST | `/auth/register` | Register a new user | No |
| POST | `/auth/login` | Obtain a JWT access token | No |
| GET | `/users/me` | Retrieve the authenticated user's profile | Yes |

### Projects

| Method | Endpoint | Description | Access |
| --- | --- | --- | --- |
| POST | `/projects/` | Create a project | Authenticated user |
| GET | `/projects/` | List accessible projects | Project membership |
| GET | `/projects/{project_id}` | Retrieve a project | Project membership |
| PATCH | `/projects/{project_id}` | Partially update a project | Owner |
| DELETE | `/projects/{project_id}` | Delete a project | Owner |

### Tasks

| Method | Endpoint | Description | Access |
| --- | --- | --- | --- |
| POST | `/projects/{project_id}/tasks/` | Create a task in a project | Project membership |
| GET | `/projects/{project_id}/tasks/` | List tasks in a project | Project membership |
| GET | `/projects/{project_id}/tasks/{task_id}` | Retrieve a task in a project | Project membership |

Task endpoints require authentication. Task updates, deletion and assignee management are in development.

## Example Workflow

### 1. Register and log in

Send a JSON request to `POST /auth/register`:

```json
{
  "username": "demo_user",
  "email": "demo@example.com",
  "password": "example_password_123"
}
```

Then send the email and password to `POST /auth/login`. The response contains an `access_token` and `token_type`.

In Swagger UI, click **Authorize** and paste the access token. For direct HTTP requests, include:

```http
Authorization: Bearer <access_token>
```

### 2. Create a project

`POST /projects/`

```json
{
  "name": "Backend learning",
  "description": "Track development tasks"
}
```

The authenticated creator becomes the project owner.

### 3. Create a task

`POST /projects/{project_id}/tasks/`

Replace `{project_id}` with the ID returned by project creation.

```json
{
  "title": "Implement task filtering",
  "description": "Add status and priority filters",
  "status": "todo",
  "priority": "medium"
}
```

Supported task statuses are `todo` (default), `in_progress` and `done`.

Supported priorities are `low`, `medium` (default) and `high`.

The project ID comes from the URL. You can include an optional ISO 8601 `deadline`, for example `2026-12-31T12:00:00Z`. New tasks are created unassigned and return `assignee_id: null`.

### 4. List resources with pagination

```http
GET /projects/?limit=10&offset=0
GET /projects/{project_id}/tasks/?limit=10&offset=0
```

Both lists are ordered by ascending ID. The default page size is 10, the maximum is 100, and the offset must be non-negative. An empty page returns `200 OK` with `[]`.

## Project Structure

```text
taskflow-api/
├── alembic/          # Database migrations
├── core/             # Password hashing and JWT utilities
├── dependencies/     # Authentication dependencies
├── models/           # SQLAlchemy ORM models
├── routers/          # FastAPI endpoints
├── schemas/          # Pydantic models
├── connection.py     # Async engine and database session dependency
├── main.py           # FastAPI application entry point
├── alembic.ini       # Migration configuration
├── .env.example      # Environment configuration template
├── pyproject.toml    # Project dependencies and configuration
├── uv.lock          # Locked dependency versions
└── README.md
```

## Database Design

The core entities are `User`, `Project`, `ProjectMember` and `Task`.

- Users and projects have a many-to-many relationship through `ProjectMember`.
- `ProjectMember` uses a composite primary key (`user_id`, `project_id`) and stores the user's role within that project.
- A project can contain multiple tasks. Each task belongs to one project and may have an assigned user.
- Deleting a project is configured to cascade to its tasks and membership records without deleting the users themselves.

## Security and Validation

- Passwords are hashed using Argon2id and are not included in public response models.
- JWT signatures and expiration are checked before protected endpoints are executed.
- Authenticated users are loaded from the database, so a valid token alone is insufficient if the user no longer exists.
- Project and task access is scoped to the authenticated user's project membership. Nested task queries are also scoped to the requested project ID.
- Inaccessible projects or tasks return `404` in the implemented resource access checks.
- Pydantic validates request data, including task status and priority values.

The project is a learning and portfolio application under active development, not a production-hardened service. Security and edge-case testing remain ongoing.

## Development and Testing

Local checks against PostgreSQL cover migrations, authentication, project CRUD, task creation and retrieval, pagination, membership checks and cascade deletion. An automated test suite is planned.

When changing ORM columns or constraints, generate and review an Alembic revision before applying it:

```bash
uv run alembic revision --autogenerate -m "describe schema change"
uv run alembic upgrade head
uv run alembic check
```

## Roadmap

- [x] Relational database models and migrations
- [x] User registration, password hashing and JWT authentication
- [x] Project CRUD and pagination
- [x] Project cascade-delete configuration
- [x] Task creation, listing and detail retrieval
- [ ] Complete task CRUD and assignee management
- [ ] Task filtering, sorting and query optimization
- [ ] Expanded role-based access control
- [ ] Service-layer architecture and refactoring
- [ ] Automated integration tests with pytest and HTTPX
- [ ] Docker and Docker Compose
- [ ] CI/CD and deployment
