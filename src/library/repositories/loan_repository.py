from sqlalchemy import select
from sqlalchemy.orm import Session

from library.models.loan import Loan


class LoanRepository:
    """Data-access operations for the Loan model."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, loan: Loan) -> Loan:
        self._session.add(loan)
        self._session.flush()
        return loan

    def get_by_id(self, loan_id: int) -> Loan | None:
        return self._session.get(Loan, loan_id)

    def list_by_reader(self, reader_id: int) -> list[Loan]:
        return list(
            self._session.scalars(select(Loan).where(Loan.reader_id == reader_id)).all()
        )

    def list_all(self) -> list[Loan]:
        return list(self._session.scalars(select(Loan)).all())

    def update(self, loan: Loan) -> Loan:
        self._session.flush()
        return loan

    def delete(self, loan: Loan) -> None:
        self._session.delete(loan)
        self._session.flush()
