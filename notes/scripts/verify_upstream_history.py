#!/usr/bin/env python3
"""Verify the notes/development/upstream_history/ pages against git, the release files, and disk.

Report-only: writes nothing. Run twice and diff — the report must be identical.

What each check measures, and the rule behind it:

  anchors      every `path:line` (or `path:a-b`) span resolves; `…suffix` anchors resolve
               against the nearest preceding explicit path, bare `:N` against that path too
  quotations   every *"…"* matches the anchored lines verbatim modulo whitespace, and the
               anchor sits in the same paragraph as the quotation
  fenced       every fenced block is matched against the nearest preceding anchor's lines
               (a block with no preceding anchor is skipped — the fd4aeeb page has no anchors)
  slugs        every backticked date-suffixed token exists as a preprints/ directory
  links        every markdown link resolves, quotations excluded (a quote may contain one)

Everything above is structural. **No pass re-derives a page's counts, tables or needles**, and
that is a decision, not an omission: `measure()`'s post side tracks HEAD, so re-deriving the Oct 7
page's phrases would compare a record of the PR #1 release against the current corpus. Measured
2026-12-05 by wiring the three historical passes back into `main()`: **30** false problems, every
one a phrase the page correctly does not carry ("The manuscript count moves **722 → 736**" against
a page that records 722 → 719). The pages are historical records; the counts on them are true of
the release they name and false of the tree they sit in.

The self-tests live in `notes/scripts/tests/test_upstream_history.py`: six injected faults, one
per form the page uses, run through pytest. `main()` reads no argv, so `--mutant` is inert, and the
tests inject page text in memory, so nothing here writes a page. The checker measures; the test file
injects.

What stays in this file, deliberately: the git reads (`git show <rev>:notes/tables/catalog.tsv`,
`:lean/formalization.yaml`, `:overview.tex`, `ls-tree`) — this checker is the only one that
measures a **revision**, and the package reads disk; and the page grammar (ANCHOR, QUOTE, LINK,
SLUG), which is this page's own contract, not a corpus-wide one.
"""

import re
import subprocess
import sys
from collections import Counter

from catlib import overview as cov
from catlib import yaml as cy
from catlib.anchors import range_facts
from catlib.ledger import read_ledger
from catlib.paths import (
    DOCS_DIR,
    FORMALIZATION_YAML,
    OAI_DIR,
    OVERVIEW_TEX,
    PREPRINTS,
    ROOT,
    read_text,
)
from catlib.text import collapse_ws, fold_apostrophe
from catlib.tsv import read_rows_from_text

PAGES = [
    "notes/development/upstream_history/README.md",
    "notes/development/upstream_history/2026-10-07_3014888.md",
    "notes/development/upstream_history/2026-10-12_1581d4c.md",
    "notes/development/upstream_history/2026-10-26_7ef5c0c.md",
    "notes/development/upstream_history/2026-10-29_204e5f8.md",
    "notes/development/upstream_history/2026-11-23_f570285.md",
    "notes/development/upstream_history/2026-11-24_3344da5.md",
    "notes/development/upstream_history/2026-12-04_231fff3.md",
]
BASE = "adc7f1241"  # merge-base: the release as we mirrored it
UP = "301488868"  # the upstream commit the 3014888 page discusses
PRE = "9b68bc538"  # our last pre-merge commit: the "Before" column of the ledger table

ANCHOR = re.compile(r"`([^`\n]*?)?:([0-9]+)(?:-([0-9]+))?`")
QUOTE = re.compile(r'\*"([^"]*?)"\*', re.DOTALL)
LINK = re.compile(r"\]\(([^)\s]+)\)")
# Full month names, not abbreviations: the release writes September/October in every slug (576 and
# 172 of the 749 preprints/ dirs), so an `Oct` alternation matches nothing. The trailing slash is
# optional because no page writes one.
SLUG = re.compile(r"`([A-Za-z0-9][A-Za-z0-9-]*-(?:January|February|March|April|May|June|July|August|September|October|November|December)-\d{1,2}-\d{4})/?`")
# Citation-only = the note says only that citations were updated. The Exact BSD note ("removes an
# obsolete supporting citation and updates citations…") is a repair: history.md lists it under Fixes.
CITATION_ONLY = re.compile(r"^This version updates (?:a citation to a revised manuscript|citations to revised manuscripts)")
VERSION_NOTE = re.compile(r"## Version note\s*\n+(.+)")


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *list(args)], capture_output=True,
                          text=True, check=True).stdout


