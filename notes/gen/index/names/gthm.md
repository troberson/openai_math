# Name: gthm

1 families · subject name · 1 carried by a title or a declaration · 1 by prose · 0 by bibliography author

A name page exists because a **title** layer (a family title in `overview.tex`, a manuscript directory name, the optional title of a statement environment) or a `main_results` **declaration** name carries this name. Those hits make it a subject. The prose and bibliography columns are listed as citation evidence: a body paragraph that mentions a name says the manuscript cites it, not that the result is about it. A name that never reaches a title layer has no page — it is a row in [`../names.tsv`](../../tables/names.tsv) with `role = citation`.

Prose counts: 26 capitalized occurrences, 26 of them mid-sentence, 0 lowercase. The mid-sentence count is what separates a surname from an English word; the rule and its measurements live in [`notes/reports/names.md`](../../reports/names.md).

## Provenance by source

| Source | Layer | Families | What a hit means here |
|---|---|---|---|
| `F` — Family title | title | 0 | The release named the family after it — the strongest subject evidence there is. |
| `M` — Manuscript title | title | 0 | A manuscript directory is named after it, so a manuscript takes it as its subject. |
| `E` — Theorem title | title | 1 | A statement environment carries it in its optional title, so a theorem is named for it. |
| `D` — Declaration | declaration | 0 | A `main_results` declaration name contains it, so a formalized statement is named for it. |
| `b` — Body prose | body | 1 | A capitalized occurrence in manuscript prose — a citation, not a statement of subject. |
| `B` — Bib author | body | 0 | An author surname in a shipped `.bib` — a citation, not a statement of subject. |

## Families

| Family | Title | F | M | E | D | b | B |
|---|---|---|---|---|---|---|---|
| [379](../theoretical-computer-science/379-euclidean-tensor-geometry-and-its-applications-to-complexity-and-combinatorics.md) | Euclidean tensor geometry and its applications to complexity and combinatorics | — | — | yes | — | yes | — |

## Manuscripts

| Dir | Family | Where the name appears | PDF |
|---|---|---|---|
| [`An-exponential-bound-for-sunflowers-November-24-2026`](../../../../preprints/An-exponential-bound-for-sunflowers-November-24-2026/) | [379](../theoretical-computer-science/379-euclidean-tensor-geometry-and-its-applications-to-complexity-and-combinatorics.md) | prose | [paper.pdf](../../../../preprints/An-exponential-bound-for-sunflowers-November-24-2026/paper.pdf) |
| [`Circuit-lower-bounds-for-Hamiltonian-cycle-and-the-permanent-November-24-2026`](../../../../preprints/Circuit-lower-bounds-for-Hamiltonian-cycle-and-the-permanent-November-24-2026/) | [379](../theoretical-computer-science/379-euclidean-tensor-geometry-and-its-applications-to-complexity-and-combinatorics.md) | prose | [paper.pdf](../../../../preprints/Circuit-lower-bounds-for-Hamiltonian-cycle-and-the-permanent-November-24-2026/paper.pdf) |
| [`Paths-trees-and-grids-separate-Valiants-hierarchy-November-24-2026`](../../../../preprints/Paths-trees-and-grids-separate-Valiants-hierarchy-November-24-2026/) | [379](../theoretical-computer-science/379-euclidean-tensor-geometry-and-its-applications-to-complexity-and-combinatorics.md) | prose | [paper.pdf](../../../../preprints/Paths-trees-and-grids-separate-Valiants-hierarchy-November-24-2026/paper.pdf) |
| [`The-logarithmic-exponent-of-finite-Fourier-transforms-November-24-2026`](../../../../preprints/The-logarithmic-exponent-of-finite-Fourier-transforms-November-24-2026/) | [379](../theoretical-computer-science/379-euclidean-tensor-geometry-and-its-applications-to-complexity-and-combinatorics.md) | prose | [paper.pdf](../../../../preprints/The-logarithmic-exponent-of-finite-Fourier-transforms-November-24-2026/paper.pdf) |
| [`The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026`](../../../../preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/) | [379](../theoretical-computer-science/379-euclidean-tensor-geometry-and-its-applications-to-complexity-and-combinatorics.md) | prose | [paper.pdf](../../../../preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/paper.pdf) |
| [`The-matrix-multiplication-exponent-is-nine-fourths-November-24-2026`](../../../../preprints/The-matrix-multiplication-exponent-is-nine-fourths-November-24-2026/) | [379](../theoretical-computer-science/379-euclidean-tensor-geometry-and-its-applications-to-complexity-and-combinatorics.md) | prose | [paper.pdf](../../../../preprints/The-matrix-multiplication-exponent-is-nine-fourths-November-24-2026/paper.pdf) |

`title` means the name is in the manuscript directory name; `prose` means it appears capitalized in that manuscript's body text with its bibliography stripped. A `prose`-only row is a citation.

## Lean declarations

No `main_results` declaration name contains this name.

## Theorem-environment titles

Up to 8 of the statement-environment titles that carry the name, verbatim with accents folded.

| Family | Environment title |
|---|---|
| [379](../theoretical-computer-science/379-euclidean-tensor-geometry-and-its-applications-to-complexity-and-combinatorics.md) | Euclidean prices \cite[Theorem~\extGthm:main and Section~\extGsec:spectra |

## Spelling variants

One surface form in prose: `Gthm`. The normalized key is `gthm`.

