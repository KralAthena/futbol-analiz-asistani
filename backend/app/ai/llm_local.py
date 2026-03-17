import logging
from typing import Optional

import httpx

logger = logging.getLogger(__name__)

OLLAMA_TIMEOUT = 120.0


async def generate_answer(
    question: str,
    context: str,
    *,
    base_url: str,
    model: str,
) -> Optional[str]:
    prompt = f"""Sen bir futbol istatistik asistanısın. Sadece aşağıdaki verilere dayanarak soruyu yanıtla. Veride yoksa "Bu veri mevcut değil." de. Kısa ve Türkçe cevap ver, uydurma yapma.

VERİLER:
{context}

SORU: {question}

CEVAP:"""

    url = f"{base_url.rstrip('/')}/api/generate"
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
    }

    try:
        async with httpx.AsyncClient(timeout=OLLAMA_TIMEOUT) as client:
            resp = await client.post(url, json=payload)
            resp.raise_for_status()
            data = resp.json()
            text = (data.get("response") or "").strip()
            return text if text else None
    except (httpx.HTTPError, httpx.TimeoutException) as e:
        logger.warning("Ollama çağrısı başarısız: %s", e)
        return None
