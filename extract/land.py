import json
import os
from datetime import date, datetime, timezone
from pathlib import Path

from extract.config import BRONZE_DIR, City

def bronze_path(dataset: str, city: City, day: date, root: Path = BRONZE_DIR) -> Path:
    slug = city.name.lower().replace(" ", "_")
    return root / dataset / f"dt={day.isoformat()}" / f"{slug}.json"

def land(dataset: str, city: City, day: date, params: dict, response: dict,
         root: Path = BRONZE_DIR) -> Path:
        """Write the raw response plus metadata to its bronze path, replacing any earlier copy."""
        path = bronze_path(dataset, city, day, root)
        path.parent.mkdir(parents=True, exist_ok=True)
        record = {
            "_dataset": dataset,
            "_city": city.name,
            "_data_date": day.isoformat(),
            "_ingested_at": datetime.now(timezone.utc).isoformat(),
            "_request_params": params,
            "response": response,             
        }

        tmp = path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(record))
        os.replace(tmp, path)
        return path