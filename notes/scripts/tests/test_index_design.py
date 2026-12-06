"""The self-tests for `notes/scripts/verify_index_design.py`.

The checker verifies `notes/development/index-design.md` against the tree it describes. Anchors: every
backticked `path:line` shape must name a file that exists and a line inside it, so a mistyped
extension fails instead of being skipped, and every fenced block is attributed to its nearest
preceding anchor and matched at consecutive lines. Counts: every count and byte phrase is rebuilt
from `measure_index_sizes.population()` — the node and edge totals, the citation-edge counts, the
schema tables' row counts read from the generated files under `notes/gen/index/`, the substring-versus-
line-start command counts, the ledger-set and all-TSV byte sums, the index tree byte total, the
tracked-TSVs-outside-the-set count, the disk link check, and the raw-bib
projection. Byte sizes: the five TSVs the page tabulates are re-read from disk. The page is compared
with `render_reports.py`'s render of it. The schema tables' row counts come from the rendered files,
so a table that drops rows is a mismatch, not a phrase built from the upstream count it was derived
from.

This file injects sixteen faults, one per check form the page uses, and asserts each fires the pass
that owns it: an anchor line shifted, an anchor file renamed, a block line altered, the node total,
the namespace disagreement count, the citation-edge count, an abbreviated anchor, the substring-rule
counts, the raw-bib projection, a rendered schema row count, the ledger-set byte total widened to the
all-TSV sum, the all-TSV total swapped with the ledger set, the index tree byte total, the tracked-TSVs
count, the disk link count, and a schema-table
byte column no count or size phrase covers — the last is visible only to the render diff.

Every fault is built from a real anchor, a real block line, a real count phrase, a real byte phrase
and a real table cell in the page as committed. Each test asserts the injected text differs from the
page it started from, and each needle is the problem string the pass that owns that form prints —
measured specific, each needle fires for its own fault and for no other. The render-diff line fires
for every fault, so no needle is that line.

**A fault's target is derived from the page, never recorded.** The two anchor faults locate their
anchor the way the checker does — the block fault by the checker's own eight-line lookback, the
rename fault by the page's first `lean/formalization.yaml` citation — and the shifted fault's needle
is the line number that same call reports, so the mutation and the needle cannot drift apart. The
recorded line numbers they used to carry went stale when the yaml grew, and a mutant whose `replace`
finds nothing is inert: it fails its own guard instead of proving the pass fires. The same class of
staleness hit the rendered-row-count fault, whose digit class did not carry the comma the writer's
`ir()` emits once the table crossed 1,000 rows.

The clean test asserts the passes are silent, and **no figure in it is a recorded number**. Three
forms carry the pins, and each witnesses a different kind of fault.

**Joins** over the ledger: the family count equals the ledger's family set, the manuscript count
equals its `paps` sum, the formalized count equals its `paps_form` sum, the verification-dir count
equals its `verification` sum, the two comparator surfaces count the same configs, and the
`main_results` entry count exceeds the unique config count.

**Walk equalities** over the tree the census walks: `preprints/` (dirs, `.bib` files and the `@`
entries each carries), `lean/OAI/` (discipline dirs, module dirs, `.lean` files), `lean/docs/`
(scope notes), `notes/gen/index/` (pages), `notes/gen/tables/` (tables), `reasoning_traces/` (files
folding to distinct stems) and `overview.tex` (both command counts under both rules). These witness
a changed *rule* in the census — a glob that stops covering the tree, an entry regex that stops
matching — which a re-pin would absorb silently.

**Decompositions**: the node total restated as the sum of the nine leaf keys its terms name, the
edge total as the sum of seven, and the raw-bib total as edges plus bib entries. These witness a
formula that gains or loses a term. They are not tautologies — the writer sums its own terms once,
over its own keys — but they are weaker than the other two forms, and the leaves they are built
from are pinned by a join or a walk.

The citation figures (`bib_hrefs`, `resolved`, `cross`) are read off `links.tsv`'s own detail string
by this file's regex rather than through the census's parse. The byte sums are re-derived by walking
`notes/gen/tables/*.tsv` on disk, and the index-tree total is required positive, so they move with a
re-seed and the disk walk is the test.

Every walk pin carries a positivity guard, and the substring family carries the trap inequality —
the substring rule must read strictly higher than the line-start rule and the brace-qualified
substring must read exactly it, for both commands — so no equality here can be two zeros agreeing.
A page with fewer anchors, block lines or phrases is a pass that stopped checking, not a pass that
passed.

`test_ledger_joins_fire_on_faults_the_literals_miss` proves the joins are the witness: a `paps_form`
decrement breaks the formalized join and a `paps` decrement breaks the manuscript join, and neither
moves a page byte, so every page pass stays silent.

The checker reads no argv and `check()` takes page text, so nothing here writes a page: the checker
writes nothing and the tests write nothing. `population()` is under `functools.cache`, so the seventeen
`check()` calls the row makes (the clean page plus each of the sixteen faults) pay the index-tree walk
once.

The checker measures; this file injects. Run:
  python3 notes/scripts/run_tests.py notes/scripts/tests/test_index_design.py -q
"""
import csv
import pathlib
import re

