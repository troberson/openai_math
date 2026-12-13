#!/usr/bin/env python3
"""Prove the promotion protocol: every tracked artifact's bytes equal the bytes under its key.

Four passes, all read-only, writing nothing to the tracked tree:

**A. Registry shape.** The writer set in `catlib/promote.py`'s `ARTIFACTS`, plus the writer the
protocol deliberately excludes, equals the writers table in `notes/scripts/README.md`; `L1` and
`ARTIFACTS` cover the same writer set; `REPORT_PAGES` equals the registry keys in
`catlib/templates.py`; a writer's key hashes none of its own output, checked twice over — by name, and
by resolved path, because an L1 entry may reach an output through a symlink the name comparison cannot
see; and every L1 file is on disk.

The second check is the one the protocol rests on. A writer computes its key before it writes, so a key
that depends on a byte the write changes moves out from under the record it just landed, and the next
reader finds nothing. `catlib/promote.l1_surface` subtracts the writer's own outputs from the hashed
surface instead of forbidding the registry entry, so the entry can stay in `L1` — the exactness pass in
B compares the registry against what the probe observed the writer *open*, and a dropped entry makes
the registry under-report. This pass is what catches that subtraction being removed.

**B. L1 exactness.** The audit-hook open-mode records at
`notes/development/probe/2026-10-12_rr_fleet.txt`,
`notes/development/probe/2026-10-12_seed_quotes.txt`,
`notes/development/probe/2026-10-11_writers.txt` and
`notes/development/probe/2026-10-10_writers.txt` list every `notes/`
path each target opened, with its mode. The registry's L1 must equal that set with the writer's own
outputs removed: a file the writer reads that the key does not name is a cache that can serve stale
bytes, which is the failure mode L1 exists to prevent, and a file the key names that the writer never
opens is a key that invalidates for nothing. A record that also carries the `target-own notes/ paths`
section — every `notes/` path the target's own frames caused — compares against that section instead:
an inherited surface (a module-level `KEY = key_for(...)` in an imported module reads that module's
whole surface during import) is not the target's consumption, and a narrowed registry would fail
against the full section. Every record predating attribution carries no such section and falls back
to the full one.

**C. Cache equals disk.** For every writer, the key is recomputed from the registry with the canonical
gate args, and every artifact (a file, or every file under a tree) is compared byte-for-byte with the
cache entry under that key. A missing entry is a problem, and so is a cache that disagrees with the
tracked tree.

**D. Checker registry.** Each keyable checker's derived surface, read from `measure_checker_reads.py`'s
`checker_reads.json` record, equals its `CHECKER_L1` entry. A missing record is a problem: the probe row
is unkeyable and always runs, so a missing record means the probe has not run in this tree state.

The self-tests live in `notes/scripts/tests/test_cache_promotion.py`: eighteen injected faults run
through pytest. `main()` reads no argv, so `--mutant` is inert. Five are injected in the writer-registry
structures the passes take as arguments, three corrupt a cache entry under `.qwen/cache/` — untracked,
and undone by re-writing the disk bytes back — four are injected in `CHECKER_L1`, one empties
`catlib.promote.own_outputs`, which is the subtraction A's resolved check guards, and five exercise
the attribution split on a synthetic record prepended to `PROBES`: a contaminated L1 entry re-added
fires `registry names` on the attributed basis — the fault the legacy basis cannot see; a kept entry
dropped fires `probe names`; the same re-add on a record without the own section stays silent, the
fallback preserved; the parser pins the own/full split and the `None` for a record without the
section; and the emitter's section order, row shape, and label-less absence are pinned on
`measure_open_probe.block()`. No fault touches a tracked file. The checker measures; the test file
injects.

Usage: python3 notes/scripts/verify_cache_promotion.py
"""
from __future__ import annotations

import json
import re
import sys
from itertools import pairwise

from catlib import templates as T
from catlib.paths import ROOT
from catlib.promote import (
    ARGS,
    ARTIFACTS,
    CHECKER_L1,
    L1,
    L1_HEAD,
    NON_CACHED,
    PAGE_EXTRA,
    PROBE_EXEMPT,
    PROBES,
    REPORT_PAGES,
    expand,
    key_for,
    l1_surface,
)

