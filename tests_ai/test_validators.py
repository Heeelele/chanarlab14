import pytest
from validators import is_valid_email, password_strength


@pytest.mark.parametrize("email,expected", [
    ("a@b.co", True), ("abc", False), ("", False),
    ("a@test.com", False), ("a@sub.test.com", True),
    ("a@b@c.co", False), ("a@local", False), ("@b.co", False),
    ("a@.com", True), ("A@TEST.COM", True),
])
def test_email(email, expected):
    assert is_valid_email(email) is expected


@pytest.mark.parametrize("pw,expected", [
    ("", "weak"), ("abcd123", "weak"), ("abcdefgh", "medium"),
    ("12345678", "medium"), ("!!!!!!!!", "medium"),
    ("abcdefg1", "strong"), ("1abcdefgh", "strong"),
])
def test_strength(pw, expected):
    assert password_strength(pw) == expected
