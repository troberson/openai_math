# 109 — Integer multiplication below $n\log n$

|  |  |
|---|---|
| Discipline | [Theoretical computer science](../disciplines/theoretical-computer-science.md) |
| Tier | T3 |
| Manuscripts | 1 (0 formalized at source level) |
| Scope note | [`lean/docs/109.md`](../../../../lean/docs/109.md) |
| Comparator configs | 2 (2 with a `main_results` declaration) |
| Reasoning trace | — |
| Verification bundles | 0 |
| Cited by / cites | 3 in · 1 out |
| Claim shapes | resolution, counterexample |
| Topics | [algorithms](../topics/algorithms.md) · [computability](../topics/computability.md) |
| Companion families | — |
| Summary page | [109-integer-multiplication-below-n-n.md](../../../../notes/gen/summaries/109-integer-multiplication-below-n-n.md) |

## Manuscripts

| Dir | PDF | LaTeX tree | README | Formalized | Main file | Verification |
|---|---|---|---|---|---|---|
| [`Integer-multiplication-below-n-log-n-September-23-2026`](../../../../preprints/Integer-multiplication-below-n-log-n-September-23-2026/) | [paper.pdf](../../../../preprints/Integer-multiplication-below-n-log-n-September-23-2026/paper.pdf) | [build/](../../../../preprints/Integer-multiplication-below-n-log-n-September-23-2026/build/) | [README.md](../../../../preprints/Integer-multiplication-below-n-log-n-September-23-2026/README.md) | no | [main.tex](../../../../preprints/Integer-multiplication-below-n-log-n-September-23-2026/build/main.tex) | — |

## Lean

| Config | Declaration | File | Module dir |
|---|---|---|---|
| [MultitapeWeakETH](../../../../lean/ComparatorChallenges/MultitapeWeakETH.json) | `OAI.Computability.MultitapeWeakETH.main_of_weakETH` | [Main.lean](../../../../lean/OAI/Computability/MultitapeWeakETH/Main.lean) | [`OAI/Computability/MultitapeWeakETH`](../../../../lean/OAI/Computability/MultitapeWeakETH/) |
| [MultitapeWeakETH](../../../../lean/ComparatorChallenges/MultitapeWeakETH.json) | `OAI.Computability.MultitapeWeakETH.optimal_exponent_of_weakETH` | [NearRoot.lean](../../../../lean/OAI/Computability/MultitapeWeakETH/NearRoot.lean) | [`OAI/Computability/MultitapeWeakETH`](../../../../lean/OAI/Computability/MultitapeWeakETH/) |
| [NearSquareRootMultiplication](../../../../lean/ComparatorChallenges/NearSquareRootMultiplication.json) | `OAI.Computability.IntegerMultiplication.sub_nlogn_integer_multiplication` | [Main.lean](../../../../lean/OAI/Computability/IntegerMultiplication/Main.lean) | [`OAI/Computability/IntegerMultiplication`](../../../../lean/OAI/Computability/IntegerMultiplication/) |
| [NearSquareRootMultiplication](../../../../lean/ComparatorChallenges/NearSquareRootMultiplication.json) | `OAI.Computability.NearSquareRoot.uniformIntegerMultiplication` | [Main.lean](../../../../lean/OAI/Computability/NearSquareRoot/Main.lean) | [`OAI/Computability/NearSquareRoot`](../../../../lean/OAI/Computability/NearSquareRoot/) |

The release ships no manuscript→Lean edge (`notes/development/index-design.md`): `sources:` and `main_results:` are two flat lists that nothing joins, so the table above is a family-level link and the formalized count above is a manuscript-level flag.

## Comparator configs

| Config | Statement | Solution | Theorems | Definitions | nanoda | In `main_results` |
|---|---|---|---|---|---|---|
| `MultitapeWeakETH` | [.json](../../../../lean/ComparatorChallenges/MultitapeWeakETH.json) | [.lean](../../../../lean/ComparatorChallenges/MultitapeWeakETH.lean) | 2 | 0 | no | yes |
| `NearSquareRootMultiplication` | [.json](../../../../lean/ComparatorChallenges/NearSquareRootMultiplication.json) | [.lean](../../../../lean/ComparatorChallenges/NearSquareRootMultiplication.lean) | 2 | 0 | no | yes |

## Verification bundles

No `verification/` bundle ships with this family's manuscripts.

## Abstract (`overview.tex`, verbatim)

Multiplies two $n$-bit integers exactly at every input length in deterministic worst-case time $O(n(\log n)^{1-\kappa})$, with $\kappa=2^{-182}$, on one fixed finite-alphabet Turing machine with finitely many one-dimensional tapes. This disproves the Sch\"onhage--Strassen $n\log n$ optimality conjecture in the ordinary multitape bit model.

