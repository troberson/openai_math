#!/usr/bin/env python3
"""Verify every count and quotation in notes/gen/reports/findings.md. Writes nothing.

The page is a synthesis, so its claims arrive in three kinds and each needs a different check:

  Pass A (sources)   - the Sources table names files that exist, declares the line count they have,
                       every row is cited, and the body's [Sn] markers are contiguous and in
                       first-use order.
  Pass B (quotes)    - every quotation adjacent to a line anchor must appear, markup aside, on the
                       lines it cites. An anchor proves a line exists; it proves nothing about text.
  Pass C (ledger)    - the ledger counts are re-derived by importing build_catalog's parse functions
                       and rebuilding every row. main() is never called: it writes notes/gen/tables/catalog.tsv.
  Pass D (tables)    - the TSV and on-disk counts are re-measured from the shipped files.
  Pass E (reports)   - the fast extractors run as subprocesses; each report line the page quotes must
                       read the same in the report and in the page.
  Pass F (records)   - a count quoted from a record must appear in that record. This proves the page
                       cites the measurement, not that the measurement is right.
  Pass G (closing)   - the page closes with a "Not checked" section and carries no preamble, per the
                       repo rules.

The self-tests live in `notes/scripts/tests/test_findings.py`: six injected faults, one per check form
the page uses, run through pytest. `main()` reads no argv, so `--mutant` is inert. A corrupted
quotation, a real quotation cited to the neighbouring line, a fabricated quotation, a moved ledger
count, a deleted Sources row, and an aged Sources line count, each asserted against the pass that owns
it. Every fault is built from a real quotation, marker, count phrase, row and line count in the page as
committed, and each is injected in memory, so no fault touches a tracked file. The checker measures;
the test file injects.

Usage: python3 notes/scripts/verify_findings.py
"""
import re
import subprocess
import sys
from collections import Counter
from functools import cache
from pathlib import Path

import extract_scope_notes as esn
import extract_subfinding_pairs as ep
import extract_citations as ec
import extract_formalization_deps as efd
import extract_verification_dirs as evd
import measure_proof_density as mpd
import check_index_links as CL
import compare_abstracts as ca
import extract_named_results as enr
import extract_t0_chains as t0c
import measure_names as mn
import verify_subfinding_pairs as SP
from catlib import yaml as Y
from catlib.ledger import (
    counterex_broad,
    resolves_named,
    shapes_of,
    tier_of,
    versions_of,
)
from catlib.overview import parse_contents, parse_overview
from catlib.paths import (
    COMPARATOR_DIR,
    INDEX_DIR,
    NOTES,
    PREPRINTS,
    REASONING_TRACES,
    ROOT,
    SCRIPTS,
    SUMMARIES_DIR,
)
from catlib.text import first_group, strip_markup
from catlib.tsv import read_rows

PAGE = NOTES / "gen" / "reports" / "findings.md"
TRACES = REASONING_TRACES
INDEX = INDEX_DIR

SRCROW = re.compile(r"^\|\s*(S\d+)\s*\|\s*\[`([^`]+)`\]\(([^)]+)\)\s*\|\s*(\d+)\s*\|\s*(.+?)\s*\|\s*$")
MARKER = re.compile(r"\[S(\d+)(?::(\d+)(?:[–-](\d+))?)?\]")
# A quotation is a typographic/straight-quoted run or a backticked code span.
SPAN = re.compile(r"[“\"]([^”\"]{8,})[”\"]|`([^`]{8,})`")
# Scanned separately in Pass B: a code-span match can swallow a quotation that opens inside it
# (`` `sorry` … "zero of … `lean/OAI/` …" ``), so the two forms cannot share one alternation.
QUOTE = re.compile(r"[“\"]([^”\"]{8,})[”\"]")
CODE = re.compile(r"`([^`]{8,})`")
PRE_GAP, POST_GAP = 2, 12  # adjacency windows around a marker


@cache
def s12_figures():
    """The coverage-signal figure the findings page quotes from the t0-chains record, measured from
    the t0-chains population. The checker does not carry it: a carried figure goes stale the day a
    summary page lands for one of the 27 second-pass families, which is exactly what happened when
    the batch of 70 landed pages for 5 of them.
    """
    v = t0c.population()
    return [f"**{len(v['zero_signal'])}** of the {len(v['pop'])}", "`verification = 2`",
            (f"**{len(v['pop'])}** families carrying "
             f"**{sum(int(r['paps']) for r in v['rows'].values() if r['fam'] in v['pop'])}** manuscripts")]


