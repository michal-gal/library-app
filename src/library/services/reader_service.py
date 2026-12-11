from sqlalchemy.orm import Session

from library.exceptions import (
    ReaderAlreadyExistsError,
    ReaderHasLoansError,
    ReaderNotFoundError,
)
from library.models import Reader
from library.models.role import Role
from library.repositories.reader_repository import ReaderRepository
from library.security import hash_password


class ReaderService:
    """Business rules for registering and managing readers."""

    def __init__(self, session: Session, reader_repo: ReaderRepository) -> None:
        self._session = session
        self._reader_repo = reader_repo

    def register_reader(self, first_name: str, last_name: str, email: str, password: str, role: Role = Role.READER) -> Reader:

        if self._reader_repo.get_by_email(email) is not None:
            raise ReaderAlreadyExistsError(email)
        password_hash = hash_password(password)
        reader = Reader(first_name=first_name, last_name=last_name, email=email, password_hash=password_hash, role=role)
        self._reader_repo.add(reader)
        self._session.commit()
        return reader

    def get_reader(self, reader_id: int) -> Reader:
        book = self._reader_repo.get_by_id(reader_id)
        if book is None:
            raise ReaderNotFoundError(f"Reader {reader_id} not found")
        return book

    def list_readers(self) -> list[Reader]:
        return self._reader_repo.list_all()


    def delete_reader(self, reader_id: int) -> None:
        reader = self.get_reader(reader_id)
        if reader.loans:
            raise ReaderHasLoansError(f"Reader {reader_id} has loan history")
        self._reader_repo.delete(reader)
        self._session.commit()
