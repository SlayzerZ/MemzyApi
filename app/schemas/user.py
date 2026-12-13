from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

class UserResponse(BaseModel):
    id: UUID
    first_name: str
    last_name: str
    email: str
    phone: str | None
    address: str | None
    role: str

    model_config = ConfigDict(from_attributes=True)

class UserProfile(BaseModel):
    id: UUID
    first_name: str
    last_name: str
    address: str | None
    role: str

    model_config = ConfigDict(from_attributes=True)
    
class UserRegister(BaseModel):
    first_name: str = Field(min_length=1, max_length=100)
    last_name: str = Field(min_length=1, max_length=100)
    email: str = Field(min_length=5, max_length=255)
    password: str = Field(min_length=8, max_length=128)
    phone: str | None = Field(default=None, max_length=20)
    address: str | None = Field(default=None, max_length=255)
    
class UserLogin(BaseModel):
    email: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int