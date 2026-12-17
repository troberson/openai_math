#!/usr/bin/env python3
"""Write the check()-call counts for the eleven checkers whose self-tests are extracted.

The record is the product: `check_calls.json` lands under `.qwen/cache/records/<key>/`, keyed by the
script tree's git digest (the checker sources and the test files both live in that tree) plus the
canonical args. There is no tracked artifact, so this is a record producer and the census names the
record, not a page.

The harness patches `importlib.util.spec_from_file_location`, because the conftest's `load` fixture
builds each checker with exactly that call: wrapping `check` at load time is what counts the calls the
tests actually make. The checkers are loaded by bare name (`verify_findings`), so the target list is
bare names without `.py`, and the test file is the checker name with `verify_` dropped.

The counts are the population the census page's `check()` sentences quote. The baseline recorded here
is the probe's measurement of 2026-10-13; a run that disagrees prints the difference and exits
non-zero, which is the point of gating the probe: an ungated baseline drifts with nothing to catch
it. The record still lands under its key when a run disagrees — the gate driver's sweep window needs
a record at every step, and the re-lands after the renders heal a degraded one — but the non-zero
exit is what refuses it: the driver tolerates the disagreement only at the one re-land that runs
inside the window, and the record the verifications consume comes from a re-land that exited 0.

Usage: python3 notes/scripts/measure_check_calls.py [--check-only]
"""
from __future__ import annotations

import importlib.util as iu
import json
import sys

import pytest
from catlib.paths import SCRIPTS
from catlib.promote import key_for, prune_stale
from catlib.records import cached

KEY = key_for("measure_check_calls.py", tuple(sys.argv[1:]))

TARGETS = [
    "verify_findings",
    "verify_faithfulness",
    "verify_sources",
    "verify_index_design",
    "verify_fleet_design",
    "verify_verification_dirs",
    "verify_named_results",
    "verify_citations",
    "verify_t0_chains",
    "verify_dependency_drift",
    "verify_subfinding_pairs",
]

# The probe's measurement of 2026-10-13, the baseline the census page's check() sentences carry.
BASELINE = {
    "verify_findings": 9,
    # 63, not the 2026-10-13 measurement of 33: math-4jf.4 re-targeted the prose-count mutant to
    # an identifier digit no count phrase reads and added fifteen count mutants for the not-checked
    # census and the widened-literal sentences, so the row is 1 clean + 30 mutants + 1 padded +
    # 30 layout-shift + 1 floors check() calls.
    "verify_faithfulness": 63,
    "verify_sources": 15,
    "verify_index_design": 17,
    "verify_fleet_design": 23,
    # 22, not the 2026-10-13 measurement of 21: math-4jf.1 added a twentieth mutant to
    # test_verification_dirs.py (the bundle-total sentence altered), and the harness counts one
    # check() call per test, so the row is 1 clean + 1 padded + 20 mutants.
    "verify_verification_dirs": 22,
    "verify_named_results": 15,
    "verify_citations": 12,
    "verify_t0_chains": 17,
    # 13, not the 2026-10-13 measurement of 12: math-68l added an eleventh mutant to
    # test_dependency_drift.py (the drift-table anchor shifted to a neighbouring line), and the
    # harness counts one check() call per test, so the row is 1 clean + 1 padded + 11 mutants.
    "verify_dependency_drift": 13,
    "verify_subfinding_pairs": 11,
}


