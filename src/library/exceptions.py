class LibraryError(Exception):
    """base Exception for services"""

    # def __init__(self, message: str, *args):
    #     self.message = message
    #     if message is None:
    #         super().__init__(*args)
    #     else:
    #         super().__init__(message, *args)
            

class BookNotFoundError(LibraryError):
    pass

class ReaderNotFoundError(LibraryError):
    pass


class BookNotAvailableError(LibraryError):
    pass


class LoanLimitExceededError(LibraryError):
    pass