
from fastapi import APIRouter, Depends, status

from library.api.dependencies import ReaderServiceDep, require_role
from library.api.schemas import ReaderCreate, ReaderOut
from library.models.reader import Reader
from library.models.role import Role

router = APIRouter(prefix="/readers", tags=["readers"], dependencies=[Depends(require_role(Role.ADMIN))],)

@router.post("", response_model=ReaderOut, status_code=status.HTTP_201_CREATED,)
def create_reader(data: ReaderCreate, reader_service: ReaderServiceDep) -> Reader:
    """Create a reader or staff member. Access: administrator."""
    return reader_service.register_reader(data.first_name, data.last_name, data.email, data.password, data.role)

@router.get("", response_model=list[ReaderOut])
def list_readers(reader_service: ReaderServiceDep) -> list[Reader]:
    """List all readers and staff members. Access: administrator."""
    return reader_service.list_readers()

@router.get("/{reader_id}", response_model=ReaderOut)
def get_reader_by_id(reader_id: int, reader_service: ReaderServiceDep) -> Reader:
    """Return a reader by identifier. Access: administrator."""
    return reader_service.get_reader(reader_id)

@router.delete("/{reader_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_reader(reader_id: int, reader_service: ReaderServiceDep) -> None:
    """Delete a reader by identifier. Access: administrator."""
    reader_service.delete_reader(reader_id)
