"""
Template 05 — Multi-Turn Chat Session
Use case: stateful conversation with history.
Parameters: chats.create, send_message, history.
"""

from google.genai import types

from shared.gemini_client import client
from shared.logger import Logger


class ChatAgent:

    def __init__(
        self,
        system_instruction: str,
        model: str = "gemini-2.5-flash",
        temperature: float = 0.7,
    ):
        self.log = Logger.get("template.chat")

        self.chat = client.chats.create(
            model=model,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=temperature,
            ),
        )

    def send(self, message: str) -> str:

        self.log.info("User -> %s chars", len(message))

        response = self.chat.send_message(message)

        return response.text

    def history(self):
        return self.chat.get_history()


if __name__ == "__main__":

    agent = ChatAgent("You are a concise Python tutor.")
    print(agent.send("What is a generator?"))
    print(agent.send("Give me a one-line example."))
    print(f"\n[turns: {len(agent.history())}]")
