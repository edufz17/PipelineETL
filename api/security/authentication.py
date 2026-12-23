from functools import lru_cache

from api.repositories.users import get_user_by_username
from api.security.passwords import hash_password, verify_password


@lru_cache(maxsize=1)
def _get_dummy_hash() -> str:
    """Generate and cache a dummy hash once to mitigate user enumeration timing attacks."""
    return hash_password("dummy-password")


def authenticate_user(username: str, password: str) -> str | None:
    user = get_user_by_username(username)

    if user is None:
        verify_password(password, _get_dummy_hash())
        return None

    stored_hash, role = user
    if verify_password(password, stored_hash):
        return role

    return None
