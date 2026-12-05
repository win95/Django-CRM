"""Map BottleCRM webhook payloads → Lark Base field dicts.

Field names must match the Base columns (see docs/INSTALL.md).
Adjust here if your Base uses different labels.
"""

from __future__ import annotations

from typing import Any


def _s(data: dict[str, Any], *keys: str, default: str = "") -> str:
    for k in keys:
        v = data.get(k)
        if v is None:
            continue
        if isinstance(v, dict):
            name = v.get("name") or v.get("title")
            if name is not None:
                return str(name)
            continue
        return str(v)
    return default


def lead_fields(data: dict[str, Any], *, active: bool = True) -> dict[str, Any]:
    first = _s(data, "first_name")
    last = _s(data, "last_name")
    title = _s(data, "title", "name")
    name = title or f"{first} {last}".strip() or _s(data, "email") or "Lead"
    return {
        "Name": name,
        "Email": _s(data, "email"),
        "Phone": _s(data, "phone"),
        "Status": _s(data, "status"),
        "Source": _s(data, "source"),
        "BottleCRM_ID": _s(data, "id"),
        "Active": active,
    }


def opportunity_fields(data: dict[str, Any], *, active: bool = True) -> dict[str, Any]:
    amount = data.get("amount")
    try:
        amount_n = float(amount) if amount is not None and amount != "" else None
    except (TypeError, ValueError):
        amount_n = None
    fields: dict[str, Any] = {
        "Name": _s(data, "name", "title") or "Opportunity",
        "Stage": _s(data, "stage", "status"),
        "Currency": _s(data, "currency"),
        "BottleCRM_ID": _s(data, "id"),
        "Active": active,
    }
    if amount_n is not None:
        fields["Amount"] = amount_n
    return fields