@cache
def s25_figures():
    """The figures the findings page quotes from the pairing page, measured from the pairing rule and
    the page's own blocks. The checker does not carry them: a carried figure goes stale the day the
    population grows, which is exactly what happened when band 1 was added.
    """
    v = ep.population()
    pop = v["pop"]
    mss = sum(v["counts"][f] for f in pop)
    blocks = SP.parse_page(SP.PAGE.read_text(encoding="utf-8"), [])
    clause = sum(1 for b in blocks for p in b["pairs"] if p["kind"] == "clause" and p["target"])
    head = sum(1 for b in blocks for p in b["pairs"] if p["kind"] == "main" and p["target"])
    unmatched = sum(1 for b in blocks for p in b["pairs"] if p["kind"] == "clause" and not p["target"])
    claimed = sum(len(b["claimed"]) for b in blocks)
    unclaimed = sum(len(b["unclaimed"]) for b in blocks)
    return [str(claimed), str(unclaimed), str(clause), str(head), str(unmatched),
            str(len(pop)), str(mss), "10"]


@cache
def s5_figures():
    """The scope-exclusion counts the findings page quotes from the S5 record."""
    from render_reports import scope_exclusions_population
    p = scope_exclusions_population()
    return [f"{p['excl']} of {p['notes']} sections state at least one exclusion",
            f"{p['quotes']} exclusion",
            f"{p['none']} state none"]


@cache
def s13_figures():
    """The links counts the findings page quotes from the links record, measured from links.tsv.
    The checker does not carry them: a carried figure goes stale the day the corpus grows.
    """
    rows = read_rows(ROOT / "notes/gen/tables/links.tsv")

    def find(edge):
        return next(r for r in rows if r["edge"] == edge)

    bib = find("manuscript->corpus manuscript (bib href)")
    s2c = find("scope note->comparator statement")
    return [
        bib["count"],
        re.search(r"(\d+) resolved edges", bib["detail"]).group(1),
        re.search(r"(\d+) cross-family", bib["detail"]).group(1),
        re.search(r"over (\d+) of", bib["detail"]).group(1),
        s2c["count"],
        re.search(r"(\d+) distinct configs", s2c["detail"]).group(1),
    ]


@cache
def s16_figures():
    """The counterexample-crosscheck figures the findings page quotes in bold: the population size,
    the families with at least one `main_results` entry, and the families with none. Measured from
    the crosscheck verifier's own population rather than carried — a carried figure goes stale the
    day a family changes tier or gains an entry, which is what moved 109 into the population and
    left '**28**' and '**19**' naming no family at all.
    """
    from verify_counterexample_crosscheck import population
    v = population()
    return [f"**{len(v['pop'])}**", f"**{v['with_entry']}**", f"**{v['no_entry']}**"]


@cache
def s26_figures():
    """The sources counts the findings page quotes from the sources record, measured from sources.tsv.
    The checker does not carry them: a carried figure goes stale the day a manuscript lands.
    """
    rows = read_rows(ROOT / "notes/gen/tables/sources.tsv")
    roots = sum(int(r["roots"]) for r in rows)
    proofs = sum(int(r["proofs"]) for r in rows)
    return [f"{roots}", f"{len(list(PREPRINTS.iterdir()))}", f"{proofs:,}"]


@cache
def s28_figures():
    """The dependency-drift patch figures the findings page quotes from the drift record: the patch
    line total, the `diff --git` hunk count, and the density. Measured from formalization-deps.tsv,
    the patch files it names, and the Lean tree. The checker does not carry them: a carried figure
    goes stale the day a patch is added, which is what moved the total off '160,187' and the hunks
    off '734'.
    """
    rows = read_rows(ROOT / "notes/gen/tables/formalization-deps.tsv")
    total = sum(int(r["patch_lines"]) for r in rows if r["patch_lines"])
    hunks = sum(
        sum(1 for ln in (ROOT / "lean/patches" / r["patch_file"])
            .read_text(encoding="utf-8", errors="replace").splitlines()
            if ln.startswith("diff --git "))
        for r in rows if r["patch_file"] != "none")
    src_files = len(list((ROOT / "lean/OAI").rglob("*.lean")))
    return [f"{total:,}", f"{hunks:,}", f"{total / src_files:.1f}"]


@cache
def s9_figures():
    """The abstracts comparison count the findings page quotes: how many families
    disagree with the overview on at least one shape. The checker does not carry it.
    """
    m = ca.measure()
    return [str(len(m["fam_shape_dis"]))]


@cache
def s20_figures():
    """The named-results headline count and target-title count the findings page
    quotes. The checker does not carry them.
    """
    p = enr.population()
    return [f"{p['begins']:,}", f"**{len(p['tgt'])}**"]


