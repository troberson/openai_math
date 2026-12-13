"""The self-tests for `notes/scripts/verify_cache_promotion.py`.

The checker proves the promotion protocol in four passes: the registry shape (the writer set against
the writers table, `L1` against `ARTIFACTS`, `REPORT_PAGES` against the templates registry, no L1
self-read over names and over resolved paths, every L1 file on disk), the L1 exactness against the
audit-hook records, cache-equals-disk for every artifact under the key the registry recomputes, and
the checker registry (each keyable checker's derived surface against its `CHECKER_L1` entry). This
file injects eighteen faults: five in the writer registry, three in the cache, four in the checker
registry, one in the subtraction the resolved self-read pass guards, and five in the attribution
split between a record's full `notes/ paths` section and its `target-own notes/ paths` section.

Five faults are injected in the registry structures the passes take as arguments: an L1 entry the
probe names removed, an L1 entry added that is a self-output, a writer dropped from `ARTIFACTS`, a
`REPORT_PAGES` entry altered, and a writer's canonical args shifted. Three corrupt the cache under
`.qwen/cache/`, which is untracked: a cached page corrupted, a cached page deleted, and a second
cached page corrupted on a different writer's artifact. Each is undone by writing the disk bytes back,
so the run leaves the cache as it found it. Four are injected in the `CHECKER_L1` registry the
checker pass reads: a key removed, a key added, a path drifted in one entry, and the surface record
pointed at a missing file. The fourteenth empties `catlib.promote.own_outputs`, which is the only
input to `l1_surface`'s subtraction, so the six entries that reach a render output through a symlink
report and the pass is shown to be load-bearing rather than always-silent. The last five exercise
the attribution split on a synthetic record prepended to `PROBES`, so only its target resolves from
it: a contaminated L1 entry re-added fires `registry names` on the attributed basis — the fault the
legacy basis cannot see, which is what proves the own branch is live; a kept entry dropped fires
`probe names`; the same re-add on a record without the own section stays silent, the fallback every
record predating attribution rides on; the parser pins the own/full split and the `None` for a target
resolved from a record without the section; and the emitter side pins `measure_open_probe.block()`'s
section order, row shape, and the absence of the section without a target label. No fault touches a
tracked file.

The clean test asserts the four passes are silent on the registry as committed and the surface record
on disk. Each fault asserts the needle is the problem string the pass that owns it prints.

The checker reads no argv and the passes take the registry as arguments, so nothing here writes a
tracked file: the checker writes nothing and the tests write only untracked cache entries.

The checker measures; this file injects. Run:
  python3 notes/scripts/run_tests.py notes/scripts/tests/test_cache_promotion.py -q
"""
import collections
import re

import pytest

pytestmark = pytest.mark.mutant

# Faults in the registry structures the passes read, each keyed to the problem string it prints.
REGISTRY_CASES = [
    ("L1 entry the probe names removed", "L1 drift seed_quotes.py",
     lambda a, l, pg, ar: (a, {**l, "seed_quotes.py":
                               tuple(e for e in l["seed_quotes.py"]
                                   if e != "notes/gen/reports/t0-triage.md")}, pg, ar)),
    ("L1 entry added that is a self-output", "L1 self-read: build_index.py",
     lambda a, l, pg, ar: (a, {**l, "build_index.py": l["build_index.py"] + ("notes/gen/index/",)}, pg, ar)),
    ("writer dropped from ARTIFACTS", "ARTIFACTS + non-cached writer set",
     lambda a, l, pg, ar: ({k: v for k, v in a.items() if k != "extract_links.py"},
                           {k: v for k, v in l.items() if k != "extract_links.py"}, pg, ar)),
    ("REPORT_PAGES entry altered", "REPORT_PAGES != catlib/templates registry",
     lambda a, l, pg, ar: (a, l, (*[p for p in pg if p != "notes/gen/reports/topics.md"], "notes/topics2.md"), ar)),
    ("canonical args shifted", "cache entry missing: compare_abstracts.py",
     lambda a, l, pg, ar: (a, l, pg, {**ar, "compare_abstracts.py": ("--tsv", "extra")})),
]

