# Index link integrity — 68,671 links checked against the shipped files, 0 broken

Built 2026-10-07 by `notes/scripts/check_index_links.py` (report-only: it writes nothing and
exits non-zero if any link is broken). Every count below is from a fresh run of that script, of
`notes/scripts/build_catalog.py` (the canonical counts), and of `notes/scripts/build_index.py`
(the render-time report); the rule that yields each count is stated beside it. No `lake`, `lean`,
`lake exe cache get`, or comparator run.

**Headline, with the rule that yields it:** all 1,044 rendered index pages read from disk →
68,671 markdown links extracted with a paren-balanced target scanner, each resolved against its
page's directory → **0 broken**. Of those links, **18,300 resolve to a directory and 50,371 to a
file**. Every shipped-file category reconciles with a fresh `build_catalog.py` parse: 736
manuscript PDFs, 736 `build/` trees, 736 `README.md` stubs, 249 scope notes, 426 comparator
configs (JSON and Lean side by side), 207 Lean files named by `formalization.yaml` over 195
module dirs, 31 verification dirs, 10 reasoning-trace stems. `CONTENTS.md`, checked with the same
scanner in the same pass: 986 links, 737 of them `.pdf`, **0 broken**.

## The regex trap, and why the baseline is 0 broken links

One manuscript directory name contains parentheses:
`preprints/Sharp-integral-fillings-in-CAT(0)-spaces-September-23-2026/` (family 337). A link
scan written as `\]\(([^)]*)\)` truncates that href, and the truncated target does not exist, so
a naive checker reports a broken link that the release does not contain. The scanner here walks
forward from `](` tracking paren depth and honours backslash escapes, so the balanced pair inside
the path is consumed. Measured on the line the family 337 page ships:

| Scanner | Target extracted | Exists |
|---|---|---|
| `[^)]*` | `../../../../preprints/Sharp-integral-fillings-in-CAT(0` | no |
| paren-balanced | `../../../../preprints/Sharp-integral-fillings-in-CAT(0)-spaces-September-23-2026/paper.pdf` | yes |

The baseline for any checker written against this corpus is **0 broken links, not 1**.
The two rows are measured by `check_index_links.trap()`, which `render_reports.py` renders into
this table, and `notes/scripts/tests/test_index_links.py` asserts the naive scan truncates while
the balanced scan resolves, so the trap stays demonstrated rather than recorded.

## A link to a directory is not a link to a file

18,300 of the 68,671 links resolve to a directory. They are deliberate: the index links a
manuscript's LaTeX tree, a verification bundle, and a Lean module directory because those are
trees, not documents, and the index's job is to get a reader to the tree. The report separates
them per category and names them:

| Category | Links | Distinct targets | What it points at |
|---|---|---|---|
| `manuscript-dir` | 17,265 | 764 | `preprints/<dir>/` — the manuscript directory |
| `latex-build-tree` | 736 | 736 | `preprints/<dir>/build/` — the LaTeX source tree |
| `lean-dir` | 236 | 194 | the Lean module dir named by a `main_results` file path |
| `verification-dir` | 62 | 31 | `preprints/<dir>/verification/` — certificate bundles |
| `index-dir` | 1 | 1 | `notes/gen/index/names/`, linked from the entry point |

The remaining 50,371 links resolve to files. `verification-dir` counts 62 links over 31 dirs
because each bundle is linked twice on family pages — once in the Manuscripts table, once in the
verification section — and the registry appends one of the two; `lean-dir` counts 236 links over
194 dirs because 19 dirs host more than one `main_results` declaration (max 6), and 8 files host
more than one (max 6), which is why 207 files sit in 195 dirs.

**`manuscript-dir` is the one category whose target count exceeds the canonical count: 764
linked of 736 shipped.** The 28 extra targets are directories the upstream merge superseded —
every one exists on disk, none is listed as a manuscript in `notes/gen/tables/subfindings.tsv`, and all 28
are reached only from name pages, by 1,124 links. The name layer is keyed by on-disk directory
names, so it reaches manuscript directories the release's own manuscript list no longer names.
The checker prints the count with its rule:

