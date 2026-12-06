# Name: dutta

8 families · subject name · 1 carried by a title or a declaration · 6 by prose · 5 by bibliography author

A name page exists because a **title** layer (a family title in `overview.tex`, a manuscript directory name, the optional title of a statement environment) or a `main_results` **declaration** name carries this name. Those hits make it a subject. The prose and bibliography columns are listed as citation evidence: a body paragraph that mentions a name says the manuscript cites it, not that the result is about it. A name that never reaches a title layer has no page — it is a row in [`../names.tsv`](../../tables/names.tsv) with `role = citation`.

Prose counts: 22 capitalized occurrences, 12 of them mid-sentence, 4 lowercase. The mid-sentence count is what separates a surname from an English word; the rule and its measurements live in [`notes/reports/names.md`](../../reports/names.md).

## Provenance by source

| Source | Layer | Families | What a hit means here |
|---|---|---|---|
| `F` — Family title | title | 0 | The release named the family after it — the strongest subject evidence there is. |
| `M` — Manuscript title | title | 0 | A manuscript directory is named after it, so a manuscript takes it as its subject. |
| `E` — Theorem title | title | 1 | A statement environment carries it in its optional title, so a theorem is named for it. |
| `D` — Declaration | declaration | 0 | A `main_results` declaration name contains it, so a formalized statement is named for it. |
| `b` — Body prose | body | 6 | A capitalized occurrence in manuscript prose — a citation, not a statement of subject. |
| `B` — Bib author | body | 5 | An author surname in a shipped `.bib` — a citation, not a statement of subject. |

## Families

| Family | Title | F | M | E | D | b | B |
|---|---|---|---|---|---|---|---|
| [047](../algebraic-and-complex-geometry/047-complex-counterexamples-to-cancellation-and-affine-fibrations.md) | Complex counterexamples to cancellation and affine fibrations | — | — | — | — | yes | — |
| [049](../algebraic-and-complex-geometry/049-a-stable-coordinate-counterexample-in-four-variables.md) | A stable-coordinate counterexample in four variables | — | — | — | — | — | yes |
| [097](../convex-and-metric-geometry/097-euclidean-steinitz-bergstrom-conjecture.md) | The Euclidean Steinitz--Bergström conjecture | — | — | — | — | yes | yes |
| [135](../theoretical-computer-science/135-sharp-homogeneous-depth-five-complexity-of-matrix-products.md) | Sharp homogeneous depth-five complexity of matrix products | — | — | — | — | yes | yes |
| [184](../combinatorics/184-coloring-and-independence-in-graphs-with-forbidden-subgraphs.md) | Coloring and independence in graphs with forbidden subgraphs | — | — | — | — | yes | yes |
| [193](../algebra/193-serres-intersection-multiplicity-conjecture.md) | Serre's intersection-multiplicity conjecture | — | — | — | — | yes | — |
| [194](../algebra/194-lechs-multiplicity-conjecture.md) | Lech's multiplicity conjecture | — | — | yes | — | yes | — |
| [379](../theoretical-computer-science/379-euclidean-tensor-geometry-and-its-applications-to-complexity-and-combinatorics.md) | Euclidean tensor geometry and its applications to complexity and combinatorics | — | — | — | — | — | yes |

## Manuscripts

| Dir | Family | Where the name appears | PDF |
|---|---|---|---|
| [`A-Logarithmic-Independence-Bound-for-Clique-Free-Graphs-September-25-2026`](../../../../preprints/A-Logarithmic-Independence-Bound-for-Clique-Free-Graphs-September-25-2026/) | [184](../combinatorics/184-coloring-and-independence-in-graphs-with-forbidden-subgraphs.md) | prose | [paper.pdf](../../../../preprints/A-Logarithmic-Independence-Bound-for-Clique-Free-Graphs-September-25-2026/paper.pdf) |
| [`An-explicit-failure-of-complex-affine-space-cancellation-September-23-2026`](../../../../preprints/An-explicit-failure-of-complex-affine-space-cancellation-September-23-2026/) | [047](../algebraic-and-complex-geometry/047-complex-counterexamples-to-cancellation-and-affine-fibrations.md) | prose | [paper.pdf](../../../../preprints/An-explicit-failure-of-complex-affine-space-cancellation-September-23-2026/paper.pdf) |
| [`Homogeneous-depth-five-lower-bounds-for-iterated-matrix-multiplication-September-25-2026`](../../../../preprints/Homogeneous-depth-five-lower-bounds-for-iterated-matrix-multiplication-September-25-2026/) | [135](../theoretical-computer-science/135-sharp-homogeneous-depth-five-complexity-of-matrix-products.md) | prose | [Homogeneous-depth-five-lower-bounds-for-iterated-matrix-multiplication-September-25-2026.pdf](../../../../preprints/Homogeneous-depth-five-lower-bounds-for-iterated-matrix-multiplication-September-25-2026/Homogeneous-depth-five-lower-bounds-for-iterated-matrix-multiplication-September-25-2026.pdf) |
| [`Lechs-multiplicity-conjecture-September-23-2026`](../../../../preprints/Lechs-multiplicity-conjecture-September-23-2026/) | [194](../algebra/194-lechs-multiplicity-conjecture.md) | prose | [paper.pdf](../../../../preprints/Lechs-multiplicity-conjecture-September-23-2026/paper.pdf) |
| [`Positivity-of-Serres-Intersection-Multiplicity-September-23-2026`](../../../../preprints/Positivity-of-Serres-Intersection-Multiplicity-September-23-2026/) | [193](../algebra/193-serres-intersection-multiplicity-conjecture.md) | prose | [paper.pdf](../../../../preprints/Positivity-of-Serres-Intersection-Multiplicity-September-23-2026/paper.pdf) |
| [`The-Euclidean-Steinitz-Bergstrom-theorem-September-24-2026`](../../../../preprints/The-Euclidean-Steinitz-Bergstrom-theorem-September-24-2026/) | [097](../convex-and-metric-geometry/097-euclidean-steinitz-bergstrom-conjecture.md) | prose | [The-Euclidean-Steinitz-Bergstrom-theorem-September-24-2026.pdf](../../../../preprints/The-Euclidean-Steinitz-Bergstrom-theorem-September-24-2026/The-Euclidean-Steinitz-Bergstrom-theorem-September-24-2026.pdf) |
| [`VP-and-VNP-are-different-November-23-2026`](../../../../preprints/VP-and-VNP-are-different-November-23-2026/) | — | prose | — |

`title` means the name is in the manuscript directory name; `prose` means it appears capitalized in that manuscript's body text with its bibliography stripped. A `prose`-only row is a citation.

## Lean declarations

No `main_results` declaration name contains this name.

## Theorem-environment titles

Up to 8 of the statement-environment titles that carry the name, verbatim with accents folded.

| Family | Environment title |
|---|---|
| [194](../algebra/194-lechs-multiplicity-conjecture.md) | Dutta multiplicity over positive-characteristic domains |

## Spelling variants

One surface form in prose: `Dutta`. The normalized key is `dutta`.