# Faults in the cache entries the byte comparison reads, each keyed to the problem string it prints.
CACHE_CASES = [
    ("cached page corrupted", "notes/gen/reports/sources.md", "cache != disk: render_reports.py notes/gen/reports/sources.md",
     lambda text: text + "MUTANT\n"),
    ("cached page deleted", "notes/gen/reports/names.md", "cache entry missing: render_reports.py notes/gen/reports/names.md",
     None),
    ("second cached page corrupted", "notes/gen/reports/proof-density.md",
     "cache != disk: render_reports.py notes/gen/reports/proof-density.md", lambda text: text + "MUTANT\n"),
]

# Faults in the CHECKER_L1 registry the checker pass reads, each keyed to the problem string it prints.
CHECKER_CASES = [
    ("CHECKER_L1 key removed", "CHECKER_L1 keys != keyable",
     lambda c: {k: v for k, v in c.items() if k != "verify_abstracts.py"}),
    ("CHECKER_L1 key added", "CHECKER_L1 keys != keyable",
     lambda c: {**c, "verify_invented.py": ("notes/gen/reports/sources.md",)}),
    ("CHECKER_L1 path drifted", "CHECKER_L1 drift verify_subfindings.py",
     lambda c: {**c, "verify_subfindings.py":
                (*[p for p in c["verify_subfindings.py"] if p != "notes/gen/tables/subfindings.tsv"],
                 "notes/gen/tables/invented.tsv")}),
    ("surface record missing", "surface record missing",
     None),
]


@pytest.fixture(scope="module")
def mod(load):
    return load("verify_cache_promotion")


@pytest.fixture(scope="module")
def reg(mod):
    return (dict(mod.ARTIFACTS), dict(mod.L1), tuple(mod.REPORT_PAGES), dict(mod.ARGS))


def clean(mod, reg):
    a, l, pg, ar = reg
    return mod.check(a, l, pg, ar, mod.NON_CACHED, mod.PAGE_EXTRA, mod.CHECKER_L1)


def cache_path(mod, rel):
    return mod.CACHE / mod.key_for("render_reports.py", ()) / rel


def test_clean_registry(mod, reg):
    """All four passes are silent on the registry as committed and the surface record on disk."""
    problems = clean(mod, reg)
    assert not problems, problems[:3]


@pytest.mark.parametrize("label,needle,mut", REGISTRY_CASES)
def test_injected_registry_faults(mod, reg, label, needle, mut):
    """A registry structure altered in memory. The needle is the problem string the pass prints."""
    a, l, pg, ar = reg
    cand = mut(a, l, pg, ar)
    assert cand != (a, l, pg, ar), f"{label}: mutation changed nothing"
    found = mod.check(cand[0], cand[1], cand[2], cand[3], mod.NON_CACHED, mod.PAGE_EXTRA, mod.CHECKER_L1)
    assert any(needle in x for x in found), f"{label}: NOT caught by {needle!r} ({found[:2]})"


@pytest.mark.parametrize("label,rel,needle,mut", CACHE_CASES)
def test_injected_cache_faults(mod, reg, label, rel, needle, mut):
    """A cache entry corrupted or deleted under the untracked key, restored from the disk bytes.
    The byte comparison is the pass that owns this, so the needle names the artifact it flags."""
    path = cache_path(mod, rel)
    assert path.is_file(), f"{label}: the clean cache entry is absent, so the pass is not being run"
    try:
        if mut is None:
            path.unlink()
        else:
            path.write_text(mut(path.read_text(encoding="utf-8")), encoding="utf-8")
        found = clean(mod, reg)
        assert any(needle in x for x in found), f"{label}: NOT caught by {needle!r} ({found[:2]})"
    finally:
        path.write_bytes((mod.ROOT / rel).read_bytes())
    assert path.read_bytes() == (mod.ROOT / rel).read_bytes(), f"{label}: restore did not land"


@pytest.mark.parametrize("label,needle,mut", CHECKER_CASES)
def test_injected_checker_faults(mod, monkeypatch, label, needle, mut):
    """A CHECKER_L1 registry entry altered in memory, or the surface record pointed at a missing file.
    The checker pass is the pass that owns this, so the needle names the problem it prints."""
    if mut is None:
        # Surface record missing: point the module's SURFACE at a path that does not exist.
        monkeypatch.setattr(mod, "SURFACE", mod.ROOT / "notes" / "development" / "probe" / "nonexistent.json")
        found = mod.checker_pass(mod.CHECKER_L1)
    else:
        cand = mut(mod.CHECKER_L1)
        assert cand != mod.CHECKER_L1, f"{label}: mutation changed nothing"
        found = mod.checker_pass(cand)
    assert any(needle in x for x in found), f"{label}: NOT caught by {needle!r} ({found[:2]})"


