from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPBearer
from jose import JWTError, jwt
from sqlalchemy.orm import Session

from config import settings
from db.database import get_db
from db.models import User

EXAM_ATTEMPT_COOKIE_NAME = "exam_attempt_token"

security = HTTPBearer(auto_error=False)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(days=7))
    to_encode.update({"exp": expire})
    return jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )


def authenticate_user_from_cookie(request: Request, db: Session) -> Optional[User]:
    token = request.cookies.get("access_token")
    if not token:
        return None

    if token.startswith("Bearer "):
        token = token.split(" ", 1)[1]

    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
        )
        sub = payload.get("sub")
        if sub is None:
            return None
        user_id = int(sub)
    except (JWTError, ValueError, TypeError):
        return None

    return db.query(User).filter(User.id == user_id).first()


def get_optional_user(request: Request, db: Session = Depends(get_db)) -> Optional[User]:
    return authenticate_user_from_cookie(request, db)


def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    user = authenticate_user_from_cookie(request, db)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )
    return user


def require_teacher_api(current_user: User = Depends(get_current_user)) -> User:
    if (current_user.role or "").lower() != "teacher":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Teacher access required",
        )
    return current_user


def require_teacher_page(request: Request, db: Session) -> Optional[User]:
    user = authenticate_user_from_cookie(request, db)
    if not user or (user.role or "").lower() != "teacher":
        return None
    return user


def get_attempt_token_from_cookie(request: Request) -> Optional[str]:
    return request.cookies.get(EXAM_ATTEMPT_COOKIE_NAME)


def get_attempt_from_cookie(request: Request, db: Session = Depends(get_db)):
    from db.models import ExamAttempt

    token = get_attempt_token_from_cookie(request)
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No active exam session cookie found",
        )
    attempt = db.query(ExamAttempt).filter(ExamAttempt.attempt_token == token).first()
    if not attempt:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired exam session",
        )
    return attempt

    