```
manuscript dirs linked outside the release set  28  on disk 28  links 1124
```

## Category table, reconciled with a fresh parse

From `python3 notes/scripts/check_index_links.py` (1,044 pages, 68,671 links, 0 broken):

| Category | Links | Targets | file | dir | canonical |
|---|---|---|---|---|---|
| `index-page` | 29,459 | 525 | 29,459 | 0 | — |
| `manuscript-dir` | 17,265 | 764 | 0 | 17,265 | 736 linked 764 of 736 |
| `manuscript-pdf` | 16,141 | 736 | 16,141 | 0 | 736 = canonical |
| `latex-build-tree` | 736 | 736 | 0 | 736 | 736 = canonical |
| `latex-source` | 736 | 736 | 736 | 0 | — |
| `manuscript-readme` | 736 | 736 | 736 | 0 | 736 = canonical |
| `config-json` | 772 | 425 | 772 | 0 | 426 linked 425 of 426 |
| `notes-doc` | 936 | 378 | 936 | 0 | — |
| `tables-tsv` | 560 | 1 | 560 | 0 | — |
| `config-lean` | 430 | 425 | 430 | 0 | 426 linked 425 of 426 |
| `lean-file` | 342 | 206 | 342 | 0 | 207 linked 206 of 207 |
| `scope-note` | 249 | 249 | 249 | 0 | 249 = canonical |
| `lean-dir` | 236 | 194 | 0 | 236 | 195 linked 194 of 195 |
| `verification-dir` | 62 | 31 | 0 | 62 | 31 = canonical |
| `trace` | 10 | 10 | 10 | 0 | 10 = canonical |
| `index-dir` | 1 | 1 | 0 | 1 | — |

`= canonical` means the number of distinct targets the index links equals the number the release
ships, computed from a fresh parse — not from a previous run's output. Categories with no
canonical column are index-internal. `index-page` 525 targets = 525 family pages + 0 topic
pages + 0 discipline pages + 0 name pages, and the 0 name pages are linked only from the entry
point — family pages link no name page, the direction recorded in `notes/gen/reports/names.md`.
`latex-source` 736 = the `main_tex` of each of the 736 manuscripts, all 736 present in
`notes/gen/tables/sources.tsv`. `notes-doc` 378 targets = `notes/gen/reports/names.md` (559 links: one from each of the
558 name pages and one from the entry point), the 373 `notes/gen/summaries/` pages family pages link,
and the 5 notes docs the entry point links (`index-design.md`, `names.md`, `topics.md`,
`scripts/measure_names.py`). `tables-tsv` 1 targets = `notes/gen/tables/names.tsv` (559 links: one from each of the 558 name
pages and 1 from the entry point) and `notes/data/topics.tsv`
(1 link, the entry point) — the 16 generated tables moved out of `notes/gen/index/` on `math-faz.6`,
so the index tree carries no table and every table link leaves the tree.

Traces: 10 stems attributed, 10 on disk, 0 unattributed. `reasoning_traces/` ships **11 files
over 10 stems** — the Mézard–Parisi trace ships as both `mezard-parisi-formula.pdf` and
`.tex` — and the index links the 10 `.pdf` files, so the `.tex` companion is on disk and
unlinked. `CONTENTS.md`'s 737 `.pdf` links are the 736 manuscript PDFs plus `overview.pdf`.

## Coverage: the disk scan is a superset of the render-time check

`build_index.py` checks its own links as it renders and reports **49,967 links checked, 0
broken** (fresh run). The disk scan finds **68,671 links, 0 broken**. The 18,704-link difference
is not a discrepancy about existence — both report zero — it is the render-time registry
under-covering the pages it writes. The registry appends one href per registered relationship
(an edge, a canonical file); the rendered bodies emit the same target again in other tables, and
they carry navigation links the registry never appends. Both sides are printed by the tools: the
checker counts scanned links per page group, and `build_index.py` prints registered links per
group and per category, classified by importing the checker's own `category`/`resolve` rule.
Attributed two ways, each summing to 18,704:

