from incident_commander.prompts import COMMANDER_PROMPT
from incident_commander.schemas import InvestigationPlan
from shared.logger import Logger
from shared.structured import generate_structured


class CommanderAgent:

    def __init__(self, model: str = "gemini-2.5-flash"):
        self.model = model
        self.log = Logger.get("incident.commander")

    def run(self, alert: str) -> InvestigationPlan:
        self.log.info("Building investigation plan for alert")
        return generate_structured(
            prompt=f"Alert:\n{alert}\n\nProduce the investigation plan.",
            schema=InvestigationPlan,
            model=self.model,
            system_instruction=COMMANDER_PROMPT,
            temperature=0.3,
        )
