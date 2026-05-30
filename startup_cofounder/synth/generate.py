"""Synthetic market priors for startup_cofounder."""

from __future__ import annotations

import json
from pathlib import Path


PRIORS = {
    "ai_education": {
        "tam_usd": "$340B",
        "sam_usd": "$60B",
        "typical_cac_usd": 80.0,
        "typical_ltv_usd": 600.0,
        "top_competitors": ["Khan Academy", "Quizlet", "Chegg", "Coursera"],
        "notes": "Heavy seasonality around academic calendar; B2B2C via universities a strong wedge.",
    },
    "ai_fitness": {
        "tam_usd": "$110B",
        "sam_usd": "$18B",
        "typical_cac_usd": 45.0,
        "typical_ltv_usd": 220.0,
        "top_competitors": ["Whoop", "Future", "Apple Fitness+", "Freeletics"],
        "notes": "Hardware-attached models (wearables) dominate retention.",
    },
    "ai_devtools": {
        "tam_usd": "$70B",
        "sam_usd": "$25B",
        "typical_cac_usd": 350.0,
        "typical_ltv_usd": 4000.0,
        "top_competitors": ["GitHub", "JetBrains", "Cursor", "Replit"],
        "notes": "Enterprise distribution gates wins; security review cycles are 3-6 months.",
    },
    "ai_sales": {
        "tam_usd": "$95B",
        "sam_usd": "$22B",
        "typical_cac_usd": 800.0,
        "typical_ltv_usd": 9000.0,
        "top_competitors": ["Salesforce", "HubSpot", "Outreach", "Gong"],
        "notes": "Outbound automation has commodity pressure; differentiation in revenue intelligence.",
    },
}


def generate_all(out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "market_seed.json"
    path.write_text(json.dumps(PRIORS, indent=2))
    return path


def default_data_dir() -> Path:
    return Path(__file__).resolve().parent.parent / "sample_data"


def load_priors() -> dict:
    path = default_data_dir() / "market_seed.json"
    if not path.exists():
        generate_all(default_data_dir())
    return json.loads(path.read_text())


if __name__ == "__main__":
    path = generate_all(default_data_dir())
    print(f"market_seed: {path}")
