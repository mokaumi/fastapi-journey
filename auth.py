from datetime import datetime, timedelta
from typing import Optional
from passlib.context import CryptContext
import jwt

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer


# Configure passlib to use bcrypt for secure password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Production Secret Keys should come from environment variables.
# We will use hardcoded strings for now and secure them during deployment!
SECRET_KEY = "SUPER_SECRET_DONT_TELL_ANYONE" 
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# 1. Utility to turn plain text passwords into safe hashes
def hash_password(password: str) -> str:
    return pwd_context.hash(password)

# 2. Utility to verify a user login password against the stored hash
def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

# 3. Utility to generate a temporary JWT Access Token
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt



# This tells FastAPI to look for an "Authorization: Bearer <TOKEN>" header in requests
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

def get_current_user(token: str = Depends(oauth2_scheme)) -> str:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        # Decode the encrypted token using our secret key
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
        return username  # Return the verified user's identity
    except jwt.PyJWTError:
        raise credentials_exception
