#!/usr/bin/env python3
"""Verify notes/gen/reports/formalization-faithfulness.md against the shipped files.

Report-only; writes nothing; runs nothing. Lean files are read as text — lake, lean, and comparator
are never invoked here, so no verdict in the page can mean "a statement was compiled" or "a proof
was checked". The release's review status is `unchecked`.

The checker's recomputation is its own: it carries its own declaration, carrier, environment and
literal rules, so a count the page asserts is proved against a second implementation, not against
`measure_faithfulness.py`'s. The two rules the page names as widenings (a qualified declaration
name, a `noncomputable` carrier) are applied here too, so a mutant that removes one is caught: the
carrier rule is this file's `CARR`, and the qualified-name rule is `catlib.yaml.stmt_pattern`, which
`extract_counterexample_crosscheck.py` calls as well, so the two checkers read one rule.

1. Population. The entry and config counts, the resolved-declaration count, the carrier-typed and
   resolved-carrier counts, the carrier body sizes, the literal census, the four pairing classes,
   the `a.e.` environment census and the family/config intersection are recomputed from
   lean/formalization.yaml, lean/docs/, lean/OAI/, and preprints/. The not-checked census (the stub
   glob, the OAI sorry surface, the config-to-stub relation, the manuscript join), the two scope
   figures read back out of the table the page cites, the family count and the counterexample
   population are recomputed with the checker's own reads too. Every count phrase the page asserts
   is matched against that recomputation.
2. Anchors. Every backticked `path:line` (and `path:a-b`) anchor must resolve inside its file.
3. Fenced blocks. A block is attributed to the nearest preceding anchor and every block line must
   match that file at consecutive line numbers, with whitespace runs collapsed on both sides.
4. Quotations. Each *"…"* quote is pinned to the anchor in its own line and must occur verbatim
   at that line.
5. Tables. The disjoint table, the overlap table, and the `a.e.` table must each equal the
   recomputation, row for row.
6. Sync. The page is compared with render_reports.py's render of it, so prose that no count phrase
   covers cannot drift from the writer's template.

The self-tests are in notes/scripts/tests/test_faithfulness.py: that file injects the thirty faults
and asserts each fires the pass that owns it. `main()` reads no argv, so `--mutant` is inert here.
"""
import collections
import re
from fractions import Fraction
from functools import cache

import build_catalog
from catlib import anchors
from catlib import ledger as L
from catlib import render as RD
from catlib import yaml as Y
from catlib.paths import COMPARATOR_DIR, DOCS_DIR, LEAN, NOTES, OAI_DIR, PREPRINTS, ROOT
from catlib.text import collapse_ws, first_group

PAGE = NOTES / "gen" / "reports" / "formalization-faithfulness.md"
EX_PAGE = NOTES / "gen" / "reports" / "scope-exclusions.md"
ANCHOR = anchors.anchor_pattern(anchors.EXT_YAML, ranges=True)
QUOTE = re.compile(r'\*"([^"]{12,})"\*')
KEY = re.compile(r"comparator_config:\s*ComparatorChallenges/([A-Za-z0-9_]+)\.json")
DECL = re.compile(r"^\s*declaration:\s*(\S+)")
FILE = re.compile(r"^\s*file:\s*(\S+)")
LINK = re.compile(r"\.\./ComparatorChallenges/([A-Za-z0-9_]+)\.lean")
TYPE = re.compile(r":\s*([A-Z][A-Za-z0-9_.]*(?:\.\{[^}]*\})?)\s*:=")
CARR = re.compile(r"^\s*(?:private\s+|protected\s+|noncomputable\s+)?(?:def|abbrev|structure)\s+"
                  r"([A-Za-z0-9_.]+)\s*:\s*(?:Prop\s*)?[:=]")
IMP = re.compile(r"^\s*import\s+(OAI[\w.]*)\s*$")
ENV = re.compile(r"\\begin\{(theorem|maintheorem|thm)\}")
END = re.compile(r"\\end\{(theorem|maintheorem|thm)\}")
AE = re.compile(r"a\.e\.|almost every|almost all|a\.s\.|measure zero|null set", re.IGNORECASE)
LIT = re.compile(r"(?<![\w.])\d+(?:\s*/\s*\d+)?(?![\w.])")
FRAC = re.compile(r"\\frac\s*\{?(\d+)\}?\s*\{?(\d+)\}?")
DISROW = re.compile(r"^\|\s*`([A-Za-z0-9_]+)`\s*\|\s*(\d{3})\s*\|\s*([^|]+?)\s*\|\s*$")
OVROW = re.compile(r"^\|\s*`([A-Za-z0-9_]+)`\s*\|\s*(\d{3})\s*\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*$")
AEROW = re.compile(r"^\|\s*(\d{3})\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|")
SORRY = re.compile(r"\bsorry\b")
CFG_ANY = re.compile(r"comparator_config:\s*(\S+)")
EX_ROW = re.compile(r"^\|\s*(\d{3})\s*\|\s*(.+?)\s*\|\s*$")
OVERVIEW_TEX = ROOT / "overview.tex"

