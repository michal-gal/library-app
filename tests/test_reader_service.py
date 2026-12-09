import pytest

from library.exceptions import ReaderAlreadyExistsError
from library.models.reader import Reader
from library.models.role import Role
from library.repositories.reader_repository import ReaderRepository
from library.security import verify_password
from library.services.reader_service import ReaderService


def test_register_reader_creates_reader(
    reader_service: ReaderService, reader_repo: ReaderRepository, reader: Reader
):
    password = "tajne"
    created = reader_service.register_reader(
        reader.first_name, reader.last_name, reader.email, password
    )

    assert created.id is not None
    assert reader_repo.get_by_email(reader.email) is created
    assert created.password_hash != password
    assert verify_password(password, created.password_hash)
    assert created.role == Role.READER

def test_register_reader_creates_librarian(
    reader_service: ReaderService, reader_repo: ReaderRepository, reader: Reader
):
    created = reader_service.register_reader(
        reader.first_name, reader.last_name, reader.email, reader.password_hash, role=Role.LIBRARIAN
    )
    assert created.role == Role.LIBRARIAN



def test_register_reader_already_exists_raises(
    reader_service: ReaderService, reader_repo: ReaderRepository, reader: Reader
):

    reader_service.register_reader(reader.first_name, reader.last_name, reader.email, reader.password_hash)
    with pytest.raises(ReaderAlreadyExistsError):
        reader_service.register_reader(
            reader.first_name, reader.last_name, reader.email, reader.password_hash
        )
    assert len(reader_repo.list_all()) == 1