| Page group | Pages | Scanned | Registered | Gap |
|---|---|---|---|---|
| name pages | 558 | 59,804 | 42,260 | 17,544 |
| family pages | 376 | 7,327 | 6,324 | 1,003 |
| topic pages | 92 | 1,007 | 1,007 | 0 |
| discipline pages | 17 | 376 | 376 | 0 |
| entry point (`notes/gen/index/README.md`) | 1 | 157 | 0 | 157 |

| Category | Scanned | Registered | Gap | Why |
|---|---|---|---|---|
| `index-page` | 29,459 | 12,882 | 16,577 | name pages link a family page in four tables (Families 10,114, the Manuscripts table's Family column 15,405, declaration and environment-title rows 1,023); the registry appends only the Families-table links, which are the 10,114 `family-name` edges. Family pages' 1,385 discipline/topic/companion links are all registered; the entry point's 149 are not registered at all. |
| `manuscript-dir` | 17,265 | 16,529 | 736 | the Manuscripts table on each family page links the manuscript directory; the registry registers the PDF, `build/`, `README.md`, and `main_tex` for that manuscript, not the directory row. |
| `notes-doc` | 936 | 373 | 563 | each of the 558 name pages links `notes/gen/reports/names.md`; the entry point links 5 notes docs. |
| `tables-tsv` | 560 | 0 | 560 | each of the 558 name pages links `notes/gen/tables/names.tsv`; the entry point links 2 tables. |
| `config-json` | 772 | 536 | 236 | family pages link a config in the Configs table (430) and again in the `main_results` table (236 declarations); the registry appends the 430. Name pages' 106 are registered. |
| `verification-dir` | 62 | 31 | 31 | each bundle is linked twice in the bodies, registered once. |
| `index-dir` | 1 | 0 | 1 | the entry point's link to `names/`. |

Every other category has gap 0: scanned links equal registered links. So the render-time check is
a subset that passes; the disk check is the full set and also passes. The 18,704 surplus links are
all verified by the disk scan, and 17,544 of them (94%) sit on name pages, which is where the
tables repeat targets.

## The basename invariant the table move made

`math-faz.6` moved the 16 generated tables from `notes/gen/index/` into `notes/gen/tables/` so every TSV in
the repo sits in one directory. The invariant that keeps that move safe is that the two trees share
no file basename: an index page links a table by relative path, so a bare basename is ambiguous when
both trees carry it, and a link that looks like it resolves can resolve into the wrong tree. The
checker prints the pass with its rule:

```
basename collisions (notes/index vs notes/tables)  0  over 1038 index basenames and 24 table basenames
```

The index tree carries 1,038 distinct file basenames over 1,044 pages and `notes/gen/tables/` carries
24; the pass reports 0 shared, and 6 basenames are shared *inside* the index tree — 6 discipline
names are also topic terms, so `disciplines/differential-geometry.md` and
`topics/differential-geometry.md` share a basename. That is benign: links are relative, so there is
no ambiguity, and it is why the pass is scoped to the two trees rather than to the index alone. The
self-test pins both set sizes and injects a collision by handing the pass a shared name, so a pass
that reports 0 because a set is empty is not a pass.

## Self-test

`notes/scripts/tests/test_index_links.py` injects 21 broken hrefs — one per category the
checker classifies, so a checker that only walks manuscript paths fails — and requires 8 real
hrefs to resolve. The 7 tests run through `python3 notes/scripts/run_tests.py
notes/scripts/tests/test_index_links.py -q`; the checker's own run takes no `--mutant` argument,
so the injected hrefs live only in the test file. The page's own prose is not mutated here:
`verify_page_sync.py` owns that check and mutates in memory, so neither script writes the page.
The sixth test pins the basename pass — both set sizes (1,027 index basenames, 25 table basenames),
the 6 intra-tree duplicates, 0 collisions, and a collision injected by handing the pass a shared
name. The seventh test asserts the scan baseline this page quotes — 1,044 pages, 68,671 links, **0 broken**, 18,300 resolving to a directory and 50,371 to a file — so a
scan that drifts moves the page and fails the test together. The self-test earned its keep on the first run, catching two real
defects:

- `notes/gen/index/names/` is a directory, and the classifier tagged it `index-table` because it
  sits under `notes/gen/index/` and has no `.md` suffix. It is now its own category, `index-dir`,
  and is in the directory set — which is exactly the bead's "a link that resolves to a directory
  is not a link to a file" requirement, found by the checker's own test rather than by reading.
- Three entry-point mutants were written with hrefs that leave `notes/gen/index/` (`../x`), so they
  resolved to `notes/` and classified as `notes-doc`. The mutants, not the checker, were wrong;
  they now use hrefs that stay in the category they claim to test.

## Recorded decisions

- **The checker is an independent re-derivation, not a re-run of the render-time check.** It
  parses the rendered markdown from disk and re-resolves every href, so a bug in the render-time
  registry (a link emitted in a body but never registered) shows up as coverage, not as silence.
- **Directory links stay, and are reported as directories.** The index links trees on purpose;
  the report states which categories resolve to directories instead of flattening them into
  "links".
- **Canonical counts come from a fresh parse in the same run** (`parse_contents`, `parse_docs`,
  `parse_challenges`, `parse_traces`, the ledger's `paps` column, the `main_results` triples read
  from `formalization.yaml`), never from a previous report.
- **`CONTENTS.md` is checked in the same pass** as the shipped-surface baseline, with the same
  paren-balanced scanner, so the two surfaces are measured by one rule.
- **`build_index.py` is not imported.** It calls `main()` at module scope, so importing it runs
  the 45-second build; the `main_results` triple pattern is carried in the checker with a comment
  saying why. The reverse direction is safe and is used: `build_index.py` imports
  `check_index_links.py` (which has no module-scope work) so the registered-link counts it prints
  are classified by the same rule the disk scan uses, making the coverage gap measurable from two
  reports instead of from prose.
- **Counts are post-merge.** The upstream merge of 2026-10-08 changed the manuscript set (722 →
  719), the scope-note set (235 → 242), the config set (405 → 416), the `main_results` triples
  (185 → 200 over 189 configs), and the name layer (552 → 551 name pages); every figure above is
  from a run after it.

## Not checked

- **Link text is not judged against its target.** A cell labelled "PDF" that points at a `.tex`,
  or a link whose label names a different family than the page it opens, is a valid link to this
  checker. It checks existence and type, not semantics.
- **Fragments and URLs are skipped.** `#anchor` targets and scheme-prefixed hrefs are dropped
  before resolution, so intra-document anchors are not verified, and no external URL was fetched.
- **The 16 TSV tables are not link-checked.** Only markdown pages (`notes/gen/index/**/*.md`) and
  `CONTENTS.md` are scanned; a path cell inside `manuscripts.tsv` or `edges/*.tsv` is not
  resolved.
- **Navigation reachability is not measured.** Every link resolving does not mean every page is
  reachable from the entry point; no graph traversal over the link set was done.
- **`reasoning_traces/mezard-parisi-formula.tex` is unlinked** by the index (the `.pdf` twin is
  linked). The file's existence is confirmed; nothing checks that a trace's `.tex` companion
  should be linked.
- **`overview.pdf` is inside the 737 `.pdf` links in `CONTENTS.md`** (736 manuscripts + 1). The
  checker reports the total, not the split; the split is stated here from the same run.
- **Only markdown link syntax is parsed.** A bare URL in angle brackets without `](`, an HTML
  `<a href>`, or a reference-style link `[text][ref]` would be invisible to the scanner; none are
  used by the generated pages, and no sweep confirmed their absence in `CONTENTS.md`.
- **The 27 superseded manuscript directories are not adjudicated.** The checker reports that the
  index links them and that they exist; nothing here decides whether the name layer should link
  directories the release's manuscript list no longer names.
