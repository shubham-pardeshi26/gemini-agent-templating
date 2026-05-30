from incident_commander.prompts import REMEDIATION_PROMPT
from incident_commander.schemas import RemediationPlan, RootCause
from shared.logger import Logger
from shared.structured import generate_structured


class RemediationAgent:

    def __init__(self, model: str = "gemini-2.5-flash"):
        self.model = model
        self.log = Logger.get("incident.remediation")

    def run(self, rca: RootCause) -> RemediationPlan:
        self.log.info("Generating remediation plan")
        prompt = (
            f"Root cause analysis:\n{rca.model_dump_json(indent=2)}\n\n"
            "Provide a prioritized remediation plan."
        )
        return generate_structured(
            prompt=prompt,
            schema=RemediationPlan,
            model=self.model,
            system_instruction=REMEDIATION_PROMPT,
            temperature=0.3,
        )
