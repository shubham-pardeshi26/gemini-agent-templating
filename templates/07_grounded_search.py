"""
Template 07 — Grounded Search (Google Search tool)
Use case: answers backed by live web search with citations.
Parameters: tools=[GoogleSearch].
"""

from google.genai import types

from shared.gemini_client import client
from shared.logger import Logger


class GroundedSearchAgent:

    def __init__(self, model: str = "gemini-2.5-flash"):
        self.model = model
        self.log = Logger.get("template.grounded_search")

        self.config = types.GenerateContentConfig(
            tools=[types.Tool(google_search=types.GoogleSearch())],
        )

    def run(self, prompt: str) -> dict:

        self.log.info("Grounded search run")

        response = client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=self.config,
        )

        citations = []
        grounding = getattr(response.candidates[0], "grounding_metadata", None)
        if grounding and grounding.grounding_chunks:
            for chunk in grounding.grounding_chunks:
                if chunk.web:
                    citations.append({"title": chunk.web.title, "uri": chunk.web.uri})

        return {"answer": response.text, "citations": citations}


if __name__ == "__main__":

    agent = GroundedSearchAgent()
    result = agent.run("What is the latest stable Kubernetes minor release?")
    print(result["answer"])
    print("\nSources:")
    for c in result["citations"]:
        print(f"- {c['title']}: {c['uri']}")
