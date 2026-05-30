from shared.gemini_client import client
from shared.prompts import SUMMARY_PROMPT
from shared.logger import Logger


class SummarizerAgent:

    def __init__(self):
        self.log = Logger.get("research.summarizer")

    def run(self, research):

        self.log.info("Summarizer: condensing research")

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"""
            {SUMMARY_PROMPT}

            {research}
            """
        )

        self.log.info("Summarizer: response received")

        return response.text
