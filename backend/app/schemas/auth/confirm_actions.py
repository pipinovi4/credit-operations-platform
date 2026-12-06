from pydantic import BaseModel, EmailStr, field_validator


class ConfirmPasswordResetRequest(BaseModel):
    password: str
    confirm_password: str

    @field_validator("password")
    @classmethod
    def validate_password(cls, value: str) -> str:
        if len(value) < 6:
            raise ValueError("Password must contain at least 6 characters.")
        return value

    @field_validator("confirm_password")
    @classmethod
    def validate_confirm_password(cls, value: str) -> str:
        if len(value) < 6:
            raise ValueError("Password must contain at least 6 characters.")
        return value