import pytest

from library.exceptions import BookAlreadyExistsError, BookNotFoundError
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

def test_get_book_by_id_returns_book(
    book_service: BookService, book: Book
):
    created = book_service.add_book(book.title, book.author, book.isbn)
    found_book = book_service.book_by_id(created.id)
    assert found_book is created

def test_get_unknown_book_by_id_raises(book_service: BookService):
    with pytest.raises(BookNotFoundError):
        book_service.book_by_id(book_id=-1)

def test_get_book_list_returns_list(
    book_service: BookService, book: Book
):
    created = book_service.add_book(book.title, book.author, book.isbn)
    assert len(book_service.list_books()) == 1
    assert created in book_service.list_books()

def test_get_book_list_returns_empty_list(book_service: BookService):
    assert book_service.list_books() == []