@cache
def s23_figures():
    """The name-layer counts the findings page quotes: measured keys, subject,
    citation-only, and family-name edges (subject-role fams sum). The checker
    does not carry them.
    """
    names, _ = mn.measure()
    subject = sum(1 for d in names if d["role"] == "subject")
    edges = sum(len(d.get("fams", [])) for d in names if d["role"] == "subject")
    return [f"{len(names):,}", str(subject), f"{len(names) - subject:,}", f"{edges:,}"]

@cache
def s14_figures():
    """The verification-bundle entry-point counts the findings page quotes
    from the S14 record.
    """
    p = evd.population()
    return [f"{p['bundles']} dirs over {p['families']} families",
            f"{p['no_readme']} of {p['bundles']}",
            f"{p['ship_readme']} ship"]


@cache
def s29_figures():
    """The import-count and file-count figures the findings page quotes
    from the S29 record.
    """
    p = efd.population()
    f = lambda n: f"{n:,}"
    return [f(p["oai"]), f(p["mathlib"]),
            f(p["whole_oai"]), f(p["whole_mathlib"]),
            f(p["whole_files"])]


@cache
def s18_figures():
    """The proof-density median values the findings page quotes from the S18 record.

    Returns the individual tier medians as they appear in the record's table cells.
    """
    m = mpd.population()["medians"]
    out = []
    for label in ("proofs per manuscript", "proofs per statement", "tex KB per manuscript (size control)"):
        places = 1 if "KB" in label else (3 if "statement" in label else 1)
        for tier in ("T0", "T2", "T3"):
            out.append(f"{m[label][tier]:.{places}f}")
    out.append("No ledger column")
    return out


@cache
def s21_figures():
    """The citations pair-threshold and no-.bib counts the findings page quotes
    from the citations record. The checker does not carry them.
    """
    p = ec.population()
    return [f"{p['pairs5_cross']} of {p['pairs5_total']}", f"{p['pairs10_cross']} of {p['pairs10_total']}", str(p["no_bib"])]


@cache
def s27_figures():
    """The index-link scan the findings page quotes from the link-check record, re-measured here.

    The checker does not carry them: a carried figure goes stale the day the index tree grows, which
    is exactly what happened when the merge took the tree from 1,033 pages to 1,044 and the links
    from 66,109 to 68,671 while this entry still named the old pair.

    The page count is a tree walk rather than the scan's distinct-page set, because four rendered
    pages carry no link at all — the two figures are different measurements and must stay separate.
    """
    links = CL.check_index()
    pages = len(list((ROOT / "notes" / "gen" / "index").rglob("*.md")))
    return [f"{pages:,}", f"{len(links):,}"]


# Counts the page takes from a record rather than re-measuring. Each must appear in that record.
RECORD = {
    "S5": [*s5_figures()],
    "S6": ["233", "94", "144"],
    "S7": ["74", "44", "30", "348", "339", "355", "004"],
    "S8": ["Five families are genuinely conditional", "122,458"],
    "S9": ["0.236", "89", "127", "153", *s9_figures()],
    "S11": ["| C | 16 | 29 |", "| R | 46 | 85 |", "| B | 27 | 54 |", "| K | 8 | 20 |",
            "| U | 12 | 17 |", "| O | 2 | 5 |", "| N | 19 | 34 |", "**130** | **244**",
            "86 of these 130", "21 of these 130", "547 of 719", "44 families",
            "134 manuscripts", "93 families, 121 manuscripts", "21 families",
            "34 manuscripts", "the whole body of evidence"],
    "S12": s12_figures(),
    "S13": ["417", "500", "14", "not** typed", *s13_figures()],
    "S14": [*s14_figures(),
            "finite-arithmetic certificate", "counts 4 `INPUTS.md`",
            "counts 2 `verification/COVERAGE.md`"],
    "S16": s16_figures(),
    "S18": [*s18_figures()],
    "S20": ["1,609", "271", "101", *s20_figures()],
    "S21": [*s21_figures()],
    "S23": ["232", *s23_figures()],
    "S24": ["92", "978"],
    "S25": s25_figures(),
    "S26": ["719", "21,288", "21,203", "717", "5", *s26_figures()],
    "S27": [*s27_figures()],
    "S28": ["v4.34.1", *s28_figures()],
    "S29": [*s29_figures()],
    "S31": ["139", "60", "64", "11", "42", "84", "13", "145",
            "the assistant's training-data prior, not a literature survey"],
}

