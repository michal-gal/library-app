from datetime import date

from pydantic import BaseModel, ConfigDict, Field

from library.models import Role


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"

class ReaderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    first_name: str
    last_name: str
    email: str
    role: Role

class BookIn(BaseModel):

    title: str = Field(min_length=1, max_length=200)
    author: str = Field(min_length=1, max_length=100)
    isbn: str = Field(min_length=1, max_length=20)
    
class BookOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    author: str
    isbn: str
    is_available: bool

class ReaderCreate(BaseModel):

    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    email: str = Field(min_length=3, max_length=100)
    password: str = Field(min_length=8, max_length=100)
    role: Role = Role.READER

class LoanCreate(BaseModel):
    book_id: int

class LoanOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    book_id: int
    reader_id: int
    loaned_on: date
    due_date: date
    returned_on: date | None