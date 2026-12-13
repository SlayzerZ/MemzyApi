from app.middleware.password import (
    hash_password,
    verify_password,
    needs_rehash,
)


def test_password_is_hashed():
    password = "MiamzyPassword123!"

    hashed = hash_password(password)

    assert hashed != password
    assert hashed.startswith("$argon2id$")


def test_password_verification_success():
    password = "MiamzyPassword123!"
    hashed = hash_password(password)

    assert verify_password(password, hashed) is True


def test_password_verification_failure():
    hashed = hash_password("MiamzyPassword123!")

    assert verify_password("WrongPassword123!", hashed) is False


def test_same_password_produces_different_hashes():
    password = "MiamzyPassword123!"

    hash1 = hash_password(password)
    hash2 = hash_password(password)

    assert hash1 != hash2


def test_password_hash_does_not_need_rehash():
    hashed = hash_password("MiamzyPassword123!")

    assert needs_rehash(hashed) is False
