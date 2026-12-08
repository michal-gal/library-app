import pytest

from library.exceptions import ReaderAlreadyExistsError
from library.models.reader import Reader
from library.repositories.reader_repository import ReaderRepository
from library.services.reader_service import ReaderService


def test_register_reader_creates_reader(
    reader_service: ReaderService, reader_repo: ReaderRepository, reader: Reader
):
    created = reader_service.register_reader(
        reader.first_name, reader.last_name, reader.email
    )

    assert created.id is not None
    assert reader_repo.get_by_email(reader.email) is created


def test_register_reader_already_exists_raises(
    reader_service: ReaderService, reader_repo: ReaderRepository, reader: Reader
):

    reader_service.register_reader(reader.first_name, reader.last_name, reader.email)
    with pytest.raises(ReaderAlreadyExistsError):
        reader_service.register_reader(
            reader.first_name, reader.last_name, reader.email
        )
    assert len(reader_repo.list_all()) == 1
