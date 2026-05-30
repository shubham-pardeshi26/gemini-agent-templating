"""Web search agent — uses Gemini's GoogleSearch tool, with offline fallback."""

from __future__ import annotations

from google.genai import types

from research_team.prompts import WEB_SEARCH_PROMPT
from research_team.schemas import SearchHit
from research_team.synth.generate import load_corpus
from shared.gemini_client import client
from shared.logger import Logger
from shared.structured import generate_text


class WebSearchAgent:

    def __init__(self, model: str = "gemini-2.5-flash", offline: bool = False):
        self.model = model
        self.offline = offline
        self.log = Logger.get("research.web_search")

    def run(self, sub_question: str) -> SearchHit:
        if self.offline:
            return self._offline(sub_question)
        return self._online(sub_question)

    def _online(self, sub_question: str) -> SearchHit:
        self.log.info("Online grounded search")
        config = types.GenerateContentConfig(
            system_instruction=WEB_SEARCH_PROMPT,
            tools=[types.Tool(google_search=types.GoogleSearch())],
            temperature=0.3,
        )
        response = client.models.generate_content(
            model=self.model,
            contents=sub_question,
            config=config,
        )

        citations: list[str] = []
        candidates = getattr(response, "candidates", None) or []
        if candidates:
            grounding = getattr(candidates[0], "grounding_metadata", None)
            if grounding:
                for chunk in getattr(grounding, "grounding_chunks", []) or []:
                    web = getattr(chunk, "web", None)
                    if web and getattr(web, "uri", None):
                        citations.append(web.uri)

        if not citations:
            self.log.warning("No grounding citations returned, falling back to offline corpus")
            return self._offline(sub_question)

        return SearchHit(
            sub_question=sub_question,
            answer=response.text,
            citations=citations,
        )

    def _offline(self, sub_question: str) -> SearchHit:
        self.log.info("Offline corpus lookup")
        corpus = load_corpus()
        corpus_text = "\n\n".join(
            f"[{i+1}] {doc['title']} ({doc['uri']})\n{doc['snippet']}"
            for i, doc in enumerate(corpus)
        )
        prompt = (
            f"Sub-question: {sub_question}\n\n"
            f"Available source notes:\n{corpus_text}\n\n"
            "Answer using only the source notes above. Cite [n] markers inline."
        )
        text = generate_text(
            prompt=prompt,
            model=self.model,
            system_instruction=WEB_SEARCH_PROMPT,
            temperature=0.3,
        )
        return SearchHit(
            sub_question=sub_question,
            answer=text,
            citations=[doc["uri"] for doc in corpus],
        )
