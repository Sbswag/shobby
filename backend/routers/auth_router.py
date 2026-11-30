from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from auth import create_token, hash_password, verify_password
from db import get_auth_repo
from db.base import AuthRepository
from schemas import LoginRequest, SignupRequest

router = APIRouter(tags=["auth"])


@router.post("/signup")
def signup(payload: SignupRequest, auth_repo: AuthRepository = Depends(get_auth_repo)):
    name = (payload.username or payload.name or "").strip()
    email = payload.email.strip().lower()
    password = payload.password

    if not name or not email or not password:
        return JSONResponse(
            status_code=400,
            content={"success": False, "errors": "Name, email, and password are required"},
        )

    if auth_repo.get_user_by_email(email):
        return JSONResponse(
            status_code=400,
            content={"success": False, "errors": "Existing user found with same email address"},
        )

    try:
        user = auth_repo.create_user(name=name, email=email, password_hash=hash_password(password))
    except ValueError as exc:
        return JSONResponse(
            status_code=400,
            content={"success": False, "errors": str(exc)},
        )
    token = create_token(user["id"])
    return {
        "success": True,
        "token": token,
        "user": {"id": user["id"], "name": user["name"], "email": user["email"]},
    }


@router.post("/login")
def login(payload: LoginRequest, auth_repo: AuthRepository = Depends(get_auth_repo)):
    email = payload.email.strip().lower()
    password = payload.password

    if not email or not password:
        return JSONResponse(
            status_code=400,
            content={"success": False, "errors": "Email and password are required"},
        )

    user = auth_repo.get_user_by_email(email)
    if not user:
        return {"success": False, "errors": "Wrong Email Id"}

    if not verify_password(password, user["password"]):
        return {"success": False, "errors": "Wrong Password"}

    token = create_token(user["id"])
    return {
        "success": True,
        "token": token,
        "user": {"id": user["id"], "name": user["name"], "email": user["email"]},
    }
