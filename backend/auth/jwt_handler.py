"""JWT token creation and verification for LearnPilot AI.

Uses HS256 symmetric signing. The secret is read from the
``JWT_SECRET_KEY`` environment variable (falls back to a dev-only default).
"""

import os
from datetime import datetime, timedelta, timezone

import jwt

SECRET_KEY = os.getenv("JWT_SECRET_KEY", "learnpilot-dev-secret-change-in-prod")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """Create a signed JWT containing *data* as claims.

    Parameters
    ----------
    data : dict
        Payload claims (e.g. ``{"sub": "user@example.com", "role": "teacher"}``).
    expires_delta : timedelta, optional
        Custom expiry duration. Defaults to ``ACCESS_TOKEN_EXPIRE_MINUTES``.

    Returns
    -------
    str
        Encoded JWT string.
    """
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def verify_token(token: str) -> dict | None:
    """Decode and verify a JWT token.

    Returns
    -------
    dict or None
        Decoded payload on success, ``None`` on any verification failure.
    """
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.PyJWTError:
        return None
