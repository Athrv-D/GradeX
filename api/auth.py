from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.orm import Session

from config import settings
from core.templates import templates
from db.database import get_db
from db.models import User
from schemas.user import GoogleLoginRequest, UserCreate, UserLogin
from security.security import authenticate_user_from_cookie
from services.auth_services import google_login_service, login_user, register_user

router = APIRouter(prefix="/auth", tags=["Authentication"])


def _safe_next_url(next_url: Optional[str]) -> str:
    if next_url and next_url.startswith("/") and not next_url.startswith("//"):
        return next_url
    return ""


@router.post("/register")
async def register(data: UserCreate, db: Session = Depends(get_db)):
    if len(data.password) > 50 or len(data.password) < 8:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="The length of password must be between 8-50 characters",
        )

    normalized_email = data.email.strip().lower()
    check_existing_email = db.query(User).filter(User.email == normalized_email).first()
    if check_existing_email:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email already exists.")

    user = register_user(db, data)
    db.add(user)
    db.commit()
    db.refresh(user)

    return {
        "message": "Successfully Registered!",
        "name": user.name,
        "role": user.role,
    }


@router.get("/register")
def register_page(request: Request, next: Optional[str] = None):
    return templates.TemplateResponse(
        name="register.html",
        request=request,
        context={
            "google_client_id": settings.GOOGLE_CLIENT_ID,
            "invite_required": bool(settings.TEACHER_INVITE_CODE),
            "next_url": _safe_next_url(next),
        },
    )


@router.post("/login")
def login(data: UserLogin, db: Session = Depends(get_db)):
    user = login_user(db, data)
    if user == "Email Wrong":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found with this email.",
        )
    if user == "Password Wrong":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Wrong password.",
        )
    if user == "Wrong Information":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found, Wrong Credentials!",
        )
    return user


@router.get("/login")
def login_page(request: Request, next: Optional[str] = None):
    return templates.TemplateResponse(
        name="login.html",
        request=request,
        context={
            "google_client_id": settings.GOOGLE_CLIENT_ID,
            "next_url": _safe_next_url(next),
        },
    )


@router.get("/me")
def view_user(request: Request, db: Session = Depends(get_db)):
    user = authenticate_user_from_cookie(request=request, db=db)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "role": user.role,
        "profile_picture": user.profile_picture,
    }


@router.post("/logout")
def logout(response: Response):
    response.delete_cookie(key="access_token")
    return {"message": "Logged out"}


@router.post("/google")
def google_login(data: GoogleLoginRequest, db: Session = Depends(get_db)):
    return google_login_service(data.id_token, db)