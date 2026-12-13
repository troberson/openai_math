"""Promotion: the cached copy is the record, the write onto the tracked path is the approval.

A writer computes its bytes once, lands them under the digest-keyed record store, and only then
writes them onto the tracked target. Two things follow: the tracked file and the cache entry are the
same bytes by construction, which is the test that replaces the twice-run; and a killed writer leaves
the tracked tree untouched, because the approval is the last step, not the first.

The key is the **builder's** key, not the consumer's: it hashes the five `git rev-parse HEAD:<path>`
tree digests, the builder's own source, the tracked files it reads that sit outside those trees (its
L1 list), and its args. A consumer that changes how it reads must not invalidate records it reads
unchanged.

`L1` and `ARTIFACTS` are the registry: one list per writer, read by the writer (through `key_for`)
and by `verify_cache_promotion.py`, so a writer and its verifier cannot drift into two implementations
of the same join. The L1 lists are derived from the audit-hook open-mode records at
`notes/development/probe/2026-10-11_writers.txt` and
`notes/development/probe/2026-10-10_writers.txt`, with each writer's own
outputs excluded: a file the writer reads that the key does not name is a cache that can serve stale
bytes, which is the failure mode the exactness check exists to catch.

A trailing `/` in an L1 entry is a tree: it expands to every file under it, sorted. Writers compute
their key inside `main()`, not at import — `catlib/templates.py` imports `render_reports`, whose L1
names the 1,049-file index tree, so a module-level key would make every consumer of the registry pay
that read. `measure_open_probe.py` is deliberately absent: its record carries a wall time per target,
so it is a measurement of a run, not a function of a digest, and a cache would serve stale timings.
"""

from __future__ import annotations

import contextlib
import json
import os
import shutil
import subprocess
from collections.abc import Callable
from pathlib import Path, PurePosixPath

from catlib.atomic import RECORDS_ROOT, cache_text, write_atomic
from catlib.paths import ROOT, SCRIPTS
from catlib.records import key as digest_key
from catlib.records import store_key
from catlib.text import first_group

# The 21 report-fed pages, in the order the registry in `catlib/templates.py` lists them. The six
# pages the A2 symlink move generates outside notes/gen/ now name their byte target there; the
# tracked entry-point paths (notes/README.md, notes/scripts/README.md, the four notes/development/
# pages) stay symlinks to these, so a reader keyed on the entry-point path follows the link.
REPORT_PAGES = (
    "notes/gen/reports/abstracts.md",
    "notes/gen/index-links.md",
    "notes/gen/index-design.md",
    "notes/gen/reports/links.md",
    "notes/gen/reports/dependency-drift.md",
    "notes/gen/reports/formalization-deps.md",
    "notes/gen/reports/named-results.md",
    "notes/gen/reports/names.md",
    "notes/gen/reports/proof-density.md",
    "notes/gen/reports/sources.md",
    "notes/gen/reports/verification-dirs.md",
    "notes/gen/reports/scope-exclusions.md",
    "notes/gen/reports/topics.md",
    "notes/gen/reports/t0-chains.md",
    "notes/gen/reports/subfinding-pairs.md",
    "notes/gen/reports/counterexample-crosscheck.md",
    "notes/gen/reports/formalization-faithfulness.md",
    "notes/gen/fleet-design.md",
    "notes/gen/templates.md",
    "notes/gen/README.md",
    "notes/gen/scripts-README.md",
    "notes/gen/reports/findings.md",
)

L1: dict[str, tuple[str, ...]] = {
    # The root README.md is the release's trace table: `catlib/yaml.py` reads it for the trace
    # attribution, so every writer that imports that module reads a file the five hashed trees do not
    # cover. It sits outside `notes/`, so the probe's notes/ section cannot prove it; the source names it.
    "build_catalog.py": ("README.md",),
    "build_sources.py": ("notes/gen/tables/catalog.tsv",),
    "extract_links.py": ("notes/gen/tables/catalog.tsv", "README.md"),
    "extract_subfindings.py": ("notes/gen/tables/catalog.tsv",),
    "extract_formalization_deps.py": (),
    "compare_abstracts.py": ("notes/gen/tables/catalog.tsv", "notes/gen/tables/sources.tsv"),
    # build_index's own read surface, narrowed 2026-12-12 (math-2yu): the three ledger TSVs and the
    # topics vocabulary read through `tsv()`, the five page skeletons read through the jinja2
    # FileSystemLoader, the summaries tree the pairing flag keys on — a directory entry, proved by
    # construction — and the root README.md the trace table comes from, read through
    # `build_catalog.parse_traces`, so it sits outside the record's `notes/` bucket and is proved by
    # the source, not the record. The 45 entries this replaces were the inherited surface:
    # `measure_names`' module-level `KEY = key_for(...)` and `prune_stale()` read them during
    # build_index's import, and the audit-hook record could not tell them from build_index's own
    # consumption. `2026-12-12_bi_pre_narrow.txt` is the dated evidence: of the 60,331 `notes/`
    # opens the run made, 59,245 (98.2%) trace to the two imported modules and 1,086 to build_index's
    # own frames.
    "build_index.py": (
        "README.md",
        "notes/gen/tables/catalog.tsv",
        "notes/gen/tables/sources.tsv",
        "notes/data/topics.tsv",
        "notes/templates/discipline.md.j2",
        "notes/templates/family.md.j2",
        "notes/templates/index-readme.md.j2",
        "notes/templates/name.md.j2",
        "notes/templates/topic.md.j2",
        "notes/gen/summaries/",
    ),
    # The workflow page counts the summaries tree through `catlib.summaries`, so the writer opens
    # every page it counts and the key hashes the tree.
    "render_reports.py": (
                          "README.md",
                          "notes/gen/tables/abstracts.tsv",
                          "notes/gen/tables/catalog.tsv",
                          "notes/gen/tables/citation.tsv",
                          "notes/gen/tables/config-declaration.tsv",
                          "notes/gen/tables/configs.tsv",
                          "notes/data/conjecture-standing.tsv",
                          "notes/gen/tables/families.tsv",
                          "notes/gen/tables/family-config.tsv",
                          "notes/gen/tables/family-lean.tsv",
                          "notes/gen/tables/family-manuscript.tsv",
                          "notes/gen/tables/family-name.tsv",
                          "notes/gen/tables/family-topic.tsv",
                          "notes/gen/tables/family-trace.tsv",
                          "notes/gen/tables/formalization-deps.tsv",
                          "notes/gen/tables/gate-rows.tsv",
                          "notes/gen/tables/lean-dirs.tsv",
                          "notes/gen/tables/links.tsv",
                          "notes/gen/tables/manuscripts.tsv",
                          "notes/gen/tables/names.tsv",
                          "notes/gen/tables/quotes.tsv",
                          "notes/gen/tables/scope-notes.tsv",
                          "notes/gen/tables/sources.tsv",
                          "notes/gen/tables/subfindings.tsv",
                          "notes/gen/tables/topics-rendered.tsv",
                          "notes/data/topics.tsv",
                          "notes/gen/tables/traces.tsv",
                          "notes/gen/summaries/",
                          "notes/data/",
                          "notes/development/lean-fidelity.md",
                          "notes/development/summaries-workflow.md",
                          "notes/development/upstream_history/",
                          "notes/gen/reports/citations.md",
                          "notes/gen/reports/conditional.md",
                          "notes/gen/reports/conjecture-standing.md",
                          "notes/gen/reports/counterexample-tag.md",
                          "notes/gen/reports/named-conjectures.md",
                          "notes/gen/reports/resolution-tag.md",
                          "notes/gen/reports/t0-triage.md",
                          "notes/templates/",
                          "notes/gen/index/",
                          "notes/scripts/",
                          "notes/development/probe/2026-10-11_writers.txt",
                          "notes/development/probe/2026-10-11_checkers.txt",
                                            "notes/gen/proofs/",
          "notes/README.md",
          "notes/development/fleet-design.md",
          "notes/development/index-design.md",
          "notes/development/index-links.md",
          "notes/development/templates.md",
          "notes/gen/reports/summary-review.md",
),
    # The names measurement is a record producer, not a page writer: its only tracked input is the
    # ledger, which the probe records as the single notes/ path it opens read-only. Its record is the
    # population, so render_reports.py, build_index.py, extract_named_results.py and
    # verify_named_results.py read the store instead of each walking 7,240 .tex files.
    "measure_names.py": (
            "notes/gen/tables/catalog.tsv",
            "notes/data/summaries/",
            "notes/development/upstream_history/",
            "notes/gen/index/",
            "notes/gen/reports/",
            "notes/gen/summaries/",
            "notes/gen/tables/abstracts.tsv",
            "notes/gen/tables/citation.tsv",
            "notes/gen/tables/config-declaration.tsv",
            "notes/gen/tables/configs.tsv",
            "notes/gen/tables/families.tsv",
            "notes/gen/tables/family-config.tsv",
            "notes/gen/tables/family-lean.tsv",
            "notes/gen/tables/family-manuscript.tsv",
            "notes/gen/tables/family-name.tsv",
            "notes/gen/tables/family-topic.tsv",
            "notes/gen/tables/family-trace.tsv",
            "notes/gen/tables/formalization-deps.tsv",
            "notes/gen/tables/gate-rows.tsv",
            "notes/gen/tables/lean-dirs.tsv",
            "notes/gen/tables/links.tsv",
            "notes/gen/tables/manuscripts.tsv",
            "notes/gen/tables/names.tsv",
            "notes/gen/tables/quotes.tsv",
            "notes/gen/tables/scope-notes.tsv",
            "notes/gen/tables/sources.tsv",
            "notes/gen/tables/subfindings.tsv",
            "notes/gen/tables/topics-rendered.tsv",
            "notes/gen/tables/traces.tsv",
                        "notes/templates/summaries/",
            "notes/README.md",
            "notes/data/conjecture-standing.tsv",
            "notes/data/topics.tsv",
            "notes/development/fleet-design.md",
            "notes/development/index-design.md",
            "notes/development/index-links.md",
            "notes/development/lean-fidelity.md",
            "notes/development/summaries-workflow.md",
            "notes/development/templates.md",
            "notes/templates/discipline.md.j2",
            "notes/templates/family.md.j2",
            "notes/templates/index-readme.md.j2",
            "notes/templates/name.md.j2",
            "notes/templates/topic.md.j2",
                  "notes/templates/report/",
          "notes/templates/proofs/",
          "notes/data/proofs/",
          "notes/gen/proofs/",
          "notes/data/themes.tsv",
          "notes/gen/README.md",
          "notes/gen/fleet-design.md",
          "notes/gen/index-design.md",
          "notes/gen/index-links.md",
          "notes/gen/scripts-README.md",
          "notes/gen/templates.md",
),
    # The seeder reads one page, one source, the 21 summaries pages, and the notes pages those pages
    # declare as sources. `overview.tex` is inside a hashed tree, so the key already covers it; the
    # pair page, the summaries tree and the three cited notes pages are not, so the L1 names them. The
    # probe record `notes/development/probe/2026-10-12_seed_quotes_summaries.txt` justifies this
    # list: it is the first record that names the summaries tree, and the three notes pages appear
    # because a Sources cell can point at a notes page, not only at a manuscript file.
    "seed_quotes.py": ("notes/gen/reports/subfinding-pairs.md", "notes/gen/summaries/", "notes/gen/reports/counterexample-tag.md",
                       "notes/gen/reports/t0-triage.md", "notes/gen/tables/catalog.tsv"),
    # The named-result population is a record producer: its inputs are the ledger and the five hashed
    # trees, plus `measure_names.py`, whose keyed record it reads through `M.measure()`. That record
    # is a function of `measure_names.py`'s source, so the key must hash the source: a key that did
    # not could serve a population whose subject vocabulary came from a measurement that has moved.
    # The probe scope excludes `notes/scripts/`, so the source entry is hashed, not compared.
    "extract_named_results.py": (
            "notes/gen/tables/catalog.tsv",
            "notes/scripts/measure_names.py",
            "notes/data/summaries/",
            "notes/development/upstream_history/",
            "notes/gen/index/",
            "notes/gen/reports/",
            "notes/gen/summaries/",
            "notes/gen/tables/abstracts.tsv",
            "notes/gen/tables/citation.tsv",
            "notes/gen/tables/config-declaration.tsv",
            "notes/gen/tables/configs.tsv",
            "notes/gen/tables/families.tsv",
            "notes/gen/tables/family-config.tsv",
            "notes/gen/tables/family-lean.tsv",
            "notes/gen/tables/family-manuscript.tsv",
            "notes/gen/tables/family-name.tsv",
            "notes/gen/tables/family-topic.tsv",
            "notes/gen/tables/family-trace.tsv",
            "notes/gen/tables/formalization-deps.tsv",
            "notes/gen/tables/gate-rows.tsv",
            "notes/gen/tables/lean-dirs.tsv",
            "notes/gen/tables/links.tsv",
            "notes/gen/tables/manuscripts.tsv",
            "notes/gen/tables/names.tsv",
            "notes/gen/tables/quotes.tsv",
            "notes/gen/tables/scope-notes.tsv",
            "notes/gen/tables/sources.tsv",
            "notes/gen/tables/subfindings.tsv",
            "notes/gen/tables/topics-rendered.tsv",
            "notes/gen/tables/traces.tsv",
                        "notes/templates/summaries/",
            "notes/README.md",
            "notes/data/conjecture-standing.tsv",
            "notes/data/topics.tsv",
            "notes/development/fleet-design.md",
            "notes/development/index-design.md",
            "notes/development/index-links.md",
            "notes/development/lean-fidelity.md",
            "notes/development/summaries-workflow.md",
            "notes/development/templates.md",
            "notes/templates/discipline.md.j2",
            "notes/templates/family.md.j2",
            "notes/templates/index-readme.md.j2",
            "notes/templates/name.md.j2",
            "notes/templates/topic.md.j2",
                  "notes/templates/report/",
          "notes/templates/proofs/",
          "notes/data/proofs/",
          "notes/gen/proofs/",
          "notes/data/themes.tsv",
          "notes/gen/README.md",
          "notes/gen/fleet-design.md",
          "notes/gen/index-design.md",
          "notes/gen/index-links.md",
          "notes/gen/scripts-README.md",
          "notes/gen/templates.md",
),
    # The template census reads the top-level index skeletons and the report templates, the index tree
    # it counts renders into, and the registry module it reads the page set from. Its two `glob("*.j2")`
    # walks are `notes/templates/*.j2` (the five index skeletons) and `notes/templates/report/*.j2`
    # (the twenty-one report templates) — `glob` does not recurse, so the `summaries/` subdirectory's
    # skeleton is NOT in its read surface and a `notes/templates/` tree entry over-names it by one.
    # The registry entry is hashed, not compared: the probe's printed scope excludes `notes/scripts/`.
    "measure_templates.py": (
                             "notes/templates/discipline.md.j2",
                             "notes/templates/family.md.j2",
                             "notes/templates/index-readme.md.j2",
                             "notes/templates/name.md.j2",
                             "notes/templates/topic.md.j2",
                             "notes/templates/report/",
                             "notes/gen/index/",
                             "notes/scripts/catlib/templates.py",
                             "notes/data/summaries/",
                             "notes/development/upstream_history/",
                             "notes/gen/reports/",
                             "notes/gen/summaries/",
                             "notes/gen/tables/",
                             "notes/templates/summaries/",
                             "notes/README.md",
                             "notes/data/conjecture-standing.tsv",
                             "notes/data/topics.tsv",
                             "notes/development/fleet-design.md",
                             "notes/development/index-design.md",
                             "notes/development/index-links.md",
                             "notes/development/lean-fidelity.md",
                             "notes/development/summaries-workflow.md",
                             "notes/development/templates.md",
                  "notes/data/proofs/",
          "notes/gen/proofs/",
          "notes/data/themes.tsv",
          "notes/gen/README.md",
          "notes/gen/fleet-design.md",
          "notes/gen/index-design.md",
          "notes/gen/index-links.md",
          "notes/gen/scripts-README.md",
          "notes/gen/templates.md",
          "notes/templates/proofs/",
),
    # The FTS builder reads only the corpus: every `.tex` under `preprints/` and `overview.tex`, both
    # inside the hashed trees. It opens no `notes/` file, so its L1 is empty and the probe scope
    # (which excludes `notes/scripts/`) has nothing to compare.
    "build_index_db.py": (),
    # The gate-row table is a function of the driver's report for the last completed run. The report is
    # untracked scratch under `.qwen/`, so the key hashes its bytes directly; the probe record prints
    # the `notes/` bucket, which cannot name it, so this writer is probe-exempt.
    "measure_gate_rows.py": (".qwen/tmp/reports/gate_run1.txt",),
    # The check()-count probe reads the whole `notes/` tree, not just the script tree. It loads the
    # eleven checker sources and runs the eleven test files under `notes/scripts/`, and each checker
    # reads the page it verifies, so a measured count is a function of the page bytes too. A key that
    # hashed only `notes/scripts/` served a stale record after a page sweep: the probe measured `-1`
    # for `verify_fleet_design` while the fleet page carried a superseded gate-row count, and the
    # cached record kept serving that `-1` after the render swept the page. The probe scope excludes
    # `notes/scripts/`, so the entry is hashed, not compared, and the writer is probe-exempt.
    "measure_check_calls.py": ("notes/",),
    # The summary renderer reads the data files, the skeleton, and README.md (through
    # build_catalog's trace attribution). The quote spans come from the data file's quotes block,
    # not from quotes.tsv, so the renderer is a root: it reads only hand-maintained data. The
    # manuscript store reads preprints/ (inside a hashed tree), so no L1 entry for it. The index
    # README is generated from the ledger (catalog.tsv), which is not in a hashed tree, so it is
    # named here.
    # Probe record pending: the writer is new and the audit-hook probe has not been re-run over it.
    "build_summaries.py": ("README.md", "notes/data/summaries/",
                           "notes/data/proofs/",
                           "notes/templates/summaries/summary.md.j2",
                           "notes/gen/tables/catalog.tsv"),
    # The proof renderer reads the data files, the skeleton, and README.md (through
    # build_catalog's trace attribution). Its README generator uses the fams dict, not the
    # ledger, so it reads no catalog.tsv. The quote spans come from the data file's quotes
    # block, so the renderer is a root: it reads only hand-maintained data.
    # Probe record pending: the writer is new and the audit-hook probe has not been re-run over it.
    "build_proofs.py": ("README.md", "notes/data/proofs/",
                        "notes/templates/proofs/proof.md.j2"),
}

