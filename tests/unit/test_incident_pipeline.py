from unittest.mock import MagicMock

from incident_commander.pipeline import IncidentPipeline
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


def _build_pipeline_with_mocks() -> IncidentPipeline:
    p = IncidentPipeline.__new__(IncidentPipeline)
    p.log = MagicMock()
    p.commander = MagicMock()
    p.metrics = MagicMock()
    p.logs = MagicMock()
    p.deps = MagicMock()
    p.rca = MagicMock()
    p.remediation = MagicMock()
    p.postmortem = MagicMock()
    return p


def test_pipeline_calls_each_agent_in_order(sample_alert):
    p = _build_pipeline_with_mocks()
    p.commander.run.return_value = InvestigationPlan(
        summary="x", steps=[InvestigationStep(data_source="metrics", question="?")]
    )
    p.metrics.run.return_value = MetricsFindings(affected_services=["payment-api"], anomalies=["a"], notes="")
    p.logs.run.return_value = LogFindings(
        affected_services=["payment-api"], dominant_error_types=["DatabaseTimeoutException"], representative_lines=[]
    )
    p.deps.run.return_value = DependencyFindings(
        degraded=["postgres-primary"], healthy=[], notes=""
    )
    p.rca.run.return_value = RootCause(
        root_cause="bad query", confidence=0.9, contributing_factors=[]
    )
    p.remediation.run.return_value = RemediationPlan(
        actions=[RemediationAction(title="rollback", command="kubectl ...", expected_effect="ok", risk="low")]
    )
    p.postmortem.run.return_value = "## Summary\n..."

    out = p.run(sample_alert)

    assert set(out) == {"plan", "findings", "rca", "remediation", "postmortem"}
    assert set(out["findings"]) == {"metrics", "logs", "dependencies"}
    assert out["rca"]["confidence"] == 0.9
    assert out["postmortem"].startswith("## Summary")

    p.commander.run.assert_called_once_with(sample_alert)
    p.metrics.run.assert_called_once_with(sample_alert)
    p.logs.run.assert_called_once_with(sample_alert)
    p.deps.run.assert_called_once_with(sample_alert)
    p.rca.run.assert_called_once()
    p.remediation.run.assert_called_once()
    p.postmortem.run.assert_called_once()
