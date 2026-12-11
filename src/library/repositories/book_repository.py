from sqlalchemy import select
from sqlalchemy.orm import Session

from library.models.book import Book


class BookRepository:
    """Data-access operations for the Book model."""

    def __init__(self, session: Session) -> None:
        self._session = session

    def add(self, book: Book) -> Book:
        self._session.add(book)
        self._session.flush()
        return book

    def get_by_isbn(self, isbn: int) -> Book | None:
        return self._session.scalars(select(Book).where(Book.isbn == isbn)).first()

    def get_by_id(self, book_id: int) -> Book | None:
        return self._session.get(Book, book_id)

    def list_all(self) -> list[Book]:
        return self._session.scalars(select(Book)).all()

    def update(self, book: Book) -> Book:
        self._session.flush()
        return book

    def delete(self, book: Book) -> None:
        self._session.delete(book)
        self._session.flush()
