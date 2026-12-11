from collections.abc import Callable
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from library.config import get_secret_key
from library.database import get_session
from library.models import Reader, Role
from library.repositories.book_repository import BookRepository
from library.repositories.loan_repository import LoanRepository
from library.repositories.reader_repository import ReaderRepository
from library.services.auth_service import AuthService
from library.services.book_service import BookService
from library.services.loan_service import LoanService
from library.services.reader_service import ReaderService

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

SessionDep = Annotated[Session, Depends(get_session)]

def get_auth_service(session: SessionDep) -> AuthService:
    return AuthService(ReaderRepository(session), get_secret_key())


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]


def get_current_reader(token: Annotated[str, Depends(oauth2_scheme)], auth_service: AuthServiceDep) -> Reader:
    return auth_service.get_reader_from_token(token)

CurrentReader = Annotated[Reader, Depends(get_current_reader)]

def require_role(*roles: Role) -> Callable[..., Reader]:
    def checker(reader: CurrentReader) -> Reader:
        if reader.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions"
            )
        return reader
    return checker

def get_book_service(session: SessionDep) -> BookService:
    return BookService(session, BookRepository(session))

BookServiceDep = Annotated[BookService, Depends(get_book_service)]

def get_reader_service(session: SessionDep) -> ReaderService:
    return ReaderService(session, ReaderRepository(session))

ReaderServiceDep = Annotated[ReaderService, Depends(get_reader_service)]

def get_loan_service(session: SessionDep) -> LoanService:
    return LoanService(
        session,
        BookRepository(session),
        ReaderRepository(session),
        LoanRepository(session),
    )

LoanServiceDep = Annotated[LoanService, Depends(get_loan_service)]