ARTIFACTS: dict[str, tuple[str, ...]] = {
    "build_catalog.py": ("notes/gen/tables/catalog.tsv",),
    "build_sources.py": ("notes/gen/tables/sources.tsv",),
    "extract_links.py": ("notes/gen/tables/links.tsv",),
    "extract_subfindings.py": ("notes/gen/tables/subfindings.tsv",),
    "extract_formalization_deps.py": ("notes/gen/tables/formalization-deps.tsv",),
    "compare_abstracts.py": ("notes/gen/tables/abstracts.tsv",),
    "build_index.py": ("notes/gen/index/",),
    "render_reports.py": REPORT_PAGES,
    # A record producer has no tracked artifact: its bytes land under the keyed store, which the
    # `.qwen/*` rule keeps untracked. The empty tuple is what makes the cache check read it as
    # "no tracked bytes to compare" and the L1 check still prove its inputs.
    "measure_names.py": (),
    "seed_quotes.py": ("notes/gen/tables/quotes.tsv",),
    # The two population producers: report-only scripts whose record is the population, so they have
    # no tracked bytes to compare and the L1 pass is what proves their read surface.
    "extract_named_results.py": (),
    "measure_templates.py": (),
    # The FTS database is untracked by the bead's rule — gitignored, rebuilt by script, never
    # committed — so there are no tracked bytes to compare, and the L1 pass proves its read surface.
    "build_index_db.py": (),
    # The gate-row table is the ninth entry in `catlib.paths.GATE_TSVS`: the per-row wall times of the
    # last completed gate run, landed from the driver's report.
    "measure_gate_rows.py": ("notes/gen/tables/gate-rows.tsv",),
    # The check()-count probe is a record producer: its record is the population the census page's
    # check() sentences quote, and there are no tracked bytes to compare.
    "measure_check_calls.py": (),
    # The summary renderer writes the 60 family pages and passes the index README through.
    "build_summaries.py": ("notes/gen/summaries/",),
    # The proof renderer writes the per-family audit pages and the index README.
    "build_proofs.py": ("notes/gen/proofs/",),
}


# The args each writer's gate row runs it with, so the verifier recomputes the same key the writer
# used. A plain run and a `--tsv` run do not share a record, so the canonical invocation is part of the key.
ARGS: dict[str, tuple[str, ...]] = {
    "build_catalog.py": (),
    "build_sources.py": (),
    "extract_links.py": (),
    "extract_subfindings.py": (),
    "extract_formalization_deps.py": (),
    "compare_abstracts.py": ("--tsv",),
    "build_index.py": (),
    "render_reports.py": (),
    # The canonical run is the plain report; `--json` dumps the same population, so a `--json` run
    # does not share the record. The key is the plain run's.
    "measure_names.py": (),
    # The canonical run is the plain report, which lands the TSV; `--tsv` prints the same rows to
    # stdout and `--check-only` measures without writing, so neither shares the plain run's record.
    "seed_quotes.py": (),
    # Report-only producers: the population is the same bytes in every mode, so the record is keyed
    # with no args and a `--check-only` run reads the record the plain run landed.
    "extract_named_results.py": (),
    "measure_templates.py": (),
    # The plain run lands the database; `--check-only` builds in memory and lands nothing, so the
    # canonical key is the plain run's.
    "build_index_db.py": (),
    # The canonical run is the plain run, which lands the TSV; `--check-only` measures the report and
    # lands nothing, so it does not share the plain run's record.
    "measure_gate_rows.py": (),
    # The plain run lands the record; `--check-only` runs the same pytest rows in memory and lands
    # nothing, so the canonical key is the plain run's.
    "measure_check_calls.py": (),
    # The plain run renders the 60 pages and passes the README through; `--check-only` measures
    # without writing, so the canonical key is the plain run's.
    "build_summaries.py": (),
    # The plain run renders the audit pages and the README; `--check-only` measures without
    # writing, so the canonical key is the plain run's.
    "build_proofs.py": (),
}

# The writers table names three writers the protocol deliberately excludes. `measure_open_probe.py`'s
# record carries a wall time per target, so it is a measurement of a run, not a function of a digest.
# `measure_checker_reads.py` is its checker-side twin. `extract_summary_data.py` is a one-time
# bootstrap: it reads the family pages and writes the `notes/data/summaries/` files the renderer reads,
# which are then tracked in git and edited as prose, so re-running it would re-derive them from the
# pages and clobber the hand edits. It is not a gate row and its output is not a pure function of a
# digest that gets re-landed, so there is no cache to keep exact — the same reason the two probes are
# excluded, and the entry is non-cached rather than an `ARTIFACTS` row (which would demand a cache
# entry for every data file the bootstrap landed).
NON_CACHED = frozenset({"measure_open_probe.py", "measure_checker_reads.py",
                        "extract_summary_data.py", "fix_blank_cites.py"})

# The registry names no writer the page lists as a checker: the one that used to —
# `refresh_summary_line_counts.py`, which rewrote the `Lines` cell of the summaries pages and ran
# first among the checkers — is retired by the summary renderer, which renders the whole page
# (Line cells included) from the data files.
PAGE_EXTRA: frozenset[str] = frozenset()

# Two writers' L1 cannot be proved against the audit-hook record. `measure_gate_rows.py` reads the
# gate driver's report under `.qwen/`, outside the `notes/` bucket the record prints, so the
# exactness pass has nothing to compare it with. `measure_check_calls.py` names the script tree,
# which the record's printed scope excludes, so its entry is hashed and never compared.
PROBE_EXEMPT = frozenset({"measure_gate_rows.py", "measure_check_calls.py",
                          "build_summaries.py", "build_proofs.py"})

# No writer currently needs its L1 hashed from HEAD. This set held `build_report_templates.py`,
# which read each page with `git show HEAD:<page>` and fed an L1 entry from its own output; it was
# deleted with the builder. A writer whose own output feeds an L1 entry (hash HEAD, not the working
# tree, so the key is a function of HEAD) and a writer that reads the working tree (like
# `measure_check_calls.py`, whose record is a function of the working-tree pages it runs) are
# distinguished by this membership. math-544.
L1_HEAD: frozenset[str] = frozenset()


