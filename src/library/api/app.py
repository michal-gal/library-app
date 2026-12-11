from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordRequestForm

from library.api.dependencies import AuthServiceDep, CurrentReader
from library.api.routers import books, loans, readers
from library.api.schemas import ReaderOut, TokenOut
from library.config import get_secret_key
from library.database import Base, engine
from library.exceptions import (
    AuthenticationError,
    BookAlreadyExistsError,
    BookNotAvailableError,
    BookNotFoundError,
    LibraryError,
    LoanAccessDeniedError,
    LoanAlreadyReturnedError,
    LoanLimitExceededError,
    LoanNotFoundError,
    ReaderAlreadyExistsError,
    ReaderHasLoansError,
    ReaderNotFoundError,
)
from library.models import Reader

STATUS_BY_ERROR: dict[type[LibraryError], int] = {
    BookNotFoundError: 404,
    BookAlreadyExistsError: 409,
    ReaderNotFoundError: 404,
    ReaderAlreadyExistsError: 409,
    ReaderHasLoansError: 409,
    LoanNotFoundError: 404,
    LoanAccessDeniedError: 403, 
    LoanAlreadyReturnedError: 409, 
    BookNotAvailableError: 409, 
    LoanLimitExceededError: 409

}


@asynccontextmanager
async def lifespan(app: FastAPI):
    get_secret_key()  # Stop startup when the secret key is missing.
    Base.metadata.create_all(engine)
    yield

app = FastAPI(
    title="Library API",
    description=(
        "API for managing books, readers, and loans. "
        "Operations require a bearer token and are restricted by "
        "administrator, librarian, and reader roles."
    ),
    version="1.0.0",
    lifespan=lifespan,
)
app.include_router(books.router)
app.include_router(readers.router)
app.include_router(loans.router)


@app.exception_handler(AuthenticationError)
async def authentication_error_handler(request: Request, exc: AuthenticationError):
    return JSONResponse(
        status_code=401,
        content={"detail": str(exc)},
        headers={"WWW-Authenticate": "Bearer"},
    )

@app.exception_handler(LibraryError)
async def library_error_handler(request: Request, exc: LibraryError):
    return JSONResponse(
        status_code=STATUS_BY_ERROR.get(type(exc), 400), content={"detail": str(exc)}
    )

@app.post("/auth/login", response_model=TokenOut)
def login(
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
    auth_service: AuthServiceDep,
) -> TokenOut:
    """Log in a reader and obtain a bearer token."""
    token = auth_service.login(form.username, form.password)
    return TokenOut(access_token=token)

@app.get("/me", response_model=ReaderOut)
def read_me(reader: CurrentReader) -> Reader:
    """Return the currently authenticated reader."""
    return reader