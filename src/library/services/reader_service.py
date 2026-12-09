from sqlalchemy.orm import Session

from library.exceptions import ReaderAlreadyExistsError
from library.models import Reader
from library.repositories.reader_repository import ReaderRepository

from library.models.role import Role
from library.security import hash_password
from library.models.role import Role



class ReaderService:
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
