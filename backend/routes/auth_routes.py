"""Auth routes — register, login, me."""
from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel

from backend.middleware.auth import (
    authenticate_user, register_user, create_access_token, get_current_user
)

router = APIRouter()


class RegisterRequest(BaseModel):
    username: str
    password: str


@router.post("/register", summary="Register a new user")
def register(body: RegisterRequest):
    register_user(body.username, body.password)
    token = create_access_token({"sub": body.username})
    return {"access_token": token, "token_type": "bearer", "username": body.username}


@router.post("/login", summary="Login and get JWT token")
def login(form: OAuth2PasswordRequestForm = Depends()):
    user = authenticate_user(form.username, form.password)
    token = create_access_token({"sub": user["username"]})
    return {"access_token": token, "token_type": "bearer", "username": user["username"]}


@router.get("/me", summary="Get current user info")
def me(current_user: dict = Depends(get_current_user)):
    return {"username": current_user["username"], "role": current_user.get("role", "user")}
