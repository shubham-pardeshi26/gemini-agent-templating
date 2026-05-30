"""CLI for startup_cofounder."""

from __future__ import annotations

import argparse
import json
import sys

from startup_cofounder.pipeline import StartupPipeline
from startup_cofounder.synth.generate import default_data_dir, generate_all


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("idea", help="Startup idea description")
    parser.add_argument(
        "--regen-synth",
        action="store_true",
        help="Regenerate synthetic market priors before running",
    )
    args = parser.parse_args(argv)

    if args.regen_synth or not (default_data_dir() / "market_seed.json").exists():
        generate_all(default_data_dir())

    pipeline = StartupPipeline()
    result = pipeline.run(args.idea)

    print(json.dumps({k: v for k, v in result.items() if k != "pitch"}, indent=2))
    print("\n---\nPitch deck:\n")
    print(result["pitch"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
