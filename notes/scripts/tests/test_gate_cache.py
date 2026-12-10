"""The self-tests for `gate.py`'s row cache.

`gate.run()` checks a per-row cache before it executes anything, and on a hit it writes the cached
report bytes and the cached exit code and returns — the row never runs. A cached **failure** is the
dangerous case: it reports a row that did not run, so the fix for that row is never observable.
Measured 2026-12-10, a stale `exit 1` for `test_summaries.py` survived the commit that fixed the
failure underneath it and was reported twice as if the fix had not worked; the row's `.line` read
`in 0.0s` while the report body it replayed carried the real run's `56.51s`.

The rule these pin: **a cached failure is not a result, it is a to-do.** The read side replays only
a cached pass, and the write side lands only a pass, so a failure can never become a permanent red.

Three tests. The first is the regression: a cached failure must be re-run. The second pins the other
direction, that a cached pass is still replayed — the cache is the point, and a rule that disabled it
entirely would pass the first test. The third pins that a failing run writes nothing, so the store
cannot accumulate reds.

Run:
  python3 notes/scripts/run_tests.py notes/scripts/tests/test_gate_cache.py -q
"""
import json


class _Done:
    """The shape `subprocess.run` returns that `gate.run` reads: a `.returncode`."""

    def __init__(self, rc):
        self.returncode = rc


class _FakeSubprocess:
    """Stands in for the `subprocess` module. `run` records the call and reports a chosen exit."""

    STDOUT = -2  # a sentinel; gate only passes it through as stderr=, which the fake ignores

    def __init__(self, rc):
        self.rc = rc
        self.calls: list[list[str]] = []

    def run(self, cmd, stdout=None, **_kwargs):
        self.calls.append(list(cmd))
        if stdout is not None:
            stdout.write(b"the row ran\n")
        return _Done(self.rc)


def _install(monkeypatch, gate, tmp_path, rc):
    """Point the gate at a temp tree and a fake subprocess; return (fake, records, reports)."""
    records = tmp_path / "records"
    records.mkdir()
    reports = tmp_path / "reports"
    reports.mkdir()
    fake = _FakeSubprocess(rc)
    monkeypatch.setattr(gate, "R", str(reports))
    monkeypatch.setattr(gate, "RECORDS_ROOT", records)
    monkeypatch.setattr(gate, "store_dir", lambda key: records / key)
    # A fixed key isolates the cache policy from how the key is computed; the key is opaque here.
    monkeypatch.setattr(gate, "row_key", lambda spec: ("f" * 32, ()))
    monkeypatch.setattr(gate, "subprocess", fake)
    return fake, records, reports


def _seed(records, payload):
    (records / ("f" * 32)).mkdir()
    (records / ("f" * 32) / "row.json").write_text(
        json.dumps(payload, ensure_ascii=False), encoding="utf-8")


def _report(reports, spec, gate):
    return (reports / f"gate_{gate.tag_of(spec)}.txt").read_text(encoding="utf-8")


def test_cached_failure_is_rerun(load, monkeypatch, tmp_path):
    """A cached non-zero exit must not be replayed — the row runs again instead."""
    gate = load("gate")
    spec = "build_catalog.py"
    fake, records, reports = _install(monkeypatch, gate, tmp_path, rc=0)
    _seed(records, {"report": "cached failure\n", "exit": 1, "surface": [], "wall": 56.7})
    gate.run(spec)
    assert fake.calls, "the gate replayed a cached failure instead of running the row"
    body = _report(reports, spec, gate)
    assert "the row ran" in body, f"the report still carries the cached bytes: {body!r}"
    assert "cached failure" not in body, "the replayed failure survived into the report"


def test_cached_pass_still_replays(load, monkeypatch, tmp_path):
    """A cached exit 0 is still a hit — disabling the cache would pass the test above."""
    gate = load("gate")
    spec = "build_catalog.py"
    fake, records, reports = _install(monkeypatch, gate, tmp_path, rc=0)
    _seed(records, {"report": "cached pass\n", "exit": 0, "surface": [], "wall": 1.0})
    gate.run(spec)
    assert not fake.calls, f"the gate re-ran a row it had a valid cached pass for: {fake.calls}"
    assert "cached pass" in _report(reports, spec, gate)


def test_a_failure_is_not_cached(load, monkeypatch, tmp_path):
    """A failing run writes no entry, so the store cannot accumulate reds to replay later."""
    gate = load("gate")
    spec = "build_catalog.py"
    fake, records, _ = _install(monkeypatch, gate, tmp_path, rc=1)
    gate.run(spec)
    assert fake.calls, "the row did not run"
    entry = records / ("f" * 32) / "row.json"
    assert not entry.exists(), f"a failing run cached an entry at {entry}"
