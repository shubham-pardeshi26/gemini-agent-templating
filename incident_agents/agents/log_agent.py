from shared.logger import Logger


class LogAgent:

    def __init__(self):
        self.log = Logger.get("incident.log_agent")

    def run(self, logs):

        self.log.info("LogAgent: scanning %d chars of logs", len(logs))

        findings = []

        if "timeout" in logs.lower():
            findings.append(
                "Database timeout detected"
            )

        if "connection pool" in logs.lower():
            findings.append(
                "Connection pool issue detected"
            )

        self.log.info("LogAgent: %d findings", len(findings))

        return findings
