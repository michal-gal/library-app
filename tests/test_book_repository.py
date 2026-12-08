from sqlalchemy import select
from sqlalchemy.orm import Session

from library.models import Book
from library.repositories.book_repository import BookRepository


def test_add_book_to_book_repository(
    book_repo: BookRepository, session: Session, book: Book
):
    book_repo.add(book)
    assert len(session.scalars(select(Book)).all()) == 1


def test_get_by_id(book_repo: BookRepository, book: Book):
    book_repo.add(book)
    assert book_repo.get_by_id(book.id) is book


def test_get_by_id_returns_none(book_repo: BookRepository):
    assert book_repo.get_by_id(-1) is None


def test_list_all(book_repo: BookRepository, book: Book):
    book2 = Book(title="A", author="X", isbn="124")
    book_repo.add(book)
    book_repo.add(book2)
    books = book_repo.list_all()
    assert len(books) == 2
    assert book in books


def test_delete(book_repo: BookRepository, session: Session, book: Book):
    book_repo.add(book)
    book_repo.delete(book)
    assert len(session.scalars(select(Book)).all()) == 0


def test_update(book_repo: BookRepository, session: Session, book: Book):
    book_repo.add(book)
    book.title = "B"
    book_repo.update(book)
    book_out = book_repo.get_by_id(book.id)
    assert book_out.title == "B"


def test_get_by_invalid_isbn_raises(book_repo: BookRepository, book: Book):
    book_repo.add(book)
    assert book_repo.get_by_isbn(-1) is None


def test_get_by_email(book_repo: BookRepository, book: Book):
    book_repo.add(book)
    assert book_repo.get_by_isbn(book.isbn) is book
