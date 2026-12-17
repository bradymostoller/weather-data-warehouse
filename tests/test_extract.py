from datetime import date

import pytest
import requests

from extract import open_meteo
from extract.config import City
from extract.land import bronze_path, land

PHX = City("Phoenix", 33.4484, -112.0740)
DAY = date(2026, 12, 14)


class FakeResponse:
    def __init__(self, status, payload=None):
        self.status_code = status
        self._payload = payload or {}

    def json(self):
        return self._payload

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"HTTP {self.status_code}")


class FakeSession:
    def __init__(self, responses):
        self.responses = list(responses)
        self.calls = 0

    def get(self, url, params, timeout):
        self.calls += 1
        return self.responses.pop(0)


@pytest.fixture(autouse=True)
def no_sleep(monkeypatch):
    monkeypatch.setattr(open_meteo.time, "sleep", lambda seconds: None)


def test_bronze_path_is_deterministic(tmp_path):
    assert (
        bronze_path("weather", PHX, DAY, tmp_path)
        == tmp_path / "weather" / "dt=2026-12-14" / "phoenix.json"
    )


def test_retries_temporary_errors_then_succeeds():
    session = FakeSession(
        [FakeResponse(429), FakeResponse(503), FakeResponse(200, {"hourly": {}})]
    )
    _, payload = open_meteo.fetch_day("weather", PHX, DAY, session=session)
    assert session.calls == 3
    assert payload == {"hourly": {}}


def test_client_errors_are_not_retried():
    session = FakeSession([FakeResponse(400)])
    with pytest.raises(requests.HTTPError):
        open_meteo.fetch_day("weather", PHX, DAY, session=session)
    assert session.calls == 1


def test_gives_up_after_max_attempts():
    session = FakeSession([FakeResponse(500)] * 3)
    with pytest.raises(RuntimeError):
        open_meteo.fetch_day("weather", PHX, DAY, session=session, max_attempts=3)


def test_landing_twice_overwrites_instead_of_duplicating(tmp_path):
    land("weather", PHX, DAY, {}, {"hourly": {"time": [1]}}, root=tmp_path)
    land("weather", PHX, DAY, {}, {"hourly": {"time": [2]}}, root=tmp_path)
    files = list(tmp_path.rglob("*.json*"))
    assert len(files) == 1
