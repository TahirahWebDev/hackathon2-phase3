from datetime import datetime, timedelta
from typing import Optional
from sqlmodel import Session
from sqlmodel import select
from passlib.context import CryptContext
from jose import JWTError, jwt
from ..models.user import User
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Password hashing context - use multiple schemes with bcrypt as primary
pwd_context = CryptContext(
    schemes=["bcrypt", "argon2", "pbkdf2_sha256"],
    deprecated="auto",
    bcrypt__rounds=12
)

# JWT settings
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-change-in-production")
ALGORITHM = os.getenv("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))


class AuthException(Exception):
    """Custom exception for authentication errors"""
    pass


class AuthService:
    ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30"))

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verify a plain password against a hashed password."""
        try:
            return pwd_context.verify(plain_password, hashed_password)
        except Exception as e:
            print(f"Password verification error: {e}")
            return False

    @staticmethod
    def get_password_hash(password: str) -> str:
        """Generate a hash for a plain password."""
        try:
            # Ensure password is not too long for bcrypt (max 72 bytes)
            # Truncate if necessary
            password_bytes = password.encode('utf-8')
            if len(password_bytes) > 72:
                # Truncate to 72 bytes, then decode back to string
                truncated_password = password_bytes[:72].decode('utf-8', errors='ignore')
            else:
                truncated_password = password

            # Double-check length before hashing
            if len(truncated_password.encode('utf-8')) > 72:
                # If still too long after decoding, truncate more aggressively
                truncated_password = truncated_password[:70]  # Leave a little buffer

            return pwd_context.hash(truncated_password)
        except Exception as e:
            print(f"Password hashing error: {e}")
            # If bcrypt fails for any reason, try with a fallback algorithm
            try:
                # Use the secondary algorithm
                return pwd_context.hash(truncated_password, scheme="pbkdf2_sha256")
            except Exception as fallback_error:
                print(f"Fallback hashing also failed: {fallback_error}")
                # If all else fails, raise a more descriptive error
                raise ValueError(f"Password could not be hashed: {str(e)}")

    @staticmethod
    def authenticate_user(session: Session, email: str, password: str) -> Optional[User]:
        # Use select instead of session.query
        statement = select(User).where(User.email == email)
        user = session.exec(statement).first()  # Use exec for SQLModel sessions

        if not user or not AuthService.verify_password(password, user.hashed_password):
            return None
        return user

    @staticmethod
    def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
        """Create a JWT access token."""
        to_encode = data.copy()
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=15)
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
        return encoded_jwt