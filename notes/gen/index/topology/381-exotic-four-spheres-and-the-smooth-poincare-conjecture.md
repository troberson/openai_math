# 381 — Exotic four-spheres and the smooth Poincaré conjecture

|  |  |
|---|---|
| Discipline | [Topology](../disciplines/topology.md) |
| Tier | T3 |
| Manuscripts | 6 (1 formalized at source level) |
| Scope note | [`lean/docs/381.md`](../../../../lean/docs/381.md) |
| Comparator configs | 1 (1 with a `main_results` declaration) |
| Reasoning trace | — |
| Verification bundles | 0 |
| Cited by / cites | 0 in · 0 out |
| Claim shapes | partial |
| Topics | [algebraic-topology](../topics/algebraic-topology.md) · [manifolds](../topics/manifolds.md) · [formal-languages](../topics/formal-languages.md) · [knot-theory](../topics/knot-theory.md) |
| Companion families | — |
| Summary page | — |

## Manuscripts

| Dir | PDF | LaTeX tree | README | Formalized | Main file | Verification |
|---|---|---|---|---|---|---|
| [`A-smoothly-knotted-two-sphere-with-infinite-cyclic-knot-group-December-4-2026`](../../../../preprints/A-smoothly-knotted-two-sphere-with-infinite-cyclic-knot-group-December-4-2026/) | [paper.pdf](../../../../preprints/A-smoothly-knotted-two-sphere-with-infinite-cyclic-knot-group-December-4-2026/paper.pdf) | [build/](../../../../preprints/A-smoothly-knotted-two-sphere-with-infinite-cyclic-knot-group-December-4-2026/build/) | [README.md](../../../../preprints/A-smoothly-knotted-two-sphere-with-infinite-cyclic-knot-group-December-4-2026/README.md) | no | [main.tex](../../../../preprints/A-smoothly-knotted-two-sphere-with-infinite-cyclic-knot-group-December-4-2026/build/main.tex) | — |
| [`Exotic-four-spheres-detected-by-Khovanov-homology-December-4-2026`](../../../../preprints/Exotic-four-spheres-detected-by-Khovanov-homology-December-4-2026/) | [paper.pdf](../../../../preprints/Exotic-four-spheres-detected-by-Khovanov-homology-December-4-2026/paper.pdf) | [build/](../../../../preprints/Exotic-four-spheres-detected-by-Khovanov-homology-December-4-2026/build/) | [README.md](../../../../preprints/Exotic-four-spheres-detected-by-Khovanov-homology-December-4-2026/README.md) | no | [main.tex](../../../../preprints/Exotic-four-spheres-detected-by-Khovanov-homology-December-4-2026/build/main.tex) | — |
| [`Gluing-sweep-operators-and-skein-width-in-dimension-four-December-4-2026`](../../../../preprints/Gluing-sweep-operators-and-skein-width-in-dimension-four-December-4-2026/) | [paper.pdf](../../../../preprints/Gluing-sweep-operators-and-skein-width-in-dimension-four-December-4-2026/paper.pdf) | [build/](../../../../preprints/Gluing-sweep-operators-and-skein-width-in-dimension-four-December-4-2026/build/) | [README.md](../../../../preprints/Gluing-sweep-operators-and-skein-width-in-dimension-four-December-4-2026/README.md) | no | [main.tex](../../../../preprints/Gluing-sweep-operators-and-skein-width-in-dimension-four-December-4-2026/build/main.tex) | — |
| [`Polynomial-monopole-degrees-and-infinitely-many-exotic-four-spheres-December-4-2026`](../../../../preprints/Polynomial-monopole-degrees-and-infinitely-many-exotic-four-spheres-December-4-2026/) | [paper.pdf](../../../../preprints/Polynomial-monopole-degrees-and-infinitely-many-exotic-four-spheres-December-4-2026/paper.pdf) | [build/](../../../../preprints/Polynomial-monopole-degrees-and-infinitely-many-exotic-four-spheres-December-4-2026/build/) | [README.md](../../../../preprints/Polynomial-monopole-degrees-and-infinitely-many-exotic-four-spheres-December-4-2026/README.md) | no | [main.tex](../../../../preprints/Polynomial-monopole-degrees-and-infinitely-many-exotic-four-spheres-December-4-2026/build/main.tex) | — |
| [`The-connected-sum-monoid-of-smooth-homotopy-four-spheres-December-4-2026`](../../../../preprints/The-connected-sum-monoid-of-smooth-homotopy-four-spheres-December-4-2026/) | [paper.pdf](../../../../preprints/The-connected-sum-monoid-of-smooth-homotopy-four-spheres-December-4-2026/paper.pdf) | [build/](../../../../preprints/The-connected-sum-monoid-of-smooth-homotopy-four-spheres-December-4-2026/build/) | [README.md](../../../../preprints/The-connected-sum-monoid-of-smooth-homotopy-four-spheres-December-4-2026/README.md) | no | [main.tex](../../../../preprints/The-connected-sum-monoid-of-smooth-homotopy-four-spheres-December-4-2026/build/main.tex) | — |
| [`The-exact-Yamabe-invariant-of-an-exotic-four-sphere-December-4-2026`](../../../../preprints/The-exact-Yamabe-invariant-of-an-exotic-four-sphere-December-4-2026/) | [paper.pdf](../../../../preprints/The-exact-Yamabe-invariant-of-an-exotic-four-sphere-December-4-2026/paper.pdf) | [build/](../../../../preprints/The-exact-Yamabe-invariant-of-an-exotic-four-sphere-December-4-2026/build/) | [README.md](../../../../preprints/The-exact-Yamabe-invariant-of-an-exotic-four-sphere-December-4-2026/README.md) | yes | [main.tex](../../../../preprints/The-exact-Yamabe-invariant-of-an-exotic-four-sphere-December-4-2026/build/main.tex) | — |

