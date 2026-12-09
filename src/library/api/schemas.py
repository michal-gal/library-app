from pydantic import BaseModel, ConfigDict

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