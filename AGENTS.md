# AGENTS.md

Companion to `README.md`: context and rules for agents working on the OpenAI Research Catalog
notes. Reading tool, not a verification tool. `CLAUDE.md` is a pointer here — every agent rule
lives in this file and nowhere else.

## Repository map

- `overview.tex` lists the 376 families as `\resultentry{NNN}` entries inside 17
  `\cataloguesection`s — the release's own claims, not ours.
- `preprints/` holds 767 directories — the 736 listed manuscripts, 28 superseded editions, and
  3 withdrawal notices.
- `lean/` holds the formalization: `OAI/` source, `docs/<NNN>.md` scope notes,
  `ComparatorChallenges/*.json`, and `formalization.yaml`.
- `reasoning_traces/` holds 10 published traces in 11 files — the Mézard–Parisi trace ships as
  both `.pdf` and `.tex`.
- `notes/` is the reading ledger: the 24 TSVs under `notes/gen/tables/` — `catalog.tsv` (376 rows,
  22 columns) is the ledger — `README.md`,
  `t0-triage.md`, `conditional.md`, `resolution-tag.md`, `counterexample-tag.md`, `proof-density.md`,
  `counterexample-crosscheck.md` (the 30 counterexample-shaped families outside T0, each claim paired
  with the `main_results` declaration that corresponds to it),
  `t0-chains.md` (the 2 cross-family edges the release records, the literature chain behind 311, and
  the 27 two-manuscript second-pass families with their intra-family citation layer),
  `verification-dirs.md` (the 31 bundles, each one's own entry point, and the family-348 reading),
  `summaries-workflow.md` (the resume protocol for the summary batches),
  `conjecture-standing.tsv` (138 rows, 10 columns — a labeled training-data prior, not a fact) with
  `conjecture-standing.md` beside it, `formalization-deps.tsv` (53 rows, 8 columns — the upstream
  library graph) with `formalization-deps.md` beside it and `dependency-drift.md` (what that record
  implies, read off the pins, the 27 patches, and the lakefile mechanics) beside both,
  `links.tsv` (22 rows, 7 columns — the
  typed-edge inventory) with `links.md` beside it, `scope-exclusions.md` (249 rows — what each scope
  note says its formalization leaves out), `subfindings.tsv` (1201 rows — 736 manuscript rows and 465
  comparator rows, typed by a `kind` column) with `subfinding-pairs.md` (171 families, 531 manuscripts —
  the reading pass that pairs abstract clauses with display titles) beside it,
  `quotes.tsv` (4,067 rows, 9 columns — the `(page, fam, seq, which, path, start, end, head, tail)` locator spec for
  every pair-line quote in `subfinding-pairs.md` and every quoted span the 373 summaries pages carry,
  where `head`/`tail` are the fragments that locate the span inside the `start`-`end` window and are
  resolved against the source at render time; a spec the locator cannot place is seeded to `start` 0
  with empty `head`/`tail` (a measured negative), `mode` is not stored, seeded by `seed_quotes.py`
  and located by `catlib/quotes.py`,
  which shares the pair page's anchor grammar with `catlib/anchors.py` and the summaries span and
  attribution rules with `catlib/summaries.py`),
  `index-design.md` (the index schema decision — store, location, granularity, topic vocabulary — with
  the measured node and edge population that justifies it), `index/` (the rendered index, all of it
  generated: 376 family pages in 17 discipline dirs, 17 discipline pages, 92 topic pages, 558 name
  pages, one entry point; its 8 node tables and 8 edge tables land in `tables/`),
  `topics.tsv` (92 rows, 9 columns — the curated topic vocabulary: term, pattern, family yield, the
  four per-layer counts, status, page) with `topics.md` beside it,
  `names.md` (the name layer — six sources, the subject/citation rule, the rejection ladder, the
  family-title escape, the recorded decisions) with `names.tsv` (5,961 rows) beside it,
  `sources.tsv` (736 rows, 14 columns — the LaTeX source surface of each manuscript: root count,
  resolved main file, section/proof/statement-environment counts, `.bib` count, `.tex` bytes) with
  `sources.md` beside it,
  `named-results.md` (the named-result inventory the manuscript **statements** carry — 18 target-named
  headline statements over 18 families, the three-layer naming record, and the applied 234 → 249
  `resolves_named` scope swap) with `named-results.tsv` **absent** beside it — the page is
  report-fed, not table-fed,
  `formalization-faithfulness.md` (the Lean-vs-manuscript faithfulness read — the mistranslation
  paper's two signatures, the 199 resolved declarations, the 63 carrier bodies, the literal pairing,
  and the `a.e.` surface),
  `summaries/<discipline>/<NNN>-<name>.md`, `templates/` (the page skeletons the renderers read —
  **5** hand-written index skeletons `build_index.py` renders, the `proofs/proof.md.j2` and
  `summaries/summary.md.j2` skeletons `build_proofs.py` and `build_summaries.py` render, plus
  **22** report templates under `templates/report/` that `render_reports.py` renders; a report
  template is hand-edited source, so edit the `.j2` and re-render) — the only place a generated page's text lives, `notes/scripts/`.
- `.beads/issues.jsonl` is the tracked issue store, in bd no-db mode; see the beads section below.

## Dev environment tips

- Shared joins live in `notes/scripts/catlib/` — `paths`, `tsv`, `atomic`, `promote`, `overview`, `ledger`, `preprints`,
  `text`, `yaml`, `anchors`, `bib`, `measure`, `render`, `summaries`, `templates`, `records`, `quotes`, `layout`, `normalizer` (19 modules). Import them (`from catlib import yaml as Y`);
  do not re-implement a join in an extractor. **67** of the **76** scripts do — the rule is
  `^[ \t]*(from|import) catlib`, so a deferred import inside a function counts — including all **24**
  checkers; the nine non-importers are `check_gate_budget.py`, which reads the gate wall log and the
  gate row TSV directly, `diff_outdir.py`, which walks a render's outdir against the in-tree with
  plain `pathlib` and reads no corpus, `dump_template_slots.py`, which reaches the slot dict
  through `render_reports.py` and never touches the registry, `measure_needles.py`, which parses the
  test files with `ast` and reads no corpus, `measure_proof_density.py` and `measure_topics.py`,
  which were this rule's two-importers-today case until `math-o3a.3`: each carried
  `from catlib import render as RD` as its only package import, and the sync pass that used it moved to
  `verify_page_sync.py`; and the three render probes
  `measure_render_phases.py`, `measure_render_pool.py` and `measure_render_processes.py`, which import
  `render_reports` and get the joins through it. The gate row keying follows the same
  discipline as the record key: a row is keyable iff every path it reads is named by its L1 list or
  sits inside the five hashed trees, and it performs no read that is not an `open()` — a key names
  only tracked bytes, so a row that reads off-tracked state cannot be keyed and runs every gate.
  `verify_fleet_design.py` is no longer
  on this list: the pass that added its fleet census gave it `from catlib import render as RD` for the
  render diff, so the page it checks is compared through the writer's own code.
  `measure.py` is the writer-side
  measurement API (counts as data, no report formatting) and
  checkers deliberately do **not** import it — a checker that re-derives a count through the page's own
  code proves nothing. `render.py` is the page-vs-writer comparison: a page's count pass proves its
  numbers are measured, and the render-diff proves the page on disk is the bytes the writer renders.
  A script run as `python3 notes/scripts/foo.py` already has `notes/scripts` as `sys.path[0]`, so no
  `sys.path.insert` is needed and `# noqa: E402` markers are not needed with it (measured 0 of each).
  What stays local is a read shape, not a join: `verify_upstream_history.py`'s `git show <rev>:`
  reads of `lean/formalization.yaml` and `notes/gen/tables/catalog.tsv` (a **revision**, which the package does
  not read — it gained `parse_yaml_text` / `parse_overview_text` / `read_rows_from_text` so the parse
  is shared and only the git read is not), and `build_index.py`'s `TRIPLE` regex. The summary-page
  read is in the package: `catlib/summaries.py` carries the Sources-table row, the `[Sn:line]` marker,
  the page's manuscript roots, the lenient `errors="replace"` read of a declared source that may be a
  compiled PDF, and the overview's manuscript-ownership map — so `verify_summaries.py` is no longer a
  library and has **0** importers. The verification-bundle walk is in the package too:
  `catlib/preprints.py` carries `bundle_of` / `bundle_files` / `main_command` / `entry_point` and the
  `MANIFESTS` / `SCRIPT_PREFIX` vocabulary, so the two bundle extractors, the page checker, and the
  renderer classify with one rule; what stays in `extract_verification_dirs.py` is the report shape
  (the numbered heading/command/scope lines, the README-section reconciliation, `families_by_slug`).
  A page quotation is compared with `catlib.text.strip_markup` — the rule that folds quotes and strips
  markup — never with a checker's private copy of it. `build_catalog.py` is a **writer with a shim**:
  it re-exports **10** names, each one because a script still reaches for it through the module, and
  `main()` calls the package through `ledger.` / `overview.` / `yaml.`; a name with no importer is
  dropped, not kept. `compare_abstracts.py`, `extract_subfinding_pairs.py` and `extract_named_results.py`
  import `catlib.overview` / `catlib.ledger` / `catlib.paths` directly. `measure_names.py` stays a
  library: `measure()` is that script's own product (the six-layer measurement `notes/gen/reports/names.md` is
  checked against), and `dir_of` is its tolerance of a non-`preprints/` path over `catlib.paths.owner`.
  `catlib/templates.py` carries the report-template registry (page → checker, 22 entries), the writer's
  per-page slot dicts, the needle derivation and the split-label grouping, so `measure_checker_needles.py`
  and `measure_templates.py` read one registry instead of three re-derivations. The report templates are
  hand-edited source under `notes/templates/report/`; `render_reports.py` renders them (there is no
  builder and no `git show HEAD:<page>` step). `catlib/templates.py` imports the writer at module
  level, so a consumer that the writer imports must import it only inside a function
  (`measure_templates.py`'s `registry()`).
- The digest-keyed record store is `notes/scripts/catlib/records.py`. `manuscript_store()` reads
  `.qwen/cache/records/<key>/manuscripts.jsonl` and returns the records keyed by directory name, built
  over **all 767** dirs under `preprints/` — not the 736 listed manuscripts, because `measure_names.py`
  scans the whole tree and a store scoped to the listed set cannot reproduce its counts. The key is the
  **builder's** (five tree digests + `records.py`'s own source + L1 hashes + args), not the consumer's,
  so a consumer that changes how it reads records does not invalidate records it reads unchanged. A
  record carries derived counts (the `.tex` list, the byte sum, the `\documentclass` roots, the resolved
  main file, the declared environments, the per-name counts, the statement titles, the abstract bodies)
  and never raw `.tex` text — which is why `measure_names.py`'s prose scan still walks files. Consumers
  that read it: `build_sources.py`, `render_reports.py`. Consumers that do **not**: `extract_links.py`,
  `dump_template_slots.py`, `extract_subfindings.py`, `extract_verification_dirs.py`,
  `read_manuscript.py`, `measure_proof_density.py`. `verify_sources.py` keeps its own corpus walk by
  rule — a checker that re-derives through the writer's store proves nothing about the writer. The store
  is untracked (`.qwen/*`), so a cache write never touches the tracked tree. `measure_names.py` is the
  store's second producer: `measure()` reads `.qwen/cache/records/<key>/names.json`, keyed by its own
  source plus `notes/gen/tables/catalog.tsv` and the five tree digests, and its consumers
  (`render_reports.py`, `build_index.py`, `extract_named_results.py`, `verify_named_results.py`) read
  that record, so the 7,552-file walk is paid once per key, not once per process.
- Regenerate the ledger with `python3 notes/scripts/build_catalog.py` — stdlib only, runs in
  seconds, writes `notes/gen/tables/catalog.tsv` and prints the report that every number in
  `notes/README.md` comes from.
