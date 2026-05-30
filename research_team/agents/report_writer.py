from research_team.prompts import REPORT_WRITER_PROMPT
from research_team.schemas import ResearchInsights, SearchHit
from shared.logger import Logger
from shared.structured import generate_text


class ReportWriterAgent:

    def __init__(self, model: str = "gemini-2.5-flash"):
        self.model = model
        self.log = Logger.get("research.report")

    def run(
        self,
        topic: str,
        insights: ResearchInsights,
        hits: list[SearchHit],
    ) -> str:
        self.log.info("Writing full report")
        all_citations: list[str] = []
        for h in hits:
            all_citations.extend(h.citations)
        all_citations = list(dict.fromkeys(all_citations))

        prompt = (
            f"Topic: {topic}\n\n"
            f"Insights:\n{insights.model_dump_json(indent=2)}\n\n"
            f"Citations:\n" + "\n".join(f"- {c}" for c in all_citations) + "\n\n"
            "Write the full report in Markdown."
        )
        return generate_text(
            prompt=prompt,
            model=self.model,
            system_instruction=REPORT_WRITER_PROMPT,
            temperature=0.5,
            max_output_tokens=4096,
        )
