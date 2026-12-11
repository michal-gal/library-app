from datetime import date

import pytest

from library.exceptions import (
    ReaderAlreadyExistsError,
    ReaderHasLoansError,
    ReaderNotFoundError,
)
from library.models import Loan, Role
from library.repositories.loan_repository import LoanRepository
from library.repositories.reader_repository import ReaderRepository
from library.security import verify_password
from library.services.reader_service import ReaderService


@pytest.fixture
def commits(session, monkeypatch):
    """Zlicza wywołania session.commit(), nie zmieniając jego działania."""
    calls = []
    original_commit = session.commit

    def spy() -> None:
        calls.append(1)
        original_commit()

    monkeypatch.setattr(session, "commit", spy)
    return calls


# --- register_reader ---


def test_register_reader_creates_reader(
    reader_service: ReaderService, reader_repo: ReaderRepository, password: str
):
    created = reader_service.register_reader("Jan", "Kowalski", "jan@a.a", password)

    assert created.id is not None
    assert reader_repo.get_by_email("jan@a.a") is created
    assert created.password_hash != password
    assert verify_password(password, created.password_hash)
    assert created.role == Role.READER


@pytest.mark.parametrize("role", list(Role))
def test_register_reader_saves_given_role(
    reader_service: ReaderService,
    reader_repo: ReaderRepository,
    password: str,
    role: Role,
):
    created = reader_service.register_reader(
        "Jan", "Kowalski", "jan@a.a", password, role=role
    )

    assert created.role == role
    assert reader_repo.get_by_email("jan@a.a") is created


def test_register_reader_with_existing_email_raises(
    reader_service: ReaderService, reader_repo: ReaderRepository, password: str
):
    reader_service.register_reader("Jan", "Kowalski", "jan@a.a", password)

    with pytest.raises(ReaderAlreadyExistsError):
        reader_service.register_reader("Anna", "Nowak", "jan@a.a", password)

    assert len(reader_repo.list_all()) == 1


def test_register_reader_commits(
    reader_service: ReaderService, commits: list[int], password: str
):
    reader_service.register_reader("Jan", "Kowalski", "jan@a.a", password)

    assert len(commits) == 1


# --- get_reader ---


def test_get_reader_returns_reader(reader_service: ReaderService, password: str):
    created = reader_service.register_reader("Jan", "Kowalski", "jan@a.a", password)

    assert reader_service.get_reader(created.id) is created


def test_get_unknown_reader_raises(reader_service: ReaderService):
    with pytest.raises(ReaderNotFoundError):
        reader_service.get_reader(-1)


# --- list_readers ---


def test_list_readers_on_empty_database_returns_empty_list(
    reader_service: ReaderService,
):
    assert reader_service.list_readers() == []


def test_list_readers_returns_all_readers(reader_service: ReaderService, password: str):
    first = reader_service.register_reader("Jan", "Kowalski", "jan@a.a", password)
    second = reader_service.register_reader("Anna", "Nowak", "anna@a.a", password)

    readers = reader_service.list_readers()

    assert len(readers) == 2
    assert first in readers
    assert second in readers


# --- delete_reader ---


def test_delete_reader_removes_reader(
    reader_service: ReaderService, reader_repo: ReaderRepository, password: str
):
    created = reader_service.register_reader("Jan", "Kowalski", "jan@a.a", password)
    reader_id = created.id

    reader_service.delete_reader(reader_id)

    assert reader_repo.get_by_id(reader_id) is None


def test_delete_unknown_reader_raises(reader_service: ReaderService):
    with pytest.raises(ReaderNotFoundError):
        reader_service.delete_reader(-1)


def test_delete_reader_with_loan_raises(
    reader_service: ReaderService,
    reader_repo: ReaderRepository,
    loan_repo: LoanRepository,
    loan: Loan,
):
    loan_repo.add(loan)
    reader_id = loan.reader.id

    with pytest.raises(ReaderHasLoansError):
        reader_service.delete_reader(reader_id)

    assert reader_repo.get_by_id(reader_id) is not None


def test_delete_reader_with_returned_loan_still_raises(
    reader_service: ReaderService,
    reader_repo: ReaderRepository,
    loan_repo: LoanRepository,
    loan: Loan,
):
    loan.returned_on = date.today()
    loan_repo.add(loan)
    reader_id = loan.reader.id

    with pytest.raises(ReaderHasLoansError):
        reader_service.delete_reader(reader_id)

    assert reader_repo.get_by_id(reader_id) is not None


def test_delete_reader_commits(
    reader_service: ReaderService, commits: list[int], password: str
):
    created = reader_service.register_reader("Jan", "Kowalski", "jan@a.a", password)
    commits_before = len(commits)

    reader_service.delete_reader(created.id)

    assert len(commits) == commits_before + 1