from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from library.database import Base
from library.models.role import Role

if TYPE_CHECKING:
    from library.models.loan import Loan


class Reader(Base):
    """A user account with login data and a library role."""

    __tablename__ = "readers"

    id: Mapped[int] = mapped_column(primary_key=True)
    first_name: Mapped[str] = mapped_column(String(100))
    last_name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(200), unique=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[Role] = mapped_column(default=Role.READER)

    loans: Mapped[list[Loan]] = relationship(back_populates="reader")
