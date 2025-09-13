from __future__ import annotations
import httpx

async def policy_allow(opa_url: str, context: dict) -> tuple[bool, dict]:
    if not opa_url:
        # permissive default if no OPA configured
        return True, {"opa": "disabled"}
    payload = {"input": context}
    try:
        async with httpx.AsyncClient(timeout=4.0) as client:
            r = await client.post(opa_url, json=payload)
            r.raise_for_status()
            data = r.json()
            # Expect OPA to return {"result": true/false} or {"result": {"allow": bool}}
            if isinstance(data.get("result"), bool):
                return bool(data["result"]), data
            if isinstance(data.get("result"), dict):
                return bool(data["result"].get("allow", False)), data
            return False, {"error": "unexpected_opa_response", "data": data}
    except Exception as e:
        return False, {"error": "opa_error", "detail": str(e)}