## Lean

| Config | Declaration | File | Module dir |
|---|---|---|---|
| [SmoothPoincare](../../../../lean/ComparatorChallenges/SmoothPoincare.json) | `OAI.Geometry.SmoothPoincare.smooth_dimension_four_false` | [SmoothPoincare.lean](../../../../lean/OAI/Geometry/SmoothPoincare.lean) | [`OAI/Geometry`](../../../../lean/OAI/Geometry/) |

The release ships no manuscript→Lean edge (`notes/development/index-design.md`): `sources:` and `main_results:` are two flat lists that nothing joins, so the table above is a family-level link and the formalized count above is a manuscript-level flag.

## Comparator configs

| Config | Statement | Solution | Theorems | Definitions | nanoda | In `main_results` |
|---|---|---|---|---|---|---|
| `SmoothPoincare` | [.json](../../../../lean/ComparatorChallenges/SmoothPoincare.json) | [.lean](../../../../lean/ComparatorChallenges/SmoothPoincare.lean) | 1 | 0 | no | yes |

## Verification bundles

No `verification/` bundle ships with this family's manuscripts.

## Abstract (`overview.tex`, verbatim)

The smooth four-dimensional Poincaré conjecture is false. Khovanov homology detects exotic four-spheres that require both one- and three-handles in every handle decomposition. It also detects a smoothly knotted two-sphere in standard $S^4$ with infinite cyclic knot group. Nonabelian monopole degrees give infinitely many pairwise nondiffeomorphic smoothings of $S^4$ with Yamabe invariant at most $-8\sqrt{2}\,\pi$. One has invariant exactly $-8\sqrt{2}\,\pi$, attained by no conformal class. This sphere generates a free cyclic submonoid of the connected-sum monoid of oriented smooth homotopy four-spheres. The full monoid is not finitely generated. In one infinite family, sums with no index in common are nondiffeomorphic unless both are empty, even when repetitions are allowed and orientations are forgotten.

