from fastapi import HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.schemas.user import TokenResponse, UserLogin, UserRegister


def register_user(db: Session, payload: UserRegister) -> User:
    """Register a new user after checking for duplicate email or username."""
    normalized_email = payload.email.lower()
    existing = db.scalar(
        select(User).where(or_(User.email == normalized_email, User.username == payload.username))
    )
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email or username already exists.",
        )

    user = User(
        email=normalized_email,
        username=payload.username,
        hashed_password=hash_password(payload.password),
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A user with this email or username already exists.",
        ) from exc
    db.refresh(user)
    return user


def authenticate_user(db: Session, payload: UserLogin) -> TokenResponse:
    """Verify user credentials and return a signed JWT access token."""
    normalized_email = payload.email.lower()
    user = db.scalar(select(User).where(User.email == normalized_email))
    if user is None or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive.",
        )

    token = create_access_token(subject=user.id)
    return TokenResponse(access_token=token)


def get_user_by_id(db: Session, user_id: int) -> User | None:
    """Retrieve a user by primary key."""
    return db.get(User, user_id)
