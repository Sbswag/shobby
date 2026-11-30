import time
from typing import Optional
import jwt
from fastapi import Header, HTTPException, status
from werkzeug.security import check_password_hash, generate_password_hash
from config import settings


def hash_password(password: str) -> str:
    return generate_password_hash(password)


def verify_password(password: str, stored_hash: str) -> bool:
    if not stored_hash:
        return False
    return check_password_hash(stored_hash, password)


def create_token(user_id: str) -> str:
    payload = {
        "user": {"id": str(user_id)},
        "exp": int(time.time()) + settings.JWT_EXPIRY_SECONDS,
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)


def decode_token(token: str) -> Optional[dict]:
    try:
        return jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
    except jwt.PyJWTError:
        return None


def extract_user_id_from_headers(
    auth_token: Optional[str] = Header(default=None, alias="auth-token"),
    authorization: Optional[str] = Header(default=None, alias="Authorization"),
) -> Optional[str]:
    token = auth_token
    if not token and authorization and authorization.startswith("Bearer "):
        token = authorization[7:].strip()
    if not token:
        return None
    payload = decode_token(token)
    user_info = payload.get("user") if payload else None
    if not isinstance(user_info, dict) or "id" not in user_info:
        return None
    return str(user_info["id"])


def get_current_user_id(
    auth_token: Optional[str] = Header(default=None, alias="auth-token"),
    authorization: Optional[str] = Header(default=None, alias="Authorization"),
) -> str:
    user_id = extract_user_id_from_headers(auth_token=auth_token, authorization=authorization)
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"errors": "Please authenticate using a valid token"},
        )
    return user_id
