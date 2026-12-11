from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from library.database import Base

if TYPE_CHECKING:
    from library.models.loan import Loan


class Book(Base):
    """A library book and its current availability status."""

    __tablename__ = "books"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    author: Mapped[str] = mapped_column(String(100))
    isbn: Mapped[str] = mapped_column(String(20), unique=True)
    is_available: Mapped[bool] = mapped_column(default=True)

    loans: Mapped[list[Loan]] = relationship(back_populates="book")
