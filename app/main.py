from fastapi import FastAPI, HTTPException, Request, status, Form
from fastapi.responses import JSONResponse

from app.config  import ACCESS_TOKEN_EXPIRE_MINUTES
from app.auth    import verify_client, create_access_token, Token
from app.routers import router as invoice_router

# ─────────────────────────────────────────────────────────────
app = FastAPI(
    title="Invoice API",
    description="""
## Invoice REST API with OAuth2 Client Credentials

### Authentication flow
1. `POST /auth/token` with your `client_id` + `client_secret` (form-data, `grant_type=client_credentials`)
2. Use the returned `access_token` as a **Bearer** header on every subsequent request

### Endpoints
| Method | Path | Description |
|--------|------|-------------|
| POST | `/auth/token` | Get access token |
| GET | `/invoices/{uuid}` | Invoice header |
| GET | `/invoices/{uuid}/lines` | Invoice lines |
| GET | `/invoices/{uuid}/full` | Header + lines combined |

### Test credentials
| client_id | client_secret |
|-----------|---------------|
| `apex_client` | `apex_super_secret_123` |
| `test_client` | `test_secret_456` |

### Test UUIDs
- `550e8400-e29b-41d4-a716-446655440001`
- `550e8400-e29b-41d4-a716-446655440002`
    """,
    version="1.0.0",
)

# ── OAuth2 token endpoint ─────────────────────────────────────
import base64

from fastapi import Form, Header, HTTPException, status


@app.post(
    "/auth/token",
    response_model=Token,
    tags=["Auth"],
    summary="Request access token (Client Credentials)",
)
def request_token(
    grant_type: str = Form(..., description="Must be 'client_credentials'"),
    client_id: str | None = Form(None),
    client_secret: str | None = Form(None),
    authorization: str | None = Header(None),
):
    if grant_type != "client_credentials":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="grant_type must be 'client_credentials'",
        )

    # Support OAuth2 Basic Authentication (used by Oracle APEX)
    if authorization and authorization.startswith("Basic "):
        try:
            encoded = authorization.split(" ", 1)[1]
            decoded = base64.b64decode(encoded).decode("utf-8")
            client_id, client_secret = decoded.split(":", 1)
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid Authorization header",
            )

    if not client_id or not client_secret:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing client credentials",
        )

    if not verify_client(client_id, client_secret):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid client_id or client_secret",
        )

    token = create_access_token(client_id)

    return {
        "access_token": token,
        "token_type": "Bearer",
        "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    }


# ── Invoice routes ────────────────────────────────────────────
app.include_router(invoice_router)


# ── Health check ──────────────────────────────────────────────
@app.get("/health", tags=["System"], include_in_schema=False)
def health():
    return {"status": "ok"}


