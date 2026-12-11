# Library App

REST API for managing books, readers, and book loans.

## Requirements

- Python 3.14 or newer
- [uv](https://docs.astral.sh/uv/)

## Setup

Install the project and its dependencies:

```bash
uv sync
```

Set a unique secret key of at least 32 characters. For example:

```bash
export LIBRARY_SECRET_KEY="$(uv run python -c 'import secrets; print(secrets.token_urlsafe(32))')"
```

The database defaults to SQLite at `library.db` in the current directory. To use
a different SQLAlchemy database URL, set `LIBRARY_DATABASE_URL`.

## Project structure

- `src/library/api` - FastAPI routes, schemas, dependency injection, and exception handling.
- `src/library/models` - SQLAlchemy database models and reader roles.
- `src/library/repositories` - Database queries and persistence operations.
- `src/library/services` - Business rules and application workflows.
- `src/library/security.py` - Password hashing and verification.
- `src/library/database.py` - Database engine and sessions.
- `src/library/config.py` - Environment-based configuration.
- `src/library/create_admin.py` - Command for creating an administrator or staff account.

The request flow is: **route -> service -> repository -> database model**.
Repositories should only access stored data, while services enforce business rules
and routes handle HTTP authorization and request/response formats.

## Project patterns

The project uses the following software design patterns:

- **Repository** - `BookRepository`, `ReaderRepository`, and `LoanRepository`
  isolate SQLAlchemy queries and persistence operations from business rules.
- **Service / domain service** - `BookService`, `ReaderService`, `LoanService`,
  and `AuthService` contain application workflows and business rules.
- **Dependency Injection** - FastAPI's `Depends` mechanism supplies database
  sessions, repositories, and services to routes.
- **Router / controller** - route modules in `src/library/api/routers` validate
  HTTP requests and delegate work to services.
- **DTO / request and response model** - Pydantic classes in
  `src/library/api/schemas.py` validate input and define response structures.
- **Domain model** - SQLAlchemy classes `Book`, `Reader`, and `Loan` represent
  domain data and database relationships.
- **Factory-like service wiring** - functions such as `get_book_service`,
  `get_reader_service`, and `get_loan_service` assemble service dependencies.
- **Exception mapping** - service exceptions are translated to HTTP status codes
  by the global handlers in `src/library/api/app.py`.
- **Role-Based Access Control (RBAC)** - `require_role` limits operations to
  `READER`, `LIBRARIAN`, or `ADMIN`.
- **Facade-like API** - HTTP routers provide a simple public interface over
  the application services and database.

The main architecture is a **layered architecture**:
`route -> service -> repository -> database model`. This keeps HTTP concerns,
business rules, and database access in separate layers. It is not yet a full
Domain-Driven Design or Clean Architecture implementation, but its structure is
compatible with those approaches and can be expanded as the project grows.

## UML and architecture diagrams

The diagrams for classes, components, API flows, loan states, entities, use cases,
and the planned multiple-copy model are in [docs/uml.md](docs/uml.md).

## API documentation

The running API exposes:

- Swagger UI: <http://127.0.0.1:8000/docs>
- ReDoc: <http://127.0.0.1:8000/redoc>
- OpenAPI JSON: <http://127.0.0.1:8000/openapi.json>

Swagger UI is the simplest manual test interface. Open `/docs`, run
`POST /auth/login`, and enter the returned bearer token using the `Authorize`
button.

### Main endpoints

| Method | Endpoint | Access | Purpose |
|---|---|---|---|
| `POST` | `/auth/login` | Anonymous | Obtain a bearer token |
| `GET` | `/me` | Authenticated | Return the current reader |
| `POST` | `/books` | Librarian | Create a book |
| `GET` | `/books` | Authenticated | List books |
| `GET` | `/books/{book_id}` | Authenticated | Get a book |
| `POST` | `/readers` | Admin | Create a reader |
| `GET` | `/readers` | Admin | List readers |
| `GET` | `/readers/{reader_id}` | Admin | Get a reader |
| `DELETE` | `/readers/{reader_id}` | Admin | Delete a reader |
| `POST` | `/loans` | Reader | Borrow a book |
| `POST` | `/loans/{loan_id}/return` | Reader | Return a loan |
| `GET` | `/loans/me` | Reader | List own loans |
| `GET` | `/loans` | Librarian or admin | List all loans |

Example login request:

```bash
curl -X POST http://127.0.0.1:8000/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=reader@example.com&password=password123"
```

Example authenticated request:

```bash
curl http://127.0.0.1:8000/books \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## Create an administrator

```bash
uv run python -m library.create_admin
```

The command prompts for the administrator email and password.

## Run the API

```bash
uv run library-app
```

The API is available at <http://127.0.0.1:8000>. Interactive API documentation
is at <http://127.0.0.1:8000/docs>.

## Run tests

```bash
uv run pytest
```

## TODO

- [ ] Add a health-check endpoint.
  - Return application and database status.
- [ ] Add continuous integration.
  - Run tests and Ruff on every commit and pull request.
- [ ] Add end-to-end workflow tests.
  - Cover login, borrowing, returning, role checks, and reader management.
- [ ] Improve error validation and handling.
  - Keep responses consistent for 400, 401, 403, 404, 409, and 422 statuses.
- [ ] Add application logging.
  - Log startup, authentication, borrowing, returns, and unexpected errors.
- [ ] Add security protection.
  - Configure CORS and security headers for the web interface.
  - Add rate limiting and brute-force protection to `/auth/login`.
- [ ] Add environment-specific configuration.
  - Separate test, development, and production settings and secrets.
- [ ] Add SQLite backup and restore procedures.
- [ ] Add detailed Swagger and ReDoc error responses.
- [ ] Add load and performance tests.
- [ ] Add Alembic database migrations.
  - Configure Alembic and its database URL.
  - Replace automatic `Base.metadata.create_all()` startup behavior with migration commands.
  - Add an initial migration for the current schema.
  - Document upgrade, rollback, and migration-generation commands.
- [ ] Migrate the regular database setup to MariaDB.
  - Back up the existing SQLite database and verify the migration data.
  - Add a MariaDB driver, for example `pymysql`, and a configurable SQLAlchemy URL.
  - Create a MariaDB database and dedicated application user with limited permissions.
  - Review SQL types and enum constraints for compatibility with MariaDB.
  - Export existing records and import them without losing IDs or relationships.
  - Run repository and API tests against MariaDB, including transactions and foreign keys.
  - Update Docker or environment configuration with `LIBRARY_DATABASE_URL`.
- [ ] Add Docker support.
  - Add a `Dockerfile` for the FastAPI application and a `.dockerignore` file.
  - Add `docker-compose.yml` or `compose.yaml` for the API and MariaDB services.
  - Configure persistent MariaDB storage with a named volume.
  - Pass `LIBRARY_SECRET_KEY` and `LIBRARY_DATABASE_URL` as environment variables.
  - Configure service health checks and wait for MariaDB readiness.
  - Run database migrations automatically before the API starts.
  - Document build, startup, logs, shutdown, backup, and reset commands.
- [ ] Add a simple web interface.
  - Add Jinja2 templates or a small frontend.
  - Add login, book list, loan, return, and profile pages.
  - Reuse the existing FastAPI services and role-based authorization.
- [ ] Support multiple copies of the same book.
  - Separate the book title/metadata model from an individual copy model.
  - Give each copy its own availability status.
  - Update `Loan` to reference a specific copy.
  - Adjust repository and service logic to find only available copies.
  - Update API schemas and tests for borrowing and returning copies.
