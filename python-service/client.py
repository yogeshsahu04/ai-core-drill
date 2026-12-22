import os
from openai import OpenAI


def build_client(base_url: str | None = None, api_key: str | None = None) -> OpenAI:
    resolved_url = base_url or os.environ["LLM_BASE_URL"]
    resolved_key = api_key or os.environ["LLM_API_KEY"]
    return OpenAI(base_url=resolved_url, api_key=resolved_key, timeout=60.0)