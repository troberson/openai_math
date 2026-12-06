# Name: ren

10 families · subject name · 1 carried by a title or a declaration · 10 by prose · 7 by bibliography author

A name page exists because a **title** layer (a family title in `overview.tex`, a manuscript directory name, the optional title of a statement environment) or a `main_results` **declaration** name carries this name. Those hits make it a subject. The prose and bibliography columns are listed as citation evidence: a body paragraph that mentions a name says the manuscript cites it, not that the result is about it. A name that never reaches a title layer has no page — it is a row in [`../names.tsv`](../../tables/names.tsv) with `role = citation`.

Prose counts: 31 capitalized occurrences, 19 of them mid-sentence, 9 lowercase. The mid-sentence count is what separates a surname from an English word; the rule and its measurements live in [`notes/reports/names.md`](../../reports/names.md).

## Provenance by source

| Source | Layer | Families | What a hit means here |
|---|---|---|---|
| `F` — Family title | title | 0 | The release named the family after it — the strongest subject evidence there is. |
| `M` — Manuscript title | title | 0 | A manuscript directory is named after it, so a manuscript takes it as its subject. |
| `E` — Theorem title | title | 1 | A statement environment carries it in its optional title, so a theorem is named for it. |
| `D` — Declaration | declaration | 0 | A `main_results` declaration name contains it, so a formalized statement is named for it. |
| `b` — Body prose | body | 10 | A capitalized occurrence in manuscript prose — a citation, not a statement of subject. |
| `B` — Bib author | body | 7 | An author surname in a shipped `.bib` — a citation, not a statement of subject. |

## Families

| Family | Title | F | M | E | D | b | B |
|---|---|---|---|---|---|---|---|
| [073](../real-and-complex-analysis/073-falconer-distance-conjecture.md) | The Falconer distance conjecture | — | — | — | — | yes | yes |
| [074](../real-and-complex-analysis/074-kakeya-in-three-and-four-dimensions.md) | Kakeya in three and four dimensions | — | — | — | — | yes | yes |
| [077](../real-and-complex-analysis/077-fourier-restriction-for-positively-curved-surfaces.md) | Fourier restriction for positively curved surfaces | — | — | — | — | yes | yes |
| [078](../real-and-complex-analysis/078-three-dimensional-bochner-riesz-conjecture.md) | The three-dimensional Bochner--Riesz conjecture | — | — | yes | — | yes | yes |
| [079](../real-and-complex-analysis/079-local-smoothing-for-the-euclidean-wave-equation.md) | Local smoothing for the Euclidean wave equation | — | — | — | — | yes | yes |
| [094](../convex-and-metric-geometry/094-subpolynomial-dimension-reduction-in-l-p.md) | Subpolynomial dimension reduction in $L_p$ | — | — | — | — | yes | — |
| [117](../theoretical-computer-science/117-uniform-sparsest-cut-hardness-and-semidefinite-gaps.md) | Uniform sparsest cut: hardness and semidefinite gaps | — | — | — | — | yes | yes |
| [306](../topology/306-purely-cosmetic-surgery-conjecture-for-knots-in-s-3.md) | The purely cosmetic surgery conjecture for knots in $S^3$ | — | — | — | — | yes | yes |
| [380](../theoretical-computer-science/380-strongly-polynomial-time-linear-programming.md) | Strongly polynomial-time linear programming | — | — | — | — | yes | — |
| [381](../topology/381-exotic-four-spheres-and-the-smooth-poincare-conjecture.md) | Exotic four-spheres and the smooth Poincaré conjecture | — | — | — | — | yes | — |

## Manuscripts

