from research_team.prompts import FACT_CHECKER_PROMPT
from research_team.schemas import FactCheckReport, SearchHit
from shared.logger import Logger
from shared.structured import generate_structured


class FactCheckerAgent:

    def __init__(self, model: str = "gemini-2.5-flash"):
        self.model = model
        self.log = Logger.get("research.fact_checker")

    def run(self, hits: list[SearchHit]) -> FactCheckReport:
        self.log.info("Fact-checking %d search hits", len(hits))
        notes = "\n\n".join(
            f"Q: {h.sub_question}\nA: {h.answer}\nSources: {', '.join(h.citations)}"
            for h in hits
        )
        prompt = (
            f"Source notes:\n{notes}\n\n"
            "Extract the key claims and judge each. Return JSON conforming to the schema."
        )
        return generate_structured(
            prompt=prompt,
            schema=FactCheckReport,
            model=self.model,
            system_instruction=FACT_CHECKER_PROMPT,
            temperature=0.2,
        )
