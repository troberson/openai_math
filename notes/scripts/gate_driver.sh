#!/bin/bash
# Gate driver: run the full gate list once, snapshot every generated artifact by md5, snapshot git
# status, and print the promote-and-verify assertion the gate's own row carries. The twice-run this
# replaces proved determinism by repetition; a writer's bytes are now a pure function of a
# digest-keyed input, landed under the key and then written onto the tracked path, so the assertion
# — cached bytes == promoted bytes for every tracked artifact — is the test, and it cannot produce
# two byte strings. The key is computed from the current `git rev-parse HEAD:<path>` tree digests, so
# a key that no longer matches HEAD makes its records missing and the assertion fails. The md5 and git
# snapshots stay raw. Writes only under .qwen/tmp/reports/.
#
# The post-gate section is what makes the Cost figures on the census page come from this run: the
# driver lands gate-rows.tsv from the report this run printed, the renders sweep the Cost cells from
# it and from the probe record, and the swept pages and the checker-read records are committed. The
# templates are hand-edited source — the builder that re-slotted them from `git show HEAD:<page>` was
# deleted 2026-11-01 — so
# a figure reaches a page only through the writer's slots. The sweep's ordering rule (math-amo,
# measured 2026-12-10): every keyed re-land must come after the last write to the bytes its key
# hashes. The probe's L1 is the tracked files under notes/ read from the working tree, so the
# row-times landing and each render's page writes move its key and it re-lands after each of them;
# a commit of notes/ paths moves no key — the five hashed trees are corpus paths and the L1 texts
# are working-tree bytes (measured 2026-12-12: the key identical across b6f6e4606's HEAD move) —
# so the swept-pages commit needs no re-land after it. An interrupted sweep leaves every artifact
# missing under the moved key (1044 index entries, 22 report pages) — that is the unfinished
# sequence, not corruption; the re-lands exist to land under the new key. The first re-land runs
# inside a sweep window and is the one step_soft tolerates (math-ez4): the row-times landing moves
# the all-TSV byte total the pages carry, so a probe run before the first render sees page-comparison
# tests fail before their check() call — a partial count, a baseline disagreement, a non-zero exit.
# The re-lands after the renders are strict: their pages are fresh, so a disagreement there is a
# real fault, and the commit sits behind them. The index re-land — whose key hashes only
# build_index's own ten-entry read surface (narrowed 2026-12-12, math-2yu: the inherited
# measure_names surface was 45 more entries and 98.2% of the recorded reads) — is the sweep's last
# keyed write by ordering, not by orphaning: nothing the sweep writes falls inside that surface, but
# the gate's writer lines regenerate its ledger inputs earlier in the run, so the re-land lands the
# index under the key the final tree recomputes. The census
# checker is not a gate row: it compares the page against the TSV this run produced, and the gate
# truncates its report at run start, so the row cannot read its own run.
# Launch it detached, one driver at a time, and stop it by process group, never by PID:
#   setsid nohup bash notes/scripts/gate_driver.sh > .qwen/tmp/reports/driver_out.txt 2>&1 < /dev/null &
#   kill -TERM -- -<PGID>
cd "$(dirname "$0")/../.." || exit 1
R=.qwen/tmp/reports
G=notes/scripts/gate.py
snap() {
  { md5sum notes/gen/tables/catalog.tsv notes/gen/tables/sources.tsv notes/gen/tables/links.tsv notes/gen/tables/subfindings.tsv \
      notes/gen/tables/abstracts.tsv notes/gen/tables/formalization-deps.tsv;
    find notes/gen/index -type f -print0 | xargs -0 md5sum | sort; } | sort -k2
}
step() {
  local label="$1"
  shift
  echo "== $label"
  "$@"
  local rc=$?
  if [ $rc -ne 0 ]; then
    echo "STEP FAILED: $label (exit $rc)"
    exit $rc
  fi
}
# The tolerant variant, for the one step whose failure is an expected sweep-window state (math-ez4):
# it prints the degradation and continues. Every other step is strict.
step_soft() {
  local label="$1"
  shift
  echo "== $label"
  "$@"
  local rc=$?
  if [ $rc -ne 0 ]; then
    echo "STEP DEGRADED (exit $rc): $label — expected at the one re-land inside the sweep window;"
    echo "  the record still lands and the strict re-lands below must exit 0 before the commit"
  fi
}
start=$(date -u +%s.%N)
python3 "$G" > "$R/gate_run1.txt" 2>&1
gate_rc=$?
end=$(date -u +%s.%N)
wall=$(python3 -c "print('%.2f' % ($end - $start))")
if [ $gate_rc -ne 0 ]; then
  echo "gate.py exited $gate_rc — report tail:"
  tail -5 "$R/gate_run1.txt"
  echo "GATE CRASHED — stopping before the post-gate sweep"
  exit $gate_rc
