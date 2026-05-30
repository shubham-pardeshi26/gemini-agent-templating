"""
Template 09 — Multimodal Vision
Use case: reason about an image + text prompt.
Parameters: contents=[image_part, text_part], Part.from_bytes / from_uri.
"""

from pathlib import Path

from google.genai import types

from shared.gemini_client import client
from shared.logger import Logger


class VisionAgent:

    def __init__(self, model: str = "gemini-2.5-flash"):
        self.model = model
        self.log = Logger.get("template.vision")

    def describe(self, image_path: str, question: str) -> str:

        self.log.info("Vision run | image=%s", image_path)

        image_bytes = Path(image_path).read_bytes()
        mime = self._mime_for(image_path)

        response = client.models.generate_content(
            model=self.model,
            contents=[
                types.Part.from_bytes(data=image_bytes, mime_type=mime),
                question,
            ],
        )

        return response.text

    @staticmethod
    def _mime_for(path: str) -> str:
        ext = Path(path).suffix.lower().lstrip(".")
        return {"jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png", "webp": "image/webp"}.get(ext, "image/jpeg")


if __name__ == "__main__":

    agent = VisionAgent()
    print(agent.describe("sample.png", "What is in this image? Be concise."))
