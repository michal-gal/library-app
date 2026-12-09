from datetime import timedelta

import pytest

from library.models.reader import Reader
from library.repositories.reader_repository import ReaderRepository
from library.services.auth_service import AuthService
from library.exceptions import AuthenticationError



def test_auth_correct_login_returns_reader(auth_service: AuthService, saved_reader: Reader, password: str):
    token = auth_service.login(saved_reader.email, password)
    assert auth_service.get_reader_from_token(token) is saved_reader

def test_auth_deleted_reader_raises(auth_service: AuthService, reader_repo:ReaderRepository, saved_reader: ReaderRepository, password: str):
    token = auth_service.login(saved_reader.email, password)
    reader_repo.delete(saved_reader)
    with pytest.raises(AuthenticationError):
        auth_service.get_reader_from_token(token)

def test_auth_unknown_email_raises(auth_service: AuthService, password: str):
    with pytest.raises(AuthenticationError):
        auth_service.login("incorrect_email@a.a", password)

def test_auth_token_with_other_key_raises(auth_service: AuthService, saved_reader: Reader, reader_repo: ReaderRepository, password: str):
    other_auth_service = AuthService(reader_repo, secret_key="other-test-secret-key-at-least-32-characters-long")
    other_token = other_auth_service.login(saved_reader.email, password)
    with pytest.raises(AuthenticationError):
        auth_service.get_reader_from_token(other_token)


def test_auth_with_expired_token_raises(reader_repo: ReaderRepository, saved_reader: Reader, password: str):
    auth_service = AuthService(reader_repo, secret_key="test-secret-key-at-least-32-characters-long", token_lifetime=timedelta(seconds=-1))
    token = auth_service.login(saved_reader.email, password)
    with pytest.raises(AuthenticationError):
        auth_service.get_reader_from_token(token)

def test_auth_incorrect_login_raises(auth_service: AuthService,saved_reader: Reader):
    with pytest.raises(AuthenticationError):
        auth_service.login(saved_reader.email, "incorrect_password")

def test_auth_incorrect_token_raises(auth_service: AuthService):
    fake_token = "fake_token"
    with pytest.raises(AuthenticationError):
        auth_service.get_reader_from_token(fake_token)

