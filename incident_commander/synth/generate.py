"""Synthetic data generator for incident_commander.

Writes 4 files into ``incident_commander/sample_data/``:
- metrics.json: 30-min window of cpu/mem/latency/error-rate samples
- logs.txt: interleaved log lines from multiple services
- deploys.json: recent deployment events
- deps.json: dependency health snapshot

The data deliberately injects an anomaly so the demo has a clear signal:
- Minute 5: ``payment-api`` deployment v1.3.2 goes out
- Minute 7: latency + error rate spike on ``payment-api``
- Minute 7: ``DatabaseTimeoutException`` cluster in logs
- Minute 7: ``postgres-primary`` latency degrades
"""

from __future__ import annotations

import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path


SERVICES = ["payment-api", "customer-service", "search-api", "inventory-api"]
DEPENDENCIES = [
    {"name": "postgres-primary", "type": "database"},
    {"name": "redis-cache", "type": "cache"},
    {"name": "kafka-broker", "type": "queue"},
    {"name": "stripe-api", "type": "external_api"},
]

ANOMALY_SERVICE = "payment-api"
ANOMALY_DEPENDENCY = "postgres-primary"
DEPLOY_VERSION = "v1.3.2"
WINDOW_MINUTES = 30
DEPLOY_MINUTE = 5
ANOMALY_MINUTE = 7


def _metric_value(service: str, metric: str, minute: int, rng: random.Random) -> float:
    base = {"cpu": 35.0, "memory": 60.0, "latency_ms": 120.0, "error_rate": 0.5}[metric]
    jitter = rng.uniform(-5, 5) if metric in ("cpu", "memory") else rng.uniform(-15, 15)
    value = base + jitter

    if service == ANOMALY_SERVICE and minute >= ANOMALY_MINUTE:
        if metric == "latency_ms":
            value = base * 4.0 + rng.uniform(-30, 30)
        elif metric == "error_rate":
            value = 12.0 + rng.uniform(-1, 2)
        elif metric == "cpu":
            value = base + 25 + rng.uniform(-3, 3)

    return round(max(0.0, value), 2)


def generate_metrics(start: datetime, rng: random.Random) -> list[dict]:
    rows: list[dict] = []
    for minute in range(WINDOW_MINUTES):
        ts = (start + timedelta(minutes=minute)).isoformat()
        for service in SERVICES:
            for metric in ("cpu", "memory", "latency_ms", "error_rate"):
                rows.append(
                    {
                        "timestamp": ts,
                        "service": service,
                        "metric": metric,
                        "value": _metric_value(service, metric, minute, rng),
                    }
                )
    return rows


def generate_logs(start: datetime, rng: random.Random) -> list[str]:
    lines: list[str] = []
    info_msgs = [
        "Request handled in {ms}ms",
        "Cache hit for key checkout:{n}",
        "Health check OK",
    ]
    for minute in range(WINDOW_MINUTES):
        ts = start + timedelta(minutes=minute)
        for service in SERVICES:
            for _ in range(rng.randint(2, 4)):
                msg = rng.choice(info_msgs).format(ms=rng.randint(40, 250), n=rng.randint(1, 999))
                lines.append(f"{ts.isoformat()} INFO {service} - {msg}")
        if minute >= ANOMALY_MINUTE:
            for _ in range(rng.randint(3, 6)):
                lines.append(
                    f"{ts.isoformat()} ERROR {ANOMALY_SERVICE} - "
                    f"DatabaseTimeoutException: query exceeded 5000ms on postgres-primary "
                    f"(checkout flow, attempt {rng.randint(1, 3)})"
                )
            lines.append(
                f"{ts.isoformat()} WARN {ANOMALY_SERVICE} - "
                f"connection-pool saturation: 50/50 in use, queue depth {rng.randint(8, 25)}"
            )
    return lines


def generate_deploys(start: datetime) -> list[dict]:
    return [
        {
            "service": ANOMALY_SERVICE,
            "version": DEPLOY_VERSION,
            "deployed_at": (start + timedelta(minutes=DEPLOY_MINUTE)).isoformat(),
            "deployed_by": "ci-bot",
            "git_sha": "9f3a1b2",
            "release_notes": "checkout query optimisation; new GROUP BY clause",
        },
        {
            "service": "search-api",
            "version": "v0.8.1",
            "deployed_at": (start - timedelta(hours=4)).isoformat(),
            "deployed_by": "alice",
            "git_sha": "1234abc",
            "release_notes": "tune relevance ranker",
        },
    ]


def generate_deps(start: datetime, rng: random.Random) -> list[dict]:
    snapshot = []
    for dep in DEPENDENCIES:
        latency = rng.uniform(2.0, 12.0)
        status = "healthy"
        if dep["name"] == ANOMALY_DEPENDENCY:
            latency = rng.uniform(180.0, 260.0)
            status = "degraded"
        snapshot.append(
            {
                "name": dep["name"],
                "type": dep["type"],
                "status": status,
                "latency_ms": round(latency, 2),
                "snapshot_at": (start + timedelta(minutes=ANOMALY_MINUTE + 1)).isoformat(),
            }
        )
    return snapshot


def generate_all(out_dir: Path, *, seed: int = 42) -> dict[str, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)
    start = datetime(2026, 5, 31, 14, 0, tzinfo=timezone.utc)

    metrics_path = out_dir / "metrics.json"
    logs_path = out_dir / "logs.txt"
    deploys_path = out_dir / "deploys.json"
    deps_path = out_dir / "deps.json"

    metrics_path.write_text(json.dumps(generate_metrics(start, rng), indent=2))
    logs_path.write_text("\n".join(generate_logs(start, rng)))
    deploys_path.write_text(json.dumps(generate_deploys(start), indent=2))
    deps_path.write_text(json.dumps(generate_deps(start, rng), indent=2))

    return {
        "metrics": metrics_path,
        "logs": logs_path,
        "deploys": deploys_path,
        "deps": deps_path,
    }


def default_data_dir() -> Path:
    return Path(__file__).resolve().parent.parent / "sample_data"


if __name__ == "__main__":
    paths = generate_all(default_data_dir())
    for name, path in paths.items():
        print(f"{name}: {path}")