# (script, report line the page relies on, the page's rendering of it)
REPORTS = [
    ("extract_scope_notes.py",
     f"narrow list: {esn.population()['narrow_phrases']} phrases, {esn.population()['narrow_hits']} of {esn.population()['total_docs']} docs hit",
     f"the {esn.population()['narrow_phrases']}-phrase narrow list hits **{esn.population()['narrow_hits']}** of {esn.population()['total_docs']}"),
    ("extract_scope_notes.py",
     f"broad list: {esn.population()['broad_phrases']} phrases, {esn.population()['broad_hits']} of {esn.population()['total_docs']} docs hit",
     f"the {esn.population()['broad_phrases']}-phrase broad list hits **{esn.population()['broad_hits']}**"),
    ("extract_subfinding_pairs.py",
     (f"POPULATION {len(ep.population()['pop'])} families, "
      f"{sum(ep.population()['counts'][f] for f in ep.population()['pop'])} manuscripts"),
     (f"**{len(ep.population()['pop'])} families over "
      f"{sum(ep.population()['counts'][f] for f in ep.population()['pop'])} manuscripts**")),
    ("measure_proof_density.py",
     f"proofs per manuscript    counterex_broad  n={mpd.population()['n']:3d} AUC={mpd.population()['auc']:.3f} p={mpd.population()['p']}",
     f"AUC **{mpd.population()['auc']:.3f}**, p **{mpd.population()['p']}**"),
    ("extract_citations.py",
     f"pairs sharing >=5 titles: {ec.population()['pairs5_total']}  same-family {ec.population()['pairs5_samfam']}  cross-discipline {ec.population()['pairs5_cross']}",
     f"{ec.population()['pairs5_cross']} of {ec.population()['pairs5_total']} pairs at ≥5 shared titles cross a discipline boundary"),
    ("extract_citations.py",
     f"pairs sharing >=10 titles: {ec.population()['pairs10_total']}  same-family {ec.population()['pairs10_samfam']}  cross-discipline {ec.population()['pairs10_cross']}",
     f"{ec.population()['pairs10_cross']} of {ec.population()['pairs10_total']} at ≥10"),
    ("extract_citations.py",
     f"listed manuscripts with no .bib: {ec.population()['no_bib']} of {ec.population()['manuscripts']}",
     f"blind to **{ec.population()['no_bib']}** of {ec.population()['manuscripts']} manuscripts"),
]


def tsv(rel):
    return read_rows(ROOT / rel)


@cache
def run(script):
    """One extractor's stdout, cached per process. cwd is notes/scripts so its sibling imports resolve.

    Every script in `REPORTS` is report-only, so a second call in the same process cannot see a
    different stdout; the cache is what keeps a multi-`check()` run (the self-tests' clean page plus
    each fault) from paying the five subprocesses once per call.
    """
    r = subprocess.run([sys.executable, str(SCRIPTS / script)], cwd=SCRIPTS,
                       capture_output=True, text=True, timeout=300, check=False)  # nonzero exits are the finding
    return r.stdout


def ledger():
    """Every catalog.tsv row rebuilt from the shipped files, exactly as build_catalog builds it.

    main() is never called because it writes notes/gen/tables/catalog.tsv; the row construction below is a
    copy of it, so a page count is checked against the generator's own rules, not against a
    paraphrase of them — the rules being catlib's, which the generator itself uses.
    """
    _order, fams = parse_overview()
    fam_paps = parse_contents()
    sources, main_results = Y.parse_yaml()
    docs = Y.parse_docs()
    trace_by_fam, trace_unlisted = Y.parse_traces()
    ver_dirs = {p.parent.name for p in PREPRINTS.glob("*/verification")}
    inputs_dirs = {p.parent.name for p in PREPRINTS.glob("*/INPUTS.md")}
    covmd_dirs = {p.parent.parent.name for p in PREPRINTS.glob("*/verification/COVERAGE.md")}
    summary_fams = {p.name[:3] for p in SUMMARIES_DIR.glob("*.md")
                    if re.match(r"^\d{3}-", p.name)}
    rows = {}
    for fam in sorted(fams):
        info = fams[fam]
        all_paths = sorted(set(fam_paps.get(fam, [])) | set(info["tex_paps"]))
        d = docs.get(fam)
        cfgs = d["configs"] if d else []
        in_main = [c for c in cfgs if c in main_results]
        shapes = shapes_of(info["abstract"])
        dirs = {Path(p).parts[-2] for p in all_paths}
        rows[fam] = {
            "tier": tier_of(bool(in_main), bool(cfgs), bool(d)),
            "paps": len(all_paths),
            "paps_form": sum(1 for p in all_paths if p in sources),
            "chal": len(cfgs),
            "mainres": len(in_main),
            "scope": 1 if d else 0,
            "verification": sum(1 for x in dirs if x in ver_dirs),
            "inputs": sum(1 for x in dirs if x in inputs_dirs),
            "covmd": sum(1 for x in dirs if x in covmd_dirs),
            "trace": bool(trace_by_fam.get(fam)),
            "shapes": shapes,
            "conditional": 1 if "conditional" in shapes else 0,
            "named": resolves_named(info["title"], info["abstract"]),
            "cxbroad": counterex_broad(info["title"], info["abstract"]),
            "companion": 1 if re.search(r"\bcompanion", info["abstract"], re.IGNORECASE) else 0,
            "versions": versions_of(all_paths),
            "summary": 1 if fam in summary_fams else 0,
            "paths": all_paths,
        }
    traces = sum(len(v) for v in trace_by_fam.values())
    return rows, traces, set(main_results), ver_dirs, len(inputs_dirs), len(covmd_dirs), \
        len(trace_unlisted), sum(main_results.values()), len(main_results)


