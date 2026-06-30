from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status, Path

from app.auth     import get_current_client
from app.models   import (
    InvoiceHeaderResponse, InvoiceLineResponse, InvoiceDetailResponse,
    InvoiceHeaderUpdate, InvoiceLineUpdate,
)
from app.database import DB_HEADERS, DB_LINES

router = APIRouter(prefix="/invoices", tags=["Invoices"])

# ── helper ────────────────────────────────────────────────────
def _get_header_or_404(invoice_uuid: str) -> dict:
    header = DB_HEADERS.get(invoice_uuid)
    if not header:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Invoice '{invoice_uuid}' not found",
        )
    return header


# ── GET /invoices/{invoice_uuid} ──────────────────────────────
@router.get(
    "/{invoice_uuid}",
    response_model=InvoiceHeaderResponse,
    summary="Get invoice header",
    description="Returns header-level data for a single invoice identified by its UUID.",
)
def get_invoice_header(
    invoice_uuid: Annotated[str, Path(description="Invoice UUID")],
    _client: Annotated[str, Depends(get_current_client)],
):
    return _get_header_or_404(invoice_uuid)


# ── GET /invoices/{invoice_uuid}/lines ────────────────────────
@router.get(
    "/{invoice_uuid}/lines",
    response_model=list[InvoiceLineResponse],
    summary="Get invoice lines",
    description="Returns all line items for a single invoice.",
)
def get_invoice_lines(
    invoice_uuid: Annotated[str, Path(description="Invoice UUID")],
    _client: Annotated[str, Depends(get_current_client)],
):
    _get_header_or_404(invoice_uuid)          # ensures the invoice exists
    return DB_LINES.get(invoice_uuid, [])


# ── GET /invoices/{invoice_uuid}/full ─────────────────────────
@router.get(
    "/{invoice_uuid}/full",
    response_model=InvoiceDetailResponse,
    summary="Get full invoice (header + lines)",
    description="Convenience endpoint — returns header and all lines in one call.",
)
def get_invoice_full(
    invoice_uuid: Annotated[str, Path(description="Invoice UUID")],
    _client: Annotated[str, Depends(get_current_client)],
):
    header = _get_header_or_404(invoice_uuid)
    lines  = DB_LINES.get(invoice_uuid, [])
    return {"header": header, "lines": lines}


# ── PUT /invoices/{invoice_uuid} — update header ──────────────
@router.put(
    "/{invoice_uuid}",
    response_model=InvoiceHeaderResponse,
    summary="Update invoice header",
    description="Partially updates header fields. Only send fields you want to change.",
)
def update_invoice_header(
    invoice_uuid: Annotated[str, Path(description="Invoice UUID")],
    body:         InvoiceHeaderUpdate,
    _client:      Annotated[str, Depends(get_current_client)],
):
    header = _get_header_or_404(invoice_uuid)

    # Apply only the fields that were sent (exclude_unset = partial update)
    updates = body.model_dump(exclude_unset=True)
    if not updates:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields provided for update",
        )

    header.update(updates)
    DB_HEADERS[invoice_uuid] = header
    return header


# ── PUT /invoices/{invoice_uuid}/lines/{line_number} ──────────
@router.put(
    "/{invoice_uuid}/lines",
    response_model=InvoiceLineResponse,
    summary="Update invoice line",
    description="Partially updates a single line. Only send fields you want to change.",
)
def update_invoice_line(
    invoice_uuid: Annotated[str, Path(description="Invoice UUID")],
    body: InvoiceLineUpdate,
    _client: Annotated[str, Depends(get_current_client)],
):
    _get_header_or_404(invoice_uuid)

    lines = DB_LINES.get(invoice_uuid, [])
    line = next(
        (l for l in lines if l["line_number"] == body.line_number),
        None
    )

    if not line:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Line {body.line_number} not found for invoice '{invoice_uuid}'",
        )

    updates = body.model_dump(exclude={"line_number"}, exclude_unset=True)

    if not updates:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No fields provided for update",
        )

    line.update(updates)
    return line

# ── PUT /invoices/{invoice_uuid}/full — update header + lines at once ─
@router.put(
    "/{invoice_uuid}/full",
    response_model=InvoiceDetailResponse,
    summary="Update header + all lines in one call",
    description="Send header fields and/or a list of line updates in one request.",
)
def update_invoice_full(
    invoice_uuid: Annotated[str, Path(description="Invoice UUID")],
    header_body:  InvoiceHeaderUpdate,
    _client:      Annotated[str, Depends(get_current_client)],
):
    # This is the convenience endpoint APEX will call from the Save button
    header = _get_header_or_404(invoice_uuid)
    updates = header_body.model_dump(exclude_unset=True)
    header.update(updates)
    DB_HEADERS[invoice_uuid] = header
    lines = DB_LINES.get(invoice_uuid, [])
    return {"header": header, "lines": lines}