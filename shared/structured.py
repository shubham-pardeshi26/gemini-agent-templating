"""Shared helper for invoking Gemini with a typed JSON schema response.

Wraps `client.models.generate_content` with `response_mime_type=application/json`
and `response_schema=<PydanticModel>`. Returns the parsed pydantic instance.
"""

import json
from typing import Type, TypeVar

from google.genai import types
from pydantic import BaseModel, ValidationError

from shared.gemini_client import client
from shared.logger import Logger


T = TypeVar("T", bound=BaseModel)

log = Logger.get("shared.structured")


def generate_structured(
    prompt: str,
    schema: Type[T],
    *,
    model: str = "gemini-2.5-flash",
    system_instruction: str | None = None,
    temperature: float = 0.2,
) -> T:
    """Call Gemini and parse the JSON response into the given schema.

    Raises ValidationError on malformed responses.
    """

    config = types.GenerateContentConfig(
        system_instruction=system_instruction,
        temperature=temperature,
        response_mime_type="application/json",
        response_schema=schema,
    )

    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config=config,
    )

    raw = response.text

    try:
        return schema.model_validate(json.loads(raw))
    except (json.JSONDecodeError, ValidationError) as e:
        log.error("Structured response did not validate: %s | raw=%s", e, raw[:500])
        raise


def generate_text(
    prompt: str,
    *,
    model: str = "gemini-2.5-flash",
    system_instruction: str | None = None,
    temperature: float = 0.7,
    max_output_tokens: int | None = None,
) -> str:
    """Call Gemini for free-form text. Returns response.text."""

    config = types.GenerateContentConfig(
        system_instruction=system_instruction,
        temperature=temperature,
        max_output_tokens=max_output_tokens,
    )

    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config=config,
    )

    return response.text
