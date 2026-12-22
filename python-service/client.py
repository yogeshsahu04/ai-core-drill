import json
import os
import time
from typing import Any

from openai import APIConnectionError, InternalServerError, OpenAI, RateLimitError

from schemas import MessagePayload


def build_client(base_url: str | None = None, api_key: str | None = None) -> OpenAI:
    resolved_url = base_url or os.environ["LLM_BASE_URL"]
    resolved_key = api_key or os.environ["LLM_API_KEY"]
    return OpenAI(base_url=resolved_url, api_key=resolved_key, timeout=60.0)


def send_message(
    payload: MessagePayload,
    client: OpenAI | None = None,
    max_attempts: int = 3,
) -> dict[str, Any]:
    if max_attempts < 1:
        raise ValueError("max_attempts must be at least 1")

    selected_client = client if client is not None else build_client()
    active_client = selected_client.with_options(max_retries=0)
    model = os.environ["LLM_MODEL"]
    retryable_errors = (APIConnectionError, RateLimitError, InternalServerError)

    for attempt in range(max_attempts):
        try:
            response = active_client.chat.completions.create(
                model=model,
                messages=[
                    {
                        "role": "user",
                        "content": payload.model_dump_json(),
                    }
                ],
                response_format={"type": "json_object"},
                timeout=60.0,
            )
            content = response.choices[0].message.content
            if content is None:
                raise ValueError("The model returned an empty response")
            result = json.loads(content)
            if not isinstance(result, dict):
                raise ValueError("The model response must be a JSON object")
            return result
        except retryable_errors:
            if attempt == max_attempts - 1:
                raise
            # Back off exponentially to reduce pressure during transient outages.
            time.sleep(2**attempt)

    raise RuntimeError("Message request exhausted retries")
