
from fastapi import APIRouter, Depends, status

from library.api.dependencies import BookServiceDep, get_current_reader, require_role
from library.api.schemas import BookIn, BookOut
from library.models.book import Book
from library.models.role import Role

router = APIRouter(prefix="/books", tags=["books"])

@router.post(
    "",
    response_model=BookOut,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_role(Role.LIBRARIAN))],
)
def add_book(book_service: BookServiceDep, data: BookIn) -> Book:
    """Create a book. Access: librarian."""
    return book_service.add_book(data.title, data.author, data.isbn)

@router.get("", response_model=list[BookOut], dependencies=[Depends(get_current_reader)])
def list_books(book_service: BookServiceDep) -> list[Book]:
    """List all books. Access: authenticated user."""
    return book_service.list_books()

@router.get("/{book_id}", response_model=BookOut, dependencies=[Depends(get_current_reader)])
def get_book_by_id(book_id: int, book_service: BookServiceDep) -> Book:
    """Return a book by its identifier."""
    return book_service.book_by_id(book_id)