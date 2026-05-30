from research_team.prompts import PLANNER_PROMPT
from research_team.schemas import ResearchPlan
from shared.logger import Logger
from shared.structured import generate_structured


class PlannerAgent:

    def __init__(self, model: str = "gemini-2.5-flash"):
        self.model = model
        self.log = Logger.get("research.planner")

    def run(self, topic: str) -> ResearchPlan:
        self.log.info("Planning research for topic")
        return generate_structured(
            prompt=f"Topic: {topic}\n\nProduce the research plan.",
            schema=ResearchPlan,
            model=self.model,
            system_instruction=PLANNER_PROMPT,
            temperature=0.3,
        )
