from __future__ import annotations

ALLOWED_TOOLS = {"web_search", "retrieval"}  # example; adjust to your tools
MAX_TOOLS_PER_REQ = 3

class SandboxError(Exception):
    pass

def enforce_tool_sandbox(tools: list[str]) -> None:
    if len(tools) > MAX_TOOLS_PER_REQ:
        raise SandboxError("too many tools requested")
    for t in tools:
        if t not in ALLOWED_TOOLS:
            raise SandboxError(f"tool not allowed: {t}")
