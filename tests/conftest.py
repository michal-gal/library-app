from datetime import date, timedelta

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from library.database import Base
from library.models import Book, Loan, Reader
from library.repositories.book_repository import BookRepository
from library.repositories.loan_repository import LoanRepository
from library.repositories.reader_repository import ReaderRepository
from library.services.book_service import BookService
from library.services.loan_service import LoanService
from library.services.reader_service import ReaderService
from library.services.auth_service import AuthService
from library.security import hash_password



@pytest.fixture
def session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        yield session

    # Base.metadata.drop_all(engine)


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
    return Reader(first_name="A", last_name="A", email="a@a.a", password_hash="x")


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
    return "secret"

@pytest.fixture
def saved_reader(reader_repo: ReaderRepository, password:str):
    return reader_repo.add(
        Reader(first_name="A", last_name="B", email="a@a.a", password_hash=hash_password(password))
    )
