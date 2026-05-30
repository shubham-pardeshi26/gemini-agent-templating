from agents.log_agent import LogAgent
from agents.rca_agent import RCAAgent
from agents.recommendation_agent import (
    RecommendationAgent
)
from shared.logger import Logger


class IncidentManager:

    def __init__(self):

        self.log = Logger.get("incident.manager")
        self.log_agent = LogAgent()
        self.rca_agent = RCAAgent()
        self.recommendation_agent = (
            RecommendationAgent()
        )

    def execute(self, logs):

        self.log.info("Manager: starting incident pipeline")

        findings = self.log_agent.run(logs)
        self.log.info("Manager: %d findings extracted", len(findings))

        rca = self.rca_agent.run(findings)
        self.log.info("Manager: RCA produced")

        recommendation = (
            self.recommendation_agent.run(rca)
        )
        self.log.info("Manager: recommendations produced")

        return {
            "findings": findings,
            "rca": rca,
            "recommendation": recommendation
        }
