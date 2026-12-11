from sqlalchemy.orm import Session

from library.exceptions import BookAlreadyExistsError, BookNotFoundError
from library.models import Book
from library.repositories.book_repository import BookRepository


class BookService:
    """Business rules for creating, listing, and retrieving books."""

    def __init__(self, session: Session, book_repo: BookRepository) -> None:
        self._session = session
        self._book_repo = book_repo

    def add_book(self, title: str, author: str, isbn: str) -> Book:

        if self._book_repo.get_by_isbn(isbn):
            raise BookAlreadyExistsError(f"ISBN {isbn} already exists")
        book = Book(title=title, author=author, isbn=isbn)
        self._book_repo.add(book)
        self._session.commit()
        return book

    def book_by_id(self,book_id: int) -> Book:
        book = self._book_repo.get_by_id(book_id)
        if book is None:
            raise BookNotFoundError(f"Book {book_id} not found")
        return book

    def list_books(self) -> list[Book]:
        return self._book_repo.list_all()