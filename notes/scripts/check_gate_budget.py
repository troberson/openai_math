#!/usr/bin/env python3
"""Assert the gate ran inside the budget, from the driver's own record.

The wall is the only asserted figure. The row times are diagnostic: the pass prints the sum and the
three heaviest rows and compares none of them, because it has no baseline to compare against —
`measure_gate_rows.py` overwrites the previous run's TSV before this pass runs. A rapid increase is
therefore something a reader of the driver log sees, not something this pass catches. A
run-dependent figure cannot live in a template keyed to HEAD, so the page carries the claim and
this pass carries the number.

The driver brackets the gate with two UTC date reads, prints "wall N.N s", and lands the same line
in .qwen/tmp/reports/gate_wall.txt, which this pass reads. The row times are in the gate row TSV the
driver lands post-gate. The wall is not the row-time sum: a pooled run overlaps rows. Measured
2026-10-16: wall 261.86 s against a 654.8 s row-time sum over 82 rows.

The budget is the wall and nothing else: the pass exits non-zero only when the wall reaches it, and
every other line it prints is reporting. The 300.0 budget was set 2026-10-16 against the 261.86 s
wall of that measurement (+14.6% headroom); recalibrated 2026-12-10 to 350.0 (+15.5% over the
303.05 s wall of the 88-row run) after the 2026-11-24 and 2026-12-04 corpus merges — families
372→376, the Lean tree 122,458→191,168 files — moved the wall over the old budget; recalibrated
2026-12-11 to 390.0 (+15.75% over the 336.93 s wall of the same 88 rows), which load variance had
grown +11.2% in a single day and left the 350.0 budget 13 s of headroom. The two page literals that
carry the figure (the census row's `wall < 390 s` and the command block's `the 390 s budget`) are
hand-swept with it; no checker needle witnesses either.
"""
import re
import sys
from pathlib import Path

BUDGET = 390.0
ROOT = Path(__file__).resolve().parent.parent.parent
LOG = ROOT / ".qwen/tmp/reports/gate_wall.txt"
TSV = ROOT / "notes/gen/tables/gate-rows.tsv"


def wall_of(log: Path) -> float | None:
    if not log.exists():
        return None
    m = re.search(r"wall (\d+\.\d+) s", log.read_text(encoding="utf-8"))
    return float(m.group(1)) if m else None


def rows_of(tsv: Path) -> list[tuple[str, float]]:
    """(spec, seconds) per data line, duplicates kept.

    Keying by spec would silently drop a row. `measure_check_calls.py` is a deliberate duplicate —
    the gate runs it twice, once before the render and once after — so the table carries more rows
    than it has distinct specs, and a dict reported the distinct count against a gate that ran
    every one of them.
    """
    out: list[tuple[str, float]] = []
    for line in tsv.read_text(encoding="utf-8").splitlines()[1:]:
        spec, _cold, seconds = line.split("\t")[:3]
        out.append((spec, float(seconds)))
    return out


def main() -> int:
    w = wall_of(LOG)
    if w is None:
        print(f"wall: no driver record at {LOG}")
        return 1
    print(f"wall {w:.2f} s  budget {BUDGET:.0f} s  inside {w < BUDGET}")
    rows = rows_of(TSV)
    total = sum(seconds for _spec, seconds in rows)
    print(f"row-time sum {total:.1f} s over {len(rows)} rows")
    slow = sorted(((seconds, spec) for spec, seconds in rows), reverse=True)[:3]
    for seconds, spec in slow:
        print(f"  heaviest: {seconds:6.1f} s  {spec}")
    return 0 if w < BUDGET else 1


if __name__ == "__main__":
    sys.exit(main())
