#!/usr/bin/env python3
"""The gate list as a dependency graph.

`gate.sh` ran two blocks: a 17-row serial chain and a 58-row `xargs -P 8` pool. The serial block
carried 8 report-only extractors that write nothing tracked, and the pool could not start until the
whole chain finished, so the pass measured 288.9 s serial against 172.5 s pooled — 461.4 s of driver
wall. Here every row declares the generated artifacts it writes and the ones it needs, and a row
starts as soon as every row that writes its needs has finished. Measured 2026-10-11 over the same 75
rows: the writer critical path is `build_catalog.py` 0.1 -> `extract_links.py` 21.5 ->
`build_index.py` 54.8 -> `render_reports.py` 147.1 = 223.5 s, plus the longest row that needs the
rendered pages (`verify_page_sync.py --both`, 122.5 s) = 346.0 s, and the driver wall measured
351.1 s against the shell list's 461.4 s.

Printing stays canonical: each row writes its own `.line` file, and the report prints the `.line`
files in list order after the last row finishes, so the report is the same text a serial run prints.
`GATE_POOL=1` runs the rows one at a time in list order — the serial baseline the pooled report is
diffed against. Measured 2026-10-11: the serial pass is 876.0 s wall over 872.6 s row time against the
pooled 351.1 s, and the two reports match in row order and row content once every wall-time token is
normalized, including the tokens a report carries inside its own first 200 bytes.

Pool size is set by measured RSS, not core count: nproc 32, 6.1 Gi available with the model server
loaded, the two heaviest rows peak at 415 MB, so 12 concurrent rows.

A pooled row must spawn no writer. `render_reports.py` runs its `build_index.py` and
`extract_links.py` children with `--check-only` and `RENDER_REPORTS_CHILD=1`, so the render row
writes pages and nothing else.

Invoke as: python3 notes/scripts/gate.py  (from anywhere; it cds to the repo root).
"""

import json
import os
import re
import subprocess
import time
from concurrent.futures import FIRST_COMPLETED, Future, ThreadPoolExecutor, wait

from catlib.atomic import RECORDS_ROOT, write_atomic
from catlib.promote import row_key
from catlib.records import store_dir

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
S = "notes/scripts"
R = ".qwen/tmp/reports"
N = int(os.environ.get("GATE_POOL", "12"))

