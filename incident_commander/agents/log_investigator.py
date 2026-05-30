from incident_commander.prompts import LOGS_PROMPT
from incident_commander.schemas import LogFindings
from incident_commander.tools import read_logs
from shared.logger import Logger
from shared.structured import generate_structured


class LogInvestigator:

    def __init__(self, model: str = "gemini-2.5-flash"):
        self.model = model
        self.log = Logger.get("incident.logs")

    def run(self, alert: str) -> LogFindings:
        self.log.info("Reading logs + analysing")
        error_lines = read_logs(level="ERROR", limit=60)
        warn_lines = read_logs(level="WARN", limit=30)
        sample = "\n".join(error_lines + warn_lines)

        prompt = (
            f"Alert: {alert}\n\n"
            f"Recent ERROR/WARN log lines:\n{sample}\n\n"
            "Summarize the dominant error types and affected services."
        )

        return generate_structured(
            prompt=prompt,
            schema=LogFindings,
            model=self.model,
            system_instruction=LOGS_PROMPT,
            temperature=0.2,
        )