def ws(text):
    """Whitespace-folded, markup-normalized comparison form.

    Verbatim covers the words, not the markup: a markdown link URL the page elides to `(…)`
    is markup, so every `(https://…)` on the source side is folded to the same `(…)`, and
    typographic quotes are folded to ASCII — the same fold the `overview.tex` text layer
    already applies, since the release ships both `'` and `’`.
    """
    text = fold_apostrophe(text).replace("\u201c", '"').replace("\u201d", '"')
    text = re.sub(r"\((?:https?|ftp)://[^)]*\)", "(…)", text)
    return collapse_ws(text)


def overview_text(text):
    """The release's own entries over an arbitrary overview.tex string — catlib's text-level parse."""
    order, fams = cov.parse_overview_text(text)
    for entry in fams.values():
        entry["tex_paps"] = re.findall(cov.PAP, entry.pop("links"))
    return order, fams


def ledger(rev=None):
    if rev:
        # The catalog moved into notes/tables/ on 2026-10-11, so every revision the pages quote
        # from before the move carries it at the top level. Read whichever path the revision has:
        # a fixed path here fails the historical read with exit 128.
        for path in ("notes/tables/catalog.tsv", "notes/catalog.tsv"):
            try:
                return read_rows_from_text(git("show", f"{rev}:{path}"))
            except subprocess.CalledProcessError:
                continue
        raise SystemExit(f"no catalog.tsv at {rev}")
    return read_ledger()


def yaml_text(rev=None):
    if rev:
        return git("show", f"{rev}:lean/formalization.yaml")
    return read_text(FORMALIZATION_YAML)


def yaml_parse(text):
    return cy.parse_yaml_text(text)


def ls_leaf(rev, prefix, suffix):
    """Count files under `prefix` named `<digits><suffix>` (the lean/docs/ family notes)."""
    n = len(suffix)
    return sum(1 for f in git("ls-tree", "-r", "--name-only", rev, "--", prefix).split("\n")
               if f.endswith(suffix) and f.split("/")[-1][:-n].isdigit())