| Dir | Family | Where the name appears | PDF |
|---|---|---|---|
| [`Bochner-Riesz-Multipliers-in-Three-Dimensions-September-24-2026`](../../../../preprints/Bochner-Riesz-Multipliers-in-Three-Dimensions-September-24-2026/) | [078](../real-and-complex-analysis/078-three-dimensional-bochner-riesz-conjecture.md) | prose | [Bochner-Riesz-Multipliers-in-Three-Dimensions-September-24-2026.pdf](../../../../preprints/Bochner-Riesz-Multipliers-in-Three-Dimensions-September-24-2026/Bochner-Riesz-Multipliers-in-Three-Dimensions-September-24-2026.pdf) |
| [`Critical-local-smoothing-for-the-three-dimensional-wave-equation-September-24-2026`](../../../../preprints/Critical-local-smoothing-for-the-three-dimensional-wave-equation-September-24-2026/) | [079](../real-and-complex-analysis/079-local-smoothing-for-the-euclidean-wave-equation.md) | prose | [paper.pdf](../../../../preprints/Critical-local-smoothing-for-the-three-dimensional-wave-equation-September-24-2026/paper.pdf) |
| [`Elliptic-capacity-propagation-and-Fourier-restriction-to-the-sphere-September-24-2026`](../../../../preprints/Elliptic-capacity-propagation-and-Fourier-restriction-to-the-sphere-September-24-2026/) | [077](../real-and-complex-analysis/077-fourier-restriction-for-positively-curved-surfaces.md) | prose | [Elliptic-capacity-propagation-and-Fourier-restriction-to-the-sphere-September-24-2026.pdf](../../../../preprints/Elliptic-capacity-propagation-and-Fourier-restriction-to-the-sphere-September-24-2026/Elliptic-capacity-propagation-and-Fourier-restriction-to-the-sphere-September-24-2026.pdf) |
| [`Exotic-four-spheres-detected-by-Khovanov-homology-December-4-2026`](../../../../preprints/Exotic-four-spheres-detected-by-Khovanov-homology-December-4-2026/) | [381](../topology/381-exotic-four-spheres-and-the-smooth-poincare-conjecture.md) | prose | [paper.pdf](../../../../preprints/Exotic-four-spheres-detected-by-Khovanov-homology-December-4-2026/paper.pdf) |
| [`Gluing-sweep-operators-and-skein-width-in-dimension-four-December-4-2026`](../../../../preprints/Gluing-sweep-operators-and-skein-width-in-dimension-four-December-4-2026/) | [381](../topology/381-exotic-four-spheres-and-the-smooth-poincare-conjecture.md) | prose | [paper.pdf](../../../../preprints/Gluing-sweep-operators-and-skein-width-in-dimension-four-December-4-2026/paper.pdf) |
| [`Near-square-root-logarithmic-integrality-gaps-for-uniform-sparsest-cut-September-24-2026`](../../../../preprints/Near-square-root-logarithmic-integrality-gaps-for-uniform-sparsest-cut-September-24-2026/) | [117](../theoretical-computer-science/117-uniform-sparsest-cut-hardness-and-semidefinite-gaps.md) | prose | [Near-square-root-logarithmic-integrality-gaps-for-uniform-sparsest-cut-September-24-2026.pdf](../../../../preprints/Near-square-root-logarithmic-integrality-gaps-for-uniform-sparsest-cut-September-24-2026/Near-square-root-logarithmic-integrality-gaps-for-uniform-sparsest-cut-September-24-2026.pdf) |
| [`Purely-Cosmetic-Surgery-on-Knots-in-the-Three-Sphere-September-23-2026`](../../../../preprints/Purely-Cosmetic-Surgery-on-Knots-in-the-Three-Sphere-September-23-2026/) | [306](../topology/306-purely-cosmetic-surgery-conjecture-for-knots-in-s-3.md) | prose | [paper.pdf](../../../../preprints/Purely-Cosmetic-Surgery-on-Knots-in-the-Three-Sphere-September-23-2026/paper.pdf) |
| [`Strongly-polynomial-linear-programming-November-24-2026`](../../../../preprints/Strongly-polynomial-linear-programming-November-24-2026/) | [380](../theoretical-computer-science/380-strongly-polynomial-time-linear-programming.md) | prose | [paper.pdf](../../../../preprints/Strongly-polynomial-linear-programming-November-24-2026/paper.pdf) |
| [`Subpolynomial-dimension-reduction-in-Lp-September-23-2026`](../../../../preprints/Subpolynomial-dimension-reduction-in-Lp-September-23-2026/) | [094](../convex-and-metric-geometry/094-subpolynomial-dimension-reduction-in-l-p.md) | prose | [paper.pdf](../../../../preprints/Subpolynomial-dimension-reduction-in-Lp-September-23-2026/paper.pdf) |
| [`The-Falconer-distance-conjecture-in-all-dimensions-September-23-2026`](../../../../preprints/The-Falconer-distance-conjecture-in-all-dimensions-September-23-2026/) | [073](../real-and-complex-analysis/073-falconer-distance-conjecture.md) | prose | [paper.pdf](../../../../preprints/The-Falconer-distance-conjecture-in-all-dimensions-September-23-2026/paper.pdf) |
| [`The-Kakeya-maximal-conjecture-in-three-dimensions-September-23-2026`](../../../../preprints/The-Kakeya-maximal-conjecture-in-three-dimensions-September-23-2026/) | [074](../real-and-complex-analysis/074-kakeya-in-three-and-four-dimensions.md) | prose | [paper.pdf](../../../../preprints/The-Kakeya-maximal-conjecture-in-three-dimensions-September-23-2026/paper.pdf) |

`title` means the name is in the manuscript directory name; `prose` means it appears capitalized in that manuscript's body text with its bibliography stripped. A `prose`-only row is a citation.

## Lean declarations

No `main_results` declaration name contains this name.

## Theorem-environment titles

Up to 8 of the statement-environment titles that carry the name, verbatim with accents folded.

| Family | Environment title |
|---|---|
| [078](../real-and-complex-analysis/078-three-dimensional-bochner-riesz-conjecture.md) | Ren--Wang, discrete form |

## Spelling variants

Every form below normalizes to the key `ren`: accents folded, dash variants unified, possessives stripped, case lowered. `Ren` · `Ren's`