fi
echo "wall $wall s"
echo "wall $wall s" > "$R/gate_wall.txt"
snap > "$R/gate_md5_run1.txt"
git status --porcelain > "$R/gate_git_run1.txt"
grep -v '^exit 0' "$R/gate_run1.txt" > "$R/gate_failures.txt"
grep 'verify_cache_promotion.py ::' "$R/gate_run1.txt" > "$R/gate_assert.txt"
git diff --stat HEAD > "$R/gate_head_diff.txt"
echo "rows $(wc -l < "$R/gate_run1.txt")  failures $(wc -l < "$R/gate_failures.txt")"
cat "$R/gate_assert.txt"
if [ -s "$R/gate_failures.txt" ]; then
  echo "GATE FAILURES — stopping before the post-gate sweep"
  exit 1
fi
step "land the row times this run printed" python3 notes/scripts/measure_gate_rows.py
# The first re-land is the one step inside the sweep window and the one step_soft tolerates
# (math-ez4): landing the row times moves the all-TSV byte total the index-design and fleet pages
# carry, so until the first render sweeps them a probe run here sees page-comparison tests fail —
# and a test that fails before its check() call leaves that checker's count partial, which is a
# baseline disagreement and a non-zero exit. The record still lands: the render after it needs a
# record under the moved key. The degraded figure the render writes is healed by the re-land after
# it, and the commit sits behind strict re-lands, so a degraded count never reaches a commit.
step_soft "re-land the check() probe (gate-rows.tsv moved the tree key)" python3 notes/scripts/measure_check_calls.py
step "render the pages from the fresh row times" python3 notes/scripts/render_reports.py
step "re-land the check() probe (the first render moved the tree key)" python3 notes/scripts/measure_check_calls.py
step "re-render the pages from the fresh count" python3 notes/scripts/render_reports.py
step "re-land the check() probe (the re-render moved the tree key)" python3 notes/scripts/measure_check_calls.py
# The commit stages what is dirty under notes/gen/ instead of naming paths (math-963): the six
# tracked symlinks can never go dirty as links — a link's blob is its target string — so the old
# pathspec committed the link blobs and left the byte targets dirty, and the named list went stale
# against the pages the render writes. The dirty-derived set lands the targets and cannot omit a
# page the render adds. The pathspec also names the gated writer outputs that land outside
# notes/gen/ — today exactly the checker-read records, the measure_checker_reads row's two
# fixed-name files, and of the writers the gate runs it is the only one (the other out-of-tree
# writers are not gate rows). The rule for the next one: a gated writer landing tracked bytes
# outside notes/gen/ is added here by explicit file, never by directory — the probe tree also holds
# the dated records of non-gated probe runs, and a directory spec would sweep a manual run's dirty
# record into the gate's commit (math-dlt). A commit of notes/ paths moves no key (see the header),
# so nothing needs re-landing after it; it sits after the second render so a render whose figures
# moved is committed too — a green run finishes with a clean tree whenever every gated writer's
# tracked output is inside this pathspec.
CHECKER_READ_RECORDS="notes/development/probe/checker_reads.json notes/development/probe/checker_reads.txt"
printf '%s\n' "Land the measured figures the gate run produced" "" \
  "The driver lands gate-rows.tsv from the report this run printed, the renders sweep the Cost" \
  "cells from it and from the probe record, and the commit stages whatever is dirty under" \
  "notes/gen/ — the byte targets behind the tracked symlinks, the row-times table, and every" \
  "other generated page — plus the checker-read records, the one gated writer output that" \
  "lands outside notes/gen/, so the measured figures are the writer's bytes for this run, not" \
  "the previous run's." > "$R/msg_pages.txt"
if git status --porcelain -- notes/gen/ $CHECKER_READ_RECORDS | grep -q .; then
  step "stage the swept pages and the checker-read records" git add -- notes/gen/ $CHECKER_READ_RECORDS
  step "commit the swept pages and the checker-read records" git commit -F "$R/msg_pages.txt"
fi
# Last keyed write of the sweep, and it stays last (math-amo's ordering, math-2yu's narrowing):
# build_index's key hashes its own ten-entry read surface — the two ledger TSVs, the topics
# vocabulary, the five page skeletons, the summaries tree, the root README.md — and none of the
# sweep's writes fall inside it, so a render after this step no longer orphans the index entries.
# The re-land stays here because the gate's writer lines regenerate the ledger inputs earlier in the
# run: this lands the index under the key verify_cache_promotion recomputes from the final tree.
step "re-land the index last (its ledger inputs were regenerated earlier in the run)" python3 notes/scripts/build_index.py
step "verify script ownership (post-render, so the page is swept)" python3 notes/scripts/verify_script_ownership.py
step "verify cache promotion (expect problems 0)" python3 notes/scripts/verify_cache_promotion.py
step "assert the gate ran inside the budget" python3 notes/scripts/check_gate_budget.py
if git status --porcelain .beads/issues.jsonl | grep -q .; then
  printf '%s\n' "Record the gate run in the tracked beads store" "" \
    "The pre-commit hook re-exports the store; a pathspec commit excludes the staged file, so the" \
    "store is committed on its own path to leave the tree clean." > "$R/msg_beads.txt"
  step "commit the beads store" git commit -F "$R/msg_beads.txt" .beads/issues.jsonl
fi
git status --porcelain > "$R/gate_git_after.txt"
echo "clean tree $([ -z "$(cat "$R/gate_git_after.txt")" ] && echo True || echo False)"
cat "$R/gate_git_after.txt"
echo GATE_DONE