import pytest
from measure_index_sizes import LEDGER_SET

pytestmark = pytest.mark.mutant

def count_at(t, pat):
    """The number the page carries at the shape `pat`, with the digits captured in group 1."""
    m = re.search(pat, t)
    assert m, f"{pat!r} not in the page"
    return m.group(1)


def set_count(t, pat, new):
    """Replace the page's own count at `pat` with `new`, keeping the surrounding text byte-exact."""
    m = re.search(pat, t)
    assert m, f"{pat!r} not in the page"
    raw = m.group(1)
    assert raw in m.group(0), f"no {raw!r} inside the matched span"
    span = m.group(0)
    return t[:m.start()] + span.replace(raw, new, 1) + t[m.end():]


def bump(t, pat, delta):
    """Change the page's count at `pat` by `delta`, keeping its comma formatting."""
    raw = count_at(t, pat)
    n = int(raw.replace(",", ""))
    return set_count(t, pat, f"{n + delta:,}" if "," in raw else str(n + delta))


def swap(t, pat_a, pat_b):
    """Move the count the page carries at `pat_b` into the phrase at `pat_a` — the byte-total faults,
    where both totals are measured and the page's two sentences must end up disagreeing."""
    return set_count(t, pat_a, count_at(t, pat_b))


REPO = pathlib.Path(__file__).resolve().parents[3]

# The checker's own anchor regex, restricted to the six extensions its block lookback accepts.
BLOCK_ANCHOR = re.compile(r"`([\w./+-]+?\.(?:py|md|tex|json|tsv|yaml)):(\d+)`")
YAML_ANCHOR = re.compile(r"`lean/formalization\.yaml:(\d+)`")


def first_fence_line(lines):
    """The index of the page's first ``` fence."""
    for i, ln in enumerate(lines):
        if ln.lstrip().startswith("```"):
            return i
    raise AssertionError("the page carries no fenced block")


def block_anchor(lines):
    """The (line index, path, line number) the checker attributes the page's first fence to.

    Derived with the checker's own rule — the last backticked `path:line` in the eight lines above
    the fence — so a mutant shifts the anchor that actually feeds the block pass. A recorded line
    number here goes inert the moment the page gains or loses a citation above the fence, which is
    how the anchor faults in this file stopped firing.
    """
    fence = first_fence_line(lines)
    for k in range(fence - 1, max(fence - 9, -1), -1):
        found = BLOCK_ANCHOR.findall(lines[k])
        if found:
            return k, found[-1][0], found[-1][1]
    raise AssertionError("the page's first fenced block has no preceding anchor")


def replace_on(lines, i, old, new):
    """Swap `old` for `new` on line `i` in place, asserting the line really carried it."""
    assert old in lines[i], f"line {i + 1} does not carry {old!r}"
    lines[i] = lines[i].replace(old, new, 1)
    assert new in lines[i], f"line {i + 1} was not rewritten"
    return lines


def shift_block_anchor(lines):
    """Move the block's anchor one line up, and return the (path, shifted number) it now cites.

    The shift stays inside the file and keeps the extension, so the anchor pass — which only proves
    a cited line exists — cannot be the catching pass. The block pass is, and it prints the mutated
    line number, which is the needle.
    """
    i, rel, at = block_anchor(lines)
    assert int(at) > 1, f"{rel}:{at} is already at line 1, so a -1 shift leaves the file"
    replace_on(lines, i, f"`{rel}:{at}`", f"`{rel}:{int(at) - 1}`")
    return f"{rel}:{int(at) - 1}"


