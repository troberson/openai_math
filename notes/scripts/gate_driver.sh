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
# it and from the probe record, and the swept pages are committed. The templates are hand-edited
# source — the builder that re-slotted them from `git show HEAD:<page>` was deleted 2026-11-01 — so
# a figure reaches a page only through the writer's slots. The sweep's ordering rule (math-amo,
# measured 2026-12-10): every keyed re-land must come after the last write to the bytes its key
# hashes. The probe's L1 is the tracked files under notes/ read from the working tree, so the
# row-times landing and each render's page writes move its key and it re-lands after each of them;
# a commit of notes/ paths moves no key — the five hashed trees are corpus paths and the L1 texts
# are working-tree bytes (measured 2026-12-12: the key identical across b6f6e4606's HEAD move) —
# so the swept-pages commit needs no re-land after it. An interrupted sweep leaves every artifact
# missing under the moved key (1044 index entries, 22 report pages) — that is the unfinished
# sequence, not corruption; the re-lands exist to land under the new key. The index re-land — whose
# key inherits measure_names's read surface, including every rendered page — is the sweep's last
# keyed write: a render after it moves the key and orphans all 1044 index entries. The census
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
step "re-land the check() probe (gate-rows.tsv moved the tree key)" python3 notes/scripts/measure_check_calls.py
step "render the pages from the fresh row times" python3 notes/scripts/render_reports.py
step "re-land the check() probe (the first render moved the tree key)" python3 notes/scripts/measure_check_calls.py
step "re-render the pages from the fresh count" python3 notes/scripts/render_reports.py
step "re-land the check() probe (the re-render moved the tree key)" python3 notes/scripts/measure_check_calls.py
# The commit stages what is dirty under notes/gen/ instead of naming paths (math-963): the six
# tracked symlinks can never go dirty as links — a link's blob is its target string — so the old
# pathspec committed the link blobs and left the byte targets dirty, and the named list went stale
# against the pages the render writes. The dirty-derived set lands the targets and cannot omit a
# page the render adds. A commit of notes/ paths moves no key (see the header), so nothing needs
# re-landing after it; it sits after the second render so a render whose figures moved is
# committed too — a green run finishes with a clean tree either way.
printf '%s\n' "Land the measured figures the gate run produced" "" \
  "The driver lands gate-rows.tsv from the report this run printed, the renders sweep the Cost" \
  "cells from it and from the probe record, and the commit stages whatever is dirty under" \
  "notes/gen/ — the byte targets behind the tracked symlinks, the row-times table, and every" \
  "other generated page — so the swept pages are the writer's bytes for this run, not the" \
  "previous run's." > "$R/msg_pages.txt"
if git status --porcelain -- notes/gen/ | grep -q .; then
  step "stage the swept pages" git add -- notes/gen/
  step "commit the swept pages" git commit -F "$R/msg_pages.txt"
fi
# Last keyed write of the sweep, and it must stay last (math-amo): build_index's key inherits
# measure_names's read surface, which includes every rendered page, so a render after this step
# moves the key and orphans all 1044 index entries. Nothing between here and the verifications
# writes tracked bytes, so the key this step lands under is the one verify_cache_promotion
# recomputes from the final tree.
step "re-land the index last (gate-rows.tsv and both renders moved its key)" python3 notes/scripts/build_index.py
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
