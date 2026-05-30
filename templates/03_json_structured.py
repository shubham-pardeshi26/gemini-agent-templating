"""
Template 03 — Structured JSON Output
Use case: deterministic data extraction conforming to a schema.
Parameters: response_mime_type, response_schema, temperature=0, seed.
"""

import json

from google.genai import types
from pydantic import BaseModel

from shared.gemini_client import client
from shared.logger import Logger


class Incident(BaseModel):
    title: str
    severity: str
    affected_services: list[str]
    suspected_cause: str


class StructuredExtractor:

    def __init__(self, model: str = "gemini-2.5-flash"):
        self.model = model
        self.log = Logger.get("template.structured")

        self.config = types.GenerateContentConfig(
            temperature=0,
            seed=42,
            response_mime_type="application/json",
            response_schema=Incident,
        )

    def run(self, raw_text: str) -> Incident:

        self.log.info("Extracting structured incident")

        response = client.models.generate_content(
            model=self.model,
            contents=f"Extract incident from:\n{raw_text}",
            config=self.config,
        )

        return Incident(**json.loads(response.text))


if __name__ == "__main__":

    extractor = StructuredExtractor()
    incident = extractor.run(
        "P1: checkout-api down 14:32 UTC, payments + cart impacted. Looks like Redis OOM."
    )
    print(incident.model_dump_json(indent=2))