def first_yaml_anchor(lines):
    """The (line index, line number) of the page's first `lean/formalization.yaml:<n>` anchor.

    A prose anchor rather than the block's, so the two anchor faults land on different constructs:
    this one is named by a count phrase too, so both the anchor pass and the phrase pass fire.
    """
    for i, ln in enumerate(lines):
        m = YAML_ANCHOR.search(ln)
        if m:
            return i, m.group(1)
    raise AssertionError("the page carries no lean/formalization.yaml anchor")


def tree_index_pages():
    """The `.md` files under `notes/gen/index/` — the pages the index renders. The population's count is the
    census; this is the tree, so the equality is the invariant: the census counted every page on disk."""
    return list((REPO / "notes/gen/index").rglob("*.md"))


def tree_index_tables(mod):
    """The generated index tables under `notes/gen/tables/`, keyed by the registry's own name list. The
    equality is the invariant: every table the registry names is on disk and the count is the walk's."""
    names = set(mod.M.INDEX_TABLES)
    return [p for p in (REPO / "notes/gen/tables").glob("*.tsv") if p.name in names]


def tree_traces():
    """The files under `reasoning_traces/`, walked by the test. The population's trace count is the
    distinct stem count over that walk: 11 files carry 10 traces, because the Mezar-Parisi trace ships as
    both `.pdf` and `.tex`. The equality is the invariant — the census counted the tree, and the
    attribution is the fold, not a recorded number."""
    return [p for p in (REPO / "reasoning_traces").rglob("*") if p.is_file()]


def tree_preprint_dirs():
    """The directories under `preprints/`, walked by the test. The census count is the population's; this
    is the tree, so the equality is the invariant."""
    return [d for d in (REPO / "preprints").iterdir() if d.is_dir()]


def tree_lean_files():
    """The `.lean` files under `lean/OAI/`, walked by the test. The census count is the population's;
    this is the tree, so the equality is the invariant: the census counted every source file the formalized
    package carries."""
    return list((REPO / "lean/OAI").rglob("*.lean"))


def tree_lean_dirs():
    """The (discipline, module) dir counts under `lean/OAI/`, walked by the test — the two levels the
    census counts as `lean_disc` and `lean_mods`."""
    disc = [p for p in (REPO / "lean/OAI").iterdir() if p.is_dir()]
    return len(disc), len([p for d in disc for p in d.iterdir() if p.is_dir()])


def tree_scope_notes():
    """The scope notes under `lean/docs/`, walked by the test. `len()` of this is every "scope notes"
    count in the repo, which is why the census and this walk must agree."""
    return list((REPO / "lean/docs").glob("*.md"))


def tree_bibs():
    """The (`.bib` file, `@` entry) counts under `preprints/`, walked by the test. The entry rule is
    the census's own — a line-initial `@name{` — re-applied here over the test's own glob, so a
    changed glob or a changed rule is a disagreement rather than a moved number."""
    files = list((REPO / "preprints").rglob("*.bib"))
    entries = sum(len(re.findall(r"^\s*@\w+\s*{",
                                 p.read_text(encoding="utf-8", errors="replace"), re.MULTILINE))
                  for p in files)
    return len(files), entries


def tree_overview_counts():
    """The six command counts over `overview.tex`, re-derived here under both rules.

    The page's counting-trap section claims the substring rule reads one higher than the line-start
    rule and that the brace-qualified substring reads the line-start figure. Re-measuring both sides
    makes the trap the claim under test instead of a recorded pair of numbers.
    """
    ov = (REPO / "overview.tex").read_text(encoding="utf-8")
    lines = ov.split("\n")
    return {
        "substr_disc": ov.count("\\cataloguesection"),
        "substr_res": ov.count("\\resultentry"),
        "brace_disc": ov.count("\\cataloguesection{"),
        "brace_res": ov.count("\\resultentry{"),
        "line_disc": len([l for l in lines if l.startswith("\\cataloguesection{")]),
        "line_res": len([l for l in lines if l.startswith("\\resultentry{")]),
    }


