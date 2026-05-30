"""IncidentPipeline orchestrates all 7 agents end-to-end."""

from __future__ import annotations

from typing import Any

from incident_commander.agents.commander import CommanderAgent
from incident_commander.agents.dependency_investigator import DependencyInvestigator
from incident_commander.agents.log_investigator import LogInvestigator
from incident_commander.agents.metrics_investigator import MetricsInvestigator
from incident_commander.agents.postmortem import PostmortemAgent
from incident_commander.agents.remediation import RemediationAgent
from incident_commander.agents.root_cause_analyst import RootCauseAnalyst
from shared.logger import Logger


class IncidentPipeline:

    def __init__(self) -> None:
        self.log = Logger.get("incident.pipeline")
        self.commander = CommanderAgent()
        self.metrics = MetricsInvestigator()
        self.logs = LogInvestigator()
        self.deps = DependencyInvestigator()
        self.rca = RootCauseAnalyst()
        self.remediation = RemediationAgent()
        self.postmortem = PostmortemAgent()

    def run(self, alert: str) -> dict[str, Any]:
        self.log.info("Pipeline start | alert=%r", alert[:80])

        plan = self.commander.run(alert)
        self.log.info("Plan ready | %d steps", len(plan.steps))

        metrics_findings = self.metrics.run(alert)
        log_findings = self.logs.run(alert)
        dep_findings = self.deps.run(alert)
        self.log.info(
            "Investigators done | metrics_anom=%d, log_errs=%d, deps_degraded=%d",
            len(metrics_findings.anomalies),
            len(log_findings.dominant_error_types),
            len(dep_findings.degraded),
        )

        rca = self.rca.run(alert, metrics_findings, log_findings, dep_findings)
        self.log.info("RCA done | confidence=%.2f", rca.confidence)

        remediation = self.remediation.run(rca)
        self.log.info("Remediation done | %d actions", len(remediation.actions))

        postmortem_md = self.postmortem.run(
            alert, metrics_findings, log_findings, dep_findings, rca, remediation
        )
        self.log.info("Postmortem done | %d chars", len(postmortem_md))

        return {
            "plan": plan.model_dump(),
            "findings": {
                "metrics": metrics_findings.model_dump(),
                "logs": log_findings.model_dump(),
                "dependencies": dep_findings.model_dump(),
            },
            "rca": rca.model_dump(),
            "remediation": remediation.model_dump(),
            "postmortem": postmortem_md,
        }