norm = collapse_ws


def read(p):
    return p.read_text(encoding="utf-8", errors="replace")


def entries():
    """config stem -> (declaration, file), LAST entry wins, from the yaml text.

    The yaml carries more entries than distinct configs — a config can sit under more than one
    entry — so the entry count exceeds the unique-config count. The writer's rule is the
    package's dict comprehension, where the last entry for a stem overwrites the earlier one; this
    walk stores the same, so the two read the same declaration for a doubled config.
    """
    out, cur = {}, {}
    for ln in read(FYAML).splitlines():
        m = KEY.search(ln)
        if m:
            cur = {"c": m.group(1)}
            out[m.group(1)] = cur
            continue
        m = DECL.match(ln)
        if m and cur:
            cur["d"] = m.group(1)
            continue
        m = FILE.match(ln)
        if m and cur:
            cur["f"] = m.group(1)
            cur = {}
    return {c: (d.get("d"), d.get("f")) for c, d in out.items()}


FYAML = ROOT / "lean" / "formalization.yaml"


def stmt_line(decl, rel):
    """The line a declaration's statement opens on, matched by full name and by bare tail."""
    p = LEAN / rel
    if not p.is_file():
        return None
    lines = read(p).splitlines()
    pat = Y.stmt_pattern(decl)
    for i, ln in enumerate(lines, 1):
        if re.match(pat, ln):
            return i
    return None


def closure(rel, cap=400):
    seen: set[str] = set()
    order: list[str] = []
    q: list[str] = [rel]
    while q and len(order) < cap:
        r = q.pop(0)
        p = LEAN / r
        if not p.is_file() or r in seen:
            continue
        seen.add(r)
        order.append(r)
        for ln in read(p).splitlines():
            m = IMP.match(ln)
            if m:
                q.append("/".join(m.group(1).split(".")) + ".lean")
    return order


def carrier(name, rel):
    for r in closure(rel):
        lines = read(LEAN / r).splitlines()
        for i, ln in enumerate(lines, 1):
            m = CARR.match(ln)
            if not m or m.group(1).split(".")[-1] != name:
                continue
            body = [ln.strip()]
            for nxt in lines[i:]:
                if not nxt.strip() or not nxt.startswith((" ", "\t")):
                    break
                body.append(nxt.strip())
            return r, i, body
    return None, None, []


def fams_manuscripts():
    """family -> manuscript directory names, from the overview's \\resultentry paths."""
    out = collections.defaultdict(set)
    fam = None
    for ln in read(OVERVIEW_TEX).splitlines():
        if ln.startswith("\\resultentry"):
            fam = first_group(r"\{\s*(\d{3})\s*\}", ln)
        for m in re.finditer(r"preprints/(?:[^\s(){}\\]|\([0-9]+\))*\.pdf", ln):
            parts = m.group(0).split("/")
            if fam and len(parts) > 1:
                out[fam].add(parts[1])
    return out


def env_bodies(dirs):
    out = []
    for d in sorted(dirs):
        for p in sorted((PREPRINTS / d).rglob("*.tex")):
            t = read(p)
            for m in ENV.finditer(t):
                c = END.search(t, m.end())
                if c:
                    out.append(t[m.end():c.start()])
    return out


def lits(text, tex=False):
    out = set()
    for tok in LIT.findall(text):
        t = tok.replace(" ", "")
        if "/" in t:
            a, b = t.split("/", 1)
            if int(b):
                out.add(Fraction(int(a), int(b)))
        else:
            out.add(Fraction(int(t)))
    if tex:
        out |= {Fraction(int(a), int(b)) for a, b in FRAC.findall(text) if int(b)}
    return out


