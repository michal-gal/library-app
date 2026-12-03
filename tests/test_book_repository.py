
from sqlalchemy import select

from library.models import Book
from library.repositories.book_repository import BookRepository
from sqlalchemy.orm import Session


def test_add_book_to_repository(repo: BookRepository, session: Session, book: Book):
    repo.add(book)
    assert len(session.scalars(select(Book)).all()) == 1

def test_get_by_id(repo: BookRepository, book: Book):
    repo.add(book)
    assert repo.get_by_id(book.id) is book

def test_get_by_id_returns_none(repo: BookRepository):
    assert repo.get_by_id(-1) is None

def test_list_all(repo: BookRepository, book: Book):
    book2 = Book(title="A", author="X", isbn="124")
    repo.add(book)
    repo.add(book2)
    books = repo.list_all()
    assert len(books) == 2
    assert book in books

def test_delete(repo: BookRepository, session: Session, book: Book):
    repo.add(book)
    repo.delete(book)
    assert len(session.scalars(select(Book)).all()) == 0

def test_update(repo: BookRepository, session: Session, book: Book):
    repo.add(book)
    book.title = "B"
    repo.update(book)
    book_out = repo.get_by_id(book.id)
    assert book_out.title == "B"

