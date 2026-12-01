# P3 Todo API

<p>
  <strong>A learning-focused REST API for secure todo management.</strong><br>
  Built with FastAPI, SQLAlchemy, PostgreSQL, JWT authentication, and Alembic.
</p>

<p>
  <img alt="Python" src="https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-0.162+-009688?logo=fastapi&logoColor=white">
  <img alt="PostgreSQL" src="https://img.shields.io/badge/PostgreSQL-Database-4169E1?logo=postgresql&logoColor=white">
  <img alt="SQLAlchemy" src="https://img.shields.io/badge/SQLAlchemy-ORM-D71F00">
  <img alt="Status" src="https://img.shields.io/badge/Status-In%20Development-orange">
</p>

> [!IMPORTANT]
> This project is an active learning project and is not production-ready yet. It is designed to explore backend concepts while the implementation continues to evolve.

---

## Overview

P3 is a modular FastAPI backend for creating users, authenticating requests, and managing personal todo lists.

Each todo belongs to a user, so authenticated operations return or modify only the resources owned by the current account. The project also includes basic role-based protection for administrative todo operations.

## Features

- **User registration** with Pydantic request validation
- **JWT bearer authentication** using OAuth2 password flow
- **Password hashing** with bcrypt and Passlib
- **PostgreSQL persistence** through SQLAlchemy
- **Schema migrations** with Alembic
- **Complete todo CRUD** for authenticated users
- **User profile operations** for password and phone-number updates
- **Admin-only operations** for viewing and deleting todos across users
- **Automatic API documentation** powered by OpenAPI and Swagger UI

## Tech Stack

