from research_team.prompts import PRESENTATION_PROMPT
from research_team.schemas import ResearchInsights
from shared.logger import Logger
from shared.structured import generate_text


class PresentationAgent:

    def __init__(self, model: str = "gemini-2.5-flash"):
        self.model = model
        self.log = Logger.get("research.presentation")

    def run(self, topic: str, insights: ResearchInsights) -> str:
        self.log.info("Generating slide deck")
        prompt = (
            f"Topic: {topic}\n\n"
            f"Insights:\n{insights.model_dump_json(indent=2)}\n\n"
            "Produce the 10-slide deck."
        )
        return generate_text(
            prompt=prompt,
            model=self.model,
            system_instruction=PRESENTATION_PROMPT,
            temperature=0.5,
            max_output_tokens=2048,
        )
