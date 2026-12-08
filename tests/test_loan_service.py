from datetime import date, timedelta

import pytest

from library.exceptions import BookNotAvailableError, LoanLimitExceededError, ReaderNotFoundError, BookNotFoundError

from library.services.loan_service import DEFAULT_LOAN_DAYS

from library.models.book import Book

def test_borrow_book_creates_loan_and_marks_book_unavailable(
        loan_service, book_repo, reader_repo, book, reader):
    
    book_repo.add(book)
    reader_repo.add(reader)
    loan = loan_service.borrow_book(book.id, reader.id)

    assert loan.book is book
    assert loan.reader is reader
    assert loan.due_date == date.today() + timedelta(days=DEFAULT_LOAN_DAYS)
    assert book.is_available is False

def test_borrow_unavailable_book_raises(loan_service, book_repo, reader_repo, book, reader):
        book.is_available = False
        book_repo.add(book)
        reader_repo.add(reader)

        with pytest.raises(BookNotAvailableError):
            loan_service.borrow_book(book.id, reader.id)

def test_borrow_book_for_non_existing_book_raises(
        loan_service, reader_repo, reader):
    
    reader_repo.add(reader)

    with pytest.raises(BookNotFoundError):
        loan_service.borrow_book(book_id=-1, reader_id=reader.id)
    
def test_borrow_book_for_non_existing_reader_raises(
        loan_service, book_repo, book):
    
    book_repo.add(book)

    with pytest.raises(ReaderNotFoundError):
        loan_service.borrow_book(book_id=book.id, reader_id=-1)

def test_borrow_book_above_limit_raises(
        loan_service, book_repo, reader_repo, book, reader):

    reader_repo.add(reader)

    book1 = Book(title="B", author="X", isbn="124")
    book2 = Book(title="C", author="X", isbn="125")
    book3 = Book(title="D", author="X", isbn="126")
    book4 = Book(title="D", author="X", isbn="127")

    book_repo.add(book1)
    book_repo.add(book2)
    book_repo.add(book3)

    book_repo.add(book)

    loan_service.borrow_book(book1.id, reader.id)
    loan_service.borrow_book(book2.id, reader.id)
    loan_service.borrow_book(book3.id, reader.id)

    with pytest.raises(LoanLimitExceededError):
            loan_service.borrow_book(book.id, reader.id)    