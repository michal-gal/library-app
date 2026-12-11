from datetime import UTC, datetime, timedelta

import jwt

from library.exceptions import AuthenticationError
from library.repositories.reader_repository import ReaderRepository
from library.security import verify_password

ALGORITHM = "HS256"
DEFAULT_TOKEN_LIFETIME = timedelta(minutes=30)

class AuthService:
    """Authenticate readers and create or validate JWT bearer tokens."""

    def __init__(self, reader_repo: ReaderRepository, 
                 secret_key: str, 
                 token_lifetime: timedelta = DEFAULT_TOKEN_LIFETIME
                 )-> None:
        self._reader_repo = reader_repo
        self._secret_key = secret_key
        self._token_lifetime = token_lifetime

    def login(self, email: str, password: str) -> str:
        reader = self._reader_repo.get_by_email(email)

        if reader is None or not verify_password(password, reader.password_hash):
            raise AuthenticationError("Invalid email or password")

        payload = {
            "sub": str(reader.id),
            "exp": datetime.now(UTC) + self._token_lifetime,
        }

        return jwt.encode(payload, self._secret_key, algorithm=ALGORITHM)

    def get_reader_from_token(self, token: str):
        try:
            payload = jwt.decode(token, self._secret_key, algorithms=[ALGORITHM])
        except jwt.InvalidTokenError as exc:
            raise AuthenticationError("Invalid token") from exc

        reader = self._reader_repo.get_by_id(int(payload["sub"]))

        if reader is None:
            raise AuthenticationError("Invalid token")
        return reader