def measure():
    p: dict = {}
    status = git("diff", "--name-status", BASE, UP).splitlines()
    p["added"] = sum(1 for l in status if l.startswith("A"))
    p["deleted"] = sum(1 for l in status if l.startswith("D"))
    p["modified"] = sum(1 for l in status if l.startswith("M"))
    p["top_level"] = sorted({l.split("\t")[-1] for l in status if "/" not in l.split("\t")[-1]})

    pre, post = ledger(PRE), ledger()
    p["ledger_rows"] = (len(pre), len(post))
    for col in ("paps", "paps_form", "scope_note", "chal", "mainres", "verification", "inputs",
                "covmd", "versions", "summary"):
        p["sum_" + col] = (sum(int(r[col]) for r in pre), sum(int(r[col]) for r in post))
    # `trace` is a pipe-joined stem list, not a number: the figure is the row count.
    p["sum_trace"] = (sum(1 for r in pre if r["trace"]), sum(1 for r in post if r["trace"]))
    p["tier"] = (Counter(r["tier"] for r in pre), Counter(r["tier"] for r in post))
    p["fam_form"] = (sum(1 for r in pre if int(r["paps_form"]) > 0),
                     sum(1 for r in post if int(r["paps_form"]) > 0))
    # Align pre/post by family id, not by row position: a merge that adds a family makes `post`
    # longer than `pre`, so `pre[i]` for the appended rows runs out of range.
    pre_by_fam = {r["fam"]: r for r in pre}
    p["tier_moves"] = {r["fam"]: (pre_by_fam[r["fam"]]["tier"], r["tier"]) for r in post
                       if r["fam"] in pre_by_fam and pre_by_fam[r["fam"]]["tier"] != r["tier"]}
    p["paps_moves"] = {r["fam"]: (int(pre_by_fam[r["fam"]]["paps"]), int(r["paps"])) for r in post
                       if r["fam"] in pre_by_fam and int(pre_by_fam[r["fam"]]["paps"]) != int(r["paps"])}
    p["form_moves"] = {r["fam"]: (int(pre_by_fam[r["fam"]]["paps_form"]), int(r["paps_form"]))
                       for r in post
                       if r["fam"] in pre_by_fam and int(pre_by_fam[r["fam"]]["paps_form"]) != int(r["paps_form"])}
    p["companion_pre"] = sum(1 for r in pre if r["companion_word"] == "1")
    p["companion_post"] = sum(1 for r in post if r["companion_word"] == "1")

    src_pre, main_pre = yaml_parse(yaml_text(BASE))
    src_post, main_post = yaml_parse(yaml_text())
    p["sources"] = (len(src_pre), len(src_post))
    p["entries"] = (sum(main_pre.values()), sum(main_post.values()))
    p["configs"] = (len(main_pre), len(main_post))
    p["new_configs"] = sorted(set(main_post) - set(main_pre))
    p["new_entries"] = sum(main_post[c] for c in p["new_configs"])
    p["main_post"] = main_post

    contents = cov.parse_contents()
    listed = {q for paths in contents.values() for q in paths}
    p["listed"] = sum(len(v) for v in contents.values())
    p["listed_form"] = len(src_post & listed)
    p["stale_ids"] = sorted(src_post - listed)

    dirs = sorted(d.name for d in PREPRINTS.iterdir() if d.is_dir())
    p["dirs"] = len(dirs)
    p["pdfs"] = sum(1 for _ in PREPRINTS.rglob("*.pdf"))
    p["notices"] = sorted(d for d in dirs
                          if (PREPRINTS / d / "README.md").is_file()
                          and "Withdrawal notice" in read_text(PREPRINTS / d / "README.md"))
    owner = {}
    for fam, paths in contents.items():
        for q in paths:
            owner[q.split("/")[1]] = fam
    # Superseded = on disk, not listed in CONTENTS.md, and not one of the withdrawal notices.
    p["superseded"] = len([d for d in dirs if d not in owner and d not in p["notices"]])

    versioned = {}
    for d in dirs:
        rd = PREPRINTS / d / "README.md"
        if rd.is_file():
            m = VERSION_NOTE.search(read_text(rd))
            if m:
                versioned[d] = m.group(1)
    p["versioned"] = len(versioned)
    p["repairs"] = sorted(d for d, note in versioned.items() if not CITATION_ONLY.match(note))
    cites = Counter(owner.get(d, "?") for d, note in versioned.items() if CITATION_ONLY.match(note))
    p["citation_only"] = dict(cites)

    p["scope_notes"] = (ls_leaf(BASE, "lean/docs/", ".md"), ls_leaf("HEAD", "lean/docs/", ".md"))
    p["challenges"] = (sum(1 for f in git("ls-tree", "-r", "--name-only", BASE, "lean/ComparatorChallenges/").split("\n") if f.endswith(".lean")),
                       sum(1 for f in git("ls-tree", "-r", "--name-only", "HEAD", "lean/ComparatorChallenges/").split("\n") if f.endswith(".lean")))
    p["oai_files"] = (sum(1 for f in git("ls-tree", "-r", "--name-only", BASE, "lean/OAI/").split("\n") if f.endswith(".lean")),
                      sum(1 for _ in OAI_DIR.rglob("*.lean")))
    p["oai_imports"] = sum(1 for l in git("diff", BASE, UP, "--", "lean/OAI.lean").splitlines() if l.startswith("+import "))
    # Only files the diff *modifies*: the 1135 added paths ship whole new formalization trees whose
    # `noncomputable def` lines are not edits, and counting them reads 170 over 45 files.
    modified = {l.split("\t")[-1] for l in git("diff", "--name-status", BASE, UP, "--", "lean/OAI/").splitlines()
                if l.startswith("M")}
    files, hits, cur = set(), 0, None
    for line in git("diff", BASE, UP, "--", "lean/OAI/").splitlines():
        if line.startswith("+++ b/"):
            cur = line[6:] if line[6:] in modified else None
        elif line.startswith("+") and cur and re.match(r"^\+noncomputable def ", line):
            hits += 1
            files.add(cur)
    p["noncomputable"] = (hits, sorted(files))

    _, fams_pre = overview_text(git("show", f"{BASE}:overview.tex"))
    _, fams_post = overview_text(read_text(OVERVIEW_TEX))
    new_fams = [f for f in fams_post if f not in fams_pre]
    changed = [f for f in fams_post if f in fams_pre and fams_pre[f] != fams_post[f]]
    p["resultentry_changed"] = changed
    p["resultentry_new"] = new_fams
    p["path_only"] = [f for f in changed if fams_pre[f]["title"] == fams_post[f]["title"]
                      and fams_pre[f]["abstract"] == fams_post[f]["abstract"]]
    p["text_changed"] = [f for f in changed if f not in p["path_only"]]
    p["fam032"] = {"title_pre": fams_pre["032"]["title"], "title_post": fams_post["032"]["title"],
                   "abs_pre": len(fams_pre["032"]["abstract"]), "abs_post": len(fams_post["032"]["abstract"]),
                   "links_pre": len(fams_pre["032"]["tex_paps"]), "links_post": len(fams_post["032"]["tex_paps"])}

    config_fam: dict = {}
    for fam, doc in cy.parse_docs().items():
        for cfg in doc["configs"]:
            config_fam[cfg] = fam
    p["config_fam"] = config_fam
    p["owner"] = owner
    return p


