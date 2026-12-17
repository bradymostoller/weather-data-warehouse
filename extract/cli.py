import argparse
import logging
from datetime import UTC, date, datetime, timedelta

import requests

from extract.config import load_cities
from extract.land import land
from extract.open_meteo import DATASETS, fetch_day

log = logging.getLogger("extract")


def daterange(start: date, end: date):
    day = start
    while day <= end:
        yield day
        day += timedelta(days=1)


def run(start: date, end: date, datasets: list[str]) -> int:
    cities = load_cities()
    session = requests.Session()
    landed, failures = 0, []

    for day in daterange(start, end):
        for dataset in datasets:
            for city in cities:
                try:
                    params, response = fetch_day(dataset, city, day, session=session)
                    path = land(dataset, city, day, params, response)
                    landed += 1
                    log.info("landed %s", path)
                except Exception as e:  # noqa: BLE001 - keep going if one extract fails
                    failures.append(f"{dataset}/{city.name}/{day}: {e}")
                    log.error("failed %s %s %s: %s", dataset, city.name, day, e)

    log.info("landed %d files, %d failures", landed, len(failures))
    if failures:
        raise SystemExit(f"{len(failures)} extract(s) failed:\n" + "\n".join(failures))
    return landed


def main():
    today = datetime.now(UTC).date()
    parser = argparse.ArgumentParser(description="Land Open-Meteo data in bronze.")
    parser.add_argument("--start", type=date.fromisoformat, default=today)
    parser.add_argument("--end", type=date.fromisoformat, default=None)
    parser.add_argument(
        "--datasets", nargs="+", choices=list(DATASETS), default=list(DATASETS)
    )
    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s"
    )
    run(args.start, args.end or args.start, args.datasets)


if __name__ == "__main__":
    main()