def strip_comments(text: str) -> str:
    """Lean source with `--` line comments and nested `/- -/` block comments removed.

    The checker's own copy of the producer's read shape: the OAI figure the page asserts counts the
    `sorry` tactic, not the word, and a second implementation is what proves it here. String literals
    are not stripped — a `sorry` inside one survives and is counted, which can only raise the tactic
    count, never lower it.
    """
    out: list[str] = []
    i, n, depth = 0, len(text), 0
    while i < n:
        if depth == 0:
            if text.startswith("/-", i):
                depth, i = 1, i + 2
            elif text.startswith("--", i):
                while i < n and text[i] != "\n":
                    i += 1
            else:
                out.append(text[i])
                i += 1
        else:
            if text.startswith("/-", i):
                depth += 1
                i += 2
            elif text.startswith("-/", i):
                depth -= 1
                i += 2
            else:
                i += 1
    return "".join(out)


@cache
def census() -> dict[str, int]:
    """The not-checked surface, the checker's own read of it.

    Four rules, each the one the page names: comparator stubs are a **top-level** glob, so the nested
    `HodgeConjectureCMAbelianVarieties/` tree sits outside the count; the `lean/OAI/` figure is the
    `sorry` **tactic** after `strip_comments`, not the word; the config-to-stub relation reads the
    yaml's distinct `comparator_config` values with a nested-aware rule, so the one nested config is
    counted; and the formalization join is the yaml's `sources:` directories intersected with the
    overview's listed manuscript directories.
    """
    stubs = sorted(COMPARATOR_DIR.glob("*.lean"))
    stems = {p.stem for p in stubs}
    sorries = sum(len(SORRY.findall(read(p))) for p in stubs)

    oai_files = oai_word = oai_tac = 0
    for p in OAI_DIR.rglob("*.lean"):
        oai_files += 1
        t = read(p)
        if SORRY.search(t):
            oai_word += 1
            oai_tac += len(SORRY.findall(strip_comments(t)))

    cfgs = sorted(set(CFG_ANY.findall(read(FYAML))))
    named = {val.rsplit("/", 1)[-1].removesuffix(".json") for val in cfgs}

    listed = {d for dirs in fams_manuscripts().values() for d in dirs}
    sources, _ = Y.parse_yaml()
    formalized = len({s.split("/")[1] for s in sources} & listed)

    return {"stub_files": len(stubs), "stub_sorries": sorries,
            "oai_files": oai_files, "oai_sorry_files": oai_word, "oai_sorry_tactics": oai_tac,
            "yaml_configs": len(cfgs), "entry_with_stub": len(named & stems),
            "stubs_without_entry": len(stems - named),
            "listed": len(listed), "formalized": formalized,
            "unformalized": len(listed) - formalized}


@cache
def scope_facts() -> dict[str, int]:
    """The two scope figures the page quotes, read back out of the table the page cites.

    The Entries table of `notes/gen/reports/scope-exclusions.md` is a hand read, and the page points
    at it as the source, so the checker's rule is to read that table — its own regex, the shape the
    writer's population applies to the same file — not to re-derive a reading decision. The render
    diff independently pins the page against the writer's render of it.
    """
    cells = []
    for ln in read(EX_PAGE).splitlines():
        m = EX_ROW.match(ln)
        if m and m.group(1) != "Family" and not set(m.group(2)) <= {"-"}:
            cells.append(m.group(2))
    return {"scope_rows": len(cells),
            "scope_none": sum(1 for c in cells if c.strip() == "**None stated.**")}