def measured():
    """Every number the page states that this repo can re-measure right now."""
    (rows, trace_count, configs, ver_dirs, vinputs, vcov, _trace_extra,
     mainres_entries, mainres_configs) = ledger()
    fams = len(rows)
    tier = Counter(r["tier"] for r in rows.values())
    shapes = Counter(s for r in rows.values() for s in r["shapes"])
    t0 = {f: r for f, r in rows.items() if r["tier"] == "T0"}
    named = {f for f, r in rows.items() if r["named"]}
    res = {f for f, r in rows.items() if "resolution" in r["shapes"]}
    cx = {f for f, r in rows.items() if r["cxbroad"]}
    cxtag = {f for f, r in rows.items() if "counterexample" in r["shapes"]}
    def by_tier(s):
        return Counter(rows[f]["tier"] for f in s)

    sub = tsv("notes/gen/tables/subfindings.tsv")
    mss_rows = [r for r in sub if r["kind"] == "manuscript"]
    comp_rows = [r for r in sub if r["kind"] == "comparator-link"]
    src, links = tsv("notes/gen/tables/sources.tsv"), tsv("notes/gen/tables/links.tsv")
    topics, deps = tsv("notes/data/topics.tsv"), tsv("notes/gen/tables/formalization-deps.tsv")
    standing = tsv("notes/data/conjecture-standing.tsv")
    lk = {r["edge"]: r for r in links}
    bib = lk["manuscript->corpus manuscript (bib href)"]["detail"]

    files = sorted(COMPARATOR_DIR.glob("*.lean"))
    sorries = [p.read_text(encoding="utf-8", errors="replace").count("sorry") for p in files]
    bundles = sorted(d for d in (ROOT / "preprints").glob("*/verification"))
    topic_edges = tsv("notes/gen/tables/family-topic.tsv")

    # The disk link scan is the source of the page's index-link figure, so it is measured here
    # rather than written as a literal the page has to stay in step with by hand.
    ci = run("check_index_links.py")
    disk_links = int(first_group(r"links extracted\s+(\d+)", ci) or 0)
    disk_broken = int(first_group(r"broken links\s+(\d+)", ci) or 0)

    # The yaml `sources:` list is the only place the release names a formalized manuscript, so the
    # gap between it and the overview's own manuscript list is measured, not quoted.
    yaml_paths = Y.parse_yaml()[0]
    listed = {p for r in rows.values() for p in r["paths"]}
    yaml_extra = sorted(p for p in yaml_paths if p not in listed)

    # Cross-family citation count comes from the links table's own detail field.
    bib_cross = int(first_group(r"(\d+) cross-family", bib) or 0)

    return {
        "fams": fams,
        "cols": len(tsv("notes/gen/tables/catalog.tsv")[0]),
        "tier": tier,
        "shapes": shapes,
        "ge3": sum(1 for r in rows.values() if len(r["shapes"]) >= 3),
        "noshape": sum(1 for r in rows.values() if not r["shapes"]),
        "named": len(named),
        "named_tier": by_tier(named),
        "cx": len(cx),
        "cx_tier": by_tier(cx),
        "cx_mss": sum(1 for r in mss_rows if r["fam"] in cx),
        "union": len(named | res),
        "inter": len(named & res),
        "tagonly": sorted(res - named),
        "colonly": sorted(named - res),
        "cx_tagonly": len(cxtag - cx),
        "cx_flagonly": len(cx - cxtag),
        "cond": sorted(f for f, r in rows.items() if r["conditional"]),
        "mss": sum(r["paps"] for r in rows.values()),
        "form": sum(r["paps_form"] for r in rows.values()),
        "scope": sum(1 for r in rows.values() if r["scope"]),
        "chal": sum(r["chal"] for r in rows.values()),
        "mainres": sum(r["mainres"] for r in rows.values()),
        "configs": len(configs),
        "mainres_fams": sum(1 for r in rows.values() if r["mainres"]),
        "mainres_entries": mainres_entries,
        "mainres_configs": mainres_configs,
        "form_fams": sum(1 for r in rows.values() if r["paps_form"]),
        "fam_diff": sorted({f for f, r in rows.items() if r["mainres"]} -
                           {f for f, r in rows.items() if r["paps_form"]}),
        "yaml_paths": len(yaml_paths),
        "yaml_extra": len(yaml_extra),
        "yaml_extra_name": " ".join(Path(p).parent.name for p in yaml_extra),
        "traces": trace_count,
        "sumfam": sum(1 for r in rows.values() if r["summary"]),
        "summss": sum(r["paps"] for r in rows.values() if r["summary"]),
        "t0": len(t0),
        "t0_mss": sum(r["paps"] for r in t0.values()),
        "t0_named": sum(1 for r in t0.values() if r["named"]),
        "t0_cx": sum(1 for r in t0.values() if r["cxbroad"]),
        "t0_two": sum(1 for r in t0.values() if r["paps"] == 2),
        "unform": sum(r["paps"] - r["paps_form"] for r in rows.values()),
        "companion": sum(1 for r in rows.values() if r["companion"]),
        "versions": sum(1 for r in rows.values() if r["versions"]),
        "proofs": sum(int(r["proofs"]) for r in src),
        "thms": sum(int(r["thms"]) for r in src),
        "comp_rows": len(comp_rows),
        "standing": len(standing),
        "terms": len(topics),
        "assign": sum(int(r["fams"]) for r in topics),
        "nohit": sum(1 for r in topics if int(r["fams"]) == 0),
        "uncovered": fams - len({r["fam"] for r in topic_edges}),
        "pins": sum(1 for r in deps if r["lakefile_declared"] == "y"),
        "patches": sum(1 for r in deps if r["patch_file"] not in ("", "none")),
        "patch_lines": sum(int(r["patch_lines"]) for r in deps if r["patch_lines"]),
        "scope_pairs": int(first_group(r"(\d+) \(config, family\) pairs",
                                       lk["scope note->comparator statement"]["detail"]) or 0),
        "scope_dup": int(first_group(r"(\d+) duplicate links",
                                     lk["scope note->comparator statement"]["detail"]) or 0),
        "scope_dupdocs": int(first_group(r"inside (\d+) docs",
                                         lk["scope note->comparator statement"]["detail"]) or 0),
        "scope_shared": int(first_group(r"(\d+) configs linked by >1 family",
                                        lk["scope note->comparator statement"]["detail"]) or 0),
        "scope_configs": int(first_group(r"(\d+) distinct configs",
                                         lk["scope note->comparator statement"]["detail"]) or 0),
        "bib_edges": int(first_group(r"(\d+) resolved edges", bib) or 0),
        "bib_fams": int(first_group(r"over (\d+) of \d+ families", bib) or 0),
        "bib_cross": bib_cross,
        "chal_files": len(files),
        "sorry_total": sum(sorries),
        "sorry_files": sum(1 for c in sorries if c),
        "vdirs": len(bundles),
        "vfams": sum(1 for r in rows.values()
                     if {Path(p).parts[-2] for p in r["paths"]} & ver_dirs),
        "vinputs": vinputs,
        "vcov": vcov,
        "trace_files": len([p for p in TRACES.iterdir() if p.is_file()]),
        "index_pages": len(list(INDEX.rglob("*.md"))),
        "disk_links": disk_links,
        "disk_broken": disk_broken,
    }


