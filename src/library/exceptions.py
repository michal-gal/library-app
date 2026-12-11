class LibraryError(Exception):
    """Base exception for domain and application service errors."""


class BookNotFoundError(LibraryError):
    """Raised when a requested book does not exist."""


class ReaderNotFoundError(LibraryError):
    """Raised when a requested reader does not exist."""


class BookNotAvailableError(LibraryError):
    """Raised when a book is already borrowed."""


class LoanLimitExceededError(LibraryError):
    """Raised when a reader has reached the active-loan limit."""


class LoanNotFoundError(LibraryError):
    """Raised when a requested loan does not exist."""


class LoanAlreadyReturnedError(LibraryError):
    """Raised when a loan has already been returned."""


class ReaderAlreadyExistsError(LibraryError):
    """Raised when a reader with the same email already exists."""


class BookAlreadyExistsError(LibraryError):
    """Raised when a book with the same ISBN already exists."""


class IncorrectPasswordError(LibraryError):
    """Raised when supplied credentials contain an incorrect password."""


class AuthenticationError(LibraryError):
    """Raised when login or bearer-token authentication fails."""


class ReaderHasLoansError(LibraryError):
    """Raised when deleting a reader who still has loan history."""


class LoanAccessDeniedError(LibraryError):
    """Raised when a reader tries to access or return another reader's loan."""
