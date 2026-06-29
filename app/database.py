"""
Fake in-memory store.
Replace DB_HEADERS / DB_LINES with real DB queries (SQLAlchemy, cx_Oracle, etc.)
"""
from datetime import date

DB_HEADERS: dict[str, dict] = {
    "550e8400-e29b-41d4-a716-446655440001": {
        "invoice_uuid":           "550e8400-e29b-41d4-a716-446655440001",
        "invoice_num":            "INV-2024-0001",
        "invoice_amount":         15000.00,
        "invoice_date":           date(2024, 3, 15),
        "source":                 "Manual Invoice Entry",
        "invoice_currency_code":  "USD",
    },
    "550e8400-e29b-41d4-a716-446655440002": {
        "invoice_uuid":           "550e8400-e29b-41d4-a716-446655440002",
        "invoice_num":            "INV-2024-0002",
        "invoice_amount":         8750.50,
        "invoice_date":           date(2024, 4, 1),
        "source":                 "Payables Open Interface",
        "invoice_currency_code":  "EGP",
    },
}

DB_LINES: dict[str, list[dict]] = {
    "550e8400-e29b-41d4-a716-446655440001": [
        {
            "invoice_uuid":              "550e8400-e29b-41d4-a716-446655440001",
            "line_number":               1,
            "line_type_lookup_code":     "ITEM",
            "amount":                    12000.00,
            "accounting_date":           date(2024, 3, 15),
            "description":               "Software licenses Q1",
            "dist_code_combination_id":  5001,
            "quantity_invoiced":         10.0,
            "unit_price":                1200.0,
        },
        {
            "invoice_uuid":              "550e8400-e29b-41d4-a716-446655440001",
            "line_number":               2,
            "line_type_lookup_code":     "TAX",
            "amount":                    1800.00,
            "accounting_date":           date(2024, 3, 15),
            "description":               "VAT 15%",
            "dist_code_combination_id":  5002,
            "quantity_invoiced":         None,
            "unit_price":                None,
        },
        {
            "invoice_uuid":              "550e8400-e29b-41d4-a716-446655440001",
            "line_number":               3,
            "line_type_lookup_code":     "FREIGHT",
            "amount":                    1200.00,
            "accounting_date":           date(2024, 3, 15),
            "description":               "Shipping & handling",
            "dist_code_combination_id":  5003,
            "quantity_invoiced":         None,
            "unit_price":                None,
        },
    ],
    "550e8400-e29b-41d4-a716-446655440002": [
        {
            "invoice_uuid":              "550e8400-e29b-41d4-a716-446655440002",
            "line_number":               1,
            "line_type_lookup_code":     "ITEM",
            "amount":                    8750.50,
            "accounting_date":           date(2024, 4, 1),
            "description":               "Consulting services March",
            "dist_code_combination_id":  6001,
            "quantity_invoiced":         35.0,
            "unit_price":                250.0,
        },
    ],
}
