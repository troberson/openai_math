# Templates — the census of the two trees that render every generated page

Built by `notes/scripts/measure_templates.py` (report-only: it writes nothing, and reads only
template text plus the writer's registry). Lines and bytes are of the template file itself; a slot
is a `{{ ` occurrence counted over the whole file. No `lake`, `lean`, `lake exe cache get`, or
comparator run.

**Headline, with the rule that yields it:** report tree: **22** templates, **9,703** lines, **624,639** bytes, **2,328** slots; index tree: **5** templates, **209** lines, **14,996** bytes, **103** slots; all **27** templates: **9,912** lines, **639,635** bytes, **2,431** slots.

## The report tree

`notes/templates/report/*.j2`, rendered by `notes/scripts/render_reports.py`. Needles is the count
of (phrase, label) pairs the writer can derive from that page's checker source by calling its
`count_phrases` / `size_phrases` with the population the checker exports as `population()`;
`NOT DERIVED` is printed, not omitted, when the checker exposes no such call.

| Template | Lines | Bytes | Slots | Page | Checker | Needles |
|---|---|---|---|---|---|---|
| `README.md.j2` | 796 | 78,312 | 93 | `notes/gen/README.md` | `verify_script_ownership.py` | NOT DERIVED |
| `abstracts.md.j2` | 406 | 32,627 | 49 | `notes/gen/reports/abstracts.md` | `verify_abstracts.py` | 45 |
| `counterexample-crosscheck.md.j2` | 1,226 | 55,307 | 166 | `notes/gen/reports/counterexample-crosscheck.md` | `verify_counterexample_crosscheck.py` | 20 |
| `dependency-drift.md.j2` | 242 | 11,771 | 137 | `notes/gen/reports/dependency-drift.md` | `verify_dependency_drift.py` | NOT DERIVED |
| `findings.md.j2` | 270 | 21,396 | 92 | `notes/gen/reports/findings.md` | `verify_findings.py` | NOT DERIVED |
| `fleet-design.md.j2` | 485 | 42,029 | 33 | `notes/gen/fleet-design.md` | `verify_fleet_design.py` | 20 |
| `formalization-deps.md.j2` | 186 | 9,476 | 53 | `notes/gen/reports/formalization-deps.md` | `verify_dependency_drift.py` | NOT DERIVED |
| `formalization-faithfulness.md.j2` | 276 | 12,889 | 91 | `notes/gen/reports/formalization-faithfulness.md` | `verify_faithfulness.py` | 27 |
| `index-design.md.j2` | 245 | 14,380 | 116 | `notes/gen/index-design.md` | `verify_index_design.py` | 83 |
| `index-links.md.j2` | 239 | 14,547 | 102 | `notes/gen/index-links.md` | `check_index_links.py` | NOT DERIVED |
| `links.md.j2` | 219 | 11,880 | 102 | `notes/gen/reports/links.md` | `extract_links.py` | NOT DERIVED |
| `named-results.md.j2` | 367 | 25,480 | 83 | `notes/gen/reports/named-results.md` | `verify_named_results.py` | 65 |
| `names.md.j2` | 277 | 13,905 | 130 | `notes/gen/reports/names.md` | `measure_names.py` | NOT DERIVED |
| `proof-density.md.j2` | 122 | 8,681 | 66 | `notes/gen/reports/proof-density.md` | `measure_proof_density.py` | NOT DERIVED |
| `scope-exclusions.md.j2` | 337 | 28,916 | 19 | `notes/gen/reports/scope-exclusions.md` | `verify_scope_exclusions.py` | NOT DERIVED |
| `scripts-README.md.j2` | 750 | 67,973 | 77 | `notes/gen/scripts-README.md` | `verify_script_ownership.py` | NOT DERIVED |
| `sources.md.j2` | 151 | 8,995 | 31 | `notes/gen/reports/sources.md` | `verify_sources.py` | 31 |
| `subfinding-pairs.md.j2` | 1,686 | 65,305 | 613 | `notes/gen/reports/subfinding-pairs.md` | `verify_subfinding_pairs.py` | NOT DERIVED |
| `t0-chains.md.j2` | 571 | 34,285 | 61 | `notes/gen/reports/t0-chains.md` | `verify_t0_chains.py` | 12 |
| `templates.md.j2` | 108 | 4,908 | 48 | `notes/gen/templates.md` | `verify_script_ownership.py` | NOT DERIVED |
| `topics.md.j2` | 335 | 23,088 | 117 | `notes/gen/reports/topics.md` | `measure_topics.py` | NOT DERIVED |
| `verification-dirs.md.j2` | 409 | 38,489 | 49 | `notes/gen/reports/verification-dirs.md` | `verify_verification_dirs.py` | 16 |
| **report tree** | **22** | **9,703** | **624,639** | **2,328** | | |

## The index tree

`notes/templates/*.j2`, rendered by `notes/scripts/build_index.py` into `notes/gen/index/`. Renders is
the count of pages on disk that the template produced, read from the tree it writes.

| Template | Lines | Bytes | Slots | Renders |
|---|---|---|---|---|
| `discipline.md.j2` | 12 | 876 | 13 | 17 discipline pages |
| `family.md.j2` | 60 | 3,699 | 28 | 376 family pages |
| `index-readme.md.j2` | 61 | 5,716 | 24 | 1 entry point |
| `name.md.j2` | 62 | 3,586 | 27 | 558 name pages |
| `topic.md.j2` | 14 | 1,119 | 11 | 92 topic pages |
| **index tree** | **5** | **209** | **14,996** | **103** | |

## The slot rule

A slot is a `{{ ` occurrence in the template file, counted over the whole file. Slot expressions
are not required to be unique. The gap between `{{ ... }}` expressions and distinct expressions,
over the **27** committed templates, is
**57** repeat expressions over **13** templates —
`README.md.j2` (1 repeat); `abstracts.md.j2` (3 repeats); `counterexample-crosscheck.md.j2` (14 repeats); `dependency-drift.md.j2` (1 repeat); `fleet-design.md.j2` (2 repeats); `formalization-faithfulness.md.j2` (7 repeats); `index-links.md.j2` (1 repeat); `proof-density.md.j2` (2 repeats); `scripts-README.md.j2` (13 repeats); `templates.md.j2` (1 repeat); `verification-dirs.md.j2` (4 repeats); `index-readme.md.j2` (5 repeats); `name.md.j2` (3 repeats) —
where a table row is emitted from the same label more than once. Each report template also carries
a generated header comment whose closing line holds one literal `{{ }}`, so the header contributes
exactly 1 slot to every report template; the header comment is **11** lines and the index templates
have none.

The builder's report line prints a *label* count, which is a different measure from the `{{ `
occurrences in the file it wrote: **45** writer labels against **49** slots in `abstracts.md.j2`,
the 1-slot difference being the header. Quote a slot count with the rule that yields it.

## What the builder can prove, and what it cannot

A report template is hand-edited source; `render_reports.py` renders it, so a template's literal
text — quotations, anchors, fenced blocks, and every number the writer does not compute — is what
the author writes into the `.j2` (there is no builder and no `git show HEAD:<page>` step). A phrase
the page wraps across lines is split at the page's own line breaks only when the writer supplies it
as split labels; a phrase the writer supplies as one string is left literal, which is why every count
on this page is a per-row slot: a report template carries no Jinja loop, so a census that grows grows
the slot set.

Needle coverage is reported, not assumed: **9** of **22** pages have a checker whose needle list the
builder can derive, and the per-page counts are the Needles column of the report-tree table above.
For the other **13** the builder prints `checker needles NOT DERIVED (<checker>) - coverage
unverified`, and those pages are proven by the render diff plus their own checkers.

## Registry

registry: **22** entries at `catlib/templates.py:131` — page → checker, with the writer's
population and slot dict recorded beside it. The registry and the tree are checked against each
other: template-without-page **0**, page-without-template **0**.

## What has not been checked

- The builder's `labels`/`hits`/`slots` lines are its own report; this page quotes the census
  measured from the template files, not the builder's per-build printout.
- No template is executed here: the census is text measurement. Proof that a template renders its
  page is `render_reports.py` run twice with the pages byte-identical, plus each page's own checker.
- The index-tree templates are counted and their output is counted; `build_index.py`'s own report
  (links, canonical counts, stale sweep) is not re-checked here — see `notes/development/index-design.md`.
- Needle coverage for the **13** NOT-DERIVED pages is unverified by the builder, by its own report line.