@cache
def population():
    """The recomputed population, cached per process.

    The checker writes nothing and the self-tests mutate page text in memory, so a second call in the
    same process cannot see a different corpus; the cache is what keeps a multi-`check()` run (the
    clean page plus each of the thirty faults) from paying the corpus walk — including the
    `lean/OAI/` tree the census walks — once per call.
    """
    mr = entries()
    cfg2fam = collections.defaultdict(set)
    for p in DOCS_DIR.glob("*.md"):
        for ln in read(p).splitlines():
            for c in LINK.findall(ln):
                cfg2fam[c].add(p.stem)
    fammap = fams_manuscripts()

    bodies, unresolved, missing = {}, [], []
    typed = 0
    for c in sorted(mr):
        decl, rel = mr[c]
        at = stmt_line(decl, rel)
        if at is None:
            unresolved.append(c)
            continue
        lines = read(LEAN / rel).splitlines()
        block = [lines[at - 1]]
        j = at
        while len(block) < 12 and j < len(lines) and not block[-1].rstrip().endswith(":="):
            nxt = lines[j].strip()
            if not nxt:
                break
            block.append(nxt)
            j += 1
        m = TYPE.search(" ".join(block))
        if not m:
            continue
        typed += 1
        cf, cl, cb = carrier(m.group(1).split(".{")[0].split(".")[-1], rel)
        if cf is None:
            missing.append(c)
            continue
        bodies[c] = (cf, cl, cb)

    sizes = sorted(len(b[2]) for b in bodies.values())
    clits = {c: lits("\n".join(b[2])) for c, b in bodies.items()}
    with_lit = sum(1 for s in clits.values() if s)
    lit_total = sum(len(s) for s in clits.values())

    pair: collections.Counter[str] = collections.Counter()
    disjoint, overlap = [], []
    for c in sorted(bodies):
        fams_c = sorted(cfg2fam[c])
        if not fams_c:
            pair["no_family"] += 1
            continue
        if not clits[c]:
            pair["carrier_no_literal"] += 1
            continue
        mlits = set()
        for f in fams_c:
            for body in env_bodies(fammap[f]):
                mlits |= lits(body, tex=True)
        if not mlits:
            pair["no_headline_literal"] += 1
            continue
        if clits[c] == mlits:
            pair["exact"] += 1
        elif clits[c] <= mlits:
            pair["subset"] += 1
        elif not clits[c] & mlits:
            pair["disjoint"] += 1
            disjoint.append((c, fams_c[0], sorted(clits[c])))
        else:
            pair["overlap"] += 1
            extra = sorted(clits[c] - mlits)
            if extra:
                overlap.append((c, fams_c[0], extra, sorted(clits[c] & mlits)))

    ae: collections.defaultdict[str, int] = collections.defaultdict(int)
    env_total = 0
    for f, dirs in fammap.items():
        for body in env_bodies(dirs):
            env_total += 1
            if AE.search(body):
                ae[f] += 1
    ae_fams = sorted(ae)
    linked = {f for fs in cfg2fam.values() for f in fs}
    inter = sorted(set(ae_fams) & linked)
    cfgs = sorted(c for c, fs in cfg2fam.items() if fs & set(ae_fams))
    ae_table = []
    for f in ae_fams:
        cs = sorted(c for c, fs in cfg2fam.items() if f in fs)
        ae_table.append((f, ae[f], len(cs), len([c for c in cs if c in mr]),
                         len([c for c in cs if c not in mr])))

    families = sum(1 for ln in read(OVERVIEW_TEX).splitlines() if ln.startswith("\\resultentry"))
    order, fams = build_catalog.parse_overview()
    rows = L.ledger_by_fam()
    shape = [f for f in order if "counterexample" in L.shapes_of(fams[f]["abstract"])]
    cx_pop = len([f for f in shape if rows[f]["tier"] != "T0"])

    v = {
        "entries": len(KEY.findall(read(FYAML))), "unique": len(mr),
        "resolved": len(mr) - len(unresolved), "unresolved": unresolved,
        "typed": typed, "carriers_ok": len(bodies), "missing": missing,
        "bodies": bodies, "clits": clits,
        "size_min": sizes[0], "size_med": sizes[len(sizes) // 2],
        "size_max": sizes[-1], "size_sum": sum(sizes),
        "with_lit": with_lit, "lit_total": lit_total,
        "pair": pair, "disjoint": disjoint, "overlap": overlap,
        "env_total": env_total, "ae_envs": sum(ae.values()), "ae_fams": ae_fams,
        "inter": inter, "cfgs": cfgs,
        "ae_with": len([c for c in cfgs if c in mr]),
        "ae_without": len([c for c in cfgs if c not in mr]),
        "ae_table": ae_table,
        "families": families, "cx_pop": cx_pop,
    }
    v.update(census())
    v.update(scope_facts())
    return v


def count_phrases(v):
    pr = v["pair"]
    return [
        (f"Over the **{v['entries']}** `main_results` entries over **{v['unique']}** unique configs",
         "entries"),
        (f"**{v['resolved']}** of the {v['unique']} declarations resolve", "resolved"),
        (f"**{v['typed']}** of the {v['resolved']} statements are opaque", "carrier-typed"),
        (f"All **{v['carriers_ok']}** carriers resolve", "carriers resolved"),
        ((f"min **{v['size_min']}** line, median **{v['size_med']}**, max **{v['size_max']}**, "
         f"sum **{v['size_sum']}** lines"), "body sizes"),
        ((f"**{v['with_lit']}** of the **{v['carriers_ok']}** carriers carry at least one integer "
         f"literal; **{v['lit_total']}** distinct literals in total"), "literals"),
        ((f"Over the **{v['carriers_ok']}** carriers, all **{v['carriers_ok']}** have a scope-note "
         f"family:"), "pairing population"),
        (f"**{pr['exact']}** exact, **{pr['subset']}** lean-subset,", "pairing a"),
        ((f"**{pr['overlap']}** overlap, **{pr['disjoint']}** disjoint, "
         f"**{pr['carrier_no_literal']}** carriers with no literal, "
         f"**{pr['no_headline_literal']}** families with no headline"), "pairing b"),
        ((f"Over the {v['listed']} listed manuscripts there are **{v['env_total']:,}** theorem "
         f"environments; **{v['ae_envs']}** carry an `a.e.`-style phrase"), "a.e. census"),
        ((f"over **{len(v['ae_fams'])}** families. **{len(v['inter'])}** of those {len(v['ae_fams'])} "
         f"families"), "a.e. families"),
        ((f"have a scope-note config; the {len(v['inter'])} link **{len(v['cfgs'])}** configs, of "
         f"which **{v['ae_with']}** have a `main_results` entry and"), "a.e. configs"),
        (f"**{v['ae_without']}** have none", "a.e. without"),
        # The measured-section figures the template used to carry as literals.
        (f"widened to read all {v['unique']}, and both are recorded in the package", "widened rules"),
        (f"has no counterpart in the {v['carriers_ok']} carriers under this rule", "no counterpart"),
        ((f"Measured over the {v['cx_pop']}-family counterexample population, neither widening adds "
         f"a row"), "crosscheck population"),
        (f"The {pr['disjoint']} disjoint pairs are structural constants", "disjoint prose"),
        (f"The {pr['overlap']} overlap pairs carry a literal", "overlap prose"),
        (f"part of this {v['families']}-family catalog", "catalog size"),
        # The not-checked census.
        (f"The {v['stub_files']} top-level comparator stub files carry {v['stub_sorries']} `sorry`s",
         "stub sorries"),
        ((f"{v['oai_sorry_tactics']} of the {v['oai_files']:,} files under `lean/OAI/` carry a "
         f"`sorry` tactic"), "oai tactics"),
        (f"the word `sorry` appears in {v['oai_sorry_files']} of them", "oai word files"),
        ((f"{v['stubs_without_entry']} of the {v['stub_files']} distinct comparator stub configs "
         f"have no `main_results` entry"), "stubs without entry"),
        ((f"The yaml's {v['yaml_configs']} distinct `comparator_config` values name "
         f"{v['entry_with_stub']} top-level stubs"), "yaml configs"),
        ((f"{v['unformalized']} of {v['listed']} manuscripts are unformalized: {v['listed']} listed "
         f"minus the {v['formalized']} whose directory"), "formalization join"),
        ((f"The pairing covers {v['carriers_ok']} carriers, not {v['unique']} statements, and "
         f"{v['unique']} statements out of {v['oai_files']:,} Lean files"), "pairing coverage"),
        ((f"the scope notes' exclusions ({v['scope_none']} of {v['scope_rows']} scope sections "
         f"state no exclusion at all"), "scope exclusions"),
    ]


def check(text):
    problems = []
    v = population()
    n_anchor = n_block = n_quote = 0
    lines = text.split("\n")

    for m in ANCHOR.finditer(text):
        rel, at = m.group(1), int(m.group(2))
        f = ROOT / rel
        if not f.exists():
            problems.append(f"anchor file {rel} does not exist")
            continue
        src = read(f).split("\n")
        n_anchor += 1
        hi = int(m.group(3)) if m.group(3) else at
        out, _blank, _rev = anchors.range_facts(at, hi, len(src), src)
        if out:
            problems.append(f"anchor {rel}:{at}-{hi} is outside the file ({len(src)} lines)")

    for i, blk in anchors.fenced_blocks(lines, dedent=True):
        found = anchors.nearest_anchor(lines, i, ANCHOR)
        if found is None:
            problems.append(f"line {i + 1}: fenced block has no preceding file:line anchor")
            continue
        rel, at = found[0], int(found[1])
        if not (ROOT / rel).exists():
            problems.append(f"line {i + 1}: anchor file {rel} does not exist")
            continue
        src = read(ROOT / rel).split("\n")
        for n, want in enumerate(blk):
            got = src[at - 1 + n] if at - 1 + n < len(src) else "<past end of file>"
            n_block += 1
            if norm(got) != norm(want):
                problems.append(f"line {i + 2}: block line {n} != {rel}:{at + n}\n"
                                f"    want {want!r}\n    got  {norm(got)!r}")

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
        src = read(ROOT / rel).split("\n")
        if not (1 <= at <= len(src)) or quote not in norm(src[at - 1]):
            problems.append(f"quote not on {rel}:{at}: {quote[:60]!r}")
        else:
            n_quote += 1

    flat = norm(text)
    for phrase, label in count_phrases(v):
        if norm(phrase) not in flat:
            problems.append(f"count mismatch ({label}): page does not contain {phrase!r}")

    d_rows = [(m.group(1), m.group(2), norm(m.group(3))) for ln in lines if (m := DISROW.match(ln))]
    want_d = [(c, f, norm(", ".join(str(x) for x in lits))) for c, f, lits in v["disjoint"]]
    if d_rows != want_d:
        problems.append(f"disjoint table {d_rows} != {want_d}")

    o_rows = [(m.group(1), m.group(2), norm(m.group(3)), norm(m.group(4)))
              for ln in lines if (m := OVROW.match(ln))]
    want_o = [(c, f, norm(", ".join(str(x) for x in extra)),
               norm(", ".join(str(x) for x in shared))) for c, f, extra, shared in v["overlap"]]
    if o_rows != want_o:
        problems.append(f"overlap table has {len(o_rows)} rows, recomputation has {len(want_o)}")
        for w, g in zip(want_o, o_rows, strict=False):
            if w != g:
                problems.append(f"overlap row {g[0]}: {g} != {w}")

    ae_rows = [(m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4)),
                int(m.group(5))) for ln in lines if (m := AEROW.match(ln))]
    if ae_rows != v["ae_table"]:
        problems.append(f"a.e. table has {len(ae_rows)} rows, recomputation has {len(v['ae_table'])}")
        for w, a in zip(v["ae_table"], ae_rows, strict=False):
            if w != a:
                problems.append(f"a.e. row {a[0]}: {a} != {w}")

    problems.extend(RD.sync_problems(PAGE, text))
    return problems, n_anchor, n_block, n_quote, len(RD.sync_problems(PAGE, text)), v


