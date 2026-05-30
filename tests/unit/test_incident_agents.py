import pytest

from incident_commander.agents.commander import CommanderAgent
from incident_commander.agents.dependency_investigator import DependencyInvestigator
from incident_commander.agents.log_investigator import LogInvestigator
from incident_commander.agents.metrics_investigator import MetricsInvestigator
from incident_commander.agents.postmortem import PostmortemAgent
from incident_commander.agents.remediation import RemediationAgent
from incident_commander.schemas import (
    DependencyFindings,
    InvestigationPlan,
    InvestigationStep,
    LogFindings,
    MetricsFindings,
    RemediationAction,
    RemediationPlan,
    RootCause,
)
from incident_commander.synth.generate import default_data_dir, generate_all


@pytest.fixture(autouse=True)
def _ensure_synth():
    generate_all(default_data_dir())


def test_commander_returns_plan(mock_gemini, sample_alert):
    plan = InvestigationPlan(
        summary="Investigate payment-api latency",
        steps=[InvestigationStep(data_source="metrics", question="what spiked?")],
    )
    mock_gemini.set_structured(plan)
    result = CommanderAgent().run(sample_alert)
    assert result == plan
    assert mock_gemini.calls[0][1]["schema"] == "InvestigationPlan"


def test_metrics_investigator_returns_findings(mock_gemini, sample_alert):
    findings = MetricsFindings(
        affected_services=["payment-api"],
        anomalies=["latency 4x baseline"],
        notes="spike at minute 7",
    )
    mock_gemini.set_structured(findings)
    result = MetricsInvestigator().run(sample_alert)
    assert result.affected_services == ["payment-api"]


def test_log_investigator_returns_findings(mock_gemini, sample_alert):
    findings = LogFindings(
        affected_services=["payment-api"],
        dominant_error_types=["DatabaseTimeoutException"],
        representative_lines=["..."],
    )
    mock_gemini.set_structured(findings)
    result = LogInvestigator().run(sample_alert)
    assert "DatabaseTimeoutException" in result.dominant_error_types


def test_dependency_investigator_returns_findings(mock_gemini, sample_alert):
    findings = DependencyFindings(
        degraded=["postgres-primary"],
        healthy=["redis-cache", "kafka-broker"],
        notes="postgres elevated latency",
    )
    mock_gemini.set_structured(findings)
    result = DependencyInvestigator().run(sample_alert)
    assert "postgres-primary" in result.degraded


def test_remediation_returns_plan(mock_gemini):
    rca = RootCause(
        root_cause="Bad query in payment-api v1.3.2",
        confidence=0.88,
        contributing_factors=["new GROUP BY"],
        suspected_change="payment-api v1.3.2",
    )
    plan = RemediationPlan(
        actions=[
            RemediationAction(
                title="Rollback v1.3.2",
                command="kubectl rollout undo deploy/payment-api",
                expected_effect="latency drops to baseline",
                risk="low",
            )
        ]
    )
    mock_gemini.set_structured(plan)
    result = RemediationAgent().run(rca)
    assert result.actions[0].title.startswith("Rollback")


def test_postmortem_returns_markdown(mock_gemini):
    rca = RootCause(
        root_cause="Bad query in payment-api v1.3.2",
        confidence=0.88,
        contributing_factors=[],
    )
    metrics = MetricsFindings(affected_services=[], anomalies=[], notes="")
    logs = LogFindings(affected_services=[], dominant_error_types=[], representative_lines=[])
    deps = DependencyFindings(degraded=[], healthy=[], notes="")
    plan = RemediationPlan(actions=[])
    mock_gemini.set_text("## Summary\n...\n## Timeline\n...\n## Root Cause\n...")
    md = PostmortemAgent().run("alert", metrics, logs, deps, rca, plan)
    assert "## Summary" in md


def test_rca_agent_uses_thinking(monkeypatch, sample_alert):
    """RootCauseAnalyst calls the raw client; check it sets a thinking_config."""
    from incident_commander.agents.root_cause_analyst import RootCauseAnalyst

    captured = {}

    def fake_generate_content(model, contents, config):
        captured["model"] = model
        captured["config"] = config
        rsp = type("Rsp", (), {})()
        rsp.text = (
            '{"root_cause":"x","confidence":0.5,"contributing_factors":[],"suspected_change":null}'
        )
        return rsp

    monkeypatch.setattr(
        "shared.gemini_client.client.models.generate_content", fake_generate_content
    )
    monkeypatch.setattr(
        "incident_commander.agents.root_cause_analyst.client.models.generate_content",
        fake_generate_content,
    )

    metrics = MetricsFindings(affected_services=[], anomalies=[], notes="")
    logs = LogFindings(affected_services=[], dominant_error_types=[], representative_lines=[])
    deps = DependencyFindings(degraded=[], healthy=[], notes="")
    rca = RootCauseAnalyst().run(sample_alert, metrics, logs, deps)

    assert isinstance(rca, RootCause)
    assert captured["config"].thinking_config is not None
    assert captured["config"].thinking_config.thinking_budget > 0
