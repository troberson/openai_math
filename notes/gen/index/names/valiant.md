# Name: valiant

8 families · subject name · 1 carried by a title or a declaration · 7 by prose · 6 by bibliography author

A name page exists because a **title** layer (a family title in `overview.tex`, a manuscript directory name, the optional title of a statement environment) or a `main_results` **declaration** name carries this name. Those hits make it a subject. The prose and bibliography columns are listed as citation evidence: a body paragraph that mentions a name says the manuscript cites it, not that the result is about it. A name that never reaches a title layer has no page — it is a row in [`../names.tsv`](../../tables/names.tsv) with `role = citation`.

Prose counts: 74 capitalized occurrences, 45 of them mid-sentence, 0 lowercase. The mid-sentence count is what separates a surname from an English word; the rule and its measurements live in [`notes/reports/names.md`](../../reports/names.md).

## Provenance by source

| Source | Layer | Families | What a hit means here |
|---|---|---|---|
| `F` — Family title | title | 0 | The release named the family after it — the strongest subject evidence there is. |
| `M` — Manuscript title | title | 0 | A manuscript directory is named after it, so a manuscript takes it as its subject. |
| `E` — Theorem title | title | 0 | A statement environment carries it in its optional title, so a theorem is named for it. |
| `D` — Declaration | declaration | 1 | A `main_results` declaration name contains it, so a formalized statement is named for it. |
| `b` — Body prose | body | 7 | A capitalized occurrence in manuscript prose — a citation, not a statement of subject. |
| `B` — Bib author | body | 6 | An author surname in a shipped `.bib` — a citation, not a statement of subject. |

## Families

| Family | Title | F | M | E | D | b | B |
|---|---|---|---|---|---|---|---|
| [108](../theoretical-computer-science/108-a-cubic-permanent-determinant-lower-bound.md) | A cubic permanent--determinant lower bound | — | — | — | — | — | yes |
| [113](../theoretical-computer-science/113-approximate-counting-and-the-perfect-matching-entropy-conjecture.md) | Approximate counting and the perfect-matching entropy conjecture | — | — | — | — | yes | yes |
| [114](../theoretical-computer-science/114-approximate-counting-of-common-integer-polymatroid-bases.md) | Approximate counting of common integer polymatroid bases | — | — | — | — | yes | — |
| [115](../theoretical-computer-science/115-sampling-and-counting-contingency-tables-with-arbitrary-margins.md) | Sampling and counting contingency tables with arbitrary margins | — | — | — | — | yes | yes |
| [122](../theoretical-computer-science/122-superpolynomial-lower-bounds-and-quasipolynomial-reconstruction-from-deletion-traces.md) | Superpolynomial lower bounds and quasipolynomial reconstruction from deletion traces | — | — | — | — | yes | yes |
| [140](../theoretical-computer-science/140-memory-sample-lower-bounds-for-noiseless-gaussian-regression.md) | Memory--sample lower bounds for noiseless Gaussian regression | — | — | — | — | yes | yes |
| [378](../theoretical-computer-science/378-disproof-of-the-exponential-time-hypothesis.md) | Disproof of the Exponential Time Hypothesis | — | — | — | — | yes | — |
| [379](../theoretical-computer-science/379-euclidean-tensor-geometry-and-its-applications-to-complexity-and-combinatorics.md) | Euclidean tensor geometry and its applications to complexity and combinatorics | — | — | — | yes | yes | yes |

## Manuscripts