def main():
    text = PAGE.read_text(encoding="utf-8")
    problems, n_anchor, n_block, n_quote, n_sync, v = check(text)
    for p in problems:
        print(f"PROBLEM {p}")
    print(f"entries {v['entries']}  unique {v['unique']}  resolved {v['resolved']}  "
          f"unresolved {len(v['unresolved'])} {v['unresolved']}")
    print(f"carrier-typed {v['typed']}  carriers resolved {v['carriers_ok']}  "
          f"carrier definitions not found {len(v['missing'])} {v['missing']}")
    print(f"bodies min {v['size_min']} median {v['size_med']} max {v['size_max']} sum {v['size_sum']}  "
          f"with literal {v['with_lit']}  literals {v['lit_total']}")
    pr = v["pair"]
    print(f"exact {pr['exact']}  subset {pr['subset']}  overlap {pr['overlap']}  disjoint {pr['disjoint']}  "
          f"carrier-no-literal {pr['carrier_no_literal']}  no-headline {pr['no_headline_literal']}  "
          f"no-family {pr['no_family']}")
    print(f"a.e. envs {v['env_total']}  hits {v['ae_envs']}  families {len(v['ae_fams'])}  "
          f"inter {len(v['inter'])}  cfgs {len(v['cfgs'])}  with {v['ae_with']}  without {v['ae_without']}")
    print(f"stub files {v['stub_files']}  stub sorries {v['stub_sorries']}  oai files {v['oai_files']}  "
          f"oai word files {v['oai_sorry_files']}  oai tactics {v['oai_sorry_tactics']}")
    print(f"yaml configs {v['yaml_configs']}  naming a top-level stub {v['entry_with_stub']}  "
          f"stubs without an entry {v['stubs_without_entry']}")
    print(f"listed {v['listed']}  formalized {v['formalized']}  unformalized {v['unformalized']}  "
          f"families {v['families']}  cx population {v['cx_pop']}  "
          f"scope none {v['scope_none']} of {v['scope_rows']}")
    print(f"anchors {n_anchor}  block lines {n_block}  quotations {n_quote}  sync problems {n_sync}")
    print(f"problems {len(problems)}")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
