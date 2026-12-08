from sqlalchemy.orm import Session

from library.exceptions import BookAlreadyExistsError
from library.models import Book
from library.repositories.reader_repository import ReaderRepository


class BookService:
    def __init__(self, session: Session, book_repo: ReaderRepository) -> None:
        self._session = session
        self._reader_repo = book_repo

    def add_book(self, title: str, author: str, isbn: int) -> Book:

        isbns = [book.isbn for book in self._reader_repo.list_all()]

        if isbn in isbns:
            raise BookAlreadyExistsError(isbn)
        book = Book(title=title, author=author, isbn=isbn)
        self._reader_repo.add(book)
        self._session.commit()
        return book
