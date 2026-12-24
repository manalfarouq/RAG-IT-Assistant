"""Login and registration"""
from pydantic import BaseModel, EmailStr, Field, field_validator


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)

    @field_validator("password")
    @classmethod
    def fits_in_bcrypt(cls, value: str) -> str:
        if len(value.encode()) > 72:
            raise ValueError("72 bytes at most")
        return value


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
