# Name: werner

13 families · subject name · 1 carried by a title or a declaration · 9 by prose · 8 by bibliography author

A name page exists because a **title** layer (a family title in `overview.tex`, a manuscript directory name, the optional title of a statement environment) or a `main_results` **declaration** name carries this name. Those hits make it a subject. The prose and bibliography columns are listed as citation evidence: a body paragraph that mentions a name says the manuscript cites it, not that the result is about it. A name that never reaches a title layer has no page — it is a row in [`../names.tsv`](../../tables/names.tsv) with `role = citation`.

Prose counts: 60 capitalized occurrences, 46 of them mid-sentence, 0 lowercase. The mid-sentence count is what separates a surname from an English word; the rule and its measurements live in [`notes/reports/names.md`](../../reports/names.md).

## Provenance by source

| Source | Layer | Families | What a hit means here |
|---|---|---|---|
| `F` — Family title | title | 0 | The release named the family after it — the strongest subject evidence there is. |
| `M` — Manuscript title | title | 0 | A manuscript directory is named after it, so a manuscript takes it as its subject. |
| `E` — Theorem title | title | 1 | A statement environment carries it in its optional title, so a theorem is named for it. |
| `D` — Declaration | declaration | 0 | A `main_results` declaration name contains it, so a formalized statement is named for it. |
| `b` — Body prose | body | 9 | A capitalized occurrence in manuscript prose — a citation, not a statement of subject. |
| `B` — Bib author | body | 8 | An author surname in a shipped `.bib` — a citation, not a statement of subject. |

## Families

| Family | Title | F | M | E | D | b | B |
|---|---|---|---|---|---|---|---|
| [211](../probability-and-statistical-mechanics/211-geometry-diffusion-and-spectra-of-random-planar-maps.md) | Geometry, diffusion, and spectra of random planar maps | — | — | — | — | yes | — |
| [216](../probability-and-statistical-mechanics/216-critical-logarithmic-corrections-and-bkt-scaling-for-the-planar-xy-model.md) | Critical logarithmic corrections and BKT scaling for the planar XY model | — | — | — | — | — | yes |
| [223](../probability-and-statistical-mechanics/223-conformal-limits-of-square-lattice-random-cluster-interfaces.md) | Conformal limits of square-lattice random-cluster interfaces | — | — | — | — | yes | yes |
| [224](../probability-and-statistical-mechanics/224-critical-and-near-critical-universality-for-voronoi-percolation.md) | Critical and near-critical universality for Voronoi percolation | — | — | — | — | yes | — |
| [226](../probability-and-statistical-mechanics/226-double-dimer-cle-4-conjecture-in-the-half-plane.md) | The double-dimer $\mathrm{CLE}_4$ conjecture in the half-plane | — | — | — | — | yes | — |
| [233](../probability-and-statistical-mechanics/233-joint-critical-ashkin-teller-scaling-limit.md) | The joint critical Ashkin--Teller scaling limit | — | — | — | — | — | yes |
| [237](../probability-and-statistical-mechanics/237-three-quarter-diameter-exponent-for-honeycomb-walks.md) | The three-quarter diameter exponent for honeycomb walks | — | — | — | — | yes | — |
| [265](../mathematical-physics/265-two-dimensional-gapped-area-law.md) | The two-dimensional gapped area law | — | — | — | — | yes | yes |
| [268](../mathematical-physics/268-spin-one-haldane-gap.md) | The spin-one Haldane gap | — | — | — | — | — | yes |
| [272](../mathematical-physics/272-entanglement-without-secret-key-and-the-ppt-square-conjecture.md) | Entanglement without secret key and the PPT-square conjecture | — | — | — | — | yes | — |
| [331](../functional-analysis/331-asymptotic-midpoint-uniform-convexity-without-asymptotically-uniformly-convex-renorming.md) | Asymptotic midpoint uniform convexity without asymptotically uniformly convex renorming | — | — | yes | — | yes | yes |
| [369](../partial-differential-equations/369-hot-spots-conjecture-for-simply-connected-planar-domains.md) | The hot spots conjecture for simply connected planar domains | — | — | — | — | yes | yes |
| [379](../theoretical-computer-science/379-euclidean-tensor-geometry-and-its-applications-to-complexity-and-combinatorics.md) | Euclidean tensor geometry and its applications to complexity and combinatorics | — | — | — | — | — | yes |

