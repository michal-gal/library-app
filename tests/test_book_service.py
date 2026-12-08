import pytest

from library.exceptions import BookAlreadyExistsError
from library.models.book import Book
from library.repositories.book_repository import BookRepository
from library.services.book_service import BookService


def test_add_book_creates_book(
    book_service: BookService, book_repo: BookRepository, book: Book
):
    created = book_service.add_book(book.title, book.author, book.isbn)

    assert created.id is not None
    assert book_repo.get_by_isbn(book.isbn) is created


def test_add_book_already_exists_raises(
    book_service: BookService, book_repo: BookRepository, book: Book
):

    book_service.add_book(book.title, book.author, book.isbn)
    with pytest.raises(BookAlreadyExistsError):
        book_service.add_book(book.title, book.author, book.isbn)
    assert len(book_repo.list_all()) == 1
