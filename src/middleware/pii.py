from __future__ import annotations
import re, asyncio
from typing import Tuple, List

EMAIL_RE = re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+")
PHONE_RE = re.compile(r"\b(?:\+?\d{1,3})?[\s.-]?(?:\(\d{2,3}\)|\d{2,3})[\s.-]?\d{3}[\s.-]?\d{4}\b")

async def redact_pii(text: str, enabled: bool, project_id: str) -> Tuple[str, List[str]]:
    """If enabled and DLP available, call Google DLP; else regex fallback.
    Returns (redacted_text, hits list)
    """
    hits: list[str] = []
    if not enabled:
        return text, hits

    # Try Cloud DLP client
    try:
        from google.cloud import dlp_v2  # type: ignore
        dlp = dlp_v2.DlpServiceClient()
        parent = f"projects/{project_id}/locations/global"
        inspect_config = {"info_types": [{"name": "EMAIL_ADDRESS"}, {"name": "PHONE_NUMBER"}]}
        item = {"value": text}
        response = await asyncio.to_thread(dlp.inspect_content, request={"parent": parent, "inspect_config": inspect_config, "item": item})
        redacted = text
        for finding in getattr(response.result, "findings", []):
            hits.append(finding.info_type.name)
        # Simple replace using regex as redaction demo (DLP also supports deidentification API)
        redacted = EMAIL_RE.sub("[REDACTED_EMAIL]", redacted)
        redacted = PHONE_RE.sub("[REDACTED_PHONE]", redacted)
        return redacted, hits
    except Exception:
        # Regex fallback
        redacted = EMAIL_RE.sub("[REDACTED_EMAIL]", text)
        redacted = PHONE_RE.sub("[REDACTED_PHONE]", redacted)
        if redacted != text:
            if EMAIL_RE.search(text):
                hits.append("EMAIL_ADDRESS")
            if PHONE_RE.search(text):
                hits.append("PHONE_NUMBER")
        return redacted, hits