# ---------------------------------------------------------------- page parsing

def split_blocks(lines):
    """-> [('para'|'code', start0, end0)] over the page."""
    out, i, fence = [], 0, None
    while i < len(lines):
        if lines[i].startswith("```"):
            if fence is None:
                fence = i
            else:
                out.append(("code", fence, i))
                fence = None
            i += 1
            continue
        if not lines[i].strip():
            i += 1
            continue
        j = i
        while j < len(lines) and lines[j].strip() and not lines[j].startswith("```"):
            j += 1
        out.append(("para", i, j - 1))
        i = j
    return out


def resolve_anchor(path, last_explicit, pool, problems, where):
    if path == "":
        if last_explicit is None:
            problems.append(f"{where}: bare line anchor with no preceding path")
            return None
        return last_explicit
    if path.startswith("…"):
        suffix = path[1:]
        if last_explicit and last_explicit.endswith(suffix):
            return last_explicit
        cand = [q for q in pool if q.endswith(suffix)]
        if len(cand) == 1:
            return cand[0]
        problems.append(f"{where}: suffix anchor {path!r} resolves to {len(cand)} files")
        return None
    rel = path.removeprefix("../")
    if not (ROOT / rel).is_file():
        problems.append(f"{where}: anchor path {path!r} is not a file")
        return None
    return rel


def check_page(name, text, _p, problems):
    lines = text.split("\n")
    pool = [f"preprints/{d}/README.md" for d in sorted(x.name for x in PREPRINTS.iterdir() if x.is_dir())]
    pool += [f"lean/docs/{x.name}" for x in DOCS_DIR.glob("*.md")]
    last_explicit = None
    anchors = []  # (para_start, relpath, start, end, source_text)

    def src(rel, a, b):
        fl = read_text(ROOT / rel).split("\n")
        return ws(" ".join(fl[a - 1:b])), len(fl)

    for kind, a, b in split_blocks(lines):
        body = "\n".join(lines[a:b + 1])
        if kind == "para":
            for m in ANCHOR.finditer(body):
                path, start = m.group(1) or "", int(m.group(2))
                end = int(m.group(3)) if m.group(3) else start
                where = f"{name}:{a + 1 + body[:m.start()].count(chr(10))}"
                rel = resolve_anchor(path, last_explicit, pool, problems, where)
                if rel is None:
                    continue
                if not path.startswith("…"):
                    last_explicit = rel
                text_src, n = src(rel, start, end)
                out, _blank, _rev = range_facts(start, end, n)
                if out:
                    problems.append(f"{where}: anchor {rel}:{start}-{end} is outside the file ({n} lines)")
                    continue
                anchors.append((a, rel, start, end, text_src))
            for m in QUOTE.finditer(body):
                quote = ws(m.group(1))
                para = [x for x in anchors if x[0] == a]
                if not para:
                    problems.append(f"{name}:{a + 1}: quotation has no anchor in its paragraph: {quote[:60]!r}")
                    continue
                # A quotation is pinned to one anchor's own lines, not to the union of the
                # paragraph's anchors: a union span lets a shifted anchor keep matching, which
                # is exactly the corruption this mutant injects. A quote that spans more source
                # than one anchor names must widen that anchor.
                if not any(quote in t for (_, _, _, _, t) in para):
                    problems.append(f"{name}:{a + 1}: quotation is not verbatim in its anchored lines: {quote[:60]!r}")
            for m in LINK.finditer(QUOTE.sub("", body)):
                target = m.group(1)
                if target.startswith(("http://", "https://", "#")):
                    continue
                if not (ROOT / name).parent.joinpath(target).resolve().is_file():
                    problems.append(f"{name}:{a + 1}: link target {target!r} does not exist")
        else:
            prev = [x for x in anchors if x[0] < a]
            if not prev:
                continue
            _, rel, start, end, _ = prev[-1]
            block = [l for l in lines[a + 1:b] if l.strip()]
            text_src, _ = src(rel, start, start + max(len(block), end - start + 1) - 1)
            if ws(" ".join(block)) not in text_src:
                problems.append(f"{name}:{a + 1}: fenced block does not match {rel}:{start}")
    for m in SLUG.finditer(text):
        if not (PREPRINTS / m.group(1)).is_dir():
            problems.append(f"{name}: slug {m.group(1)!r} is not a preprints/ directory")
    return anchors


