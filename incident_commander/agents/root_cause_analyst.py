import json

from google.genai import types
from pydantic import ValidationError

from incident_commander.prompts import RCA_PROMPT
from incident_commander.schemas import (
    DependencyFindings,
    LogFindings,
    MetricsFindings,
    RootCause,
)
from incident_commander.tools import read_deploys
from shared.gemini_client import client
from shared.logger import Logger


class RootCauseAnalyst:
    """Uses Gemini's thinking mode for deeper RCA reasoning."""

    def __init__(
        self,
        model: str = "gemini-2.5-flash",
        thinking_budget: int = 4096,
    ):
        self.model = model
        self.thinking_budget = thinking_budget
        self.log = Logger.get("incident.rca")

    def run(
        self,
        alert: str,
        metrics: MetricsFindings,
        logs: LogFindings,
        deps: DependencyFindings,
    ) -> RootCause:
        self.log.info("Running RCA with thinking budget=%d", self.thinking_budget)

        deploys = read_deploys()

        prompt = (
            f"Alert:\n{alert}\n\n"
            f"Metrics findings:\n{metrics.model_dump_json(indent=2)}\n\n"
            f"Log findings:\n{logs.model_dump_json(indent=2)}\n\n"
            f"Dependency findings:\n{deps.model_dump_json(indent=2)}\n\n"
            f"Recent deploys:\n{json.dumps(deploys, indent=2)}\n\n"
            "Identify the single most likely root cause. Return JSON conforming to the schema."
        )

        config = types.GenerateContentConfig(
            system_instruction=RCA_PROMPT,
            temperature=0.2,
            response_mime_type="application/json",
            response_schema=RootCause,
            thinking_config=types.ThinkingConfig(thinking_budget=self.thinking_budget),
        )

        response = client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=config,
        )

        try:
            return RootCause.model_validate(json.loads(response.text))
        except (json.JSONDecodeError, ValidationError) as e:
            self.log.error("RCA response failed validation: %s", e)
            raise
