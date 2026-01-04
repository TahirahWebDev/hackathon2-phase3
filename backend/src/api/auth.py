from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import Optional
import jwt
from jwt.exceptions import InvalidTokenError
import os
from datetime import datetime, timedelta
from sqlmodel import Session, select
from ..database import get_session
from ..models.user import User as UserModel
from ..services.user_service import UserService
from ..services.auth_service import AuthService

router = APIRouter()

# Security scheme
security = HTTPBearer()


class User(BaseModel):
    id: str
    email: str
    name: str


class SignupRequest(BaseModel):
    email: str
    password: str
    name: Optional[str] = None


class SigninRequest(BaseModel):
    email: str
    password: str


class AuthResponse(BaseModel):
    access_token: str
    token_type: str
    user: dict


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=30)
    to_encode.update({"exp": expire})

    # Ensure the user ID is stored as 'user_id' in the token for compatibility with other endpoints
    if "sub" in to_encode and "user_id" not in to_encode:
        to_encode["user_id"] = to_encode["sub"]

    encoded_jwt = jwt.encode(to_encode, os.getenv("SECRET_KEY", "fallback-secret"), algorithm="HS256")
    return encoded_jwt


def verify_token(token: str) -> Optional[User]:
    """
    Verify the JWT token and return user data.
    """
    try:
        payload = jwt.decode(token, os.getenv("SECRET_KEY", "fallback-secret"), algorithms=["HS256"])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"WWW-Authenticate": "Bearer"},
            )
        # Fetch user from database
        from ..database import get_session
        with next(get_session()) as session:
            user = session.get(UserModel, user_id)
            if user:
                return User(id=str(user.id), email=user.email, name=user.name)
            else:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Could not validate credentials",
                    headers={"WWW-Authenticate": "Bearer"},
                )
    except InvalidTokenError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )


@router.post("/signup")
def signup(request: SignupRequest, session: Session = Depends(get_session)):
    """
    Register a new user.
    """
    try:
        print(f"Signup attempt for email: {request.email}")

        # Check if user already exists
        existing_user = session.exec(select(UserModel).where(UserModel.email == request.email)).first()
        print(f"Existing user check: {existing_user}")

        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400,
                detail="User with this email already exists"
            )

        # Create new user
        user = UserService.create_user(session, request.email, request.password, request.name)
        print(f"Created user: {user}")

        # Create access token
        access_token = create_access_token(data={"sub": str(user.id)})
        print(f"Created access token for user ID: {user.id}, token: {access_token[:30]}...")

        print("Signup successful")
        return AuthResponse(
            access_token=access_token,
            token_type="bearer",
            user={"id": str(user.id), "email": user.email, "name": user.name}
        )
    except ValueError as e:
        print(f"Signup value error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400,
            detail=str(e)
        )
    except Exception as e:
        print(f"Signup error: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred during signup: {str(e)}"
        )


@router.post("/signin")
def signin(request: SigninRequest, session: Session = Depends(get_session)):
    """
    Authenticate a user and return an access token.
    """
    try:
        print(f"Signin attempt for email: {request.email}")

        # Authenticate user
        user = AuthService.authenticate_user(session, request.email, request.password)
        print(f"User found: {user}")

        if not user:
            print("Authentication failed - user not found or invalid credentials")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password"
            )

        print(f"Creating access token for user ID: {user.id}")
        # Create access token
        access_token = create_access_token(data={"sub": str(user.id)})
        print(f"Created access token for user ID: {user.id}, token: {access_token[:30]}...")

        print("Signin successful")
        return AuthResponse(
            access_token=access_token,
            token_type="bearer",
            user={"id": str(user.id), "email": user.email, "name": user.name}
        )
    except Exception as e:
        print(f"Signin error: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An error occurred during signin: {str(e)}"
        )


async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> User:
    """
    Get the current authenticated user from the token.
    """
    token = credentials.credentials
    user = verify_token(token)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user


def get_current_user_id(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    """
    Get the current authenticated user ID from the token.
    """
    token = credentials.credentials
    user = verify_token(token)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return user.id