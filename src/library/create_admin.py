"""Command-line utility for creating an initial library account."""

import getpass
import sys

from library.database import Base, SessionLocal, engine
from library.models import Role
from library.repositories.reader_repository import ReaderRepository
from library.services.reader_service import ReaderService


def main() -> None:
    role = Role(sys.argv[1]) if len(sys.argv) > 1 else Role.ADMIN

    Base.metadata.create_all(engine)
    email = input("Admin email: ")
    password = getpass.getpass("Password: ")
    with SessionLocal() as session:
        service = ReaderService(session, ReaderRepository(session))
        service.register_reader("Library", "Staff", email, password, role=role)

if __name__ == "__main__":
    main()