# (spec, needs, writes). `needs` is the set of generated artifacts the row reads; `writes` is the
# set it produces. A row runs when every artifact in `needs` has been written by a finished row.
# The list order is the canonical print order: the report is printed in this order, not in
# completion order.
ROWS = [
    ("build_catalog.py", (), ("catalog",)),
    ("build_sources.py", (), ("sources",)),
    ("build_index.py", ("catalog", "sources", "links", "subfindings", "abstracts"), ("index",)),
    ("extract_links.py", ("catalog",), ("links",)),
    ("extract_subfindings.py", (), ("subfindings",)),
    ("extract_formalization_deps.py", (), ("deps",)),
    ("compare_abstracts.py --tsv", ("catalog",), ("abstracts",)),
    ("extract_named_results.py", ("catalog",), ()),
    ("extract_counterexample_crosscheck.py", ("catalog",), ()),
    ("extract_t0_chains.py", ("catalog",), ()),
    ("extract_verification_dirs.py", ("catalog",), ()),
    ("extract_verification_348.py", (), ()),
    ("extract_subfinding_pairs.py", ("catalog",), ()),
    ("extract_scope_notes.py", (), ()),
    ("extract_citations.py", (), ()),
    # The render reads the keyed check() record, so the probe has to land it before the render.
    # measure_check_calls is not in L1_HEAD, so its key hashes the working-tree notes/ tree; it must
    # run after the writers (which write notes/gen/tables/*.tsv and notes/gen/index/) so it lands the record
    # under the same post-writer key the render's cost_population resolves. The render writes
    # notes/scripts/README.md, which is inside that tree, so the probe runs a second time after the
    # render, before the census checker — a distinct tag, so a consumer needing the post-render key
    # is not satisfied by this pre-render row.
    ("measure_check_calls.py",
     ("catalog", "sources", "links", "subfindings", "abstracts", "deps", "index",
      "summaries", "quotes"),
     ("check_calls_pre",)),
    # The summary renderer is a root: it reads only the hand-maintained data files and the skeleton,
    # so it reads no artifact any other row writes. seed_quotes reads the rendered pages (to re-seed
    # the quote provenance record), so it needs `summaries`; render_reports reads both the pages and
    # the quotes, so it runs after the two. This is the chain that used to be a cycle
    # (seed -> pages -> quotes -> pages) broken by moving the quote span into the data file.
    ("build_summaries.py", (), ("summaries",)),
    # The proof renderer is a root: it reads only the hand-maintained data files, the skeleton and
    # the root README, so it reads no artifact any other row writes.
    ("build_proofs.py", (), ("proofs",)),
    ("render_reports.py",
     ("catalog", "sources", "links", "subfindings", "abstracts", "deps", "index",
      "check_calls_pre"), ("pages",)),
    ("seed_quotes.py", ("summaries",), ("quotes",)),
    ("triage_t0.py", ("catalog",), ()),
    ("measure_topics.py --check", ("pages",), ()),
    ("measure_index_sizes.py", ("index",), ()),
    ("check_index_links.py", ("index",), ()),
    ("run_tests.py notes/scripts/tests/test_index_links.py -q", ("index",), ()),
    ("measure_names.py", (), ()),
    ("measure_faithfulness.py", ("catalog",), ()),
    ("measure_templates.py", (), ("templates",)),
    # The slot dump runs `measure_templates.py` as a child, so it must start after the row that lands
    # the keyed record: two processes writing the same record key is the race that made this row fail.
    ("dump_template_slots.py", ("templates",), ()),
    ("measure_checker_needles.py", (), ()),
    ("measure_needles.py", (), ()),
    ("run_tests.py notes/scripts/tests/test_proof_density.py -q", ("pages",), ()),
    ("verify_summaries.py", ("pages", "summaries"), ()),
    ("run_tests.py notes/scripts/tests/test_summaries.py -q", ("pages", "summaries"), ()),
    ("verify_proofs.py", ("proofs",), ()),
    ("verify_abstracts.py", ("pages",), ()),
    ("run_tests.py notes/scripts/tests/test_abstracts.py -q", ("pages",), ()),
    ("verify_named_results.py", ("pages",), ()),
    ("run_tests.py notes/scripts/tests/test_named_results.py -q", ("pages",), ()),
    ("verify_named_conjectures.py", ("pages",), ()),
    ("run_tests.py notes/scripts/tests/test_named_conjectures.py -q", ("pages",), ()),
    ("verify_scope_exclusions.py", ("pages",), ()),
    ("run_tests.py notes/scripts/tests/test_scope_exclusions.py -q", ("pages",), ()),
    ("run_tests.py notes/scripts/tests/test_render_slot_guard.py -q", ("pages",), ()),
    ("verify_subfindings.py", ("pages",), ()),
    ("run_tests.py notes/scripts/tests/test_subfindings.py -q", ("pages",), ()),
    ("verify_subfinding_pairs.py", ("pages",), ()),
    ("run_tests.py notes/scripts/tests/test_subfinding_pairs.py -q", ("pages",), ()),
    ("run_tests.py notes/scripts/tests/test_quotes.py -q", ("pages", "quotes"), ()),
    ("verify_index_design.py", ("pages",), ()),
    ("run_tests.py notes/scripts/tests/test_index_design.py -q", ("pages",), ()),
    ("verify_sources.py", ("pages",), ()),
    ("run_tests.py notes/scripts/tests/test_sources.py -q", ("pages",), ()),
    ("verify_conditional.py", ("pages",), ()),
    ("run_tests.py notes/scripts/tests/test_conditional.py -q", ("pages",), ()),
    ("verify_counterexample_crosscheck.py", ("pages",), ()),
    ("run_tests.py notes/scripts/tests/test_counterexample_crosscheck.py -q", ("pages",), ()),
    ("verify_t0_chains.py", ("pages",), ()),
    ("run_tests.py notes/scripts/tests/test_t0_chains.py -q", ("pages",), ()),
    ("verify_verification_dirs.py", ("pages",), ()),
    ("run_tests.py notes/scripts/tests/test_verification_dirs.py -q", ("pages",), ()),
    ("verify_dependency_drift.py", ("pages",), ()),
    ("run_tests.py notes/scripts/tests/test_dependency_drift.py -q", ("pages",), ()),
    # The census checker is NOT a row: its Cost pass compares the page's Cost cells with the gate
    # row TSV, and the gate's own run lands a new TSV, so the page the checker reads is stale at
    # gate time by construction. The driver runs it after the render that sweeps the page to the
    # TSV this run produced. The probe stays a row: it lands the keyed check() record the
    # post-gate checker reads, and the render writes inside the tree the probe's key hashes.
    # The probe's key hashes the whole working-tree notes/ tree, so the consumers
    # (test_script_ownership, verify_page_sync) only find the record if no tracked writer moves the
    # tree between the probe's landing and their reads. `checker_reads` and `proofs` are named to
    # force the two writers not already forced transitively to finish first: measure_checker_reads
    # runs concurrently on `pages` alone and writes notes/development/probe/, and build_proofs is a
    # root writing notes/gen/proofs/. test_gate_probe_order.py pins the invariant.
    ("measure_check_calls.py",
     ("pages", "quotes", "checker_reads", "proofs"), ("check_calls",)),
    ("run_tests.py notes/scripts/tests/test_script_ownership.py -q", ("pages", "check_calls"), ()),
    ("verify_findings.py", ("pages",), ()),
    ("run_tests.py notes/scripts/tests/test_findings.py -q", ("pages",), ()),
    ("verify_citations.py", ("pages",), ()),
    ("run_tests.py notes/scripts/tests/test_citations.py -q", ("pages",), ()),
    ("verify_upstream_history.py", ("pages",), ()),
    ("run_tests.py notes/scripts/tests/test_upstream_history.py -q", ("pages",), ()),
    ("verify_fleet_design.py", ("pages",), ()),
    ("run_tests.py notes/scripts/tests/test_fleet_design.py -q", ("pages",), ()),
    ("verify_faithfulness.py", ("pages",), ()),
    ("run_tests.py notes/scripts/tests/test_faithfulness.py -q", ("pages",), ()),
    ("run_tests.py notes/scripts/tests/test_prune_stale.py -q", (), ()),
    # No needs: the probe attribution test runs the probe over a tracked fixture and builds the two
    # parsers' inputs as synthetic records under tmp_path, so it reads no generated artifact.
    ("run_tests.py notes/scripts/tests/test_open_probe.py -q", (), ()),
    # No needs: the budget pass reads the gate wall log and the gate row TSV, and the driver lands
    # both post-gate, so at gate time neither is this run's. The tests build their own tables under
    # tmp_path, and the one row that reads the tracked TSV compares it as a sub-multiset of ROWS,
    # which holds across that lag.
    ("run_tests.py notes/scripts/tests/test_gate_budget.py -q", (), ()),
    # No needs: the cache tests stub the row key, the record root and the subprocess under tmp_path,
    # so they read no generated artifact.
    ("run_tests.py notes/scripts/tests/test_gate_cache.py -q", (), ()),
    # No needs: the ordering witness reads gate.py's own ROWS list and the promote registry, both
    # sources, not generated artifacts.
    ("run_tests.py notes/scripts/tests/test_gate_probe_order.py -q", (), ()),
    # No needs: the exit-state witnesses spawn the CHILD script over tmp_path fixtures and price a
    # synthetic surface from source-level inputs; the dependency-scan witness stubs the keying and
    # the producer run. None of them reads a generated artifact.
    ("run_tests.py notes/scripts/tests/test_measure_checker_reads.py -q", (), ()),
    ("verify_page_sync.py --both", ("pages", "check_calls"), ()),
    # The checker compares the cache bytes with the disk bytes for every writer, so it must start
    # after every writer that lands a tracked artifact — `quotes` and `summaries` included. A row
    # that reads a cache entry a concurrent writer has not landed yet reports a missing entry.
    ("verify_cache_promotion.py",
     ("catalog", "sources", "links", "subfindings", "abstracts", "deps", "index", "pages",
      "quotes", "summaries", "proofs", "checker_reads"), ()),
    ("run_tests.py notes/scripts/tests/test_cache_promotion.py -q",
     ("catalog", "sources", "links", "subfindings", "abstracts", "deps", "index", "pages",
      "quotes", "summaries", "proofs", "checker_reads"), ()),
    ("verify_conjecture_standing.py", ("catalog",), ()),
    ("run_tests.py notes/scripts/tests/test_conjecture_standing.py -q", ("catalog",), ()),
    ("verify_tsv_quoting.py",
     ("catalog", "sources", "links", "subfindings", "abstracts", "deps", "index", "pages",
      "quotes", "summaries"), ()),
    ("run_tests.py notes/scripts/tests/test_tsv_quoting.py -q",
     ("catalog", "sources", "links", "subfindings", "abstracts", "deps", "index", "pages",
      "quotes", "summaries"), ()),
    ("check_summary_manuscripts.py", ("summaries",), ()),
    # The read-surface probe runs every other row in a fresh process, so it is the one row that is not
    # a measurement of the corpus but a measurement of the fleet. It writes one tracked record and that
    # record carries no wall time, so a re-run lands the same bytes and the tree stays clean -- the
    # reason it can be a row at all when measure_open_probe.py cannot. It needs the render because its
    # children read the pages.
    ("measure_checker_reads.py", ("pages",), ("checker_reads",)),
]