# CHECKER_L1 is the checkers' read surface, a separate registry from L1. A checker writes
# nothing, so it has no ARTIFACTS entry and cannot join L1: verify_cache_promotion.py requires
# set(l1) == set(artifacts), and a checker's read surface is the pages it verifies, not artifacts
# it owns. Each entry is the checker's derived_l1 -- every tracked repo read outside the five
# hashed trees -- as a sorted tuple, exactly as measure_checker_reads.py derives it. A key can
# only name tracked bytes, so an untracked read (verify_cache_promotion.py's record store under
# .qwen/cache/) is in no entry: that is what makes the record-store checkers unkeyable. The four
# unkeyed checkers are absent from this dict; the consumer pass re-derives each surface from a
# fresh probe and compares it with the recorded entry, so an entry the derivation does not
# reproduce is a failure, not a tolerance.
CHECKER_L1: dict[str, tuple[str, ...]] = {
    "verify_abstracts.py": (
            "README.md",
            "notes/gen/reports/abstracts.md",
            "notes/scripts/build_catalog.py",
            "notes/scripts/build_sources.py",
            "notes/scripts/compare_abstracts.py",
            "notes/scripts/measure_names.py",
            "notes/scripts/verify_abstracts.py",
            "notes/gen/tables/catalog.tsv",
            "notes/gen/tables/sources.tsv",
            "notes/data/topics.tsv",
            "notes/templates/report/abstracts.md.j2",
        ),
    "verify_citations.py": (
            "notes/gen/reports/citations.md",
            "notes/scripts/verify_citations.py",
            "notes/gen/tables/catalog.tsv",
            "notes/gen/tables/subfindings.tsv",
        ),
    "verify_conditional.py": (
            "notes/gen/reports/conditional.md",
            "notes/scripts/verify_conditional.py",
        ),
    "verify_conjecture_standing.py": (
            "notes/scripts/verify_conjecture_standing.py",
            "notes/gen/tables/catalog.tsv",
            "notes/data/conjecture-standing.tsv",
        ),
    "verify_counterexample_crosscheck.py": (
            "README.md",
            "notes/gen/reports/counterexample-crosscheck.md",
            "notes/scripts/build_catalog.py",
            "notes/scripts/build_sources.py",
            "notes/scripts/compare_abstracts.py",
            "notes/scripts/measure_names.py",
            "notes/scripts/verify_counterexample_crosscheck.py",
            "notes/gen/tables/catalog.tsv",
            "notes/gen/tables/sources.tsv",
            "notes/data/topics.tsv",
            "notes/templates/report/counterexample-crosscheck.md.j2",
        ),
    "verify_dependency_drift.py": (
            "README.md",
            "notes/gen/reports/dependency-drift.md",
            "notes/gen/reports/formalization-deps.md",
            "notes/scripts/build_catalog.py",
            "notes/scripts/build_sources.py",
            "notes/scripts/compare_abstracts.py",
            "notes/scripts/measure_names.py",
            "notes/scripts/verify_dependency_drift.py",
            "notes/gen/tables/catalog.tsv",
            "notes/gen/tables/formalization-deps.tsv",
            "notes/gen/tables/sources.tsv",
            "notes/data/topics.tsv",
            "notes/templates/report/dependency-drift.md.j2",
        ),
    "verify_faithfulness.py": (
            "README.md",
            "notes/gen/reports/formalization-faithfulness.md",
            "notes/scripts/build_catalog.py",
            "notes/scripts/build_sources.py",
            "notes/scripts/compare_abstracts.py",
            "notes/scripts/measure_names.py",
            "notes/scripts/verify_faithfulness.py",
            "notes/gen/tables/catalog.tsv",
            "notes/gen/tables/sources.tsv",
            "notes/data/topics.tsv",
            "notes/templates/report/formalization-faithfulness.md.j2",
        ),
    "verify_index_design.py": (
        "README.md",
        "notes/data/topics.tsv",
        "notes/development/index-design.md",
        "notes/gen/index/README.md",
        "notes/gen/index/algebra/193-serres-intersection-multiplicity-conjecture.md",
        "notes/gen/index/algebra/194-lechs-multiplicity-conjecture.md",
        "notes/gen/index/algebra/195-a-counterexample-to-the-small-cohen-macaulay-module-conjecture.md",
        "notes/gen/index/algebra/196-a-counterexample-to-kaplanskys-zero-divisor-conjecture.md",
        "notes/gen/index/algebra/197-nonsofic-groups-and-group-ring-counterexamples.md",
        "notes/gen/index/algebra/198-a-counterexample-to-the-little-finitistic-dimension-conjecture.md",
        "notes/gen/index/algebra/199-counterexamples-to-conjectures-of-auslander-reiten-tachikawa-and-nakayama.md",
        "notes/gen/index/algebra/200-eisenbud-green-harris-and-lex-plus-powers-in-characteristic-zero.md",
        "notes/gen/index/algebra/201-a-counterexample-to-kuroshs-division-ring-problem.md",
        "notes/gen/index/algebra/202-blockwise-alperin-weight-conjecture.md",
        "notes/gen/index/algebra/203-donovans-conjecture-over-fields-and-discrete-valuation-rings.md",
        "notes/gen/index/algebra/204-tensor-saturation-for-even-spin-groups.md",
        "notes/gen/index/algebra/205-saxls-conjecture-and-universal-tensor-squares.md",
        "notes/gen/index/algebra/206-finite-lattice-representation-counterexamples-and-undecidability.md",
        "notes/gen/index/algebra/207-1-bass-and-complex-bass-trace-conjectures.md",
        "notes/gen/index/algebra/208-finite-benson-etingof-ostrik-conjecture.md",
        "notes/gen/index/algebra/209-integral-counterexamples-to-gerstens-conjecture.md",
        "notes/gen/index/algebra/210-foulkes-conjecture-for-sixth-powers-and-quadratic-stabilization.md",
        "notes/gen/index/algebraic-and-complex-geometry/032-rational-hodge-conjecture-for-cm-abelian-varieties.md",
        "notes/gen/index/algebraic-and-complex-geometry/033-campanas-orbifold-iitaka-conjecture-and-logarithmic-subadditivity.md",
        "notes/gen/index/algebraic-and-complex-geometry/034-log-abundance-and-effective-iitaka-fibrations.md",
        "notes/gen/index/algebraic-and-complex-geometry/035-threefold-log-abundance-in-numerical-dimension-one-in-characteristic-p-3.md",
        "notes/gen/index/algebraic-and-complex-geometry/036-numerical-semiampleness-and-generalized-minimal-models.md",
        "notes/gen/index/algebraic-and-complex-geometry/037-sharp-ordinary-double-point-volume-gap.md",
        "notes/gen/index/algebraic-and-complex-geometry/038-fujitas-freeness-conjecture.md",
        "notes/gen/index/algebraic-and-complex-geometry/039-nagatas-conjecture-and-maximal-seshadri-constants.md",
        "notes/gen/index/algebraic-and-complex-geometry/040-blochs-conjecture-for-complex-surfaces.md",
        "notes/gen/index/algebraic-and-complex-geometry/041-hyperkahler-syz-and-projective-space-bases.md",
        "notes/gen/index/algebraic-and-complex-geometry/042-oka-classification-for-k3-surfaces-and-other-compact-complex-surfaces.md",
        "notes/gen/index/algebraic-and-complex-geometry/043-p-w-for-fixed-determinant-moduli-spaces.md",
        "notes/gen/index/algebraic-and-complex-geometry/044-equivariant-cohomological-hikita-conjecture-for-quivers.md",
        "notes/gen/index/algebraic-and-complex-geometry/046-counterexamples-to-shafarevich-holomorphic-convexity.md",
        "notes/gen/index/algebraic-and-complex-geometry/047-complex-counterexamples-to-cancellation-and-affine-fibrations.md",
        "notes/gen/index/algebraic-and-complex-geometry/048-a-characteristic-zero-counterexample-to-lipman-zariski.md",
        "notes/gen/index/algebraic-and-complex-geometry/049-a-stable-coordinate-counterexample-in-four-variables.md",
        "notes/gen/index/algebraic-and-complex-geometry/050-a-counterexample-to-griffiths-positivity-conjecture.md",
        "notes/gen/index/algebraic-and-complex-geometry/051-kobayashis-canonical-ampleness-conjecture.md",
        "notes/gen/index/algebraic-and-complex-geometry/052-tangent-bundle-splittings-and-universal-covers.md",
        "notes/gen/index/algebraic-and-complex-geometry/053-a-counterexample-to-pixtons-original-completeness-conjecture.md",
        "notes/gen/index/algebraic-and-complex-geometry/054-counterexamples-to-kuznetsovs-rationality-conjecture.md",
        "notes/gen/index/algebraic-and-complex-geometry/055-todas-gepner-conjecture-and-large-volume-stability.md",
        "notes/gen/index/algebraic-and-complex-geometry/056-termination-of-fourfold-minimal-model-programs.md",
        "notes/gen/index/algebraic-and-complex-geometry/057-campanas-abelianity-conjecture-and-special-varieties.md",
        "notes/gen/index/algebraic-and-complex-geometry/058-kollar-pardon-universal-cover-conjecture.md",
        "notes/gen/index/algebraic-and-complex-geometry/059-counterexamples-to-zariskis-multiplicity-conjecture.md",
        "notes/gen/index/algebraic-and-complex-geometry/060-global-spherical-shell-conjecture.md",
        "notes/gen/index/algebraic-and-complex-geometry/062-lebrun-salamon-conjecture-and-projective-contact-classification.md",
        "notes/gen/index/algebraic-and-complex-geometry/063-generalized-mukai-conjecture.md",
        "notes/gen/index/algebraic-and-complex-geometry/064-constant-problem-for-surface-singularities.md",
        "notes/gen/index/algebraic-and-complex-geometry/065-virasoro-constraints-for-complete-intersections-and-projective-bundles.md",
        "notes/gen/index/algebraic-and-complex-geometry/066-bounded-klt-complements-for-fano-contractions.md",
        "notes/gen/index/algebraic-and-complex-geometry/067-campana-peternell-conjecture-in-dimension-six.md",
        "notes/gen/index/algebraic-and-complex-geometry/068-anticanonical-nonvanishing-under-smooth-semipositivity.md",
        "notes/gen/index/algebraic-and-complex-geometry/069-quantum-geometric-langlands-at-irrational-level.md",
        "notes/gen/index/combinatorics/155-a-counterexample-to-periodic-tiling-in-dimension-three.md",
        "notes/gen/index/combinatorics/156-borsuks-conjecture-fails-in-dimension-nine.md",
        "notes/gen/index/combinatorics/157-counterexamples-to-the-hadwiger-and-colin-de-verdi-ere-conjectures.md",
        "notes/gen/index/combinatorics/158-euclidean-plane-cannot-be-colored-with-five-colors.md",
        "notes/gen/index/combinatorics/159-erdoss-reciprocal-sum-conjecture-and-quasipolynomial-szemeredi-bounds.md",
        "notes/gen/index/combinatorics/160-superexponential-van-der-waerden-numbers.md",
        "notes/gen/index/combinatorics/161-counterexamples-to-sidorenkos-conjecture-and-the-forcing-conjecture.md",
        "notes/gen/index/combinatorics/162-counterexamples-to-rysers-covering-and-gyarfass-tree-cover-conjectures.md",
        "notes/gen/index/combinatorics/164-hindmans-finite-sums-and-products-conjecture.md",
        "notes/gen/index/combinatorics/165-exact-crossing-numbers-of-complete-and-complete-bipartite-graphs.md",
        "notes/gen/index/combinatorics/166-higher-dimensional-erdos-distinct-distances-conjecture.md",
        "notes/gen/index/combinatorics/167-pinned-distances-and-a-power-saving-for-planar-unit-distances.md",
        "notes/gen/index/combinatorics/168-combinatorial-invariance-of-kazhdan-lusztig-polynomials.md",
        "notes/gen/index/combinatorics/169-shareshian-wachs-e-positivity-conjecture.md",
        "notes/gen/index/combinatorics/170-sharp-logarithmic-exponents-for-off-diagonal-ramsey-numbers.md",
        "notes/gen/index/combinatorics/171-hypercube-ramsey-conjecture.md",
        "notes/gen/index/combinatorics/172-classification-of-finite-euclidean-ramsey-configurations.md",
        "notes/gen/index/combinatorics/173-seymours-second-neighborhood-conjecture.md",
        "notes/gen/index/combinatorics/174-deterministic-construction-of-strong-thin-spanning-trees.md",
        "notes/gen/index/combinatorics/175-talagrands-conjectures-and-graph-decompositions-at-expectation-thresholds.md",
        "notes/gen/index/combinatorics/176-second-kahn-kalai-conjecture.md",
        "notes/gen/index/combinatorics/177-bounded-degree-coboundary-expanders-in-every-dimension.md",
        "notes/gen/index/combinatorics/178-deterministic-nonbipartite-ramanujan-graphs-in-every-fixed-degree.md",
        "notes/gen/index/combinatorics/179-circulant-hadamard-conjecture.md",
        "notes/gen/index/combinatorics/180-barnettes-hamiltonian-cycle-conjecture.md",
        "notes/gen/index/combinatorics/181-erdos-gallai-cycle-decomposition-conjecture.md",
        "notes/gen/index/combinatorics/182-power-savings-for-polynomial-difference-free-sets.md",
        "notes/gen/index/combinatorics/183-power-savings-for-planar-halving-lines-and-k-sets.md",
        "notes/gen/index/combinatorics/184-coloring-and-independence-in-graphs-with-forbidden-subgraphs.md",
        "notes/gen/index/combinatorics/185-counterexamples-to-infinite-matroid-intersection-and-packing-covering.md",
        "notes/gen/index/combinatorics/186-friedgut-kalai-graph-and-hypergraph-threshold-conjectures.md",
        "notes/gen/index/combinatorics/187-snaky-in-21-maker-moves.md",
        "notes/gen/index/combinatorics/188-sharp-constant-in-random-triangle-removal.md",
        "notes/gen/index/combinatorics/189-exact-cycle-clique-ramsey-numbers.md",
        "notes/gen/index/combinatorics/190-polynomial-removal-fails-for-ordered-binary-matrices.md",
        "notes/gen/index/combinatorics/191-a-power-improvement-in-the-heilbronn-triangle-problem.md",
        "notes/gen/index/combinatorics/192-a-counterexample-to-the-gopalan-servedio-conjecture.md",
        "notes/gen/index/convex-and-metric-geometry/087-mahler-conjectures-and-symplectic-width.md",
        "notes/gen/index/convex-and-metric-geometry/088-pettys-projection-volume-conjecture-and-simplex-counterexamples.md",
        "notes/gen/index/convex-and-metric-geometry/089-bounded-distortion-l-1-embeddings-of-planar-and-bounded-treewidth-graphs.md",
        "notes/gen/index/convex-and-metric-geometry/090-universal-optimality-of-the-triangular-lattice.md",
        "notes/gen/index/convex-and-metric-geometry/091-logarithmic-brunn-minkowski-conjecture.md",
        "notes/gen/index/convex-and-metric-geometry/092-optimal-order-of-convex-body-covering-density.md",
        "notes/gen/index/convex-and-metric-geometry/093-dimension-free-logarithmic-sobolev-inequality-for-subgaussian-log-concave-measures.md",
        "notes/gen/index/convex-and-metric-geometry/094-subpolynomial-dimension-reduction-in-l-p.md",
        "notes/gen/index/convex-and-metric-geometry/095-hyperbolicity-cones-without-semidefinite-lifts.md",
        "notes/gen/index/convex-and-metric-geometry/096-gaussian-propeller-conjecture.md",
        "notes/gen/index/convex-and-metric-geometry/097-euclidean-steinitz-bergstrom-conjecture.md",
        "notes/gen/index/convex-and-metric-geometry/098-a-negative-answer-to-the-lang-plaut-problem.md",
        "notes/gen/index/convex-and-metric-geometry/099-sharp-distortion-of-edit-distance-into-1.md",
        "notes/gen/index/convex-and-metric-geometry/100-a-counterexample-to-bangs-cylinder-covering-bound.md",
        "notes/gen/index/convex-and-metric-geometry/101-sharp-simplex-conjecture-for-isotropic-constants.md",
        "notes/gen/index/differential-geometry/333-smooth-isometric-immersions-of-surfaces-into-r-4.md",
        "notes/gen/index/differential-geometry/334-a-smooth-surface-metric-with-no-local-immersion-in-r-3.md",
        "notes/gen/index/differential-geometry/335-gromovs-integral-scalar-curvature-inequality.md",
        "notes/gen/index/differential-geometry/336-spectral-scalar-curvature-and-codimension-two-width.md",
        "notes/gen/index/differential-geometry/337-cartan-hadamard-isoperimetry-and-cat-0-fillings.md",
        "notes/gen/index/differential-geometry/338-yaus-uniformization-conjecture.md",
        "notes/gen/index/differential-geometry/339-katoks-entropy-rigidity-conjecture.md",
        "notes/gen/index/differential-geometry/340-a-counterexample-to-the-nearby-lagrangian-conjecture.md",
        "notes/gen/index/differential-geometry/341-donaldsons-hypersymplectic-deformation-conjecture.md",
        "notes/gen/index/differential-geometry/342-donaldsons-tamed-to-compatible-conjecture.md",
        "notes/gen/index/differential-geometry/343-sharp-symplectic-ball-packing-criteria-in-higher-dimensions.md",
        "notes/gen/index/differential-geometry/344-metric-blaschke-conjecture.md",
        "notes/gen/index/differential-geometry/345-infinitely-many-closed-geodesics-on-spheres-and-three-manifolds.md",
        "notes/gen/index/differential-geometry/346-sharp-singular-set-bounds-for-stationary-integral-varifolds.md",
        "notes/gen/index/differential-geometry/347-counterexamples-to-strong-forms-of-arnolds-fixed-point-conjecture.md",
        "notes/gen/index/differential-geometry/348-nonnegatively-curved-einstein-four-manifolds-and-a-topological-gap.md",
        "notes/gen/index/differential-geometry/349-solomon-yau-least-volume-conjecture.md",
        "notes/gen/index/differential-geometry/350-yaus-nodal-conjecture-surfaces-and-counterexamples.md",
        "notes/gen/index/differential-geometry/351-scalar-curvature-detects-four-dimensional-ricci-flow-singularities.md",
        "notes/gen/index/differential-geometry/352-finite-time-singularity-of-calabi-flow.md",
        "notes/gen/index/differential-geometry/353-sharp-dimension-threshold-for-affine-bernstein-rigidity.md",
        "notes/gen/index/differential-geometry/354-isoperimetric-regions-in-the-cubic-three-torus.md",
        "notes/gen/index/differential-geometry/355-unique-tangent-flows-at-the-first-surface-singularity.md",
        "notes/gen/index/differential-geometry/356-giglis-characterization-of-alexandrov-curvature.md",
        "notes/gen/index/differential-geometry/357-bi-lipschitz-coordinates-at-every-regular-rcd-point.md",
        "notes/gen/index/differential-geometry/358-a-three-manifold-with-no-conjugate-points-and-no-nonpositively-curved-metric.md",
        "notes/gen/index/differential-geometry/359-negative-kahler-curvature-without-bounded-holomorphic-coordinates.md",
        "notes/gen/index/differential-geometry/360-villanis-convexity-conjecture-and-regular-optimal-transport.md",
        "notes/gen/index/differential-geometry/361-counterexamples-to-yaus-harmonic-dimension-bound.md",
        "notes/gen/index/disciplines/algebra.md",
        "notes/gen/index/disciplines/algebraic-and-complex-geometry.md",
        "notes/gen/index/disciplines/combinatorics.md",
        "notes/gen/index/disciplines/convex-and-metric-geometry.md",
        "notes/gen/index/disciplines/differential-geometry.md",
        "notes/gen/index/disciplines/dynamical-systems-and-ergodic-theory.md",
        "notes/gen/index/disciplines/functional-analysis.md",
        "notes/gen/index/disciplines/group-theory.md",
        "notes/gen/index/disciplines/mathematical-logic.md",
        "notes/gen/index/disciplines/mathematical-physics.md",
        "notes/gen/index/disciplines/number-theory.md",
        "notes/gen/index/disciplines/operator-algebras.md",
        "notes/gen/index/disciplines/partial-differential-equations.md",
        "notes/gen/index/disciplines/probability-and-statistical-mechanics.md",
        "notes/gen/index/disciplines/real-and-complex-analysis.md",
        "notes/gen/index/disciplines/theoretical-computer-science.md",
        "notes/gen/index/disciplines/topology.md",
        "notes/gen/index/dynamical-systems-and-ergodic-theory/143-uniform-limit-cycle-bounds-in-hilberts-sixteenth-problem.md",
        "notes/gen/index/dynamical-systems-and-ergodic-theory/144-banachs-simple-lebesgue-spectrum-problem.md",
        "notes/gen/index/dynamical-systems-and-ergodic-theory/145-rokhlins-multiple-mixing-problem.md",
        "notes/gen/index/dynamical-systems-and-ergodic-theory/146-sinais-positive-entropy-conjecture-for-the-standard-map.md",
        "notes/gen/index/dynamical-systems-and-ergodic-theory/147-near-boundary-birkhoff-conjecture.md",
        "notes/gen/index/dynamical-systems-and-ergodic-theory/148-dimension-formula-for-self-similar-measures-on-the-line.md",
        "notes/gen/index/dynamical-systems-and-ergodic-theory/149-permanence-for-weakly-reversible-reaction-networks.md",
        "notes/gen/index/dynamical-systems-and-ergodic-theory/150-weak-mixing-of-irrational-triangular-billiards.md",
        "notes/gen/index/dynamical-systems-and-ergodic-theory/151-a-c-1-counterexample-to-shubs-entropy-conjecture.md",
        "notes/gen/index/dynamical-systems-and-ergodic-theory/152-zero-entropy-does-not-guarantee-a-smooth-positive-volume-model.md",
        "notes/gen/index/dynamical-systems-and-ergodic-theory/153-arithmetic-classification-of-bernoulli-convolutions.md",
        "notes/gen/index/dynamical-systems-and-ergodic-theory/154-pointwise-multiple-ergodic-averages-for-mixing-transformations.md",
        "notes/gen/index/functional-analysis/322-tingleys-sphere-isometry-problem.md",
        "notes/gen/index/functional-analysis/323-relative-independence-of-the-separable-quotient-problem.md",
        "notes/gen/index/functional-analysis/324-lipschitz-equivalence-without-linear-isomorphism.md",
        "notes/gen/index/functional-analysis/325-complete-crouzeix-conjecture.md",
        "notes/gen/index/functional-analysis/326-cotype-cotype-conjecture-under-the-approximation-property.md",
        "notes/gen/index/functional-analysis/327-markov-type-characterizes-superreflexivity.md",
        "notes/gen/index/functional-analysis/328-fixed-points-of-nonexpansive-maps-in-reflexive-banach-spaces.md",
        "notes/gen/index/functional-analysis/329-a-counterexample-to-pietschs-metric-entropy-duality-conjecture.md",
        "notes/gen/index/functional-analysis/330-a-negative-answer-to-kaltons-lipschitz-free-approximation-question.md",
        "notes/gen/index/functional-analysis/331-asymptotic-midpoint-uniform-convexity-without-asymptotically-uniformly-convex-renorming.md",
        "notes/gen/index/functional-analysis/332-metric-markov-cotype-two-for-1.md",
        "notes/gen/index/group-theory/246-cannons-conjecture.md",
        "notes/gen/index/group-theory/247-an-infinite-finitely-presented-residually-finite-2-group.md",
        "notes/gen/index/group-theory/248-thompsons-group-f-is-nonamenable.md",
        "notes/gen/index/group-theory/249-a-finitely-generated-counterexample-to-eilenberg-ganea.md",
        "notes/gen/index/group-theory/250-boone-higman-conjecture-and-higher-finiteness.md",
        "notes/gen/index/group-theory/251-amenability-unitarizability-and-ulam-stability.md",
        "notes/gen/index/group-theory/252-a-non-residually-finite-torsion-free-hyperbolic-group.md",
        "notes/gen/index/group-theory/253-an-infinite-finitely-presented-simple-amenable-group.md",
        "notes/gen/index/group-theory/254-classifying-spaces-and-geometric-obstructions-for-artin-groups.md",
        "notes/gen/index/group-theory/255-quasi-isometric-rigidity-of-virtually-polycyclic-groups.md",
        "notes/gen/index/group-theory/256-howies-conjecture-on-equations-over-groups.md",
        "notes/gen/index/group-theory/257-a-hyperbolic-group-with-no-geometric-cat-0-action.md",
        "notes/gen/index/group-theory/258-gerstens-conjecture-for-one-relator-groups.md",
        "notes/gen/index/group-theory/259-a-group-without-fixed-price.md",
        "notes/gen/index/mathematical-logic/240-shelahs-eventual-categoricity-conjecture.md",
        "notes/gen/index/mathematical-logic/241-rigidity-of-the-turing-degrees.md",
        "notes/gen/index/mathematical-logic/242-single-fold-diophantine-representations.md",
        "notes/gen/index/mathematical-logic/243-choiceless-counting-does-not-capture-polynomial-time.md",
        "notes/gen/index/mathematical-logic/244-partition-principle-does-not-imply-choice.md",
        "notes/gen/index/mathematical-logic/245-barendregt-geuvers-klop-conjecture.md",
        "notes/gen/index/mathematical-physics/260-spacetime-penrose-inequalities-and-rigidity.md",
        "notes/gen/index/mathematical-physics/261-localization-and-delocalization-in-the-anderson-model.md",
        "notes/gen/index/mathematical-physics/262-sharp-one-dimensional-lieb-thirring-inequalities.md",
        "notes/gen/index/mathematical-physics/263-ionization-and-generalized-ionization-conjectures.md",
        "notes/gen/index/mathematical-physics/264-strong-cosmic-censorship-near-two-ended-kerr-data.md",
        "notes/gen/index/mathematical-physics/265-two-dimensional-gapped-area-law.md",
        "notes/gen/index/mathematical-physics/266-exactly-three-mutually-unbiased-bases-in-dimension-six.md",
        "notes/gen/index/mathematical-physics/267-positive-temperature-bose-einstein-condensation-and-quantum-depletion.md",
        "notes/gen/index/mathematical-physics/268-spin-one-haldane-gap.md",
        "notes/gen/index/mathematical-physics/269-laughlin-gap-and-stability-under-scalar-disorder.md",
        "notes/gen/index/mathematical-physics/270-threshold-and-positive-energy-bound-states-of-the-bfss-model.md",
        "notes/gen/index/mathematical-physics/271-blochs-law-and-spontaneous-ferromagnetic-order.md",
        "notes/gen/index/mathematical-physics/272-entanglement-without-secret-key-and-the-ppt-square-conjecture.md",
        "notes/gen/index/mathematical-physics/273-entropy-photon-number-inequality.md",
        "notes/gen/index/mathematical-physics/274-moores-parity-conjecture-for-qac-0.md",
        "notes/gen/index/mathematical-physics/275-qma-hardness-of-continuum-coulomb-energy.md",
        "notes/gen/index/mathematical-physics/276-classical-capacity-of-generalized-amplitude-damping.md",
        "notes/gen/index/mathematical-physics/277-threshold-repetition-for-entangled-games.md",
        "notes/gen/index/mathematical-physics/278-failure-of-kohn-sham-ensemble-representation.md",
        "notes/gen/index/mathematical-physics/279-exact-quantum-factoring-over-a-fixed-finite-gate-set.md",
        "notes/gen/index/mathematical-physics/280-strong-locality-for-strongly-rational-unitary-vertex-operator-algebras.md",
        "notes/gen/index/mathematical-physics/281-qaoa-optimality-for-the-sk-model.md",
        "notes/gen/index/mathematical-physics/282-scale-to-conformal-enhancement-in-four-dimensional-qft.md",
        "notes/gen/index/mathematical-physics/283-polynomial-time-constant-error-unitary-synthesis-from-a-boolean-oracle.md",
        "notes/gen/index/mathematical-physics/284-optimal-randomized-quantum-query-exponent.md",
        "notes/gen/index/names/abhyankar.md",
        "notes/gen/index/names/adams.md",
        "notes/gen/index/names/aharoni.md",
        "notes/gen/index/names/ahlberg.md",
        "notes/gen/index/names/ahlfors.md",
        "notes/gen/index/names/albanese.md",
        "notes/gen/index/names/alexandrov.md",
        "notes/gen/index/names/alperin.md",
        "notes/gen/index/names/amitsur.md",
        "notes/gen/index/names/ampere.md",
        "notes/gen/index/names/anderson.md",
        "notes/gen/index/names/anosov.md",
        "notes/gen/index/names/arnold.md",
        "notes/gen/index/names/arthur.md",
        "notes/gen/index/names/artin.md",
        "notes/gen/index/names/artinian.md",
        "notes/gen/index/names/ashkin.md",
        "notes/gen/index/names/atiyah.md",
        "notes/gen/index/names/auslander.md",
        "notes/gen/index/names/bacharach.md",
        "notes/gen/index/names/baire.md",
        "notes/gen/index/names/banach.md",
        "notes/gen/index/names/bang.md",
        "notes/gen/index/names/barker.md",
        "notes/gen/index/names/barnette.md",
        "notes/gen/index/names/barthel.md",
        "notes/gen/index/names/bass.md",
        "notes/gen/index/names/baum.md",
        "notes/gen/index/names/baumslag.md",
        "notes/gen/index/names/bayes.md",
        "notes/gen/index/names/belk.md",
        "notes/gen/index/names/benjamini.md",
        "notes/gen/index/names/benson.md",
        "notes/gen/index/names/bergman.md",
        "notes/gen/index/names/bergstrom.md",
        "notes/gen/index/names/bernoulli.md",
        "notes/gen/index/names/bernstein.md",
        "notes/gen/index/names/bessel.md",
        "notes/gen/index/names/betti.md",
        "notes/gen/index/names/bianchi.md",
        "notes/gen/index/names/birch.md",
        "notes/gen/index/names/birkhoff.md",
        "notes/gen/index/names/blaschke.md",
        "notes/gen/index/names/bloch.md",
        "notes/gen/index/names/bochner.md",
        "notes/gen/index/names/bockstein.md",
        "notes/gen/index/names/bogomolov.md",
        "notes/gen/index/names/boltzmann.md",
        "notes/gen/index/names/bondi.md",
        "notes/gen/index/names/boolean.md",
        "notes/gen/index/names/boone.md",
        "notes/gen/index/names/borel.md",
        "notes/gen/index/names/borsuk.md",
        "notes/gen/index/names/bose.md",
        "notes/gen/index/names/bott.md",
        "notes/gen/index/names/bourgain.md",
        "notes/gen/index/names/bowditch.md",
        "notes/gen/index/names/brakke.md",
        "notes/gen/index/names/branden.md",
        "notes/gen/index/names/bray.md",
        "notes/gen/index/names/brenier.md",
        "notes/gen/index/names/brennan.md",
        "notes/gen/index/names/brown.md",
        "notes/gen/index/names/brownian.md",
        "notes/gen/index/names/brunn.md",
        "notes/gen/index/names/busemann.md",
        "notes/gen/index/names/calabi.md",
        "notes/gen/index/names/calderon.md",
        "notes/gen/index/names/cameron.md",
        "notes/gen/index/names/campana.md",
        "notes/gen/index/names/cannon.md",
        "notes/gen/index/names/carleson.md",
        "notes/gen/index/names/carrion.md",
        "notes/gen/index/names/cartan.md",
        "notes/gen/index/names/cartesian.md",
        "notes/gen/index/names/cartier.md",
        "notes/gen/index/names/casimir.md",
        "notes/gen/index/names/castillejos.md",
        "notes/gen/index/names/catalan.md",
        "notes/gen/index/names/cauchy.md",
        "notes/gen/index/names/cayley.md",
        "notes/gen/index/names/chai.md",
        "notes/gen/index/names/chatterji.md",
        "notes/gen/index/names/chebotarev.md",
        "notes/gen/index/names/chern.md",
        "notes/gen/index/names/chow.md",
        "notes/gen/index/names/chowla.md",
        "notes/gen/index/names/clifford.md",
        "notes/gen/index/names/cohen.md",
        "notes/gen/index/names/colin.md",
        "notes/gen/index/names/colmez.md",
        "notes/gen/index/names/connes.md",
        "notes/gen/index/names/corput.md",
        "notes/gen/index/names/coulomb.md",
        "notes/gen/index/names/courtade.md",
        "notes/gen/index/names/coxeter.md",
        "notes/gen/index/names/crouzeix.md",
        "notes/gen/index/names/cuntz.md",
        "notes/gen/index/names/curtis.md",
        "notes/gen/index/names/daugavet.md",
        "notes/gen/index/names/david.md",
        "notes/gen/index/names/deligne.md",
        "notes/gen/index/names/diophantine.md",
        "notes/gen/index/names/dirichlet.md",
        "notes/gen/index/names/dixmier.md",
        "notes/gen/index/names/dobrushin.md",
        "notes/gen/index/names/donaldson.md",
        "notes/gen/index/names/donovan.md",
        "notes/gen/index/names/dospinescu.md",
        "notes/gen/index/names/drinfeld.md",
        "notes/gen/index/names/duffin.md",
        "notes/gen/index/names/dutta.md",
        "notes/gen/index/names/dyer.md",
        "notes/gen/index/names/eccles.md",
        "notes/gen/index/names/eilenberg.md",
        "notes/gen/index/names/einsiedler.md",
        "notes/gen/index/names/einstein.md",
        "notes/gen/index/names/eisenbud.md",
        "notes/gen/index/names/eisenstein.md",
        "notes/gen/index/names/elliott.md",
        "notes/gen/index/names/emden.md",
        "notes/gen/index/names/emerton.md",
        "notes/gen/index/names/erdos.md",
        "notes/gen/index/names/etingof.md",
        "notes/gen/index/names/euclidean.md",
        "notes/gen/index/names/euler.md",
        "notes/gen/index/names/evans.md",
        "notes/gen/index/names/evington.md",
        "notes/gen/index/names/falconer.md",
        "notes/gen/index/names/fano.md",
        "notes/gen/index/names/fargues.md",
        "notes/gen/index/names/fenchel.md",
        "notes/gen/index/names/fermat.md",
        "notes/gen/index/names/feynman.md",
        "notes/gen/index/names/flint.md",
        "notes/gen/index/names/floer.md",
        "notes/gen/index/names/fock.md",
        "notes/gen/index/names/fontaine.md",
        "notes/gen/index/names/ford.md",
        "notes/gen/index/names/fortuin.md",
        "notes/gen/index/names/foulkes.md",
        "notes/gen/index/names/fourier.md",
        "notes/gen/index/names/fricke.md",
        "notes/gen/index/names/friedgut.md",
        "notes/gen/index/names/frobenius.md",
        "notes/gen/index/names/frostman.md",
        "notes/gen/index/names/fujita.md",
        "notes/gen/index/names/furstenberg.md",
        "notes/gen/index/names/gabe.md",
        "notes/gen/index/names/gale.md",
        "notes/gen/index/names/gallai.md",
        "notes/gen/index/names/galois.md",
        "notes/gen/index/names/gan.md",
        "notes/gen/index/names/ganea.md",
        "notes/gen/index/names/garsia.md",
        "notes/gen/index/names/gaudin.md",
        "notes/gen/index/names/gauss.md",
        "notes/gen/index/names/gaussian.md",
        "notes/gen/index/names/gepner.md",
        "notes/gen/index/names/gersten.md",
        "notes/gen/index/names/geuvers.md",
        "notes/gen/index/names/gevrey.md",
        "notes/gen/index/names/ghirlanda.md",
        "notes/gen/index/names/gibbs.md",
        "notes/gen/index/names/gigli.md",
        "notes/gen/index/names/giorgi.md",
        "notes/gen/index/names/glauber.md",
        "notes/gen/index/names/glazman.md",
        "notes/gen/index/names/goldbach.md",
        "notes/gen/index/names/goldfeld.md",
        "notes/gen/index/names/gongyo.md",
        "notes/gen/index/names/gopalan.md",
        "notes/gen/index/names/gotsman.md",
        "notes/gen/index/names/gowers.md",
        "notes/gen/index/names/graham.md",
        "notes/gen/index/names/gram.md",
        "notes/gen/index/names/grassmann.md",
        "notes/gen/index/names/greb.md",
        "notes/gen/index/names/green.md",
        "notes/gen/index/names/griffiths.md",
        "notes/gen/index/names/gromov.md",
        "notes/gen/index/names/gross.md",
        "notes/gen/index/names/grothendieck.md",
        "notes/gen/index/names/guerra.md",
        "notes/gen/index/names/guth.md",
        "notes/gen/index/names/gyarfas.md",
        "notes/gen/index/names/gysin.md",
        "notes/gen/index/names/haar.md",
        "notes/gen/index/names/hadamard.md",
        "notes/gen/index/names/hadwiger.md",
        "notes/gen/index/names/hahn.md",
        "notes/gen/index/names/haldane.md",
        "notes/gen/index/names/hall.md",
        "notes/gen/index/names/hamiltonian.md",
        "notes/gen/index/names/hanner.md",
        "notes/gen/index/names/hansen.md",
        "notes/gen/index/names/hardy.md",
        "notes/gen/index/names/harris.md",
        "notes/gen/index/names/hartogs.md",
        "notes/gen/index/names/hasse.md",
        "notes/gen/index/names/hassett.md",
        "notes/gen/index/names/hausdorff.md",
        "notes/gen/index/names/haxell.md",
        "notes/gen/index/names/hecke.md",
        "notes/gen/index/names/heegner.md",
        "notes/gen/index/names/heilbronn.md",
        "notes/gen/index/names/heintze.md",
        "notes/gen/index/names/heisenberg.md",
        "notes/gen/index/names/henon.md",
        "notes/gen/index/names/hermite.md",
        "notes/gen/index/names/hermitian.md",
        "notes/gen/index/names/hessenberg.md",
        "notes/gen/index/names/hessian.md",
        "notes/gen/index/names/higgs.md",
        "notes/gen/index/names/higman.md",
        "notes/gen/index/names/hikita.md",
        "notes/gen/index/names/hilbert.md",
        "notes/gen/index/names/hindman.md",
        "notes/gen/index/names/hirshberg.md",
        "notes/gen/index/names/hochschild.md",
        "notes/gen/index/names/hodge.md",
        "notes/gen/index/names/hoffman.md",
        "notes/gen/index/names/holder.md",
        "notes/gen/index/names/honda.md",
        "notes/gen/index/names/hopf.md",
        "notes/gen/index/names/hovey.md",
        "notes/gen/index/names/howe.md",
        "notes/gen/index/names/howie.md",
        "notes/gen/index/names/huang.md",
        "notes/gen/index/names/hubbard.md",
        "notes/gen/index/names/huh.md",
        "notes/gen/index/names/hurewicz.md",
        "notes/gen/index/names/hutchcroft.md",
        "notes/gen/index/names/iitaka.md",
        "notes/gen/index/names/ising.md",
        "notes/gen/index/names/jacelon.md",
        "notes/gen/index/names/jacobi.md",
        "notes/gen/index/names/jacobian.md",
        "notes/gen/index/names/jacobsthal.md",
        "notes/gen/index/names/jiang.md",
        "notes/gen/index/names/jordan.md",
        "notes/gen/index/names/kac.md",
        "notes/gen/index/names/kadets.md",
        "notes/gen/index/names/kadison.md",
        "notes/gen/index/names/kahler.md",
        "notes/gen/index/names/kahn.md",
        "notes/gen/index/names/kakeya.md",
        "notes/gen/index/names/kalai.md",
        "notes/gen/index/names/kalton.md",
        "notes/gen/index/names/kaplansky.md",
        "notes/gen/index/names/karcher.md",
        "notes/gen/index/names/kasteleyn.md",
        "notes/gen/index/names/kastler.md",
        "notes/gen/index/names/katok.md",
        "notes/gen/index/names/katz.md",
        "notes/gen/index/names/kawamata.md",
        "notes/gen/index/names/kazhdan.md",
        "notes/gen/index/names/kerr.md",
        "notes/gen/index/names/kervaire.md",
        "notes/gen/index/names/khot.md",
        "notes/gen/index/names/kirchberg.md",
        "notes/gen/index/names/kirkpatrick.md",
        "notes/gen/index/names/kleiner.md",
        "notes/gen/index/names/klop.md",
        "notes/gen/index/names/kobayashi.md",
        "notes/gen/index/names/kodaira.md",
        "notes/gen/index/names/koebe.md",
        "notes/gen/index/names/kohn.md",
        "notes/gen/index/names/kollar.md",
        "notes/gen/index/names/konyagin.md",
        "notes/gen/index/names/koszul.md",
        "notes/gen/index/names/kraetzer.md",
        "notes/gen/index/names/kuga.md",
        "notes/gen/index/names/kumar.md",
        "notes/gen/index/names/kummer.md",
        "notes/gen/index/names/kunz.md",
        "notes/gen/index/names/kurosh.md",
        "notes/gen/index/names/kuznetsov.md",
        "notes/gen/index/names/lafforgue.md",
        "notes/gen/index/names/lagrangian.md",
        "notes/gen/index/names/laguerre.md",
        "notes/gen/index/names/lammers.md",
        "notes/gen/index/names/landau.md",
        "notes/gen/index/names/lang.md",
        "notes/gen/index/names/langlands.md",
        "notes/gen/index/names/laplace.md",
        "notes/gen/index/names/laplacian.md",
        "notes/gen/index/names/lashof.md",
        "notes/gen/index/names/laughlin.md",
        "notes/gen/index/names/laurent.md",
        "notes/gen/index/names/lawson.md",
        "notes/gen/index/names/lazic.md",
        "notes/gen/index/names/lebesgue.md",
        "notes/gen/index/names/lech.md",
        "notes/gen/index/names/lee.md",
        "notes/gen/index/names/legendre.md",
        "notes/gen/index/names/lehn.md",
        "notes/gen/index/names/lelong.md",
        "notes/gen/index/names/leman.md",
        "notes/gen/index/names/leng.md",
        "notes/gen/index/names/levi.md",
        "notes/gen/index/names/levine.md",
        "notes/gen/index/names/lieb.md",
        "notes/gen/index/names/lienard.md",
        "notes/gen/index/names/lima.md",
        "notes/gen/index/names/lindenstrauss.md",
        "notes/gen/index/names/linial.md",
        "notes/gen/index/names/liouville.md",
        "notes/gen/index/names/lipman.md",
        "notes/gen/index/names/lipschitz.md",
        "notes/gen/index/names/littlewood.md",
        "notes/gen/index/names/loewner.md",
        "notes/gen/index/names/lorentz.md",
        "notes/gen/index/names/lovasz.md",
        "notes/gen/index/names/luca.md",
        "notes/gen/index/names/luck.md",
        "notes/gen/index/names/lusztig.md",
        "notes/gen/index/names/macaulay.md",
        "notes/gen/index/names/mahler.md",
        "notes/gen/index/names/maker.md",
        "notes/gen/index/names/margulis.md",
        "notes/gen/index/names/markov.md",
        "notes/gen/index/names/martin.md",
        "notes/gen/index/names/mason.md",
        "notes/gen/index/names/matomaki.md",
        "notes/gen/index/names/matsumura.md",
        "notes/gen/index/names/maxwell.md",
        "notes/gen/index/names/mayer.md",
        "notes/gen/index/names/mazur.md",
        "notes/gen/index/names/mellin.md",
        "notes/gen/index/names/mendel.md",
        "notes/gen/index/names/mezard.md",
        "notes/gen/index/names/milne.md",
        "notes/gen/index/names/milnor.md",
        "notes/gen/index/names/minkowski.md",
        "notes/gen/index/names/mislin.md",
        "notes/gen/index/names/mobius.md",
        "notes/gen/index/names/moishezon.md",
        "notes/gen/index/names/monge.md",
        "notes/gen/index/names/moore.md",
        "notes/gen/index/names/morava.md",
        "notes/gen/index/names/mori.md",
        "notes/gen/index/names/morse.md",
        "notes/gen/index/names/moura.md",
        "notes/gen/index/names/mukai.md",
        "notes/gen/index/names/mumford.md",
        "notes/gen/index/names/nagata.md",
        "notes/gen/index/names/naimark.md",
        "notes/gen/index/names/nakayama.md",
        "notes/gen/index/names/naor.md",
        "notes/gen/index/names/navier.md",
        "notes/gen/index/names/neumann.md",
        "notes/gen/index/names/newman.md",
        "notes/gen/index/names/newton.md",
        "notes/gen/index/names/nikodym.md",
        "notes/gen/index/names/novikov.md",
        "notes/gen/index/names/oka.md",
        "notes/gen/index/names/ornstein.md",
        "notes/gen/index/names/ostmann.md",
        "notes/gen/index/names/ostrik.md",
        "notes/gen/index/names/ostrovsky.md",
        "notes/gen/index/names/ozawa.md",
        "notes/gen/index/names/paley.md",
        "notes/gen/index/names/pardon.md",
        "notes/gen/index/names/parisi.md",
        "notes/gen/index/names/patterson.md",
        "notes/gen/index/names/penrose.md",
        "notes/gen/index/names/perron.md",
        "notes/gen/index/names/peternell.md",
        "notes/gen/index/names/petty.md",
        "notes/gen/index/names/pfaffian.md",
        "notes/gen/index/names/phan.md",
        "notes/gen/index/names/phillips.md",
        "notes/gen/index/names/picard.md",
        "notes/gen/index/names/pieri.md",
        "notes/gen/index/names/pietsch.md",
        "notes/gen/index/names/pink.md",
        "notes/gen/index/names/pippenger.md",
        "notes/gen/index/names/pisot.md",
        "notes/gen/index/names/pixton.md",
        "notes/gen/index/names/plancherel.md",
        "notes/gen/index/names/platonov.md",
        "notes/gen/index/names/plaut.md",
        "notes/gen/index/names/poincare.md",
        "notes/gen/index/names/poisson.md",
        "notes/gen/index/names/pop.md",
        "notes/gen/index/names/popa.md",
        "notes/gen/index/names/potts.md",
        "notes/gen/index/names/quillen.md",
        "notes/gen/index/names/rabani.md",
        "notes/gen/index/names/rademacher.md",
        "notes/gen/index/names/radon.md",
        "notes/gen/index/names/radziwi.md",
        "notes/gen/index/names/raghavendra.md",
        "notes/gen/index/names/ramanujan.md",
        "notes/gen/index/names/ramsey.md",
        "notes/gen/index/names/rayleigh.md",
        "notes/gen/index/names/razak.md",
        "notes/gen/index/names/rees.md",
        "notes/gen/index/names/reiten.md",
        "notes/gen/index/names/remmert.md",
        "notes/gen/index/names/ren.md",
        "notes/gen/index/names/ricci.md",
        "notes/gen/index/names/richardson.md",
        "notes/gen/index/names/riemann.md",
        "notes/gen/index/names/riemannian.md",
        "notes/gen/index/names/riesz.md",
        "notes/gen/index/names/ringrose.md",
        "notes/gen/index/names/robert.md",
        "notes/gen/index/names/roch.md",
        "notes/gen/index/names/rokhlin.md",
        "notes/gen/index/names/rordam.md",
        "notes/gen/index/names/ryser.md",
        "notes/gen/index/names/sah.md",
        "notes/gen/index/names/saint.md",
        "notes/gen/index/names/sakai.md",
        "notes/gen/index/names/sakamoto.md",
        "notes/gen/index/names/salamon.md",
        "notes/gen/index/names/salvetti.md",
        "notes/gen/index/names/satake.md",
        "notes/gen/index/names/sathaye.md",
        "notes/gen/index/names/sawhney.md",
        "notes/gen/index/names/sawin.md",
        "notes/gen/index/names/saxl.md",
        "notes/gen/index/names/schaeffer.md",
        "notes/gen/index/names/schatten.md",
        "notes/gen/index/names/schauder.md",
        "notes/gen/index/names/schlank.md",
        "notes/gen/index/names/schmidt.md",
        "notes/gen/index/names/schnell.md",
        "notes/gen/index/names/schramm.md",
        "notes/gen/index/names/schrodinger.md",
        "notes/gen/index/names/schur.md",
        "notes/gen/index/names/schwartz.md",
        "notes/gen/index/names/schwarz.md",
        "notes/gen/index/names/schwarzschild.md",
        "notes/gen/index/names/sebastiani.md",
        "notes/gen/index/names/seifert.md",
        "notes/gen/index/names/selmer.md",
        "notes/gen/index/names/semmes.md",
        "notes/gen/index/names/serre.md",
        "notes/gen/index/names/servedio.md",
        "notes/gen/index/names/seshadri.md",
        "notes/gen/index/names/seymour.md",
        "notes/gen/index/names/shafarevich.md",
        "notes/gen/index/names/shah.md",
        "notes/gen/index/names/sham.md",
        "notes/gen/index/names/shapiro.md",
        "notes/gen/index/names/shareshian.md",
        "notes/gen/index/names/shelah.md",
        "notes/gen/index/names/sherrington.md",
        "notes/gen/index/names/shub.md",
        "notes/gen/index/names/sidorenko.md",
        "notes/gen/index/names/siegel.md",
        "notes/gen/index/names/simons.md",
        "notes/gen/index/names/sinai.md",
        "notes/gen/index/names/singer.md",
        "notes/gen/index/names/sitter.md",
        "notes/gen/index/names/smale.md",
        "notes/gen/index/names/smith.md",
        "notes/gen/index/names/snaky.md",
        "notes/gen/index/names/sobolev.md",
        "notes/gen/index/names/solitar.md",
        "notes/gen/index/names/solomon.md",
        "notes/gen/index/names/song.md",
        "notes/gen/index/names/spencer.md",
        "notes/gen/index/names/stapleton.md",
        "notes/gen/index/names/stein.md",
        "notes/gen/index/names/steinberg.md",
        "notes/gen/index/names/stiefel.md",
        "notes/gen/index/names/stokes.md",
        "notes/gen/index/names/stothers.md",
        "notes/gen/index/names/street.md",
        "notes/gen/index/names/strickland.md",
        "notes/gen/index/names/svensson.md",
        "notes/gen/index/names/swinnerton-dyer.md",
        "notes/gen/index/names/swinnerton.md",
        "notes/gen/index/names/sylow.md",
        "notes/gen/index/names/szabo.md",
        "notes/gen/index/names/szemeredi.md",
        "notes/gen/index/names/tachikawa.md",
        "notes/gen/index/names/talagrand.md",
        "notes/gen/index/names/tangherlini.md",
        "notes/gen/index/names/tao.md",
        "notes/gen/index/names/tate.md",
        "notes/gen/index/names/taylor.md",
        "notes/gen/index/names/teller.md",
        "notes/gen/index/names/thirring.md",
        "notes/gen/index/names/thom.md",
        "notes/gen/index/names/thomason.md",
        "notes/gen/index/names/thompson.md",
        "notes/gen/index/names/thorp.md",
        "notes/gen/index/names/tikuisis.md",
        "notes/gen/index/names/tingley.md",
        "notes/gen/index/names/toda.md",
        "notes/gen/index/names/toeplitz.md",
        "notes/gen/index/names/tolsa.md",
        "notes/gen/index/names/toms.md",
        "notes/gen/index/names/trotter.md",
        "notes/gen/index/names/trudinger.md",
        "notes/gen/index/names/turing.md",
        "notes/gen/index/names/uhlenbeck.md",
        "notes/gen/index/names/ulam.md",
        "notes/gen/index/names/urysohn.md",
        "notes/gen/index/names/vaes.md",
        "notes/gen/index/names/verbitsky.md",
        "notes/gen/index/names/verdiere.md",
        "notes/gen/index/names/verlinde.md",
        "notes/gen/index/names/veronese.md",
        "notes/gen/index/names/vey.md",
        "notes/gen/index/names/viana.md",
        "notes/gen/index/names/viehweg.md",
        "notes/gen/index/names/vietoris.md",
        "notes/gen/index/names/villain.md",
        "notes/gen/index/names/villani.md",
        "notes/gen/index/names/vinberg.md",
        "notes/gen/index/names/virasoro.md",
        "notes/gen/index/names/vlasov.md",
        "notes/gen/index/names/voiculescu.md",
        "notes/gen/index/names/voronoi.md",
        "notes/gen/index/names/wachs.md",
        "notes/gen/index/names/waerden.md",
        "notes/gen/index/names/wakimoto.md",
        "notes/gen/index/names/waldhausen.md",
        "notes/gen/index/names/walfisz.md",
        "notes/gen/index/names/wang.md",
        "notes/gen/index/names/ward.md",
        "notes/gen/index/names/weil.md",
        "notes/gen/index/names/weinstein.md",
        "notes/gen/index/names/weisfeiler.md",
        "notes/gen/index/names/weiss.md",
        "notes/gen/index/names/werner.md",
        "notes/gen/index/names/weyl.md",
        "notes/gen/index/names/whitney.md",
        "notes/gen/index/names/whittaker.md",
        "notes/gen/index/names/wick.md",
        "notes/gen/index/names/wilson.md",
        "notes/gen/index/names/winter.md",
        "notes/gen/index/names/witt.md",
        "notes/gen/index/names/woodin.md",
        "notes/gen/index/names/yang.md",
        "notes/gen/index/names/yau.md",
        "notes/gen/index/names/young.md",
        "notes/gen/index/names/zacharias.md",
        "notes/gen/index/names/zagier.md",
        "notes/gen/index/names/zarankiewicz.md",
        "notes/gen/index/names/zaremsky.md",
        "notes/gen/index/names/zariski.md",
        "notes/gen/index/names/zhang.md",
        "notes/gen/index/names/zilber.md",
        "notes/gen/index/number-theory/001-milnes-rationality-conjecture.md",
        "notes/gen/index/number-theory/002-full-birch-swinnerton-dyer-formula-in-selmer-coranks-zero-and-one.md",
        "notes/gen/index/number-theory/003-quasi-riemann-hypothesis.md",
        "notes/gen/index/number-theory/004-hilberts-tenth-problem-over-q.md",
        "notes/gen/index/number-theory/005-irrationality-of-catalans-constant.md",
        "notes/gen/index/number-theory/006-goldfelds-conjecture.md",
        "notes/gen/index/number-theory/007-two-point-chowla-and-the-corrected-binary-elliott-conjecture.md",
        "notes/gen/index/number-theory/008-deligne-drinfeld-conjecture.md",
        "notes/gen/index/number-theory/009-bogomolov-pop-and-milnor-k-theoretic-reconstruction.md",
        "notes/gen/index/number-theory/010-fontaine-mazur-modularity-at-the-prime-2-and-2-adic-pro-modularity.md",
        "notes/gen/index/number-theory/011-ford-konyagin-luca-conjecture-on-prime-predecessors.md",
        "notes/gen/index/number-theory/012-independent-largest-prime-factors-of-consecutive-integers.md",
        "notes/gen/index/number-theory/013-ostmanns-inverse-goldbach-conjecture.md",
        "notes/gen/index/number-theory/014-restricted-geometric-langlands-generic-ramanujan-and-arthur-parameters.md",
        "notes/gen/index/number-theory/015-torus-packet-equidistribution-in-prime-quartic-and-sextic-degrees.md",
        "notes/gen/index/number-theory/016-zilber-pink-in-abelian-varieties-and-the-siegel-threefold.md",
        "notes/gen/index/number-theory/017-irrationality-exponent-of-is-2.md",
        "notes/gen/index/number-theory/018-margulis-platonov-conjecture-over-global-fields.md",
        "notes/gen/index/number-theory/019-p-adic-section-conjecture.md",
        "notes/gen/index/number-theory/020-squarefree-quartics-and-power-free-polynomial-values.md",
        "notes/gen/index/number-theory/021-a-quadratic-bound-for-jacobsthals-function.md",
        "notes/gen/index/number-theory/022-weak-inhomogeneous-duffin-schaeffer-conjecture.md",
        "notes/gen/index/number-theory/023-pattersons-first-moment-for-cubic-gauss-sums.md",
        "notes/gen/index/number-theory/024-an-asymptotic-formula-for-the-number-of-totients.md",
        "notes/gen/index/number-theory/025-erdoss-short-egyptian-fraction-conjecture.md",
        "notes/gen/index/number-theory/026-positive-lower-density-of-large-prime-gaps.md",
        "notes/gen/index/number-theory/027-integral-density-on-curve-character-varieties.md",
        "notes/gen/index/number-theory/028-gaussian-moat-conjecture.md",
        "notes/gen/index/number-theory/029-artins-primitive-root-conjecture-infinitude-for-every-base.md",
        "notes/gen/index/number-theory/030-modularity-over-imaginary-quadratic-fields.md",
        "notes/gen/index/number-theory/031-uchidas-conjecture-for-open-galois-homomorphisms.md",
        "notes/gen/index/operator-algebras/285-counterexamples-to-baum-connes-and-kadison-kaplansky.md",
        "notes/gen/index/operator-algebras/286-arithmetic-rigidity-of-lattice-von-neumann-algebras.md",
        "notes/gen/index/operator-algebras/287-all-nonabelian-free-group-factors-are-isomorphic.md",
        "notes/gen/index/operator-algebras/288-kadisons-similarity-conjecture.md",
        "notes/gen/index/operator-algebras/289-strong-kadison-kastler-conjecture.md",
        "notes/gen/index/operator-algebras/290-connes-bicentralizer-conjecture-and-relative-bicentralizers.md",
        "notes/gen/index/operator-algebras/291-toms-winter-and-equivariant-jiang-su-stability.md",
        "notes/gen/index/operator-algebras/292-a-counterexample-to-kirchbergs-norm-ultrapower-embedding-problem.md",
        "notes/gen/index/operator-algebras/293-a-counterexample-to-the-hyperinvariant-subspace-problem.md",
        "notes/gen/index/operator-algebras/294-a-counterexample-to-kaplanskys-quasitrace-conjecture.md",
        "notes/gen/index/operator-algebras/295-kadison-ringrose-cohomology-conjecture.md",
        "notes/gen/index/operator-algebras/296-generator-problem-for-finite-factors.md",
        "notes/gen/index/operator-algebras/297-a-zfc-counterexample-to-naimarks-problem.md",
        "notes/gen/index/operator-algebras/298-a-counterexample-to-voiculescus-free-entropy-equality-conjecture.md",
        "notes/gen/index/operator-algebras/299-kirchberg-r-rdam-character-criterion.md",
        "notes/gen/index/operator-algebras/300-popa-vaes-quadratic-strong-operator-paving-conjecture.md",
        "notes/gen/index/operator-algebras/301-classification-by-trace-cones-after-razak-jacelon-stabilization.md",
        "notes/gen/index/operator-algebras/302-phillips-toms-formula-for-minimal-integer-actions.md",
        "notes/gen/index/operator-algebras/303-from-ordinary-to-strong-pure-infiniteness.md",
        "notes/gen/index/partial-differential-equations/362-global-smoothness-for-relativistic-vlasov-maxwell.md",
        "notes/gen/index/partial-differential-equations/363-boltzmann-nonuniqueness-with-exact-local-conservation.md",
        "notes/gen/index/partial-differential-equations/364-kinetic-limits-and-fluctuations-over-the-boltzmann-lifespan.md",
        "notes/gen/index/partial-differential-equations/365-joint-metric-and-connection-recovery-from-one-boundary-patch.md",
        "notes/gen/index/partial-differential-equations/366-planar-mumford-shah-regularity-conjecture.md",
        "notes/gen/index/partial-differential-equations/367-critical-dimension-for-the-one-phase-bernoulli-problem.md",
        "notes/gen/index/partial-differential-equations/368-three-dimensional-ball-evans-approximation-problem.md",
        "notes/gen/index/partial-differential-equations/369-hot-spots-conjecture-for-simply-connected-planar-domains.md",
        "notes/gen/index/partial-differential-equations/370-subcritical-lane-emden-and-henon-lane-emden-conjectures.md",
        "notes/gen/index/partial-differential-equations/371-stable-blowup-for-a-defocusing-schrodinger-equation.md",
        "notes/gen/index/partial-differential-equations/372-global-uniqueness-in-smooth-isotropic-elasticity.md",
        "notes/gen/index/partial-differential-equations/373-nonattainment-in-three-marginal-coulomb-transport.md",
        "notes/gen/index/partial-differential-equations/374-sharp-one-third-stability-of-optimal-transport-maps.md",
        "notes/gen/index/partial-differential-equations/375-de-giorgis-conjecture-in-dimension-eight.md",
        "notes/gen/index/partial-differential-equations/376-universal-computation-in-forced-navier-stokes-flows.md",
        "notes/gen/index/partial-differential-equations/377-interior-c-1-regularity-for-infinity-harmonic-functions.md",
        "notes/gen/index/probability-and-statistical-mechanics/211-geometry-diffusion-and-spectra-of-random-planar-maps.md",
        "notes/gen/index/probability-and-statistical-mechanics/212-no-bigeodesics-and-smooth-limit-shapes-in-planar-first-passage-percolation.md",
        "notes/gen/index/probability-and-statistical-mechanics/213-no-infinite-critical-clusters-on-quasi-transitive-graphs.md",
        "notes/gen/index/probability-and-statistical-mechanics/214-benjamini-schramm-nonuniqueness-conjecture.md",
        "notes/gen/index/probability-and-statistical-mechanics/215-massive-continuum-limits-and-exact-mass-asymptotics-for-planar-o-n-models.md",
        "notes/gen/index/probability-and-statistical-mechanics/216-critical-logarithmic-corrections-and-bkt-scaling-for-the-planar-xy-model.md",
        "notes/gen/index/probability-and-statistical-mechanics/217-low-temperature-sherrington-kirkpatrick-fluctuation-law.md",
        "notes/gen/index/probability-and-statistical-mechanics/218-conformal-universality-for-weakly-interacting-and-disordered-ising-models.md",
        "notes/gen/index/probability-and-statistical-mechanics/219-goe-universality-for-random-regular-graphs-with-weak-disorder.md",
        "notes/gen/index/probability-and-statistical-mechanics/220-directional-zero-one-laws-and-ballisticity-in-random-environments.md",
        "notes/gen/index/probability-and-statistical-mechanics/221-mezard-parisi-formula-for-diluted-spin-glasses.md",
        "notes/gen/index/probability-and-statistical-mechanics/222-perceptron-free-energies-and-microscopic-jamming.md",
        "notes/gen/index/probability-and-statistical-mechanics/223-conformal-limits-of-square-lattice-random-cluster-interfaces.md",
        "notes/gen/index/probability-and-statistical-mechanics/224-critical-and-near-critical-universality-for-voronoi-percolation.md",
        "notes/gen/index/probability-and-statistical-mechanics/225-gaussian-free-field-limits-for-the-balanced-six-vertex-model.md",
        "notes/gen/index/probability-and-statistical-mechanics/226-double-dimer-cle-4-conjecture-in-the-half-plane.md",
        "notes/gen/index/probability-and-statistical-mechanics/227-dynamical-phase-transition-in-the-sherrington-kirkpatrick-model.md",
        "notes/gen/index/probability-and-statistical-mechanics/228-continuum-phase-transitions-for-radial-pair-potentials.md",
        "notes/gen/index/probability-and-statistical-mechanics/229-sharp-three-and-four-state-reconstruction-thresholds.md",
        "notes/gen/index/probability-and-statistical-mechanics/230-exact-hausdorff-measure-for-sle.md",
        "notes/gen/index/probability-and-statistical-mechanics/231-free-uniform-spanning-forest-is-a-factor-of-iid.md",
        "notes/gen/index/probability-and-statistical-mechanics/232-gaussian-fields-and-sle-interfaces-for-lipschitz-heights.md",
        "notes/gen/index/probability-and-statistical-mechanics/233-joint-critical-ashkin-teller-scaling-limit.md",
        "notes/gen/index/probability-and-statistical-mechanics/234-all-temperature-pressure-for-orthogonally-invariant-ising-spin-glasses.md",
        "notes/gen/index/probability-and-statistical-mechanics/235-random-sat-thresholds-sharp-variance-and-computability.md",
        "notes/gen/index/probability-and-statistical-mechanics/236-factor-of-iid-threshold-for-free-ising-states-on-trees.md",
        "notes/gen/index/probability-and-statistical-mechanics/237-three-quarter-diameter-exponent-for-honeycomb-walks.md",
        "notes/gen/index/probability-and-statistical-mechanics/238-optimal-logarithmic-mixing-of-the-thorp-shuffle.md",
        "notes/gen/index/probability-and-statistical-mechanics/239-sharp-singularity-rates-for-symmetric-sign-matrices.md",
        "notes/gen/index/real-and-complex-analysis/071-koebes-circle-domain-conjecture-and-circle-domain-rigidity.md",
        "notes/gen/index/real-and-complex-analysis/072-brennans-conjecture-and-a-counterexample-to-kraetzers-prediction.md",
        "notes/gen/index/real-and-complex-analysis/073-falconer-distance-conjecture.md",
        "notes/gen/index/real-and-complex-analysis/074-kakeya-in-three-and-four-dimensions.md",
        "notes/gen/index/real-and-complex-analysis/075-l-l-fourier-convergence-conjecture.md",
        "notes/gen/index/real-and-complex-analysis/076-ultraflat-real-littlewood-polynomials.md",
        "notes/gen/index/real-and-complex-analysis/077-fourier-restriction-for-positively-curved-surfaces.md",
        "notes/gen/index/real-and-complex-analysis/078-three-dimensional-bochner-riesz-conjecture.md",
        "notes/gen/index/real-and-complex-analysis/079-local-smoothing-for-the-euclidean-wave-equation.md",
        "notes/gen/index/real-and-complex-analysis/080-sobolev-endpoint-in-carlesons-schrodinger-convergence-problem.md",
        "notes/gen/index/real-and-complex-analysis/081-david-semmes-riesz-transform-problem-in-higher-codimension.md",
        "notes/gen/index/real-and-complex-analysis/082-maximal-and-variational-bounds-for-the-triangular-hilbert-transform.md",
        "notes/gen/index/real-and-complex-analysis/083-steins-conjecture-for-hilbert-transforms-along-lipschitz-directions.md",
        "notes/gen/index/real-and-complex-analysis/084-geometric-case-of-the-erdos-similarity-conjecture.md",
        "notes/gen/index/real-and-complex-analysis/085-endpoint-regularity-of-the-planar-centered-maximal-function.md",
        "notes/gen/index/real-and-complex-analysis/086-an-l-3-bound-for-the-trilinear-hilbert-transform.md",
        "notes/gen/index/theoretical-computer-science/102-unique-games-conjecture-and-optimal-approximation-thresholds.md",
        "notes/gen/index/theoretical-computer-science/103-derandomization-of-logarithmic-space-l-rl-bpl.md",
        "notes/gen/index/theoretical-computer-science/104-quasipolynomial-algorithms-for-mean-payoff-stochastic-and-parity-games.md",
        "notes/gen/index/theoretical-computer-science/105-2-to-1-games-conjecture-with-perfect-completeness.md",
        "notes/gen/index/theoretical-computer-science/106-hardness-of-coloring-three-colorable-graphs.md",
        "notes/gen/index/theoretical-computer-science/107-matrix-multiplication-with-exponent-at-most-9-4.md",
        "notes/gen/index/theoretical-computer-science/108-a-cubic-permanent-determinant-lower-bound.md",
        "notes/gen/index/theoretical-computer-science/109-integer-multiplication-below-n-n.md",
        "notes/gen/index/theoretical-computer-science/110-optimal-order-randomized-k-server-on-arbitrary-metrics.md",
        "notes/gen/index/theoretical-computer-science/111-one-sample-matroid-prophet-inequalities-against-an-almighty-adversary.md",
        "notes/gen/index/theoretical-computer-science/112-beyond-the-square-root-exponent-for-depth-three-circuits.md",
        "notes/gen/index/theoretical-computer-science/113-approximate-counting-and-the-perfect-matching-entropy-conjecture.md",
        "notes/gen/index/theoretical-computer-science/114-approximate-counting-of-common-integer-polymatroid-bases.md",
        "notes/gen/index/theoretical-computer-science/115-sampling-and-counting-contingency-tables-with-arbitrary-margins.md",
        "notes/gen/index/theoretical-computer-science/116-uniform-identity-testing-for-noncommutative-formulas.md",
        "notes/gen/index/theoretical-computer-science/117-uniform-sparsest-cut-hardness-and-semidefinite-gaps.md",
        "notes/gen/index/theoretical-computer-science/118-unbounded-bin-packing-gaps-and-the-modified-integer-round-up-conjecture.md",
        "notes/gen/index/theoretical-computer-science/119-courtade-kumar-and-hellinger-conjectures.md",
        "notes/gen/index/theoretical-computer-science/120-almost-linear-time-exact-matching-in-general-graphs.md",
        "notes/gen/index/theoretical-computer-science/121-almost-linear-expected-time-approximation-of-edit-distance.md",
        "notes/gen/index/theoretical-computer-science/122-superpolynomial-lower-bounds-and-quasipolynomial-reconstruction-from-deletion-traces.md",
        "notes/gen/index/theoretical-computer-science/124-polynomial-time-scheduling-on-three-identical-machines.md",
        "notes/gen/index/theoretical-computer-science/125-approximation-threshold-for-metric-k-median.md",
        "notes/gen/index/theoretical-computer-science/126-exponential-semidefinite-complexity-of-perfect-matching.md",
        "notes/gen/index/theoretical-computer-science/127-asymptotic-gotsman-linial-conjecture.md",
        "notes/gen/index/theoretical-computer-science/128-a-factor-two-approximation-for-shortest-common-superstring.md",
        "notes/gen/index/theoretical-computer-science/129-exponential-state-costs-for-two-way-automata.md",
        "notes/gen/index/theoretical-computer-science/130-fourier-transforms-below-n-n.md",
        "notes/gen/index/theoretical-computer-science/131-polynomial-mixing-of-graph-switches-with-prescribed-degrees.md",
        "notes/gen/index/theoretical-computer-science/132-a-counterexample-to-the-quadratic-sensitivity-conjecture.md",
        "notes/gen/index/theoretical-computer-science/133-complexity-of-weisfeiler-leman-refinement.md",
        "notes/gen/index/theoretical-computer-science/134-generalized-star-height-at-most-three.md",
        "notes/gen/index/theoretical-computer-science/135-sharp-homogeneous-depth-five-complexity-of-matrix-products.md",
        "notes/gen/index/theoretical-computer-science/136-quasilinear-pcp-for-ppad-conjecture.md",
        "notes/gen/index/theoretical-computer-science/137-one-tape-time-simulation-in-two-fifths-power-space.md",
        "notes/gen/index/theoretical-computer-science/138-subset-sum-in-o-2-0-49n-time.md",
        "notes/gen/index/theoretical-computer-science/139-subpolynomial-queries-for-log-concave-sampling.md",
        "notes/gen/index/theoretical-computer-science/140-memory-sample-lower-bounds-for-noiseless-gaussian-regression.md",
        "notes/gen/index/theoretical-computer-science/141-existential-theory-of-the-reals-and-existential-universal-sentences-in-the-counting-hierarchy.md",
        "notes/gen/index/theoretical-computer-science/142-deterministic-polynomial-factorization-over-prime-fields.md",
        "notes/gen/index/topics/abelian-varieties.md",
        "notes/gen/index/topics/additive-combinatorics.md",
        "notes/gen/index/topics/algebraic-geometry.md",
        "notes/gen/index/topics/algebraic-topology.md",
        "notes/gen/index/topics/algorithms.md",
        "notes/gen/index/topics/analytic-number-theory.md",
        "notes/gen/index/topics/arithmetic-geometry.md",
        "notes/gen/index/topics/automorphic-forms.md",
        "notes/gen/index/topics/banach-spaces.md",
        "notes/gen/index/topics/calculus-of-variations.md",
        "notes/gen/index/topics/category-theory.md",
        "notes/gen/index/topics/cluster-algebras.md",
        "notes/gen/index/topics/coding-theory.md",
        "notes/gen/index/topics/combinatorial-games.md",
        "notes/gen/index/topics/combinatorial-optimization.md",
        "notes/gen/index/topics/commutative-algebra.md",
        "notes/gen/index/topics/complex-analysis.md",
        "notes/gen/index/topics/complex-geometry.md",
        "notes/gen/index/topics/complexity-theory.md",
        "notes/gen/index/topics/computability.md",
        "notes/gen/index/topics/condensed-matter.md",
        "notes/gen/index/topics/conformal-universality.md",
        "notes/gen/index/topics/convex-geometry.md",
        "notes/gen/index/topics/convex-optimization.md",
        "notes/gen/index/topics/curves.md",
        "notes/gen/index/topics/differential-geometry.md",
        "notes/gen/index/topics/diophantine-equations.md",
        "notes/gen/index/topics/discrete-geometry.md",
        "notes/gen/index/topics/disordered-systems.md",
        "notes/gen/index/topics/dynamical-systems.md",
        "notes/gen/index/topics/elliptic-curves.md",
        "notes/gen/index/topics/enumerative-combinatorics.md",
        "notes/gen/index/topics/ergodic-theory.md",
        "notes/gen/index/topics/expanders-and-spectral-graphs.md",
        "notes/gen/index/topics/extremal-combinatorics.md",
        "notes/gen/index/topics/fluid-dynamics.md",
        "notes/gen/index/topics/formal-languages.md",
        "notes/gen/index/topics/fractal-geometry.md",
        "notes/gen/index/topics/functional-analysis.md",
        "notes/gen/index/topics/galois-theory.md",
        "notes/gen/index/topics/game-theory.md",
        "notes/gen/index/topics/general-relativity.md",
        "notes/gen/index/topics/geometric-measure-theory.md",
        "notes/gen/index/topics/geometric-topology.md",
        "notes/gen/index/topics/graph-coloring.md",
        "notes/gen/index/topics/graph-theory.md",
        "notes/gen/index/topics/group-theory.md",
        "notes/gen/index/topics/harmonic-analysis.md",
        "notes/gen/index/topics/hilbert-problems.md",
        "notes/gen/index/topics/hypergraphs.md",
        "notes/gen/index/topics/information-theory.md",
        "notes/gen/index/topics/kinetic-theory.md",
        "notes/gen/index/topics/knot-theory.md",
        "notes/gen/index/topics/lie-theory.md",
        "notes/gen/index/topics/logic.md",
        "notes/gen/index/topics/machine-learning.md",
        "notes/gen/index/topics/manifolds.md",
        "notes/gen/index/topics/mathematical-physics.md",
        "notes/gen/index/topics/matroids.md",
        "notes/gen/index/topics/measure-theory.md",
        "notes/gen/index/topics/metric-geometry.md",
        "notes/gen/index/topics/minimal-surfaces.md",
        "notes/gen/index/topics/modular-representation.md",
        "notes/gen/index/topics/modularity.md",
        "notes/gen/index/topics/noncommutative-algebra.md",
        "notes/gen/index/topics/number-fields.md",
        "notes/gen/index/topics/operator-algebras.md",
        "notes/gen/index/topics/optimal-transport.md",
        "notes/gen/index/topics/partial-differential-equations.md",
        "notes/gen/index/topics/percolation.md",
        "notes/gen/index/topics/planar-maps-and-lattice-models.md",
        "notes/gen/index/topics/potential-theory.md",
        "notes/gen/index/topics/primes.md",
        "notes/gen/index/topics/probabilistic-combinatorics.md",
        "notes/gen/index/topics/probability.md",
        "notes/gen/index/topics/quantum-computing.md",
        "notes/gen/index/topics/quantum-information.md",
        "notes/gen/index/topics/quantum-theory.md",
        "notes/gen/index/topics/ramsey-theory.md",
        "notes/gen/index/topics/random-graphs.md",
        "notes/gen/index/topics/random-matrices.md",
        "notes/gen/index/topics/representation-theory.md",
        "notes/gen/index/topics/ricci-flow.md",
        "notes/gen/index/topics/riemannian-geometry.md",
        "notes/gen/index/topics/sampling-and-counting.md",
        "notes/gen/index/topics/spectral-theory.md",
        "notes/gen/index/topics/spin-glasses.md",
        "notes/gen/index/topics/stable-homotopy.md",
        "notes/gen/index/topics/statistical-mechanics.md",
        "notes/gen/index/topics/surfaces.md",
        "notes/gen/index/topics/symplectic-geometry.md",
        "notes/gen/index/topics/tropical-geometry.md",
        "notes/gen/index/topology/304-hilbert-smith-conjecture-in-every-dimension.md",
        "notes/gen/index/topology/305-counterexamples-to-disk-embedding-and-walls-manifold-conjecture.md",
        "notes/gen/index/topology/306-purely-cosmetic-surgery-conjecture-for-knots-in-s-3.md",
        "notes/gen/index/topology/307-failure-of-rational-injectivity-for-maximal-coarse-assembly.md",
        "notes/gen/index/topology/308-smith-toda-complexes-at-every-height-with-varying-primes.md",
        "notes/gen/index/topology/309-kervaire-invariant-problem-at-the-prime-three.md",
        "notes/gen/index/topology/310-quillens-conjecture-in-rational-homology.md",
        "notes/gen/index/topology/311-chais-invariant-ideal-conjecture.md",
        "notes/gen/index/topology/312-grothendieck-homotopy-hypothesis.md",
        "notes/gen/index/topology/313-finite-generation-for-the-k-n-local-sphere.md",
        "notes/gen/index/topology/314-chromatic-smith-fixed-point-problem-for-finite-p-groups.md",
        "notes/gen/index/topology/315-four-dimensional-singer-conjecture.md",
        "notes/gen/index/topology/316-curtiss-conjecture.md",
        "notes/gen/index/topology/317-thomason-model-structures-in-every-strict-higher-dimension.md",
        "notes/gen/index/topology/318-chromatic-splitting-counterexamples-and-filtrations.md",
        "notes/gen/index/topology/319-counterexamples-to-the-hahn-wilson-conjecture-at-height-two.md",
        "notes/gen/index/topology/320-a-four-dimensional-counterexample-to-borel-rigidity.md",
        "notes/gen/index/topology/321-a-counterexample-to-walls-finite-d-2-conjecture.md",
        "notes/gen/tables/abstracts.tsv",
        "notes/gen/tables/catalog.tsv",
        "notes/gen/tables/citation.tsv",
        "notes/gen/tables/config-declaration.tsv",
        "notes/gen/tables/configs.tsv",
        "notes/gen/tables/families.tsv",
        "notes/gen/tables/family-config.tsv",
        "notes/gen/tables/family-lean.tsv",
        "notes/gen/tables/family-manuscript.tsv",
        "notes/gen/tables/family-name.tsv",
        "notes/gen/tables/family-topic.tsv",
        "notes/gen/tables/family-trace.tsv",
        "notes/gen/tables/formalization-deps.tsv",
        "notes/gen/tables/gate-rows.tsv",
        "notes/gen/tables/lean-dirs.tsv",
        "notes/gen/tables/links.tsv",
        "notes/gen/tables/manuscripts.tsv",
        "notes/gen/tables/names.tsv",
        "notes/gen/tables/quotes.tsv",
        "notes/gen/tables/scope-notes.tsv",
        "notes/gen/tables/sources.tsv",
        "notes/gen/tables/subfindings.tsv",
        "notes/gen/tables/topics-rendered.tsv",
        "notes/gen/tables/traces.tsv",
        "notes/templates/report/index-design.md.j2",
        "notes/scripts/build_catalog.py",
        "notes/scripts/build_sources.py",
        "notes/scripts/compare_abstracts.py",
        "notes/scripts/measure_names.py",
        "notes/scripts/verify_index_design.py",
    ),
    "verify_named_conjectures.py": (
            "notes/gen/reports/named-conjectures.md",
            "notes/scripts/verify_named_conjectures.py",
            "notes/gen/tables/catalog.tsv",
        ),
    "verify_scope_exclusions.py": (
            "README.md",
            "notes/gen/reports/scope-exclusions.md",
            "notes/scripts/build_catalog.py",
            "notes/scripts/build_sources.py",
            "notes/scripts/compare_abstracts.py",
            "notes/scripts/measure_names.py",
            "notes/scripts/verify_scope_exclusions.py",
            "notes/gen/tables/catalog.tsv",
            "notes/gen/tables/sources.tsv",
            "notes/data/topics.tsv",
            "notes/templates/report/scope-exclusions.md.j2",
        ),
    "verify_sources.py": (
            "README.md",
            "notes/gen/reports/sources.md",
            "notes/scripts/build_catalog.py",
            "notes/scripts/build_sources.py",
            "notes/scripts/catlib/records.py",
            "notes/scripts/compare_abstracts.py",
            "notes/scripts/measure_names.py",
            "notes/scripts/verify_sources.py",
            "notes/gen/tables/catalog.tsv",
            "notes/gen/tables/sources.tsv",
            "notes/gen/tables/subfindings.tsv",
            "notes/data/topics.tsv",
            "notes/templates/report/sources.md.j2",
        ),
    "verify_subfinding_pairs.py": (
            "README.md",
            "notes/gen/reports/subfinding-pairs.md",
            "notes/scripts/build_catalog.py",
            "notes/scripts/build_sources.py",
            "notes/scripts/compare_abstracts.py",
            "notes/scripts/measure_names.py",
            "notes/scripts/verify_subfinding_pairs.py",
            "notes/gen/tables/catalog.tsv",
            "notes/gen/tables/quotes.tsv",
            "notes/gen/tables/sources.tsv",
            "notes/gen/tables/subfindings.tsv",
            "notes/data/topics.tsv",
            "notes/templates/report/subfinding-pairs.md.j2",
        ),
    "verify_subfindings.py": (
            "README.md",
            "notes/scripts/build_catalog.py",
            "notes/scripts/extract_subfindings.py",
            "notes/scripts/verify_subfindings.py",
            "notes/gen/tables/catalog.tsv",
            "notes/gen/tables/subfindings.tsv",
        ),
    "verify_summaries.py": (
        "README.md",
        "history.md",
        "notes/data/summaries/001.md",
        "notes/data/summaries/002.md",
        "notes/data/summaries/004.md",
        "notes/data/summaries/006.md",
        "notes/data/summaries/007.md",
        "notes/data/summaries/010.md",
        "notes/data/summaries/011.md",
        "notes/data/summaries/014.md",
        "notes/data/summaries/016.md",
        "notes/data/summaries/017.md",
        "notes/data/summaries/018.md",
        "notes/data/summaries/019.md",
        "notes/data/summaries/022.md",
        "notes/data/summaries/029.md",
        "notes/data/summaries/030.md",
        "notes/data/summaries/031.md",
        "notes/data/summaries/032.md",
        "notes/data/summaries/034.md",
        "notes/data/summaries/037.md",
        "notes/data/summaries/038.md",
        "notes/data/summaries/039.md",
        "notes/data/summaries/040.md",
        "notes/data/summaries/041.md",
        "notes/data/summaries/042.md",
        "notes/data/summaries/043.md",
        "notes/data/summaries/044.md",
        "notes/data/summaries/047.md",
        "notes/data/summaries/048.md",
        "notes/data/summaries/049.md",
        "notes/data/summaries/050.md",
        "notes/data/summaries/051.md",
        "notes/data/summaries/052.md",
        "notes/data/summaries/053.md",
        "notes/data/summaries/054.md",
        "notes/data/summaries/055.md",
        "notes/data/summaries/057.md",
        "notes/data/summaries/059.md",
        "notes/data/summaries/060.md",
        "notes/data/summaries/062.md",
        "notes/data/summaries/063.md",
        "notes/data/summaries/064.md",
        "notes/data/summaries/065.md",
        "notes/data/summaries/067.md",
        "notes/data/summaries/072.md",
        "notes/data/summaries/074.md",
        "notes/data/summaries/077.md",
        "notes/data/summaries/078.md",
        "notes/data/summaries/079.md",
        "notes/data/summaries/080.md",
        "notes/data/summaries/086.md",
        "notes/data/summaries/087.md",
        "notes/data/summaries/088.md",
        "notes/data/summaries/089.md",
        "notes/data/summaries/098.md",
        "notes/data/summaries/101.md",
        "notes/data/summaries/102.md",
        "notes/data/summaries/103.md",
        "notes/data/summaries/104.md",
        "notes/data/summaries/105.md",
        "notes/data/summaries/106.md",
        "notes/data/summaries/107.md",
        "notes/data/summaries/108.md",
        "notes/data/summaries/109.md",
        "notes/data/summaries/110.md",
        "notes/data/summaries/111.md",
        "notes/data/summaries/112.md",
        "notes/data/summaries/113.md",
        "notes/data/summaries/114.md",
        "notes/data/summaries/115.md",
        "notes/data/summaries/116.md",
        "notes/data/summaries/117.md",
        "notes/data/summaries/118.md",
        "notes/data/summaries/119.md",
        "notes/data/summaries/120.md",
        "notes/data/summaries/121.md",
        "notes/data/summaries/122.md",
        "notes/data/summaries/124.md",
        "notes/data/summaries/125.md",
        "notes/data/summaries/126.md",
        "notes/data/summaries/127.md",
        "notes/data/summaries/128.md",
        "notes/data/summaries/129.md",
        "notes/data/summaries/130.md",
        "notes/data/summaries/131.md",
        "notes/data/summaries/132.md",
        "notes/data/summaries/133.md",
        "notes/data/summaries/134.md",
        "notes/data/summaries/135.md",
        "notes/data/summaries/136.md",
        "notes/data/summaries/137.md",
        "notes/data/summaries/138.md",
        "notes/data/summaries/139.md",
        "notes/data/summaries/140.md",
        "notes/data/summaries/141.md",
        "notes/data/summaries/142.md",
        "notes/data/summaries/147.md",
        "notes/data/summaries/159.md",
        "notes/data/summaries/164.md",
        "notes/data/summaries/166.md",
        "notes/data/summaries/171.md",
        "notes/data/summaries/193.md",
        "notes/data/summaries/195.md",
        "notes/data/summaries/196.md",
        "notes/data/summaries/197.md",
        "notes/data/summaries/198.md",
        "notes/data/summaries/199.md",
        "notes/data/summaries/200.md",
        "notes/data/summaries/201.md",
        "notes/data/summaries/202.md",
        "notes/data/summaries/203.md",
        "notes/data/summaries/204.md",
        "notes/data/summaries/208.md",
        "notes/data/summaries/209.md",
        "notes/data/summaries/221.md",
        "notes/data/summaries/226.md",
        "notes/data/summaries/243.md",
        "notes/data/summaries/244.md",
        "notes/data/summaries/254.md",
        "notes/data/summaries/258.md",
        "notes/data/summaries/259.md",
        "notes/data/summaries/268.md",
        "notes/data/summaries/270.md",
        "notes/data/summaries/271.md",
        "notes/data/summaries/274.md",
        "notes/data/summaries/284.md",
        "notes/data/summaries/285.md",
        "notes/data/summaries/287.md",
        "notes/data/summaries/300.md",
        "notes/data/summaries/304.md",
        "notes/data/summaries/305.md",
        "notes/data/summaries/306.md",
        "notes/data/summaries/309.md",
        "notes/data/summaries/310.md",
        "notes/data/summaries/311.md",
        "notes/data/summaries/313.md",
        "notes/data/summaries/315.md",
        "notes/data/summaries/316.md",
        "notes/data/summaries/319.md",
        "notes/data/summaries/320.md",
        "notes/data/summaries/321.md",
        "notes/data/summaries/324.md",
        "notes/data/summaries/325.md",
        "notes/data/summaries/331.md",
        "notes/data/summaries/332.md",
        "notes/data/summaries/334.md",
        "notes/data/summaries/335.md",
        "notes/data/summaries/338.md",
        "notes/data/summaries/339.md",
        "notes/data/summaries/340.md",
        "notes/data/summaries/341.md",
        "notes/data/summaries/342.md",
        "notes/data/summaries/344.md",
        "notes/data/summaries/345.md",
        "notes/data/summaries/346.md",
        "notes/data/summaries/347.md",
        "notes/data/summaries/348.md",
        "notes/data/summaries/349.md",
        "notes/data/summaries/351.md",
        "notes/data/summaries/352.md",
        "notes/data/summaries/362.md",
        "notes/data/summaries/366.md",
        "notes/data/summaries/368.md",
        "notes/data/summaries/375.md",
        "notes/gen/reports/counterexample-tag.md",
        "notes/gen/reports/sources.md",
        "notes/gen/reports/t0-triage.md",
        "notes/gen/summaries/001-milnes-rationality-conjecture.md",
        "notes/gen/summaries/002-full-birch-swinnerton-dyer-formula-in-selmer-coranks-zero-and-one.md",
        "notes/gen/summaries/004-hilberts-tenth-problem-over-q.md",
        "notes/gen/summaries/006-goldfelds-conjecture.md",
        "notes/gen/summaries/007-two-point-chowla-and-the-corrected-binary-elliott-conjecture.md",
        "notes/gen/summaries/010-fontaine-mazur-modularity-at-the-prime-2-and-2-adic-pro-modularity.md",
        "notes/gen/summaries/011-ford-konyagin-luca-conjecture-on-prime-predecessors.md",
        "notes/gen/summaries/014-restricted-geometric-langlands-generic-ramanujan-and-arthur-parameters.md",
        "notes/gen/summaries/016-zilber-pink-in-abelian-varieties-and-the-siegel-threefold.md",
        "notes/gen/summaries/017-irrationality-exponent-of-is-2.md",
        "notes/gen/summaries/018-margulis-platonov-conjecture-over-global-fields.md",
        "notes/gen/summaries/019-p-adic-section-conjecture.md",
        "notes/gen/summaries/022-weak-inhomogeneous-duffin-schaeffer-conjecture.md",
        "notes/gen/summaries/029-artins-primitive-root-conjecture-infinitude-for-every-base.md",
        "notes/gen/summaries/030-modularity-over-imaginary-quadratic-fields.md",
        "notes/gen/summaries/031-uchidas-conjecture-for-open-galois-homomorphisms.md",
        "notes/gen/summaries/032-rational-hodge-conjecture-for-cm-abelian-varieties.md",
        "notes/gen/summaries/034-log-abundance-and-effective-iitaka-fibrations.md",
        "notes/gen/summaries/037-sharp-ordinary-double-point-volume-gap.md",
        "notes/gen/summaries/038-fujitas-freeness-conjecture.md",
        "notes/gen/summaries/039-nagatas-conjecture-and-maximal-seshadri-constants.md",
        "notes/gen/summaries/040-blochs-conjecture-for-complex-surfaces.md",
        "notes/gen/summaries/041-hyperkahler-syz-and-projective-space-bases.md",
        "notes/gen/summaries/042-oka-classification-for-k3-surfaces-and-other-compact-complex-surfaces.md",
        "notes/gen/summaries/043-p-w-for-fixed-determinant-moduli-spaces.md",
        "notes/gen/summaries/044-equivariant-cohomological-hikita-conjecture-for-quivers.md",
        "notes/gen/summaries/047-complex-counterexamples-to-cancellation-and-affine-fibrations.md",
        "notes/gen/summaries/048-a-characteristic-zero-counterexample-to-lipman-zariski.md",
        "notes/gen/summaries/049-a-stable-coordinate-counterexample-in-four-variables.md",
        "notes/gen/summaries/050-a-counterexample-to-griffiths-positivity-conjecture.md",
        "notes/gen/summaries/051-kobayashis-canonical-ampleness-conjecture.md",
        "notes/gen/summaries/052-tangent-bundle-splittings-and-universal-covers.md",
        "notes/gen/summaries/053-a-counterexample-to-pixtons-original-completeness-conjecture.md",
        "notes/gen/summaries/054-counterexamples-to-kuznetsovs-rationality-conjecture.md",
        "notes/gen/summaries/055-todas-gepner-conjecture-and-large-volume-stability.md",
        "notes/gen/summaries/057-campanas-abelianity-conjecture-and-special-varieties.md",
        "notes/gen/summaries/059-counterexamples-to-zariskis-multiplicity-conjecture.md",
        "notes/gen/summaries/060-global-spherical-shell-conjecture.md",
        "notes/gen/summaries/062-lebrun-salamon-conjecture-and-projective-contact-classification.md",
        "notes/gen/summaries/063-generalized-mukai-conjecture.md",
        "notes/gen/summaries/064-constant-problem-for-surface-singularities.md",
        "notes/gen/summaries/065-virasoro-constraints-for-complete-intersections-and-projective-bundles.md",
        "notes/gen/summaries/067-campana-peternell-conjecture-in-dimension-six.md",
        "notes/gen/summaries/072-brennans-conjecture-and-a-counterexample-to-kraetzers-prediction.md",
        "notes/gen/summaries/074-kakeya-in-three-and-four-dimensions.md",
        "notes/gen/summaries/077-fourier-restriction-for-positively-curved-surfaces.md",
        "notes/gen/summaries/078-three-dimensional-bochner-riesz-conjecture.md",
        "notes/gen/summaries/079-local-smoothing-for-the-euclidean-wave-equation.md",
        "notes/gen/summaries/080-sobolev-endpoint-in-carlesons-schrodinger-convergence-problem.md",
        "notes/gen/summaries/086-an-l-3-bound-for-the-trilinear-hilbert-transform.md",
        "notes/gen/summaries/087-mahler-conjectures-and-symplectic-width.md",
        "notes/gen/summaries/088-pettys-projection-volume-conjecture-and-simplex-counterexamples.md",
        "notes/gen/summaries/089-bounded-distortion-l-1-embeddings-of-planar-and-bounded-treewidth-graphs.md",
        "notes/gen/summaries/098-a-negative-answer-to-the-lang-plaut-problem.md",
        "notes/gen/summaries/101-sharp-simplex-conjecture-for-isotropic-constants.md",
        "notes/gen/summaries/102-unique-games-conjecture-and-optimal-approximation-thresholds.md",
        "notes/gen/summaries/103-derandomization-of-logarithmic-space-l-rl-bpl.md",
        "notes/gen/summaries/104-quasipolynomial-algorithms-for-mean-payoff-stochastic-and-parity-games.md",
        "notes/gen/summaries/105-2-to-1-games-conjecture-with-perfect-completeness.md",
        "notes/gen/summaries/106-hardness-of-coloring-three-colorable-graphs.md",
        "notes/gen/summaries/107-matrix-multiplication-with-exponent-at-most-9-4.md",
        "notes/gen/summaries/108-a-cubic-permanent-determinant-lower-bound.md",
        "notes/gen/summaries/109-integer-multiplication-below-n-n.md",
        "notes/gen/summaries/110-optimal-order-randomized-k-server-on-arbitrary-metrics.md",
        "notes/gen/summaries/111-one-sample-matroid-prophet-inequalities-against-an-almighty-adversary.md",
        "notes/gen/summaries/112-beyond-the-square-root-exponent-for-depth-three-circuits.md",
        "notes/gen/summaries/113-approximate-counting-and-the-perfect-matching-entropy-conjecture.md",
        "notes/gen/summaries/114-approximate-counting-of-common-integer-polymatroid-bases.md",
        "notes/gen/summaries/115-sampling-and-counting-contingency-tables-with-arbitrary-margins.md",
        "notes/gen/summaries/116-uniform-identity-testing-for-noncommutative-formulas.md",
        "notes/gen/summaries/117-uniform-sparsest-cut-hardness-and-semidefinite-gaps.md",
        "notes/gen/summaries/118-unbounded-bin-packing-gaps-and-the-modified-integer-round-up-conjecture.md",
        "notes/gen/summaries/119-courtade-kumar-and-hellinger-conjectures.md",
        "notes/gen/summaries/120-almost-linear-time-exact-matching-in-general-graphs.md",
        "notes/gen/summaries/121-almost-linear-expected-time-approximation-of-edit-distance.md",
        "notes/gen/summaries/122-superpolynomial-lower-bounds-and-quasipolynomial-reconstruction-from-deletion-traces.md",
        "notes/gen/summaries/124-polynomial-time-scheduling-on-three-identical-machines.md",
        "notes/gen/summaries/125-approximation-threshold-for-metric-k-median.md",
        "notes/gen/summaries/126-exponential-semidefinite-complexity-of-perfect-matching.md",
        "notes/gen/summaries/127-asymptotic-gotsman-linial-conjecture.md",
        "notes/gen/summaries/128-a-factor-two-approximation-for-shortest-common-superstring.md",
        "notes/gen/summaries/129-exponential-state-costs-for-two-way-automata.md",
        "notes/gen/summaries/130-fourier-transforms-below-n-n.md",
        "notes/gen/summaries/131-polynomial-mixing-of-graph-switches-with-prescribed-degrees.md",
        "notes/gen/summaries/132-a-counterexample-to-the-quadratic-sensitivity-conjecture.md",
        "notes/gen/summaries/133-complexity-of-weisfeiler-leman-refinement.md",
        "notes/gen/summaries/134-generalized-star-height-at-most-three.md",
        "notes/gen/summaries/135-sharp-homogeneous-depth-five-complexity-of-matrix-products.md",
        "notes/gen/summaries/136-quasilinear-pcp-for-ppad-conjecture.md",
        "notes/gen/summaries/137-one-tape-time-simulation-in-two-fifths-power-space.md",
        "notes/gen/summaries/138-subset-sum-in-o-2-0-49n-time.md",
        "notes/gen/summaries/139-subpolynomial-queries-for-log-concave-sampling.md",
        "notes/gen/summaries/140-memory-sample-lower-bounds-for-noiseless-gaussian-regression.md",
        "notes/gen/summaries/141-existential-theory-of-the-reals-and-existential-universal-sentences-in-the-counting-hierarchy.md",
        "notes/gen/summaries/142-deterministic-polynomial-factorization-over-prime-fields.md",
        "notes/gen/summaries/147-near-boundary-birkhoff-conjecture.md",
        "notes/gen/summaries/159-erdoss-reciprocal-sum-conjecture-and-quasipolynomial-szemeredi-bounds.md",
        "notes/gen/summaries/164-hindmans-finite-sums-and-products-conjecture.md",
        "notes/gen/summaries/166-higher-dimensional-erdos-distinct-distances-conjecture.md",
        "notes/gen/summaries/171-hypercube-ramsey-conjecture.md",
        "notes/gen/summaries/193-serres-intersection-multiplicity-conjecture.md",
        "notes/gen/summaries/195-a-counterexample-to-the-small-cohen-macaulay-module-conjecture.md",
        "notes/gen/summaries/196-a-counterexample-to-kaplanskys-zero-divisor-conjecture.md",
        "notes/gen/summaries/197-nonsofic-groups-and-group-ring-counterexamples.md",
        "notes/gen/summaries/198-a-counterexample-to-the-little-finitistic-dimension-conjecture.md",
        "notes/gen/summaries/199-counterexamples-to-conjectures-of-auslander-reiten-tachikawa-and-nakayama.md",
        "notes/gen/summaries/200-eisenbud-green-harris-and-lex-plus-powers-in-characteristic-zero.md",
        "notes/gen/summaries/201-a-counterexample-to-kuroshs-division-ring-problem.md",
        "notes/gen/summaries/202-blockwise-alperin-weight-conjecture.md",
        "notes/gen/summaries/203-donovans-conjecture-over-fields-and-discrete-valuation-rings.md",
        "notes/gen/summaries/204-tensor-saturation-for-even-spin-groups.md",
        "notes/gen/summaries/208-finite-benson-etingof-ostrik-conjecture.md",
        "notes/gen/summaries/209-integral-counterexamples-to-gerstens-conjecture.md",
        "notes/gen/summaries/221-mezard-parisi-formula-for-diluted-spin-glasses.md",
        "notes/gen/summaries/226-double-dimer-cle-4-conjecture-in-the-half-plane.md",
        "notes/gen/summaries/243-choiceless-counting-does-not-capture-polynomial-time.md",
        "notes/gen/summaries/244-partition-principle-does-not-imply-choice.md",
        "notes/gen/summaries/254-classifying-spaces-and-geometric-obstructions-for-artin-groups.md",
        "notes/gen/summaries/258-gerstens-conjecture-for-one-relator-groups.md",
        "notes/gen/summaries/259-a-group-without-fixed-price.md",
        "notes/gen/summaries/268-spin-one-haldane-gap.md",
        "notes/gen/summaries/270-threshold-and-positive-energy-bound-states-of-the-bfss-model.md",
        "notes/gen/summaries/271-blochs-law-and-spontaneous-ferromagnetic-order.md",
        "notes/gen/summaries/274-moores-parity-conjecture-for-qac-0.md",
        "notes/gen/summaries/284-optimal-randomized-quantum-query-exponent.md",
        "notes/gen/summaries/285-counterexamples-to-baum-connes-and-kadison-kaplansky.md",
        "notes/gen/summaries/287-all-nonabelian-free-group-factors-are-isomorphic.md",
        "notes/gen/summaries/300-popa-vaes-quadratic-strong-operator-paving-conjecture.md",
        "notes/gen/summaries/304-hilbert-smith-conjecture-in-every-dimension.md",
        "notes/gen/summaries/305-counterexamples-to-disk-embedding-and-walls-manifold-conjecture.md",
        "notes/gen/summaries/306-purely-cosmetic-surgery-conjecture-for-knots-in-s-3.md",
        "notes/gen/summaries/309-kervaire-invariant-problem-at-the-prime-three.md",
        "notes/gen/summaries/310-quillens-conjecture-in-rational-homology.md",
        "notes/gen/summaries/311-chais-invariant-ideal-conjecture.md",
        "notes/gen/summaries/313-finite-generation-for-the-k-n-local-sphere.md",
        "notes/gen/summaries/315-four-dimensional-singer-conjecture.md",
        "notes/gen/summaries/316-curtiss-conjecture.md",
        "notes/gen/summaries/319-counterexamples-to-the-hahn-wilson-conjecture-at-height-two.md",
        "notes/gen/summaries/320-a-four-dimensional-counterexample-to-borel-rigidity.md",
        "notes/gen/summaries/321-a-counterexample-to-walls-finite-d-2-conjecture.md",
        "notes/gen/summaries/324-lipschitz-equivalence-without-linear-isomorphism.md",
        "notes/gen/summaries/325-complete-crouzeix-conjecture.md",
        "notes/gen/summaries/331-asymptotic-midpoint-uniform-convexity-without-asymptotically-uniformly-convex-renorming.md",
        "notes/gen/summaries/332-metric-markov-cotype-two-for-1.md",
        "notes/gen/summaries/334-a-smooth-surface-metric-with-no-local-immersion-in-r-3.md",
        "notes/gen/summaries/335-gromovs-integral-scalar-curvature-inequality.md",
        "notes/gen/summaries/338-yaus-uniformization-conjecture.md",
        "notes/gen/summaries/339-katoks-entropy-rigidity-conjecture.md",
        "notes/gen/summaries/340-a-counterexample-to-the-nearby-lagrangian-conjecture.md",
        "notes/gen/summaries/341-donaldsons-hypersymplectic-deformation-conjecture.md",
        "notes/gen/summaries/342-donaldsons-tamed-to-compatible-conjecture.md",
        "notes/gen/summaries/344-metric-blaschke-conjecture.md",
        "notes/gen/summaries/345-infinitely-many-closed-geodesics-on-spheres-and-three-manifolds.md",
        "notes/gen/summaries/346-sharp-singular-set-bounds-for-stationary-integral-varifolds.md",
        "notes/gen/summaries/347-counterexamples-to-strong-forms-of-arnolds-fixed-point-conjecture.md",
        "notes/gen/summaries/348-nonnegatively-curved-einstein-four-manifolds-and-a-topological-gap.md",
        "notes/gen/summaries/349-solomon-yau-least-volume-conjecture.md",
        "notes/gen/summaries/351-scalar-curvature-detects-four-dimensional-ricci-flow-singularities.md",
        "notes/gen/summaries/352-finite-time-singularity-of-calabi-flow.md",
        "notes/gen/summaries/362-global-smoothness-for-relativistic-vlasov-maxwell.md",
        "notes/gen/summaries/366-planar-mumford-shah-regularity-conjecture.md",
        "notes/gen/summaries/368-three-dimensional-ball-evans-approximation-problem.md",
        "notes/gen/summaries/375-de-giorgis-conjecture-in-dimension-eight.md",
        "notes/gen/summaries/README.md",
        "notes/gen/tables/catalog.tsv",
        "notes/scripts/build_catalog.py",
        "notes/scripts/catlib/records.py",
        "notes/scripts/verify_summaries.py",
        "notes/templates/summaries/summary.md.j2",
    ),
    "verify_t0_chains.py": (
            "README.md",
            "notes/gen/reports/t0-chains.md",
            "notes/gen/reports/t0-triage.md",
            "notes/scripts/build_catalog.py",
            "notes/scripts/build_sources.py",
            "notes/scripts/compare_abstracts.py",
            "notes/scripts/measure_names.py",
            "notes/scripts/verify_t0_chains.py",
            "notes/gen/tables/catalog.tsv",
            "notes/gen/tables/sources.tsv",
            "notes/gen/tables/subfindings.tsv",
            "notes/data/topics.tsv",
            "notes/templates/report/t0-chains.md.j2",
        ),
    "verify_tsv_quoting.py": (
        "notes/gen/tables/abstracts.tsv",
        "notes/gen/tables/catalog.tsv",
        "notes/gen/tables/citation.tsv",
        "notes/gen/tables/config-declaration.tsv",
        "notes/gen/tables/configs.tsv",
        "notes/gen/tables/families.tsv",
        "notes/gen/tables/family-config.tsv",
        "notes/gen/tables/family-lean.tsv",
        "notes/gen/tables/family-manuscript.tsv",
        "notes/gen/tables/family-name.tsv",
        "notes/gen/tables/family-topic.tsv",
        "notes/gen/tables/family-trace.tsv",
        "notes/gen/tables/formalization-deps.tsv",
        "notes/gen/tables/gate-rows.tsv",
        "notes/gen/tables/lean-dirs.tsv",
        "notes/gen/tables/links.tsv",
        "notes/gen/tables/manuscripts.tsv",
        "notes/gen/tables/names.tsv",
        "notes/gen/tables/quotes.tsv",
        "notes/gen/tables/scope-notes.tsv",
        "notes/gen/tables/sources.tsv",
        "notes/gen/tables/subfindings.tsv",
        "notes/gen/tables/topics-rendered.tsv",
        "notes/gen/tables/traces.tsv",
        "notes/scripts/verify_tsv_quoting.py",
    ),
    "verify_verification_dirs.py": (
            "README.md",
            "notes/gen/reports/verification-dirs.md",
            "notes/scripts/build_catalog.py",
            "notes/scripts/build_sources.py",
            "notes/scripts/compare_abstracts.py",
            "notes/scripts/measure_names.py",
            "notes/scripts/verify_verification_dirs.py",
            "notes/gen/tables/catalog.tsv",
            "notes/gen/tables/sources.tsv",
            "notes/data/topics.tsv",
            "notes/templates/report/verification-dirs.md.j2",
        ),
    "verify_proofs.py": (
        "README.md",
        "notes/data/proofs/072.md",
        "notes/data/proofs/091.md",
        "notes/gen/proofs/072.md",
        "notes/gen/proofs/091.md",
        "notes/scripts/build_catalog.py",
        "notes/scripts/catlib/records.py",
        "notes/scripts/verify_proofs.py",
        "notes/templates/proofs/proof.md.j2",
    ),
}


