"""LLM-integration via Ollama (gratis, lokalt) eller Mistral API.

Skift LLM_PROVIDER i .env til 'mistral' og sæt MISTRAL_API_KEY
for at bruge Mistral i stedet for det lokale Ollama.
"""

import os

import httpx

LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://ollama:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")

MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY", "")
MISTRAL_MODEL = os.getenv("MISTRAL_MODEL", "mistral-small-latest")
MISTRAL_URL = "https://api.mistral.ai/v1/chat/completions"

SYSTEM_PROMPT = """Du er en venlig dansk vejrassistent. Du hjælper brugere med at
forstå vejrdata og -prognoser. Svar altid på dansk og brug simple, letforståelige
forklaringer. Hvis du mangler data, sig det venligt."""


async def ask_llm(question: str, context: str) -> str:
    """Sender et spørgsmål til LLM'en med vejrdata som kontekst.

    Args:
        question: Brugerens spørgsmål på naturligt sprog.
        context: Vejrdata-sammenfatning som kontekst for modellen.

    Returns:
        LLM'ens svar som streng.

    Raises:
        RuntimeError: Hvis LLM-kaldet fejler.
    """
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": f"Her er vejrdata:\n\n{context}\n\nSpørgsmål: {question}",
        },
    ]

    if LLM_PROVIDER == "mistral" and MISTRAL_API_KEY:
        return await _ask_mistral(messages)
    return await _ask_ollama(messages)


async def _ask_ollama(messages: list[dict]) -> str:
    """Kalder Ollama lokalt."""
    payload = {
        "model": OLLAMA_MODEL,
        "messages": messages,
        "stream": False,
    }
    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(f"{OLLAMA_URL}/api/chat", json=payload)
            response.raise_for_status()
            data = response.json()
            return str(data["message"]["content"])
    except httpx.ConnectError:
        return (
            "Ollama-serveren er ikke tilgængelig. "
            "Start Ollama lokalt eller skift til Mistral i .env-filen."
        )
    except Exception as exc:
        raise RuntimeError(f"Ollama-fejl: {exc}") from exc


async def _ask_mistral(messages: list[dict]) -> str:
    """Kalder Mistral API."""
    payload = {
        "model": MISTRAL_MODEL,
        "messages": messages,
    }
    headers = {
        "Authorization": f"Bearer {MISTRAL_API_KEY}",
        "Content-Type": "application/json",
    }
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(MISTRAL_URL, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()
            return str(data["choices"][0]["message"]["content"])
    except Exception as exc:
        raise RuntimeError(f"Mistral-fejl: {exc}") from exc