def tag_of(spec: str) -> str:
    """The report/line filename stem. `tr -c 'A-Za-z0-9' '_'` over the spec plus its newline, which
    is what appends the trailing underscore the shell version carries."""
    return re.sub(r"[^A-Za-z0-9]", "_", spec + "\n")


def run(spec: str) -> None:
    tag = tag_of(spec)
    a = spec.split()
    report = f"{R}/gate_{tag}.txt"
    rk = row_key(spec)
    wall = 0.0
    if rk is not None:
        key, _ = rk
        rec_path = RECORDS_ROOT / key / "row.json"
        if rec_path.is_file():
            rec = json.loads(rec_path.read_text(encoding="utf-8"))
            # A cached failure is not a result, it is a to-do. Replaying it reports a row that never
            # ran, so the fix underneath it is never observable: measured 2026-12-10, a stale exit 1
            # for test_summaries.py survived the commit that fixed the failure and was reported twice
            # as if the fix had not worked. The row's `.line` read `in 0.0s` — the hit path times the
            # write, not the row — while the report body it replayed carried the real run's time.
            # Only a pass is worth replaying; anything else falls through and runs.
            if rec["exit"] == 0:
                raw = rec["report"].encode("utf-8")
                rc = rec["exit"]
                wall = rec.get("wall", 0.0)
                with open(report, "wb") as f:
                    f.write(raw)
                head = raw[:200].decode("utf-8", "replace").replace("\n", " ").rstrip()
                t0 = time.time()
                w = int((time.time() - t0) * 10)
                with open(f"{R}/gate_{tag}.line", "w", encoding="utf-8") as f:
                    f.write(f"exit {rc} :: {spec} :: {head} in {w // 10}.{w % 10}s\n")
                return
    t0 = time.time()
    with open(report, "wb") as out:
        rc = subprocess.run(["python3", f"{S}/{a[0]}", *a[1:]], stdout=out,
                            stderr=subprocess.STDOUT, check=False).returncode
    wall = round(time.time() - t0, 1)
    w = int(wall * 10)
    with open(report, "rb") as f:
        raw = f.read()
    head = raw[:200].decode("utf-8", "replace").replace("\n", " ").rstrip()
    with open(f"{R}/gate_{tag}.line", "w", encoding="utf-8") as f:
        f.write(f"exit {rc} :: {spec} :: {head} in {w // 10}.{w % 10}s\n")
    # Only a pass is cached, so a red cannot outlive the fix for it. A failing run leaves the store
    # as it found it: no entry is written, and the read side above ignores any entry already there.
    if rk is not None and rc == 0:
        key, surface = rk
        payload = {"report": raw.decode("utf-8", "replace"), "exit": rc,
                   "surface": surface, "wall": wall}
        write_atomic(store_dir(key) / "row.json",
                     json.dumps(payload, ensure_ascii=False, indent=2) + "\n")


def main() -> int:
    os.chdir(ROOT)
    os.makedirs(R, exist_ok=True)
    todo = list(ROWS)
    done: set[str] = set()
    futures: dict[Future, tuple[str, tuple[str, ...], tuple[str, ...]]] = {}
    with ThreadPoolExecutor(max_workers=N) as ex:
        while todo or futures:
            ready = [r for r in todo if set(r[1]) <= done]
            for r in ready:
                todo.remove(r)
                futures[ex.submit(run, r[0])] = r
            if not futures:
                for r in todo:
                    print(f"DEADLOCK: {r[0]} needs {sorted(set(r[1]) - done)}")
                return 1
            finished, _ = wait(futures, return_when=FIRST_COMPLETED)
            for f in finished:
                spec, _, writes = futures.pop(f)
                f.result()
                done.update(writes)
    for spec, _, _ in ROWS:
        with open(f"{R}/gate_{tag_of(spec)}.line", encoding="utf-8") as line:
            print(line.read(), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
