import bcrypt
from jose import JWTError, jwt
from datetime import datetime, timedelta
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

# ── Config ────────────────────────────────────────────────
# In a future step this will move to an environment variable.
# For now it's a hardcoded secret used to sign tokens.
SECRET_KEY = "change-this-before-deploying"
ALGORITHM  = "HS256"
TOKEN_EXPIRE_HOURS = 24

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


# ── Password hashing ──────────────────────────────────────

def hash_password(plain: str) -> str:
    """Hash a plain-text password. Returns a string safe to store in the DB."""
    return bcrypt.hashpw(plain.encode(), bcrypt.gensalt()).decode()


def verify_password(plain: str, hashed: str) -> bool:
    """Check a plain-text password against a stored hash."""
    return bcrypt.checkpw(plain.encode(), hashed.encode())


# ── JWT tokens ────────────────────────────────────────────

def create_token(user_id: int) -> str:
    """Create a signed JWT token that expires in 24 hours."""
    payload = {
        "sub": str(user_id),
        "exp": datetime.utcnow() + timedelta(hours=TOKEN_EXPIRE_HOURS),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def decode_token(token: str) -> int:
    """Decode a JWT token and return the user_id inside it.
    Raises an exception if the token is invalid or expired."""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return int(payload["sub"])
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )


# ── Dependency ────────────────────────────────────────────
# This function is used as a FastAPI dependency.
# Add it to any route to make that route require a valid token.
# Example:  async def get_profile(user_id=Depends(get_current_user)):

def get_current_user(token: str = Depends(oauth2_scheme)) -> int:
    """Extract and validate the token from the request header.
    Returns the user_id if valid, raises 401 if not."""
    return decode_token(token)
