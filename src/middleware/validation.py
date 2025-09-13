from __future__ import annotations
from ..app import ChatRequest

def ensure_request_schema(req: ChatRequest) -> None:
    # Pydantic already validates types/length; add extra rules here.
    if len(req.tools) > 10:
        raise ValueError("too many tools requested")
