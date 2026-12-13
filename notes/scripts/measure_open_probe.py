#!/usr/bin/env python3
r"""The open-event probe: every open() a script performs, with its mode, recorded to a tracked file.

Usage:
  python3 notes/scripts/measure_open_probe.py --record <name> <target.py> [args...]   # writes notes/development/probe/<name>.txt
  python3 notes/scripts/measure_open_probe.py <target.py> [args...]                   # stdout only

A multi-target record is built by redirecting stdout and appending, which is how the tracked
`notes/development/probe/2026-10-10_writers.txt` and `_checkers.txt` were made. The gate does not run
this script: its record carries a wall time per target, so a run-1/run-2 byte diff of a record is a
timing artifact, not a proof.

Rule: `sys.addaudithook` on the `open` event records the path and the mode string per path, parent
process only. A path is a write only if a recorded mode contains `w`, `a` or `x`. The AST census maps
a name to a call context and does **not** track branches, so a `write_text` that lives only in a
`--mutant` path is reported as a write in every mode — the probe's mode strings are the authority.

The records are what `notes/development/fleet-design.md`'s purity table and amplification table are
measured from, and `verify_fleet_design.py` parses them. The probe's own record write is dropped from
the printed lists: `notes/development/probe/` is the record's destination, not one of the target's
opens.

**Attribution.** A record also carries three attribution sections. The two origin sections say
*which module* caused each `notes/` read: the innermost frame under `notes/scripts/` outside `catlib`,
as `<file>:<line>:<function>`, marked `*` when it is the target's own. They exist because a bare count
cannot tell the target's consumption from a read some imported module performed: a writer that
imports a neighbour with a module-level `KEY = key_for(...)` inherits that neighbour's whole surface
into its own process, and `prune_stale()` re-reads every registered writer's and checker's surface on
every call. Measured on `build_index.py`, 59,245 of its 60,331 `notes/` opens trace to
`measure_names` and `measure_topics` — 98.2% — and 1,086 are its own. Skipping `catlib` is what makes
this work: the machinery is in the library, so the frame that lands is always a *caller*. The third
section, `target-own notes/ paths`, is the per-path form of the `*` rows: every `notes/` path the
target's own frames caused, in the same row shape as the `notes/ paths` section. It is what
`verify_cache_promotion.py` compares a narrowed registry against — the inherited surface of an
imported module's key computation is not the target's consumption.

The three sections come last in the record, on purpose. `verify_fleet_design.probe_blocks()` absorbs
every line between `notes/ paths` and `write-mode paths outside` as more notes/ rows, and
`verify_cache_promotion.probe_reads()` keys its section on a `[probe2] <x> paths` header — a section
placed before either marker would be read as data. The origin sections' rows start with the label
rather than a count, so neither parser's `^\s+(\d+)` row pattern can match them; the target-own
section's rows do use the notes/ row shape, but its header carries two words before `paths`, which
the generic `[probe2] <x> paths` key never matches, so a reader that does not know the section sees
an unknown header and skips its rows.
"""
from __future__ import annotations

import collections
import contextlib
import io
import os
import runpy
import sys
import time
from pathlib import Path
from types import FrameType

from catlib.atomic import write_atomic
from catlib.paths import ROOT

PROBE_DIR = ROOT / "notes" / "development" / "probe"

SCRIPTS_DIR = str(ROOT / "notes" / "scripts")
CATLIB_DIR = SCRIPTS_DIR + os.sep + "catlib" + os.sep
SELF_FILE = str(Path(__file__).resolve())

_abs_cache: dict[str, str] = {}


def _abs(fname: str) -> str:
    """`co_filename` made absolute.

    Imported modules carry absolute filenames, but a target run through `runpy.run_path` carries
    whatever path string was passed, so a relative invocation would put the target's own frames
    outside `SCRIPTS_DIR` and every one of its reads would report as `outside-notes-scripts`. The
    cache keeps this off the per-open path: there are a few dozen distinct filenames and tens of
    thousands of opens.
    """
    out = _abs_cache.get(fname)
    if out is None:
        out = os.path.abspath(fname)
        _abs_cache[fname] = out
    return out

READ_MODES = {"r", "rb", "r+", "rb+"}
WRITE_MODES = {"w", "wb", "a", "ab", "x", "xb", "w+", "wb+", "a+", "ab+", "x+", "xb+"}

