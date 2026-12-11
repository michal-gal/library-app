from typing import Annotated

from fastapi import APIRouter, Depends, status

from library.api.dependencies import LoanServiceDep, require_role
from library.api.schemas import LoanCreate, LoanOut
from library.models import Loan, Reader, Role

ReaderOnly = Annotated[Reader, Depends(require_role(Role.READER))]

router = APIRouter(prefix="/loans", tags=["loans"])


@router.post("", response_model=LoanOut, status_code=status.HTTP_201_CREATED)
def borrow_book(data: LoanCreate, reader: ReaderOnly, service: LoanServiceDep) -> Loan:
    """Borrow a book. Access: reader."""
    return service.borrow_book(data.book_id, reader.id)


@router.post("/{loan_id}/return", response_model=LoanOut)
def return_book(loan_id: int, reader: ReaderOnly, service: LoanServiceDep) -> Loan:
    """Return an owned loan. Access: reader."""
    return service.return_book(loan_id, reader.id)


@router.get("/me", response_model=list[LoanOut])
def list_my_loans(reader: ReaderOnly, service: LoanServiceDep) -> list[Loan]:
    """List loans belonging to the currently authenticated reader."""
    return service.loans_by_reader_id(reader.id)


@router.get(
    "",
    response_model=list[LoanOut],
    dependencies=[Depends(require_role(Role.LIBRARIAN, Role.ADMIN))],
)
def list_all_loans(service: LoanServiceDep) -> list[Loan]:
    """List all loans. Access: librarian or administrator."""
    return service.all_loans()