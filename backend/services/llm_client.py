import os
import anthropic
from google import genai


_anthropic_client = None
_google_client = None


def _get_anthropic():
    global _anthropic_client
    if _anthropic_client is None:
        _anthropic_client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    return _anthropic_client


def _get_google():
    global _google_client
    if _google_client is None:
        _google_client = genai.Client(api_key=os.environ["GOOGLE_API_KEY"])
    return _google_client


async def generate(prompt: str, provider: str, model_name: str) -> str:
    if provider == "anthropic":
        return await _generate_anthropic(prompt, model_name)
    elif provider == "google":
        return await _generate_google(prompt, model_name)
    else:
        raise ValueError(f"Unknown provider: {provider}")


async def _generate_anthropic(prompt: str, model_name: str) -> str:
    client = _get_anthropic()
    message = client.messages.create(
        model=model_name,
        max_tokens=2048,
        messages=[{"role": "user", "content": prompt}],
    )
    return message.content[0].text


async def _generate_google(prompt: str, model_name: str) -> str:
    client = _get_google()
    response = client.models.generate_content(
        model=model_name,
        contents=prompt,
    )
    return response.text
