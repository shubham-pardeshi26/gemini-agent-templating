import json

from incident_commander.prompts import DEPENDENCY_PROMPT
from incident_commander.schemas import DependencyFindings
from incident_commander.tools import read_deps
from shared.logger import Logger
from shared.structured import generate_structured


class DependencyInvestigator:

    def __init__(self, model: str = "gemini-2.5-flash"):
        self.model = model
        self.log = Logger.get("incident.deps")

    def run(self, alert: str) -> DependencyFindings:
        self.log.info("Reading dependency snapshot + analysing")
        snapshot = read_deps()

        prompt = (
            f"Alert: {alert}\n\n"
            f"Dependency snapshot:\n{json.dumps(snapshot, indent=2)}\n\n"
            "Classify each dependency and call out anything unhealthy."
        )

        return generate_structured(
            prompt=prompt,
            schema=DependencyFindings,
            model=self.model,
            system_instruction=DEPENDENCY_PROMPT,
            temperature=0.2,
        )
