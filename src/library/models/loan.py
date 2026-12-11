from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from library.database import Base
from library.models.book import Book
from library.models.reader import Reader

if TYPE_CHECKING:
    from library.models.reader import Reader


class Loan(Base):
    """The relationship between a reader and a borrowed book."""

    __tablename__ = "loans"

    id: Mapped[int] = mapped_column(primary_key=True)
    reader_id: Mapped[int] = mapped_column(ForeignKey("readers.id"))
    book_id: Mapped[int] = mapped_column(ForeignKey("books.id"))
    loaned_on: Mapped[date] = mapped_column(default=date.today)
    due_date: Mapped[date]
    returned_on: Mapped[date | None] = mapped_column(default=None)

    reader: Mapped[Reader] = relationship(back_populates="loans")
    book: Mapped[Book] = relationship(back_populates="loans")
