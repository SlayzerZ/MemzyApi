from uuid import UUID

from pydantic import BaseModel, ConfigDict

class UserResponse(BaseModel):
    id: UUID
    first_name: str
    last_name: str
    email: str
    phone: str | None
    address: str | None
    # password: str

    model_config = ConfigDict(from_attributes=True)

class UserProfile(BaseModel):
    id: UUID
    first_name: str
    last_name: str
    # email: str
    # phone: str | None
    address: str | None
    # password: str

    model_config = ConfigDict(from_attributes=True)
