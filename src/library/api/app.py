from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordRequestForm

import library.models  # noqa: F401  (rejestruje encje w Base)
from library.api.dependencies import AuthServiceDep, CurrentReader
from library.api.schemas import ReaderOut, TokenOut
from library.config import get_secret_key
from library.database import Base, engine
from library.exceptions import AuthenticationError
from library.models import Reader


@asynccontextmanager
async def lifespan(app: FastAPI):
    get_secret_key() # zatrzymaj start, jeśli klucza brakuje
    Base.metadata.create_all(engine)
    yield

app = FastAPI(title="Library", lifespan=lifespan)

@app.exception_handler(AuthenticationError)
async def authentication_error_handler(request: Request, exc: AuthenticationError):
    return JSONResponse(
        status_code=401,
        content={"detail": str(exc)},
        headers={"WWW-Authenticate": "Bearer"},
    )

@app.post("/auth/login", response_model=TokenOut)
def login(
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
    auth_service: AuthServiceDep,
) -> TokenOut:
    token = auth_service.login(form.username, form.password)
    return TokenOut(access_token=token)

@app.get("/me", response_model=ReaderOut)
def read_me(reader: CurrentReader) -> Reader:
    return reader