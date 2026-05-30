"""
Test runner for all templates.
Runs each agent with a small prompt, reports pass/fail + timing.
Skips vision template if no sample image present.

Usage (from repo root):
    python templates/test_all.py
    python templates/test_all.py --only 03 06 08      # run subset
    python templates/test_all.py --image my_pic.png   # supply image for vision
"""

import argparse
import importlib.util
import sys
import time
import traceback
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from shared.logger import Logger  # noqa: E402

log = Logger.get("templates.test_all")


def load(filename: str):
    spec = importlib.util.spec_from_file_location(
        filename.rsplit(".", 1)[0],
        Path(__file__).parent / filename,
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_basic_text():
    m = load("01_basic_text.py")
    return m.BasicTextAgent().run("Say 'pong' once.")


def run_persona():
    m = load("02_system_instruction.py")
    return m.PersonaAgent(
        persona="You are a terse SRE. Answer in under 10 words.",
        max_output_tokens=64,
    ).run("Pod stuck in CrashLoopBackOff. One likely cause?")


def run_structured():
    m = load("03_json_structured.py")
    incident = m.StructuredExtractor().run(
        "P2: search-api 5xx spike 09:10 UTC, search + autocomplete down. Bad ES query."
    )
    return incident.model_dump_json()


def run_streaming():
    m = load("04_streaming.py")
    pieces = list(m.StreamingAgent().run("Count to 3."))
    return "".join(pieces)


def run_chat():
    m = load("05_chat_session.py")
    agent = m.ChatAgent("You are a terse Python tutor.")
    agent.send("What is a list comprehension? One sentence.")
    return agent.send("Give a one-line example.")


def run_tool_calling():
    m = load("06_function_calling.py")
    return m.ToolCallingAgent().run("Weather in Berlin?")


def run_grounded_search():
    m = load("07_grounded_search.py")
    result = m.GroundedSearchAgent().run("What year did Kubernetes 1.0 release?")
    return f"{result['answer'][:120]}... | {len(result['citations'])} citations"


def run_thinking():
    m = load("08_thinking_mode.py")
    return m.ThinkingAgent(thinking_budget=1024).run(
        "If 3 cats catch 3 mice in 3 minutes, how many cats catch 100 mice in 100 minutes?"
    )


def run_vision(image_path: str):
    if not Path(image_path).exists():
        raise FileNotFoundError(f"image not found: {image_path}")
    m = load("09_multimodal_vision.py")
    return m.VisionAgent().describe(image_path, "Describe in one sentence.")


def run_safety():
    m = load("10_safety_tuned.py")
    result = m.SafetyTunedAgent().run("Briefly: what is XSS?")
    return f"{result['text'][:120]}... | finish={result['finish_reason']}"


TESTS = {
    "01": ("basic_text", run_basic_text),
    "02": ("persona", run_persona),
    "03": ("structured", run_structured),
    "04": ("streaming", run_streaming),
    "05": ("chat", run_chat),
    "06": ("tool_calling", run_tool_calling),
    "07": ("grounded_search", run_grounded_search),
    "08": ("thinking", run_thinking),
    "09": ("vision", None),
    "10": ("safety", run_safety),
}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", nargs="+", help="Run only these template IDs (e.g. 01 03)")
    parser.add_argument("--image", default="sample.png", help="Image path for template 09")
    args = parser.parse_args()

    TESTS["09"] = ("vision", lambda: run_vision(args.image))

    selected = args.only or list(TESTS.keys())

    results = []
    for tid in selected:
        if tid not in TESTS:
            log.warning("Unknown template id: %s", tid)
            continue

        name, fn = TESTS[tid]
        log.info("=== Running %s (%s) ===", tid, name)
        start = time.perf_counter()
        try:
            output = fn()
            elapsed = time.perf_counter() - start
            preview = (output or "")[:200].replace("\n", " ")
            log.info("PASS %s in %.2fs | %s", tid, elapsed, preview)
            results.append((tid, name, "PASS", elapsed, None))
        except Exception as e:
            elapsed = time.perf_counter() - start
            log.error("FAIL %s in %.2fs | %s: %s", tid, elapsed, type(e).__name__, e)
            log.debug(traceback.format_exc())
            results.append((tid, name, "FAIL", elapsed, f"{type(e).__name__}: {e}"))

    print("\n=== Summary ===")
    for tid, name, status, elapsed, err in results:
        line = f"[{status}] {tid} {name:18s} {elapsed:6.2f}s"
        if err:
            line += f"  -> {err}"
        print(line)

    failed = sum(1 for r in results if r[2] == "FAIL")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
