class LibraryError(Exception):
    """base Exception for services"""


class BookNotFoundError(LibraryError):
    pass


class ReaderNotFoundError(LibraryError):
    pass


class BookNotAvailableError(LibraryError):
    pass


class LoanLimitExceededError(LibraryError):
    pass


class LoanNotFoundError(LibraryError):
    pass


class LoanAlreadyReturnedError(LibraryError):
    pass


class ReaderAlreadyExistsError(LibraryError):
    pass


class BookAlreadyExistsError(LibraryError):
    pass

class IncorrectPasswordError(LibraryError):
    pass

class AuthenticationError(LibraryError):
    pass

class ReaderHasLoansError(LibraryError):
    pass

class LoanAccessDeniedError(LibraryError):
    pass
