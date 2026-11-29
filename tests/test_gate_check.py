import httpx

from scripts import gate_check
from scripts.gate_check import Client, time_dimension, version_summary

HEADER = "KEY,TIME_PERIOD,OBS_VALUE,ACTION,VALID_FROM\n"


def test_finds_a_period_with_two_values():
    summary = version_summary(
        HEADER + "A,2026-01,1.5,Replace,2026-02-01\nA,2026-01,1.6,Replace,2026-03-01\n"
    )
    assert summary["revised_periods"] == 1
    assert summary["revised_series"] == ["A"]


def test_same_number_written_twice_is_not_a_revision():
    summary = version_summary(
        HEADER
        + "A,2026-01,1.5,Replace,2026-02-01\n"
        + "A,2026-01,1.50,Replace,2026-03-01\n"
        + "A,2026-01,,Delete,2026-04-01\n"
        + "B,2026-01,9.9,Replace,2026-02-01\n"
    )
    assert summary["revised_periods"] == 0
    assert summary["delete_rows"] == 1


def test_time_dimension_from_role_or_cso_id():
    assert time_dimension({"role": {"time": ["TIME"]}, "id": ["TIME"]}) == "TIME"
    assert time_dimension({"id": ["STATISTIC", "TLIST(M1)"]}) == "TLIST(M1)"
    assert time_dimension({"id": ["STATISTIC"]}) is None


def test_client_waits_between_requests_and_marks_blocks(tmp_path, monkeypatch):
    monkeypatch.setattr(gate_check, "OUT", tmp_path)
    transport = httpx.MockTransport(lambda r: httpx.Response(int(r.url.path[1:])))
    client = Client(min_gap=0.05, transport=transport)
    client.get("https://example.test/200", "a")
    client.get("https://example.test/404", "b")
    assert not client.failed
    client.get("https://example.test/403", "c")
    assert client.failed
    assert [r["status"] for r in client.log] == [200, 404, 403]
