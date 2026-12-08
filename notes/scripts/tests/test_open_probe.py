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
import collections
import contextlib
import re
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path

import measure_open_probe as MPR
import pytest
import verify_cache_promotion as VCP
import verify_fleet_design as VFD

SCRIPTS = Path(__file__).resolve().parents[1]
ROOT = SCRIPTS.parent.parent

TARGET = SCRIPTS / "tests" / "probes" / "_origin_target.py"

ORIGIN_HEADER = "[probe2] read origin of notes/ reads (origin  opens  distinct  paths):"
DIR_HEADER = "[probe2] read origin by directory (origin  opens  distinct  directory):"

ACCUMULATORS = ("opens", "modes", "origin_opens", "origin_paths",
                "dir_origin_opens", "dir_origin_paths", "target_label")


@contextlib.contextmanager
def clean_state() -> Iterator[None]:
    """Fresh accumulators for one test, restored on the way out.

    The probe records into module-level containers, so a test that populates them would otherwise
    leak into the next: the fixture target's two reads would mix with a synthetic writer's, and a
    test asserting "no row is marked" would be asserting about somebody else's state.
    """
    saved = {name: getattr(MPR, name) for name in ACCUMULATORS}
    MPR.opens = collections.Counter()
    MPR.modes = collections.defaultdict(set)
    MPR.origin_opens = collections.Counter()
    MPR.origin_paths = collections.defaultdict(set)
    MPR.dir_origin_opens = collections.Counter()
    MPR.dir_origin_paths = collections.defaultdict(set)
    MPR.target_label = ""
    try:
        yield
    finally:
        for name, value in saved.items():
            setattr(MPR, name, value)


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
    with clean_state():
        MPR.target_label = "build_index.py:"
        MPR.origin_opens["build_index.py:90:<module>"] = 1078
        MPR.origin_paths["build_index.py:90:<module>"] = {"notes/README.md"}
        MPR.origin_opens["measure_names.py:82:<module>"] = 2122
        MPR.origin_paths["measure_names.py:82:<module>"] = {"notes/gen/summaries/x.md"}
        MPR.dir_origin_opens[("measure_names.py:82:<module>", "notes/gen/summaries")] = 374
        MPR.dir_origin_paths[("measure_names.py:82:<module>", "notes/gen/summaries")] = {
            "notes/gen/summaries/x.md"}
        lines = MPR.block("notes/scripts/build_index.py", [], 1.0, {}, {})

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


# ---------------------------------------------------------------------------------------------
# Injected faults. Each one disables a guard and asserts the measurement it protects degrades, so
# a test above cannot be passing vacuously. Injection is `monkeypatch.setattr` on the guard, the
# idiom the other test files here use — never a rewrite of the tracked source.
# ---------------------------------------------------------------------------------------------


def test_the_self_frame_skip_is_what_names_the_caller(monkeypatch):
    """Disable the skip: every read attributes to the probe's own helper instead of the caller."""
    with clean_state():
        MPR.note_origin("notes/README.md")
        guarded = next(iter(MPR.origin_opens))
    assert guarded.startswith("tests/test_open_probe.py:"), guarded

    with clean_state():
        monkeypatch.setattr(MPR, "SELF_FILE", "/nonexistent-sentinel")
        MPR.note_origin("notes/README.md")
        collapsed = next(iter(MPR.origin_opens))
    assert collapsed.startswith("measure_open_probe.py:"), collapsed
    assert collapsed.endswith(":note_origin"), collapsed


def test_the_filename_normalization_is_what_survives_a_relative_target(monkeypatch):
    """Hand `origin()` a relative `co_filename`, which is what `runpy.run_path` stamps."""
    code = compile("import measure_open_probe as MPR\n"
                   "MPR.note_origin('notes/README.md')\n",
                   "notes/scripts/fake_target.py", "exec")

    with clean_state():
        exec(code, {})  # pylint: disable=exec-used
        normalized = next(iter(MPR.origin_opens))
    assert normalized.startswith("fake_target.py:"), normalized

    with clean_state():
        monkeypatch.setattr(MPR, "_abs", lambda fname: fname)
        exec(code, {})  # pylint: disable=exec-used
        raw = next(iter(MPR.origin_opens))
    assert not raw.startswith("fake_target.py:"), raw


