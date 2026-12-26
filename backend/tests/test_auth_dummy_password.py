
from app.services import auth_service


def test_known_user_password_is_verified():
    password = "a-strong-test-password-123"
    stored_hash = auth_service.hash_password(password)

    assert auth_service.verify_password_or_dummy(
        password,
        stored_hash,
    ) is True


def test_wrong_password_is_rejected():
    stored_hash = auth_service.hash_password(
        "a-strong-test-password-123"
    )

    assert auth_service.verify_password_or_dummy(
        "incorrect-password",
        stored_hash,
    ) is False


def test_unknown_user_uses_dummy_hash(monkeypatch):
    captured = {}

    def fake_verify(password, stored_hash):
        captured["password"] = password
        captured["stored_hash"] = stored_hash
        return False

    monkeypatch.setattr(
        auth_service.password_hasher,
        "verify",
        fake_verify,
    )

    result = auth_service.verify_password_or_dummy(
        "incorrect-password",
        None,
    )

    assert result is False
    assert captured["password"] == "incorrect-password"
    assert captured["stored_hash"] == (
        auth_service._DUMMY_PASSWORD_HASH
    )


def test_empty_password_is_rejected():
    assert auth_service.verify_password_or_dummy(
        "",
        None,
    ) is False