def main():
    p = measure()
    problems: list[str] = []
    slug_hits = 0
    for name in PAGES:
        text = read_text(ROOT / name)
        slug_hits += len(SLUG.findall(text))
        check_page(name, text, p, problems)

    print("== population ==")
    print(f"diff {BASE}..{UP}: {p['added']} added / {p['deleted']} deleted / {p['modified']} modified")
    print(f"top-level touched: {' '.join(p['top_level'])}")
    print(f"preprints: {p['dirs']} dirs = {p['listed']} listed + {p['superseded']} superseded + "
          f"{len(p['notices'])} notices; {p['pdfs']} pdfs")
    print(f"version notes: {p['versioned']} = {len(p['repairs'])} repairs + {sum(p['citation_only'].values())} citation-only")
    print(f"citation-only families: {' '.join(f'{k}:{v}' for k, v in sorted(p['citation_only'].items()))}")
    print(f"ledger rows {p['ledger_rows'][0]} -> {p['ledger_rows'][1]}; paps {p['sum_paps'][0]} -> {p['sum_paps'][1]}; "
          f"sources {p['sources'][0]} -> {p['sources'][1]}")
    print(f"listed-formalized {p['listed_form']}; stale ids: {p['stale_ids']}")
    print(f"entries {p['entries'][0]} -> {p['entries'][1]} over configs {p['configs'][0]} -> {p['configs'][1]}; "
          f"challenges {p['challenges'][0]} -> {p['challenges'][1]}; scope notes {p['scope_notes'][0]} -> {p['scope_notes'][1]}")
    print(f"new configs {len(p['new_configs'])} carrying {p['new_entries']} entries: {' '.join(p['new_configs'])}")
    print(f"tiers {dict(sorted(p['tier'][0].items()))} -> {dict(sorted(p['tier'][1].items()))}")
    print(f"tier moves {len(p['tier_moves'])}: {' '.join(sorted(p['tier_moves']))}")
    print(f"formalization gain {' '.join(sorted(f for f, (a, b) in p['form_moves'].items() if b > a))} / "
          f"lose {' '.join(sorted(f for f, (a, b) in p['form_moves'].items() if b < a))}")
    print(f"paps moves: {p['paps_moves']}; companion word {p['companion_pre']} -> {p['companion_post']}")
    print(f"resultentry changed {len(p['resultentry_changed'])} ({' '.join(p['resultentry_changed'])}); "
          f"path-only {len(p['path_only'])}; text {p['text_changed']}")
    print(f"032: abstract {p['fam032']['abs_pre']} -> {p['fam032']['abs_post']}, links "
          f"{p['fam032']['links_pre']} -> {p['fam032']['links_post']}")
    print(f"lean/OAI *.lean {p['oai_files'][0]} -> {p['oai_files'][1]}; OAI.lean +{p['oai_imports']} imports; "
          f"noncomputable {p['noncomputable'][0]} over {len(p['noncomputable'][1])} files")
    print()
    print("== checks ==")
    print(f"pages checked: {len(PAGES)}")
    # A needle that matches nothing is vacuous, and a green report is exactly how that stayed hidden:
    # the SLUG pass reported 0 problems while checking 0 tokens. Say so when the count is 0.
    print(f"slug tokens checked: {slug_hits}")
    if slug_hits == 0:
        problems.append("SLUG matched no token on any page: the needle is vacuous, not passing")
    print(f"problems: {len(problems)}")
    for x in problems:
        print(f"  ! {x}")
    ok = not problems
    print()
    print("RESULT:", "green" if ok else f"{len(problems)} problems")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
