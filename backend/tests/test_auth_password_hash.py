
from app.services.auth_service import (
    hash_password,
    verify_password,
)


def test_password_hash_is_not_plain_text():
    password = "a-strong-test-password-123"

    stored_hash = hash_password(password)

    assert stored_hash != password
    assert len(stored_hash) > 30


def test_correct_password_verifies():
    password = "a-strong-test-password-123"

    stored_hash = hash_password(password)

    assert verify_password(password, stored_hash) is True


def test_incorrect_password_does_not_verify():
    stored_hash = hash_password(
        "a-strong-test-password-123"
    )

    assert verify_password(
        "a-different-password-123",
        stored_hash,
    ) is False


def test_malformed_hash_does_not_crash():
    assert verify_password(
        "a-strong-test-password-123",
        "not-a-valid-password-hash",
    ) is False


def test_empty_values_are_rejected():
    assert verify_password("", "some-hash") is False
    assert verify_password("some-password", "") is False
