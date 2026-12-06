# Name: levine

3 families · subject name · 1 carried by a title or a declaration · 3 by prose · 2 by bibliography author

A name page exists because a **title** layer (a family title in `overview.tex`, a manuscript directory name, the optional title of a statement environment) or a `main_results` **declaration** name carries this name. Those hits make it a subject. The prose and bibliography columns are listed as citation evidence: a body paragraph that mentions a name says the manuscript cites it, not that the result is about it. A name that never reaches a title layer has no page — it is a row in [`../names.tsv`](../../tables/names.tsv) with `role = citation`.

Prose counts: 13 capitalized occurrences, 7 of them mid-sentence, 0 lowercase. The mid-sentence count is what separates a surname from an English word; the rule and its measurements live in [`notes/reports/names.md`](../../reports/names.md).

## Provenance by source

| Source | Layer | Families | What a hit means here |
|---|---|---|---|
| `F` — Family title | title | 0 | The release named the family after it — the strongest subject evidence there is. |
| `M` — Manuscript title | title | 0 | A manuscript directory is named after it, so a manuscript takes it as its subject. |
| `E` — Theorem title | title | 1 | A statement environment carries it in its optional title, so a theorem is named for it. |
| `D` — Declaration | declaration | 0 | A `main_results` declaration name contains it, so a formalized statement is named for it. |
| `b` — Body prose | body | 3 | A capitalized occurrence in manuscript prose — a citation, not a statement of subject. |
| `B` — Bib author | body | 2 | An author surname in a shipped `.bib` — a citation, not a statement of subject. |

## Families

| Family | Title | F | M | E | D | b | B |
|---|---|---|---|---|---|---|---|
| [059](../algebraic-and-complex-geometry/059-counterexamples-to-zariskis-multiplicity-conjecture.md) | Counterexamples to Zariski's multiplicity conjecture | — | — | yes | — | yes | yes |
| [209](../algebra/209-integral-counterexamples-to-gerstens-conjecture.md) | Integral counterexamples to Gersten’s conjecture | — | — | — | — | yes | yes |
| [381](../topology/381-exotic-four-spheres-and-the-smooth-poincare-conjecture.md) | Exotic four-spheres and the smooth Poincaré conjecture | — | — | — | — | yes | — |

## Manuscripts

| Dir | Family | Where the name appears | PDF |
|---|---|---|---|
| [`Ambiently-homeomorphic-isolated-hypersurfaces-of-multiplicities-two-and-three-September-24-2026`](../../../../preprints/Ambiently-homeomorphic-isolated-hypersurfaces-of-multiplicities-two-and-three-September-24-2026/) | [059](../algebraic-and-complex-geometry/059-counterexamples-to-zariskis-multiplicity-conjecture.md) | prose | [paper.pdf](../../../../preprints/Ambiently-homeomorphic-isolated-hypersurfaces-of-multiplicities-two-and-three-September-24-2026/paper.pdf) |
| [`An-Integral-Degree-Three-Gersten-Counterexample-September-26-2026`](../../../../preprints/An-Integral-Degree-Three-Gersten-Counterexample-September-26-2026/) | [209](../algebra/209-integral-counterexamples-to-gerstens-conjecture.md) | prose | [paper.pdf](../../../../preprints/An-Integral-Degree-Three-Gersten-Counterexample-September-26-2026/paper.pdf) |
| [`Gluing-sweep-operators-and-skein-width-in-dimension-four-December-4-2026`](../../../../preprints/Gluing-sweep-operators-and-skein-width-in-dimension-four-December-4-2026/) | [381](../topology/381-exotic-four-spheres-and-the-smooth-poincare-conjecture.md) | prose | [paper.pdf](../../../../preprints/Gluing-sweep-operators-and-skein-width-in-dimension-four-December-4-2026/paper.pdf) |

`title` means the name is in the manuscript directory name; `prose` means it appears capitalized in that manuscript's body text with its bibliography stripped. A `prose`-only row is a citation.

## Lean declarations

No `main_results` declaration name contains this name.

## Theorem-environment titles

Up to 8 of the statement-environment titles that carry the name, verbatim with accents folded.

| Family | Environment title |
|---|---|
| [059](../algebraic-and-complex-geometry/059-counterexamples-to-zariskis-multiplicity-conjecture.md) | Smale and Levine |

## Spelling variants

Every form below normalizes to the key `levine`: accents folded, dash variants unified, possessives stripped, case lowered. `Levine` · `Levine's`

