"""
Template 08 — Thinking Mode (extended reasoning)
Use case: hard problems benefiting from explicit reasoning budget.
Parameters: thinking_config.thinking_budget, include_thoughts.
Note: only effective on thinking-capable models (e.g. gemini-2.5-pro/flash).
"""

from google.genai import types

from shared.gemini_client import client
from shared.logger import Logger


class ThinkingAgent:

    def __init__(
        self,
        model: str = "gemini-2.5-flash",
        thinking_budget: int = 2048,
        include_thoughts: bool = False,
    ):
        self.model = model
        self.log = Logger.get("template.thinking")

        self.config = types.GenerateContentConfig(
            thinking_config=types.ThinkingConfig(
                thinking_budget=thinking_budget,
                include_thoughts=include_thoughts,
            ),
        )

    def run(self, prompt: str) -> str:

        self.log.info("Thinking run | budget=%d", self.config.thinking_config.thinking_budget)

        response = client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=self.config,
        )

        return response.text


if __name__ == "__main__":

    agent = ThinkingAgent(thinking_budget=4096)
    print(agent.run(
        "A farmer has 17 sheep. All but 9 run away. How many are left? "
        "Explain your reasoning step by step."
    ))
