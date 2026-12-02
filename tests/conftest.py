    
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from library.database import Base
from library.models import Book, Loan, Reader


@pytest.fixture
def session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    with Session(engine) as session:
        yield session

    Base.metadata.drop_all(engine)