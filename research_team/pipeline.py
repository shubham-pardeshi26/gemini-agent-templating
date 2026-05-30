"""ResearchPipeline orchestrates the 7-agent research flow."""

from __future__ import annotations

from typing import Any

from research_team.agents.academic_search import AcademicSearchAgent
from research_team.agents.fact_checker import FactCheckerAgent
from research_team.agents.planner import PlannerAgent
from research_team.agents.presentation import PresentationAgent
from research_team.agents.report_writer import ReportWriterAgent
from research_team.agents.summarizer import SummarizerAgent
from research_team.agents.web_search import WebSearchAgent
from research_team.schemas import SearchHit
from shared.logger import Logger


class ResearchPipeline:

    def __init__(self, offline: bool = False) -> None:
        self.log = Logger.get("research.pipeline")
        self.offline = offline
        self.planner = PlannerAgent()
        self.web = WebSearchAgent(offline=offline)
        self.academic = AcademicSearchAgent(offline=offline)
        self.fact_checker = FactCheckerAgent()
        self.summarizer = SummarizerAgent()
        self.report_writer = ReportWriterAgent()
        self.presentation = PresentationAgent()

    def run(self, topic: str, max_sub_questions: int = 4) -> dict[str, Any]:
        self.log.info("Pipeline start | topic=%r | offline=%s", topic[:80], self.offline)

        plan = self.planner.run(topic)
        questions = plan.sub_questions[:max_sub_questions]
        self.log.info("Plan ready | %d sub-questions (capped at %d)", len(plan.sub_questions), max_sub_questions)

        hits: list[SearchHit] = []
        for q in questions:
            hits.append(self.web.run(q))
        # one academic pass on the first sub-question for breadth without ballooning latency
        if questions:
            hits.append(self.academic.run(questions[0]))
        self.log.info("Search done | %d hits", len(hits))

        fact_check = self.fact_checker.run(hits)
        self.log.info("Fact check done | %d claims", len(fact_check.results))

        insights = self.summarizer.run(hits, fact_check)
        self.log.info(
            "Summary done | insights=%d trends=%d",
            len(insights.key_insights),
            len(insights.trends),
        )

        report_md = self.report_writer.run(topic, insights, hits)
        self.log.info("Report done | %d chars", len(report_md))

        deck_md = self.presentation.run(topic, insights)
        self.log.info("Deck done | %d chars", len(deck_md))

        return {
            "plan": plan.model_dump(),
            "hits": [h.model_dump() for h in hits],
            "fact_check": fact_check.model_dump(),
            "insights": insights.model_dump(),
            "report": report_md,
            "deck": deck_md,
        }
