# UML Diagrams

This document describes the structure and behavior of the Library App.

## Class diagram

The application uses SQLAlchemy domain models and separates HTTP handling,
business rules, and database access.

```mermaid
classDiagram
    class FastAPIApp {
        +login()
        +read_me()
    }

    class Role {
        <<enumeration>>
        READER
        ADMIN
        LIBRARIAN
    }

    class Reader {
        +int id
        +str first_name
        +str last_name
        +str email
        +str password_hash
        +Role role
    }

    class Book {
        +int id
        +str title
        +str author
        +str isbn
        +bool is_available
    }

    class Loan {
        +int id
        +int reader_id
        +int book_id
        +date loaned_on
        +date due_date
        +date|None returned_on
    }

    class AuthService {
        +login(email, password) str
        +get_reader_from_token(token) Reader
    }

    class BookService {
        +add_book(title, author, isbn) Book
        +book_by_id(book_id) Book
        +list_books() Book[]
    }

    class ReaderService {
        +register_reader(...) Reader
        +get_reader(reader_id) Reader
        +list_readers() Reader[]
        +delete_reader(reader_id)
    }

    class LoanService {
        +borrow_book(book_id, reader_id, days) Loan
        +return_book(loan_id, reader_id) Loan
        +loans_by_reader_id(reader_id) Loan[]
        +all_loans() Loan[]
    }

    class BookRepository {
        +add(book) Book
        +get_by_id(book_id) Book
        +get_by_isbn(isbn) Book
        +list_all() Book[]
        +update(book)
        +delete(book)
    }

    class ReaderRepository {
        +add(reader) Reader
        +get_by_id(reader_id) Reader
        +get_by_email(email) Reader
        +list_all() Reader[]
        +update(reader)
        +delete(reader)
    }

    class LoanRepository {
        +add(loan) Loan
        +get_by_id(loan_id) Loan
        +list_by_reader(reader_id) Loan[]
        +list_all() Loan[]
        +update(loan)
        +delete(loan)
    }

    Reader "1" --> "*" Loan : has
    Book "1" --> "*" Loan : is referenced by
    Reader --> Role : uses

    FastAPIApp --> AuthService
    FastAPIApp --> BookService
    FastAPIApp --> ReaderService
    FastAPIApp --> LoanService

    BookService --> BookRepository
    ReaderService --> ReaderRepository
    AuthService --> ReaderRepository
    LoanService --> BookRepository
    LoanService --> ReaderRepository
    LoanService --> LoanRepository

    BookRepository --> Book
    ReaderRepository --> Reader
    LoanRepository --> Loan
```

## Component diagram

This diagram shows the main runtime layers and their dependencies.

```mermaid
flowchart LR
    Client[Web browser or API client]
    API[FastAPI application]
    Auth[Authentication and authorization]
    Services[Application services]
    Repositories[SQLAlchemy repositories]
    DB[(SQLite database)]

    Client -->|HTTP, JSON, bearer token| API
    API --> Auth
    API --> Services
    Auth --> Repositories
    Services --> Repositories
    Repositories --> DB
```

## Sequence diagram: borrowing a book

The reader can borrow a book only when the book is available and the active
loan limit has not been reached.

```mermaid
sequenceDiagram
    actor Reader
    participant API as FastAPI route
    participant Auth as require_role
    participant Service as LoanService
    participant BookRepo as BookRepository
    participant ReaderRepo as ReaderRepository
    participant LoanRepo as LoanRepository
    participant DB as SQLite

    Reader->>API: POST /loans with book_id
    API->>Auth: Validate reader role and bearer token
    Auth-->>API: Reader identity
    API->>Service: borrow_book(book_id, reader_id)
    Service->>BookRepo: get_by_id(book_id)
    BookRepo->>DB: SELECT book
    DB-->>BookRepo: Book
    BookRepo-->>Service: Book
    Service->>ReaderRepo: get_by_id(reader_id)
    ReaderRepo->>DB: SELECT reader
    DB-->>ReaderRepo: Reader
    ReaderRepo-->>Service: Reader
    Service->>LoanRepo: list_by_reader(reader_id)
    LoanRepo->>DB: SELECT active loans
    DB-->>LoanRepo: Loans
    LoanRepo-->>Service: Loans
    Service->>LoanRepo: add(Loan)
    LoanRepo->>DB: INSERT and commit
    DB-->>LoanRepo: Stored loan
    LoanRepo-->>Service: Loan
    Service-->>API: Loan
    API-->>Reader: 201 Created
```

