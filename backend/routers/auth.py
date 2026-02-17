from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from database import get_db
from auth import hash_password, verify_password, create_token

router = APIRouter(prefix="/api/auth")


# ── Request/response models ───────────────────────────────

class RegisterRequest(BaseModel):
    username: str
    password: str

class LoginRequest(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ── Routes ────────────────────────────────────────────────

@router.post("/register", status_code=201)
def register(req: RegisterRequest):
    """Create a new user account.
    Fails if the username is already taken."""
    conn = get_db()

    existing = conn.execute(
        "SELECT id FROM users WHERE username = ?", (req.username,)
    ).fetchone()

    if existing:
        conn.close()
        raise HTTPException(status_code=400, detail="Username already taken")

    conn.execute(
        "INSERT INTO users (username, password_hash) VALUES (?, ?)",
        (req.username, hash_password(req.password)),
    )
    conn.commit()
    conn.close()
    return {"message": "Account created"}


@router.post("/login", response_model=TokenResponse)
def login(req: LoginRequest):
    """Verify credentials and return a JWT token."""
    conn = get_db()

    user = conn.execute(
        "SELECT id, password_hash FROM users WHERE username = ?", (req.username,)
    ).fetchone()

    conn.close()

    # Use the same error for both "user not found" and "wrong password"
    # so attackers can't tell which one failed
    if not user or not verify_password(req.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid username or password")

    return {"access_token": create_token(user["id"])}
