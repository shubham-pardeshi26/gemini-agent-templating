"""CLI entrypoint for incident_commander.

Run:
    python -m incident_commander.main "Payment Service Latency Increased by 400%"

If sample_data is missing, regenerates synth data first.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from incident_commander.pipeline import IncidentPipeline
from incident_commander.synth.generate import default_data_dir, generate_all
from shared.logger import Logger


log = Logger.get("incident.main")


def ensure_synth() -> None:
    data_dir = default_data_dir()
    required = ["metrics.json", "logs.txt", "deploys.json", "deps.json"]
    if not all((data_dir / f).exists() for f in required):
        log.info("Synth data missing, generating into %s", data_dir)
        generate_all(data_dir)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("alert", help="The incident alert text")
    parser.add_argument(
        "--regen-synth",
        action="store_true",
        help="Regenerate synthetic data before running",
    )
    args = parser.parse_args(argv)

    if args.regen_synth:
        generate_all(default_data_dir())
    else:
        ensure_synth()

    pipeline = IncidentPipeline()
    result = pipeline.run(args.alert)

    print(json.dumps({k: v for k, v in result.items() if k != "postmortem"}, indent=2))
    print("\n---\nPostmortem:\n")
    print(result["postmortem"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
