import enum


class Role(enum.StrEnum):
    READER = "reader"
    ADMIN = "admin"
    LIBRARIAN = "librarian"