import sys
from pathlib import Path

sys.path.insert(
    0, str(Path(__file__).resolve().parent.parent)
)

from agents.manager import ManagerAgent
from shared.logger import Logger

log = Logger.get("research.main")

log.info("Starting research pipeline")

manager = ManagerAgent()

result = manager.execute(
    "Explain Docker and its types like what is crio, containerd, and runc. Also, explain how to use them in Kubernetes and how they are different from each other."
)

log.info("Pipeline complete")

print(result)
