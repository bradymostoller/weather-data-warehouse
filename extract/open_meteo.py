import logging
import random
import time
from datetime import date

import requests

from extract.config import City

log = logging.getLogger(__name__)

DATASETS = {
    "weather": {
        "url": "https://api.open-meteo.com/v1/forecast",
        "hourly": [
            "temperature_2m",
            "relative_humidity_2m",
            "apparent_temperature",
            "precipitation",
            "wind_speed_10m",
            "weather_code",
        ],
    },
    "air_quality": {
        "url": "https://air-quality-api.open-meteo.com/v1/air-quality",
        "hourly": ["pm2_5", "pm10", "ozone", "us_aqi"],
    },
}

RETRYABLE_STATUS = {429, 500, 502, 503, 504}


def build_params(dataset: str, city: City, day: date) -> dict:
    return {
        "latitude": city.latitude,
        "longitude": city.longitude,
        "hourly": ",".join(DATASETS[dataset]["hourly"]),
        "start_date": day.isoformat(),
        "end_date": day.isoformat(),
        "timezone": "UTC",
    }


def fetch_day(
    dataset: str,
    city: City,
    day: date,
    session=None,
    max_attempts: int = 5,
    base_delay: float = 1.0,
) -> tuple[dict, dict]:
    """Fetch one UTC day of hourly data. Returns (request params, response JSON)."""
    session = session or requests.Session()
    url = DATASETS[dataset]["url"]
    params = build_params(dataset, city, day)
    error = None

    for attempt in range(1, max_attempts + 1):
        try:
            resp = session.get(url, params=params, timeout=30)
        except (requests.ConnectionError, requests.Timeout) as e:
            error = e
        else:
            if resp.status_code == 200:
                return params, resp.json()
            if resp.status_code not in RETRYABLE_STATUS:
                resp.raise_for_status()
            error = f"HTTP {resp.status_code}"

        if attempt < max_attempts:
            delay = base_delay * 2 ** (attempt - 1) + random.uniform(0, 0.5)
            log.warning(
                "%s %s %s attempt %d failed (%s); retrying in %.1fs",
                dataset,
                city.name,
                day,
                attempt,
                error,
                delay,
            )
            time.sleep(delay)

    raise RuntimeError(
        f"{dataset} {city.name} {day}: gave up after {max_attempts} attempts ({error})"
    )
