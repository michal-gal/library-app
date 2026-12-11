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