def count_calls(targets: list[str]) -> dict[str, int]:
    """Run one pytest row per checker, counting the calls its module's check() receives.

    A checker whose module exposes no `check` is recorded as -1, so a missing pass is a row the report
    prints, not a zero that reads like a low count. A non-zero pytest exit does not discard a count the
    wrapper already accumulated, but it does make the counts suspect: a test that fails before its
    `check()` call — the mutant tests assert the mutation moved the page before they call — leaves
    that module's count partial, and a partial count that never reached zero is what the -1 marking
    cannot see. That is why the promotion gate is baseline equality (`disagreements`) and not the
    pytest exit: a degraded run can only remove calls, so any call a failed test lost is a
    disagreement, while a failure after the `check()` call leaves the count complete and stays
    silent. The suite's pass/fail is the job of the run_tests.py gate rows.
    A -1 here means only that the module has no `check` at all (the count stays 0 when the wrapper is
    installed).
    """
    orig = iu.spec_from_file_location
    counts: dict[str, int] = {}

    def spec_from_file_location(name, location, *a, **k):
        spec = orig(name, location, *a, **k)
        if spec is None or spec.loader is None:
            return spec
        if name in targets:
            real_exec = spec.loader.exec_module

            def exec_module(mod):
                real_exec(mod)
                orig_check = getattr(mod, "check", None)
                if orig_check is None:
                    counts[name] = -1
                    return

                def wrapper(*args, **kw):
                    counts[name] += 1
                    return orig_check(*args, **kw)

                mod.check = wrapper

            spec.loader.exec_module = exec_module
            counts[name] = 0
        return spec

    # Assignment, not setattr: ruff flags a constant setattr (B010). The wrapper's signature is
    # deliberately looser than the stdlib function's, so the rebinding needs the mypy ignore —
    # the same form the conftest's monkeypatch fixture uses.
    iu.spec_from_file_location = spec_from_file_location  # type: ignore[assignment]
    try:
        for t in targets:
            counts[t] = 0
        # One session, not one per target: collection, the conftest load and every checker module
        # import were paid eleven times over. Measured 2026-12-06 over the same eleven files, 75.2 s
        # combined against 169.2 s separate, with all eleven counts equal to BASELINE. The record is
        # `json.dumps(counts)`, so identical counts are identical bytes.
        code = pytest.main(["-q", *(str(SCRIPTS / "tests" / f"test_{t.removeprefix('verify_')}.py")
                                    for t in targets)])
        # The marking is a report convenience, not the gate: -1 reads as "never measured" in the
        # report and is skipped by the ownership pass. The promotion gate is baseline equality in
        # main(), which also catches the partial counts a failed test leaves when it fails before
        # its check() call — a count the 0-to--1 rule here cannot see.
        if code != 0:
            for t in targets:
                if counts[t] == 0:
                    counts[t] = -1
    finally:
        iu.spec_from_file_location = orig
    return counts


def disagreements(counts: dict[str, int]) -> list[str]:
    """The checkers whose measured count is not the baseline — the promotion gate (math-ez4).

    A disagreement is a negative (the module never reached a `check()` call under a failed pytest
    run, so its count was never measured) or a count below baseline (a test failed before its
    `check()` call and left the count partial). Baseline equality is the completeness witness: the
    baseline is the healthy full-suite count and a degraded run can only remove calls, so every call
    a failure lost shows up here. A failure after the `check()` call leaves the count complete and
    stays silent — the suite's pass/fail belongs to the run_tests.py gate rows, not to this record's
    validity.
    """
    return [t for t in TARGETS if counts[t] != BASELINE[t]]


def report(counts: dict[str, int]) -> None:
    bad = disagreements(counts)
    print(f"record key {KEY}")
    print(f"checkers {len(TARGETS)}  rows run {len(counts)}")
    for t in TARGETS:
        note = "" if counts[t] == BASELINE[t] else f"   baseline {BASELINE[t]}"
        print(f"{t:26} check calls {counts[t]}{note}")
    print(f"total check calls {sum(v for v in counts.values() if v > 0)}")
    print(f"baseline disagreements {len(bad)} {bad}")


def main() -> int:
    def build() -> str:
        return json.dumps(count_calls(TARGETS), indent=1)

    # A warm run reads the record: the key hashes the script tree, so a run that changes nothing
    # reads the bytes the first run landed and pays no pytest rows. --check-only builds without
    # landing, so the measurement is the same and the store is untouched.
    if "--check-only" in sys.argv[1:]:
        counts = json.loads(build())
    else:
        counts = json.loads(cached(KEY, "check_calls.json", build))
        prune_stale()
    report(counts)
    # The gate (math-ez4): a disagreement exits non-zero. The record has already landed — the
    # driver's sweep window needs a record at every step and the re-lands after the renders heal a
    # degraded one — so the exit code is what refuses the record, and a warm run reads the cached
    # counts, so a degraded record exits non-zero on every read, not only on the run that built it.
    return 1 if disagreements(counts) else 0


if __name__ == "__main__":
    sys.exit(main())
