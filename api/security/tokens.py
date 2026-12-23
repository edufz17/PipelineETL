import os
from datetime import datetime, timedelta, UTC

import jwt
from dotenv import load_dotenv

load_dotenv()

ALGORITHM = "HS256"
DEFAULT_EXPIRE_MINUTES = 30


def _get_jwt_settings() -> tuple[str, int]:
    """Load and validate JWT configuration from environment variables."""
    secret_key = os.getenv("JWT_SECRET_KEY", "").strip()
    if not secret_key:
        raise RuntimeError("Missing or empty JWT_SECRET_KEY environment variable.")

    raw_expire = os.getenv("JWT_EXPIRE_MINUTES", str(DEFAULT_EXPIRE_MINUTES)).strip()
    try:
        expire_minutes = int(raw_expire)
    except ValueError as exc:
        raise ValueError(
            "Invalid JWT_EXPIRE_MINUTES environment variable: must be an integer."
        ) from exc

    if expire_minutes <= 0:
        raise ValueError("JWT_EXPIRE_MINUTES must be greater than 0.")

    return secret_key, expire_minutes


def create_access_token(username: str, role: str) -> str:
    secret_key, expire_minutes = _get_jwt_settings()
    expiration = datetime.now(UTC) + timedelta(minutes=expire_minutes)

    payload = {
        "sub": username,
        "role": role,
        "exp": expiration,
    }

    return jwt.encode(payload, secret_key, algorithm=ALGORITHM)


def decode_access_token(token: str) -> dict | None:
    secret_key, _ = _get_jwt_settings()
    try:
        payload = jwt.decode(
            token,
            secret_key,
            algorithms=[ALGORITHM],
            options={"require": ["sub", "role", "exp"]},
        )

        if not payload["sub"] or payload["role"] not in ("admin", "analyst"):
            return None

        return payload

    except jwt.InvalidTokenError:
        return None
