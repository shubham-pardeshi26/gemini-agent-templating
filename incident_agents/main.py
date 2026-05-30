import sys
from pathlib import Path

sys.path.insert(
    0, str(Path(__file__).resolve().parent.parent)
)

from agents.incident_manager import (
    IncidentManager
)
from shared.logger import Logger

log = Logger.get("incident.main")

log.info("Loading logs from sample_data/logs.txt")

with open(
    Path(__file__).resolve().parent / "sample_data" / "logs.txt"
) as f:

    logs = f.read()

manager = IncidentManager()

result = manager.execute(logs)

log.info("Incident pipeline complete")

print(result)