- Render the index with `python3 notes/scripts/build_index.py` — it imports the joins from
  `build_catalog.py` and the name measurement from `measure_names.py`, writes `notes/gen/index/`
  (1,044 pages + 16 tables; the tree's byte total is in the report, not transcribed here), and
  prints the report every count in it comes from. There is
  **no manuscript→Lean edge in the release**: `formalization.yaml`
  carries `sources:` (manuscripts) and `main_results:` (config/declaration/file triples) as two flat
  lists with nothing linking them, so the index renders the chain the yaml does support — family →
  config (scope-note links) → declaration → file, 225 declarations over 199 configs reaching 142 of
  376 families — and keeps formalization a per-manuscript flag. A family whose scope note links configs
  that no `main_results` entry names renders as *absent*, never as unformalized. Page slugs are
  mechanical (the title is accent-folded first, then NFKD, strip combining marks, drop
  `$`/apostrophes/`\command`, lowercase, non-alphanumerics → `-`, leading `the-` dropped): 0 collisions,
  max length 93. Folding first is what makes the slug read as the name: `Kollár` → `kollar`, not
  `koll-pardon`; the 10 slugs that carried an escape fragment were renamed by the fold. Index↔summary pairing is by family
  number only — 373 of 376 families have a summary page.
- Names are a measured layer, not a curated one: `python3 notes/scripts/measure_names.py` (a writer —
  it lands the population as the record `.qwen/cache/records/<key>/names.json`; cold ~42 s, a warm run
  reads the store; `--json` dumps the rows, `--check-only` prints the report without landing the record)
  reads six layers — family titles, manuscript directory names, the
  optional titles of 17,263 statement environments, `main_results` declaration names, capitalized prose
  tokens, and `.bib` author surnames. **A title or declaration hit is a subject; a prose or
  bibliography hit is a citation, and only subjects get a page** — 558 pages over 5,961 measured keys,
  5,403 citation-only rows. Quote the split with the rule, never as one count. The mid-sentence
  capitalization test is the name-versus-word gate (`mid >= 3 and low <= max(1, mid // 2)`), and the
  acronym and LaTeX-macro tests are judged on the **dominant surface form over all six layers**: a
  `\cite{OpenAIWidth}` that leaks into a theorem-environment title never appears as prose, so a
  prose-only view cannot see it. `cauchy` reaches 235 families and has **zero** declaration hits — none
  of the 225 `main_results` declarations names it, which is a fact about the release, not an extractor gap.
- Topics come from the hand-authored vocabulary at `notes/data/topics.tsv`, never from derivation, and
  measure it with `python3 notes/scripts/measure_topics.py` (`--check` re-measures all 92 rows and
  exits 1 when a recorded count has drifted). Keep that file **outside** `notes/gen/index/`: the index
  tree is fully generated and a hand-edited file inside it is overwritten by the next build. A family
  carries **zero or more** topics (median 2, mean 2.68 over 1,007 assignments) — topics are a label on
  top of the 17 disciplines, which stay the partition — and a term with no hit is kept as a measured
  negative (4 of 92), not deleted. A listing is a keyword floor over four texts (title, abstract,
  scope note, derived Lean paths); quote per-layer counts, never just the yield.
- Match an accented name on the letters **after** the accent escape: `hler` reaches both `K\"ahler`
  and `Kähler`, `erd` reaches every spelling of Erdős. `overview.tex` apostrophes are inconsistent
  (72 titles ASCII `'`, 8 U+2019), so the text layer folds U+2019 → ASCII before matching. Probe a
  narrowing with the **shipped** pattern: a probe with the looser stem manufactures an exclusion
  that the shipped pattern does not produce.
- Never run `lake`, `lean`, `lake exe cache get`, or `comparator`. `lean/OAI/` is 191,168 `.lean`
  files and 33,259,641 lines; a build is hours on a desktop and buys nothing for categorization.
- Parse `notes/gen/tables/catalog.tsv` with `csv.DictReader(..., delimiter='\t')`, never `split(',')`.
- Count `\cataloguesection` and `\resultentry` by the command at line start: **17** and **376**.
  `overview.tex:28` and `overview.tex:35` define both with `\newcommand`, so a substring count of the
  command name reads 18 and 377.
- Same trap in `preprints/`: a manuscript's root is the `.tex` with `\documentclass` **at line start**
  — over the **736** listed manuscript dirs, **732** have exactly one, **3** have two, **1** has three;
  over all **767** dirs the **3** withdrawal-notice dirs have none. A substring count of the command
  name reads 731 / 4 / 1; the one differing dir
  (`Uniform-Stability-of-the-Spherical-Laughlin-Gap-October-5-2026`) ships a bundled PGF documentation
  macro that defines a macro *mentioning* the command. Main-file resolution (prefer a root named
  `main.tex`, then `paper.tex`, then the single root; flag, never guess, a multi-root dir with
  neither) answers a file for all 736 listed dirs — **0 flagged**. **Every one of the 736 resolved
  main files sits under a `build/` directory** — there is no top-level LaTeX root anywhere in
  `preprints/`, so a `parts[-2]`-style path read is not a manuscript location here.
- Quote a theorem count with its rule. `\begin{X}` for X declared by `\newtheorem` in the same dir,
  minus the non-statement names (`definition`, `remark`, `example`, `notation`, `convention`,
  `procedure`, `construction`, `scope`, `abstract`), is **21,775**; the six-name list
  theorem/lemma/proposition/corollary/claim/conjecture is **21,688**. The 87 gap is `assumption` 22,
  `foundation` 13, `auxproposition` 8, `hypothesis` 8, `auxlemma` 7 and 11 names at ≤5.
  `notes/gen/tables/sources.tsv` carries the declared-rule figure.
- Label source-level facts as source-level. `lean/formalization.yaml` states
  `scope: "Partial progress."`, `automation: methods: [agent]`, `review: status: unchecked`.
  Zero `sorry` in source is not a comparator pass, and it does not mean the library elaborates.
- Report coverage as four layers, never one percentage: 185/736 manuscripts, 249/376 scope notes,
  426 comparator challenges, 225 `main_results` entries over 199 unique configs.
- Treat claim shape as multi-label — 67 families match ≥3 shapes, 57 match none — so a tag is a
  floor, not a census. Keep `resolves_named` and `counterex_broad` ledger columns, not shapes: that
  is what leaves the first-match T0 buckets in `triage_t0.py` untouched.
- Quote a count only with the rule that yields it. The counterexample figures were quoted from a
  reading pass for a day before `COUNTEREX_PHRASE` was written into the generator; no stem variant of
  the quoted vocabulary reproduces 74 / 30. See `notes/gen/reports/counterexample-tag.md`.
- Absence of formalization is not a red flag — 551 of 736 manuscripts are unformalized.
- Read `lean/docs/<NNN>.md` before claiming what a family proves; its `## Scope` section is the
  load-bearing part. It is not an exclusions list, though: **123 of 249 sections state no exclusion
  at all**, and a clause saying an assumption is *not imposed* widens the formalized claim rather
  than bounding it. The read record is `notes/gen/reports/scope-exclusions.md`; re-measure its floors with
  `python3 notes/scripts/extract_scope_notes.py` (report-only) — the 5-phrase list hits 5 of 249 and
  the 24-phrase list hits 45, while reading finds exclusions in 126. Quote a floor with its phrase
  list, never as the number of families with exclusions.
- A `lean/ComparatorChallenges/*.lean` file is a challenge **stub**, not a proof: 426 files carrying
  565 `sorry` occurrences, **all 426** at least one (the glob is top-level: the nested
  `HodgeConjectureCMAbelianVarieties/` tree's 260 `.lean` files sit outside it — one carries a
  `sorry`, so a recursive read reads 427 files and 566 occurrences), while **zero** of the 191,168 files under
  `lean/OAI/**/*.lean` carry a `sorry` tactic — 5 mention the word inside comments. A comparator file states the target the release set itself; the proved version, where it
  exists, lives under `lean/OAI/`. To ask what a formalization assumes, resolve the declaration
  `main_results` names in `lean/formalization.yaml` and read that file — a fully-qualified name like
  `OAI.CHObstruction.main` is a yaml fact and does not occur verbatim in the Lean source.
- Cross-check a claim shape against the formalization with
  `python3 notes/scripts/extract_counterexample_crosscheck.py` — report-only, 0.25 s. Its population
  rule is `counterexample` in the ledger `shapes` column **AND** `tier != T0`: **30** families,
  **21 at T3 and 9 at T2**. The shape fires on **45** families corpus-wide, **15** of them at T0 —
  the bead prose's "21 T0 counterexample-shaped families" is a reading-pass count, not this rule's,
  and both numbers are recorded in the page. `counterex_broad` is a **'0'/'1' ledger column** (75 ones:
  20 T0, 37 T3, 18 T2); a truthiness test over `csv.DictReader` rows counts all 376, so compare with
  `== "1"`.
- Pair a claim with a declaration through the **scope note**, never through the yaml:
  `formalization.yaml` carries no family key, so family→config comes only from the
  `\.\./ComparatorChallenges/(X)\.lean` links inside `lean/docs/<NNN>.md`. Of the **56** configs the 30
  scope notes link, **32** carry a `main_results` entry and **24** carry none — **12** of those gaps sit
  in **8** T3 families, **12** across the **9** T2 families. A T2 family with zero entries is a structural
  absence; a T3 family whose entry is a *positive* classification while the disproven conjecture's
  config has no entry (family 172) is a claim-level gap, and that distinction is the page's finding.
- `theorem main : MainStatement :=` is opaque. The content lives in a `def <Carrier> : Prop :=` reached
  through the declaration file's **import closure** (BFS over `import OAI.*`), not through the directory
  layout — **13** of the 32 declarations are carrier-typed, and a verdict that quotes only the `main`
  line quotes nothing.
- A declaration read must match the **qualified** name as well as the tail, and a carrier read must
  allow `noncomputable`: `lean/OAI/Probability/ThorpRouting/Main.lean:13` writes
  `theorem ThorpNine.main :` and `lean/OAI/Computability/MeanPayoff/Model.lean:113` writes
  `noncomputable def MainClaim : Prop := by`. A bare-tail rule reads 198 of the 199 declarations and a
  `private|protected`-only carrier rule misses 1 of the 63 carriers. Both rules were widened in
  `extract_counterexample_crosscheck.py`; measured over the 30-family counterexample population,
  neither widening adds a row, so `notes/gen/reports/counterexample-crosscheck.md`'s counts are unchanged by them.
- `sorry` in a comparator stub has two rules: **68** over the 56 distinct config files behind the
  population, **109** over scope-note link **occurrences**. The 41-gap is three families, not one:
  **380** contributes 34 (its scope note links `Hirsch` six times and `LinearProgramming` three),
  **109** contributes 4, and family 100's 3 — four links to `CylinderCovering` against one `sorry` —
  is the smallest. Quote the figure with the rule; the extractor prints the per-link number and the
  checker counts distinct files.
- A `preprints/<slug>/verification/` bundle is a finite-arithmetic **certificate**, not a proof, and the
  ledger's `verification` column is a count, not a pointer. Measure the entry point with
  `python3 notes/scripts/extract_verification_dirs.py`: over the 31 bundles, **12** ship a top-level
  `verification/README.md`, **6** a subdirectory one, **5** a top-level script whose name begins
  `verify`/`reproduce`/`run`/`check`, **1** a `README.txt`, and **7 have none** — for 5 of those the run
  command lives in the manuscript README, and for the **2** bundles no README section names at all (both
  family 269) there is no command anywhere: each ships one `verification/rows.txt`, byte-identical
  between them and typeset into the manuscript by `\lstinputlisting`, so the ledger column is the only
  machine-readable pointer. A README section names 29 of the 31 (28 `## Verification`, 1
  `## Run the verification code`). Quote the class counts with the extractor's rule, never as coverage.
- Attribute reasoning traces from the table in `README.md`, never by guessing from filenames.
- Bucket the T0 families with `python3 notes/scripts/triage_t0.py` — it reads `notes/gen/tables/catalog.tsv`,
  writes nothing, and reconciles 127 families over 237 manuscripts. Findings live in
  `notes/gen/reports/t0-triage.md`.
- Measure the chains and the 27 with `python3 notes/scripts/extract_t0_chains.py` — report-only, writes
  nothing. Reproducing the bead's 28 needs **three** conditions at once: `tier == T0`, `paps == 2`, and
  the family id appearing between `## Second pass: the remaining 93 families` and `## What the triage
  shows` in `notes/gen/reports/t0-triage.md`. Repo-wide there are **98** families with exactly 2 manuscripts
  (`T0:35`, `T2:20`, `T3:43`) and **35** of them are T0, 8 read in the first pass — so 27 is a
  reading-pass subset, never a census, and "no coverage signal" holds for **26** of them (268 carries
  `verification = 2`). The bead's 28 counted family 066, which the post-merge ledger puts at T3.
  The release records a cross-family link only as a `result (NNN)` clause in the
  overview abstract, which is what the ledger's `companions` column parses: **2** edges over 376
  families. `companion_word` (`\bcompanion` in the same abstract) fires on **9** families and **0** of
  them carry a `companions` edge — the word is not a link. Findings live in `notes/gen/reports/t0-chains.md`.
- Quote `notes/data/conjecture-standing.tsv` as a prior, never as a literature fact. Its
  `standing_prior_2025` column is the assistant's training-data memory at an early-2025 cutoff,
  self-rated by `prior_confidence`; the repo supplies only `release_claim` and `abstract_line`.
  No row may assert consequence. Intra-corpus citation edges exist and are measured — 431
  release-labelled `.bib` entries resolve to 429 manuscript→manuscript edges over 160 of 376
  families, 122 crossing a family boundary (`notes/gen/tables/links.tsv`) — but the edges are **untyped**: the
  release records no builds-on / contrasts-with relation, so an edge is a citation choice, not
  consequence. The "only 14 of 372 family titles appear in the corpus's `.bib` files" figure this tip
  used to carry is **reproduced by the rule, not by the number** — the same 6-token lowercased title
  prefix over the 425 `.bib` files at glob depth ≤3, counting own-family bibliographies, now reads 13 —
  but its conclusion ("these manuscripts do not cite each other") does not follow; see
  `notes/gen/reports/links.md`.
- Extract the upstream library graph with `python3 notes/scripts/extract_formalization_deps.py`. It
  reads all 191,168 `lean/OAI/**/*.lean` files, so it takes minutes, not seconds, and it refuses to
  write the TSV when a join breaks. Import counts are over `lean/OAI/**/*.lean` — the whole tree
  yields OAI 436,856 / Mathlib 74,603, and the table's `mathlib` row records the same **74,603**
  (21 external roots sum to 74,935 `direct_imports`); the table carries **no** OAI row because OAI is
  the local package, so quote the OAI figure as a whole-tree probe, never as a table value.
  `lean/lake-manifest.json` is read for the report only, never for a column.
- Read `lean/lakefile.lean` (380 lines) with two delimiters in mind. Package labels are wrapped in
  guillemets — `«doc-gen4»`, `«iut»`, `«schoenflies-lean»` — while the deps table keys them plain, so
  any join between the two must strip them first. The two patch-phase arrays list names with **one**
  leading backtick and no closing delimiter, so `` `([^`]+)` `` finds **0** of the 11 pre-resolution
  and 16 `post_update` names; parse with `` re.findall(r"`([^\s`,\]]+)", array_text) ``. Patch
  filenames are built by code (`lean/lakefile.lean:237`), not hand-named, so the `-lean4341` suffix is
  a fact about the toolchain, not a convention.
- Extract the typed-edge inventory with `python3 notes/scripts/extract_links.py` — 20 seconds, writes
  `notes/gen/tables/links.tsv`, prints the report every count in it comes from. Quote an edge with its rule:
  464 is scope-note link **occurrences** and 430 is **distinct configs** (the 34-gap is duplicate
  links inside 13 docs; the ledger `chal` column is the deduped 430), and the ledger `mainres` column
  sums to 203 while the yaml carries 226 entries over 200 unique configs — the ledger's flat-path
  config reader counts one fewer entry and config (225 over 199) because
  `HodgeConjectureCMAbelianVarieties/main.json`, family 032's challenge, is nested rather than flat;
  the same gap reads 426 challenge configs against the 427 on disk and leaves family 032 at T1 where
  the scope-note→main_results rule would make it T3. Manuscript
  ownership is the path component after `preprints`, never `parts[-2]` — keying by `parts[-2]` files
  manuscripts under `build/` and `sections/` and silently makes every cross-family exclusion match
  nothing. The report also reproduces the legacy title proxy (13 over 425 `.bib` files at depth ≤3) so
  the figure the older docs quote is checkable against a command, not just against prose.
- Extract the per-manuscript table with `python3 notes/scripts/extract_subfindings.py` — writes
  `notes/gen/tables/subfindings.tsv` (736 manuscript rows + 465 comparator rows) and prints the reconciliation.
  Read the 4th `\resultentry` field with `build_catalog.read_args`, never with a regex group split:
  the field is a run of `\href{…}{…}` and a group split mis-slices as soon as a display title carries
  a brace. Quote 465 as comparator-table **rows** and 426 as **distinct configs** — the 39-gap is the
  same 13 docs `links.tsv` records (071, 079, 100, 107, 109, 115, 130, 134, 274, 275, 293, 379, 380),
  so a per-family `set()` over a table reports 426 rows and is wrong. A display title is link text, not
  a sub-result, and it is not
  the manuscript's own title — the `preprints/` directory name is. Pairing has been read for 171
  families (531 manuscripts) in `notes/gen/reports/subfinding-pairs.md`: 215 sub-finding clause pairs and
  167 headline clause pairs accepted, 24 clauses recorded unmatched, 382 of 531 titles claimed by a
  clause and 149 by none. Quote the display text verbatim — the release is inconsistent about capitalization
  (`Correspondence coloring graphs…` vs `Equivariant Jiang--Su Stability…`) and about dashes
  (`Lieb--Thirring` vs `Lieb–Thirring`), so a normalized title is not verbatim.
- Extract the pairing population with `python3 notes/scripts/extract_subfinding_pairs.py` — report-only,
  writes nothing. Its population rule is (probe phrases `also prove`, `independ`, `also establish`,
  `as a consequence`) AND ≥2 manuscripts, union the ten named densest targets, union band 1 (exactly 2
  manuscripts and no probe word), union band 2 (3-4 manuscripts and no probe word), union band 3 (5 or
  more manuscripts and no probe word): 171 families, 531 manuscripts. Band 1 is `math-el4.9`'s addition —
  75 families over 150 manuscripts — and band 2 is `math-el4.10`'s — 37 families over 119 manuscripts;
  band 3 is `math-el4.11`'s — the rule reads 19 families over 141 manuscripts, 9 of them already the
  named densest targets (034 carries a probe word), so the band adds 10 families over 59 manuscripts.
  The three bands cover every multi-manuscript family, so the population is the whole multi set.
  **The bead's "51 of them also use multi-claim language" does not reproduce.** The four
  per-phrase counts (25 / 35 / 5 / 1) reproduce exactly over all 376 abstracts only when the second is
  read as the stem `independ` (`independent` gives 34), and their union over the 171 multi-manuscript
  families is 40, not 51 — nine of the bead's ten named densest targets sit outside its own 40. Rules
  tried and rejected: `also` (56), `both ` (48), `companion` (10), `together` (8), ≥2 prove-verbs (33),
  ≥2 sentences with a prove-verb (32), ≥3 sentences (73). Same shape as the counterexample 74 / 30 case;
  see `notes/gen/reports/counterexample-tag.md` and the population section of `notes/gen/reports/subfinding-pairs.md`.
- Seed the quote-spec table with `python3 notes/scripts/seed_quotes.py` — a writer that lands
  `notes/gen/tables/quotes.tsv` (4,067 rows, 9 columns) through the promote registry and resolves every spec
  against the file its `path` names, requiring the resolved span to be the page's quote in its own
  class. A spec is `(page, fam, seq, which, path, start, end, head, tail)`: it names the source file, the
  line window the quote sits on, and **the head/tail fragments that locate the span inside the window**.
  The pair-line renderer re-resolves the locator against the source at render time; the summaries
  renderer reads the data file's quotes block, not this table. `mode` (raw/folded/none) is not stored (a
  generated page has no independent quote to classify — the class is derived from the resolved span, raw
  when it is the page quote byte-for-byte, folded when equal only after `catlib.text.strip_markup`). **Page breaks
  inside a quote are the common case, not the edge:** a spec names a window and the locator joins it as a
  LaTeX paragraph — a line break is one space, and a line's own trailing space is not a second. **Locate on
  raw bytes, never on the folded line:** `catlib.text.strip_markup` is lossy on math, `overview.tex:505`
  folds to `for $04$, establishing` and the clause is gone. The shortest-span rule is load-bearing:
  first-head-then-first-tail fails 6 of 754 (families 018, 114, 150, 247, 262, 336), shortest-span fails 0.
  **The page's quotes are normalized, not verbatim** — some summaries spans are fold-equal, not
  raw-equal, so the resolved `span` carries the source markup the page drops; the 2,694 summaries rows are
  seeded to `start` 0 with empty `head`/`tail` as measured negatives, not deleted. **The TSVs are csv-written and csv-read:**
  `csv_text` quotes a cell containing a quote character per RFC 4180, so `csv.DictReader` reads the field
  back verbatim, and `verify_tsv_quoting.py` flags a `"` that is not at a field start — the rule GitHub's
  TSV viewer applies, and the one Python's lenient reader never reports. `--check-only` measures and
  writes nothing; the gate runs the writer row and the `run_tests.py` row for
  `notes/scripts/tests/test_quotes.py` (**16** tests).
- Compare the two abstracts a family ships with `python3 notes/scripts/compare_abstracts.py` — report
  only, `--tsv` writes `notes/gen/tables/abstracts.tsv`. **The `overview.tex` abstract is a rewritten paraphrase,
  not the manuscript abstract: 0 of 736 manuscript comparisons and 0 of 376 family best matches read
  identical or abridged.** The claim-shape tags are keyed to that paraphrase, so a tag is a claim about
  the summary, not about the manuscript. Median family best match is 0.235; 288 of 376 families
  disagree with the overview on at least one shape. The overview under-flags every shape except
  `resolution`, which it over-flags (143 of 376 families vs 153 of 736 manuscripts). For a
  multi-manuscript family a low per-manuscript ratio is expected — the overview is a synthesis of
  several manuscripts (368 merges $p\le2$ with $p>2$; 240 merges a ZFC theorem with a CH obstruction),
  so quote the unit with the number. See `notes/gen/reports/abstracts.md`.
- Extract the named-result inventory the manuscript **statements** carry with
  `python3 notes/scripts/extract_named_results.py` — report-only, writes nothing; run it twice and diff,
  the 187-line report is byte-identical. Headline statements are `theorem`/`maintheorem`/`thm` begins:
  2,523 begins, **1,705 titled per line** (a whole-text scan reads 1,715 because 10 titles span a
  newline). **Zero of the 18 target-named headline titles pair a target noun with a resolve verb** — the
  release names conjectures in manuscript names, abstracts and prose, and in the overview **title**, not
  in statement captions, so `resolves_named` is evidence-backed by the record rather than by theorem
  text. Match `catlib.ledger.TARGET_NOUN` **case-insensitively** on directory names, theorem titles and
  overview titles: the ledger rule sees lowercase abstracts, and a case-sensitive match on those
  capitalized surfaces undercounts. The applied scope is a **union** — title ∪ abstract, both lowered
  together, 234 → 249 with removals 0; the 15 additions are 022 039 044 096 097 151 156 192 209 263
  289 293 297 347 367. A strict title+abstract *replacement* — both regexes on the raw concatenation —
  reads 150 (94 removals, 10 additions) and a case-sensitive raw-title read (target noun in the title,
  verb in the lowered pair) yields 147 (102 removals, 15 additions); **both pairs are measured against
  the abstract-only 234**, which is what the extractor's report line subtracts
  (`extract_named_results.py:383`). `render_reports.py:543` subtracts the **applied 249** instead and
  renders "148 (101 removals)" — a different rule (target noun case-insensitively in the title, verb in
  the lowered abstract) that reads 148 and differs from the raw-concatenation set on **128**
  families (the symmetric difference: 63 one way, 65 the other). Quote a removal count with its baseline and its rule.
  Findings: `notes/gen/reports/named-results.md`.
- `notes/gen/tables/sources.tsv`'s `abstract` column is a per-directory **flag**, not an occurrence count: the
  corpus ships 739 `abstract` environments over 736 manuscript directories (057, 039 and 056 each ship
  two), and every one of the 736 directories has at least one.
- A proof **count** is a document-length proxy, not a density. Tested 2026-10-08 with the decision bar
  written into the script header before the data was read (AUC ≥ 0.65 **and** p < 0.01, plus a tex-KB
  size control at the matching scale): the three raw measures clear **both** T0 > T2 and T0 > T3 —
  proofs per family 0.667 / 0.674, statements per family 0.671 / 0.676, proofs per manuscript
  0.709 / 0.770 — and every one is within 0.03 of the tex-KB control (0.705 / 0.769), so all three
  are size-explained; the two genuine density measures are NULL on every tier pair — proofs per
  statement 0.485 / 0.458 / 0.474, proofs per KB 0.502 / 0.467 / 0.472, the ratio being ≈0.97
  corpus-wide and tier-independent — and no claim shape clears the bar. Direction is opposite the
  naive reading: T0, the least-formalized tier, carries the most proofs per manuscript (median
  30.000) because its manuscripts are the largest (168.206 KB vs 89.041 in T3). **No ledger column
  was added.** Findings in `notes/gen/reports/proof-density.md`.
- Distinguish generated from hand-written **before** editing anything under `notes/`: the ownership
  manifest is `notes/scripts/README.md`, and it is the only place that answers "whose bytes are
  this". It is also the script inventory: every script under `notes/scripts/` is listed once as
  writer, report-only or checker, with what it writes and the gate command the gate list runs for it
  — **21** writers, **31** report-only, **24** checkers, plus the page's own checker as the 25th
  checker and 77th script — and the fourth class, scratch, is recorded by rule: **scratch lives under
  `.qwen/tmp/`, a permanent script lives under `notes/scripts/`**, so a probe that a later pass
  re-runs is promoted and gets a table row before it gets a gate command. `math-o3a.3.4` is that rule
  realized: the audit-hook probe moved from `.qwen/tmp/a11_open_probe2.py` to
  `notes/scripts/measure_open_probe.py`, and the gate does not run it because a record carries a wall
  time per target, so a twice-run byte diff of a record is a timing artifact. `math-faz.1` is the rule
  realized twice: the two notes-move probes moved from `.qwen/tmp/notes_move_probe.py` and
  `.qwen/tmp/notes_block_probe.py` to `notes/scripts/measure_move_surface.py` and
  `notes/scripts/measure_anchor_blocks.py`, and the gate does not run them because a pass re-runs them
  by hand before and after each move.
  Scripts and generated files are **not** 1-to-1: of the **76** scripts, **21** write
  (`build_catalog.py`, `build_sources.py`, `build_index.py`, `build_summaries.py`, `build_proofs.py`,
  `build_index_db.py`, `compare_abstracts.py` — with `--tsv` only — `extract_formalization_deps.py`,
  `extract_links.py`, `extract_subfindings.py`, `extract_summary_data.py`, `render_reports.py`,
  `measure_open_probe.py`, `measure_names.py`, `seed_quotes.py`, `extract_named_results.py`,
  `measure_templates.py`, `measure_checker_reads.py`, `measure_gate_rows.py`, `measure_check_calls.py`
  and `fix_blank_cites.py`) and **55**
  write nothing, and `build_index.py` alone renders **1,060** files. **Five** of the writers are
  record producers or land an untracked database — `measure_names.py` lands `names.json`,
  `extract_named_results.py` lands `named_results.json`, `measure_templates.py` lands
  `templates.json`, `measure_check_calls.py` lands `check_calls.json`, `build_index_db.py` lands
  `fts.json` and `index.db`, all under `.qwen/cache/records/<key>/`, which the `.qwen/*` rule keeps
  untracked, so they are the writers with no tracked artifact and the writer targets the
  promote-and-verify byte comparison cannot read. Each
  is a consumer's key, not the consumer's own, so a consumer that changes how it reads a record does
  not invalidate records it reads unchanged. A record carries derived counts, never raw `.tex` text,
  which is why `measure_names.py`'s prose scan still walks files. Of the **24**
  `notes/gen/tables/*.tsv`, all **24** are generator output — 8 written by the ledger scripts
  and 16 rendered by `build_index.py` — and the hand-authored tables are the three under
  `notes/data/`: `notes/data/topics.tsv` (the curated vocabulary `build_index.py` reads),
  `notes/data/conjecture-standing.tsv` (the training-data prior) and `notes/data/themes.tsv`
  (the 10-theme cross-family reading layer no script reads) — regenerating the first two
  destroys the file. `notes/gen/index/` is generated wholesale: edit
  `build_index.py` and re-render, never format or hand-edit a page. The only basename shared between
  `notes/` and `notes/gen/index/` is `README.md` — the ledger readme and the index entry point. The
  rendered topic table is `notes/gen/tables/topics-rendered.tsv`, renamed from `topics.tsv` because the
  vocabulary's header ends `status  note` where the render's ends `status  page`, which made a
  reference to `topics.tsv` without its directory ambiguous.
- Lint `notes/scripts/` with `notes/scripts/lint_scripts.sh`, which runs `.venv/bin/ruff check
  notes/scripts/`, `.venv/bin/mypy notes/scripts/` and `.venv/bin/pylint notes/scripts/` and prints
  each tool's exit code — all three exit 0. `pylint` needs `PYTHONPATH=notes/scripts`, which the
  driver sets; without it pylint reports `E0401: Unable to import 'render_reports'`. The venv is
  `.venv/` (uv-managed, untracked, CPython 3.12.13) and the configs are `ruff.toml`, `mypy.ini` and
  `.pylintrc` at the repository root; each carries its exemptions as comments with the dated count and
  the reason, and every count is re-derivable by running the rule alone (`ruff check --select X`,
  `pylint --enable=X --disable=all`, `mypy --check-untyped-defs`). The strict probe's findings are the
  annotation backlog — queue state, tracked in bd, not a page. A linter autofix is a corpus-wide
  edit: prove it with the gate, whose promote-and-verify assertion compares the cached bytes with the
  promoted bytes for every tracked artifact, not with the linter's own exit code.
- Project skills live in `.qwen/skills/` — `proof-triage` routes ledger work,
  `auto-skill-lean-formalization-coverage-audit` carries the measurement method.

## Testing instructions

- Nothing here builds; the test suite is the pytest modules under `notes/scripts/tests/` — the checker
  measures, the test file injects — with the gate running the extracted self-tests as `run_tests.py` rows.
- Every writer takes `--check-only`: the run does its full measurement, prints its report, and writes
  nothing. Prove the mode by running a writer plain, then with the flag, diffing the two reports (the
  write announcement is the only line allowed to differ) and confirming `git status --porcelain` is
  unchanged by the flagged run. The read-only gate pool is the block that runs rows with this flag.
- The whole-tree test is the gate list at `notes/scripts/gate.py`: **90** invocations — the **17**
  writer rows (16 of the 21 writers; the five the gate does not run are `build_index_db.py`,
  `extract_summary_data.py`, `fix_blank_cites.py`, `measure_gate_rows.py` and `measure_open_probe.py`),
  the 49 report-only rows (including `check_summary_manuscripts.py`,
  `locate_summary_quotes.py`, `check_index_links.py` plain and its extracted self-tests row, and the
  twenty-six extracted self-tests rows, from
  `run_tests.py notes/scripts/tests/test_scope_exclusions.py -q` to
  `run_tests.py notes/scripts/tests/test_quotes.py -q` — the full list is in
  `notes/scripts/README.md`; `read_manuscript.py` is the one script it does not run), and **24**
  checker invocations: `verify_page_sync.py --both` (**1**) and **23** plain-only rows for the
  checkers whose self-tests are extracted. No checker carries a `--mutant` branch any more.
  The list is one array, `ROWS`, of (spec, needs, writes) triples over the
  generated artifacts: a row starts as soon as every row that writes its `needs` has finished, each
  row writes its own `.line` file, and the report prints the `.line` files in list order after the
  last row, so the report is the same bytes a serial run prints. `GATE_POOL` is the concurrency cap,
  **12** rows, sized by measured RSS (6.1 Gi available with the model server loaded, the two heaviest
  rows peak at 415 MB), not by core count; `GATE_POOL=1`
  runs everything serially — that is the baseline the pooled report is diffed against. A row in the
  pool must spawn no writer: the render of `notes/development/index-links.md` runs `build_index.py` as a child,
  so the render children run with `--check-only`. Run it once: the driver snapshots the md5 of every
  generated artifact and `git status` raw, and prints the promote-and-verify assertion the gate's own
  `verify_cache_promotion.py` row carries — for every tracked artifact, the bytes landed under the
  builder's key must equal the bytes on the tracked path, and the key is computed from the current
  `git rev-parse HEAD:<path>` tree digests, so a key that no longer matches HEAD makes its records
  missing and the row fails. `notes/scripts/README.md` carries
  the gate command for every row. One driver at a time, and stop it by
  process group, never by PID. `notes/scripts/gate_driver.sh` runs the list once and writes the
  report, the md5 and `git status` snapshots, the failures file, the assertion row and the head diff
  under `.qwen/tmp/reports/`.
- Run the generator once: `verify_cache_promotion.py` asserts that the bytes cached under its key
  equal the bytes on `notes/gen/tables/catalog.tsv`, so the twice-run byte diff is gone.
- Check the report's reconciliation lines after every change: 376 families, 736 manuscripts,
  **187** formalized manuscript paths (`formalized (yaml)` — the count of paths in
  `formalization.yaml`'s `sources:`), 249 scope notes, 426 challenges, 225 `main_results` entries over
  199 configs, and both `overview.tex` ↔ `CONTENTS.md` cross-checks reading 0. The 187 is two more
  than the 185 listed manuscripts `paps_form` counts: `formalization.yaml` names two manuscripts the
  overview does not enumerate — the superseded
  `Taming-implies-compatibility-on-four-manifolds-September-23-2026` (family 342 lists its October-6
  re-issue) and `VP-and-VNP-are-different-November-23-2026`, subsumed by the November-24 preprints.
- Confirm the discipline table sums to 376 / 249 / 736 / 185 — the last is `paps_form`, the
  per-manuscript formalized flag, which counts only listed manuscripts.
- Quote a count only from a fresh generator report, never from a previous run's output.
- Confirm a new tag discriminates before quoting it: the `conditional` tag flagged 9 families and
  5 were not assumptions. `notes/gen/reports/conditional.md` is the model for a reading pass.
- Parenthesized manuscript paths need `preprints/(?:[^\s(){}\\]|\([0-9]+\))*\.pdf`; excluding
  `{}` and `\` is what keeps the read honest — the strict rule gives **736** matches, **736**
  distinct, **0** of them absent from disk, exactly the manuscript list, while a looser class
  (excluding only `\s` and parentheses) glues adjacent `\href` targets into one string: it reads
  735 distinct, **1** of which is not a file, and loses 2 real paths. A phantom is a glued match,
  not an extra manuscript.
- Check every `notes/gen/summaries/` page with `python3 notes/scripts/verify_summaries.py`
  before reporting it green — it resolves every `[Sn:line]` marker against the shipped file, checks
  every quotation against the lines it cites, counts a File cell that resolves under both roots as a
  problem, and writes nothing. Its mutants live in
  `notes/scripts/tests/test_summaries.py`, run with
  `python3 notes/scripts/run_tests.py notes/scripts/tests/test_summaries.py -q`: a real quotation
  corrupted in each form the page uses (inline, inline wrapped across lines, block quote), one
  fabricated quotation, the manuscript root retargeted to a superseded sibling, and a bare locator
  citation moved above the family's own block. The tests mirror the checker's own selection — the
  first target of each form per page, and a page whose target has no word boundary is skipped — and
  the criterion is that the pass flags the page, so a mutation inside a unit with no usable citation
  counts as flagged by the `NO CITATION` branch. Quote the report by its form names: a page with no
  quotation marks at all is proven only by the block-quote mutant. The checker measures, the test file
  injects; the checker no longer carries its own `--mutant` branch.
- Check `notes/gen/reports/abstracts.md` with `python3 notes/scripts/verify_abstracts.py` and its extracted
  self-tests with
  `python3 notes/scripts/run_tests.py notes/scripts/tests/test_abstracts.py -q`
  before quoting any of its counts — the checker resolves every `[S#]` marker to a Sources-table row,
  requires every row cited at least once and every table path to exist, checks every quotation
  verbatim-modulo-whitespace against the text its marker's file carries, re-derives all 45 count
  phrases from `compare_abstracts.measure()`, and diffs the page against the writer's render. The test
  file injects the twelve defects — a quotation word altered, a quotation fabricated, a quotation
  repointed at a table row that cannot carry it, a marker deleted, a marker absent from the table, a
  table path missing on disk, the headline count, a tag-table row, a bucket count, the disagreement
  count, a multi-abstract directory name, and a prose count outside the phrase list, which only the
  render diff can see — and asserts the pass that owns each one flags it. The checker measures, the
  test file injects; the checker no longer carries its own `--mutant` branch.
  Read `overview.tex` through
  `build_catalog.parse_overview()`, never with a `\resultentry` regex: the abstracts contain braces, so
  a `[^{}]*` group silently drops the math-heavy families, which are the ones being quoted.
  `python3 notes/scripts/compare_abstracts.py --tsv` writes `notes/gen/tables/abstracts.tsv`; run it once and
  `verify_cache_promotion.py` asserts that the bytes cached under its key equal the bytes on the TSV —
  376 rows — and `--mutant` must catch all 7 injected corruptions.
- Check `notes/gen/reports/named-results.md` with `python3 notes/scripts/verify_named_results.py` before
  quoting any of its counts — it resolves every `path:line` anchor and every bare `:NNN` overview anchor
  against `famline`, re-derives all 65 count phrases from `extract_named_results.population()`, checks
  the 18-row target table against that population and the ledger, and matches every `*"…"*` quotation
  against the file its pinned anchor names. The thirteen injected mutations live in
  `notes/scripts/tests/test_named_results.py`, run by the `run_tests.py` gate row: the
  `resolves_named` share, the titled-per-line count, a family dropped from a family list, an inline
  quotation's word, an overview quotation's word, an invented quotation, an anchor line past the file's
  end, an anchor path that does not exist, a table tier, the applied column's count, a bare anchor
  shifted by one, a paraphrase dressed as a quotation, and a per-command count in the headline-begins
  row that no count phrase reads — the last is caught only by comparing the page with the writer's
  render of it. Each needle is measured specific: it fires for its own fault and for no other. The
  clean test pins the population the passes report, **as joins where the ledger can produce the
  figure**: `ndirs` equals the ledger `paps` sum, and the prose sentence and window counts equal the
  ledger's family count. The resolution passes are pinned as **derived floors**: each pass counted
  exactly the population its own rule reads off the page — the anchor pass counts distinct
  `(path, line)` pairs, the bare-anchor, table-row and quotation passes count every shape their regex
  finds — and each population is required non-zero, so 0 problems means every shape resolved. The `.tex`
  file count is pinned as a **walk equality**: the test walks `preprints/` at glob depths 1-4 itself,
  measuring depth relative to `preprints/` so the root prefix does not shift every file past the bound.
  The count-phrase pass is pinned by an equality (the re-derived count equals the population's total)
  and the sync pass by zero problems; the remaining population figures are pinned as **relations** they
  must satisfy, not as recorded numbers: the titled and headline-titled counts are non-zero and bounded
  above by the begins count (the whole-text titled count by the titled count, the no-headline count by
  the ledger's family count), the per-command environment split sums to the begins count, the
  additions, core and directory-name sets each sit inside the applied `resolves_named` scope which sits
  inside the title-union set, and the subject-hit, subject-key and target populations are non-zero with
  the generic count at zero. `test_ledger_joins_fire_on_faults_the_literals_miss`
  proves a `paps` decrement and a dropped family row break the joins while every page pass stays
  silent, and `test_resolution_floors_fire_on_a_page_that_carries_nothing` strips every shape each pass
  reads and shows the equality holds at 0 while the floor fails. `main()` reads no
  argv, so `--mutant` is inert, and `population()` is under `functools.cache`, so the fifteen
  `check()` calls the row makes pay the 7,991-file walk once. It writes nothing; run it twice
  and diff — the report is identical. Quote a quotation's anchor as the checker pins it: a manuscript
  sentence wraps across 1–4 source lines, so the anchor is the **prose-coordinate** line the extractor
  reports, not the line the sentence ends on.
- Run `python3 notes/scripts/measure_proof_density.py` before quoting a proof-density figure —
  it re-derives every AUC and p from `notes/gen/tables/sources.tsv` joined to `notes/gen/tables/catalog.tsv` by family
  number, gates on the population (736 rows, 736 distinct dirs, 376 families on both sides, per-family
  source rows == ledger `paps`, 20,801 proofs, 21,775 statements, tier counts 142/106/1/127, positive
  `tex_bytes`, every source dir present under `preprints/`), and self-tests the statistic against 5
  hand-computed AUCs. Its extracted self-tests are in
  `notes/scripts/tests/test_proof_density.py`: that file injects the eight row faults (a sources row
  dropped, a proofs count +1, a statements count +1, a family renamed, `tex_bytes` zeroed, a tier label
  flipped, a dir row duplicated, a negative proofs count) and asserts each needle fires for its own
  fault and for no other; the tier needle is `'T0': 129` rather than the whole dict, because the gate
  prints the tier counts in set-iteration order, which is not stable across processes. The clean test
  pins the population the gates report, **as joins where the ledger can produce the figure**: distinct
  dirs equals rows, the ledger `paps` sum equals rows, the family sets are equal on both sides, each
  family appears once in the ledger, the tier counts sum to the family count, and the formalized join
  compares the `formalization.yaml` `sources:` set with each family's `paps_form`. The proofs and
  statements sums stay literal. `test_formalized_invariant_catches_what_the_literals_miss` proves a
  `paps_form` flip leaves every literal pin and every gate silent, so the join is the only witness.
  The page check is **not** here: `verify_page_sync.py` owns the
  render diff and mutates the page in memory, so this script never writes `notes/gen/reports/proof-density.md` and
  `main()` reads no argv, making `--mutant` and `--quiet` inert. It writes nothing; run it twice and
  diff — the report must be identical. Ties score 0.5, so `([1,2,3],[0,1,2])` is **7/9**, not 6/9, and the ranks
  must be assigned over the **jointly sorted** pooled sample — sorting each group and concatenating
  gives every AUC as 0.000 with absurd p-values.
- Check `notes/gen/reports/scope-exclusions.md` with `python3 notes/scripts/verify_scope_exclusions.py` and its
  extracted self-tests with
  `python3 notes/scripts/run_tests.py notes/scripts/tests/test_scope_exclusions.py -q`
  before quoting any entry — the checker requires exactly one row per scope note on disk, checks every
  `lean/docs/NNN.md:<line>` anchor falls inside that file's `## Scope` span, requires each quotation
  verbatim on the line it cites, and re-measures all seven Measurements-table numbers from the files.
  The test file injects the seven defects — a corrupted quotation, a citation outside the `## Scope`
  span, a fabricated quotation, a paraphrase dressed as a quote, a quotation cited to the wrong line
  inside the section, a deleted family row, and a prose count that only the diff against the writer's
  render of the page can catch — and asserts the pass that owns each one flags it. The checker measures,
  the test file injects; the checker no longer carries its own `--mutant` branch.
  `extract_scope_notes.py` is report-only: it writes nothing and is where the page's counts come from.
- Check `notes/gen/tables/subfindings.tsv` with `python3 notes/scripts/verify_subfindings.py` before
  quoting a row — it re-derives every manuscript row from `overview.tex` (path, display title,
  formalized flag, tier) and every comparator row from its scope note's table **in order**, requires
  each path and each `.lean` file to exist on disk, requires each family's row count to equal the
  ledger's `paps`, requires `seq` to run 1..n per family and kind, rejects a field a kind never fills.
  Its seven mutants live in `notes/scripts/tests/test_subfindings.py`, run with
  `python3 notes/scripts/run_tests.py notes/scripts/tests/test_subfindings.py -q` — a display title
  renamed, a path moved off the `overview.tex` path, a formalized flag flipped, a tier flipped, a
  comparator statement renamed, a comparator row deleted, and a same-family row swap, each asserted
  against the pass that owns it. The path mutant is caught by the comparison with `overview.tex`, not
  by the on-disk branch: the checker tests the *truth* path for existence, so a mutated row path hits
  the mismatch branch first and no mutant can reach the on-disk branch. The checker measures, the test
  file injects; the checker no longer carries its own `--mutant` branch. Run
  `python3 notes/scripts/extract_subfindings.py` once: `verify_cache_promotion.py` asserts that the
  bytes cached under its key equal the bytes on the TSV.
- Run `python3 notes/scripts/extract_subfinding_pairs.py` twice and diff: the report must be identical.
- Run `python3 notes/scripts/measure_index_sizes.py` twice and diff: the report must be identical. It
  writes nothing, and every count in `notes/development/index-design.md` comes from it. It prints two byte sums
  that are not interchangeable — `ledger set bytes (5 named TSVs)` and
  `all notes/gen/tables/*.tsv bytes` — quoted with the rule, never as a value in this doc: a TSV re-seed moves
  them, and only the report and the page carry the figure. Its INDEX section reads its table row counts from
  the generated files under `notes/gen/index/`, not from the upstream counts they were built from.
- Check `notes/development/index-design.md` with `python3 notes/scripts/verify_index_design.py` before quoting the
  schema — it resolves every backticked `path:line` anchor of any extension (a mistyped
  extension fails, it is not skipped), matches each fenced block against the nearest preceding anchor,
  and re-derives all 83 count and byte phrases from `measure_index_sizes.population()` (schema-table row
  counts from the rendered TSVs themselves; byte phrases scoped to the five TSVs the page tabulates,
  so `sources.tsv` and `topics.tsv` are not demanded). The fifteen injected mutations are in
  `notes/scripts/tests/test_index_design.py`, run by the `run_tests.py` gate row: an anchor line
  shifted, an anchor file renamed, a block line altered, the node total, the namespace disagreement
  count, the citation-edge count, an abbreviated anchor, the substring-rule counts, the raw-bib
  projection, a rendered schema row count, the ledger-set byte total widened to the all-TSV sum, the
  all-TSV total swapped with the ledger set, the index tree byte total, the disk link count, and a
  schema-table byte column no
  count or size phrase covers — the last is visible only in the diff against the writer's render. Each
  needle is measured specific: it fires for its own fault and for no other, and the render-diff line
  fires for every fault, so no needle is that line. The clean test pins the population the passes
  report, **as joins where the ledger can produce the figure**: families equals the ledger family set,
  manuscripts equals the ledger `paps` sum, formalized equals the ledger `paps_form` sum, the two
  comparator surfaces count the same configs, and the `main_results` entry count exceeds the unique
  config count. The census counts are pinned as **walk equalities**: the test walks `preprints/`,
  `lean/OAI/`, `notes/gen/index/`, `notes/gen/tables/` and `reasoning_traces/` itself, and the population's count
  must equal the walk — 767 preprint dirs, 191,168 `.lean` files, 1,044 index pages, 16 index tables,
  11 trace files folding to 10 distinct stems. The rest stay literal: 9 anchors, 3 block lines, 83 count
  and byte phrases, 0 sync
  problems, 2,825 nodes over 3,582
  resolved edges (17,803 raw), 429 citation edges over 122 cross-family, 249 scope notes, 765 module dirs,
  17
  disciplines against 33 Lean dirs, 31 verification bundles, 529 `.bib` files with 14,221 entries and
  431 hrefs, over 1,044 index pages; the two byte sums (ledger set and all-TSV) and the index tree
  total are re-derived by a disk walk in the test, not pinned here; 68,671 disk links with 0 broken
  and 18,300 resolving to a directory, and the substring counts 18 / 377 against the brace-qualified
  17 / 376. `test_ledger_joins_fire_on_faults_the_literals_miss` proves a
  `paps_form` and a `paps` decrement break the joins while every page pass stays silent. `main()` reads no argv, so `--mutant` is inert, and
  `population()` is under `functools.cache` (`:66`), so the fifteen `check()` calls the row makes pay
  the index-tree walk once. It writes nothing.
- Run `python3 notes/scripts/build_sources.py` once: `verify_cache_promotion.py` asserts that the bytes
  cached under its key equal the bytes on `notes/gen/tables/sources.tsv`. Its report reconciles **736 rows over 736 listed manuscript
  dirs** (`preprints/` itself carries **767** dirs — 31 unlisted, 28 superseded releases plus 3
  withdrawal notices), 0 overview manuscript slugs absent from disk, 0 empty or missing PDFs, 0 families
  outside the ledger, 0 per-family row-count differences against the ledger's `paps`, 0
  manuscript-path differences between `overview.tex` and `sources.tsv` in either direction, and 0
  families whose path set differs from `overview.tex`. The row set is parsed straight from
  `overview.tex` — `math-o3a.3` removed the read of `notes/gen/tables/subfindings.tsv`, which
  `extract_subfindings.py` wrote later in the same gate pass, so row 2 depended on row 5 — which makes
  the row-assembly comparison self-referential. The independent checks are the on-disk PDF read and the
  path-set comparison, both keyed to `catlib.overview.parse_overview()` rather than to the table.
- Check `notes/gen/reports/sources.md` with `python3 notes/scripts/verify_sources.py` before quoting any figure —
  it re-derives all 31 count phrases from a fresh recount over `preprints/` (root distribution,
  main-file outcomes, single-root names, column sums, the six-name environment total and its per-name
  gap), requires every backticked manuscript directory name on the page to exist, resolves every
  `path:line` anchor of any extension, matches each fenced block against the nearest preceding anchor,
  and requires every `pdf` on disk non-empty, every `main_tex` present and declaring `\documentclass`
  at line start, every `fam` in the ledger, and every family's row count equal to `paps`. The twelve
  injected mutants are in `notes/scripts/tests/test_sources.py`, run by the `run_tests.py` gate row:
  an anchor line shifted, an anchor file renamed, a block line altered, a column count, a byte figure,
  the six-name count, the gap breakdown, a manuscript directory name, the root distribution, the disk
  census, the formalized share, and a prose count no count phrase covers — the last is visible only in
  the diff against the writer's render. Each needle is measured specific: it fires for its own fault
  and for no other, and the render-diff line fires for every fault, so no needle is that line. The
  clean test pins the population the passes report, **as joins where the ledger can produce the
  figure**: rows equals listed manuscripts, dirs equals listed + superseded + notices, every resolved
  main file sits under `build/`, fams equals the ledger family set, and formalized equals the ledger
  `paps_form` sum. The resolution passes are pinned as **derived floors**: the anchor pass counted
  every anchor shape the page carries and the slug pass counted every slug the page carries, derived
  from the page by the checker's own regex and required non-zero, so 0 problems means every one
  resolved; `test_resolution_floors_fire_on_a_page_that_carries_nothing` strips the page and shows the
  equality holds at 0 while the floor fails. The rest stay literal: 4 block lines, 31 count
  phrases, 0 sync problems, 14 columns, the (28, 3) superseded/notices split, 12 `main.tex` without `\documentclass`, 21,688
  six-name environments against the declared-rule 21,775, the root distribution (732, 3, 1) and the
  column sums. `test_formalized_join_fires_on_a_ledger_fault` proves a `paps_form` flip moves no page
  byte and no literal pin, so the join is the only witness. `main()` reads no argv, so `--mutant` is
  inert, and `population()` is under `functools.cache` (`:152`), so the fifteen `check()` calls the
  row makes pay the corpus walk once. It writes nothing.
- Check `notes/gen/reports/subfinding-pairs.md` with `python3 notes/scripts/verify_subfinding_pairs.py` and its
  extracted self-tests with
  `python3 notes/scripts/run_tests.py notes/scripts/tests/test_subfinding_pairs.py -q`
  before quoting any count from it — the checker requires exactly one block per population family and none
  outside, resolves each block's `overview.tex` anchor to that family's `\resultentry` line, checks
  `n` against `subfindings.tsv` and the tier against the ledger, requires every quoted clause and
  every quoted title to be verbatim on that line, requires each `[fam:seq]` to resolve to a manuscript
  row of the block's own family, requires `claimed` and `unclaimed` to be disjoint and to cover the
  family's full `1..n` exactly once, and re-measures the ten Summary-table numbers from the parsed
  lines. The nine injected mutants live in the test file (a paraphrase dressed as a quote, a clause
  anchor on the wrong line, a title id borrowed from another family, an id in both partitions, a title
  dropped from the partition, a stale Summary-table count, a block for a family outside the population,
  a rejected-rule yield in prose altered, and the filter-cost clause count in prose altered), each
  asserted against the pass that owns it; the last two are keyed to the page line the render diff names,
  because the counts pass never parses those sentences.
  `main()` reads no argv, so `--mutant` is inert in the checker. `load_inputs()` is under
  `functools.cache` (`:54`), so the row pays the `overview.tex`, `subfindings.tsv` and ledger walk once.
  Its clean test pins the population the passes report: 171 blocks over 531 manuscripts, 215 clause
  pairs, 167 headline pairs, 24 unmatched clauses, 382 titles claimed, 149 unclaimed, 156 families with
  an accepted pair, 20 with an unmatched clause, 122 pairing with no probe hit, 62 probe hits over all
  376 families, 40 over the 171 multi-manuscript families, band 1 at 75 families, band 2 at 37 families,
  and band 3 at 19 families. It
  writes nothing.
- Check `notes/gen/reports/conditional.md` with `python3 notes/scripts/verify_conditional.py` and its extracted
  self-tests with `python3 notes/scripts/run_tests.py notes/scripts/tests/test_conditional.py -q`
  before quoting the source check — the checker attributes each fenced block to the nearest preceding
  `file:line` anchor and matches every block line, resolves each `*"…"*` prose quotation and each
  inline `name → file:line` citation against the shipped file, and the test file injects six faults,
  one per check form the page uses (a shifted block anchor, an altered block line, a dropped block
  anchor, a renamed anchor file, an altered prose quotation, an altered inline citation), each
  asserted against the pass that owns it. It reports
  **15 unanchored prose quotations** — the pre-existing abstract and scope-note quotes in the
  per-family sections, which carry no line anchors and are therefore not verified. It writes nothing.
- Check `notes/gen/reports/counterexample-crosscheck.md` with `python3 notes/scripts/verify_counterexample_crosscheck.py`
  and its extracted self-tests with
  `python3 notes/scripts/run_tests.py notes/scripts/tests/test_counterexample_crosscheck.py -q`
  before quoting any of its counts
  — it recomputes the population, tier split, ledger sums, per-family config/entry/gap counts, the
  carrier-typed count, and the stub and `sorry` totals from `notes/gen/tables/catalog.tsv`, `overview.tex`,
  `lean/formalization.yaml`, `lean/docs/`, and `lean/ComparatorChallenges/`, and matches all 20 count
  phrases against that recomputation. Layout is enforced, not cosmetic: a fenced block is attributed to
  the **nearest preceding** anchor (so an anchor line goes *before* its block), and each `*"…"*`
  quotation is pinned to the anchor in its **own line** (so a claim quote's anchor sits at the start of
  the quote, not at its end). Verbatim means the bytes on the cited line — a de-LaTeXed `Gyárfás's`
  fails against `overview.tex:405`, which ships `Gy\'arf\'as's`. It requires the 30-row summary table,
  the 12-row T3 gap table, and the 9-row T2 table to equal the recomputation, and requires each of the
  32 entries to cite its yaml block at the `- comparator_config:` line — the extractor's yaml anchor is
  the `file:` line, so a 3-line entry block starts at `file-line − 2` — its statement anchor at the line
  where the declaration opens, and the carrier's definition anchor. The checker takes no `--mutant`; the
  test file injects fourteen faults (a tier swapped, a config count moved, a statement anchor shifted, a
  carrier body word, a claim quote word, a yaml anchor shifted, a gap row family, a `sorry` count, a
  deleted T2 row, a T2 config taken from another family, a carrier paraphrase, an absent anchor file, a
  quote moved to another family's line, and a prose count only the render diff can see) and pins the
  resolution counts as **derived floors** — each pass counted exactly the population its own rule reads
  off the page (every anchor shape, every line of every fenced block with a preceding anchor, every
  quotation with an anchor in its line), each required non-zero, so 0 problems means every anchor, block
  line and quotation resolved — plus the 30-family population as a literal, which is the ledger rule the
  checker measures. `test_resolution_floors_fire_on_a_page_that_carries_nothing` strips every anchor
  shape and shows the anchor equality holds at 0 while the block and quotation counters fall below the
  populations the page still carries. Each needle is measured specific: it fires for its own fault and
  for no other. Both write nothing.
  Run `python3 notes/scripts/extract_counterexample_crosscheck.py` twice and diff:
  the report must be identical.
- Check `notes/gen/reports/formalization-faithfulness.md` with `python3 notes/scripts/verify_faithfulness.py`
  and its extracted self-tests with
  `python3 notes/scripts/run_tests.py notes/scripts/tests/test_faithfulness.py -q`
  before quoting any of its counts — it
  re-derives the `main_results` / declaration / carrier / import-closure walk, the manuscript
  theorem-environment literal sets, and the `a.e.` surface with its **own** regexes and its own file
  reads, never through `measure_faithfulness.py`, and matches all 13 count phrases against that
  recomputation. It resolves every `path:line` and `path:a-b` anchor, attributes each fenced block to
  the **nearest preceding** anchor, pins each `*"…"*` quotation to the anchor in its own line, requires
  the 2-row disjoint table, the 15-row overlap table and the 32-row `a.e.` table to equal the
  recomputation, and ends with the render diff against `render_reports.py`. The test file injects the
  fifteen faults (the entries count, the resolved count, the carrier-typed count, the median body size,
  the literal census, a pairing class count, a disjoint table family, an overlap table's extra literal,
  the `a.e.` census, a deleted `a.e.` row, an `a.e.` row count, a statement anchor shifted, the carrier
  rule narrowed, a quote anchor shifted, and a prose count visible only to the render diff) and asserts
  each needle fires for its own fault and for no other; the clean test pins the resolution passes as
  **derived floors** — each pass counted exactly the population its own rule reads off the page (the
  anchor pattern, the fenced-block walk, the quotation pattern), each required non-zero — and the
  formalization resolution as **relations**: every unique config resolves, every carrier-typed statement
  has a resolved carrier, and the entry count exceeds the unique config count. The strip test
  `test_resolution_floors_fire_on_a_page_that_carries_nothing` shows the anchor equality holds at 0
  while the block and quotation counters fall below the populations the page still carries. The corpus
  measurements stay literal: 0 sync problems, the six pairing classes, 2,288 theorem environments
  with 48 `a.e.` hits over 32 families, and the 32-row `a.e.` table. `population()` is under
  `functools.cache`, so the seventeen `check()` calls the row makes pay the corpus walk once. The checker
  reads no argv, so `--mutant` is inert, and writes nothing. Quote a count from
  `python3 notes/scripts/measure_faithfulness.py`'s report, which is the writer's source for every
  number on the page.
- Check `notes/gen/reports/t0-chains.md` with `python3 notes/scripts/verify_t0_chains.py` and its extracted
  self-tests with `python3 notes/scripts/run_tests.py notes/scripts/tests/test_t0_chains.py -q`
  before quoting any of its counts — it resolves every `file:line` anchor (`.bib` files included),
  matches each fenced block against the **nearest preceding** anchor as joined text against the same
  number of source lines (so a one-line overview abstract re-wrapped across page lines still matches),
  pins each `*"…"*` quotation to the anchor in its own line or in the contiguous lines above it,
  re-derives the 12 count phrases and the 4 named family lists, requires the 27-row summary table and
  the 5-row chain table to equal the ledger, and requires each of the 27 blocks to carry exactly 2
  manuscript bullets whose title is verbatim on the family's `\resultentry` line and whose path exists
  on disk. The fourteen injected mutants live in the test file (a paraphrase dressed as a quotation, a
  title swap, a chain-table tier, an edge count, an anchor line out of range, a block for a family
  outside the population, a table `.bib` count, a manuscript path not on disk, a population count
  phrase, a mutual-pairs list, a fenced block line, a citation-layer count, a prose count outside
  the phrase list, and a padded table), each asserted against the pass that owns it; the prose fault is
  keyed to the page line the render diff names, because the render diff truncates both sides. The
  padding fault is the one that tests the row pattern itself: a pattern requiring exactly one space
  after each pipe reads 0 rows from the padded page, so `test_padded_table_is_read_by_the_tolerant_pattern`
  pins the row count the tolerant `\s*` pattern reads. `main()` reads no argv, so
  `--mutant` is inert in the checker. `population()` is under `functools.cache` (`:118`), so the row
  pays the ledger, `subfindings.tsv`, `notes/gen/reports/t0-triage.md` and `.bib` walk once. It writes nothing.
  Run `python3 notes/scripts/extract_t0_chains.py` twice and diff:
  the report must be identical — 27 families over 54 manuscripts, 26 with zero coverage signal and
  **1** with one (268), 2 chain edges over 376 families, 9 `companion_word` families
  carrying 0 edges, 15 families citing their sibling (8 mutual, 7 one-way), and 8 reconciliation
  lines reading True.
- Measure the verification bundles with `python3 notes/scripts/extract_verification_dirs.py` (the 31
  bundles, which README section names them, and each bundle's entry point) and
  `python3 notes/scripts/extract_verification_348.py` (the family-348 pair); run each twice and diff:
  the report must be identical. Both read the bundles as text and run nothing. Check
  `notes/gen/reports/verification-dirs.md` with `python3 notes/scripts/verify_verification_dirs.py` before
  quoting either of its sections — it re-derives every bold count from the files on disk, resolves every
  `file:line` anchor, matches each fenced block line, checks each quotation against the anchored lines
  (a quotation with an anchor in its own table row must match at the anchored line exactly, so a shifted
  anchor is caught), re-checks the ledger's `verification`/`inputs`/`covmd` claims from
  `notes/gen/tables/catalog.tsv`, requires the entry-point table to carry one row per bundle in slug order with the
  family that slug belongs to, requires the two family-269 `rows.txt` files to be byte-identical, and
  re-checks that every artifact `COVERAGE.md` names is on disk. The nineteen injected mutants live in
  `notes/scripts/tests/test_verification_dirs.py`, run by the `run_tests.py` gate row: an anchor line
  shifted, an anchor file renamed, a block line altered, a prose quote altered, the passed-record
  count, the negative-test count, a ledger value, an abbreviated anchor, the coverage-file artifact
  presence, an entry class count, the unnamed bundle count, an entry-section quote, an entry-section
  anchor, the `rows.txt` size, a table row's family, the rule-4 firing count, the entry-section ledger
  sum, a deleted table row, and a script line count inside an entry-point cell that no count phrase
  reads — the last is visible only in the diff against the writer's render. Each needle is measured
  specific: it fires for its own fault and for no other, and the generic render-diff line fires for
  every fault, so the prose fault is keyed to the page line the render diff names. The clean test pins
  the population the passes report: 43 anchors, 3 block lines, 2 prose quotes, 28 row quotes, 1
  says-quote, 16 count phrases, 5 ledger phrases, 9 entry phrases, 31 table rows, 0 sync problems; 4
  named `COVERAGE.md` files all present, 9 shared, 7 identical, 2 differing, 8 entries, 0 mismatches,
  53 identities, 21 interval rows, 15 reported, 6 supplementary, 12 triangle rows, 9 determinant
  floors, 24 exact, 41 subintervals, 504 lines, 6 check functions, 9 printed keys, 13 `require` calls,
  151 passed-record occurrences, 11 checks with 8 negative and 7 ending `rejected`; and the entry
  recomputation at 31 bundles over 22 families, 29 named by a README section, 28 by a `## Verification`
  heading and 1 by the other, 7 with no entry point, 0 rule-4 firings, 2 declaring READMEs, and the two
  `rows.txt` files at 20 lines and 1,436 bytes, byte-identical. `main()` reads no argv, so `--mutant`
  is inert, and `population()` and `entry_measure()` are under `functools.cache`, so the twenty
  `check()` calls the row makes pay the bundle walk once. It writes nothing.
- Check `notes/data/conjecture-standing.tsv` with
  `python3 notes/scripts/verify_conjecture_standing.py` and its extracted self-tests with
  `python3 notes/scripts/run_tests.py notes/scripts/tests/test_conjecture_standing.py -q`
  before quoting any row — the checker proves the 138-row fam set against the ledger, resolves every
  `overview.tex:<n>` anchor to that family's own `\resultentry`, requires `prior_confidence` in
  vocabulary, rejects conjecture names the cited abstract does not use, and rejects consequence
  language. The test file injects the six defects (a shifted anchor, a blanked `prior_confidence`, a
  row outside the selection, a consequence assertion in a `gap` field, a renamed conjecture, a row
  widened to 11 fields) and asserts the pass that owns each one reports it. The injections are
  targeted from the parsed rows, so an injection that finds no target fails its test rather than
  passing as detected. The checker measures, the test file injects; the checker no longer carries its
  own `--mutant` branch.
- Run `python3 notes/scripts/extract_formalization_deps.py` once: `verify_cache_promotion.py` asserts
  that the bytes cached under its key equal the bytes on the TSV. Its report reconciles 53 rows = 35 declared + 18 undeclared, 35 lakefile requires
  pinned to 40-char commits, 42 yaml entries, 27 patches over 161,077 lines, 59 manifest packages
  = 35 declared + 24 transitive, 24 declared with zero direct imports, and 6 yaml ordering violations.
- Check `notes/gen/reports/dependency-drift.md` with `python3 notes/scripts/verify_dependency_drift.py` and its
  extracted self-tests with
  `python3 notes/scripts/run_tests.py notes/scripts/tests/test_dependency_drift.py -q`
  before quoting any dependency figure — it resolves all 52 `path:line` anchors (bare `:NNN` anchors
  against the nearest explicit file), matches all 10 blockquotes and every checked code span verbatim
  against `lean/lakefile.lean`, `lean/formalization.yaml`, the deps TSV, and the patch files, requires
  the 27-row patch table to equal the TSV row by row in descending order, requires each named library
  list to equal the measured set, and re-measures every count phrase. It also reads the drift table
  back: each check row's second column is a lakefile line range and its third column is verbatim source
  text, so the checker re-reads the cited range and requires the text to be in it. That pass is the one
  the anchor pass cannot substitute for — an anchor proves the cited line *exists*, and all six check
  rows read green across two upstream revisions while citing lines that carried no error text at all:
  four landed on `lean_lib` / `globs` / `roots` declarations and two on the pre-resolution patch-name
  array. The eleven injected
  mutants live in the test file (a blockquote paraphrase, an anchor out of range, a drift-table anchor
  shifted to a neighbouring line, a table row count, a name dropped from the zero-import list, a
  patch-line total, a phase count, an ordering-violation count, a code span paraphrase, a table row
  dropped, and a prose row count outside the phrase list), each asserted against the pass that owns it;
  the last is keyed to the page line the render diff names. `main()` reads no argv, so `--mutant` is
  inert in the checker. `measure()` is under `functools.cache` (`:211`), so the row pays the TSV,
  lakefile, yaml and patch-file walk once. Its report reconciles the three surfaces independently: TSV
  patch lines == on-disk line sum == 161,077; the 11-library pre-resolution array == the 11
  `lana-agents` URLs, disjoint from the 16-library `post_update` array, union == the 27 patched
  libraries; 24 zero-import with 18 patched and 6 not; medians 2,575 (any import) vs 232 (none). Run it
  twice and diff — the report must be identical. It writes nothing and never scans `lean/OAI/**/*.lean`;
  import counts come from the TSV.
- Check `notes/gen/reports/citations.md` with `python3 notes/scripts/verify_citations.py` and its extracted
  self-tests with `python3 notes/scripts/run_tests.py notes/scripts/tests/test_citations.py -q`
  before quoting any of its counts — the checker re-derives the shared-bibliography population from
  `preprints/**/*.bib` through `catlib.bib` (the fresh run measures 529 `.bib` files, 521 owner
  manuscripts, 14,221 entries, 8,999 distinct works, 2,340 shared works, 3,844 pairs with ≥1 shared
  work), requires each work-table row's manuscript count to equal the measured owning set and its
  quoted title to be the most frequent verbatim form for its normalized title at the anchor line,
  matches every fenced block against its nearest preceding anchor, re-measures the population,
  cited-key, work-layer, pair-layer, discipline-crossing, cluster, release-layer, coverage and
  sensitivity numbers, and requires the discipline-crossing list, the ≥5 cluster table and the
  release-target table to be complete in both directions (no measured row missing, no page row
  unmeasured). The nine injected mutants live in the test file (a paraphrase dressed as a quotation,
  an invented anchor file, an anchor off by one line, a pair-table count, a headline crossing count,
  a cluster membership swap, a work count, a cluster discipline composition, and a release-target
  count), each asserted against the pass that owns it; `main()` reads no argv, so `--mutant` is inert
  in the checker. `measure()` is under `functools.cache` (`:75`), so the row pays the two
  normalizations once. It writes nothing.
- Check `notes/gen/reports/findings.md` with `python3 notes/scripts/verify_findings.py` and its extracted self-tests
  with `python3 notes/scripts/run_tests.py notes/scripts/tests/test_findings.py -q` before quoting
  any of its counts — seven passes: sources (the Sources table names files that exist, declares the
  line count they have, every row is cited, and the body's `[Sn]` markers are contiguous and in
  first-use order), quotations (a quotation adjacent to a line anchor must appear, markup aside, on
  the lines it cites — an anchor proves a line exists, it proves nothing about text), ledger (every
  row rebuilt by importing `build_catalog`'s parse functions; `main()` is never called because it
  writes `notes/gen/tables/catalog.tsv`), tables (TSV and on-disk counts re-measured), reports (the fast
  extractors run as subprocesses and each report line the page quotes must match), records (a count
  quoted from a record must appear in that record), and closing (the page ends with `## Not checked`
  and carries no preamble). The checker takes no `--mutant`; the test file injects six faults (an altered
  quotation word, a real quotation cited to the neighbouring line, a fabricated quotation, a moved
  ledger count, a deleted Sources row, an aged Sources line count) and pins the two population counts
  the passes report — 31 Sources rows and 12 anchored quotations verified, so a page with fewer
  quotations is a pass that stopped checking. Each needle is measured specific: it fires for its own
  fault and for no other. `run()` is under `functools.cache` (`verify_findings.py:132`) because every
  script in `REPORTS` is report-only, which is what keeps the seven `check()` calls the test row makes
  from paying the five subprocesses once per call. It writes nothing.
- Check `notes/gen/reports/named-conjectures.md` with `python3 notes/scripts/verify_named_conjectures.py` and its
  extracted self-tests with
  `python3 notes/scripts/run_tests.py notes/scripts/tests/test_named_conjectures.py -q`
  before quoting any of its counts — it re-derives the population from `notes/gen/tables/catalog.tsv` and
  the bucket rule in `catlib.ledger`, resolves every statement anchor against the manuscript LaTeX it
  cites, matches
  every quotation verbatim, resolves every prose `path:line` citation (including the pathless ones
  and the ones relative to a manuscript directory named in the entry) and requires a citation that
  opens a statement environment to end on its `\end`, checks the entry set against the derived
  population, and re-measures every Measurements number. `### NNN - ` is a population entry and
  `#### NNN - ` a promoted one — a family the pass read while it was T0 that upstream has since
  formalized: both levels get the anchor and quotation checks, only `###` is compared with the
  population, and each `####` family must be title-named, non-T0, and outside the population.
  The test file injects the twelve defects (an inline quotation, a quotation wrapped across lines, an
  invented quotation, an anchor start line shifted, an anchor path absent from disk, a Measurements
  count, a population entry deleted, an entry for a family outside the population, a population entry
  demoted to the promoted level, a verdict word, a citation truncated before its `\end`, a citation
  whose path is not on disk) and asserts the pass that owns each one reports it. The checker measures,
  the test file injects; the checker no longer carries its own `--mutant` branch. It writes nothing.
- Check the **eight** `notes/development/upstream_history/` pages with
  `python3 notes/scripts/verify_upstream_history.py` and its extracted self-tests with
  `python3 notes/scripts/run_tests.py notes/scripts/tests/test_upstream_history.py -q` —
  `path:line` and `path:a-b` anchors resolve, `…suffix` and bare `:N` anchors resolve against the
  nearest preceding explicit path, every `*"…"*` matches the anchored lines verbatim modulo
  whitespace with the anchor in the same paragraph, every fenced block is matched against its
  nearest preceding anchor (a block with no preceding anchor is skipped), every backticked
  date-suffixed token exists as a `preprints/` directory, and every markdown link resolves. The
  report prints **8** pages and **15** slug tokens, of which **14** sit on `2026-10-07_3014888.md`
  and 1 on `2026-10-26_7ef5c0c.md`; the other six pages carry none, so the slug pass is vacuous on
  them and the global zero-guard cannot see that. A run matching **0** tokens is reported as a
  vacuous needle, not as green. **No pass re-derives a page's counts, tables or needles**, and that
  is a decision, not an omission: `measure()`'s post side tracks HEAD, so wiring the three historical
  passes back into `main()` reads **30** false problems (measured 2026-12-05) — a page records the
  release it names, and its counts are false of the tree it sits in. The test file injects **six**
  faults, one per form the page uses (an altered quotation word, a paraphrase dressed as a quote, a
  shifted anchor, a dead anchor path, a renamed slug, a dead link), each asserted against the pass
  that owns it. The shifted anchor derives its line number from the page rather than pinning one:
  `history.md` gains a dated section with every release, so a pinned number goes inert on the next
  merge and only the "mutation changed nothing" guard says so. The clean test requires the slug pass
  to be non-vacuous. Run the checker twice and diff — the report must be identical. It writes
  nothing.
- The summaries pages carry three tools beyond `verify_summaries.py`: `check_summary_manuscripts.py`
  (which manuscripts each page reads, and whether the release still names them),
  `locate_summary_quotes.py <page.md>` (where a quotation's text actually sits, when
  `verify_summaries.py` reports a miss). `read_manuscript.py <preprints-dir>` prints a manuscript's
  abstract, section skeleton, and titled statement environments with `file:line` anchors, and is
  the reading entry point for a manuscript. All three write nothing.
- Run `python3 notes/scripts/extract_links.py` once: `verify_cache_promotion.py` asserts that the bytes
  cached under its key equal the bytes on the TSV. Its report reconciles 22 rows, 464 link occurrences over 430 distinct configs,
  226 `main_results` entries over 200 unique configs in 142 families, 431 release-labelled bib
  entries over 429 resolved edges reaching 160 families, the legacy title proxy at 13 over 425
  `.bib` files (16 any / 11 cross over all 508), 0 MSC hits, 0 bib `keywords` fields, and 12
  `\keywords` directories. The run ends with `sync problems (notes/gen/reports/links.md) N`, folded into the exit
  code; `render_reports.py` computes that page's slots by running this script as a child and marks the
  child with `RENDER_REPORTS_CHILD`, where the pass is inert by design.
- Run `python3 notes/scripts/build_index.py` once: `verify_cache_promotion.py` asserts that the bytes
  cached under its key equal the bytes on all **1,060** index files. Its report reconciles 376 family pages + 17 discipline pages + 92 topic pages
  + 558 name pages + 1 entry point (**1,044** pages, 16 tables), **49,967** relative links with 0
  broken, canonical == rendered on families 376 / manuscripts 736 / scope notes 249 / traces 10 /
  verification dirs 31, and canonical **426** against rendered **425** on challenges and canonical
  **187** against rendered **185** on formalized — the formalized 2-gap is `formalization.yaml`
  naming the superseded
  `Taming-implies-compatibility-on-four-manifolds-September-23-2026` (family 342 lists its October-6
  re-issue) and `VP-and-VNP-are-different-November-23-2026` (subsumed by the November-24 preprints);
  the challenges 1-gap is a config no scope note links; `vs ledger` diffs of 0 on tier, `mainres`,
  `chal`, `paps` and `paps_form`, ledger↔overview family sets equal with 376 pages and 0 pages absent
  on disk, 11 trace files over 10 attributed stems, **429** citation edges (122 cross-family over 160
  target families), **236** family-lean rows over **142** families, **425** configs (json 425, lean
  425, **198** with a declaration, **5** linked by more than one family), **765** module dirs, **373**
  of 376 summary pairings, 0 page collisions, manuscript links resolving for **736 of 736** on main
  file, `build/` and `README.md`, `drift vs notes/data/topics.tsv 0`, `stale swept 0 files` (the sweep
  deletes pages whose family or slug no longer exists), and the names line — **5,961** measured,
  **558** subject (558 pages), **5,403** citation-only, **10,114** edges over 376 families, 0 names
  with no family, **67** singletons, max (**235**, `cauchy`), **329** with >1 prose spelling, trace
  families 10 of 10. Quote an index count with the report line it came from; the index is generated,
  so edit the generator and re-render rather than editing a page.
- Check the rendered index against the shipped files with
  `python3 notes/scripts/check_index_links.py` — report-only, ~1 s, exits non-zero on a broken link.
  It re-derives the check from disk: **1,044** pages, **68,671** links, 0 broken, of which **18,300**
  resolve to a directory (`manuscript-dir`, `latex-build-tree`, `lean-dir`, `verification-dir`,
  `index-dir`) and **50,371** to a file, every shipped-file category equal to a fresh
  `build_catalog.py` count. The render report's **49,967** links are the registry's subset; the
  **18,704**-link difference is registry under-coverage, not a disagreement about existence — both
  report 0 broken. Link scanning must be paren-balanced: `[^)]*` truncates
  `preprints/Sharp-integral-fillings-in-CAT(0)-spaces-September-23-2026/paper.pdf` and invents a broken
  link, so the baseline is 0 broken links, not 1. Its self-tests are extracted to
  `notes/scripts/tests/test_index_links.py` and run by the gate's `run_tests.py` row: 21 injected
  broken hrefs (one per category the checker classifies), 8 real hrefs that must resolve, the
  paren-balanced scanner against `[^)]*`, the directory set against what is on disk, and the
  0-broken scan baseline as the **resolution invariant** — every extracted link resolves to exactly one
  of directory or file, so the two counts sum to the link count, over a page set and a link set that are
  both non-empty — plus the basename pass's floors (both sets non-empty, the index must contain
  collisions) — **6** tests, all passing. `trap()` stays in the checker
  because `render_reports.py` renders its two rows into the page's scanner table. The prose mutant
  lives in `verify_page_sync.py --mutant`, which owns the page check and mutates in memory, so
  neither script writes the page. Findings: `notes/development/index-links.md`.
- Run `python3 notes/scripts/measure_names.py` before quoting a name count: it re-derives every figure
  in `notes/gen/reports/names.md` from the corpus (7,552 `.tex` files, 17,263 titled statement environments,
  13,999 `.bib` entries over 5,930 author keys, 3,465 title candidates, 2,901 rejections by bucket).
  It writes only the keyed record under `.qwen/cache/records/`, which is untracked, so the pages are not
  its test — `notes/gen/reports/names.md` is the document it checks. Its
  report branch ends with a sync pass: `sync problems (notes/gen/reports/names.md) N`, the page compared with
  `render_reports.py`'s render of it; the script exits 1 on a nonzero N. It has no mutant self-test, so
  the pass has no mutant of its own to catch.
- Run `python3 notes/scripts/measure_topics.py --check` before quoting any topic count: it re-measures
  all 92 rows of `notes/data/topics.tsv` and exits 1 when a recorded per-layer count has drifted, or when
  `notes/gen/reports/topics.md` disagrees with `render_reports.py`'s render of it — the sync pass prints
  `sync problems (notes/gen/reports/topics.md) N` in both the `--check` branch and the plain report, and the plain
  report exits 1 on a nonzero N. Its
  report yields 92 terms over 376 families, 4 unassigned terms, 376 of 376 families covered, 1,007
  assignments, and the per-family topic histogram `1:92 2:101 3:89 4:55 5:20 6:14 7:2 8:1 9:1 11:1`. Quote a
  term with its per-layer counts, not its yield alone — a yield of 24 can be 2 titles and 16 scope
  notes.
- Check `notes/scripts/README.md` with `python3 notes/scripts/verify_script_ownership.py`
  before quoting any ownership figure — it derives the writer set from the scripts' own source (a
  `notes/`-rooted path constant left of `.open(..., "w")` / `.write_text(...)`, plus the `notes/index`
  tree case, plus the one-hop receiver `out = TPL_DIR / (name)`, plus the package-write cases — a
  `write_atomic(CONST, text)`, `stage(CONST, text)` or `promote(CONST, key, text)` call, resolved
  through a package constant, an alias of one, or a locally built constant, which is how a writer
  whose write moved into `catlib.atomic` or `catlib.promote` stays visible), plus the keyed-store case —
  `cached(KEY, "names.json", builder)` names no path, so the rule takes the literal record name and
  prefixes `.qwen/cache/records/<key>/`, which is the one target outside `notes/` the page carries),
  blanks a module-level
  `mutants` / `mutant_test` / `selftest` body before reading the write
  calls, classifies every file under `notes/` with the scripts excluded and flags a file no rule
  owns, re-derives every census count, requires every script named in the page **and** in the
  `notes/README.md` command block, re-derives the scripts-named-nowhere gap from
  `git show <manifest-commit>^:notes/README.md` and `<manifest-commit>^:AGENTS.md`, where
  `<manifest-commit>` is the oldest commit touching `notes/scripts/README.md`
  (`git log --format=%H --reverse -- notes/scripts/README.md`) — **not** from `HEAD`, which moves
  every time the command block is edited and would read the gap as empty the moment the naming
  lands — and recomputes the shared-basename sets
  (**1** top-level ∩ index: `README.md`; **18** index ∩ summaries slugs). It excludes
  itself from the population, so the tree's **77** scripts and **25** checkers read as the page's
  **76** scripts and **24** checkers in the run. Its self-tests are extracted to
  `notes/scripts/tests/test_script_ownership.py` and run by the
  gate's `run_tests.py` row: **41** injected faults — fifteen in the census page's text, nine in the
  Cost section, four in the catlib read-surface sentence, four in
  `notes/development/templates.md`, five figure faults re-injected to prove each trips only its own
  needle, the writer split, one prose count in the generated
  `notes/README.md` (which only the render diff can see), and two writer-source faults that move a
  write target out of the derived writer set — each asserted against the check it targets. Passes G
  and H take page text as an argument, so neither the checker nor the tests write a page. **43**
  tests, all passing.
- Check the promotion protocol with `python3 notes/scripts/verify_cache_promotion.py` and its
  extracted self-tests with
  `python3 notes/scripts/run_tests.py notes/scripts/tests/test_cache_promotion.py -q` before quoting
  any cache figure — it re-derives the `catlib/promote.py` registry three ways: the writer set
  (`ARTIFACTS` plus the one writer the protocol excludes, `measure_open_probe.py`, whose record carries
  a wall time) against the writers table in `notes/scripts/README.md`; each writer's `L1` list against
  the audit-hook open-mode records in `notes/development/probe/`, newest record per target, with the writer's own
  outputs excluded and the check scoped to the `notes/` bucket the record prints — which excludes
  `notes/scripts/` and `notes/development/probe/`, so an `L1` tree entry naming the script tree hashes the sources
  a census scans without demanding the record name them; a record carrying the `target-own notes/ paths`
  section — every `notes/` path the target's own frames caused, emitted by `measure_open_probe.py`
  only for a script target — compares against that subset instead of the full section, because the
  full section includes the inherited surface an imported module's module-level `key_for` read, and
  every record predating attribution falls back to the full section; and every tracked
  artifact's bytes against the cache entry under the key the registry recomputes with the canonical gate
  args. `PROBE_EXEMPT` has **4** writers: `measure_gate_rows.py`, `measure_check_calls.py`,
  `build_summaries.py` and `build_proofs.py` — the first two read outside the `notes/` bucket the
  record prints, and the last two read untracked data files. `L1_HEAD` is empty: no writer currently
  needs its `L1` hashed from `HEAD`. The test file injects **18** faults: five in the registry
  structures the passes take as arguments (a removed `L1` entry the probe names, an `L1` entry added
  that is a self-output, a dropped writer, an altered page list, shifted canonical args), three in the
  cache entries under the untracked key (corrupted, deleted, corrupted again on a second artifact),
  each asserted against the pass that owns it and undone by writing the disk bytes back, four in
  `CHECKER_L1`, one emptying `own_outputs` (the subtraction A's resolved check guards), and five in the
  attribution split — a synthetic attributed record prepended to `PROBES` so only its target resolves
  from it: a re-added contaminated `L1` entry fires `registry names` (the fault the legacy basis
  cannot see, so its firing is the witness the own branch is live), a dropped kept entry fires
  `probe names`, the same re-add on a record without the own section stays silent (the fallback), the
  parser pins the own/full split and the `None` for a record without the section, and the emitter
  pins `measure_open_probe.block()`'s section order, row shape, and label-less absence. No fault
  touches a tracked file. Run the checker twice and diff — the report is identical.
- Check `notes/development/fleet-design.md` with `python3 notes/scripts/verify_fleet_design.py` before
  quoting any of its counts — it re-derives the atomicity grep (over the fleet's own sources, the **two**
  needle-carrying scripts excluded: the checker, whose count pass embeds the pattern, and
  `render_reports.py`, whose `FLEET_ATOMIC` constant is it), the sync-pass census (the same two
  scripts excluded), the five
  `git rev-parse HEAD:<path>` tree digests, the `git status --porcelain --ignored=matching` check over
  the five hashed paths, the `notes/gen/tables/*.tsv` byte sum, the three `du -sk` sizes, the gate row count from
  `gate.py`'s `ROWS` block, the three site counts (atomicity, env, set iteration), the probe table's
  wall/opens/distinct/repeats figures, and the audit-hook records **tracked under
  `notes/development/probe/`** — **104** files as of 2026-12-12, 103 `.txt` records plus
  `checker_reads.json`; the checker parses the two 2026-10-11 records, written by
  `notes/scripts/measure_open_probe.py` over **9** targets, for its probe table, and requires those
  two on disk. The rest of the tree is read by `verify_cache_promotion.py` through the `PROBES`
  registry (**97** entries, newest first, the first record naming a target superseding the older
  ones for it) — among them the two 2026-12-12 `build_index.py` records: the post-narrowing run that
  verifies the narrowed `L1` against its `target-own` subset, and the pre-narrowing run that is the
  dated evidence for the narrowing. The page's amplification deltas are measured against the earlier
  records. It resolves
  every backticked `path:line` anchor, bare script names included (a bare
  name resolves under `notes/scripts/`), matches the purity table — **8** rows, the set the probe parse
  yields, so adding a probe target moves the table and the heading count together
  (the amplification table names four of the same scripts, so a page-wide row scan lets a deleted purity
  row pass), requires each of the 5 amplification rows, compares **each** of the three site paragraphs
  (the atomicity paragraph, the env bullet, the set-iteration bullet) and the checker-section anchor
  list with the measured `name:line` set, requiring each site to be carried **once** in that paragraph
  (a site anchor shifted to a neighbouring line passes both the anchor pass and the count pass, and a
  site enumerated twice in the paragraph leaves the shift invisible, so this comparison is the only one
  that catches it), compares the page with `render_reports.py`'s render of it (the page is report-fed:
  its measured phrases, **including the six site anchors**, are slots the writer supplies from its own
  scan of the fleet's sources), and the 20 injected mutants live in
  `notes/scripts/tests/test_fleet_design.py`, run by the `run_tests.py` gate row: the atomicity count,
  the sync split, a deleted purity row, the purity heading count, the digest count, a probe figure, an
  anchor past the file's end, a notes-page anchor past the file's end, the TSV byte figure, the TSV file
  count, the probe record count, the writer-row count in the gate paragraph, the writer-row count in the
  non-determinism sentence, and six site anchors shifted by one line — two in the bullet, three in the
  checker list and one in the paragraph. The
  last fault is a dated observation the writer deliberately leaves literal, so only the render diff can
  catch it. Each needle is measured specific: it fires for its own fault and for no other, and the
  render-diff line fires for every fault, so no needle is that line. The clean test pins the population
  the passes report: 32 anchors, 24 count and probe phrases, 0 sync problems, 2 atomicity matches over
  75 scripts and 20 catlib modules (the module count is the walk over `catlib/`, not a recorded 18),
  12 sync scripts all `verify_*`, 5 tree digests, 1 ignored line, 24
  TSVs at 2,538,398 bytes, 728M `preprints/`, 2250M `lean/OAI/`, 13M `notes/gen/index/`, 90 gate rows, 15
  writer rows (the `writes`-non-empty `ROWS` entries — the page's `gate_writers` slot rule, not the
  gate section's 17), 1 env hit, 8 purity scripts, the sites at `atomic.py:67` / `atomic.py:131`,
  `render_reports.py:1259` and `build_catalog.py:128` /
  `build_index.py:599`, and the probe row the amplification table quotes at 151.32 s wall over
  117,360 opens, 18,935 distinct paths and 98,425 repeats. `main()` reads no argv, so `--mutant` is
  inert, and `population()` is under `functools.cache`, so the twenty-three `check()` calls the row makes
  pay the `git`/`du`/script-tree walk once. It writes nothing; run it twice and diff — the report is
  identical.
- Check the five sync pages with `python3 notes/scripts/verify_page_sync.py --both` before reporting
  them green — it is the render diff for `notes/gen/reports/links.md`, `notes/gen/reports/names.md`, `notes/gen/reports/topics.md`,
  `notes/gen/reports/proof-density.md` and `notes/development/index-links.md`: each page's bytes on disk against the bytes
  `render_reports.py` renders for it. `math-o3a.3` moved this pass out of `extract_links.py`,
  `measure_names.py`, `measure_topics.py`, `measure_proof_density.py` and `check_index_links.py`, so the
  writer fleet reads only what it is allowed to read and the page check has one owner. `math-o3a.5.2`'s
  B pass collapsed the two gate rows into `--both`, which prints the plain report and then the mutant
  report in one process: `catlib.render.rendered` is cached **per process**, so two rows paid the corpus
  walk twice. `--mutant`
  mutates each page's prose **in memory** and compares the mutated text with the render — it never
  writes a page, so the two pages that had a second writer in a mutant branch (`notes/development/index-links.md`,
  `notes/gen/reports/proof-density.md`) have one writer each. A needle absent from its page is reported as a
  problem: an inert mutant is not a pass. It writes nothing; run `--both` twice and diff — the report
  is identical (**0 problems**, **5 of 5** caught).

## PR instructions

- Commit only when asked. One purpose per commit; stage explicit paths, never `git add -A`.
- Work on the `notes` branch. Keep `main` mirroring `upstream/main`.
- Push only to `origin` — `github.com/troberson/openai_math`, the fork. `upstream` is
  `github.com/openai/math` and is read-only. Confirm the destination with `git push --dry-run`.
- Track `.qwen/skills/` as repo content. Keep volatile tool state untracked: the rest of `.qwen/`
  (`pending-skills/`, `worktrees/`, `tmp/`) and `__pycache__/`.
- Match the existing message style: short imperative subject, blank line, body that explains why.
- Record manual reading findings as tracked files under `notes/`, one entry per family, stating
  exactly what each assumes and where the assumption sits.
- End coverage answers with what has not been checked.

<!-- BEGIN BEADS INTEGRATION v:1 profile:minimal hash:7510c1e2 -->
## Beads Issue Tracker

This project tracks issues with **bd (beads)** in **no-db mode**: `.beads/issues.jsonl` is the
issue store and it is tracked in git. There is no Dolt remote and no `bd dolt push` — the queue
travels with the `notes` branch like any other tracked file. Prefix is `math`.

- Find available work with `bd ready`, inspect with `bd show <id>`, claim with
  `bd update <id> --claim`, finish with `bd close <id>`; `bd prime` prints the workflow context.
- `bd ready` is the live queue. `notes/README.md` records findings, not task state — the task list
  lives only in bd, so nothing is tracked twice.
- The beads git hooks are active (`core.hooksPath` = `.beads/hooks`); the pre-commit hook re-exports
  `.beads/issues.jsonl` and stages it, so the tracked store is current in the commit whose work it
  records. By hand: `bd export -o .beads/issues.jsonl`.
- That auto-export only works when the index lock is free, and `git commit -- <path>` holds the
  lock for the hook's whole run (`git add <path>` then a bare `git commit` does not — measured by
  probing `.git/index.lock` inside the hook). So stage with `git add` and commit **without** a
  pathspec: `git commit -- <path>` lands the commit *without* the re-exported store, which then
  shows as modified. The pathspec form was the "index.lock race" (6+ recurrences by 2026-10-09);
  it is deterministic given the commit form, not a flaky race. If it ever happens anyway, re-export
  and `git commit --amend --no-edit` (never `--no-verify`).
- `bd`'s `prepare-commit-msg` hook appends an agent identity trailer. A user section **outside** the
  beads markers in `.beads/hooks/prepare-commit-msg` deletes every `Co-authored-by:` line from the
  message file, so this repo's commits carry none. The section is outside the markers because
  `bd hooks install` preserves content there and re-adds only the beads section — re-check the strip
  after a `bd hooks install` or a bd upgrade. The hook file is untracked tool state, so the fix is
  per-machine.
- Findings belong in tracked files under `notes/`, not in bd memories — `bd remember` is not the
  record of record here.
- Repo rules outrank this section: commit only when asked, push only to `origin` (the fork) and
  only when asked, and never run `lake`, `lean`, `comparator`, or `bd dolt push`.
- `.claude/settings.json` runs `.beads/prime.sh` at SessionStart and PreCompact — `bd prime`
  followed by these same overrides, because stock `bd prime` demands a session-end `git push`,
  a Dolt remote, and `bd remember`, none of which apply here.
- `CLAUDE.md` is a pointer to this file, so beads rules live here only. A future `bd init` may
  re-insert its own block into `CLAUDE.md`; delete it.
<!-- END BEADS INTEGRATION -->
