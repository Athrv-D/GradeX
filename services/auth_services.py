from fastapi import HTTPException, status
from fastapi.responses import JSONResponse
from google.auth.transport import requests
from google.oauth2 import id_token
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from config import settings
from db.models import User
from schemas.user import AuthProvider
from security.security import create_access_token, get_current_user

CLIENT_ID = settings.GOOGLE_CLIENT_ID

pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
)


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(password: str, user: User, db: Session):
    if not user.password_hash:
        return None
    check_exists = pwd_context.verify(password, user.password_hash)
    if not check_exists:
        return None
    return user.password_hash


def register_user(db: Session, data) -> User:
    role = getattr(data, "role", "student") or "student"
    if role == "teacher" and settings.TEACHER_INVITE_CODE:
        if (getattr(data, "invite_code", None) or "").strip() != settings.TEACHER_INVITE_CODE:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Invalid teacher invite code.",
            )

    user = User(
        name=data.name.strip(),
        email=data.email.strip().lower(),
        password_hash=hash_password(data.password),
        role=role,
        auth_provider=getattr(data, "auth_provider", AuthProvider.email),
        profile_picture=getattr(data, "profile_picture", None),
    )
    return user


def google_login_service(token: str, db: Session):
    idinfo = id_token.verify_oauth2_token(token, requests.Request(), CLIENT_ID)
    email = idinfo["email"].strip().lower()
    name = idinfo.get("name") or email.split("@")[0]
    picture = idinfo.get("picture")
    google_id = idinfo["sub"]

    user = db.query(User).filter(User.email == email).first()
    if not user:
        user = User(
            email=email,
            name=name,
            password_hash="",
            role="student",
            auth_provider=AuthProvider.google,
            profile_picture=picture,
            provider_id=google_id,
        )
        db.add(user)
        db.commit()
        db.refresh(user)

    http_token = create_access_token({"sub": str(user.id)})
    response = JSONResponse(
        {
            "message": "Login Successful",
            "role": user.role,
            "name": user.name,
        }
    )
    response.set_cookie(
        key="access_token",
        value=http_token,
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite="lax",
        max_age=604800,
    )
    return response


def login_user(db: Session, data):
    email = data.email.strip().lower()
    user = db.query(User).filter(User.email == email).first()
    global curr_user
    curr_user = user

    if not user:
        return "Email Wrong"

    password = verify_password(data.password, user, db)
    if not password:
        return "Password Wrong"

    token = create_access_token({"sub": str(user.id)})
    response = JSONResponse(
        {
            "message": "Login Successful",
            "role": user.role,
            "name": user.name,
        }
    )
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite="lax",
        max_age=604800,
    )
    return response


def user_info(email, password, db, user_id: int):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return None
    if not user.password_hash or not pwd_context.verify(password, user.password_hash):
        return False
    return user




 


