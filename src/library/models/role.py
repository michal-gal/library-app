import enum


class Role(enum.StrEnum):
    """Roles that control access to API operations."""

    READER = "reader"
    ADMIN = "admin"
    LIBRARIAN = "librarian"