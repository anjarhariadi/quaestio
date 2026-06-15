from app.core.security import create_access_token, decode_token, hash_password, verify_password


def test_hash_and_verify_password():
    password = "test_password_123"
    hashed = hash_password(password)
    assert hashed != password
    assert verify_password(password, hashed) is True
    assert verify_password("wrong_password", hashed) is False


def test_create_and_decode_token():
    data = {"sub": "admin"}
    token = create_access_token(data)
    assert isinstance(token, str)

    decoded = decode_token(token)
    assert decoded is not None
    assert decoded["sub"] == "admin"


def test_decode_invalid_token():
    result = decode_token("invalid_token_string")
    assert result is None