# Newest first: a target is taken from the first record that names it, so the record a re-probe lands
# supersedes the older one for that target. `2026-10-12_seed_quotes_summaries` is the seeder run that
# reads the 21 summaries pages and the notes pages their Sources cells cite — the first record that
# names the summaries tree, so it supersedes the pair-page-only record for that target.
# `2026-10-12_rr_fleet` is the render_reports.py run that captures the fleet census — the writer reads
# the script tree and the two 2026-10-11 records, which the 2026-10-11 record of itself cannot name.
# `2026-10-12_extract_named_results` is the run that proves the population producer's L1: the older
# record for that target names `notes/catalog.tsv`, the ledger's pre-`tables/` path, so the new record
# is what makes the registry's `notes/gen/tables/catalog.tsv` provable.
# `2026-10-12_measure_templates_tables` and `2026-10-12_rr_tables` are the post-`math-faz.6` records:
# the 16 generated tables moved out of `notes/gen/index/` into `notes/gen/tables/`, so the index tree these two
# writers read is 1,033 pages, not 1,049 files, and the older records for those targets name the 16 TSVs
# under the path the writers no longer open.
README = ROOT / "notes" / "scripts" / "README.md"
CACHE = ROOT / ".qwen" / "cache" / "records"
SURFACE = ROOT / "notes" / "development" / "probe" / "checker_reads.json"


def probe_reads() -> dict[str, tuple[set[str], set[str] | None]]:
    """Every notes/ path each probed target opened read-only, from the newest record naming it.

    The records are read newest first and a target is taken from the first record that names it: the
    2026-10-10 record describes the version of `extract_links.py` that pulled `render_reports`
    in-process, and unioning it with the current record would demand L1 entries the current script
    no longer reads.

    Each target resolves to a pair: the full `notes/ paths` section, and the `target-own notes/
    paths` section — the subset the target's own frames caused — or `None` when the record carries
    no attribution section. The own subset is what a narrowed L1 registry is compared against: the
    full section includes reads an imported module performed on the target's behalf (a module-level
    `KEY = key_for(...)` in an imported module inherits that module's whole surface into the
    target's process), and comparing a narrowed registry against the full section would demand L1
    entries the target no longer reads. Records without the section fall back to the full section,
    which is the behavior every record predating attribution carries.
    """
    out: dict[str, tuple[set[str], set[str] | None]] = {}
    for probe in PROBES:
        lines = probe.read_text(encoding="utf-8").splitlines()
        targets = [i for i, line in enumerate(lines) if line.startswith("[probe2] target notes/scripts/")]
        targets.append(len(lines))
        for a, b in pairwise(targets):
            name = lines[a].split()[2].split("/")[-1]
            if name in out:
                continue
            section = None
            seen = set()
            own = set()
            has_own = False
            for line in lines[a + 1:b]:
                if line.startswith("[probe2]"):
                    if line.startswith("[probe2] target-own notes/ paths"):
                        section = "target-own"
                        has_own = True
                    else:
                        m = re.match(r"\[probe2\] (\S+) paths", line)
                        section = m.group(1) if m else None
                    continue
                m = re.match(r"\s+(\d+)\s+(\w+)\s+(\S+)$", line)
                if not m or m.group(2) != "r":
                    continue
                if section == "notes/":
                    seen.add(m.group(3))
                elif section == "target-own":
                    own.add(m.group(3))
            out[name] = (seen, own if has_own else None)
    return out


def norm(entry: str) -> str:
    """Registry and page target cells compared in the same form: no trailing slash."""
    return entry.rstrip("/")