| Dir | Family | Where the name appears | PDF |
|---|---|---|---|
| [`A-Fully-Polynomial-Randomized-Approximation-Scheme-for-Perfect-Matchings-in-General-Graphs-September-23-2026`](../../../../preprints/A-Fully-Polynomial-Randomized-Approximation-Scheme-for-Perfect-Matchings-in-General-Graphs-September-23-2026/) | [113](../theoretical-computer-science/113-approximate-counting-and-the-perfect-matching-entropy-conjecture.md) | prose | [main.pdf](../../../../preprints/A-Fully-Polynomial-Randomized-Approximation-Scheme-for-Perfect-Matchings-in-General-Graphs-September-23-2026/main.pdf) |
| [`A-latest-anchor-induction-with-spectrally-compact-masks-for-worst-case-trace-reconstruction-October-5-2026`](../../../../preprints/A-latest-anchor-induction-with-spectrally-compact-masks-for-worst-case-trace-reconstruction-October-5-2026/) | [122](../theoretical-computer-science/122-superpolynomial-lower-bounds-and-quasipolynomial-reconstruction-from-deletion-traces.md) | prose | [paper.pdf](../../../../preprints/A-latest-anchor-induction-with-spectrally-compact-masks-for-worst-case-trace-reconstruction-October-5-2026/paper.pdf) |
| [`An-FPRAS-for-Cell-Bounded-Contingency-Tables-September-24-2026`](../../../../preprints/An-FPRAS-for-Cell-Bounded-Contingency-Tables-September-24-2026/) | [115](../theoretical-computer-science/115-sampling-and-counting-contingency-tables-with-arbitrary-margins.md) | prose | [main.pdf](../../../../preprints/An-FPRAS-for-Cell-Bounded-Contingency-Tables-September-24-2026/main.pdf) |
| [`Approximate-counting-of-common-bases-of-two-matroids-September-23-2026`](../../../../preprints/Approximate-counting-of-common-bases-of-two-matroids-September-23-2026/) | [114](../theoretical-computer-science/114-approximate-counting-of-common-integer-polymatroid-bases.md) | prose | [main.pdf](../../../../preprints/Approximate-counting-of-common-bases-of-two-matroids-September-23-2026/main.pdf) |
| [`Circuit-lower-bounds-for-Hamiltonian-cycle-and-the-permanent-November-24-2026`](../../../../preprints/Circuit-lower-bounds-for-Hamiltonian-cycle-and-the-permanent-November-24-2026/) | [379](../theoretical-computer-science/379-euclidean-tensor-geometry-and-its-applications-to-complexity-and-combinatorics.md) | prose | [paper.pdf](../../../../preprints/Circuit-lower-bounds-for-Hamiltonian-cycle-and-the-permanent-November-24-2026/paper.pdf) |
| [`Entropy-and-Face-Dimension-of-the-Perfect-Matching-Polytope-September-23-2026`](../../../../preprints/Entropy-and-Face-Dimension-of-the-Perfect-Matching-Polytope-September-23-2026/) | [113](../theoretical-computer-science/113-approximate-counting-and-the-perfect-matching-entropy-conjecture.md) | prose | [main.pdf](../../../../preprints/Entropy-and-Face-Dimension-of-the-Perfect-Matching-Polytope-September-23-2026/main.pdf) |
| [`Localization-costs-and-information-growth-for-exact-Gaussian-observations-September-27-2026`](../../../../preprints/Localization-costs-and-information-growth-for-exact-Gaussian-observations-September-27-2026/) | [140](../theoretical-computer-science/140-memory-sample-lower-bounds-for-noiseless-gaussian-regression.md) | prose | [paper.pdf](../../../../preprints/Localization-costs-and-information-growth-for-exact-Gaussian-observations-September-27-2026/paper.pdf) |
| [`Memory-and-precision-in-noiseless-Gaussian-regression-September-27-2026`](../../../../preprints/Memory-and-precision-in-noiseless-Gaussian-regression-September-27-2026/) | [140](../theoretical-computer-science/140-memory-sample-lower-bounds-for-noiseless-gaussian-regression.md) | prose | [paper.pdf](../../../../preprints/Memory-and-precision-in-noiseless-Gaussian-regression-September-27-2026/paper.pdf) |
| [`Paths-trees-and-grids-separate-Valiants-hierarchy-November-24-2026`](../../../../preprints/Paths-trees-and-grids-separate-Valiants-hierarchy-November-24-2026/) | [379](../theoretical-computer-science/379-euclidean-tensor-geometry-and-its-applications-to-complexity-and-combinatorics.md) | prose | [paper.pdf](../../../../preprints/Paths-trees-and-grids-separate-Valiants-hierarchy-November-24-2026/paper.pdf) |
| [`Posterior-replicas-and-conditional-information-in-Gaussian-regression-September-27-2026`](../../../../preprints/Posterior-replicas-and-conditional-information-in-Gaussian-regression-September-27-2026/) | [140](../theoretical-computer-science/140-memory-sample-lower-bounds-for-noiseless-gaussian-regression.md) | prose | [paper.pdf](../../../../preprints/Posterior-replicas-and-conditional-information-in-Gaussian-regression-September-27-2026/paper.pdf) |
| [`Projection-moments-positive-cap-domination-and-Riesz-estimates-on-the-sphere-September-27-2026`](../../../../preprints/Projection-moments-positive-cap-domination-and-Riesz-estimates-on-the-sphere-September-27-2026/) | [140](../theoretical-computer-science/140-memory-sample-lower-bounds-for-noiseless-gaussian-regression.md) | prose | [paper.pdf](../../../../preprints/Projection-moments-positive-cap-domination-and-Riesz-estimates-on-the-sphere-September-27-2026/paper.pdf) |
| [`Replacing-Gaussian-observations-in-memory-constrained-inference-September-27-2026`](../../../../preprints/Replacing-Gaussian-observations-in-memory-constrained-inference-September-27-2026/) | [140](../theoretical-computer-science/140-memory-sample-lower-bounds-for-noiseless-gaussian-regression.md) | prose | [paper.pdf](../../../../preprints/Replacing-Gaussian-observations-in-memory-constrained-inference-September-27-2026/paper.pdf) |
| [`Subsphere-methods-for-memory-sample-lower-bounds-in-noiseless-Gaussian-regression-September-27-2026`](../../../../preprints/Subsphere-methods-for-memory-sample-lower-bounds-in-noiseless-Gaussian-regression-September-27-2026/) | [140](../theoretical-computer-science/140-memory-sample-lower-bounds-for-noiseless-gaussian-regression.md) | prose | [paper.pdf](../../../../preprints/Subsphere-methods-for-memory-sample-lower-bounds-in-noiseless-Gaussian-regression-September-27-2026/paper.pdf) |
| [`The-Exponential-Time-Hypothesis-is-False-October-25-2026`](../../../../preprints/The-Exponential-Time-Hypothesis-is-False-October-25-2026/) | [378](../theoretical-computer-science/378-disproof-of-the-exponential-time-hypothesis.md) | prose | [paper.pdf](../../../../preprints/The-Exponential-Time-Hypothesis-is-False-October-25-2026/paper.pdf) |
| [`The-logarithmic-exponent-of-finite-Fourier-transforms-November-24-2026`](../../../../preprints/The-logarithmic-exponent-of-finite-Fourier-transforms-November-24-2026/) | [379](../theoretical-computer-science/379-euclidean-tensor-geometry-and-its-applications-to-complexity-and-combinatorics.md) | prose | [paper.pdf](../../../../preprints/The-logarithmic-exponent-of-finite-Fourier-transforms-November-24-2026/paper.pdf) |
| [`Uniform-quasipolynomial-time-trace-reconstruction-October-5-2026`](../../../../preprints/Uniform-quasipolynomial-time-trace-reconstruction-October-5-2026/) | [122](../theoretical-computer-science/122-superpolynomial-lower-bounds-and-quasipolynomial-reconstruction-from-deletion-traces.md) | prose | [uniform-trace-reconstruction.pdf](../../../../preprints/Uniform-quasipolynomial-time-trace-reconstruction-October-5-2026/uniform-trace-reconstruction.pdf) |
| [`VP-and-VNP-are-different-November-23-2026`](../../../../preprints/VP-and-VNP-are-different-November-23-2026/) | — | prose | — |
| [`quantitative-lower-bounds-for-trace-reconstruction-September-24-2026`](../../../../preprints/quantitative-lower-bounds-for-trace-reconstruction-September-24-2026/) | [122](../theoretical-computer-science/122-superpolynomial-lower-bounds-and-quasipolynomial-reconstruction-from-deletion-traces.md) | prose | [paper.pdf](../../../../preprints/quantitative-lower-bounds-for-trace-reconstruction-September-24-2026/paper.pdf) |

`title` means the name is in the manuscript directory name; `prose` means it appears capitalized in that manuscript's body text with its bibliography stripped. A `prose`-only row is a citation.

## Lean declarations

| Config | Declaration | File | Family |
|---|---|---|---|
| [ArithmeticHierarchy](../../../../lean/ComparatorChallenges/ArithmeticHierarchy.json) | `OAI.Hierarchy.Valiant.strict_inclusions` | [Strict.lean](../../../../lean/OAI/Hierarchy/Strict.lean) | [379](../theoretical-computer-science/379-euclidean-tensor-geometry-and-its-applications-to-complexity-and-combinatorics.md) |

## Theorem-environment titles

No statement environment carries this name in its optional title.

## Spelling variants

Every form below normalizes to the key `valiant`: accents folded, dash variants unified, possessives stripped, case lowered. `Valiant` · `Valiant's`