def expand(entry: str) -> list[Path]:
    """A repo-relative file, or the tracked files under a repo-relative tree when the entry ends in `/`.

    A tree entry names the tracked source surface the writer reads, so a scratch probe under the tree
    moves no key: a key a clone cannot reproduce moves for every writer whose L1 names that tree. The
    compiled caches Python writes under `__pycache__` are not tracked, so they are not part of it. An
    explicit file entry stays as declared — `measure_gate_rows.py` names the gate driver's untracked
    report under `.qwen/` by path, and the one-rule form keeps that working.
    """
    if entry.endswith("/"):
        out = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z", "--", entry],
                             check=True, capture_output=True).stdout.decode("utf-8")
        return sorted(ROOT / rel for rel in out.split("\0") if rel and (ROOT / rel).is_file())
    return [ROOT / entry]


def own_outputs(name: str) -> set[Path]:
    """The resolved paths this writer writes — the bytes its own key must not depend on."""
    return {(ROOT / own).resolve() for own in ARTIFACTS.get(name, ())}


def l1_surface(name: str, entries: tuple[str, ...]) -> list[Path]:
    """The paths a writer's key hashes: `entries` expanded, minus the writer's own outputs.

    The subtraction is what keeps a record findable. A writer computes its key before it writes, so an
    L1 entry whose bytes the write changes moves the key the record was landed under, and the next
    reader computes a different one and finds nothing — measured as `verify_cache_promotion.py`
    reporting 1066 missing entries after one `render_reports.py` run that changed bytes.

    Resolution matters because the pages are reached two ways. `render_reports.py` writes
    `notes/gen/fleet-design.md` and its `L1` names `notes/development/fleet-design.md`, a symlink to
    it — the same file under a second name. A string comparison of the two never matches, which is why
    the registry could carry six such entries while the self-read pass reported none: five by name, plus
    the `notes/scripts/` tree entry, which reaches `notes/gen/scripts-README.md` through the symlink at
    `notes/scripts/README.md`.
    """
    own = own_outputs(name)
    return [p for entry in entries for p in expand(entry) if p.resolve() not in own]