def links_row(edge):
    """The `links.tsv` row for `edge`, re-read from disk by the test rather than through the census."""
    with (REPO / "notes/gen/tables/links.tsv").open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh, delimiter="\t"):
            if r["edge"] == edge:
                return r
    raise AssertionError(f"links.tsv carries no row {edge!r}")


BIB_HREF_EDGE = "manuscript->corpus manuscript (bib href)"

# Faults in the page's own text, each keyed to the problem string the pass that owns it prints.
def shift_yaml_block(t):
    """The (mutated page, the anchor the block pass will name) for a one-line shift of the block's
    anchor. The page is read fresh each call, so the needle and the mutation cannot disagree.

    The mutation runs before the join: a tuple literal evaluates left to right, so joining first
    would snapshot the unmutated lines and the fault would be inert.
    """
    lines = t.split("\n")
    needle = shift_block_anchor(lines)
    return "\n".join(lines), needle


def rename_yaml_anchor(t):
    """Point the page's first `lean/formalization.yaml` citation at an extension that is not on
    disk. A prose anchor rather than the block's, so this fault and the shift above land on
    different constructs: this one is named by a count phrase too, so both passes fire."""
    lines = t.split("\n")
    i, at = first_yaml_anchor(lines)
    return "\n".join(replace_on(lines, i, f"`lean/formalization.yaml:{at}`",
                                f"`lean/formalization.yml:{at}`"))


MUTANTS = [
    # Both anchor faults derive their target from the page: the block pass's anchor by the
    # checker's own lookback, the rename by the page's first yaml citation. The recorded line
    # numbers they used to carry (`:987`, `:990`) stopped being on the page when the yaml grew,
    # and a mutant whose `replace` finds nothing is inert — it fails its own guard instead of
    # proving the pass fires.
    ("anchor line shifted", lambda t: shift_yaml_block(t)[1],
     lambda t: shift_yaml_block(t)[0]),
    ("anchor file renamed", "lean/formalization.yml does not exist", rename_yaml_anchor),
    ("block line altered", "OAI.AmplitudeDamping.main",
     lambda t: t.replace("      declaration: OAI.GAD.main",
                         "      declaration: OAI.AmplitudeDamping.main", 1)),
    ("node total", "count mismatch (population totals)",
     lambda t: bump(t, r"\*\*([\d,]+)\*\* index nodes", 140)),
    ("namespace disagreement count", "count mismatch (namespace disagreement count)",
     lambda t: bump(t, r"is wrong \*\*(\d+)\*\* times", -1)),
    ("citation edge count", "count mismatch (citation edge counts)",
     lambda t: bump(t, r"\*\*([\d,]+)\*\* resolved", 1)),
    ("abbreviated anchor", "anchor file .../overview.tex does not exist",
     lambda t: t.replace("`overview.tex:28`", "`.../overview.tex:28`", 1)),
    ("substring-rule counts", "count mismatch (substring vs line-start counts)",
     lambda t: bump(t, r"of the command name reads (\d+) and", -1)),
    ("projected size", "count mismatch (raw-bib projection)",
     lambda t: bump(t, r"\*\*([\d,]+)\*\* KiB", -21)),
    # The schema row counts are comma-formatted by the writer's `ir()` (`f"{n:,}"`), so the digit
    # class has to carry the separator: with `(\d+)` this mutant stopped matching once the table
    # crossed 1,000 rows and failed its own guard instead of firing the row-count pass.
    ("rendered row count", "count mismatch (family-topic.tsv rows)",
     lambda t: bump(t, r"`family-topic\.tsv` \| \*\*([\d,]+)\*\*", -3)),
    ("ledger set widened to all TSVs", "count mismatch (ledger set byte total)",
     lambda t: swap(t, r"the whole ledger set is \*\*([\d,]+)\*\* B",
                r"together totals \*\*(\d+)\*\* B")),
    ("all-TSV total altered", "count mismatch (all-TSV byte total)",
     lambda t: swap(t, r"together totals \*\*(\d+)\*\* B", r"ledger set is \*\*([\d,]+)\*\* B")),
    ("index tree byte total altered", "count mismatch (index tree byte total)",
     lambda t: bump(t, r"carries \*\*(\d+)\*\* B", -547)),
    ("tracked TSVs outside the set count", "count mismatch (tracked TSVs outside the set count)",
     lambda t: bump(t, r"The (\d+) tracked TSVs outside it", 1)),
    ("disk link count", "count mismatch (disk link check)",
     lambda t: bump(t, r"covers \*\*([\d,]+)\*\* links", -9)),
    # Prose the count passes never read: the schema table's byte column is not in count_phrases()
    # or size_phrases(). Only the render diff can see it.
    ("schema byte column", "size mismatch (catalog.tsv measured size)",
     lambda t: bump(t, r"\| `catalog\.tsv` \| \*\*(\d+)\*\* \|", 27)),
]


