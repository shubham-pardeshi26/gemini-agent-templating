"""Academic search agent — biases queries toward arxiv/scholar."""

from __future__ import annotations

from research_team.agents.web_search import WebSearchAgent
from research_team.prompts import ACADEMIC_PROMPT
from research_team.schemas import SearchHit
from shared.logger import Logger


class AcademicSearchAgent:

    def __init__(self, model: str = "gemini-2.5-flash", offline: bool = False):
        self.web = WebSearchAgent(model=model, offline=offline)
        self.web.log = Logger.get("research.academic_search")
        # Override the system prompt the underlying agent uses by patching its config builder.
        # Simplest: prepend the academic instruction to the sub-question.
        self.log = self.web.log

    def run(self, sub_question: str) -> SearchHit:
        biased = (
            f"{ACADEMIC_PROMPT}\n\n"
            f"Find peer-reviewed or arxiv-style sources for: {sub_question}"
        )
        return self.web.run(biased)