## Sequence diagram: returning a loan

```mermaid
sequenceDiagram
    actor Reader
    participant API as FastAPI route
    participant Auth as require_role
    participant Service as LoanService
    participant LoanRepo as LoanRepository
    participant DB as SQLite

    Reader->>API: POST /loans/{loan_id}/return
    API->>Auth: Validate reader role and bearer token
    Auth-->>API: Reader identity
    API->>Service: return_book(loan_id, reader_id)
    Service->>LoanRepo: get_by_id(loan_id)
    LoanRepo->>DB: SELECT loan
    DB-->>LoanRepo: Loan
    LoanRepo-->>Service: Loan

    alt Loan does not exist
        Service-->>API: LoanNotFoundError
        API-->>Reader: 404 Not Found
    else Loan belongs to another reader
        Service-->>API: LoanAccessDeniedError
        API-->>Reader: 403 Forbidden
    else Loan was already returned
        Service-->>API: LoanAlreadyReturnedError
        API-->>Reader: 409 Conflict
    else Successful return
        Service->>DB: Set returned_on and make book available
        DB-->>Service: Updated loan
        Service-->>API: Loan
        API-->>Reader: 200 OK
    end
```

## Loan state diagram

The current model represents a loan as active until `returned_on` receives a
date. The book availability flag is changed when the loan is created or ended.

```mermaid
stateDiagram-v2
    [*] --> Active : borrow_book()
    Active --> Returned : return_book() by owner
    Active --> Active : other reader tries to return
    Active --> Active : duplicate return attempt
    Returned --> [*]
```

## Entity relationship diagram

This diagram is useful for database design even though it is not a UML class
diagram.

```mermaid
erDiagram
    READER {
        integer id PK
        string first_name
        string last_name
        string email UK
        string password_hash
        enum role
    }

    BOOK {
        integer id PK
        string title
        string author
        string isbn UK
        boolean is_available
    }

    LOAN {
        integer id PK
        integer reader_id FK
        integer book_id FK
        date loaned_on
        date due_date
        date returned_on
    }

    READER ||--o{ LOAN : creates
    BOOK ||--o{ LOAN : is_borrowed_in
```

## Use-case diagram

Mermaid does not have a dedicated UML use-case shape, so the actors and their
allowed operations are represented with a flowchart.

```mermaid
flowchart TB
    ReaderActor([Reader])
    LibrarianActor([Librarian])
    AdminActor([Administrator])

    ReaderActor --> Login[Log in]
    ReaderActor --> Browse[Browse books]
    ReaderActor --> Borrow[Borrow a book]
    ReaderActor --> Return[Return own loan]
    ReaderActor --> OwnLoans[List own loans]

    LibrarianActor --> Login
    LibrarianActor --> Browse
    LibrarianActor --> CreateBook[Create a book]
    LibrarianActor --> AllLoans[List all loans]

    AdminActor --> Login
    AdminActor --> Browse
    AdminActor --> ReaderManagement[Manage readers]
    AdminActor --> AllLoans
```

## Future model: multiple copies

The TODO item for multiple copies requires one more entity and a relationship
change. The title and metadata would belong to `BookTitle`, while each physical
or digital copy would be modeled as `BookCopy`.

```mermaid
classDiagram
    class BookTitle {
        +int id
        +str title
        +str author
        +str isbn
    }

    class BookCopy {
        +int id
        +int book_title_id
        +bool is_available
    }

    class Loan {
        +int id
        +int reader_id
        +int copy_id
        +date loaned_on
        +date due_date
        +date|None returned_on
    }

    class Reader {
        +int id
    }

    BookTitle "1" --> "*" BookCopy : contains
    BookCopy "1" --> "*" Loan : is loaned in
    Reader "1" --> "*" Loan : creates
```