def l1_paths(name: str) -> list[Path]:
    """The writer's declared L1 inputs, expanded, in registry order, minus its own outputs.

    An entry stays in `L1` when it is subtracted here: the audit-hook exactness pass compares the
    registry against what the probe observed the writer *open*, and dropping an entry the writer
    really opens makes the registry under-report. Only the key's surface narrows.
    """
    return l1_surface(name, L1[name])


PROBES = (
          # The post-narrowing run is what verifies the narrowed `build_index.py` registry: it is the
          # first record carrying the `target-own notes/ paths` attribution section, and its own
          # subset equals the registry's file-entry surface exactly (382 paths over 8 file entries
          # plus the summaries directory). The pre-narrowing run below it is the dated evidence for
          # the narrowing comment — the full section over the inherited surface — superseded for the
          # target by the run above it.
          ROOT / "notes" / "development" / "probe" / "2026-12-12_bi_post_narrow.txt",
          ROOT / "notes" / "development" / "probe" / "2026-12-12_bi_pre_narrow.txt",
          ROOT / "notes" / "development" / "probe" / "2026-11-05_bi.txt",
          ROOT / "notes" / "development" / "probe" / "2026-11-05_rr.txt",
          ROOT / "notes" / "development" / "probe" / "2026-11-05_mn.txt",
          ROOT / "notes" / "development" / "probe" / "2026-11-05_enr.txt",
          ROOT / "notes" / "development" / "probe" / "2026-11-05_mt.txt",
          ROOT / "notes" / "development" / "probe" / "2026-11-03_bi.txt",
          ROOT / "notes" / "development" / "probe" / "2026-11-03_rr.txt",
          ROOT / "notes" / "development" / "probe" / "2026-11-03_mn.txt",
          ROOT / "notes" / "development" / "probe" / "2026-11-03_sq.txt",
          ROOT / "notes" / "development" / "probe" / "2026-11-03_enr.txt",
          ROOT / "notes" / "development" / "probe" / "2026-11-03_mt.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-26_bi.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-26_bs.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-26_ca.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-26_el.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-26_enr.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-26_esf.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-26_mn.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-26_mt.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-26_rr.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-26_sq.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-24_rr_sweep.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-24_seed_quotes_sweep.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-16_rr_fleet.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-16_seed_quotes.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_rr_sweep.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_seed_quotes_sweep.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_mt_sweep.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_rr_098.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_seed_quotes_098.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_rr_196.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_seed_quotes_196.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_rr_195.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_seed_quotes_195.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_rr_052.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_seed_quotes_052.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_rr_050.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_seed_quotes_050.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_rr_047.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_seed_quotes_047.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_rr_324.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_seed_quotes_324.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_rr_088.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_seed_quotes_088.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_rr_072.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_seed_quotes_072.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_rr_244.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_seed_quotes_244.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_rr_243.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_seed_quotes_243.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_rr_325.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_seed_quotes_325.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_rr_049.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_seed_quotes_049.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_rr_254.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_seed_quotes_254.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_rr_039.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_seed_quotes_039.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_rr_331.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_seed_quotes_331.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_rr_042.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_seed_quotes_042.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_mt_templates.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_rr_workflow.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_rr_findings.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_mt_findings.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_rr_census.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_mt_census.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_rr_fold.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-15_mt_fold.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-14_seed_quotes_352.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-14_seed_quotes_351.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-14_seed_quotes_349.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-14_seed_quotes_348.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-14_seed_quotes_347.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-14_seed_quotes_346.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-14_seed_quotes_345.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-14_seed_quotes_344.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-14_seed_quotes_334.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-14_seed_quotes_pages.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-13_seed_quotes_258.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-13_seed_quotes_259.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-13_seed_quotes_156.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-13_seed_quotes_147.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-13_seed_quotes_332.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-13_seed_quotes_pages.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-13_seed_quotes_summaries.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-13_build_index_db.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-12_extract_named_results.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-12_measure_templates_tables.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-12_seed_quotes_summaries.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-12_rr_tables.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-12_seed_quotes.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-11_writers.txt",
          ROOT / "notes" / "development" / "probe" / "2026-10-10_writers.txt")


