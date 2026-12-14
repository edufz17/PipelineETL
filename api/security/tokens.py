import os
from datetime import datetime, timedelta, UTC

import jwt
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.environ["JWT_SECRET_KEY"]
ALGORITHM = "HS256"
EXPIRE_MINUTES = int(os.environ["JWT_EXPIRE_MINUTES"])


def create_access_token(username: str, role: str) -> str:
    expiration = datetime.now(UTC) + timedelta(minutes=EXPIRE_MINUTES)

    payload = {
        "sub": username,
        "role": role,
        "exp": expiration,
    }

    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
