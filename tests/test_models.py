from datetime import date

import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from library.models import Book, Loan, Reader
from library.models.role import Role


def test_can_save_and_load_loan(session: Session, loan: Loan):
    session.add(loan)
    session.commit()

    saved = session.scalars(select(Loan)).one()
    assert saved.book.title == "A"
    assert saved.reader.loans == [saved]


def test_isbn_must_be_unique(session: Session, book: Book, reader: Reader, loan: Loan):
    session.add(book)
    session.flush()
    duplicate = Book(title="B", author="Y", isbn="123")
    session.add(duplicate)

    with pytest.raises(IntegrityError):
        session.flush()


def test_new_book_is_available_by_default(session: Session, book: Book):
    session.add(book)
    session.flush()

    assert book.is_available is True


def test_reader_email_must_be_unique(session: Session, reader: Reader):
    session.add(reader)
    session.flush()
    duplicate = Reader(first_name="R", last_name="R", email="reader@a.a", password_hash="x")
    session.add(duplicate)
    with pytest.raises(IntegrityError):
        session.flush()

def test_reader_default_role_is_reader(session: Session, reader: Reader):
    session.add(reader)
    session.flush()
    assert reader.role == Role.READER


def test_new_loan_is_not_returned(session: Session, loan: Loan):
    session.add(loan)

    session.flush()
    assert loan.returned_on is None


def test_new_loan_date_is_today(session: Session, loan: Loan):
    session.add(loan)
    session.flush()
    assert loan.loaned_on == date.today()


def test_new_loan_without_due_date_raises(session: Session, book: Book, reader: Reader):
    loan = Loan(due_date=None)
    session.add(loan)
    with pytest.raises(IntegrityError):
        session.flush()

def test_new_reader_without_password_hash_raises(session: Session):
    reader = Reader(first_name="A", last_name="A", email="a@a.a", password_hash=None)
    session.add(reader)
    with pytest.raises(IntegrityError):
        session.flush()