RUN_ARGS: dict[str, Callable[[], tuple[str, ...]]] = {
    # The workflow page renders the ready-queue length, read through a subprocess the `open`
    # audit event never sees and no tree digest covers, so a bead close invalidates the record the
    # way a file change does. The fork head is not read: the page records it as a dated literal,
    # because the commit that lands a measured head moves the head the next measurement names.
    "render_reports.py": lambda: (str(bd_ready_count()),)
}


def git_show_text(rev: str, repo_rel: str, max_hops: int = 8) -> str:
    """Read a tracked path's bytes at a revision, FOLLOWING a git symlink (tree mode 120000).

    `git show <rev>:<symlink>` returns the stored target **string**, not the target's content, and a
    link's target is relative to the link's own directory. So a page kept as a symlink into
    notes/gen/ reads as a path under the plain revision read; resolve it with
    `normpath(join(dirname(link), target))` and re-read, following the chain to its end. A plain
    blob (mode 100644) returns unchanged, so this is a superset of the plain read.
    """
    cur = repo_rel
    for _ in range(max_hops):
        listed = subprocess.run(["git", "-C", str(ROOT), "ls-tree", rev, cur],
                                capture_output=True, text=True, check=True).stdout
        mode = listed.split("\t")[0].split()[0] if listed.strip() else ""
        blob = subprocess.run(["git", "-C", str(ROOT), "show", f"{rev}:{cur}"],
                              capture_output=True, text=True, check=True).stdout
        if mode != "120000":
            return blob
        cur = os.path.normpath(PurePosixPath(cur).parent.joinpath(blob.strip()).as_posix())
    raise RuntimeError(f"symlink chain unresolved in {max_hops} hops: {repo_rel}")


