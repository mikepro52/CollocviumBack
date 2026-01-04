from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import timedelta
from .. import crud, schemas
from ..database import get_db
from ..auth import authenticate_user, create_access_token, get_current_user
from ..logger import log
from ..dependencies import rate_limiter_auth

router = APIRouter()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")


@router.post("/register", response_model=schemas.User)
def register(
        user: schemas.UserCreate,
        db: Session = Depends(get_db)
):
    log.info(f"Registering new user: {user.username}")

    db_user = crud.get_user_by_username(db, username=user.username)
    if db_user:
        log.warning(f"Username {user.username} already registered")
        raise HTTPException(
            status_code=400,
            detail="Username already registered"
        )

    new_user = crud.create_user(db=db, user=user)
    log.debug(f"User {new_user.id} registered successfully")
    return new_user


@router.post("/token", response_model=schemas.Token)
@rate_limiter_auth
def login_for_access_token(
        form_data: OAuth2PasswordRequestForm = Depends(),
        db: Session = Depends(get_db)
):
    log.info(f"Login attempt for user: {form_data.username}")

    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        log.warning(f"Failed login for user: {form_data.username}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token_expires = timedelta(minutes=30)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )

    log.debug(f"User {user.username} logged in successfully")
    return {"access_token": access_token, "token_type": "bearer"}


@router.get("/me", response_model=schemas.User)
def read_users_me(current_user: schemas.User = Depends(get_current_user)):
    log.debug(f"Fetching current user: {current_user.username}")
    return current_user