def test_the_marker_follows_the_target_label():
    """Point the marker at another writer: the starred row must move with it."""
    def emit(label: str) -> list[str]:
        with clean_state():
            MPR.target_label = label
            MPR.origin_opens["build_index.py:90:<module>"] = 1078
            MPR.origin_paths["build_index.py:90:<module>"] = {"notes/README.md"}
            MPR.origin_opens["measure_names.py:82:<module>"] = 2122
            MPR.origin_paths["measure_names.py:82:<module>"] = {"notes/gen/summaries/x.md"}
            return MPR.block("notes/scripts/build_index.py", [], 1.0, {}, {})

    for label in ("build_index.py:", "measure_names.py:"):
        marked = [ln for ln in emit(label) if ln.strip().startswith("*")]
        assert marked, f"target {label} produced no marked row"
        assert all(label in ln for ln in marked), \
            f"rows marked for {label} name another writer: {marked}"


# ---------------------------------------------------------------------------------------------
# The same property measured through the two parsers that read a record, on synthetic records.
# ---------------------------------------------------------------------------------------------

NOTES_ROW = "            2  r   notes/README.md"
SHIPPED_ROWS = [ORIGIN_HEADER,
                "          * build_index.py:90:<module>  1078  1078",
                DIR_HEADER,
                "          * build_index.py:90:<module>  1078  1078  notes"]
COUNTS_FIRST_ROWS = [ORIGIN_HEADER, "            7  r   notes/gen/summaries/x.md", DIR_HEADER]


def record(rows: list[str], *, before_closing: bool = False) -> str:
    """A minimal record: a target, one notes/ read, the closing marker, then the origin sections."""
    head = ["[probe2] target notes/scripts/build_index.py",
            "[probe2] wall 1.0  opens 1  distinct 1  repeats 0  rchar 0.0  disk 0.0",
            "[probe2] notes/ paths (count  modes  path):",
            NOTES_ROW]
    tail = ["[probe2] write-mode paths outside notes/:", *rows]
    body = head + rows + tail if before_closing else head + tail
    return "\n".join(body) + "\n"


def blocks_of(path: Path, monkeypatch) -> dict[str, dict[str, str]]:
    """`probe_blocks()` reads the module's own record list, so the list is what gets swapped."""
    monkeypatch.setattr(VFD, "PROBE", [path])
    return VFD.probe_blocks()


def test_both_parsers_read_the_shipped_sections_as_nothing(tmp_path, monkeypatch):
    """The property the placement protects, measured through `probe_blocks` and `probe_reads`."""
    shipped = tmp_path / "shipped.txt"
    shipped.write_text(record(SHIPPED_ROWS), encoding="utf-8")
    bare = tmp_path / "bare.txt"
    bare.write_text(record([]), encoding="utf-8")

    assert blocks_of(shipped, monkeypatch) == blocks_of(bare, monkeypatch), \
        "the shipped sections changed what verify_fleet_design extracts"

    monkeypatch.setattr(VCP, "PROBES", [shipped])
    with_sections = VCP.probe_reads()
    monkeypatch.setattr(VCP, "PROBES", [bare])
    without = VCP.probe_reads()
    assert with_sections == without, "the shipped sections changed what probe_reads extracts"
    assert with_sections, "the fixture record yielded no notes/ reads, so the equality is vacuous"


def test_the_row_format_is_the_load_bearing_guard_not_the_placement(tmp_path, monkeypatch):
    """Misplace the shipped sections and both parsers still read them as nothing.

    Their rows start with the label rather than a count, so neither `^\\s+(\\d+)` row pattern can
    match them wherever they sit. Move them into the notes/ block in the *counts-first* shape the
    guard forbids and the same parser picks the row up as data — which is what makes the row shape
    the guard that matters, and the placement defence in depth rather than the only wall.
    """
    bare = tmp_path / "bare.txt"
    bare.write_text(record([]), encoding="utf-8")
    base = blocks_of(bare, monkeypatch)

    misplaced = tmp_path / "misplaced.txt"
    misplaced.write_text(record(SHIPPED_ROWS, before_closing=True), encoding="utf-8")
    assert blocks_of(misplaced, monkeypatch) == base, \
        "the shipped row shape leaked into the notes/ block when misplaced"

    corrupt = tmp_path / "corrupt.txt"
    corrupt.write_text(record(COUNTS_FIRST_ROWS, before_closing=True), encoding="utf-8")
    assert blocks_of(corrupt, monkeypatch) != base, \
        "a counts-first row inside the notes/ block was not read as data, so the guard is inert"
