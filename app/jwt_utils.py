from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
from fastapi import HTTPException

from .settings import settings

ALGORITHM = "HS256"


def create_jwt_token(
    user_data: dict[str, Any],
    secret: str = settings.JWT_SECRET_KEY,
    expires_in: int = settings.JWT_ACCESS_TOKEN_EXPIRES,
    token_type: str = "access",
) -> str:
    payload = user_data.copy()
    payload["token_type"] = token_type
    payload["iat"] = datetime.now(UTC)
    payload["exp"] = datetime.now(UTC) + timedelta(seconds=expires_in)
    return jwt.encode(payload, secret, algorithm=ALGORITHM)


def create_access_token(user_data: dict[str, Any]) -> str:
    return create_jwt_token(
        user_data=user_data,
        expires_in=settings.JWT_ACCESS_TOKEN_EXPIRES,
        token_type="access",
    )


def create_refresh_token(user_data: dict[str, Any]) -> str:
    return create_jwt_token(
        user_data=user_data,
        expires_in=settings.JWT_REFRESH_TOKEN_EXPIRES,
        token_type="refresh",
    )


def verify_jwt_token(token: str, secret: str = settings.JWT_SECRET_KEY) -> dict[str, Any]:
    try:
        payload = jwt.decode(token, secret, algorithms=[ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError as exc:
        raise HTTPException(status_code=401, detail="Token expired") from exc
    except jwt.InvalidTokenError as exc:
        raise HTTPException(status_code=401, detail="Invalid token") from exc
