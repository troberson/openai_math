"""An imported module that reads at import time — the fixture the probe's attribution test needs.

Its read happens during import, before the target's own code runs, which is the shape that makes an
inherited surface indistinguishable from consumption in a record that carries no attribution.
"""
from __future__ import annotations

from catlib.paths import ROOT

IMPORT_TIME = (ROOT / "notes" / "README.md").read_text(encoding="utf-8", errors="replace")
