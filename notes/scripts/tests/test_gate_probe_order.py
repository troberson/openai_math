"""The self-tests for `gate.py`'s probe-ordering invariant.

`measure_check_calls.py`'s cache key hashes the whole working-tree `notes/` tree
(`L1 = ("notes/",)`), so **any** row that writes tracked bytes under `notes/` moves that key. The
post-probe row lands the `check()` record that `test_script_ownership.py` and `verify_page_sync.py`
read, and those consumers compute the key at read time. If a tracked writer runs *after* the
post-probe lands but *before* the consumers read, the key moves out from under them and they die
with a bare `FileNotFoundError` — measured 2026-12-06 on a stale tree, and reproduced 2026-12-12 by
appending `MUTANT` to move the key.

The rule these pin: **every gate row that writes tracked bytes under `notes/` must be a transitive
dependency of the post-probe row**, so it finishes before the post-probe starts and the tree stays
stable from the post-probe's landing through the consumers' reads. The two writers that were not
forced: `measure_checker_reads.py` (needs only `pages`, so it runs concurrently with the post-probe
and writes `notes/development/probe/`) and `build_proofs.py` (a root, writes `notes/gen/proofs/`).

Run:
  python3 notes/scripts/run_tests.py notes/scripts/tests/test_gate_probe_order.py -q
"""
# pylint: disable=wrong-import-position
from catlib.promote import ARTIFACTS, NON_CACHED


def _tracked_writer(script: str) -> bool:
    """True when `script` writes tracked bytes under `notes/`.

    A writer produces tracked bytes when it carries a non-empty `ARTIFACTS` entry — a record
    producer like `measure_check_calls.py` carries `()`, its bytes landing in the untracked keyed
    store — or when it is named in `NON_CACHED`, which is how `measure_checker_reads.py` writes
    tracked probe records without being cache-keyed.
    """
    return bool(ARTIFACTS.get(script)) or script in NON_CACHED


def _post_probe(rows) -> int:
    """The index of the `measure_check_calls.py` row that writes `check_calls` (the post-probe)."""
    hits = [i for i, (spec, _needs, writes) in enumerate(rows)
            if spec.split()[0] == "measure_check_calls.py" and "check_calls" in writes]
    assert len(hits) == 1, f"expected exactly one post-probe row, found {len(hits)}"
    return hits[0]


def _ancestors(rows, post: int) -> set[int]:
    """Row indices that transitively write what the post-probe needs; all finish before it does."""
    writers_by_tag: dict[str, set[int]] = {}
    for i, (_spec, _needs, writes) in enumerate(rows):
        for w in writes:
            writers_by_tag.setdefault(w, set()).add(i)
    seen: set[int] = set()
    frontier = list(rows[post][1])
    while frontier:
        tag = frontier.pop()
        for i in writers_by_tag.get(tag, ()):
            if i not in seen:
                seen.add(i)
                frontier.extend(rows[i][1])
    return seen


def test_every_tracked_writer_precedes_the_post_probe(load):
    """No tracked-byte writer may move the post-probe's key out from under its consumers."""
    gate = load("gate")
    rows = gate.ROWS
    ancestors = _ancestors(rows, _post_probe(rows))
    movers = [spec for i, (spec, _needs, writes) in enumerate(rows)
              if writes and _tracked_writer(spec.split()[0]) and i not in ancestors]
    assert not movers, (
        "tracked-byte writers that can run after the post-probe lands, moving its key out from "
        f"under the consumers: {movers}")


def test_the_post_probe_is_found_and_is_not_its_own_mover(load):
    """The invariant is only meaningful if the post-probe resolves to one non-writer row."""
    gate = load("gate")
    rows = gate.ROWS
    post = _post_probe(rows)
    spec, _needs, writes = rows[post]
    assert spec.split()[0] == "measure_check_calls.py"
    assert "check_calls" in writes
    assert not _tracked_writer(spec.split()[0]), (
        "the post-probe must write no tracked bytes, or it would move its own key")
