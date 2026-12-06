# Name: alexandrov

6 families · subject name · 2 carried by a title or a declaration · 6 by prose · 0 by bibliography author

A name page exists because a **title** layer (a family title in `overview.tex`, a manuscript directory name, the optional title of a statement environment) or a `main_results` **declaration** name carries this name. Those hits make it a subject. The prose and bibliography columns are listed as citation evidence: a body paragraph that mentions a name says the manuscript cites it, not that the result is about it. A name that never reaches a title layer has no page — it is a row in [`../names.tsv`](../../tables/names.tsv) with `role = citation`.

Prose counts: 41 capitalized occurrences, 35 of them mid-sentence, 2 lowercase. The mid-sentence count is what separates a surname from an English word; the rule and its measurements live in [`notes/reports/names.md`](../../reports/names.md).

## Provenance by source

| Source | Layer | Families | What a hit means here |
|---|---|---|---|
| `F` — Family title | title | 1 | The release named the family after it — the strongest subject evidence there is. |
| `M` — Manuscript title | title | 1 | A manuscript directory is named after it, so a manuscript takes it as its subject. |
| `E` — Theorem title | title | 2 | A statement environment carries it in its optional title, so a theorem is named for it. |
| `D` — Declaration | declaration | 0 | A `main_results` declaration name contains it, so a formalized statement is named for it. |
| `b` — Body prose | body | 6 | A capitalized occurrence in manuscript prose — a citation, not a statement of subject. |
| `B` — Bib author | body | 0 | An author surname in a shipped `.bib` — a citation, not a statement of subject. |

## Families

| Family | Title | F | M | E | D | b | B |
|---|---|---|---|---|---|---|---|
| [337](../differential-geometry/337-cartan-hadamard-isoperimetry-and-cat-0-fillings.md) | Cartan--Hadamard isoperimetry and CAT$(0)$ fillings | — | — | — | — | yes | — |
| [338](../differential-geometry/338-yaus-uniformization-conjecture.md) | Yau's uniformization conjecture | — | — | — | — | yes | — |
| [356](../differential-geometry/356-giglis-characterization-of-alexandrov-curvature.md) | Gigli's characterization of Alexandrov curvature | yes | yes | yes | — | yes | — |
| [360](../differential-geometry/360-villanis-convexity-conjecture-and-regular-optimal-transport.md) | Villani’s convexity conjecture and regular optimal transport | — | — | yes | — | yes | — |
| [375](../partial-differential-equations/375-de-giorgis-conjecture-in-dimension-eight.md) | De Giorgi's conjecture in dimension eight | — | — | — | — | yes | — |
| [379](../theoretical-computer-science/379-euclidean-tensor-geometry-and-its-applications-to-complexity-and-combinatorics.md) | Euclidean tensor geometry and its applications to complexity and combinatorics | — | — | — | — | yes | — |

## Manuscripts

| Dir | Family | Where the name appears | PDF |
|---|---|---|---|
| [`De-Giorgis-conjecture-in-dimension-eight-September-26-2026`](../../../../preprints/De-Giorgis-conjecture-in-dimension-eight-September-26-2026/) | [375](../partial-differential-equations/375-de-giorgis-conjecture-in-dimension-eight.md) | prose | [article.pdf](../../../../preprints/De-Giorgis-conjecture-in-dimension-eight-September-26-2026/article.pdf) |
| [`Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026`](../../../../preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/) | [379](../theoretical-computer-science/379-euclidean-tensor-geometry-and-its-applications-to-complexity-and-combinatorics.md) | prose | [paper.pdf](../../../../preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/paper.pdf) |
| [`Generalized-Cartan-Hadamard-isoperimetry-and-Euclidean-equality-rigidity-September-23-2026`](../../../../preprints/Generalized-Cartan-Hadamard-isoperimetry-and-Euclidean-equality-rigidity-September-23-2026/) | [337](../differential-geometry/337-cartan-hadamard-isoperimetry-and-cat-0-fillings.md) | prose | [paper.pdf](../../../../preprints/Generalized-Cartan-Hadamard-isoperimetry-and-Euclidean-equality-rigidity-September-23-2026/paper.pdf) |
| [`Giglis-distributional-curvature-characterization-of-Alexandrov-spaces-September-24-2026`](../../../../preprints/Giglis-distributional-curvature-characterization-of-Alexandrov-spaces-September-24-2026/) | [356](../differential-geometry/356-giglis-characterization-of-alexandrov-curvature.md) | prose + title | [main.pdf](../../../../preprints/Giglis-distributional-curvature-characterization-of-Alexandrov-spaces-September-24-2026/main.pdf) |
| [`Sharp-integral-fillings-in-CAT(0)-spaces-September-23-2026`](../../../../preprints/Sharp-integral-fillings-in-CAT(0)-spaces-September-23-2026/) | [337](../differential-geometry/337-cartan-hadamard-isoperimetry-and-cat-0-fillings.md) | prose | [paper.pdf](../../../../preprints/Sharp-integral-fillings-in-CAT(0)-spaces-September-23-2026/paper.pdf) |
| [`The-matrix-multiplication-exponent-is-nine-fourths-November-24-2026`](../../../../preprints/The-matrix-multiplication-exponent-is-nine-fourths-November-24-2026/) | [379](../theoretical-computer-science/379-euclidean-tensor-geometry-and-its-applications-to-complexity-and-combinatorics.md) | prose | [paper.pdf](../../../../preprints/The-matrix-multiplication-exponent-is-nine-fourths-November-24-2026/paper.pdf) |
| [`Uniform-Bi-Holder-Transport-from-Weak-MTW-September-25-2026`](../../../../preprints/Uniform-Bi-Holder-Transport-from-Weak-MTW-September-25-2026/) | [360](../differential-geometry/360-villanis-convexity-conjecture-and-regular-optimal-transport.md) | prose | [paper.pdf](../../../../preprints/Uniform-Bi-Holder-Transport-from-Weak-MTW-September-25-2026/paper.pdf) |
| [`Uniformization-of-complete-Kahler-manifolds-with-positive-bisectional-curvature-September-23-2026`](../../../../preprints/Uniformization-of-complete-Kahler-manifolds-with-positive-bisectional-curvature-September-23-2026/) | [338](../differential-geometry/338-yaus-uniformization-conjecture.md) | prose | [paper.pdf](../../../../preprints/Uniformization-of-complete-Kahler-manifolds-with-positive-bisectional-curvature-September-23-2026/paper.pdf) |

`title` means the name is in the manuscript directory name; `prose` means it appears capitalized in that manuscript's body text with its bibliography stripped. A `prose`-only row is a citation.

## Lean declarations

No `main_results` declaration name contains this name.

## Theorem-environment titles

Up to 8 of the statement-environment titles that carry the name, verbatim with accents folded.

| Family | Environment title |
|---|---|
| [356](../differential-geometry/356-giglis-characterization-of-alexandrov-curvature.md) | Alexandrov comparison |
| [360](../differential-geometry/360-villanis-convexity-conjecture-and-regular-optimal-transport.md) | Subgradients at an Alexandrov point |

## Spelling variants

Every form below normalizes to the key `alexandrov`: accents folded, dash variants unified, possessives stripped, case lowered. `Alexandrov` · `Alexandrov's`

