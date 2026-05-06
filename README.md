# CollabTask API

A collaborative task management backend built with **FastAPI**, featuring role-based access control, notifications, audit logging, file attachments, Docker support, and PostgreSQL integration.

---

# Overview

CollabTask API is a backend service designed for team collaboration and project management.

The system allows users to:

- create projects
- manage tasks
- assign team members
- upload files
- leave comments
- receive notifications
- track actions through audit logs

The application follows modern backend development practices and is fully containerized using Docker.

---

# Tech Stack

| Technology | Description |
|---|---|
| Python 3.12 | Main programming language |
| FastAPI | Backend framework |
| PostgreSQL | Relational database |
| SQLAlchemy | ORM |
| Alembic | Database migrations |
| Pydantic | Data validation |
| JWT | Authentication |
| Passlib + bcrypt | Password hashing |
| Docker | Containerization |
| Pytest | Automated testing |

---

# Features

## Authentication

- User registration
- User login
- JWT token authentication
- Password hashing with bcrypt
- Protected routes using Bearer token

---

## Role-Based Access Control (RBAC)

Project roles:

- `owner`
- `admin`
- `member`

Permissions are validated through FastAPI dependencies.

---

## Projects

- Create project
- Update project
- Delete project
- View user's projects

---

## Tasks

- Create tasks
- Update tasks
- Delete tasks
- Assign users
- Task status tracking:
  - `todo`
  - `in_progress`
  - `done`
- Task priorities:
  - `low`
  - `medium`
  - `high`
- Filtering
- Sorting
- Pagination

---

## Comments

- Add comments to tasks
- Get task comments
- Delete comments
- Automatic notifications for participants

---

## File Attachments

- Upload files to tasks
- Store files locally in `uploads/`
- Delete files from database and filesystem

---

## Notifications

- Task assignment notifications
- Comment notifications
- Mark notifications as read

---

## Audit Logs

Tracks user actions:

- `create`
- `update`
- `delete`

Stored data includes:

- user ID
- entity type
- entity ID
- action timestamp

---

# Running with Docker

## 1. Clone repository

```bash
git clone <your-repository-url>
cd collabtask_api
```

---

## 2. Create `.env` file

Create `.env` in project root:

```env
PROJECT_NAME=CollabTask API

DATABASE_URL=postgresql://user:password@db:5432/collabtask

POSTGRES_USER=user
POSTGRES_PASSWORD=password

SECRET_KEY=your_super_secret_key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

---

## 3. Start application

```bash
docker compose up --build
```

---

## 4. Open application

API:

```text
http://localhost:8000
```

Swagger UI:

```text
http://localhost:8000/docs
```

ReDoc:

```text
http://localhost:8000/redoc
```

---

# Database Migrations

## Create migration

```bash
docker compose exec app alembic revision --autogenerate -m "migration_name"
```

## Apply migrations

```bash
docker compose exec app alembic upgrade head
```

## Current migration

```bash
docker compose exec app alembic current
```

---

# Running Tests

## Run all tests

```bash
docker compose exec app pytest
```

Current test coverage includes:

- authentication
- login flow
- project creation
- task creation

Example result:

```text
3 passed
```

---

# Project Structure

```text
collabtask_api/
│
├── app/
│   ├── core/           # config, database, security
│   ├── dependencies/   # auth & RBAC
│   ├── models/         # SQLAlchemy models
│   ├── routers/        # API routes
│   ├── schemas/        # Pydantic schemas
│   └── main.py         # FastAPI entrypoint
│
├── alembic/            # database migrations
├── tests/              # pytest tests
├── uploads/            # uploaded files
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env
└── README.md
```

---

# Authentication

Protected endpoints require JWT Bearer token.

Example:

```http
Authorization: Bearer <your_token>
```

Login endpoint:

```http
POST /auth/login
```

---

# API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/auth/register` | Register user |
| POST | `/auth/login` | Login |
| GET | `/auth/me` | Current user |
| GET | `/projects/my` | User projects |
| POST | `/projects/` | Create project |
| PUT | `/projects/{id}` | Update project |
| DELETE | `/projects/{id}` | Delete project |
| POST | `/projects/{id}/members` | Add member |
| GET | `/projects/{id}/members` | Get members |
| POST | `/projects/{id}/tasks` | Create task |
| GET | `/projects/{id}/tasks` | Get tasks |
| PUT | `/projects/{id}/tasks/{task_id}` | Update task |
| DELETE | `/projects/{id}/tasks/{task_id}` | Delete task |
| POST | `/projects/{id}/tasks/{task_id}/comments` | Add comment |
| POST | `/projects/{id}/tasks/{task_id}/files` | Upload file |
| GET | `/notifications/my` | Get notifications |

---

# Architecture Notes

- Layered architecture
- Dependency Injection with FastAPI
- RBAC via dependencies
- SQLAlchemy relationships
- Docker-ready environment
- PostgreSQL persistent storage
- Modular scalable structure

---

# Security

- Password hashing with bcrypt
- JWT authentication
- Environment variable isolation
- `.gitignore` protection for sensitive files

---

# Future Improvements

- Full unit and integration test suite
- Redis caching
- Background tasks
- WebSocket notifications
- Async SQLAlchemy
- CI/CD pipeline
- AWS S3 file storage
- Refresh tokens
- Rate limiting

---

# Author

Developed by Kyrylo Hlushkin as a backend project demonstrating:

- API architecture
- authentication systems
- RBAC
- database design
- Docker containerization
- scalable backend development
