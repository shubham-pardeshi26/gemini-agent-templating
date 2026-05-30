"""Shared pytest fixtures.

Every test that touches Gemini patches the chokepoints in ``shared.structured``
and ``shared.gemini_client`` so no real network calls are made. The
``GEMINI_API_KEY`` env var is set to a dummy so import-time client construction
does not error.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock

import pytest


REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

# Ensure the genai client construction never fails on import.
os.environ.setdefault("GEMINI_API_KEY", "test-key")


@pytest.fixture
def sample_alert() -> str:
    return "Payment Service Latency Increased by 400%"


@pytest.fixture
def sample_topic() -> str:
    return "Future of Agentic AI"


@pytest.fixture
def sample_idea() -> str:
    return "AI Tutor Platform for College Students"


def _wrap_response(text: str) -> Any:
    """Return an object with the minimal shape the agents read from."""
    candidate = MagicMock()
    candidate.grounding_metadata = MagicMock(grounding_chunks=[])
    response = MagicMock()
    response.text = text
    response.candidates = [candidate]
    return response


@pytest.fixture
def mock_gemini(monkeypatch):
    """Patch ``shared.structured.generate_structured`` and ``generate_text``
    plus the underlying ``client.models.generate_content``.

    Returns a ``MockGemini`` controller with:
      .set_structured(model_class, instance) -> the next structured call returns this
      .set_text(text)                        -> the next text call returns this
      .set_response_text(text)               -> the next raw client call returns this
      .calls                                 -> list of (kind, args/kwargs) per invocation
    """
    from pydantic import BaseModel

    class MockGemini:
        def __init__(self) -> None:
            self.structured_queue: list[BaseModel] = []
            self.text_queue: list[str] = []
            self.response_queue: list[Any] = []
            self.calls: list[tuple[str, dict]] = []

        def set_structured(self, instance: BaseModel) -> None:
            self.structured_queue.append(instance)

        def set_text(self, text: str) -> None:
            self.text_queue.append(text)

        def set_response_text(self, text: str) -> None:
            self.response_queue.append(_wrap_response(text))

    controller = MockGemini()

    def fake_generate_structured(prompt, schema, **kwargs):
        controller.calls.append(("structured", {"schema": schema.__name__, "prompt": prompt[:120]}))
        if not controller.structured_queue:
            raise AssertionError(
                f"mock_gemini: no structured response queued for schema={schema.__name__}"
            )
        return controller.structured_queue.pop(0)

    def fake_generate_text(prompt, **kwargs):
        controller.calls.append(("text", {"prompt": prompt[:120]}))
        if not controller.text_queue:
            raise AssertionError("mock_gemini: no text response queued")
        return controller.text_queue.pop(0)

    def fake_generate_content(*args, **kwargs):
        controller.calls.append(("raw", {"model": kwargs.get("model")}))
        if not controller.response_queue:
            raise AssertionError("mock_gemini: no raw response queued")
        return controller.response_queue.pop(0)

    monkeypatch.setattr("shared.structured.generate_structured", fake_generate_structured)
    monkeypatch.setattr("shared.structured.generate_text", fake_generate_text)
    monkeypatch.setattr("shared.gemini_client.client.models.generate_content", fake_generate_content)

    # Re-export through the modules that imported them eagerly at module-load time.
    # Each agent file does `from shared.structured import generate_structured` so we must
    # also patch the references inside those modules.
    import shared.structured as ss

    for module_path in (
        # incident_commander
        "incident_commander.agents.commander",
        "incident_commander.agents.metrics_investigator",
        "incident_commander.agents.log_investigator",
        "incident_commander.agents.dependency_investigator",
        "incident_commander.agents.remediation",
        "incident_commander.agents.postmortem",
        # research_team
        "research_team.agents.planner",
        "research_team.agents.web_search",
        "research_team.agents.fact_checker",
        "research_team.agents.summarizer",
        "research_team.agents.report_writer",
        "research_team.agents.presentation",
        # startup_cofounder
        "startup_cofounder.agents.strategist",
        "startup_cofounder.agents.market_research",
        "startup_cofounder.agents.competitor",
        "startup_cofounder.agents.business_model",
        "startup_cofounder.agents.financial",
        "startup_cofounder.agents.risk",
        "startup_cofounder.agents.pitch_deck",
    ):
        try:
            mod = __import__(module_path, fromlist=["*"])
        except ImportError:
            continue
        if hasattr(mod, "generate_structured"):
            monkeypatch.setattr(mod, "generate_structured", fake_generate_structured)
        if hasattr(mod, "generate_text"):
            monkeypatch.setattr(mod, "generate_text", fake_generate_text)

    return controller
