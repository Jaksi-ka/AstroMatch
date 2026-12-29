from datetime import date, time
from pydantic import BaseModel, Field, field_validator


class BirthProfile(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    birth_date: date
    birth_time: time | None = None
    birthplace: str = Field(min_length=1, max_length=200)

    @field_validator("name", "birthplace", mode="before")
    @classmethod
    def validate_text(cls, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("This field cannot be empty")
        return value.strip()

    @field_validator("birth_date")
    @classmethod
    def validate_birth_date(cls, value):
        if value > date.today():
            raise ValueError("Birth date cannot be in the future")
        return value

    @property
    def has_birth_time(self) -> bool:
        return self.birth_time is not None
