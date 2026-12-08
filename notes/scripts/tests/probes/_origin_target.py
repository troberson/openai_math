"""A two-reader target for the probe's attribution test: one read of its own, one inherited.

Run through `measure_open_probe.py`, its own read must be marked `*` and attributed to this file,
and `_origin_lib`'s import-time read must be attributed to that module and left unmarked.

`_origin_lib` is imported by bare name and the probe puts this directory on `sys.path`, so neither
pylint nor ruff resolves it statically; the import *is* the read under test, so its unusedness is the
fixture working.
"""
# pylint: disable=import-error,unused-import
from __future__ import annotations

import _origin_lib  # noqa: F401  the import is the read under test
from catlib.paths import ROOT

OWN = (ROOT / "notes" / "development" / "templates.md").read_text(encoding="utf-8",
                                                                  errors="replace")

if __name__ == "__main__":
    print(f"target read {len(OWN)} chars")
