"""
Template 04 — Streaming Response
Use case: token-by-token output for chat UIs / long generations.
Parameters: generate_content_stream.
"""

from shared.gemini_client import client
from shared.logger import Logger


class StreamingAgent:

    def __init__(self, model: str = "gemini-2.5-flash"):
        self.model = model
        self.log = Logger.get("template.streaming")

    def run(self, prompt: str):

        self.log.info("Streaming response")

        stream = client.models.generate_content_stream(
            model=self.model,
            contents=prompt,
        )

        for chunk in stream:
            if chunk.text:
                yield chunk.text


if __name__ == "__main__":

    agent = StreamingAgent()
    for piece in agent.run("List 5 reasons a TCP connection might hang."):
        print(piece, end="", flush=True)
    print()
