# Pydantic request and response schemas for authentication and table queries.
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    created_at: datetime


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TableRow(BaseModel):
    multiplier: int
    result: int


class MultiplyNumbersRequest(BaseModel):
    left: int
    right: int


class MultiplyNumbersResponse(BaseModel):
    left: int
    right: int
    result: int


class MultiplicationQueryCreate(BaseModel):
    number: int = Field(ge=1, le=10, description="Base number between 1 and 10")


class MultiplicationQueryUpdate(BaseModel):
    number: Optional[int] = Field(default=None, ge=1, le=10, description="Base number between 1 and 10")


class MultiplicationQueryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    number: int
    table_values: list[TableRow]
    owner_id: int
    created_at: datetime
    updated_at: datetime
