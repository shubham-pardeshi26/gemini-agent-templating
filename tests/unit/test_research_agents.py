from research_team.agents.fact_checker import FactCheckerAgent
from research_team.agents.planner import PlannerAgent
from research_team.agents.presentation import PresentationAgent
from research_team.agents.report_writer import ReportWriterAgent
from research_team.agents.summarizer import SummarizerAgent
from research_team.agents.web_search import WebSearchAgent
from research_team.schemas import (
    FactCheckReport,
    FactCheckResult,
    ResearchInsights,
    ResearchPlan,
    SearchHit,
)


def test_planner_returns_plan(mock_gemini, sample_topic):
    plan = ResearchPlan(
        objective="Survey agentic AI",
        sub_questions=["What are agents?", "What are the patterns?"],
    )
    mock_gemini.set_structured(plan)
    result = PlannerAgent().run(sample_topic)
    assert result == plan


def test_fact_checker_returns_report(mock_gemini):
    hits = [SearchHit(sub_question="q", answer="a", citations=["http://x"])]
    report = FactCheckReport(
        results=[FactCheckResult(claim="claim", verdict="supported", rationale="r")]
    )
    mock_gemini.set_structured(report)
    out = FactCheckerAgent().run(hits)
    assert out.results[0].verdict == "supported"


def test_summarizer_returns_insights(mock_gemini):
    hits = [SearchHit(sub_question="q", answer="a")]
    fact_check = FactCheckReport(results=[])
    insights = ResearchInsights(
        key_insights=["i1", "i2"], trends=["t1"], opportunities=["o1"], risks=["r1"]
    )
    mock_gemini.set_structured(insights)
    out = SummarizerAgent().run(hits, fact_check)
    assert len(out.key_insights) == 2


def test_report_writer_returns_markdown(mock_gemini, sample_topic):
    insights = ResearchInsights(key_insights=[], trends=[], opportunities=[], risks=[])
    hits = [SearchHit(sub_question="q", answer="a", citations=["http://x"])]
    mock_gemini.set_text("# Report\n\nBody.")
    out = ReportWriterAgent().run(sample_topic, insights, hits)
    assert out.startswith("# Report")


def test_presentation_returns_markdown(mock_gemini, sample_topic):
    insights = ResearchInsights(key_insights=[], trends=[], opportunities=[], risks=[])
    mock_gemini.set_text("## Slide 1: Title")
    out = PresentationAgent().run(sample_topic, insights)
    assert out.startswith("## Slide 1")


def test_web_search_offline_uses_corpus(mock_gemini):
    mock_gemini.set_text("Offline answer body referencing [1].")
    agent = WebSearchAgent(offline=True)
    hit = agent.run("What is agentic AI?")
    assert hit.sub_question == "What is agentic AI?"
    assert hit.answer.startswith("Offline answer")
    assert hit.citations
