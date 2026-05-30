from shared.gemini_client import client
from shared.prompts import WRITER_PROMPT
from shared.logger import Logger


class WriterAgent:

    def __init__(self):
        self.log = Logger.get("research.writer")

    def run(self, summary):

        self.log.info("Writer: polishing summary")

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"""
            {WRITER_PROMPT}

            {summary}
            """
        )

        self.log.info("Writer: response received")

        return response.text
