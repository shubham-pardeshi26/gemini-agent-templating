from research_team.prompts import SUMMARIZER_PROMPT
from research_team.schemas import FactCheckReport, ResearchInsights, SearchHit
from shared.logger import Logger
from shared.structured import generate_structured


class SummarizerAgent:

    def __init__(self, model: str = "gemini-2.5-flash"):
        self.model = model
        self.log = Logger.get("research.summarizer")

    def run(self, hits: list[SearchHit], fact_check: FactCheckReport) -> ResearchInsights:
        self.log.info("Summarizing into insights")
        body = "\n\n".join(f"Q: {h.sub_question}\nA: {h.answer}" for h in hits)
        prompt = (
            f"Verified findings:\n{body}\n\n"
            f"Fact-check verdicts:\n{fact_check.model_dump_json(indent=2)}\n\n"
            "Produce structured insights."
        )
        return generate_structured(
            prompt=prompt,
            schema=ResearchInsights,
            model=self.model,
            system_instruction=SUMMARIZER_PROMPT,
            temperature=0.3,
        )
