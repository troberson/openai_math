#!/usr/bin/env python3
"""Verify notes/gen/reports/counterexample-crosscheck.md against the shipped files.

Report-only; writes nothing; runs nothing. Lean files are read as text — lake, lean, and comparator
are never invoked here, so no verdict in the page can mean "a proof was checked".

1. Population. The 28-family population, its tier split, its ledger sums, the main_results entry and
   config counts, the per-family linked-config / entry / gap counts, the carrier-typed count, and the
   stub and sorry counts are all recomputed from notes/gen/tables/catalog.tsv, overview.tex,
   lean/formalization.yaml, lean/docs/, and lean/ComparatorChallenges/. Every count phrase the page
   asserts is matched against that recomputation.
2. Anchors. Every backticked `path:line` anchor must resolve inside its file.
3. Fenced blocks. A block is attributed to the nearest preceding anchor and every block line must
   match that file at consecutive line numbers. Whitespace runs are collapsed on both sides:
   indentation in a quoted Lean or yaml line is markup, not part of the quotation.
4. Quotations. Each *"..."* quote is pinned to the anchor in its own line and must occur verbatim at
   that line — so a claim sentence moved to another family's resultentry line is caught.
5. Tables. The 28-row summary table must have one row per population family, in population order,
   with tier, configs, entries, and gaps equal to the recomputation. The 12-row gap table must list
   exactly the T3 configs with no entry, each anchored at a scope-note line that names it. The
   9-row T2 table must list exactly the T2 population with its no-entry configs.
6. Entries. For each of the 28 entries the page must cite its yaml block at the
   `- comparator_config:` line, its statement anchor at the line where the declaration opens, and —
   for the 11 carrier-typed statements — the carrier's definition anchor. Each cited line is checked
   against the file.
7. Per-family blocks. Each T3 block must name exactly its own family's linked configs and state the
   right number of no-entry configs.
8. Sync. The page is compared with notes/scripts/render_reports.py's render of it, so prose that no
   count phrase covers cannot drift from the writer's template. The count checks prove the numbers
   are measured; they prove nothing about the sentences around them.

The self-tests live in `notes/scripts/tests/test_counterexample_crosscheck.py`: fourteen injected
faults, one per check form the page uses, run through pytest. `main()` reads no argv, so `--mutant`
is inert. A tier swapped in the summary table, a config count moved, a statement anchor shifted, a
carrier body word changed, a claim quote word changed, a yaml anchor shifted, a gap row's family
changed, a `sorry` count moved, a T2 row deleted, a T2 config taken from another family, a carrier
paraphrase, an anchor file that is not on disk, a quote moved to another family's line, and a prose
count no count phrase covers — the last visible only to check 8. Each is injected in memory, so no
fault touches a tracked file. The checker measures; the test file injects.

Usage: python3 notes/scripts/verify_counterexample_crosscheck.py
"""
import re

import build_catalog
import extract_counterexample_crosscheck as cx
from catlib import anchors, overview
from catlib import ledger as L
from catlib import render as RD
from catlib.paths import COMPARATOR_DIR, FORMALIZATION_YAML, NOTES, ROOT
from catlib.text import collapse_ws

PAGE = NOTES / "gen" / "reports" / "counterexample-crosscheck.md"
ANCHOR = anchors.anchor_pattern(anchors.EXT_YAML)
QUOTE = re.compile(r'\*"([^"]{12,})"\*')
ROW = re.compile(r"^\|\s*(\d{3})\s*\|\s*(T\d)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|")
GAPROW = re.compile(r"^\|\s*`([A-Za-z0-9_]+)`\s*\|\s*(\d{3})\s*\|\s*`([\w./+-]+\.md):(\d+)`\s*\|")
T2ROW = re.compile(r"^\|\s*(\d{3})\s*\|\s*(.+?)\s*\|\s*`([\w./+-]+\.md):(\d+)`\s*\|")
CONFIGS_DIR = COMPARATOR_DIR

norm = collapse_ws