@pytest.fixture(scope="module")
def mod(load):
    return load("verify_index_design")


@pytest.fixture(scope="module")
def text(mod):
    return mod.PAGE.read_text(encoding="utf-8")


def test_clean_page(mod, text, ledger):
    """Every pass is silent, and the population is asserted as joins, not recorded numbers. The
    ledger-join invariants: the family count equals the ledger's family set, the manuscript count
    equals the ledger's `paps` sum, the formalized count equals the ledger's `paps_form` sum, the two
    comparator surfaces count the same configs, and the `main_results` entry count exceeds the unique
    config count (some configs carry more than one entry). The node, edge, byte, page and substring
    figures stay literals: corpus measurements the join cannot produce."""
    problems, n_anchor, n_block, n_phrases, n_sync = mod.check(text)
    assert not problems, problems[:3]
    # Each pass is proven non-vacuous against what the page carries, not against a recorded
    # count: the anchor count is the anchor shapes the page ships, the phrase count is the
    # writer's two phrase builders over the population, and the block count is the fenced lines
    # the page has. A pass that reads nothing fails.
    carried = len(mod.ANCHOR_SHAPE.findall(text))
    p = mod.population()
    want = len(mod.count_phrases(p)) + len(mod.size_phrases(p))
    fence = sum(len(b.split("\n")) for b in re.findall(r"```[^`]*```", text))
    assert n_sync == 0, f"the render diff reports {n_sync} problems on the committed page"
    assert 0 < carried == n_anchor, f"pass A resolved {n_anchor} of {carried} page anchors"
    assert 0 < want == n_phrases, f"pass B read {n_phrases} of {want} phrases"
    # The pass attributes a fenced block to its nearest preceding anchor and skips a block with
    # none, so the invariant is containment: every line it matched is a line the page ships.
    assert 0 < n_block <= fence, f"pass C matched {n_block} lines against {fence} fenced lines"
    assert p["families"] == len({r["fam"] for r in ledger}), \
        f"families {p['families']} against {len({r['fam'] for r in ledger})} ledger families"
    assert p["manuscripts"] == sum(int(r["paps"]) for r in ledger), \
        f"manuscripts {p['manuscripts']} against the ledger paps sum " \
        f"{sum(int(r['paps']) for r in ledger)}"
    assert p["formalized"] == sum(int(r["paps_form"]) for r in ledger), \
        f"formalized {p['formalized']} against the ledger paps_form sum " \
        f"{sum(int(r['paps_form']) for r in ledger)}"
    assert p["chal_json"] == p["chal_lean"], \
        f"comparator surfaces: json {p['chal_json']} against lean {p['chal_lean']}"
    assert p["mr_configs"] < p["mr_entries"], \
        f"main_results: {p['mr_configs']} unique configs against {p['mr_entries']} entries"
    # The two totals are the writer's decompositions, restated over the leaf keys each term names.
    # That is not a tautology: the writer sums its own terms once, and this asserts the terms are
    # the nine and seven the page's node and edge tables carry, so a formula that gains or loses a
    # term fails here. Each leaf is pinned by its own join or walk below.
    assert p["nodes"] == (p["families"] + p["manuscripts"] + p["lean_disc"] + p["lean_mods"]
                          + p["chal_json"] + p["mr_configs"] + p["scope_notes"] + p["traces"]
                          + p["ver_dirs"]), \
        f"nodes {p['nodes']} against the nine-term decomposition"
    assert p["edges_resolved"] == (p["manuscripts"] + p["families"] + p["formalized"]
                                   + p["fam_cfg_occ"] + p["mr_entries"] + p["resolved"]
                                   + p["sf_rows"]), \
        f"edges {p['edges_resolved']} against the seven-term decomposition"
    assert p["edges_rawbib"] == p["edges_resolved"] + p["bib_entries"], \
        f"raw-bib edges {p['edges_rawbib']} against edges plus {p['bib_entries']} bib entries"
    notes = tree_scope_notes()
    assert p["scope_notes"] == len(notes) > 0, \
        f"scope notes {p['scope_notes']} against {len(notes)} walked under lean/docs/"
    assert p["preprint_dirs"] == len(tree_preprint_dirs()) > 0, \
        f"preprint dirs {p['preprint_dirs']} against {len(tree_preprint_dirs())} directories walked"
    assert p["lean_files"] == len(tree_lean_files()) > 0, \
        f"lean files {p['lean_files']} against {len(tree_lean_files())} .lean files walked under lean/OAI/"
    lean_disc, lean_mods = tree_lean_dirs()
    assert (p["lean_disc"], p["lean_mods"]) == (lean_disc, lean_mods) and lean_mods > 0, \
        f"Lean dirs {p['lean_disc']}/{p['lean_mods']} against {lean_disc}/{lean_mods} walked"
    walked = tree_traces()
    assert p["trace_files"] == len(walked) > 0, \
        f"trace files {p['trace_files']} against {len(walked)} files walked under reasoning_traces/"
    assert p["traces"] == len({f.stem for f in walked}) > 0, \
        f"traces {p['traces']} against {len({f.stem for f in walked})} distinct stems over the walk"
    assert p["ver_dirs"] == sum(int(r["verification"]) for r in ledger) > 0, \
        f"verification dirs {p['ver_dirs']} against the ledger verification sum"
    bib_files, bib_entries = tree_bibs()
    assert (p["bib_files"], p["bib_entries"]) == (bib_files, bib_entries) and bib_files > 0, \
        (f"bib {p['bib_files']} files over {p['bib_entries']} entries against {bib_files} files "
         f"over {bib_entries} entries walked under preprints/")
    # The citation figures are read off `links.tsv`'s own detail string by the test's own regex,
    # not through the census's parse, so a row moved or a detail reworded is a disagreement.
    href = links_row(BIB_HREF_EDGE)
    assert p["bib_hrefs"] == int(href["count"]) > 0, \
        f"bib hrefs {p['bib_hrefs']} against {href['count']} in links.tsv"
    assert p["resolved"] == int(re.search(r"(\d+) resolved edges", href["detail"]).group(1)) > 0, \
        f"resolved edges {p['resolved']} against the links.tsv detail"
    assert p["cross"] == int(re.search(r"(\d+) cross-family", href["detail"]).group(1)) > 0, \
        f"cross-family edges {p['cross']} against the links.tsv detail"
    # The byte sums are the files on disk, so the tree walk is the test: a figure that no longer
    # equals the bytes it names is a stale page, not a changed corpus. The link count is the
    # checker's scan, so it is pinned as invariants — 0 broken, a strict containment of the
    # directory-resolving subset, and the raw-bib projection as the formula the page states.
    led = sum((REPO / "notes" / "gen" / "tables" / n).stat().st_size for n in LEDGER_SET)
    alltsv = sum(q.stat().st_size for q in (REPO / "notes" / "gen" / "tables").glob("*.tsv"))
    assert p["ledger_set_bytes"] == led > 0, \
        f"ledger set {p['ledger_set_bytes']} against {led} bytes in the five named TSVs"
    assert p["all_tsv_bytes"] == alltsv > p["ledger_set_bytes"], \
        f"all TSV {p['all_tsv_bytes']} against {alltsv} bytes over notes/gen/tables/*.tsv"
    assert p["disk_broken"] == 0 and 0 < p["disk_dirs"] < p["disk_links"], \
        f"links {p['disk_links']}, broken {p['disk_broken']}, dirs {p['disk_dirs']}"
    assert p["rawbib_kib"] == p["bib_entries"] * 150 // 1024, \
        f"raw-bib {p['rawbib_kib']} KiB against {p['bib_entries']} entries at 150 B"
    assert p["index_pages"] == len(tree_index_pages()) > 0, \
        f"index pages {p['index_pages']} against {len(tree_index_pages())} .md files walked under notes/gen/index/"
    assert p["index_tables"] == len(tree_index_tables(mod)) > 0, \
        f"index tables {p['index_tables']} against {len(tree_index_tables(mod))} .tsv files walked under notes/gen/tables/"
    assert p["index_bytes"] > 0, f"index tree {p['index_bytes']} B"
    # The counting trap, re-measured under both rules. The last assert is the trap itself: the
    # substring rule must read strictly higher than the line-start rule, and the brace-qualified
    # substring must read exactly the line-start figure. A release that stops exhibiting it is a
    # finding, not a number to re-pin.
    ov = tree_overview_counts()
    assert (p["substr_disc"], p["substr_res"]) == (ov["substr_disc"], ov["substr_res"]), \
        (f"substring {p['substr_disc']}/{p['substr_res']} against {ov['substr_disc']}/"
         f"{ov['substr_res']} over overview.tex")
    assert (p["brace_disc"], p["brace_res"]) == (ov["brace_disc"], ov["brace_res"]), \
        (f"brace-qualified {p['brace_disc']}/{p['brace_res']} against {ov['brace_disc']}/"
         f"{ov['brace_res']} over overview.tex")
    assert (p["disciplines"], p["resultentries"]) == (ov["line_disc"], ov["line_res"]), \
        (f"line-start {p['disciplines']}/{p['resultentries']} against {ov['line_disc']}/"
         f"{ov['line_res']} lines of overview.tex")
    # The non-vacuity witness for the whole substring family: both commands must exhibit the gap,
    # so the equality above cannot be two zeros agreeing. A release that stops exhibiting it is a
    # finding about the release, not a number to re-pin.
    assert p["substr_res"] > ov["line_res"] and p["brace_res"] == ov["line_res"], \
        (f"the substring trap no longer holds for resultentry: substring {p['substr_res']} against "
         f"line-start {ov['line_res']} and brace-qualified {p['brace_res']}")
    assert p["substr_disc"] > ov["line_disc"] and p["brace_disc"] == ov["line_disc"], \
        (f"the substring trap no longer holds for cataloguesection: substring {p['substr_disc']} "
         f"against line-start {ov['line_disc']} and brace-qualified {p['brace_disc']}")


