from datetime import datetime, timedelta, timezone
from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt

from app.config import SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES, CLIENTS

# ── Token schema ──────────────────────────────────────────────
from pydantic import BaseModel

class Token(BaseModel):
    access_token: str
    token_type:   str
    expires_in:   int

# ── Bearer extractor ──────────────────────────────────────────
bearer_scheme = HTTPBearer()

# ── Helpers ───────────────────────────────────────────────────
def verify_client(client_id: str, client_secret: str) -> bool:
    """Validate client_id / client_secret against registered clients."""
    secret = CLIENTS.get(client_id)
    if not secret:
        return False
    return secret == client_secret          # use secrets.compare_digest in prod


def create_access_token(client_id: str) -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {
        "sub":        client_id,
        "exp":        expire,
        "token_type": "client_credentials",
    }
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def decode_token(token: str) -> dict:
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

# ── FastAPI dependency ─────────────────────────────────────────
def get_current_client(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(bearer_scheme)]
) -> str:
    payload    = decode_token(credentials.credentials)
    client_id  = payload.get("sub")
    token_type = payload.get("token_type")

    if not client_id or token_type != "client_credentials":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token claims",
        )
    return client_id
