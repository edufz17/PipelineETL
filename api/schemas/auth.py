from typing import Literal

from pydantic import BaseModel


class TokenResponse(BaseModel):
    """OAuth2 bearer token response."""

    access_token: str
    token_type: str = "bearer"


class CurrentUser(BaseModel):
    """Authenticated user extracted from a validated JWT."""

    username: str
    role: Literal["analyst", "admin"]