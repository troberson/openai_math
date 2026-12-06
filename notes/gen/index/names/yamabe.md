# Name: yamabe

3 families · subject name · 1 carried by a title or a declaration · 3 by prose · 1 by bibliography author

A name page exists because a **title** layer (a family title in `overview.tex`, a manuscript directory name, the optional title of a statement environment) or a `main_results` **declaration** name carries this name. Those hits make it a subject. The prose and bibliography columns are listed as citation evidence: a body paragraph that mentions a name says the manuscript cites it, not that the result is about it. A name that never reaches a title layer has no page — it is a row in [`../names.tsv`](../../tables/names.tsv) with `role = citation`.

Prose counts: 62 capitalized occurrences, 51 of them mid-sentence, 6 lowercase. The mid-sentence count is what separates a surname from an English word; the rule and its measurements live in [`notes/reports/names.md`](../../reports/names.md).

## Provenance by source

| Source | Layer | Families | What a hit means here |
|---|---|---|---|
| `F` — Family title | title | 0 | The release named the family after it — the strongest subject evidence there is. |
| `M` — Manuscript title | title | 1 | A manuscript directory is named after it, so a manuscript takes it as its subject. |
| `E` — Theorem title | title | 0 | A statement environment carries it in its optional title, so a theorem is named for it. |
| `D` — Declaration | declaration | 0 | A `main_results` declaration name contains it, so a formalized statement is named for it. |
| `b` — Body prose | body | 3 | A capitalized occurrence in manuscript prose — a citation, not a statement of subject. |
| `B` — Bib author | body | 1 | An author surname in a shipped `.bib` — a citation, not a statement of subject. |

## Families

| Family | Title | F | M | E | D | b | B |
|---|---|---|---|---|---|---|---|
| [304](../topology/304-hilbert-smith-conjecture-in-every-dimension.md) | The Hilbert--Smith conjecture in every dimension | — | — | — | — | yes | yes |
| [335](../differential-geometry/335-gromovs-integral-scalar-curvature-inequality.md) | Gromov's integral scalar-curvature inequality | — | — | — | — | yes | — |
| [381](../topology/381-exotic-four-spheres-and-the-smooth-poincare-conjecture.md) | Exotic four-spheres and the smooth Poincaré conjecture | — | yes | — | — | yes | — |

## Manuscripts

| Dir | Family | Where the name appears | PDF |
|---|---|---|---|
| [`An-integral-scalar-curvature-bound-for-real-simplicial-volume-October-5-2026`](../../../../preprints/An-integral-scalar-curvature-bound-for-real-simplicial-volume-October-5-2026/) | [335](../differential-geometry/335-gromovs-integral-scalar-curvature-inequality.md) | prose | [v126-proof.pdf](../../../../preprints/An-integral-scalar-curvature-bound-for-real-simplicial-volume-October-5-2026/v126-proof.pdf) |
| [`Exotic-four-spheres-detected-by-Khovanov-homology-December-4-2026`](../../../../preprints/Exotic-four-spheres-detected-by-Khovanov-homology-December-4-2026/) | [381](../topology/381-exotic-four-spheres-and-the-smooth-poincare-conjecture.md) | prose | [paper.pdf](../../../../preprints/Exotic-four-spheres-detected-by-Khovanov-homology-December-4-2026/paper.pdf) |
| [`Polynomial-monopole-degrees-and-infinitely-many-exotic-four-spheres-December-4-2026`](../../../../preprints/Polynomial-monopole-degrees-and-infinitely-many-exotic-four-spheres-December-4-2026/) | [381](../topology/381-exotic-four-spheres-and-the-smooth-poincare-conjecture.md) | prose | [paper.pdf](../../../../preprints/Polynomial-monopole-degrees-and-infinitely-many-exotic-four-spheres-December-4-2026/paper.pdf) |
| [`The-Hilbert-Smith-conjecture-in-every-finite-dimension-September-23-2026`](../../../../preprints/The-Hilbert-Smith-conjecture-in-every-finite-dimension-September-23-2026/) | [304](../topology/304-hilbert-smith-conjecture-in-every-dimension.md) | prose | [paper.pdf](../../../../preprints/The-Hilbert-Smith-conjecture-in-every-finite-dimension-September-23-2026/paper.pdf) |
| [`The-connected-sum-monoid-of-smooth-homotopy-four-spheres-December-4-2026`](../../../../preprints/The-connected-sum-monoid-of-smooth-homotopy-four-spheres-December-4-2026/) | [381](../topology/381-exotic-four-spheres-and-the-smooth-poincare-conjecture.md) | prose | [paper.pdf](../../../../preprints/The-connected-sum-monoid-of-smooth-homotopy-four-spheres-December-4-2026/paper.pdf) |
| [`The-exact-Yamabe-invariant-of-an-exotic-four-sphere-December-4-2026`](../../../../preprints/The-exact-Yamabe-invariant-of-an-exotic-four-sphere-December-4-2026/) | [381](../topology/381-exotic-four-spheres-and-the-smooth-poincare-conjecture.md) | prose + title | [paper.pdf](../../../../preprints/The-exact-Yamabe-invariant-of-an-exotic-four-sphere-December-4-2026/paper.pdf) |

`title` means the name is in the manuscript directory name; `prose` means it appears capitalized in that manuscript's body text with its bibliography stripped. A `prose`-only row is a citation.

## Lean declarations

No `main_results` declaration name contains this name.

## Theorem-environment titles

No statement environment carries this name in its optional title.

## Spelling variants

One surface form in prose: `Yamabe`. The normalized key is `yamabe`.