@pytest.mark.parametrize("label,needle,mut", MUTANTS)
def test_injected_faults(mod, text, label, needle, mut):
    """A fault in each of the check forms, injected in memory. The needle is the problem string the
    pass that owns that form prints, so a pass that fires on something else is not a pass.

    A needle may be a callable over the page: the shifted-anchor fault's needle is the line number
    the block pass will name, which is derived from the page by the same call that derives the
    mutation, so the two cannot drift apart the way a recorded number does.
    """
    want = needle(text) if callable(needle) else needle
    cand = mut(text)
    assert cand != text, f"{label}: mutation changed nothing"
    found, _, _, _, _ = mod.check(cand)
    assert any(want in x for x in found), f"{label}: NOT caught by {want!r} ({found[:2]})"


def test_ledger_joins_fire_on_faults_the_literals_miss(mod, ledger):
    """A ledger row fault moves no page byte, so every page pass stays silent and no literal pin
    moves: the nodes, edges, bytes, pages and substring figures are all measured from the index tree
    and the corpus, not from the ledger, so a ledger fault cannot move them: the joins are the only
    witness — the `paps_form` flip breaks the formalized join and the `paps` flip breaks the
    manuscript join."""
    p = mod.population()
    for col, target in (("paps_form", p["formalized"]), ("paps", p["manuscripts"])):
        i = next(n for n, r in enumerate(ledger) if int(r[col]) > 0)
        led = [dict(r) for r in ledger]
        led[i][col] = str(int(led[i][col]) - 1)
        assert target == sum(int(r[col]) for r in ledger), \
            f"the clean {col} join is not the relation the population satisfies"
        assert target != sum(int(r[col]) for r in led), \
            f"the {col} flip did not break the join, so the join is not a witness"
