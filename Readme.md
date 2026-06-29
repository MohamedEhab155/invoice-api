# Invoice API

A small FastAPI application exposing invoice header and invoice line data behind OAuth2 Client Credentials.

## Overview

This project provides:
- `POST /auth/token` for OAuth2 client credentials authentication
- `GET /invoices/{uuid}` for invoice header details
- `GET /invoices/{uuid}/lines` for invoice line items
- `GET /invoices/{uuid}/full` for a combined invoice header + lines response

The current data store is an in-memory fake database in `app/database.py`. Replace it with a real database or persistence layer for production use.

## Requirements

- Python 3.10+
- `fastapi`
- `uvicorn`
- `python-jose`

## Install

```bash
python -m pip install fastapi uvicorn python-jose
```

## Run the API

From the repository root:

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`.

## Authentication

The API uses OAuth2 Client Credentials with Bearer token authentication.

### Token request

Request an access token with either form fields or a `Basic` Authorization header.

#### Form data request

```bash
curl -X POST http://127.0.0.1:8000/auth/token \
  -F grant_type=client_credentials \
  -F client_id=apex_client \
  -F client_secret=apex_super_secret_123
```

#### Basic auth request

```bash
curl -X POST http://127.0.0.1:8000/auth/token \
  -H "Authorization: Basic $(printf 'apex_client:apex_super_secret_123' | base64)" \
  -F grant_type=client_credentials
```

### Example response

```json
{
  "access_token": "<token>",
  "token_type": "Bearer",
  "expires_in": 360000
}
```

## Use the access token

Include the returned token in the `Authorization` header for invoice endpoints:

```bash
curl -H "Authorization: Bearer <access_token>" http://127.0.0.1:8000/invoices/550e8400-e29b-41d4-a716-446655440001
```

## Endpoints

### `POST /auth/token`

- Request access token
- Required form fields: `grant_type=client_credentials`, `client_id`, `client_secret`
- Supports OAuth2 Basic auth for `client_id:client_secret`

### `GET /invoices/{invoice_uuid}`

- Returns invoice header data only
- Requires Bearer token

### `GET /invoices/{invoice_uuid}/lines`

- Returns invoice line items only
- Requires Bearer token

### `GET /invoices/{invoice_uuid}/full`

- Returns a combined response with `header` and `lines`
- Requires Bearer token

## Test clients

| client_id | client_secret |
|-----------|----------------|
| `apex_client` | `apex_super_secret_123` |
| `test_client` | `test_secret_456` |

## Test UUIDs

- `550e8400-e29b-41d4-a716-446655440001`
- `550e8400-e29b-41d4-a716-446655440002`

## API docs

Local Swagger UI: `http://127.0.0.1:8000/docs`
Local ReDoc: `http://127.0.0.1:8000/redoc`

Ngrok Swagger UI: `https://7104-45-243-30-134.ngrok-free.app/docs`
Ngrok ReDoc: `https://7104-45-243-30-134.ngrok-free.app/redoc`

> If you are exposing your app through ngrok, use the ngrok URL in all requests and auth calls.

## Notes

- `app/config.py` contains the JWT secret and registered clients.
- `app/auth.py` contains token creation and validation logic.
- `app/routers.py` contains invoice endpoint definitions.
- For production, use a secure secret key, secure client storage, and a persistent database.
