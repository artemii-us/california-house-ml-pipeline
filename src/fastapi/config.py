from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODELS_DIR = ROOT / "models"
LOGS_DIR = ROOT / "logs"
REPORTS_DIR = ROOT / "reports" / "LAB6"
REGISTRY_PATH = ROOT / "registry.json"
SERVICE_LOG = LOGS_DIR / "service.log"
TEST_LOG = ROOT / "service_tests.log"

FEATURES = [
    "MedInc",
    "HouseAge",
    "AveRooms",
    "AveBedrms",
    "Population",
    "AveOccup",
    "Latitude",
    "Longitude",
]
