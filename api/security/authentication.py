from api.repositories.users import get_user_by_username
from api.security.passwords import hash_password, verify_password

_DUMMY_HASH = hash_password("dummy-password")


def authenticate_user(username: str, password: str) -> str | None:
    user = get_user_by_username(username)

    if user is None:
        verify_password(password, _DUMMY_HASH)
        return None

    stored_hash, role = user
    if verify_password(password, stored_hash):
        return role

    return None