def needles(m):
    """Every count phrase the page must carry, built from the re-measured values."""
    t, sh, nt, ct = m["tier"], m["shapes"], m["named_tier"], m["cx_tier"]
    return [
        f"{m['fams']} rows over {m['cols']} columns",
        f"T3 {t['T3']} · T2 {t['T2']} · T1 {t['T1']} · T0 {t['T0']}.",
        ("uniform {uniform} · resolution {resolution} · bound {bound} · counterexample "
         "{counterexample} · partial {partial} · classification {classification} · density {density}"
         " · conditional {conditional} · undecidability {undecidability}").format(**sh),
        f"**{m['ge3']} families match ≥3 shapes and {m['noshape']} match none**",
        (f"flags **{m['named']}** families (T3 {nt['T3']} · T2 {nt['T2']} · T1 {nt['T1']} "
         f"· T0 {nt['T0']})"),
        (f"flags **{m['cx']}** (T3 {ct['T3']} · T2 {ct['T2']} · T1 {ct['T1']} · T0 {ct['T0']}) "
         f"over **{m['cx_mss']}** manuscripts"),
        (f"the union is **{m['union']}**, the intersection **{m['inter']}**, the tag-only set "
         f"**{len(m['tagonly'])}** (`{' '.join(m['tagonly'])}`), and the column-only set "
         f"**{len(m['colonly'])}**"),
        f"the tag-only set is **{m['cx_tagonly']}** and the flag-only set is **{m['cx_flagonly']}**",
        " — " + ", ".join(m["cond"]) + ".",
        (f"**{m['form']}** of {m['mss']} manuscripts formalized, **{m['scope']}** scope notes, "
         f"**{m['chal']}** comparator challenges, **{m['mainres_entries']}** `main_results` entries over "
         f"**{m['mainres_configs']}** unique configs reaching **{m['mainres_fams']}** families"),
        f"all {m['scope']} scope notes link at least one config",
        (f"**{m['form_fams']}** families have a formalized manuscript and **{m['mainres_fams']}** "
         f"have a `main_results` entry; the difference is **{len(m['fam_diff'])}** family "
         f"(`{' '.join(m['fam_diff'])}`)"),
        (f"the yaml `sources:` list carries **{m['yaml_paths']}** paths, **{m['yaml_extra']}** of "
         f"them not listed by any family (`{m['yaml_extra_name']}`)"),
        f"The {m['t0']} T0 families carry **{m['t0_mss']}** manuscripts",
        f"flags **{m['t0_named']} of {m['t0']}**",
        f"`counterex_broad` **{m['t0_cx']} of {m['t0']}**",
        f"{m['unform']} of {m['mss']} manuscripts are unformalized",
        f"Within T0, **{m['t0_two']}** families ship exactly two manuscripts",
        (f"The {m['chal_files']} `lean/ComparatorChallenges/*.lean` files carry "
         f"**{m['sorry_total']}** `sorry` occurrences, {m['sorry_files']} of them at least one"),
        (f"**{m['vdirs']}** bundles over **{m['vfams']}** families; **{m['vinputs']}** ship "
         f"`INPUTS.md`, **{m['vcov']}** ship `COVERAGE.md`"),
        f"**{m['traces']}** reasoning traces",
        f"shipping in {m['trace_files']} files",
        (f"**{m['sumfam']}** of {m['fams']} families have a summary page, covering "
         f"**{m['summss']}** manuscripts"),
        (f"**{m['terms']}** terms carry **{m['assign']}** assignments over the {m['fams']} families, "
         f"**{m['uncovered']}** families are uncovered, and **{m['nohit']}** terms have no hit"),
        f"Proof environments total **{m['proofs']:,}**; statement environments total **{m['thms']:,}**",
        f"the comparator-table figure **{m['comp_rows']}**",
        f"carries **{m['standing']}** rows",
        (f"**{m['pins']}** declared library pins, **{m['patches']}** patches over "
         f"**{m['patch_lines']:,}** lines"),
        (f"**{m['index_pages']:,}** pages carry **{m['disk_links']:,}** links with "
        f"**{m['disk_broken']}** broken"),
        (f"the {m['scope_pairs']} (config, family) pairs sit over {m['scope_configs']} distinct "
         f"configs — {m['scope_dup']} are the same config linked twice inside one doc "
         f"({m['scope_dupdocs']} docs) and {m['scope_shared']} configs are linked by more than "
         f"one family's doc, so a per-family set() reports configs, not link rows"),
        (f"**{m['bib_edges']}** manuscript→manuscript edges over **{m['bib_fams']}** of "
         f"{m['fams']} families, **{m['bib_cross']}** crossing"),
    ]