def test_key_self_read_pass_fires_when_the_subtraction_is_removed(mod, reg, monkeypatch):
    """The `key self-read` pass is the only witness that `l1_surface` subtracts a writer's own
    outputs, so its fault is the subtraction itself rather than a registry edit: empty
    `own_outputs`, the subtraction's only input, and every aliased entry reports.

    The alias is why the name comparison in the pass above cannot see this. `render_reports.py`
    writes `notes/gen/fleet-design.md` and names `notes/development/fleet-design.md`, a symlink to
    it; the two strings never match, so the registry could carry six such entries while that pass
    stayed silent and the key hashed bytes the writer produces. A byte change to one of the six
    moves the unexcluded key and leaves the excluded one alone, which is the orphan the pass guards.
    """
    from catlib import promote as PR

    assert not clean(mod, reg), "the clean registry must be silent before the fault is injected"
    monkeypatch.setattr(PR, "own_outputs", lambda _name: set())
    found = clean(mod, reg)
    aliased = [x for x in found if "key self-read: render_reports.py" in x]
    assert len(aliased) == 6, f"expected the six aliased outputs to report, got {len(aliased)}: {found[:3]}"


# The attribution split: a synthetic record prepended to PROBES so only its target resolves from it.
# The full section names both tables — the reads an imported module's key computation performed — and
# the own section names the subset the target's own frames caused.
OWN_TABLES = ("notes/gen/tables/catalog.tsv", "notes/gen/tables/links.tsv")


def synthetic_record(tmp_path, own_paths):
    """A minimal attributed record for `build_index.py`, the own section carrying `own_paths`."""
    all_rows = "".join(f"              1  r        {p}\n" for p in OWN_TABLES)
    own_rows = "".join(f"              1  r        {p}\n" for p in own_paths)
    text = ("[probe2] target notes/scripts/build_index.py --check-only\n"
            "[probe2] wall 1.00  opens 2  distinct 2  repeats 0\n"
            "[probe2] rchar MB 0.0  read_bytes MB 0.0\n"
            "[probe2] buckets:\n"
            "          notes/gen/tables/  2\n"
            "[probe2] notes/ paths (count  modes  path):\n"
            + all_rows +
            "[probe2] write-mode paths outside notes/:\n"
            "[probe2] target-own notes/ paths (count  modes  path):\n"
            + own_rows)
    path = tmp_path / "2026-12-12_bi_synthetic.txt"
    path.write_text(text, encoding="utf-8")
    return path


def legacy_record(tmp_path):
    """The same record without the target-own section — the shape every record predating attribution
    carries, which the parser must fall back to the full section on."""
    text = ("[probe2] target notes/scripts/build_index.py --check-only\n"
            "[probe2] wall 1.00  opens 2  distinct 2  repeats 0\n"
            "[probe2] rchar MB 0.0  read_bytes MB 0.0\n"
            "[probe2] buckets:\n"
            "          notes/gen/tables/  2\n"
            "[probe2] notes/ paths (count  modes  path):\n"
            + "".join(f"              1  r        {p}\n" for p in OWN_TABLES) +
            "[probe2] write-mode paths outside notes/:\n")
    path = tmp_path / "2026-12-12_bi_legacy.txt"
    path.write_text(text, encoding="utf-8")
    return path


def test_readded_contaminated_entry_fires_on_the_attributed_basis(mod, reg, tmp_path, monkeypatch):
    """A contaminated L1 entry re-added, on a record that carries attribution: the full section
    names the path — the imported module's key computation read it — but the target's own frames did
    not, and the pass compares against the own subset, so `registry names` fires. This is the fault
    the legacy basis cannot see: on the same record shape without the own section the injection is
    silent (the control below), so the firing here is the witness the own branch is live."""
    a, l, pg, ar = reg
    monkeypatch.setattr(mod, "PROBES",
                        (synthetic_record(tmp_path, ("notes/gen/tables/catalog.tsv",)), *mod.PROBES))
    cand = {**l, "build_index.py": OWN_TABLES}
    found = mod.check(a, cand, pg, ar, mod.NON_CACHED, mod.PAGE_EXTRA, mod.CHECKER_L1)
    assert any("registry names ['notes/gen/tables/links.tsv']" in x for x in found), f"NOT caught ({found[:3]})"


