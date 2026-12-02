from datetime import date, timedelta
import pytest

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from library.models import Book, Loan, Reader



def test_can_save_and_load_loan(session):
    book = Book(title="Pan Tadeusz", author="Adam Mickiewicz", isbn="978-83-0000-000-1")
    reader = Reader(first_name="Jan", last_name="Kowalski", email="jan@example.com")
    loan = Loan(book=book, reader=reader, due_date=date.today() + timedelta(days=14))
    session.add(loan)
    session.commit()

    saved = session.scalars(select(Loan)).one()
    assert saved.book.title == "Pan Tadeusz"
    assert saved.reader.loans == [saved]

def test_isbn_must_be_unique(session):
    book = Book(title="A", author="X", isbn="123")
    session.add(book)
    session.flush()
    duplicate = Book(title="B", author="Y", isbn="123")
    session.add(duplicate)

    with pytest.raises(IntegrityError):
        session.flush()

def test_new_book_is_available_by_default(session):
    book = Book(title="A", author="X", isbn="123")
    session.add(book)
    session.flush()

    assert book.is_available is True

def test_reader_email_must_be_unique(session):
    reader = Reader(first_name="A", last_name="A", email="a@a.a")
    session.add(reader)
    session.flush()
    duplicate = Reader(first_name="A", last_name="A", email="a@a.a")
    session.add(duplicate)
    with pytest.raises(IntegrityError):
        session.flush()

def test_new_loan_is_not_returned(session):
    reader = Reader(first_name="A", last_name="A", email="a@a.a")
    book = Book(title="A", author="X", isbn="123")
    loan = Loan(book=book, reader=reader, due_date=date.today() + timedelta(days=14))
    session.add(loan)

    session.flush()
    assert loan.returned_on is None

def test_new_loan_date_is_today(session):
    reader = Reader(first_name="A", last_name="A", email="a@a.a")
    book = Book(title="A", author="X", isbn="123")
    loan = Loan(book=book, reader=reader, due_date=date.today() + timedelta(days=14))
    session.add(loan)
    
    session.flush()
    assert loan.loaned_on == date.today()

def test_new_loan_without_due_date_raises(session):
    reader = Reader(first_name="A", last_name="A", email="a@a.a")
    book = Book(title="A", author="X", isbn="123")
    loan = Loan(book=book, reader=reader)
    session.add(loan)
    with pytest.raises(IntegrityError):
        session.flush()
