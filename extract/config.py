from dataclasses import dataclass 
from pathlib import Path 

import yaml 

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CITIES_FILE = PROJECT_ROOT / "config" / "cities.yaml"
BRONZE_DIR = PROJECT_ROOT / "data" / "bronze"

@dataclass(frozen=True) 
class City:
    name: str
    latitude: float
    longitude: float 

def load_cities(path: Path = CITIES_FILE) -> list[City]:
    data = yaml.safe_load(path.read_text())
    return [City(**c) for c in data["cities"]]