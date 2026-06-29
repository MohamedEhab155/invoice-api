from pydantic import BaseModel

# ── JWT settings ──────────────────────────────────────────────
SECRET_KEY = "change-this-to-a-long-random-secret-in-production"
ALGORITHM  = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 10000

# ── Registered OAuth2 clients (client_id → client_secret) ─────
# In production, store these in a DB or secrets manager.
CLIENTS: dict[str, str] = {
    "apex_client": "apex_super_secret_123",
    "test_client":  "test_secret_456",
}