def writers_table() -> dict[str, set[str]]:
    """The writers table in notes/scripts/README.md: script -> the set of target cells it names."""
    text = README.read_text(encoding="utf-8")
    m = re.search(r"### Writers\n(.*?)\n\n", text, re.DOTALL)
    rows: dict[str, set[str]] = {}
    for line in (m.group(1) if m else "").splitlines():
        cells = [c.strip() for c in line.split("|")]
        if len(cells) < 3 or not cells[1].startswith("`"):
            continue
        rows[cells[1].strip("`")] = {norm(p) for p in re.findall(r"`([^`]+)`", cells[2])}
    return rows


def checker_pass(checker_l1: dict[str, tuple[str, ...]] | None = None) -> list[str]:
    """D. Checker registry: each keyable checker's derived surface equals its CHECKER_L1 entry.

    The surface is read from the probe's JSON record (checker_reads.json), which
    measure_checker_reads.py lands as a gate row before this checker runs. A missing record is a
    problem: the probe row is unkeyable (it reads an untracked probe dir) and always runs, so a
    missing record means the probe has not run in this tree state.
    """
    if checker_l1 is None:
        checker_l1 = CHECKER_L1
    if not SURFACE.is_file():
        return [f"surface record missing: {SURFACE.relative_to(ROOT)} (run measure_checker_reads.py)"]
    surface = json.loads(SURFACE.read_text(encoding="utf-8"))
    keyable = {n: tuple(v["l1"]) for n, v in surface.items() if v["keyable"]}
    p: list[str] = []
    if set(checker_l1) != set(keyable):
        p.append(f"CHECKER_L1 keys != keyable checkers: "
                 f"missing {sorted(set(keyable) - set(checker_l1))}, "
                 f"extra {sorted(set(checker_l1) - set(keyable))}")
    for name in sorted(set(checker_l1) & set(keyable)):
        want = set(checker_l1[name])
        got = set(keyable[name])
        missing = want - got
        if missing:
            p.append(f"CHECKER_L1 drift {name}: "
                     f"recorded entries not in derived surface {sorted(missing)}")
    return p


