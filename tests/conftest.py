from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from library.api.app import app
from library.database import Base, get_session
from library.models import Book, Loan, Reader, Role
from library.repositories.book_repository import BookRepository
from library.repositories.loan_repository import LoanRepository
from library.repositories.reader_repository import ReaderRepository
from library.security import hash_password
from library.services.auth_service import AuthService
from library.services.book_service import BookService
from library.services.loan_service import LoanService
from library.services.reader_service import ReaderService


@pytest.fixture
def session():
    engine = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        yield session

@pytest.fixture
def client(session: Session, monkeypatch: TestClient):
    monkeypatch.setenv("LIBRARY_SECRET_KEY", "test-secret-key-at-least-32-characters-long")
    app.dependency_overrides[get_session] = lambda: session
    yield TestClient(app)
    app.dependency_overrides.clear()

def login_headers(client: TestClient, email: str, password: str) -> dict[str, str]:
    response = client.post("/auth/login", data={"username": email, "password": password})
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
def librarian_headers(client: TestClient, reader_service: ReaderService):
    reader_service.register_reader("L", "L", "lib@a.a", "librarian_password", role=Role.LIBRARIAN)
    return login_headers(client,"lib@a.a", "librarian_password")

@pytest.fixture
def admin_headers(client: TestClient, reader_service: ReaderService):
    reader_service.register_reader("A", "A", "adm@a.a", "admin_password", role=Role.ADMIN)
    return login_headers(client,"adm@a.a", "admin_password")

@pytest.fixture
def reader_headers(client: TestClient, reader_service: ReaderService):
    reader_service.register_reader("R", "R", "reader@a.a", "reader_password", role=Role.READER)
    return login_headers(client,"reader@a.a", "reader_password")


@pytest.fixture
def book_repo(session: Session):
    return BookRepository(session)


@pytest.fixture
def reader_repo(session: Session):
    return ReaderRepository(session)


@pytest.fixture
def loan_repo(session: Session):
    return LoanRepository(session)


@pytest.fixture
def book():
    return Book(title="A", author="X", isbn="123")


@pytest.fixture
def reader():
    return Reader(first_name="R", last_name="R", email="reader@a.a", password_hash="x")


@pytest.fixture
def loan(reader: Reader, book: Book):
    return Loan(book=book, reader=reader, due_date=date.today() + timedelta(days=14))


@pytest.fixture
def loan_service(
    session: Session,
    book_repo: BookRepository,
    reader_repo: ReaderRepository,
    loan_repo: LoanRepository,
):
    return LoanService(session, book_repo, reader_repo, loan_repo)


@pytest.fixture
def reader_service(session: Session, reader_repo: ReaderRepository):
    return ReaderService(session, reader_repo)


@pytest.fixture
def book_service(session: Session, book_repo: BookRepository):
    return BookService(session, book_repo)

@pytest.fixture
def auth_service(reader_repo: ReaderRepository):
    return AuthService(reader_repo, secret_key="test-secret-key-at-least-32-characters-long")

@pytest.fixture
def password() -> str:
    return "secret123"

@pytest.fixture
def saved_reader(reader_repo: ReaderRepository, password:str):
    return reader_repo.add(
        Reader(first_name="A", last_name="B", email="a@a.a", password_hash=hash_password(password))
    )

@pytest.fixture
def create_book():
    def _create_book(
        client: TestClient,
        headers: dict[str, str],
        title: str = "A",
        isbn: str = "123",
    ):
        return client.post(
            "/books",
            json={"title": title, "author": "X", "isbn": isbn},
            headers=headers,
        )

    return _create_book

@pytest.fixture
def create_reader(client: TestClient, admin_headers: dict[str, str]):
    def _create_reader(
        test_client: TestClient | None = None,
        headers: dict[str, str] | None = None,
        first_name: str = "A",
        last_name: str = "B",
        email: str = "a@a.a",
        password: str = "password123",
        role: Role = Role.READER,
    ):
        return (test_client or client).post(
            "/readers",
            json={
                "first_name": first_name,
                "last_name": last_name,
                "email": email,
                "password": password,
                "role": role,
            },
            headers=headers or admin_headers,
        )

    return _create_reader