def sources_rows(lines):
    table = {}
    for ln in lines:
        m = SRCROW.match(ln)
        if m:
            table[m.group(1)] = (m.group(2), m.group(3), int(m.group(4)))
    return table


def check(page):
    """Every problem found in the page. Empty list means the page is clean."""
    problems = []
    lines = page.splitlines()
    flat = re.sub(r"\s+", " ", page)
    body = page.split("## Sources")[0]

    # Pass A - the Sources table.
    table = sources_rows(lines)
    if not table:
        problems.append("no Sources table rows parsed")
    ids = sorted(int(k[1:]) for k in table)
    if ids and ids != list(range(1, len(ids) + 1)):
        problems.append(f"Sources ids are not contiguous S1..S{len(ids)}")
    first_use = []
    for m in MARKER.finditer(body):
        sid = f"S{m.group(1)}"
        if sid not in first_use:
            first_use.append(sid)
    if [int(s[1:]) for s in first_use] != sorted(int(s[1:]) for s in first_use):
        problems.append(f"markers are not in first-use order: {' '.join(first_use)}")
    problems.extend(f"marker {s} cites no Sources row" for s in sorted(set(first_use) - set(table)))
    problems.extend(f"Sources row {s} is never cited in the body" for s in sorted(set(table) - set(first_use)))
    for sid, (shown, link, declared) in sorted(table.items()):
        path = ROOT / shown
        if not path.is_file():
            problems.append(f"{sid}: {shown} does not exist")
            continue
        real = len(path.read_text(encoding="utf-8", errors="replace").splitlines())
        if real != declared:
            problems.append(f"{sid}: declares {declared} lines, {shown} has {real}")
        rel = (PAGE.parent / link).resolve()
        if not rel.is_file():
            problems.append(f"{sid}: link {link} does not resolve to a file")

    # Pass B - anchored quotations. A quotation is attributed to a marker only when it is adjacent:
    # ending just before it (any form) or starting just after it (code span only, the yaml form).
    checked = 0
    for m in MARKER.finditer(flat):
        if not m.group(2):
            continue
        sid, a = f"S{m.group(1)}", int(m.group(2))
        b = int(m.group(3)) if m.group(3) else a
        if sid not in table:
            continue
        path = ROOT / table[sid][0]
        if not path.is_file():
            continue
        src = path.read_text(encoding="utf-8", errors="replace").splitlines()
        if a < 1 or b > len(src):
            problems.append(f"{sid}:{a}-{b} is outside {table[sid][0]} ({len(src)} lines)")
            continue
        target = strip_markup(" ".join(src[a - 1:b]))
        cand = []
        window = flat[max(0, m.start() - 400):m.start()]
        for sp in QUOTE.finditer(window):
            if len(window) - sp.end() <= PRE_GAP:
                cand.append(sp.group(1))
        if not cand:
            for sp in CODE.finditer(flat[m.end():m.end() + 60]):
                if sp.start() <= POST_GAP:
                    cand.append(sp.group(1))
        if not cand:
            continue  # a prose citation, not a quotation
        checked += 1
        if not any(strip_markup(c) in target for c in cand):
            problems.append(f"{sid}:{a}-{b} carries no quotation found on those lines: "
                            f"{cand[-1][:60]}")
    if checked < 12:
        problems.append(f"only {checked} anchored quotations verified")

    # Passes C, D - re-measured counts must be stated as measured.
    m = measured()
    for n in needles(m):
        if n not in flat:
            problems.append(f"count not stated as measured: {n[:80]}")

    # Pass E - the extractors' own reports.
    outs = {s: run(s) for s in {s for s, _, _ in REPORTS} | {"check_index_links.py"}}
    # The disk link scan's count is read from its own report, so a scan that drifts moves
    # the required page phrase without this file carrying a number.
    n = int(first_group(r"links extracted\s+(\d+)", outs["check_index_links.py"]))
    for script, report, shown in [
            *REPORTS,
            ("check_index_links.py", f"links extracted        {n}",
             f"**{n:,}** links with **0** broken")]:
        if report not in outs[script]:
            problems.append(f"{script} report no longer reads: {report[:60]}")
        if shown not in flat:
            problems.append(f"page does not carry the {script} figure: {shown[:60]}")

    # Pass F - record-quoted counts.
    for sid, ns in RECORD.items():
        if sid not in table:
            problems.append(f"{sid} is not a Sources row")
            continue
        path = ROOT / table[sid][0]
        if not path.is_file():
            continue
        text = re.sub(r"\s+", " ", path.read_text(encoding="utf-8", errors="replace"))
        problems.extend(f"{sid} record does not contain {n!r}" for n in ns if n not in text)

    # Pass G - the closing section and the no-preamble rule.
    headings = [l for l in lines if l.startswith("## ")]
    if not headings or headings[-1].strip() != "## Not checked":
        problems.append("page does not close with a `## Not checked` section")
    after = [l for l in lines[1:] if l.strip()]
    if after and not after[0].startswith("## "):
        problems.append(f"text sits between the title and the first heading: {after[0][:50]}")

    return problems, m, len(table), checked


def main():
    page = PAGE.read_text(encoding="utf-8")
    problems, m, table, quotes = check(page)
    t = m["tier"]
    print(f"page: {PAGE.relative_to(ROOT)}")
    print(f"sources rows {table}, anchored quotations verified {quotes}")
    print(f"families {m['fams']} over {m['cols']} columns | manuscripts {m['mss']} | "
          f"formalized {m['form']} | tiers T3:{t['T3']} T2:{t['T2']} T1:{t['T1']} T0:{t['T0']}")
    print(f"resolves_named {m['named']} | counterex_broad {m['cx']} over {m['cx_mss']} manuscripts | "
          f"conditional {' '.join(m['cond'])} | companion {m['companion']} | versions {m['versions']}")
    print(f"scope notes {m['scope']} | challenges {m['chal']} | main_results "
          f"{m['mainres_entries']} entries over {m['mainres_configs']} configs reaching "
          f"{m['mainres_fams']} families")
    print(f"proofs {m['proofs']} | statements {m['thms']} | comparator rows {m['comp_rows']} | "
          f"index pages {m['index_pages']} | problems {len(problems)}")
    for p in problems:
        print(f"  {p}")
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main())
