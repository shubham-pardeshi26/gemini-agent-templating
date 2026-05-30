"""
Template 01 — Basic Text Generation
Use case: one-shot prompt, default model behavior.
Parameters: model, contents.
"""

from shared.gemini_client import client
from shared.logger import Logger


class BasicTextAgent:

    def __init__(self, model: str = "gemini-2.5-flash"):
        self.model = model
        self.log = Logger.get("template.basic_text")

    def run(self, prompt: str) -> str:

        self.log.info("Generating with model=%s", self.model)

        response = client.models.generate_content(
            model=self.model,
            contents=prompt,
        )

        return response.text


if __name__ == "__main__":

    agent = BasicTextAgent()
    print(agent.run("Explain what a Kubernetes Pod is in 2 sentences."))
