from __future__ import annotations
import asyncio
from loguru import logger

# Vertex AI SDK lazy import to avoid cold start overhead
def _lazy_vertex_import():
    import vertexai
    from vertexai.generative_models import GenerativeModel
    return vertexai, GenerativeModel

async def vertex_chat(project_id: str, location: str, model_name: str, prompt: str) -> str:
    vertexai, GenerativeModel = _lazy_vertex_import()
    vertexai.init(project=project_id, location=location)
    model = GenerativeModel(model_name)
    resp = await asyncio.to_thread(model.generate_content, prompt)
    try:
        return resp.text  # Gemini-style
    except Exception:
        logger.warning("Falling back to string conversion of response")
        return str(resp)