def test_dropped_kept_entry_fires_on_the_attributed_basis(mod, reg, tmp_path, monkeypatch):
    """The other direction: the own section names both tables, the injected registry keeps only one,
    and the drift pass reports the dropped path on the `probe names` side."""
    a, l, pg, ar = reg
    monkeypatch.setattr(mod, "PROBES", (synthetic_record(tmp_path, OWN_TABLES), *mod.PROBES))
    cand = {**l, "build_index.py": ("notes/gen/tables/catalog.tsv",)}
    found = mod.check(a, cand, pg, ar, mod.NON_CACHED, mod.PAGE_EXTRA, mod.CHECKER_L1)
    assert any("probe names ['notes/gen/tables/links.tsv']" in x for x in found), f"NOT caught ({found[:3]})"


def test_legacy_record_falls_back_to_the_full_section(mod, reg, tmp_path, monkeypatch):
    """The same two-entry registry on a record without the own section: the full section is the
    basis, both entries are named, and the drift pass stays silent for the target. Scoped to the
    drift line rather than global silence — the cache pass can be red on orphaned records for
    reasons this test has nothing to do with, and the needle this controls is pass B's."""
    a, l, pg, ar = reg
    monkeypatch.setattr(mod, "PROBES", (legacy_record(tmp_path), *mod.PROBES))
    cand = {**l, "build_index.py": OWN_TABLES}
    found = mod.check(a, cand, pg, ar, mod.NON_CACHED, mod.PAGE_EXTRA, mod.CHECKER_L1)
    assert not any("L1 drift build_index.py" in x for x in found), found[:3]


def test_probe_reads_splits_own_from_the_full_section(mod, tmp_path, monkeypatch):
    """The parser's split, pinned directly: the attributed record yields the own subset for its
    target alongside the full section, and every target resolved from a real record — none of which
    carries the section yet — yields `None` for the own side."""
    monkeypatch.setattr(mod, "PROBES", (synthetic_record(tmp_path, OWN_TABLES), *mod.PROBES))
    reads = mod.probe_reads()
    all_reads, own = reads["build_index.py"]
    assert all_reads == set(OWN_TABLES)
    assert own == set(OWN_TABLES)
    legacy = {name: pair for name, pair in reads.items() if name != "build_index.py"}
    assert legacy, "no legacy target resolved, so the None fallback is untested"
    assert all(pair[1] is None for pair in legacy.values())


def test_block_emits_the_target_own_section_last(load, monkeypatch):
    """The emitter side: the target-own section comes last in the record, carries exactly the paths
    attributed to the target's own frames in the notes/ row shape, and is absent when the record has
    no target label. Its header carries two words before `paths`, so the generic
    `\\[probe2\\] <x> paths` section key never matches it — the pin at the end is that claim."""
    mop = load("measure_open_probe")
    monkeypatch.setattr(mop, "opens", collections.Counter({"notes/gen/tables/catalog.tsv": 2,
                                                           "notes/gen/tables/links.tsv": 1}))
    monkeypatch.setattr(mop, "modes", collections.defaultdict(
        set, {"notes/gen/tables/catalog.tsv": {"r"}, "notes/gen/tables/links.tsv": {"r"}}))
    monkeypatch.setattr(mop, "origin_opens",
                        collections.Counter({"build_index.py:544:main": 1,
                                             "measure_names.py:82:<module>": 2}))
    monkeypatch.setattr(mop, "origin_paths",
                        {"build_index.py:544:main": {"notes/gen/tables/catalog.tsv"},
                         "measure_names.py:82:<module>": {"notes/gen/tables/links.tsv"}})
    monkeypatch.setattr(mop, "dir_origin_opens",
                        collections.Counter({("build_index.py:544:main", "notes/gen/tables"): 1,
                                             ("measure_names.py:82:<module>", "notes/gen/tables"): 2}))
    monkeypatch.setattr(mop, "dir_origin_paths",
                        {("build_index.py:544:main", "notes/gen/tables"): {"notes/gen/tables/catalog.tsv"},
                         ("measure_names.py:82:<module>", "notes/gen/tables"): {"notes/gen/tables/links.tsv"}})
    monkeypatch.setattr(mop, "target_label", "build_index.py:")
    lines = mop.block("notes/scripts/build_index.py", ["--check-only"], 1.0, {}, {})
    headers = [i for i, line in enumerate(lines) if line.startswith("[probe2]")]
    own_idx = [i for i in headers if lines[i].startswith("[probe2] target-own notes/ paths")]
    assert own_idx, "no target-own section emitted"
    assert own_idx[0] == headers[-1], "the target-own section is not last"
    rows = [line for line in lines[own_idx[0] + 1:] if line.strip()]
    assert rows == [f"          {2:5}  {'r':8} notes/gen/tables/catalog.tsv"], rows
    monkeypatch.setattr(mop, "target_label", "")
    unlabeled = mop.block("notes/scripts/build_index.py", ["--check-only"], 1.0, {}, {})
    assert not any(line.startswith("[probe2] target-own") for line in unlabeled), \
        "the section was emitted without a target label"
    assert re.match(r"\[probe2\] (\S+) paths", "[probe2] target-own notes/ paths (count  modes  path):") is None


