from sqlalchemy import select
from sqlalchemy.orm import Session

from library.models import Reader
from library.repositories.reader_repository import ReaderRepository


def test_add_reader_to_reader_repository(
    reader_repo: ReaderRepository, session: Session, reader: Reader
):
    reader_repo.add(reader)
    assert len(session.scalars(select(Reader)).all()) == 1


def test_get_by_email(reader_repo: ReaderRepository, reader: Reader):
    reader_repo.add(reader)
    assert reader_repo.get_by_email(reader.email) is reader


def test_get_by_id_returns_none(reader_repo: ReaderRepository):
    assert reader_repo.get_by_id(-1) is None


def test_list_all(reader_repo: ReaderRepository, reader: Reader):
    reader_repo.add(reader)
    reader_repo.add(Reader(first_name="A", last_name="A", email="b@a.a", password_hash="x"))
    readers = reader_repo.list_all()
    assert len(readers) == 2
    assert reader in readers


def test_delete(reader_repo: ReaderRepository, session: Session, reader: Reader):
    reader_repo.add(reader)
    reader_repo.delete(reader)
    assert len(session.scalars(select(Reader)).all()) == 0


def test_update(reader_repo: ReaderRepository, reader: Reader):
    reader_repo.add(reader)
    reader.first_name = "B"
    reader_repo.update(reader)
    reader_out = reader_repo.get_by_email(reader.email)
    assert reader_out.first_name == "B"


def test_get_by_unknown_email(reader_repo: ReaderRepository, reader: Reader):
    reader_repo.add(reader)
    assert reader_repo.get_by_email("nie@ma.pl") is None


def test_get_by_id(reader_repo: ReaderRepository, reader: Reader):
    reader_repo.add(reader)
    assert reader_repo.get_by_id(reader.id) == reader
