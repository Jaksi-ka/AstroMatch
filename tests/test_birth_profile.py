from datetime import date, timedelta

import pytest
from pydantic import ValidationError

from src.birth_profile import BirthProfile


def valid_profile(**overrides):
    data = {
        "name": "Test User",
        "birth_date": "2000-06-15",
        "birth_time": "08:30",
        "birthplace": "Colombo, Sri Lanka",
    }
    data.update(overrides)
    return BirthProfile(**data)


def test_valid_birth_profile():
    profile = valid_profile()
    assert profile.name == "Test User"
    assert profile.birth_date == date(2000, 6, 15)


def test_empty_name():
    with pytest.raises(ValidationError):
        valid_profile(name="")


def test_future_birth_date():
    with pytest.raises(ValidationError):
        valid_profile(birth_date=date.today() + timedelta(days=1))


def test_empty_birthplace():
    with pytest.raises(ValidationError):
        valid_profile(birthplace="   ")


def test_optional_birth_time():
    profile = valid_profile(birth_time=None)
    assert profile.has_birth_time is False


def test_known_birth_time():
    profile = valid_profile()
    assert profile.has_birth_time is True


def test_invalid_birth_time():
    with pytest.raises(ValidationError):
        valid_profile(birth_time="25:90")


def test_whitespace_removal():
    profile = valid_profile(name="  Test User  ")
    assert profile.name == "Test User"


def test_invalid_birth_date():
    with pytest.raises(ValidationError):
        valid_profile(birth_date="2000-02-30")
