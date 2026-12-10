import re
from pydantic import BaseModel, Field, field_validator

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

class RegisterInput(BaseModel):
    email: str = Field(min_length=5, max_length=255)
    display_name: str = Field(min_length=2, max_length=80)
    password: str = Field(min_length=8, max_length=128)
    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        value = value.strip().lower()
        if not EMAIL_RE.match(value):
            raise ValueError("Escribe un correo electrónico válido.")
        return value

class LoginInput(BaseModel):
    email: str = Field(min_length=5, max_length=255)
    password: str = Field(min_length=1, max_length=128)
    @field_validator("email")
    @classmethod
    def normalize_email(cls, value: str) -> str:
        value = value.strip().lower()
        if not EMAIL_RE.match(value):
            raise ValueError("Escribe un correo electrónico válido.")
        return value

class JournalInput(BaseModel):
    emotions: list[str] = Field(min_length=1, max_length=6)
    intensity: int | None = Field(default=None, ge=1, le=10)
    situation: str = Field(default="", max_length=2000)
    reflection: str = Field(default="", max_length=3000)
    strategies: list[str] = Field(default_factory=list, max_length=8)

class ChatInput(BaseModel):
    message: str = Field(min_length=1, max_length=1200)
