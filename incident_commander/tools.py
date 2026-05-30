"""Tool functions exposed to incident_commander agents.

These read from the synthetic ``sample_data/`` files and are designed to be
passed directly to ``GenerateContentConfig(tools=[...])`` for automatic function
calling.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Optional


def _data_dir() -> Path:
    return Path(__file__).resolve().parent / "sample_data"


def read_metrics(service: Optional[str] = None, metric: Optional[str] = None) -> list[dict]:
    """Return metric samples, optionally filtered by service or metric name.

    Args:
        service: Filter to a single service (e.g. "payment-api").
        metric: Filter to a single metric name (cpu | memory | latency_ms | error_rate).
    """
    path = _data_dir() / "metrics.json"
    rows: list[dict] = json.loads(path.read_text())
    if service:
        rows = [r for r in rows if r["service"] == service]
    if metric:
        rows = [r for r in rows if r["metric"] == metric]
    return rows


def read_logs(service: Optional[str] = None, level: Optional[str] = None, limit: int = 200) -> list[str]:
    """Return log lines, optionally filtered by service and/or level.

    Args:
        service: Filter to a single service.
        level: Filter to INFO | WARN | ERROR.
        limit: Maximum number of lines to return.
    """
    path = _data_dir() / "logs.txt"
    lines = path.read_text().splitlines()
    if level:
        lines = [l for l in lines if f" {level.upper()} " in l]
    if service:
        lines = [l for l in lines if f" {service} " in l]
    return lines[-limit:]


def read_deploys(window_minutes: int = 60) -> list[dict]:
    """Return deployment events. ``window_minutes`` is informational only here."""
    path = _data_dir() / "deploys.json"
    return json.loads(path.read_text())


def read_deps() -> list[dict]:
    """Return current dependency health snapshot."""
    path = _data_dir() / "deps.json"
    return json.loads(path.read_text())