def pad_cells(t):
    """Pad every table cell with two spaces."""
    out = []
    for ln in t.split("\n"):
        if ln.startswith("|") and ln.endswith("|"):
            cells = ln[1:-1].split("|")
            padded = "|" + "|".join("  " + c.strip() + "  " for c in cells) + "|"
        else:
            padded = ln
        out.append(padded)
    return "\n".join(out)


def test_padded_table_cells_are_still_read(mod):
    r"""The writers-table reader (`:126`) splits each row and strips every cell, so padding must read
    the same 15 rows. The byte-exact baseline is the row shape with exactly one space around each cell
    (`^\\| \`([^`]+\\.py)\` \\| \`([^`]+)\` \\|`): it reads 42 table rows on the clean page and 0 on the
    padded page. The reader takes no text argument, so the padded text is fed by swapping the module's
    README path for a shim — no file is written."""
    text = mod.README.read_text(encoding="utf-8")
    cand = pad_cells(text)
    assert cand != text, "padding changed nothing"
    clean = mod.writers_table()
    real = mod.README

    class Shim:
        """A path stand-in that returns the padded page text."""

        def read_text(self, *_args, **_kwargs):
            return cand

    mod.README = Shim()
    padded = mod.writers_table()
    mod.README = real
    assert padded == clean, f"padded writers table reads {len(padded)} rows, clean page {len(clean)}"


def test_tree_entries_hash_only_tracked_files(monkeypatch):
    """A tree L1 entry expands to the tracked files, so an untracked file under the tree
    moves neither the expansion nor the writer's key: the record is a function of the
    tracked read surface, and a scratch probe under the tree is not part of it. The proof
    is the writer's own key — `render_reports.py` names `notes/gen/tables/` as a tree, and the
    key is identical with an untracked file sitting in that tree. RUN_ARGS carries a live
    bd count for this writer, so it is pinned to a constant and both reads see the same
    count; the only thing that may move is the surface. An explicit file entry is
    unaffected by the rule: `measure_gate_rows.py` names its untracked driver report by path.
    """
    from catlib import promote as PR

    scratch = PR.ROOT / "notes" / "gen" / "tables" / ".expansion-scratch.txt"
    assert not scratch.exists(), "a stale scratch file would move the before key too"
    monkeypatch.setitem(PR.RUN_ARGS, "render_reports.py", lambda: ())
    before_exp = PR.expand("notes/gen/tables/")
    before_key = PR.key_for("render_reports.py", ())
    assert PR.expand("README.md") == [PR.ROOT / "README.md"], "an explicit file entry must stay as declared"
    scratch.write_text("scratch\n")
    try:
        mid_exp = PR.expand("notes/gen/tables/")
        mid_key = PR.key_for("render_reports.py", ())
    finally:
        scratch.unlink()
    after_key = PR.key_for("render_reports.py", ())
    extra = {str(p) for p in mid_exp} - {str(p) for p in before_exp}
    assert mid_exp == before_exp, f"an untracked file in the tree entered the expansion: {sorted(extra)}"
    assert before_key == mid_key == after_key, "the key moved while an untracked file sat in the tree"
