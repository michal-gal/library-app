import getpass

from library.database import Base, SessionLocal, engine
from library.models import Role
from library.repositories.reader_repository import ReaderRepository
from library.services.reader_service import ReaderService


def main() -> None:
    Base.metadata.create_all(engine)
    email = input("Admin email: ")
    password = getpass.getpass("Password: ")
    with SessionLocal() as session:
        service = ReaderService(session, ReaderRepository(session))
        service.register_reader("Admin", "Admin", email, password, role=Role.ADMIN)

if __name__ == "__main__":
    main()