TOP_PREFIXES = ("preprints/", "lean/", "notes/", "reasoning_traces/", ".git/")
BUCKET_PREFIXES = ("preprints/", "lean/OAI/", "lean/ComparatorChallenges/", "lean/docs/",
                   "notes/gen/index/", "notes/gen/summaries/", "notes/scripts/", "notes/templates/",
                   "notes/", "reasoning_traces/", ".git/", "upstream_history/")

opens: collections.Counter = collections.Counter()
modes: dict[str, set[str]] = collections.defaultdict(set)

# Attribution, scoped to the `notes/` bucket: that is the bucket `verify_cache_promotion.py`'s L1
# pass compares against the registry, and the bucket the inherited-surface problem lives in. The
# corpus walk under `preprints/` and `lean/` is tens of thousands of opens whose origin is always the
# target's own scan, so attributing them would cost a stack walk per open and buy nothing.
origin_opens: collections.Counter = collections.Counter()
origin_paths: dict[str, set[str]] = collections.defaultdict(set)
dir_origin_opens: collections.Counter = collections.Counter()
dir_origin_paths: dict[tuple[str, str], set[str]] = collections.defaultdict(set)

target_label = ""


def origin() -> str:
    """The frame that caused this open: the innermost one under `notes/scripts/` outside `catlib`.

    Cache machinery lives in `catlib`, so skipping it lands on the module that *called* it. That is
    what makes an inherited surface visible: a module-level `KEY = key_for(...)` in an imported
    module reports that module's `<module>` frame, not the target's, so a reader of this record can
    tell the target's own consumption from a read another module's key computation performed.
    """
    # `_getframe` is the only way to reach the caller from an audit hook, and the walk ends at
    # `None`, so the variable is optional from its first assignment rather than from the rebind.
    frame: FrameType | None = sys._getframe(1)  # pylint: disable=protected-access
    while frame is not None:
        fname = _abs(frame.f_code.co_filename)
        # This module's own frames are the measuring instrument, not a candidate origin: without the
        # skip every read is attributed to `note_origin`, which is true and useless.
        if fname != SELF_FILE and not fname.startswith(CATLIB_DIR) \
                and fname.startswith(SCRIPTS_DIR):
            rel_name = fname[len(SCRIPTS_DIR) + 1:]
            return f"{rel_name}:{frame.f_lineno}:{frame.f_code.co_name}"
        frame = frame.f_back
    return "outside-notes-scripts"


def note_origin(rpath: str) -> None:
    label = origin()
    origin_opens[label] += 1
    origin_paths[label].add(rpath)
    parent = rpath.rsplit("/", 1)[0]
    dir_origin_opens[(label, parent)] += 1
    dir_origin_paths[(label, parent)].add(rpath)


def hook(event: str, args: tuple) -> None:
    if event != "open":
        return
    path = str(args[0])
    opens[path] += 1
    mode = args[1] if len(args) > 1 else None
    if isinstance(mode, str):
        modes[path].add(mode)
    rpath = rel(path)
    if rpath.startswith("notes/") and not rpath.startswith(("notes/scripts/",
                                                            "notes/development/probe/")):
        note_origin(rpath)


def rel(path: str) -> str:
    p = Path(path)
    if p.is_absolute():
        try:
            return str(p.relative_to(ROOT))
        except ValueError:
            return str(p)
    return path


def bucket(path: str) -> str:
    r = rel(path)
    if not r.startswith(TOP_PREFIXES):
        return "abs/other" if r.startswith("/") else "other"
    for pref in BUCKET_PREFIXES:
        if r.startswith(pref):
            return pref
    return "top-level"


def io_counters() -> dict[str, int]:
    out: dict[str, int] = {}
    for line in Path("/proc/self/io").read_text(encoding="utf-8").splitlines():
        key, _, val = line.partition(":")
        out[key.strip()] = int(val.strip())
    return out


