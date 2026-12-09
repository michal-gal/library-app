from datetime import date, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from library.models import Book, Loan, Reader
from library.repositories.loan_repository import LoanRepository


def test_add_loan_to_loan_repository(
    loan_repo: LoanRepository, session: Session, loan: Loan
):
    loan_repo.add(loan)
    assert len(session.scalars(select(Loan)).all()) == 1


def test_get_by_id_returns_none(loan_repo: LoanRepository):
    assert loan_repo.get_by_id(-1) is None


def test_list_all(loan_repo: LoanRepository, loan: Loan):
    loan_repo.add(loan)
    loan_repo.add(Loan(book=loan.book, reader=loan.reader, due_date=date.today()))
    loans = loan_repo.list_all()
    assert len(loans) == 2
    assert loan in loans


def test_delete(loan_repo: LoanRepository, session: Session, loan: Loan):
    loan_repo.add(loan)
    loan_repo.delete(loan)
    assert len(session.scalars(select(Loan)).all()) == 0


def test_update(loan_repo: LoanRepository, loan: Loan):
    loan_repo.add(loan)
    loan.due_date = date.today() + timedelta(days=30)
    loan_repo.update(loan)
    loan_out = loan_repo.get_by_id(loan.id)
    assert loan_out.due_date == (date.today() + timedelta(days=30))


def test_get_by_id(loan_repo: LoanRepository, loan: Loan):
    loan_repo.add(loan)
    assert loan_repo.get_by_id(loan.id) is loan


def test_list_by_reader(
    loan_repo: LoanRepository, loan: Loan, book: Book, reader: Reader
):
    loan_repo.add(loan)
    loan_repo.add(
        Loan(
            book=book,
            reader=Reader(first_name="A", last_name="A", email="b@a.a", password_hash="x"),
            due_date=date.today(),
        )
    )
    assert loan_repo.list_by_reader(reader.id) == [loan]
