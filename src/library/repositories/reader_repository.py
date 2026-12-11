from sqlalchemy import select
from sqlalchemy.orm import Session

from library.models.reader import Reader


class ReaderRepository:
    """Data-access operations for the Reader model."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, reader: Reader) -> Reader:
        self._session.add(reader)
        self._session.flush()
        return reader

    def get_by_id(self, reader_id: int) -> Reader | None:
        return self._session.get(Reader, reader_id)

    def get_by_email(self, email: str) -> Reader | None:
        return self._session.scalars(
            select(Reader).where(Reader.email == email)
        ).first()

    def list_all(self) -> list[Reader]:
        return list(self._session.scalars(select(Reader)).all())

    def update(self, reader: Reader) -> Reader:
        self._session.flush()
        return reader

    def delete(self, reader: Reader) -> None:
        self._session.delete(reader)
        self._session.flush()
        return reader
