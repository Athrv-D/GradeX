from enum import Enum
from typing import Annotated, Literal, Optional
from pydantic import BaseModel, EmailStr, Field


class AuthProvider(str, Enum):
    email = "email"
    google = "google"


class UserCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    password: Annotated[str, Field(..., min_length=8, max_length=50, description="Enter the Password")]
    role: Literal["student", "teacher"] = "student"
    invite_code: Optional[str] = None
    auth_provider: AuthProvider = AuthProvider.email
    profile_picture: Optional[str] = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class GoogleLoginRequest(BaseModel):
    id_token: str

