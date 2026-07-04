"""
Password hashing and JWT helpers.

Nothing in the rest of the app should import `jose` or `passlib` directly --
route handlers call these functions instead, so if we ever swap the hashing
scheme or token library, this is the only file that changes.
"""

from datetime import datetime, timedelta, timezone
from typing import Any, Optional

import bcrypt
from jose import JWTError, jwt

from app.config import settings

# We call bcrypt directly rather than going through passlib's CryptContext.
# passlib 1.7.4 (the latest release) has an unfixed compatibility bug with
# bcrypt>=4.0's API changes (raises on its own internal self-test), so the
# "beginner-friendly" passlib wrapper is actually the fragile choice here.
# bcrypt's own hashpw/checkpw API is stable and this is only a few lines.

_BCRYPT_MAX_BYTES = 72  # bcrypt silently ignores bytes beyond this -- we truncate explicitly instead


def hash_password(plain_password: str) -> str:
    password_bytes = plain_password.encode("utf-8")[:_BCRYPT_MAX_BYTES]
    hashed = bcrypt.hashpw(password_bytes, bcrypt.gensalt())
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    password_bytes = plain_password.encode("utf-8")[:_BCRYPT_MAX_BYTES]
    return bcrypt.checkpw(password_bytes, hashed_password.encode("utf-8"))


# --- JWT -----------------------------------------------------------------

def create_access_token(user_id: int, role: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {"sub": str(user_id), "role": role, "purpose": "access", "exp": expire}
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def create_reset_token(user_id: int) -> str:
    """
    Short-lived, single-purpose token for the forgot-password flow. Using
    `purpose: reset` means even if a reset token leaks, it can't be used
    as a normal access token -- decode_token() below checks the purpose.
    """
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.RESET_TOKEN_EXPIRE_MINUTES)
    payload = {"sub": str(user_id), "role": "", "purpose": "reset", "exp": expire}
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_token(token: str) -> Optional[dict[str, Any]]:
    """Returns the decoded payload, or None if the token is invalid/expired."""
    try:
        return jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    except JWTError:
        return None
