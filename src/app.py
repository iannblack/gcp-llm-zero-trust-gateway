from __future__ import annotations
import os
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field
from loguru import logger

from middleware.validation import ensure_request_schema
from middleware.pii import redact_pii
from middleware.prompt_guard import detect_injection
from middleware.policy import policy_allow
from middleware.sandbox import enforce_tool_sandbox
from clients.vertex import vertex_chat

PROJECT_ID = os.environ.get("PROJECT_ID", "")
LOCATION = os.environ.get("LOCATION", "us-central1")
MODEL_NAME = os.environ.get("MODEL_NAME", "gemini-1.5-flash")
OPA_URL = os.environ.get("OPA_URL", "")
DLP_ENABLED = os.environ.get("DLP_ENABLED", "false").lower() == "true"

app = FastAPI(title="LLM Zero-Trust Gateway")

class ChatRequest(BaseModel):
    input: str = Field(..., max_length=8000)
    tools: list[str] = Field(default_factory=list)
    meta: dict = Field(default_factory=dict)

class ChatResponse(BaseModel):
    output: str
    meta: dict

@app.post("/v1/chat", response_model=ChatResponse)
async def chat(req: ChatRequest, request: Request):
    ensure_request_schema(req)

    # PII/DLP
    redacted, pii_hits = await redact_pii(req.input, enabled=DLP_ENABLED, project_id=PROJECT_ID)

    # Prompt injection heuristics
    inj = detect_injection(redacted)
    if inj.get("blocked"):
        raise HTTPException(status_code=400, detail={"reason": "prompt_injection", "score": inj["score"]})

    # Policy (OPA)
    allowed, decision = await policy_allow(
        opa_url=OPA_URL,
        context={
            "user": req.meta.get("user", "anonymous"),
            "tools": req.tools,
            "pii": bool(pii_hits),
            "client_ip": request.client.host if request.client else None,
        },
    )
    if not allowed:
        raise HTTPException(status_code=403, detail={"reason": "policy_deny", "decision": decision})

    # Sandbox tools
    enforce_tool_sandbox(req.tools)

    # Call Vertex AI
    output = await vertex_chat(project_id=PROJECT_ID, location=LOCATION, model_name=MODEL_NAME, prompt=redacted)

    logger.info({
        "event": "chat_completion",
        "user": req.meta.get("user"),
        "pii_hits": pii_hits,
        "inj_score": inj.get("score"),
        "tools": req.tools,
    })

    return ChatResponse(output=output, meta={"pii_hits": pii_hits, "inj_score": inj.get("score"), "model": MODEL_NAME})

@app.get("/healthz")
async def healthz():
    return {"status": "ok"}
