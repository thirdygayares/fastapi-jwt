from typing import Any

from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

from .jwt_utils import create_access_token, create_refresh_token, verify_jwt_token

app = FastAPI(title="FastAPI JWT", version="0.1.0")
security = HTTPBearer(auto_error=False)

# Dummy users only (for tutorial/demo)
DUMMY_USERS: dict[str, dict[str, Any]] = {
    "thirdy": {
        "id": "user-1",
        "username": "thirdy",
        "password": "demo123",
        "role": "admin",
        "full_name": "Thirdy Demo",
    },
    "maria": {
        "id": "user-2",
        "username": "maria",
        "password": "demo123",
        "role": "user",
        "full_name": "Maria Guest",
    },
}


class LoginRequest(BaseModel):
    username: str
    password: str


class RefreshRequest(BaseModel):
    refresh_token: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


@app.get("/")
def read_root():
    return {
        "message": "FastAPI JWT beginner demo",
        "docs": "/docs",
        "login_hint": {"username": "thirdy", "password": "demo123"},
    }


def authenticate_dummy_user(username: str, password: str) -> dict[str, Any]:
    user = DUMMY_USERS.get(username)
    if not user or user["password"] != password:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    return user


def build_token_payload(user: dict[str, Any]) -> dict[str, Any]:
    return {
        "sub": user["id"],
        "username": user["username"],
        "role": user["role"],
    }


@app.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest):
    user = authenticate_dummy_user(payload.username, payload.password)
    token_payload = build_token_payload(user)

    return {
        "access_token": create_access_token(token_payload),
        "refresh_token": create_refresh_token(token_payload),
        "token_type": "bearer",
    }


def get_access_payload(credentials: HTTPAuthorizationCredentials | None = Depends(security)) -> dict[str, Any]:
    if credentials is None:
        raise HTTPException(status_code=401, detail="Missing Bearer token")

    payload = verify_jwt_token(credentials.credentials)
    if payload.get("token_type") != "access":
        raise HTTPException(status_code=401, detail="Access token required")
    return payload


@app.get("/me")
def me(payload: dict[str, Any] = Depends(get_access_payload)):
    return {
        "user_id": payload["sub"],
        "username": payload["username"],
        "role": payload["role"],
        "message": "You used a valid access token",
    }


@app.post("/refresh", response_model=TokenResponse)
def refresh_tokens(payload: RefreshRequest):
    decoded = verify_jwt_token(payload.refresh_token)

    if decoded.get("token_type") != "refresh":
        raise HTTPException(status_code=401, detail="Refresh token required")

    next_payload = {
        "sub": decoded["sub"],
        "username": decoded["username"],
        "role": decoded["role"],
    }

    return {
        "access_token": create_access_token(next_payload),
        "refresh_token": create_refresh_token(next_payload),
        "token_type": "bearer",
    }
