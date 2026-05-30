import json

from incident_commander.prompts import METRICS_PROMPT
from incident_commander.schemas import MetricsFindings
from incident_commander.tools import read_metrics
from shared.logger import Logger
from shared.structured import generate_structured


class MetricsInvestigator:

    def __init__(self, model: str = "gemini-2.5-flash"):
        self.model = model
        self.log = Logger.get("incident.metrics")

    def run(self, alert: str) -> MetricsFindings:
        self.log.info("Reading metrics + analysing")
        rows = read_metrics()
        sample = rows[:80] + rows[-80:]

        prompt = (
            f"Alert: {alert}\n\n"
            f"Metric samples (truncated, JSON):\n{json.dumps(sample)}\n\n"
            "Identify anomalies and the affected services."
        )

        return generate_structured(
            prompt=prompt,
            schema=MetricsFindings,
            model=self.model,
            system_instruction=METRICS_PROMPT,
            temperature=0.2,
        )
