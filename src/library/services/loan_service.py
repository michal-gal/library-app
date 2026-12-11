from datetime import date, timedelta

from sqlalchemy.orm import Session

from library.exceptions import (
    BookNotAvailableError,
    BookNotFoundError,
    LoanAccessDeniedError,
    LoanAlreadyReturnedError,
    LoanLimitExceededError,
    LoanNotFoundError,
    ReaderNotFoundError,
)
from library.models import Loan
from library.repositories.book_repository import BookRepository
from library.repositories.loan_repository import LoanRepository
from library.repositories.reader_repository import ReaderRepository

MAX_ACTIVE_LOANS = 3
DEFAULT_LOAN_DAYS = 14


class LoanService:
    """Business rules for borrowing books and managing loan returns."""

    def __init__(
        self,
        session: Session,
        book_repo: BookRepository,
        reader_repo: ReaderRepository,
        loan_repo: LoanRepository,
    ) -> None:
        self._session = session
        self._book_repo = book_repo
        self._reader_repo = reader_repo
        self._loan_repo = loan_repo

    def borrow_book(
        self, book_id: int, reader_id: int, days: int = DEFAULT_LOAN_DAYS
    ) -> Loan:

        book = self._book_repo.get_by_id(book_id)

        if book is None:
            raise BookNotFoundError(book_id)

        if not book.is_available:
            raise BookNotAvailableError(book_id)

        reader = self._reader_repo.get_by_id(reader_id)

        if reader is None:
            raise ReaderNotFoundError(reader_id)

        active_loans = [
            existing_loans
            for existing_loans in self._loan_repo.list_by_reader(reader_id)
            if existing_loans.returned_on is None
        ]

        if len(active_loans) >= MAX_ACTIVE_LOANS:
            raise LoanLimitExceededError(reader_id)

        loan = Loan(
            reader=reader, book=book, due_date=date.today() + timedelta(days=days)
        )
        book.is_available = False
        self._loan_repo.add(loan)
        self._session.commit()
        return loan

    def return_book(self, loan_id: int, reader_id: int | None = None) -> Loan:

        loan = self._loan_repo.get_by_id(loan_id)

        if loan is None:
            raise LoanNotFoundError(loan_id)

        if loan.returned_on is not None:
            raise LoanAlreadyReturnedError(loan_id)

        if reader_id is not None and loan.reader_id != reader_id:
            raise LoanAccessDeniedError(loan_id)

        loan.returned_on = date.today()
        loan.book.is_available = True
        self._session.commit()
        return loan

    def loans_by_reader_id(self, reader_id:int ) -> list[Loan]:
        return self._loan_repo.list_by_reader(reader_id)

    def all_loans(self) -> list[Loan]:
        return self._loan_repo.list_all()



