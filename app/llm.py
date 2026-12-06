import textwrap

import httpx

from app.config import Settings
from app.schemas import SourceChunk


def build_prompt(question: str, sources: list[SourceChunk]) -> str:
    context = "\n\n".join(
        f"[{idx}] {source.title} ({source.source})\n{source.content}"
        for idx, source in enumerate(sources, start=1)
    )
    return textwrap.dedent(
        f"""
        You are a study-abroad consulting assistant. Answer the question using
        only the retrieved context. If the context is insufficient, say what is
        missing and suggest what the consultant should verify.

        Question:
        {question}

        Retrieved context:
        {context}

        Answer in concise professional English. Include source references like
        [1] or [2] when using specific facts.
        """
    ).strip()


async def generate_with_openai(
    question: str,
    sources: list[SourceChunk],
    settings: Settings,
) -> str | None:
    if not settings.openai_api_key:
        return None

    url = f"{settings.openai_base_url.rstrip('/')}/chat/completions"
    payload = {
        "model": settings.openai_model,
        "messages": [
            {
                "role": "system",
                "content": "You answer with grounded, concise, source-aware consulting guidance.",
            },
            {"role": "user", "content": build_prompt(question, sources)},
        ],
        "temperature": 0.2,
    }
    headers = {"Authorization": f"Bearer {settings.openai_api_key}"}

    try:
        async with httpx.AsyncClient(timeout=settings.request_timeout_seconds) as client:
            response = await client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()
            content = data["choices"][0]["message"]["content"]
            return (content.strip() or None) if isinstance(content, str) else None
    except (httpx.HTTPError, ValueError, KeyError, IndexError, TypeError):
        return None


def generate_fallback_answer(question: str, sources: list[SourceChunk]) -> str:
    """Generate a deterministic answer when no LLM key is configured."""

    if not sources:
        return "I could not find relevant knowledge base content for this question."

    lines = [
        "Based on the retrieved knowledge base, the most relevant guidance is:",
        "",
    ]
    for idx, source in enumerate(sources[:3], start=1):
        snippet = _first_sentence(source.content)
        lines.append(f"{idx}. {snippet} [{idx}]")

    lines.extend(
        [
            "",
            "Suggested consultant follow-up:",
            "- Confirm target country, degree level, deadline, GPA, language score, and budget.",
            "- Check whether the source policy has changed before giving final advice.",
            "",
            f"Question interpreted: {question}",
        ]
    )
    return "\n".join(lines)


def _first_sentence(text: str) -> str:
    for marker in [". ", "; ", "。"]:
        pos = text.find(marker)
        if 80 <= pos <= 280:
            return text[: pos + 1].strip()
    return text[:260].strip() + ("..." if len(text) > 260 else "")