def population():
    rows = L.ledger_by_fam()
    order, fams = build_catalog.parse_overview()
    shape = [f for f in order if "counterexample" in build_catalog.shapes_of(fams[f]["abstract"])]
    pop = [f for f in shape if rows[f]["tier"] != "T0"]
    mr, entries = cx.main_results()
    per = {}
    for f in pop:
        _doc, links = cx.scope_note(f)
        cfgs = sorted({c for _, c in links})
        per[f] = {
            "tier": rows[f]["tier"],
            "links": links,
            "configs": cfgs,
            "entries": sorted(c for c in cfgs if c in mr),
            "gaps": sorted(c for c in cfgs if c not in mr),
            "mainres": int(rows[f]["mainres"]),
            "line": overview.overview_lines()[f],
        }
    stubs = {c for f in pop for c in per[f]["configs"]}
    sorries = sum((CONFIGS_DIR / f"{c}.lean").read_text(encoding="utf-8", errors="replace").count("sorry")
                  for c in stubs)
    carriers = 0
    for f in pop:
        for c in per[f]["entries"]:
            decl, rel, _ = mr[c]
            at, block = cx.declaration_statement(decl, rel)
            if at and re.search(r":\s*([A-Z][A-Za-z0-9_.]*(?:\.\{[^}]*\})?)\s*:=", " ".join(block)):
                carriers += 1
    allrows = list(L.read_ledger())
    return {
        "rows": rows, "fams": fams, "pop": pop, "per": per, "mr": mr,
        "shape": len(shape), "t0": len(shape) - len(pop),
        "t3": sum(1 for f in pop if rows[f]["tier"] == "T3"),
        "t2": sum(1 for f in pop if rows[f]["tier"] == "T2"),
        "mainres": sum(int(rows[f]["mainres"]) for f in pop),
        "chal": sum(int(rows[f]["chal"]) for f in pop),
        "paps_form": sum(int(rows[f]["paps_form"]) for f in pop),
        "paps": sum(int(rows[f]["paps"]) for f in pop),
        "entries": len(entries), "unique": len(set(entries)),
        "with_entry": sum(1 for f in pop if per[f]["entries"]),
        "no_entry": sum(1 for f in pop if not per[f]["entries"]),
        "configs": len(stubs), "sorries": sorries, "carriers": carriers,
        "t3_gaps": sorted(c for f in pop if per[f]["tier"] == "T3" for c in per[f]["gaps"]),
        "t3_gap_fams": len({f for f in pop if per[f]["tier"] == "T3" and per[f]["gaps"]}),
        "t2_gaps": sum(len(per[f]["gaps"]) for f in pop if per[f]["tier"] == "T2"),
        "broad": sum(1 for r in allrows if r["counterex_broad"] == "1"),
        "broad_t0": sum(1 for r in allrows if r["counterex_broad"] == "1" and r["tier"] == "T0"),
        "broad_t3": sum(1 for r in allrows if r["counterex_broad"] == "1" and r["tier"] == "T3"),
        "broad_t2": sum(1 for r in allrows if r["counterex_broad"] == "1" and r["tier"] == "T2"),
    }


def count_phrases(v):
    return [
        (f"**{v['pop'] and len(v['pop'])}** families", "population"),
        (f"**{v['t3']}** at T3 and **{v['t2']}** at T2", "tier split"),
        (f"**{v['shape']}** families overall", "shape total"),
        (f"**{v['t0']}** carry the tag at T0", "T0 shape"),
        (f"**{v['mainres']}** `main_results` declarations", "ledger mainres"),
        (f"**{v['chal']}** comparator configs", "ledger chal"),
        (f"**{v['paps_form']}** formalized manuscripts out of **{v['paps']}**", "ledger paps_form/paps"),
        (f"**{v['entries']}** `main_results` entries over **{v['unique']}** unique configs", "yaml entries"),
        (f"**{v['with_entry']}** have at least one entry and **{v['no_entry']}** have none", "entry split"),
        (f"All **{v['mainres']}** declarations resolve", "declarations resolved"),
        (f"**{v['carriers']}** of the {v['mainres']} are written", "carrier-typed"),
        (f"all **{v['carriers']}** carriers resolve", "carriers resolved"),
        (f"**{v['configs']}** distinct configs", "linked configs"),
        ((f"**{v['mainres']}** of them carry an entry and "
         f"**{v['configs'] - v['mainres']}** carry none"), "config entry split"),
        (f"**{len(v['t3_gaps'])}** configs in **{v['t3_gap_fams']}** families", "T3 gaps"),
        (f"**{v['t2_gaps']}** configs in all **{v['t2']}** families", "T2 gaps"),
        (f"carrying **{v['sorries']}** `sorry` occurrences", "stub sorries"),
        (f"fires on **{v['t0']}** T0 families", "bead T0 shape"),
        # Measured, not carried: the writer's `cc_bead_21` slot renders the T0 count of the ledger's
        # `counterex_broad` column, which is `broad_t0` under the same rule. The literal 21 this
        # phrase used to carry was the census's T0-broad count before the population moved, and a
        # literal cannot follow a measurement.
        (f"The **{v['broad_t0']}** is the count", "bead prose T0 broad"),
        (f"{v['broad']} families corpus-wide: {v['broad_t0']} T0, {v['broad_t3']} T3, {v['broad_t2']} T2",
         "broad rule"),
    ]


