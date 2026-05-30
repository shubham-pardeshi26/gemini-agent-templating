"""CLI for research_team."""

from __future__ import annotations

import argparse
import json
import sys

from research_team.pipeline import ResearchPipeline
from shared.config import GOOGLE_SEARCH_OFFLINE


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("topic", help="Research topic")
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Use the offline corpus instead of Google Search grounding",
    )
    parser.add_argument(
        "--max-sub-questions",
        type=int,
        default=4,
        help="Cap on sub-questions to keep the demo fast",
    )
    args = parser.parse_args(argv)

    offline = args.offline or GOOGLE_SEARCH_OFFLINE

    pipeline = ResearchPipeline(offline=offline)
    result = pipeline.run(args.topic, max_sub_questions=args.max_sub_questions)

    print(json.dumps({k: v for k, v in result.items() if k not in ("report", "deck")}, indent=2))
    print("\n---\nReport:\n")
    print(result["report"])
    print("\n---\nDeck:\n")
    print(result["deck"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
