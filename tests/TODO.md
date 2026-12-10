# Dodanie Kopii do ksiązek

Reguły
copies_total to wszystkie egzemplarze, copies_available to te na półce. Zawsze 0 ≤ copies_available ≤ copies_total.
Dodanie książki z istniejącym ISBN-em nadal daje 409, ale komunikat podpowiada, co zrobić. Kolejne egzemplarze dodaje się osobną operacją, add_copies. Nie wykonujemy dodawania po cichu, bo przy tym samym ISBN-ie może się różnić tytuł czy autor i serwis nie powinien zgadywać.
Wypożyczenie zmniejsza copies_available, zwrot zwiększa.
Krok 1: model Book
python
from sqlalchemy import CheckConstraint, String

class Book(Base):
    __tablename__ = "books"
    __table_args__ = (
        CheckConstraint(
            "copies_available >= 0 AND copies_available <= copies_total",
            name="ck_books_copies_range",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200))
    author: Mapped[str] = mapped_column(String(100))
    isbn: Mapped[str] = mapped_column(String(20), unique=True)
    copies_total: Mapped[int] = mapped_column(default=1)
    copies_available: Mapped[int] = mapped_column(default=1)

    loans: Mapped[list["Loan"]] = relationship(back_populates="book")

    @property
    def is_available(self) -> bool:
        return self.copies_available > 0
Kolumnę is_available zastępuje właściwość (@property), liczona z copies_available. Kod, który tylko czyta book.is_available, działa dalej, a w API pole też zostanie w odpowiedzi.
CheckConstraint to ograniczenie na poziomie bazy: nawet błąd w serwisie nie zapisze ujemnej liczby egzemplarzy ani większej dostępności niż łącznej liczby.
Obie liczby mają domyślnie 1, więc Book(title=..., author=..., isbn=...) w testach nadal działa. Tworząc książkę z inną liczbą egzemplarzy, ustaw obie wartości (zrobi to serwis).

Testy modelu, które dopisz: domyślnie copies_total == 1 i copies_available == 1; is_available jest False, gdy copies_available == 0; copies_available większe niż copies_total rzuca IntegrityError przy flush(); copies_available ujemne też.

Test test_new_book_is_available_by_default zostaje bez zmian, bo asercja is_available is True nadal jest prawdziwa po flush().

Krok 2: BookService (wzorcowy fragment)

Wyjątek w exceptions.py: InvalidCopiesError(LibraryError).

python
def add_book(self, title: str, author: str, isbn: str, copies: int = 1) -> Book:
    if copies < 1:
        raise InvalidCopiesError("Number of copies must be at least 1")
    if self._book_repo.get_by_isbn(isbn) is not None:
        raise BookAlreadyExistsError(
            f"ISBN {isbn} already exists, add copies to the existing book instead"
        )
    book = Book(
        title=title, author=author, isbn=isbn,
        copies_total=copies, copies_available=copies,
    )
    self._book_repo.add(book)
    self._session.commit()
    return book


def add_copies(self, book_id: int, count: int) -> Book:
    if count < 1:
        raise InvalidCopiesError("Number of copies must be at least 1")
    book = self.book_by_id(book_id)
    book.copies_total += count
    book.copies_available += count
    self._book_repo.update(book)
    self._session.commit()
    return book

Zwróć uwagę, że w add_copies obie liczby rosną o tyle samo. Gdyby rosła tylko jedna, naruszyłbyś ograniczenie.

Testy serwisu: dodanie z copies=3 daje 3/3; copies=0 → InvalidCopiesError; duplikat ISBN → BookAlreadyExistsError; add_copies zwiększa obie liczby; nieznana książka → BookNotFoundError; count=0 → InvalidCopiesError.

Krok 3: LoanService: zrób sam według wzoru

W obecnym kodzie borrow_book i return_book ustawiają book.is_available = False/True. Teraz to właściwość bez setera, więc dostaniesz AttributeError i część testów zrobi się czerwona. To pożądane: pokazuje, co dotyka zmiana. Poprawki:

borrow_book: warunek if book.copies_available < 1: raise BookNotAvailableError, a po utworzeniu wypożyczenia book.copies_available -= 1.
return_book: loan.book.copies_available += 1 zamiast ustawiania flagi.

Testy do poprawienia: wszędzie, gdzie ustawiałeś book.is_available = False, wstaw book.copies_available = 0. Testy do dopisania:

książka z 2 egzemplarzami: dwóch różnych czytelników wypożycza, a trzeci dostaje BookNotAvailableError; po obu wypożyczeniach copies_available == 0,
po zwrocie copies_available rośnie o 1 i trzeci czytelnik może już wypożyczyć,
copies_total nigdy się nie zmienia przy wypożyczeniu i zwrocie (łatwo to zepsuć).
Krok 4: API
Schematy: BookIn dostaje copies: int = Field(default=1, ge=1). BookOut dostaje copies_total: int i copies_available: int (zostaje też is_available, Pydantic odczyta właściwość). Nowy CopiesIn z count: int = Field(ge=1).
Router: POST /books przekazuje data.copies do serwisu. Nowy endpoint tylko dla bibliotekarza: POST /books/{book_id}/copies z ciałem CopiesIn, wywołuje add_copies i zwraca BookOut.
Mapa błędów w app.py: InvalidCopiesError: 422.
Testy API: utworzenie z copies: 3; dodanie egzemplarzy zwiększa obie liczby; czytelnik próbujący dodać egzemplarze → 403; count: 0 → 422; nieznana książka → 404.
Ważne: stara baza

create_all tworzy tylko brakujące tabele i nie zmienia istniejących, więc w pliku library.db kolumna copies_total nie powstanie i serwer rzuci błąd no such column. Na lokalnym środowisku do nauki najprościej:

bash
rm library.db
uv run python -m library.create_admin
uv run python -m library.create_admin librarian

W prawdziwych projektach robi się to migracjami (narzędzie Alembic), bo nikt nie kasuje produkcyjnej bazy. Zapamiętaj tę nazwę, wrócimy do niej, gdy projekt będzie gotowy.

Jedna decyzja do podjęcia

Gdy książka ma kilka egzemplarzy, ten sam czytelnik mógłby wypożyczyć dwa egzemplarze tego samego tytułu naraz. Proponuję zakazać tego (nowy wyjątek ReaderAlreadyHasBookError → 409). Napisz, czy chcesz tę regułę, a dodamy ją jako osobny, mały krok po tym.