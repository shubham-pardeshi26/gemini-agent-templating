from shared.gemini_client import client
from shared.prompts import RESEARCH_PROMPT
from shared.logger import Logger


class ResearchAgent:

    def __init__(self):
        self.log = Logger.get("research.researcher")

    def run(self, topic):

        self.log.info("Researcher: running on topic")

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"""
            {RESEARCH_PROMPT}

            Topic:
            {topic}
            """
        )

        self.log.info("Researcher: response received")

        return response.text
