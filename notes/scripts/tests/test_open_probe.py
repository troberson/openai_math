"""The probe's attribution sections: that they attribute, and that they are invisible to the parsers.

Three things are under test, and the third is the one that matters most.

1. **Attribution works end to end.** A target with one read of its own and one read performed by an
   imported module at import time must produce two origins, one marked `*` and one not. Without the
   fix the record cannot tell those apart, which is the whole reason the sections exist.
2. **The self-frame skip holds.** The first version of `origin()` walked from `sys._getframe(1)`
   inside a helper in the probe's own module, so every read in the fleet was attributed to
   `measure_open_probe.py:<line>:note_origin` — true, and useless. The mutant removes the skip.
3. **The new sections are invisible to the two readers of a record.** `verify_fleet_design.
   probe_blocks()` absorbs every line between `notes/ paths` and `write-mode paths outside` as more
   notes/ rows, and `verify_cache_promotion.probe_reads()` keys its section on a `[probe2] <x> paths`
   header. A section placed before either marker, or a row starting with a count, would be read as
   data and would silently change what those two checkers measure.
"""
from __future__ import annotations

# `conftest.py` in this directory puts the script tree on sys.path before collection, so the module
# under test imports at the top like every other test here — no insert, no E402 exemption.
import re
import subprocess
import sys
from pathlib import Path

import measure_open_probe as MPR
import pytest

SCRIPTS = Path(__file__).resolve().parents[1]
ROOT = SCRIPTS.parent.parent

TARGET = SCRIPTS / "tests" / "probes" / "_origin_target.py"

ORIGIN_HEADER = "[probe2] read origin of notes/ reads (origin  opens  distinct  paths):"
DIR_HEADER = "[probe2] read origin by directory (origin  opens  distinct  directory):"


def run_probe() -> list[str]:
    """The probe's stdout for the fixture target. Writes nothing: no `--record`.

    The target is passed **relative**, the way the gate and a manual run pass it. `runpy.run_path`
    stamps that string into the target's `co_filename`, so an absolute path here would hide the
    normalization the probe needs and the relative-path mutant would pass.
    """
    rel_target = TARGET.relative_to(ROOT)
    proc = subprocess.run([sys.executable, str(SCRIPTS / "measure_open_probe.py"), str(rel_target)],
                          capture_output=True, text=True, cwd=str(ROOT), check=False)
    assert proc.returncode == 0, proc.stderr[-2000:]
    return proc.stdout.splitlines()


def origin_rows(lines: list[str]) -> list[tuple[bool, str, int, int]]:
    """The rows of the origin section, taken from the **last** occurrence of its header.

    Reading the first would make a misplaced section corrupt every other test's parse, so a fault in
    placement would report as a fault in attribution. Taking the last keeps each test on its own
    invariant: the placement fault is owned by the ordering test alone.
    """
    a = len(lines) - 1 - lines[::-1].index(ORIGIN_HEADER)
    b = next(i for i in range(a + 1, len(lines)) if lines[i] == DIR_HEADER)
    out = []
    for line in lines[a + 1:b]:
        m = re.match(r"\s+(\*| )\s(\S+)\s+(\d+)\s+(\d+)$", line)
        assert m, f"origin row did not parse: {line!r}"
        out.append((m.group(1) == "*", m.group(2), int(m.group(3)), int(m.group(4))))
    return out


def test_the_target_own_read_is_marked_and_the_imported_read_is_not():
    rows = origin_rows(run_probe())
    own = [r for r in rows if r[0]]
    other = [r for r in rows if not r[0]]

    assert own, f"the target's own read was not marked: {rows}"
    assert all(r[1].startswith("tests/probes/_origin_target.py:") for r in own), \
        f"an unmarked target frame was marked: {[r[1] for r in own]}"

    inherited = [r for r in other if r[1].startswith("tests/probes/_origin_lib.py:")]
    assert inherited, f"the imported module's import-time read was not attributed: {rows}"
    assert all(r[1].endswith(":<module>") for r in inherited), \
        f"the import-time read was not attributed to a module frame: {[r[1] for r in inherited]}"


