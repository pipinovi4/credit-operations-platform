from typing import Type, Optional
from pydantic import BaseModel, Field
from app.schemas import SchemaBase
from app.schemas.mixins import UUIDSchema, TimeStampSchema, SoftDeleteSchema, AuthSchema


class TelegramUserBase(SchemaBase):
    """
    Base schema shared across all user-related models.
    """
    telegram_id: int = Field(...)
    telegram_username: str = Field(...)
    chat_id: Optional[int] = None
    language: str = Field(...)
    country: str = Field(...)

class TelegramUserCreate(TelegramUserBase):
    pass

class TelegramUserUpdate(SchemaBase):
    telegram_id: Optional[int] = None
    telegram_username: Optional[str] = None
    chat_id: Optional[int] = None
    language: Optional[str] = None
    country: Optional[str] = None

class TelegramUserOut(TelegramUserBase, UUIDSchema, TimeStampSchema, SoftDeleteSchema):
    pass

class TelegramUserShort(TelegramUserBase):
    pass

class TelegramUserSchema:
    Base: Type[BaseModel] = TelegramUserBase
    Create: Type[BaseModel] = TelegramUserCreate
    Update: Type[BaseModel] = TelegramUserUpdate
    Out: Type[BaseModel] = TelegramUserOut
    Short: Type[BaseModel] = TelegramUserShort