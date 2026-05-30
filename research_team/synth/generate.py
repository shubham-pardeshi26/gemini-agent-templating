"""Synthetic offline corpus for research_team.

When ``GOOGLE_SEARCH_OFFLINE=1`` (or pipeline's ``offline=True`` flag), the search
agents pull "results" from this corpus instead of calling Google Search.
"""

from __future__ import annotations

import json
from pathlib import Path


CORPUS = [
    {
        "title": "The Rise of Agentic AI: A Survey",
        "uri": "https://arxiv.org/abs/2410.00001",
        "snippet": (
            "Agentic AI systems combine LLMs with tool use, planning, and memory. "
            "Recent surveys note rapid adoption in coding, research, and customer support."
        ),
    },
    {
        "title": "Multi-Agent Orchestration Patterns in 2026",
        "uri": "https://example.com/multi-agent-patterns-2026",
        "snippet": (
            "Manager-worker, debate, and graph-of-agents are the three dominant patterns. "
            "Manager-worker dominates production deployments due to determinism."
        ),
    },
    {
        "title": "Enterprise AI Adoption Report",
        "uri": "https://example.com/enterprise-ai-2026",
        "snippet": (
            "62% of Fortune 500 companies report at least one agent in production by Q1 2026. "
            "Top use cases: incident response, research, customer triage."
        ),
    },
    {
        "title": "Risks and Failure Modes of Autonomous Agents",
        "uri": "https://example.com/agent-risks",
        "snippet": (
            "Common failures: prompt injection, infinite tool loops, hallucinated function calls, "
            "and goal drift in long-running agents."
        ),
    },
    {
        "title": "Tool Calling Benchmarks: Gemini, Claude, GPT",
        "uri": "https://example.com/tool-bench-2026",
        "snippet": (
            "On the BFCL benchmark, the top three frontier models are within 5 points of each other. "
            "Cost per resolved task varies more than capability."
        ),
    },
    {
        "title": "Open-Source Agent Frameworks Compared",
        "uri": "https://example.com/oss-agent-frameworks",
        "snippet": (
            "LangGraph, CrewAI, AutoGen, and Anthropic's Agent SDK each take different "
            "stances on state, retries, and observability."
        ),
    },
    {
        "title": "Economics of Multi-Agent Systems",
        "uri": "https://example.com/agent-economics",
        "snippet": (
            "Per-task costs are dominated by reasoning tokens. Cached prompts and "
            "structured outputs reduce cost 2-5x in observed deployments."
        ),
    },
]


def generate_all(out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "corpus.json"
    path.write_text(json.dumps(CORPUS, indent=2))
    return path


def default_data_dir() -> Path:
    return Path(__file__).resolve().parent.parent / "sample_data"


def load_corpus() -> list[dict]:
    path = default_data_dir() / "corpus.json"
    if not path.exists():
        generate_all(default_data_dir())
    return json.loads(path.read_text())


if __name__ == "__main__":
    path = generate_all(default_data_dir())
    print(f"corpus: {path}")
