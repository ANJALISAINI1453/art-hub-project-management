# ARTH Project Management Platform

A Jira/Trello-inspired project management platform built for the ARTH Full Stack Engineer assignment.

## Stack

- Backend: Python + FastAPI
- Frontend: React.js + Vite
- Database: PostgreSQL
- ORM: SQLAlchemy
- Migrations: Alembic
- Authentication: JWT + bcrypt
- API client: Axios
- Testing: Pytest
- Containerization: Docker + Docker Compose
- CI: GitHub Actions

## Mandatory assignment coverage

- JWT registration/login/logout and protected APIs
- Project CRUD
- Project membership management
- Task CRUD
- Search, status filter, priority filter and pagination
- Centralized Policy-Based Access Control (PBAC)
- Dashboard statistics
- Responsive UI with validation, loading, empty and error states
- REST APIs with Swagger/OpenAPI
- SQLAlchemy relational schema + Alembic migration
- Docker and Docker Compose
- Automated backend smoke test
- `.env.example`
- CI workflow

## PBAC

RBAC is intentionally not used.

The dedicated `backend/app/authorization/policy_engine.py` exposes:

`authorize(user, action, resource)`

Implemented policies:

1. Project visibility: member only
2. Project update: owner only
3. Project delete: owner only
4. Task creation: project member only
5. Task update: creator OR assignee
6. Task delete: status Todo AND project owner
7. Task completion: assignee exists AND title/description are complete

## Run with Docker

From the project root:

```bash
docker compose up --build
```

Then open:

- Frontend: http://localhost:5173
- API: http://localhost:8000
- Swagger: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Local development

### Backend

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Set `DATABASE_URL` and other variables from `.env.example`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Set `VITE_API_URL=http://localhost:8000/api`.

## Database migrations

The Docker backend automatically runs:

```bash
alembic upgrade head
```

Migration files live under `backend/alembic/versions`.

## API overview

Authentication:
- POST `/api/auth/register`
- POST `/api/auth/login`
- POST `/api/auth/logout`
- GET `/api/auth/me`

Projects:
- POST `/api/projects`
- GET `/api/projects`
- GET `/api/projects/{id}`
- PUT `/api/projects/{id}`
- DELETE `/api/projects/{id}`

Members:
- POST `/api/projects/{id}/members`
- GET `/api/projects/{id}/members`
- DELETE `/api/projects/{id}/members/{user_id}`

Tasks:
- POST `/api/projects/{id}/tasks`
- GET `/api/projects/{id}/tasks`
- GET `/api/tasks`
- GET `/api/tasks/{id}`
- PUT `/api/tasks/{id}`
- PATCH `/api/tasks/{id}`
- DELETE `/api/tasks/{id}`

Dashboard:
- GET `/api/dashboard/stats`

## Dashboard definitions

- Active Projects: projects with at least one task not marked Completed.
- Pending Tasks: tasks whose status is not Completed.

## Assignment trade-offs

- JWT access tokens are intentionally short-lived and logout clears the client token. A server-side revocation list is not included in this lightweight version.
- The frontend uses a simple local token store for assignment practicality; backend PBAC remains the source of truth.
- Docker Compose uses a persistent PostgreSQL volume.
- Task assignees must be project members to prevent inconsistent relationships.

## Git history

The repository is structured for meaningful commits such as:
- Initialize project
- Implement authentication
- Implement centralized PBAC
- Add project APIs
- Add task APIs
- Develop React frontend
- Configure Docker
- Add tests
- Update documentation

## Important

AI-assisted development is permitted by the assignment, but you should understand the implementation and be able to explain the architecture, PBAC policies, database design, Docker setup, and trade-offs during review.