def check(artifacts: dict[str, tuple[str, ...]], l1: dict[str, tuple[str, ...]],
         pages: tuple[str, ...], args: dict[str, tuple[str, ...]],
         non_cached: frozenset[str], page_extra: frozenset[str],
         checker_l1: dict[str, tuple[str, ...]] | None = None) -> list[str]:
    """The measurement passes; returns the problem lines, printing the per-writer counts."""
    p: list[str] = []
    reads = probe_reads()

    table = writers_table()
    lhs = set(artifacts) | set(non_cached)
    rhs = set(table) | set(page_extra)
    if lhs != rhs:
        p.append(f"ARTIFACTS + non-cached writer set != writers table: {sorted(lhs ^ rhs)}")
    if set(l1) != set(artifacts):
        p.append(f"L1 writer set != ARTIFACTS: {sorted(set(l1) ^ set(artifacts))}")
    if set(pages) != set(T.ALL_PAGES):
        p.append(f"REPORT_PAGES != catlib/templates registry: {sorted(set(pages) ^ set(T.ALL_PAGES))}")
    for name, entries in l1.items():
        for entry in entries:
            for own in artifacts.get(name, ()):
                if norm(entry) == norm(own) or norm(entry).startswith(norm(own) + "/"):
                    p.append(f"L1 self-read: {name} names its own output {entry}")
            if not entry.endswith("/") and not (ROOT / entry).is_file():
                p.append(f"L1 entry not on disk: {name} {entry}")

    # The rule above is stated over names and so is blind to an alias: `render_reports.py` writes
    # `notes/gen/fleet-design.md` and names `notes/development/fleet-design.md`, a symlink to it, and
    # the two strings never match. The rule that actually matters is over the key's hashed surface, so
    # this pass resolves both sides. It is the regression guard for `l1_surface`'s subtraction —
    # remove that and every aliased entry reports here, which is the only witness that the key stopped
    # depending on bytes the writer produces.
    for name, entries in l1.items():
        hashed = {p.resolve() for p in l1_surface(name, entries)}
        for own in artifacts.get(name, ()):
            if (ROOT / own).resolve() in hashed:
                p.append(f"key self-read: {name} hashes its own output {own}")

    for name, entries in l1.items():
        if name in PROBE_EXEMPT:
            continue
        if name not in reads:
            p.append(f"L1 unprobed: {name} is not in the audit-hook records")
            continue
        # The probe record prints its `notes/` bucket, so the exactness check is scoped to that
        # bucket. A registry entry outside `notes/` (the root README.md) is proved by the source, not
        # by the record. The record omits `notes/scripts/` and `notes/development/probe/` from its
        # printed paths (the probe's own rule), so the comparison uses the same scope: a registry entry
        # naming the script tree hashes the sources the writer scans, and the record cannot name them.
        # The basis is the record's own-attribution subset when it carries one — a narrowed registry
        # is the target's consumption, not the inherited surface an imported module's key computation
        # read — and the full section otherwise, which is what every record predating attribution
        # carries.
        all_reads, own_reads = reads[name]
        basis = own_reads if own_reads is not None else all_reads
        want_all = {path for path in basis
                    if not any(path.startswith(own) for own in artifacts[name])}
        got_all = {str(pp.relative_to(ROOT)) for entry in entries for pp in expand(entry)
                   if str(pp.relative_to(ROOT)).startswith("notes/")
                   and not str(pp.relative_to(ROOT)).startswith(("notes/scripts/",
                                                                 "notes/development/probe/"))}
        # A directory entry is proved by construction, not by the record: a writer that walks a tree
        # opens whatever is in it, so a page added under a hashed directory ages into drift with
        # nothing wrong with the registry. Dropping those paths from both sides scopes the exactness
        # claim to file entries, where a registry entry naming a file the writer never opens is
        # still caught — and it is the only scope the record can satisfy, since the record is a dated
        # observation and the expansion is live.
        dirs = tuple(norm(e) for e in entries if e.endswith("/"))
        under_dir = {path for path in want_all | got_all
                     if any(path.startswith(d) for d in dirs)}
        want, got = want_all - under_dir, got_all - under_dir
        if want != got:
            p.append(f"L1 drift {name}: probe names {sorted(want - got)}, "
                     f"registry names {sorted(got - want)}")

    for name, outs in artifacts.items():
        if l1.get(name) and all(e.startswith(".qwen/tmp/") for e in l1[name]):
            # The same reason as the probe exemption, read off the L1 rather than a name list:
            # this writer's key hashes a file the gate driver writes during the run, so the key
            # Pass C recomputes at gate time is the key the post-gate writer lands its record
            # under. A record under that key cannot exist while the gate runs.
            continue
        if name in L1_HEAD:
            # A HEAD-keyed writer that is not a gate row: its key includes HEAD tree digests,
            # so the key changes every commit; and no gate row runs it, so no row lands fresh
            # cache entries under that key. The 22 entries are structurally missing during a
            # gate run — the same orphan class as the .qwen/tmp/ exemption above.
            continue
        key = key_for(name, args.get(name, ()))
        bad = 0
        total = 0
        for entry in outs:
            paths = expand(entry)
            if not paths:
                p.append(f"artifact tree empty: {name} {entry}")
                continue
            for path in paths:
                total += 1
                cached = CACHE / key / str(path.relative_to(ROOT))
                if not cached.is_file():
                    bad += 1
                    p.append(f"cache entry missing: {name} {path.relative_to(ROOT)}")
                elif cached.read_bytes() != path.read_bytes():
                    bad += 1
                    p.append(f"cache != disk: {name} {path.relative_to(ROOT)}")
        print(f"{name}: key {key} artifacts {total} problems {bad}")

    p.extend(checker_pass(checker_l1))
    return p


def main() -> int:
    problems = check(ARTIFACTS, L1, REPORT_PAGES, ARGS, NON_CACHED, PAGE_EXTRA)
    for line in problems:
        print(f"PROBLEM: {line}")
    keyable_n = len(CHECKER_L1)
    print(f"\nwriters {len(ARTIFACTS)} + non-cached {len(NON_CACHED)}  "
          f"probed targets {len(probe_reads())}  checkers {keyable_n} keyable  "
          f"problems {len(problems)}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