def block(target: str, args: list[str], wall: float, before: dict[str, int],
         after: dict[str, int]) -> list[str]:
    repeats = {p: c for p, c in opens.items() if c > 1}
    out = [f"[probe2] target {target} {' '.join(args)}",
           (f"[probe2] wall {wall:.2f}  opens {sum(opens.values())}  distinct {len(opens)}  "
           f"repeats {sum(c - 1 for c in repeats.values())}"),
           (f"[probe2] rchar MB {(after.get('rchar', 0) - before.get('rchar', 0)) / 1e6:.1f}  "
           f"read_bytes MB {(after.get('read_bytes', 0) - before.get('read_bytes', 0)) / 1e6:.1f}"),
           "[probe2] buckets:"]
    for b, c in collections.Counter(bucket(p) for p in opens.elements()).most_common():
        out.append(f"          {b:26} {c}")
    out.append("[probe2] notes/ paths (count  modes  path):")
    for p in sorted(opens):
        r = rel(p)
        if r.startswith("notes/") and not r.startswith("notes/scripts/") \
                and not r.startswith("notes/development/probe/"):
            shown = ",".join(sorted(modes.get(p, set())) or ["?"])
            out.append(f"          {opens[p]:5}  {shown:8} {r}")
    out.append("[probe2] write-mode paths outside notes/:")
    for p in sorted(opens):
        ms = modes.get(p, set())
        if ms and not ms <= READ_MODES:
            r = rel(p)
            if not r.startswith("notes/"):
                out.append(f"          {opens[p]:5}  {','.join(sorted(ms))} {r}")
    # These sections come last on purpose. `verify_fleet_design.probe_blocks()` absorbs every
    # line between `notes/ paths` and `write-mode paths outside` into the notes/ block, and
    # `verify_cache_promotion.probe_reads()` keys its section on a `[probe2] <x> paths` header, so a
    # section placed before either marker would be read as more notes/ rows. The origin sections'
    # rows start with the label rather than a count, so neither parser's `^\s+(\d+)` row pattern can
    # match them; the target-own section's rows do use the notes/ row shape, but its header carries
    # two words before `paths`, which the generic section key never matches.
    out.append("[probe2] read origin of notes/ reads (origin  opens  distinct  paths):")
    for label, n in origin_opens.most_common():
        mark = "*" if target_label and label.startswith(target_label) else " "
        out.append(f"          {mark} {label}  {n}  {len(origin_paths[label])}")
    out.append("[probe2] read origin by directory (origin  opens  distinct  directory):")
    for (label, parent), n in dir_origin_opens.most_common():
        mark = "*" if target_label and label.startswith(target_label) else " "
        out.append(f"          {mark} {label}  {n}  {len(dir_origin_paths[(label, parent)])}"
                   f"  {parent}")
    # The per-path form of the `*` origin rows: the paths themselves, which is what
    # `verify_cache_promotion.py`'s L1 pass compares a narrowed registry against. Emitted only when
    # the target is a script under `notes/scripts/` — without a `target_label` no read can be
    # attributed, and an empty section would read as "the target reads nothing" instead of "the
    # record carries no attribution".
    if target_label:
        own: set[str] = set()
        for label, paths in origin_paths.items():
            if label.startswith(target_label):
                own |= paths
        out.append("[probe2] target-own notes/ paths (count  modes  path):")
        for p in sorted(opens):
            r = rel(p)
            if r in own:
                shown = ",".join(sorted(modes.get(p, set()) or ["?"]))
                out.append(f"          {opens[p]:5}  {shown:8} {r}")
    return out


def main() -> int:
    global target_label
    argv = sys.argv[1:]
    record = None
    check_only = "--check-only" in argv
    argv = [a for a in argv if a != "--check-only"]
    if argv and argv[0] == "--record":
        record = argv[1]
        argv = argv[2:]
    if not argv:
        print("usage: measure_open_probe.py [--record notes/development/probe/<file>.txt] <target.py> "
              "[args...]")
        return 2
    target, rest = argv[0], argv[1:]
    resolved = str(Path(target).resolve())
    if resolved.startswith(SCRIPTS_DIR + os.sep):
        target_label = resolved[len(SCRIPTS_DIR) + 1:] + ":"
    sys.addaudithook(hook)
    before = io_counters()
    t0 = time.monotonic()
    sys.path.insert(0, str(Path(target).resolve().parent))
    sys.argv = [target, *rest]
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            runpy.run_path(target, run_name="__main__")
    except SystemExit as exc:
        buf.write(f"[probe] target exit code: {exc.code}\n")
    wall = time.monotonic() - t0
    after = io_counters()
    lines = block(target, rest, wall, before, after)
    text = buf.getvalue() + "\n".join(lines) + "\n"
    print(text, end="")
    if record is not None and not check_only:
        write_atomic(PROBE_DIR / f"{record}.txt", text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
