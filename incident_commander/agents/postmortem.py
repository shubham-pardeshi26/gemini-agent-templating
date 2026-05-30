from incident_commander.prompts import POSTMORTEM_PROMPT
from incident_commander.schemas import (
    DependencyFindings,
    LogFindings,
    MetricsFindings,
    RemediationPlan,
    RootCause,
)
from shared.logger import Logger
from shared.structured import generate_text


class PostmortemAgent:

    def __init__(self, model: str = "gemini-2.5-flash"):
        self.model = model
        self.log = Logger.get("incident.postmortem")

    def run(
        self,
        alert: str,
        metrics: MetricsFindings,
        logs: LogFindings,
        deps: DependencyFindings,
        rca: RootCause,
        remediation: RemediationPlan,
    ) -> str:
        self.log.info("Drafting postmortem markdown")
        prompt = (
            f"Alert:\n{alert}\n\n"
            f"Metrics findings:\n{metrics.model_dump_json(indent=2)}\n\n"
            f"Log findings:\n{logs.model_dump_json(indent=2)}\n\n"
            f"Dependency findings:\n{deps.model_dump_json(indent=2)}\n\n"
            f"Root cause:\n{rca.model_dump_json(indent=2)}\n\n"
            f"Remediation plan:\n{remediation.model_dump_json(indent=2)}\n\n"
            "Write the postmortem in Markdown."
        )
        return generate_text(
            prompt=prompt,
            model=self.model,
            system_instruction=POSTMORTEM_PROMPT,
            temperature=0.5,
            max_output_tokens=2048,
        )
