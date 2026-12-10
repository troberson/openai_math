"""The self-tests for `check_gate_budget.py`.

The pass asserts one figure — the wall — and reports the rest, and it is not a gate row, so nothing
else in the tree catches a figure it gets wrong. That is how it came to print "over 85 rows" against
an 86-row gate: `rows_of` keyed its result by the row spec, and `measure_check_calls.py` is a
deliberate duplicate row — the gate runs it twice, once before the render and once after — so the
dict dropped one entry and reported the distinct-spec count.

Four tests. The first is the regression, over a synthetic table so it is lag-free: a duplicate spec
survives the reader as two rows. The second is the join against the real table — the TSV's spec
multiset is a sub-multiset of `gate.py`'s `ROWS`, which holds across the driver's post-gate lag and
still catches a renamed or deleted row. The last two pin the docstring's claim that the wall is the
only asserted figure, including the no-record branch, which must fail rather than pass vacuously.

Run:
  python3 notes/scripts/run_tests.py notes/scripts/tests/test_gate_budget.py -q
"""


def _tsv(tmp_path, rows):
    """A gate row TSV: a header line, then one `spec <tab> cold <tab> seconds` line per row."""
    path = tmp_path / "gate-rows.tsv"
    body = "".join(f"{spec}\t1.0\t{secs}\n" for spec, secs in rows)
    path.write_text("spec\tcold\tseconds\n" + body, encoding="utf-8")
    return path


def test_rows_of_keeps_a_duplicate_spec(load, tmp_path):
    """A repeated spec is two rows. Keying by spec read the gate's 86 as 85."""
    gb = load("check_gate_budget")
    tsv = _tsv(tmp_path, [("measure_check_calls.py", 2.3), ("build_catalog.py", 1.0),
                          ("measure_check_calls.py", 2.3)])
    rows = gb.rows_of(tsv)
    assert len(rows) == 3, f"rows_of read 3 lines as {len(rows)} rows"
    assert [spec for spec, _ in rows] == ["measure_check_calls.py", "build_catalog.py",
                                          "measure_check_calls.py"]


def test_tsv_specs_are_gate_ROWS_specs(load):
    """Every row the TSV carries is a row gate.py lists, with the gate's own duplication.

    A sub-multiset check, not an equality, and the difference is deliberate: the driver lands the TSV
    post-gate, so during a gate run it is one run behind on whatever row that run added. An equality
    would fail exactly once per row addition and say nothing about the pass. The subset direction
    holds across that lag and still catches a row renamed or deleted while the TSV keeps carrying
    it, and comparing multiplicities keeps `measure_check_calls.py`'s deliberate duplicate visible.
    """
    from collections import Counter

    gb = load("check_gate_budget")
    gate = load("gate")
    assert gb.TSV.exists(), f"no gate row TSV at {gb.TSV}"
    listed = Counter(spec for spec, _needs, _writes in gate.ROWS)
    carried = Counter(spec for spec, _ in gb.rows_of(gb.TSV))
    extra = carried - listed
    assert not extra, f"the TSV carries rows gate.py does not list: {dict(extra)}"
    assert carried, "the TSV carried no rows at all"


def test_budget_asserts_the_wall(load, monkeypatch, tmp_path):
    """Non-zero when the wall reaches the budget, zero below it."""
    gb = load("check_gate_budget")
    monkeypatch.setattr(gb, "TSV", _tsv(tmp_path, [("build_catalog.py", 1.0)]))
    log = tmp_path / "gate_wall.txt"
    monkeypatch.setattr(gb, "LOG", log)
    for wall, want in ((gb.BUDGET - 0.01, 0), (gb.BUDGET, 1), (gb.BUDGET + 1.0, 1)):
        log.write_text(f"wall {wall:.2f} s\n", encoding="utf-8")
        got = gb.main()
        assert got == want, f"wall {wall:.2f} s returned {got}, expected {want}"


def test_missing_wall_record_fails(load, monkeypatch, tmp_path):
    """No driver record is a failure, not a vacuous pass."""
    gb = load("check_gate_budget")
    monkeypatch.setattr(gb, "LOG", tmp_path / "absent.txt")
    assert gb.main() == 1