def check(text):
    problems = []
    v = population()
    n_anchor = n_block = n_quote = 0
    lines = text.split("\n")

    # 1. anchors resolve
    for m in ANCHOR.finditer(text):
        rel, at = m.group(1), int(m.group(2))
        f = ROOT / rel
        if not f.exists():
            problems.append(f"anchor file {rel} does not exist")
            continue
        src = f.read_text(encoding="utf-8", errors="replace").split("\n")
        n_anchor += 1
        if not 1 <= at <= len(src):
            problems.append(f"anchor {rel}:{at} is outside the file ({len(src)} lines)")

    # 2. fenced blocks -> nearest preceding anchor
    for i, blk in anchors.fenced_blocks(lines, dedent=True):
        found = anchors.nearest_anchor(lines, i, ANCHOR)
        if found is None:
            problems.append(f"line {i + 1}: fenced block has no preceding file:line anchor")
            continue
        rel, at = found[0], int(found[1])
        if not (ROOT / rel).exists():
            problems.append(f"line {i + 1}: anchor file {rel} does not exist")
            continue
        src = (ROOT / rel).read_text(encoding="utf-8", errors="replace").split("\n")
        for n, want in enumerate(blk):
            got = src[at - 1 + n] if at - 1 + n < len(src) else "<past end of file>"
            n_block += 1
            if norm(got) != norm(want):
                problems.append(
                    f"line {i + 2}: block line {n} != {rel}:{at + n}\n"
                    f"    want {want!r}\n    got  {norm(got)!r}")

    # 3. quotations pinned to the anchor in their own line
    for m in QUOTE.finditer(text):
        quote = norm(m.group(1))
        row = lines[text[: m.start()].count("\n")]
        span = row.find(m.group(0))
        found = ANCHOR.findall(row[span + len(m.group(0)):])[:1] or ANCHOR.findall(row[:span])[-1:]
        if not found:
            problems.append(f"quote has no anchor in its line: {quote[:60]!r}")
            continue
        rel, at = found[0][0], int(found[0][1])
        if not (ROOT / rel).exists():
            problems.append(f"quote anchor file {rel} does not exist")
            continue
        src = (ROOT / rel).read_text(encoding="utf-8", errors="replace").split("\n")
        if not (1 <= at <= len(src)) or quote not in norm(src[at - 1]):
            problems.append(f"quote not on {rel}:{at}: {quote[:60]!r}")
        else:
            n_quote += 1

    # 4. count phrases
    flat = norm(text)
    for phrase, label in count_phrases(v):
        if norm(phrase) not in flat:
            problems.append(f"count mismatch ({label}): page does not contain {phrase!r}")

    # 5. summary table
    rows = [m.groups() for ln in lines if (m := ROW.match(ln))]
    want = [(f, v["per"][f]["tier"], len(v["per"][f]["configs"]),
             len(v["per"][f]["entries"]), len(v["per"][f]["gaps"])) for f in v["pop"]]
    got = [(f, t, int(c), int(e), int(g)) for f, t, c, e, g in rows]
    if got != want:
        for n, (w, g) in enumerate(zip(want, got + [("<none>",)] * len(want), strict=False)):
            if w != g:
                problems.append(f"summary table row {n + 1}: {g} != {w}")
        if len(got) != len(want):
            problems.append(f"summary table has {len(got)} rows, population has {len(want)}")

    # 6. gap table
    gap_rows = [(m.group(1), m.group(2), m.group(3), int(m.group(4)))
                for ln in lines if (m := GAPROW.match(ln))]
    want_gaps = sorted((c, f) for f in v["pop"] if v["per"][f]["tier"] == "T3"
                       for c in v["per"][f]["gaps"])
    if sorted((c, f) for c, f, _, _ in gap_rows) != want_gaps:
        problems.append(f"gap table lists {sorted((c, f) for c, f, _, _ in gap_rows)}, "
                        f"expected {want_gaps}")
    for c, f, rel, at in gap_rows:
        src = (ROOT / rel).read_text(encoding="utf-8", errors="replace").split("\n")
        if not (1 <= at <= len(src)) or f"ComparatorChallenges/{c}.lean" not in src[at - 1]:
            problems.append(f"gap row {c} ({f}): {rel}:{at} does not name that config")

    # 7. T2 table
    t2_rows = [(m.group(1), m.group(2), m.group(3), int(m.group(4)))
               for ln in lines if (m := T2ROW.match(ln))]
    t2_pop = [f for f in v["pop"] if v["per"][f]["tier"] == "T2"]
    if [f for f, _, _, _ in t2_rows] != t2_pop:
        problems.append(f"T2 table families {[f for f, _, _, _ in t2_rows]} != {t2_pop}")
    for f, cell, rel, at in t2_rows:
        cfgs = re.findall(r"`([A-Za-z0-9_]+)`", cell)
        if cfgs != v["per"][f]["gaps"]:
            problems.append(f"T2 row {f}: configs {cfgs} != {v['per'][f]['gaps']}")
        src = (ROOT / rel).read_text(encoding="utf-8", errors="replace").split("\n")
        if not (1 <= at <= len(src)) or not any(f"ComparatorChallenges/{c}.lean" in src[at - 1]
                                               for c in cfgs):
            problems.append(f"T2 row {f}: {rel}:{at} names none of {cfgs}")

    # 8. every entry's yaml block, statement anchor, and carrier anchor
    for f in v["pop"]:
        for c in v["per"][f]["entries"]:
            decl, rel, yline = v["mr"][c]
            start = yline - 2
            if f"`lean/formalization.yaml:{start}`" not in text:
                problems.append(f"family {f} config {c}: no yaml anchor at "
                                f"lean/formalization.yaml:{start}")
            ysrc = FORMALIZATION_YAML.read_text(encoding="utf-8", errors="replace").split("\n")
            trio = "\n".join(ysrc[start - 1:start + 2])
            if f"ComparatorChallenges/{c}.json" not in trio or decl not in trio or rel not in trio:
                problems.append(f"family {f} config {c}: yaml:{start} is not its entry")
            at, block = cx.declaration_statement(decl, rel)
            if at is None:
                problems.append(f"family {f} config {c}: statement not found in {rel}")
                continue
            if f"`lean/{rel}:{at}`" not in text:
                problems.append(f"family {f} config {c}: no statement anchor at lean/{rel}:{at}")
            tail = decl.split(".")[-1]
            ssrc = (ROOT / "lean" / rel).read_text(encoding="utf-8", errors="replace").split("\n")
            if not re.match(rf"^\s*(theorem|lemma|proposition|corollary|def|example)\s+{re.escape(tail)}\b",
                            ssrc[at - 1]):
                problems.append(f"family {f} config {c}: {rel}:{at} does not open {decl}")
            m = re.search(r":\s*([A-Z][A-Za-z0-9_.]*(?:\.\{[^}]*\})?)\s*:=", " ".join(block))
            if not m:
                continue
            cname = m.group(1).split(".{")[0].split(".")[-1]
            cfile, cline, _ = cx.carrier(cname, rel)
            if cfile is None:
                problems.append(f"family {f} config {c}: carrier {cname} not found")
                continue
            if f"`lean/{cfile}:{cline}`" not in text:
                problems.append(f"family {f} config {c}: no carrier anchor at lean/{cfile}:{cline}")

    # 9. per-family blocks name exactly their own configs and the right gap count
    t3_pop = [f for f in v["pop"] if v["per"][f]["tier"] == "T3"]
    heads = re.findall(r"^### (\d{3}) —", text, re.MULTILINE)
    if heads != t3_pop:
        problems.append(f"T3 blocks {heads} != {t3_pop}")
    universe = {p.stem for p in CONFIGS_DIR.glob("*.json")}
    for _n, f in enumerate(heads):
        start = text.index(f"### {f} —")
        nxt = re.search(r"^### |^## ", text[start + 5:], re.MULTILINE)
        body = text[start + 5:start + 5 + (nxt.start() if nxt else len(text))]
        named = sorted({c for c in re.findall(r"`([A-Za-z0-9_]+)`", body) if c in universe})
        if named != v["per"][f]["configs"]:
            problems.append(f"block {f}: configs {named} != {v['per'][f]['configs']}")
        stated = body.count("no `main_results` entry")
        if stated != len(v["per"][f]["gaps"]):
            problems.append(f"block {f}: {stated} no-entry statements, gaps are "
                            f"{len(v['per'][f]['gaps'])}")

    sync = RD.sync_problems(PAGE, text)
    problems.extend(sync)
    return problems, n_anchor, n_block, n_quote, len(sync), v


def main():
    text = PAGE.read_text(encoding="utf-8")
    problems, n_anchor, n_block, n_quote, n_sync, v = check(text)
    for p in problems:
        print(f"PROBLEM {p}")
    print(f"population {len(v['pop'])}  T3 {v['t3']}  T2 {v['t2']}  shape {v['shape']}  T0 shape {v['t0']}")
    print(f"ledger mainres {v['mainres']}  chal {v['chal']}  paps_form {v['paps_form']}  paps {v['paps']}")
    print(f"yaml entries {v['entries']}  unique configs {v['unique']}  carriers {v['carriers']}")
    print(f"linked configs {v['configs']}  T3 gaps {len(v['t3_gaps'])} in {v['t3_gap_fams']} families  "
          f"T2 gaps {v['t2_gaps']}  stub sorries {v['sorries']}")
    print(f"anchors {n_anchor}  block lines {n_block}  quotations {n_quote}  sync problems {n_sync}")
    print(f"problems {len(problems)}")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
