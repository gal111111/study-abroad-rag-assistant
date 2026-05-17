import respx
from httpx import Response

from app.config import Settings
from app.llm import generate_with_openai


async def test_generate_with_openai_returns_none_without_key() -> None:
    answer = await generate_with_openai("hello", [], Settings(openai_api_key=None))

    assert answer is None


@respx.mock
async def test_generate_with_openai_falls_back_on_http_error() -> None:
    settings = Settings(openai_api_key="test-key")
    respx.post("https://api.openai.com/v1/chat/completions").mock(return_value=Response(500))

    answer = await generate_with_openai("hello", [], settings)

    assert answer is None
