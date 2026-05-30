from shared.gemini_client import client
from shared.prompts import RCA_PROMPT
from shared.logger import Logger


class RCAAgent:

    def __init__(self):
        self.log = Logger.get("incident.rca_agent")

    def run(self, findings):

        self.log.info("RCAAgent: running on %d findings", len(findings))

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"""
            {RCA_PROMPT}

            Findings:
            {findings}
            """
        )

        self.log.info("RCAAgent: response received")

        return response.text