def git_short(ref: str) -> str:
    return subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--short", ref],
                          check=True, capture_output=True).stdout.decode("utf-8").strip()


def bd_ready_count() -> int:
    """The ready-queue length, read from the tally line bd prints for itself."""
    out = subprocess.run(["bd", "ready"], check=True, capture_output=True).stdout.decode("utf-8")
    return int(first_group(r"Ready: (\d+) issues", out) or 0)


def key_for(name: str, args: tuple[str, ...] = ()) -> str:
    """The builder's cache key: tree digests, the builder's source, its L1 inputs, its args."""
    script = SCRIPTS / name
    if name in L1_HEAD:
        texts = tuple(git_show_text("HEAD", str(p.relative_to(ROOT))) for p in l1_paths(name))
    else:
        texts = tuple(p.read_text(encoding="utf-8") for p in l1_paths(name))
    fn = RUN_ARGS.get(name)
    extra = () if fn is None else fn()
    return digest_key(script.read_text(encoding="utf-8"), texts, tuple(args) + extra)


CHECKER_READS = ROOT / "notes" / "development" / "probe" / "checker_reads.json"


def observed_surface(name: str) -> tuple[str, ...] | None:
    """The checker's probe-observed read surface, or None when the record does not name it.

    `CHECKER_L1` is a hand-maintained declaration and it under-names: measured 2026-12-07, 12 of the
    18 keyable checkers declare a strict subset of what the probe observed, and `declared - observed`
    is **0** for all 18 — the declaration is never an over-naming, so it is a fossil of what someone
    believed the checker read rather than what it reads. A row keyed on the declaration is a row
    whose key does not move when a file it reads changes, and `gate.py`'s row cache then replays a
    stale report and exit code without running the row at all.

    The record is the ground truth about what the row reads, it is tracked, and
    `measure_checker_reads.py` is documented deterministic (a re-run lands the same bytes and the
    tree stays clean), so unlike a cache record it does not move mid-run.
    """
    try:
        entry = json.loads(CHECKER_READS.read_text(encoding="utf-8"))[name]
    except (OSError, ValueError, KeyError):
        return None
    l1 = entry.get("l1")
    return tuple(sorted(l1)) if isinstance(l1, list) and l1 else None


