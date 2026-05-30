"""
Template 02 — System Instruction + Sampling Controls
Use case: persona-driven agent with tuned creativity.
Parameters: system_instruction, temperature, top_p, top_k, max_output_tokens.
"""

from google.genai import types

from shared.gemini_client import client
from shared.logger import Logger


class PersonaAgent:

    def __init__(
        self,
        persona: str,
        model: str = "gemini-2.5-flash",
        temperature: float = 0.9,
        top_p: float = 0.95,
        top_k: int = 40,
        max_output_tokens: int = 512,
    ):
        self.model = model
        self.log = Logger.get("template.persona")

        self.config = types.GenerateContentConfig(
            system_instruction=persona,
            temperature=temperature,
            top_p=top_p,
            top_k=top_k,
            max_output_tokens=max_output_tokens,
        )

    def run(self, prompt: str) -> str:

        self.log.info("Persona run | temp=%s top_p=%s", self.config.temperature, self.config.top_p)

        response = client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=self.config,
        )

        return response.text


if __name__ == "__main__":

    agent = PersonaAgent(
        persona="You are a grumpy senior SRE. Answer tersely with dry humor.",
    )
    print(agent.run("Why did my pod OOMKill?"))