def test_no_read_falls_through_to_the_unattributed_bucket():
    """The `runpy` relative-path trap: a relative target put its own frames outside SCRIPTS_DIR."""
    rows = origin_rows(run_probe())
    stray = [r for r in rows if r[1] == "outside-notes-scripts"]
    assert not stray, f"{sum(r[2] for r in stray)} opens were not attributed to a frame"


def test_origin_names_the_calling_frame_and_skips_its_own():
    label = MPR.origin()
    assert label.startswith("tests/test_open_probe.py:"), label
    assert label.endswith(":test_origin_names_the_calling_frame_and_skips_its_own"), label
    assert not label.startswith("measure_open_probe.py:"), \
        "the self-frame skip regressed: origin() attributed a read to the probe itself"


@pytest.mark.parametrize("pattern", [
    r"\[probe2\] (\S+) paths",       # verify_cache_promotion.probe_reads' section header
    r"^\s+(\d+)\s+(\w+)\s+(\S+)$",   # verify_cache_promotion.probe_reads' row
    r"^\s+(\d+)\s+(\S+)\s+(notes/\S+)$",  # verify_fleet_design.probe_blocks' row
    r"^\[probe2\] notes/ paths",     # verify_fleet_design.probe_blocks' section marker
    r"^\[probe2\] target notes/scripts/(\S+)",  # both readers' target marker
])
def test_a_new_section_neither_parser_can_read_as_data(pattern):
    for header in (ORIGIN_HEADER, DIR_HEADER):
        assert not re.search(pattern, header), f"{header!r} matches {pattern!r}"
    # And the rows block() emits for a populated probe must not match either, which is why they
    # carry the label first and the counts last.
    saved = (MPR.opens, MPR.modes, MPR.origin_opens, MPR.origin_paths,
             MPR.dir_origin_opens, MPR.dir_origin_paths, MPR.target_label)
    try:
        MPR.opens.clear()
        MPR.modes.clear()
        MPR.origin_opens.clear()
        MPR.origin_paths.clear()
        MPR.dir_origin_opens.clear()
        MPR.dir_origin_paths.clear()
        MPR.target_label = "build_index.py:"
        MPR.origin_opens["build_index.py:90:<module>"] = 1078
        MPR.origin_paths["build_index.py:90:<module>"] = {"notes/README.md"}
        MPR.origin_opens["measure_names.py:82:<module>"] = 2122
        MPR.origin_paths["measure_names.py:82:<module>"] = {"notes/gen/summaries/x.md"}
        MPR.dir_origin_opens[("measure_names.py:82:<module>", "notes/gen/summaries")] = 374
        MPR.dir_origin_paths[("measure_names.py:82:<module>", "notes/gen/summaries")] = {
            "notes/gen/summaries/x.md"}
        lines = MPR.block("notes/scripts/build_index.py", [], 1.0, {}, {})
    finally:
        (MPR.opens, MPR.modes, MPR.origin_opens, MPR.origin_paths,
         MPR.dir_origin_opens, MPR.dir_origin_paths, MPR.target_label) = saved

    emitted = [ln for ln in lines if ln.strip().startswith(("*", " "))
               and ("build_index.py:" in ln or "measure_names.py:" in ln)]
    assert emitted, "block() emitted no origin rows"
    for line in emitted:
        assert not re.search(pattern, line), f"row {line!r} matches {pattern!r}"


def test_the_origin_sections_come_after_the_marker_that_closes_the_notes_block():
    """`probe_blocks()` stays in the notes/ block until `write-mode paths outside`."""
    lines = run_probe()
    notes_at = next(i for i, ln in enumerate(lines) if ln.startswith("[probe2] notes/ paths"))
    write_at = next(i for i, ln in enumerate(lines)
                    if ln.startswith("[probe2] write-mode paths outside"))
    origin_at = lines.index(ORIGIN_HEADER)
    assert origin_at > write_at > notes_at, \
        f"origin sections at {origin_at} are not after the closing marker at {write_at}"
