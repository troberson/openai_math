# 380 — Strongly polynomial-time linear programming

|  |  |
|---|---|
| Discipline | [Theoretical computer science](../disciplines/theoretical-computer-science.md) |
| Tier | T3 |
| Manuscripts | 2 (2 formalized at source level) |
| Scope note | [`lean/docs/380.md`](../../../../lean/docs/380.md) |
| Comparator configs | 2 (2 with a `main_results` declaration) |
| Reasoning trace | — |
| Verification bundles | 0 |
| Cited by / cites | 0 in · 0 out |
| Claim shapes | counterexample, bound, uniform |
| Topics | [graph-theory](../topics/graph-theory.md) · [algorithms](../topics/algorithms.md) · [convex-geometry](../topics/convex-geometry.md) · [convex-optimization](../topics/convex-optimization.md) |
| Companion families | — |
| Summary page | — |

## Manuscripts

| Dir | PDF | LaTeX tree | README | Formalized | Main file | Verification |
|---|---|---|---|---|---|---|
| [`Strongly-polynomial-linear-programming-November-24-2026`](../../../../preprints/Strongly-polynomial-linear-programming-November-24-2026/) | [paper.pdf](../../../../preprints/Strongly-polynomial-linear-programming-November-24-2026/paper.pdf) | [build/](../../../../preprints/Strongly-polynomial-linear-programming-November-24-2026/build/) | [README.md](../../../../preprints/Strongly-polynomial-linear-programming-November-24-2026/README.md) | yes | [main.tex](../../../../preprints/Strongly-polynomial-linear-programming-November-24-2026/build/main.tex) | — |
| [`Superpolynomial-graph-diameter-of-simple-polytopes-November-24-2026`](../../../../preprints/Superpolynomial-graph-diameter-of-simple-polytopes-November-24-2026/) | [paper.pdf](../../../../preprints/Superpolynomial-graph-diameter-of-simple-polytopes-November-24-2026/paper.pdf) | [build/](../../../../preprints/Superpolynomial-graph-diameter-of-simple-polytopes-November-24-2026/build/) | [README.md](../../../../preprints/Superpolynomial-graph-diameter-of-simple-polytopes-November-24-2026/README.md) | yes | [main.tex](../../../../preprints/Superpolynomial-graph-diameter-of-simple-polytopes-November-24-2026/build/main.tex) | — |

## Lean

| Config | Declaration | File | Module dir |
|---|---|---|---|
| [Hirsch](../../../../lean/ComparatorChallenges/Hirsch.json) | `OAI.Geometry.Hirsch.graph_diameter_beats_polynomials` | [Main.lean](../../../../lean/OAI/Geometry/Hirsch/Main.lean) | [`OAI/Geometry/Hirsch`](../../../../lean/OAI/Geometry/Hirsch/) |
| [Hirsch](../../../../lean/ComparatorChallenges/Hirsch.json) | `OAI.Geometry.Hirsch.main` | [Main.lean](../../../../lean/OAI/Geometry/Hirsch/Main.lean) | [`OAI/Geometry/Hirsch`](../../../../lean/OAI/Geometry/Hirsch/) |
| [Hirsch](../../../../lean/ComparatorChallenges/Hirsch.json) | `OAI.Geometry.Hirsch.not_polynomialHirsch` | [Main.lean](../../../../lean/OAI/Geometry/Hirsch/Main.lean) | [`OAI/Geometry/Hirsch`](../../../../lean/OAI/Geometry/Hirsch/) |
| [Hirsch](../../../../lean/ComparatorChallenges/Hirsch.json) | `OAI.Geometry.Hirsch.superpolynomial_graph_diameter` | [Main.lean](../../../../lean/OAI/Geometry/Hirsch/Main.lean) | [`OAI/Geometry/Hirsch`](../../../../lean/OAI/Geometry/Hirsch/) |
| [Hirsch](../../../../lean/ComparatorChallenges/Hirsch.json) | `OAI.Geometry.Hirsch.theorem_1_1` | [Main.lean](../../../../lean/OAI/Geometry/Hirsch/Main.lean) | [`OAI/Geometry/Hirsch`](../../../../lean/OAI/Geometry/Hirsch/) |
| [Hirsch](../../../../lean/ComparatorChallenges/Hirsch.json) | `OAI.Geometry.Hirsch.theorem_1_2` | [Main.lean](../../../../lean/OAI/Geometry/Hirsch/Main.lean) | [`OAI/Geometry/Hirsch`](../../../../lean/OAI/Geometry/Hirsch/) |
| [LinearProgramming](../../../../lean/ComparatorChallenges/LinearProgramming.json) | `OAI.Optimization.LinearProgramming.strongly_polynomial_feasibility` | [Feasibility.lean](../../../../lean/OAI/Optimization/LinearProgramming/Feasibility.lean) | [`OAI/Optimization/LinearProgramming`](../../../../lean/OAI/Optimization/LinearProgramming/) |
| [LinearProgramming](../../../../lean/ComparatorChallenges/LinearProgramming.json) | `OAI.Optimization.LinearProgramming.strongly_polynomial_optimization` | [Optimization.lean](../../../../lean/OAI/Optimization/LinearProgramming/Optimization.lean) | [`OAI/Optimization/LinearProgramming`](../../../../lean/OAI/Optimization/LinearProgramming/) |

The release ships no manuscript→Lean edge (`notes/development/index-design.md`): `sources:` and `main_results:` are two flat lists that nothing joins, so the table above is a family-level link and the formalized count above is a manuscript-level flag.

## Comparator configs

| Config | Statement | Solution | Theorems | Definitions | nanoda | In `main_results` |
|---|---|---|---|---|---|---|
| `Hirsch` | [.json](../../../../lean/ComparatorChallenges/Hirsch.json) | [.lean](../../../../lean/ComparatorChallenges/Hirsch.lean) | 6 | 0 | no | yes |
| `LinearProgramming` | [.json](../../../../lean/ComparatorChallenges/LinearProgramming.json) | [.lean](../../../../lean/ComparatorChallenges/LinearProgramming.lean) | 2 | 0 | no | yes |

## Verification bundles

No `verification/` bundle ships with this family's manuscripts.

## Abstract (`overview.tex`, verbatim)

A deterministic algorithm solves linear programs with arbitrary real coefficients in a number of steps polynomial in the numbers of variables and constraints, answering Smale's ninth problem. Bounded simple rational polytopes can have graph diameter superpolynomial in their facet count, refuting the polynomial Hirsch conjecture. For any prescribed subpolynomial bound on face dimension, the examples can be chosen so that even moves across such faces require superpolynomially many steps.

