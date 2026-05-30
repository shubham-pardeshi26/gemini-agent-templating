from shared.gemini_client import client
from shared.prompts import RECOMMENDATION_PROMPT
from shared.logger import Logger


class RecommendationAgent:

    def __init__(self):
        self.log = Logger.get("incident.recommendation_agent")

    def run(self, rca):

        self.log.info("RecommendationAgent: generating remediation")

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"""
            {RECOMMENDATION_PROMPT}

            RCA:
            {rca}
            """
        )

        self.log.info("RecommendationAgent: response received")

        return response.text
