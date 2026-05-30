from unittest.mock import MagicMock

from research_team.pipeline import ResearchPipeline
from research_team.schemas import (
    FactCheckReport,
    FactCheckResult,
    ResearchInsights,
    ResearchPlan,
    SearchHit,
)


def _build_pipeline_with_mocks() -> ResearchPipeline:
    p = ResearchPipeline.__new__(ResearchPipeline)
    p.log = MagicMock()
    p.offline = True
    p.planner = MagicMock()
    p.web = MagicMock()
    p.academic = MagicMock()
    p.fact_checker = MagicMock()
    p.summarizer = MagicMock()
    p.report_writer = MagicMock()
    p.presentation = MagicMock()
    return p


def test_pipeline_runs_each_stage(sample_topic):
    p = _build_pipeline_with_mocks()
    p.planner.run.return_value = ResearchPlan(objective="o", sub_questions=["q1", "q2", "q3"])
    p.web.run.side_effect = lambda q: SearchHit(sub_question=q, answer=f"a-{q}", citations=["c"])
    p.academic.run.return_value = SearchHit(sub_question="q1", answer="academic", citations=["c"])
    p.fact_checker.run.return_value = FactCheckReport(
        results=[FactCheckResult(claim="c1", verdict="supported", rationale="r")]
    )
    p.summarizer.run.return_value = ResearchInsights(
        key_insights=["k"], trends=["t"], opportunities=["o"], risks=["r"]
    )
    p.report_writer.run.return_value = "# Report"
    p.presentation.run.return_value = "## Slide 1"

    out = p.run(sample_topic, max_sub_questions=2)

    assert set(out) == {"plan", "hits", "fact_check", "insights", "report", "deck"}
    assert len(out["hits"]) == 3
    assert p.web.run.call_count == 2
    assert p.academic.run.call_count == 1
