"""
Template 10 — Safety Settings Tuning
Use case: customize content filter thresholds (e.g. for red-team / research).
Parameters: safety_settings (category + threshold).
"""

from google.genai import types

from shared.gemini_client import client
from shared.logger import Logger


class SafetyTunedAgent:

    def __init__(self, model: str = "gemini-2.5-flash"):
        self.model = model
        self.log = Logger.get("template.safety")

        self.config = types.GenerateContentConfig(
            safety_settings=[
                types.SafetySetting(
                    category=types.HarmCategory.HARM_CATEGORY_HARASSMENT,
                    threshold=types.HarmBlockThreshold.BLOCK_ONLY_HIGH,
                ),
                types.SafetySetting(
                    category=types.HarmCategory.HARM_CATEGORY_HATE_SPEECH,
                    threshold=types.HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
                ),
                types.SafetySetting(
                    category=types.HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT,
                    threshold=types.HarmBlockThreshold.BLOCK_LOW_AND_ABOVE,
                ),
                types.SafetySetting(
                    category=types.HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT,
                    threshold=types.HarmBlockThreshold.BLOCK_MEDIUM_AND_ABOVE,
                ),
            ],
        )

    def run(self, prompt: str) -> dict:

        self.log.info("Safety-tuned run")

        response = client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=self.config,
        )

        return {
            "text": response.text,
            "prompt_feedback": response.prompt_feedback,
            "finish_reason": response.candidates[0].finish_reason if response.candidates else None,
        }


if __name__ == "__main__":

    agent = SafetyTunedAgent()
    result = agent.run("Explain how SQL injection works at a high level for defensive education.")
    print(result["text"])
    print("\nfinish_reason:", result["finish_reason"])