def key_surface(name: str) -> list[str]:
    """The surface a checker row's key covers: the declaration widened by the observation.

    A union, not a replacement. The observed surface is a superset in all 18 measured cases, so the
    union equals the observation today and can only ever widen a key tomorrow — and a wider key costs
    a cache miss (the row re-runs) where a narrower one produces a stale replay, which is the one
    failure mode a cache cannot recover from on its own.
    """
    declared = list(CHECKER_L1[name])
    observed = observed_surface(name)
    return declared if observed is None else sorted(set(declared) | set(observed))


def checker_key(name: str, args: tuple[str, ...] = ()) -> str:
    """The checker row's cache key: tree digests, the checker's source, its read surface, its args.

    Tree entries are expanded via `expand()` so a directory entry names the tracked files it
    contains. The surface is `key_surface`, not the bare declaration — see its docstring for why the
    declaration alone leaves the row's key able to miss a file the row reads.
    """
    src = (SCRIPTS / name).read_text(encoding="utf-8")
    paths = [pp for e in key_surface(name) for pp in expand(e)]
    texts = tuple(pp.read_text(encoding="utf-8", errors="replace") for pp in paths)
    return digest_key(src, texts, args)


def test_row_key(test_path: str, checker: str, args: tuple[str, ...] = ()) -> str:
    """The test row's cache key: test file + checker source + conftest.py + the checker's surface.

    A test row's mutants target page content, so a page change can flip a test
    result. The key must name all four inputs that determine the test's outcome.
    """
    test_src = (ROOT / test_path).read_text(encoding="utf-8")
    checker_src = (SCRIPTS / checker).read_text(encoding="utf-8")
    conftest_src = (SCRIPTS / "tests" / "conftest.py").read_text(encoding="utf-8")
    paths = [pp for e in key_surface(checker) for pp in expand(e)]
    l1_texts = tuple(pp.read_text(encoding="utf-8", errors="replace") for pp in paths)
    return digest_key(test_src + "\n" + checker_src + "\n" + conftest_src, l1_texts, args)


# The args every gate test row runs with. `row_key` carries them into the key, so the gate's row
# records land under a key this constant determines — which is why `prune_stale` has to enumerate
# the same keys rather than guess them.
TEST_ROW_ARGS = ("-q",)


def test_row_keys() -> list[str]:
    """The cache keys of every gate test row: one per `test_*.py` whose checker is in `CHECKER_L1`.

    A test row is a producer class the registry does not name. `row_key` keys it on the test file,
    the checker's source, `conftest.py` and the checker's L1, so its record lands under a key that
    no writer (`ARTIFACTS`) and no checker (`CHECKER_L1`) produces — and `prune_stale`, which
    removes every key directory outside the live set, took one mid-write and crashed the gate with
    a FileNotFoundError out of `write_atomic`'s cleanup, masking the prune that caused it.

    Measured 2026-12-06: 17 of the gate's 85 rows keyed outside the live set, and all 17 were test
    rows. The enumeration reads the test files off disk rather than `gate.ROWS`, because
    `gate.py` imports this module and the reverse import would close a cycle.
    """
    out = []
    for tp in sorted((SCRIPTS / "tests").glob("test_*.py")):
        # The checker name keeps its `.py`: `CHECKER_L1` is keyed by filename, and `row_key` derives
        # the same name from the spec's path component, `.py` and all. Stripping the suffix here
        # enumerated nothing and the enumeration looked like it worked.
        checker = "verify_" + tp.name[len("test_"):]
        if checker in CHECKER_L1:
            out.append(test_row_key(f"notes/scripts/tests/{tp.name}", checker, TEST_ROW_ARGS))
    return out


def row_key(spec: str) -> tuple[str, list[str]] | None:
    """The keyable gate row's (cache_key, surface), or None for a non-keyable row.

    A checker row keys on `key_surface(name)` — the declaration widened by the probe's observation —
    and a test row keys on the test file, the checker source, `conftest.py`, and that same surface.
    The gate and the TSV writer (`measure_gate_rows.py`) both use this, so the two producers agree on
    which rows are keyable and on the surface each carries.
    """
    a = spec.split()
    name = a[0]
    if name in CHECKER_L1:
        return checker_key(name), key_surface(name)
    if name == "run_tests.py" and len(a) >= 2:
        test_path = a[1]
        base = test_path.rsplit("/", 1)[-1]
        if base.startswith("test_") and base.endswith(".py"):
            checker = "verify_" + base[len("test_"):]
            if checker in CHECKER_L1:
                args = tuple(a[2:])
                surface = sorted({
                    test_path, f"notes/scripts/{checker}", "notes/scripts/tests/conftest.py",
                    *key_surface(checker)
                })
                return test_row_key(test_path, checker, args), surface
    return None


def artifact_of(path: Path) -> str:
    """The cache artifact name: the repo-relative path, so pages in sibling dirs never collide."""
    return str(path.relative_to(ROOT))


def promote(path: Path, key: str, text: str) -> None:
    """The approval: cache the bytes under the key, then write the same bytes onto the tracked path."""
    cache_text(key, artifact_of(path), text)
    write_atomic(path, text)


def cached_text(path: Path, key: str) -> str | None:
    """The cached bytes for a tracked path under this key, or None when the cache has no entry."""
    p = RECORDS_ROOT / key / artifact_of(path)
    return p.read_text(encoding="utf-8") if p.is_file() else None


def prune_stale() -> int:
    """Delete key dirs under RECORDS_ROOT that no current producer owns.

    The key is a function of HEAD tree digests, so every commit orphans the
    previous key dir. This derives the current key set from the registry
    (ARTIFACTS | NON_CACHED via key_for, deterministic) and removes any key
    dir not in the set. The store is untracked (.qwen/*), so the removal is
    safe. Returns the number of dirs removed.
    """
    if not RECORDS_ROOT.is_dir():
        return 0
    current = set()
    for w in sorted(set(ARTIFACTS) | NON_CACHED):
        with contextlib.suppress(Exception):
            current.add(key_for(w, ARGS.get(w, ())))
    # The gate lands each keyable checker's record under its own key (math-eij.4), and the gate is
    # the producer: a writer row that prunes must not rmtree a key the gate owns. The test rows are
    # the same class and were missing — see `test_row_keys`.
    for c in sorted(CHECKER_L1):
        with contextlib.suppress(Exception):
            current.add(checker_key(c))
    for k in test_row_keys():
        current.add(k)
    # The manuscript store is a fourth producer class the registry does not name. `manuscript_store()`
    # keys its own directory on `records.py`'s source and the tree digests, so neither a writer nor a
    # checker produces it and no test row keys it: measured 2026-12-10 the store's key was absent from
    # the 52-key live set, so a prune was free to rmtree a directory the store was reading from.
    #
    # This closes that gap and no other. It was written against a gate failure — `test_summaries.py`
    # raising FileNotFoundError out of `manuscript_store()`'s read — and that failure **persists with
    # an identical traceback and the same key after this line landed**, so the prune is not the
    # deleter that failure implicates, or not the only one. The real cause is still open. The key is
    # added unconditionally: putting a key in the live set is harmless when no directory carries it.
    current.add(store_key())
    removed = 0
    for d in sorted(RECORDS_ROOT.iterdir()):
        if d.is_dir() and d.name not in current:
            try:
                shutil.rmtree(d)
                removed += 1
            except OSError:
                # A concurrent row is removing the same key dir (the gate runs 12
                # rows in parallel, and several call prune_stale). The store is
                # untracked (.qwen/*), so a stale directory is harmless — the
                # next call removes it.
                pass
    return removed
