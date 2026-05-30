"""End-to-end live-API smoke test for all three pipelines.

Hits the real Gemini API. Costs API quota. Run from repo root:

    python live_check.py
    python live_check.py --only incident startup           # subset
    python live_check.py --research-online                 # use Google Search grounding
    python live_check.py --skip-server                     # skip FastAPI /health + /run

Each project is a single test step that prints pass/fail + timing + a short preview.
Exit code: 0 if all selected steps pass, 1 otherwise.
"""

from __future__ import annotations

import argparse
import sys
import time
import traceback
from pathlib import Path
from typing import Callable

REPO_ROOT = Path(__file__).resolve().parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from shared.logger import Logger  # noqa: E402

log = Logger.get("live_check")


# ---------- per-project steps ----------


def step_incident(alert: str) -> str:
    from incident_commander.pipeline import IncidentPipeline
    from incident_commander.synth.generate import default_data_dir, generate_all

    generate_all(default_data_dir())
    result = IncidentPipeline().run(alert)
    return (
        f"plan_steps={len(result['plan']['steps'])} "
        f"rca_confidence={result['rca']['confidence']:.2f} "
        f"actions={len(result['remediation']['actions'])} "
        f"postmortem_chars={len(result['postmortem'])}"
    )


def step_research(topic: str, offline: bool, max_sub_questions: int) -> str:
    from research_team.pipeline import ResearchPipeline
    from research_team.synth.generate import default_data_dir, generate_all

    if offline:
        generate_all(default_data_dir())
    result = ResearchPipeline(offline=offline).run(topic, max_sub_questions=max_sub_questions)
    return (
        f"sub_questions={len(result['plan']['sub_questions'])} "
        f"hits={len(result['hits'])} "
        f"insights={len(result['insights']['key_insights'])} "
        f"report_chars={len(result['report'])} "
        f"deck_chars={len(result['deck'])}"
    )


def step_startup(idea: str) -> str:
    from startup_cofounder.pipeline import StartupPipeline
    from startup_cofounder.synth.generate import default_data_dir, generate_all

    generate_all(default_data_dir())
    result = StartupPipeline().run(idea)
    return (
        f"competitors={len(result['competitors']['competitors'])} "
        f"tiers={len(result['business_model']['pricing_tiers'])} "
        f"forecast_years={len(result['financials']['forecast'])} "
        f"risks={len(result['risks']['risks'])} "
        f"pitch_chars={len(result['pitch'])}"
    )


def step_server(alert: str) -> str:
    """In-process FastAPI check: /health + /incident/run via TestClient.

    /incident/run is the cheapest pipeline; we skip /research and /startup here to
    avoid running each pipeline twice. Use the dedicated steps above for those.
    """
    from fastapi.testclient import TestClient
    from server.main import app

    client = TestClient(app)
    r = client.get("/health")
    assert r.status_code == 200, f"/health -> {r.status_code}"
    assert r.json() == {"status": "ok"}

    from incident_commander.synth.generate import default_data_dir, generate_all

    generate_all(default_data_dir())
    r = client.post("/incident/run", json={"alert": alert})
    assert r.status_code == 200, f"/incident/run -> {r.status_code} body={r.text[:200]}"
    body = r.json()
    return f"health=ok incident_run keys={sorted(body)}"


# ---------- runner ----------


def _time(fn: Callable[[], str]) -> tuple[bool, float, str]:
    start = time.perf_counter()
    try:
        out = fn()
        return True, time.perf_counter() - start, out
    except Exception as e:
        elapsed = time.perf_counter() - start
        log.error("%s: %s", type(e).__name__, e)
        log.debug(traceback.format_exc())
        return False, elapsed, f"{type(e).__name__}: {e}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--only",
        nargs="+",
        choices=["incident", "research", "startup", "server"],
        help="Run only the selected steps",
    )
    parser.add_argument("--alert", default="Payment Service Latency Increased by 400%")
    parser.add_argument("--topic", default="Future of Agentic AI")
    parser.add_argument("--idea", default="AI Tutor Platform for College Students")
    parser.add_argument(
        "--research-online",
        action="store_true",
        help="Use Google Search grounding for research_team (default: offline corpus)",
    )
    parser.add_argument("--max-sub-questions", type=int, default=3)
    parser.add_argument("--skip-server", action="store_true")
    args = parser.parse_args(argv)

    steps: list[tuple[str, Callable[[], str]]] = [
        ("incident", lambda: step_incident(args.alert)),
        (
            "research",
            lambda: step_research(args.topic, not args.research_online, args.max_sub_questions),
        ),
        ("startup", lambda: step_startup(args.idea)),
    ]
    if not args.skip_server:
        steps.append(("server", lambda: step_server(args.alert)))

    selected = set(args.only) if args.only else {name for name, _ in steps}

    results: list[tuple[str, bool, float, str]] = []
    for name, fn in steps:
        if name not in selected:
            continue
        log.info("=== %s ===", name)
        ok, elapsed, info = _time(fn)
        marker = "PASS" if ok else "FAIL"
        log.info("%s %s in %.2fs | %s", marker, name, elapsed, info[:300])
        results.append((name, ok, elapsed, info))

    print("\n=== Summary ===")
    for name, ok, elapsed, info in results:
        marker = "PASS" if ok else "FAIL"
        line = f"[{marker}] {name:9s} {elapsed:7.2f}s"
        if not ok:
            line += f"  -> {info}"
        print(line)

    failed = sum(1 for _, ok, *_ in results if not ok)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
