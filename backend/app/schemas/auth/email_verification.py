from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional
from uuid import UUID
from app.types.auth.email_token_type import EmailTokenType

class EmailTokenBase(BaseModel):
    email: EmailStr
    type: EmailTokenType

class EmailTokenCreate(BaseModel):
    email: EmailStr
    type: EmailTokenType
    user_id: Optional[UUID] = None
    meta: Optional[dict] = None

class EmailTokenRequest(BaseModel):
    email: EmailStr

class VerifyCodeRequest(BaseModel):
    email: EmailStr
    code: str

class EmailTokenVerify(BaseModel):
    email: EmailStr
    token: str  # code or link token
    type: EmailTokenType

class EmailTokenResponse(BaseModel):
    id: UUID
    email: EmailStr
    type: EmailTokenType

    is_used: bool
    expires_at: datetime
    created_at: datetime

    class Config:
        from_attributes = True

class TokenPayload:
    user_id: Optional[UUID]
    email: str
    type: str

class ChangeEmailRequest(BaseModel):
    email: EmailStr