## Manuscripts

| Dir | Family | Where the name appears | PDF |
|---|---|---|---|
| [`A-Pivotal-Amplitude-for-Voronoi-Percolation-from-Cardys-Formula-October-5-2026`](../../../../preprints/A-Pivotal-Amplitude-for-Voronoi-Percolation-from-Cardys-Formula-October-5-2026/) | [224](../probability-and-statistical-mechanics/224-critical-and-near-critical-universality-for-voronoi-percolation.md) | prose | [voronoi-pivotal-amplitude.pdf](../../../../preprints/A-Pivotal-Amplitude-for-Voronoi-Percolation-from-Cardys-Formula-October-5-2026/voronoi-pivotal-amplitude.pdf) |
| [`A-two-dimensional-area-law-from-a-global-spectral-gap-September-24-2026`](../../../../preprints/A-two-dimensional-area-law-from-a-global-spectral-gap-September-24-2026/) | [265](../mathematical-physics/265-two-dimensional-gapped-area-law.md) | prose | [paper.pdf](../../../../preprints/A-two-dimensional-area-law-from-a-global-spectral-gap-September-24-2026/paper.pdf) |
| [`Asymptotic-midpoint-uniform-convexity-and-unbounded-diamond-distortion-in-a-reflexive-tree-space-September-27-2026`](../../../../preprints/Asymptotic-midpoint-uniform-convexity-and-unbounded-diamond-distortion-in-a-reflexive-tree-space-September-27-2026/) | [331](../functional-analysis/331-asymptotic-midpoint-uniform-convexity-without-asymptotically-uniformly-convex-renorming.md) | prose | [manuscript.pdf](../../../../preprints/Asymptotic-midpoint-uniform-convexity-and-unbounded-diamond-distortion-in-a-reflexive-tree-space-September-27-2026/manuscript.pdf) |
| [`Critical-honeycomb-chords-with-prescribed-boundary-endpoints-September-26-2026`](../../../../preprints/Critical-honeycomb-chords-with-prescribed-boundary-endpoints-September-26-2026/) | [237](../probability-and-statistical-mechanics/237-three-quarter-diameter-exponent-for-honeycomb-walks.md) | prose | [main.pdf](../../../../preprints/Critical-honeycomb-chords-with-prescribed-boundary-endpoints-September-26-2026/main.pdf) |
| [`Critical-strip-crossing-mass-on-the-honeycomb-lattice-September-26-2026`](../../../../preprints/Critical-strip-crossing-mass-on-the-honeycomb-lattice-September-26-2026/) | [237](../probability-and-statistical-mechanics/237-three-quarter-diameter-exponent-for-honeycomb-walks.md) | prose | [main.pdf](../../../../preprints/Critical-strip-crossing-mass-on-the-honeycomb-lattice-September-26-2026/main.pdf) |
| [`Cylinder-amplitudes-and-logarithmic-bridge-length-windows-on-the-honeycomb-lattice-September-26-2026`](../../../../preprints/Cylinder-amplitudes-and-logarithmic-bridge-length-windows-on-the-honeycomb-lattice-September-26-2026/) | [237](../probability-and-statistical-mechanics/237-three-quarter-diameter-exponent-for-honeycomb-walks.md) | prose | [main.pdf](../../../../preprints/Cylinder-amplitudes-and-logarithmic-bridge-length-windows-on-the-honeycomb-lattice-September-26-2026/main.pdf) |
| [`Disk-transfer-representations-and-confined-bridge-mass-September-26-2026`](../../../../preprints/Disk-transfer-representations-and-confined-bridge-mass-September-26-2026/) | [237](../probability-and-statistical-mechanics/237-three-quarter-diameter-exponent-for-honeycomb-walks.md) | prose | [main.pdf](../../../../preprints/Disk-transfer-representations-and-confined-bridge-mass-September-26-2026/main.pdf) |
| [`Entanglement-with-zero-distillable-secret-key-in-local-dimension-ten-September-27-2026`](../../../../preprints/Entanglement-with-zero-distillable-secret-key-in-local-dimension-ten-September-27-2026/) | [272](../mathematical-physics/272-entanglement-without-secret-key-and-the-ppt-square-conjecture.md) | prose | [paper.pdf](../../../../preprints/Entanglement-with-zero-distillable-secret-key-in-local-dimension-ten-September-27-2026/paper.pdf) |
| [`Exact-asymptotic-moduli-in-a-Daugavet-subspace-of-L1-September-27-2026`](../../../../preprints/Exact-asymptotic-moduli-in-a-Daugavet-subspace-of-L1-September-27-2026/) | [331](../functional-analysis/331-asymptotic-midpoint-uniform-convexity-without-asymptotically-uniformly-convex-renorming.md) | prose | [manuscript.pdf](../../../../preprints/Exact-asymptotic-moduli-in-a-Daugavet-subspace-of-L1-September-27-2026/manuscript.pdf) |
| [`From-critical-crossings-to-quenched-near-critical-universality-in-Voronoi-percolation-October-5-2026`](../../../../preprints/From-critical-crossings-to-quenched-near-critical-universality-in-Voronoi-percolation-October-5-2026/) | [224](../probability-and-statistical-mechanics/224-critical-and-near-critical-universality-for-voronoi-percolation.md) | prose | [critical-crossings-quenched-near-critical-universality-voronoi-percolation.pdf](../../../../preprints/From-critical-crossings-to-quenched-near-critical-universality-in-Voronoi-percolation-October-5-2026/critical-crossings-quenched-near-critical-universality-voronoi-percolation.pdf) |
| [`Independent-products-in-real-L1-asymptotic-midpoint-convexity-without-AUC-renormings-September-27-2026`](../../../../preprints/Independent-products-in-real-L1-asymptotic-midpoint-convexity-without-AUC-renormings-September-27-2026/) | [331](../functional-analysis/331-asymptotic-midpoint-uniform-convexity-without-asymptotically-uniformly-convex-renorming.md) | prose | [manuscript.pdf](../../../../preprints/Independent-products-in-real-L1-asymptotic-midpoint-convexity-without-AUC-renormings-September-27-2026/manuscript.pdf) |
| [`Mass-and-covering-exponents-for-fixed-length-honeycomb-walks-September-26-2026`](../../../../preprints/Mass-and-covering-exponents-for-fixed-length-honeycomb-walks-September-26-2026/) | [237](../probability-and-statistical-mechanics/237-three-quarter-diameter-exponent-for-honeycomb-walks.md) | prose | [main.pdf](../../../../preprints/Mass-and-covering-exponents-for-fixed-length-honeycomb-walks-September-26-2026/main.pdf) |
| [`Midpoint-convexity-from-bounded-tree-potentials-and-path-costs-September-27-2026`](../../../../preprints/Midpoint-convexity-from-bounded-tree-potentials-and-path-costs-September-27-2026/) | [331](../functional-analysis/331-asymptotic-midpoint-uniform-convexity-without-asymptotically-uniformly-convex-renorming.md) | prose | [manuscript.pdf](../../../../preprints/Midpoint-convexity-from-bounded-tree-potentials-and-path-costs-September-27-2026/manuscript.pdf) |
| [`Midpoint-convexity-from-two-recursive-potentials-September-27-2026`](../../../../preprints/Midpoint-convexity-from-two-recursive-potentials-September-27-2026/) | [331](../functional-analysis/331-asymptotic-midpoint-uniform-convexity-without-asymptotically-uniformly-convex-renorming.md) | prose | [manuscript.pdf](../../../../preprints/Midpoint-convexity-from-two-recursive-potentials-September-27-2026/manuscript.pdf) |
| [`Midpoint-lenses-in-segment-spaces-September-27-2026`](../../../../preprints/Midpoint-lenses-in-segment-spaces-September-27-2026/) | [331](../functional-analysis/331-asymptotic-midpoint-uniform-convexity-without-asymptotically-uniformly-convex-renorming.md) | prose | [manuscript.pdf](../../../../preprints/Midpoint-lenses-in-segment-spaces-September-27-2026/manuscript.pdf) |
| [`Radial-transfer-estimates-and-polygon-length-laws-for-honeycomb-walks-September-26-2026`](../../../../preprints/Radial-transfer-estimates-and-polygon-length-laws-for-honeycomb-walks-September-26-2026/) | [237](../probability-and-statistical-mechanics/237-three-quarter-diameter-exponent-for-honeycomb-walks.md) | prose | [main.pdf](../../../../preprints/Radial-transfer-estimates-and-polygon-length-laws-for-honeycomb-walks-September-26-2026/main.pdf) |
| [`Renewal-and-changes-of-law-for-critical-honeycomb-walks-September-26-2026`](../../../../preprints/Renewal-and-changes-of-law-for-critical-honeycomb-walks-September-26-2026/) | [237](../probability-and-statistical-mechanics/237-three-quarter-diameter-exponent-for-honeycomb-walks.md) | prose | [main.pdf](../../../../preprints/Renewal-and-changes-of-law-for-critical-honeycomb-walks-September-26-2026/main.pdf) |
| [`Self-dual-random-cluster-interfaces-below-one-September-23-2026`](../../../../preprints/Self-dual-random-cluster-interfaces-below-one-September-23-2026/) | [223](../probability-and-statistical-mechanics/223-conformal-limits-of-square-lattice-random-cluster-interfaces.md) | prose | [paper.pdf](../../../../preprints/Self-dual-random-cluster-interfaces-below-one-September-23-2026/paper.pdf) |
| [`Square-lattice-FK-interfaces-and-nested-loops-for-1-leq-q-lt-4-September-23-2026`](../../../../preprints/Square-lattice-FK-interfaces-and-nested-loops-for-1-leq-q-lt-4-September-23-2026/) | [223](../probability-and-statistical-mechanics/223-conformal-limits-of-square-lattice-random-cluster-interfaces.md) | prose | [paper.pdf](../../../../preprints/Square-lattice-FK-interfaces-and-nested-loops-for-1-leq-q-lt-4-September-23-2026/paper.pdf) |
| [`Strict-hot-spots-and-absence-of-interior-critical-points-on-smooth-simply-connected-planar-domains-September-24-2026`](../../../../preprints/Strict-hot-spots-and-absence-of-interior-critical-points-on-smooth-simply-connected-planar-domains-September-24-2026/) | [369](../partial-differential-equations/369-hot-spots-conjecture-for-simply-connected-planar-domains.md) | prose | [main.pdf](../../../../preprints/Strict-hot-spots-and-absence-of-interior-critical-points-on-smooth-simply-connected-planar-domains-September-24-2026/main.pdf) |
| [`The-critical-Liouville-quantum-sphere-and-geometric-limits-of-FK-maps-at-q-equals-4-September-24-2026`](../../../../preprints/The-critical-Liouville-quantum-sphere-and-geometric-limits-of-FK-maps-at-q-equals-4-September-24-2026/) | [211](../probability-and-statistical-mechanics/211-geometry-diffusion-and-spectra-of-random-planar-maps.md) | prose | [main.pdf](../../../../preprints/The-critical-Liouville-quantum-sphere-and-geometric-limits-of-FK-maps-at-q-equals-4-September-24-2026/main.pdf) |
| [`The-curve-scaling-limit-of-half-plane-double-dimers-September-23-2026`](../../../../preprints/The-curve-scaling-limit-of-half-plane-double-dimers-September-23-2026/) | [226](../probability-and-statistical-mechanics/226-double-dimer-cle-4-conjecture-in-the-half-plane.md) | prose | [paper.pdf](../../../../preprints/The-curve-scaling-limit-of-half-plane-double-dimers-September-23-2026/paper.pdf) |

`title` means the name is in the manuscript directory name; `prose` means it appears capitalized in that manuscript's body text with its bibliography stripped. A `prose`-only row is a citation.

## Lean declarations

No `main_results` declaration name contains this name.

## Theorem-environment titles

Up to 8 of the statement-environment titles that carry the name, verbatim with accents folded.

| Family | Environment title |
|---|---|
| [331](../functional-analysis/331-asymptotic-midpoint-uniform-convexity-without-asymptotically-uniformly-convex-renorming.md) | Kadets--Werner construction |

## Spelling variants

One surface form in prose: `Werner`. The normalized key is `werner`.

