from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import hash_password, verify_password, create_access_token

from app.models.user import User
from app.schemas.user import UserLogin, UserResponse, UserCreate, TokenResponse
from app.dependencies.auth import get_current_username


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register(user: UserCreate, db: Session = Depends(get_db)):
    username_db = db.query(User).filter(User.username == user.username).first()
    if username_db:
        raise HTTPException(status_code=409, detail="Username is already taken.")

    email_db = db.query(User).filter(User.email == user.email).first()
    if email_db:
        raise HTTPException(status_code=409, detail="Email is already taken.")

    new_user = User(
        username=user.username,
        email=user.email,
        hashed_password=hash_password(user.password)
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


@router.post("/login", response_model=TokenResponse)
def login(user: UserLogin, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.username == user.username).first()
    if not db_user:
        raise HTTPException(status_code=401, detail="Invalid credentials.")

    password_ver = verify_password(user.password, db_user.hashed_password)
    if not password_ver:
        raise HTTPException(status_code=401, detail="Invalid credentials.")

    access_token = create_access_token(
        data={"sub": db_user.username}
    )

    return {
        'access_token': access_token,
        'token_type': 'bearer'
    }


@router.get('/me', response_model=UserResponse)
def get_me(
        current_username: str = Depends(get_current_username),
        db: Session = Depends(get_db)
):
    db_user = db.query(User).filter(User.username == current_username).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="Invalid credentials.")

    return db_user
