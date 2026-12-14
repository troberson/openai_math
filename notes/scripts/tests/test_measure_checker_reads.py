"""The witness tests for `measure_checker_reads.py`'s exit-state tracking and dependency scan.

The crash-as-keyable hole, measured 2026-12-13: a child that dies at a `require_record` SystemExit
records only the `key_for` expansion -- every tracked `notes/` file, all key-basis reads, zero
events -- and `price()` called that surface keyable. The quiet-tree record's
`verify_script_ownership.py` entry (keyable=True, 2369 L1) was exactly that artifact: the child
never ran the checker, and the more it crashed the more keyable its partial surface looked. These
pin the fix from both ends: the CHILD script reports the target's exit state instead of swallowing
it, and `price()` refuses keyable for any state that is not `clean`, whatever the surface looks
like.

One test pins the dependency precondition's own scan: it reads whole files, so a docstring
example of a `require_record` call matches too, and a producer that is not a registered script
must be skipped before keying.

Run:
  python3 notes/scripts/run_tests.py notes/scripts/tests/test_measure_checker_reads.py -q
"""
# pylint: disable=wrong-import-position
import subprocess
import sys

import measure_checker_reads as M


def _run_child(source: str, tmp_path) -> str:
    """Write `source` as a synthetic target, run CHILD over it, return the child's stdout."""
    target = tmp_path / "rz_witness_target.py"
    target.write_text(source, encoding="utf-8")
    proc = subprocess.run(
        [sys.executable, "-c", M.CHILD, str(M.SCRIPTS), str(target)],
        capture_output=True, text=True, check=False)
    assert proc.returncode == 0, f"the child itself died: {proc.stderr[-400:]}"
    return proc.stdout


def test_a_clean_target_reports_clean(tmp_path):
    """A target that exits zero is the state price() accepts as keyable."""
    out = _run_child("import sys\nsys.exit(0)\n", tmp_path)
    assert "EXIT clean" in out


def test_a_returning_target_reports_clean(tmp_path):
    """A target with no sys.exit at all returns from runpy -- also clean."""
    out = _run_child("x = 1\n", tmp_path)
    assert "EXIT clean" in out


def test_a_string_exit_is_reported_not_swallowed(tmp_path):
    """The require_record shape: SystemExit with a message is a failure, not a clean exit."""
    out = _run_child("import sys\nsys.exit('record not landed: boom')\n", tmp_path)
    assert "EXIT exit-str:" in out
    assert "EXIT clean" not in out


def test_an_int_exit_is_reported_not_swallowed(tmp_path):
    """A checker that found problems exits 1 -- ran to completion, but not clean."""
    out = _run_child("import sys\nsys.exit(1)\n", tmp_path)
    assert "EXIT exit:1" in out


def test_a_crash_is_reported_not_swallowed(tmp_path):
    """An uncaught exception names its type -- the surface stops where the child died."""
    out = _run_child("raise ValueError('mid-run')\n", tmp_path)
    assert "EXIT error:ValueError" in out


def _price_with_exit(exit_state: str) -> bool:
    """price() a real keyable checker's minimal surface under `exit_state`.

    `verify_tsv_quoting.py` is in the committed record's keyable set, so on a clean exit its
    surface prices keyable; the same surface under a non-clean exit is the hole, pinned. The
    producer-key map is empty on purpose: the test carries no `.qwen/` reads, so derivability is
    not what is being exercised, and an empty map keeps the test to source-level reads.
    """
    name = "verify_tsv_quoting.py"
    t = M.tracked()
    opens = {p: {"r"} for p in ("notes/README.md", "notes/scripts/README.md")}
    row = M.price(name, "", (), t, opens, [], {}, exit_state)
    return row["keyable"]


def test_a_keyable_surface_with_a_clean_exit_is_keyable():
    assert _price_with_exit("clean") is True


def test_a_keyable_surface_with_a_non_clean_exit_is_not_keyable():
    """The hole, pinned: the same surface under a non-clean exit prices unkeyable."""
    assert _price_with_exit("error:ValueError") is False
    assert _price_with_exit("exit:1") is False
    assert _price_with_exit("exit-str:record not landed") is False
    assert _price_with_exit("no-exit-line") is False


def test_land_dependencies_skips_a_producer_that_is_not_registered(monkeypatch):
    """The docstring false positive the end-to-end run caught, pinned.

    The dependency scan reads whole files, so an example of the `require_record` call inside a
    docstring or a comment matches too -- `measure_checker_reads.py`'s own module docstring is
    one. An unregistered producer must be skipped before keying: the real `key_for` raises
    KeyError on it, and the except-SystemExit that used to guard the keying never caught it
    (key_for has never raised SystemExit). Both collaborators are stubbed, so the test exercises
    the scan and the filter, not the record store: every producer that reaches keying must be a
    registered script, the docstring example must not, and a registered producer whose record is
    missing under the stub key must be run.
    """
    keyed = []

    def fake_key_for(name, *_):
        keyed.append(name)
        return "rz-stub-key"

    def fake_run(cmd, **_):
        return subprocess.CompletedProcess(cmd, 0)

    monkeypatch.setattr(M.PR, "key_for", fake_key_for)
    monkeypatch.setattr(M.subprocess, "run", fake_run)
    landed = M.land_dependencies()

    assert "X" not in keyed, "the docstring example must not reach key_for"
    assert keyed, "the real call sites must still be found and keyed"
    assert all(name in M.PR.L1 for name in keyed)
    ran_line = [line for line in landed if "measure_check_calls.py" in line]
    assert ran_line, "the registered producer's missing record must be landed"
