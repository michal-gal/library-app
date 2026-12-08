class LibraryError(Exception):
    """base Exception for services"""

class BookNotFoundError():
    pass

class ReaderNotFound():
    pass


class BookNotAvailableError(LibraryError):
    pass


class LoanLimitExceededError(LibraryError):
    pass