| Technology | Purpose |
|---|---|
| [FastAPI](https://fastapi.tiangolo.com/) | REST API framework and automatic documentation |
| [Pydantic](https://docs.pydantic.dev/) | Request models and data validation |
| [SQLAlchemy](https://www.sqlalchemy.org/) | Database models and ORM |
| [PostgreSQL](https://www.postgresql.org/) | Persistent relational database |
| [Alembic](https://alembic.sqlalchemy.org/) | Database migrations |
| [python-jose](https://python-jose.readthedocs.io/) | JWT creation and validation |
| [Passlib](https://passlib.readthedocs.io/) + bcrypt | Secure password hashing and verification |
| [pytest](https://docs.pytest.org/) | Automated testing |
| [uv](https://docs.astral.sh/uv/) | Python environment and dependency management |

## API at a Glance

| Area | Method | Endpoint | Description |
|---|---|---|---|
| System | `GET` | `/` | Basic API status response |
| System | `GET` | `/healthy` | Health check |
| Auth | `POST` | `/auth/` | Register a user |
| Auth | `POST` | `/auth/token` | Obtain a JWT access token |
| Todos | `GET` | `/todos/` | List the authenticated user's todos |
| Todos | `GET` | `/todos/{todo_id}` | Get one owned todo |
| Todos | `POST` | `/todos/` | Create a todo |
| Todos | `PUT` | `/todos/{todo_id}` | Replace an owned todo |
| Todos | `DELETE` | `/todos/{todo_id}` | Delete an owned todo |
| Users | `GET` | `/users/` | Get the authenticated user's profile |
| Users | `PUT` | `/users/change-password` | Change the password |
| Users | `PUT` | `/users/phone_number` | Update the phone number |
| Admin | `GET` | `/admin/todo` | List all todos |
| Admin | `DELETE` | `/admin/todo/{todo_id}` | Delete any todo |

> The interactive API reference is available at `/docs`, and the OpenAPI schema at `/openapi.json`.

## Getting Started

### Prerequisites

- Python **3.14** or newer
- [PostgreSQL](https://www.postgresql.org/download/) running locally or remotely
- [uv](https://docs.astral.sh/uv/getting-started/installation/)

### 1. Clone the project

```bash
git clone <your-repository-url>
cd P3
```

### 2. Install dependencies

```bash
uv sync
```

### 3. Create the PostgreSQL database

Using `psql`, create a database named `python`:

```sql
CREATE DATABASE python;
```

You can use a database with another name, but you must update the connection URL consistently.

### 4. Configure environment variables

Create a local `.env` file from the example:

```bash
cp .env.example .env
```

Set the connection string and a private JWT signing key in `.env`:

```dotenv
DATABASE_URL=postgresql://USERNAME:PASSWORD@localhost:5432/python
DATABASE_URL_TEST=postgresql://USERNAME:PASSWORD@localhost:5432/python_test
SECRET_KEY=your-generated-random-secret
```

Generate a signing key with:

```bash
uv run python -c "import secrets; print(secrets.token_hex(32))"
```

Keep `.env` private; it is ignored by Git. Use a separate, disposable database for `DATABASE_URL_TEST`; tests create tables in that database. Never point it at production. Generate a different signing key for each environment.

### 5. Apply migrations

```bash
uv run alembic upgrade head
```

The application also calls `Base.metadata.create_all(...)` at startup, which is useful for learning and local development. Alembic remains the recommended source of truth for maintaining database schema changes.

### 6. Run the API

```bash
uv run fastapi dev src/p3/main.py
```

Open the following addresses:

- API: [http://127.0.0.1:8000](http://127.0.0.1:8000)
- Swagger UI: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- Health check: [http://127.0.0.1:8000/healthy](http://127.0.0.1:8000/healthy)

## Using the API

### Register a user

```bash
curl -X POST "http://127.0.0.1:8000/auth/" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "memelionpro",
    "email": "memeli@email.com",
    "first_name": "Memeli",
    "last_name": "Black",
    "password": "a-secure-password",
    "role": "user",
    "phone_number": "800 100 1234"
  }'
```

### Obtain an access token

```bash
curl -X POST "http://127.0.0.1:8000/auth/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=memelionpro&password=a-secure-password"
```

Copy the `access_token` from the response and use it as a bearer token:

```bash
curl "http://127.0.0.1:8000/todos/" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Create a todo

```bash
curl -X POST "http://127.0.0.1:8000/todos/" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Learn FastAPI",
    "description": "Build and test the todo API",
    "priority": 3,
    "complete": false
  }'
```

## Data Model

### User

| Field | Description |
|---|---|
| `id` | Primary key |
| `email` | Unique email address |
| `username` | Unique login name |
| `first_name` | First name |
| `last_name` | Last name |
| `hashed_password` | bcrypt password hash |
| `is_active` | Active account flag |
| `role` | Account role, such as `user` or `admin` |
| `phone_number` | Optional phone number |

### Todo

| Field | Description |
|---|---|
| `id` | Primary key |
| `title` | Todo title |
| `description` | Todo details |
| `priority` | Priority value between 1 and 5 |
| `complete` | Completion status |
| `owner_id` | Foreign key to the owning user |

## Project Structure

```text
P3/
├── alembic/
│   ├── versions/          # Database migration revisions
│   ├── env.py             # Alembic runtime configuration
│   └── script.py.mako
├── src/p3/
│   ├── database/
│   │   └── db.py          # Engine, sessions, and base model
│   ├── models/
│   │   └── todos.py       # SQLAlchemy and Pydantic models
│   ├── routers/
│   │   ├── admin.py       # Administrative operations
│   │   ├── auth.py        # Registration and JWT login
│   │   ├── todos.py       # User todo CRUD
│   │   └── users.py       # Profile operations
│   └── main.py            # FastAPI application entry point
├── test/
│   ├── test_example.py    # Learning and fixture examples
│   └── test_main.py       # API health test
├── alembic.ini
├── pyproject.toml
└── uv.lock
```

## Running Tests

Run the test suite from the project root:

```bash
uv run pytest
```

The current suite includes basic pytest examples and a health endpoint test. Adding database fixtures, authentication tests, authorization tests, and isolated CRUD tests are important next steps.

## Development Notes

- Admin access requires the JWT payload role to be `admin`.
- Todo operations are filtered by `owner_id`, preventing one user from reading or updating another user's todo by ID.
- Passwords are never stored directly; the API stores and verifies bcrypt hashes.
- The project currently needs environment-variable configuration instead of hard-coded database URLs and JWT secrets.
- A migration exists for the `phone_number` column; initial tables are also created automatically on startup.

## Roadmap

- [ ] Move database URLs and JWT settings to environment variables
- [ ] Add refresh tokens and a logout strategy
- [ ] Strengthen test coverage with isolated PostgreSQL fixtures
- [ ] Add pagination and todo filtering
- [ ] Add Docker and Docker Compose support
- [ ] Improve role management and authorization
- [ ] Add logging and centralized error handling
- [ ] Add CI workflows for tests and migrations
- [ ] Continue documenting the project as features are added

## Contributing

Contributions are welcome while the project is in learning mode.

1. Create a focused branch.
2. Keep changes small and easy to understand.
3. Add or update tests for behavior changes.
4. Verify migrations and API endpoints locally.
5. Open a pull request with a clear description.

## Author

Created by **Emiliano Urzúa Loera** while learning backend development with FastAPI and Python.