from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status, Path

from app.auth     import get_current_client
from app.models   import InvoiceHeaderResponse, InvoiceLineResponse, InvoiceDetailResponse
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
