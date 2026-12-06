# 130 — Fourier transforms below $n\log n$

|  |  |
|---|---|
| Discipline | [Theoretical computer science](../disciplines/theoretical-computer-science.md) |
| Tier | T3 |
| Manuscripts | 2 (2 formalized at source level) |
| Scope note | [`lean/docs/130.md`](../../../../lean/docs/130.md) |
| Comparator configs | 2 (2 with a `main_results` declaration) |
| Reasoning trace | — |
| Verification bundles | 0 |
| Cited by / cites | 7 in · 3 out |
| Claim shapes | uniform |
| Topics | [algebraic-geometry](../topics/algebraic-geometry.md) · [complexity-theory](../topics/complexity-theory.md) · [algorithms](../topics/algorithms.md) · [computability](../topics/computability.md) · [harmonic-analysis](../topics/harmonic-analysis.md) · [primes](../topics/primes.md) |
| Companion families | — |
| Summary page | [130-fourier-transforms-below-n-n.md](../../../../notes/gen/summaries/130-fourier-transforms-below-n-n.md) |

## Manuscripts

| Dir | PDF | LaTeX tree | README | Formalized | Main file | Verification |
|---|---|---|---|---|---|---|
| [`An-explicit-power-saving-for-the-exact-discrete-Fourier-transform-September-25-2026`](../../../../preprints/An-explicit-power-saving-for-the-exact-discrete-Fourier-transform-September-25-2026/) | [main.pdf](../../../../preprints/An-explicit-power-saving-for-the-exact-discrete-Fourier-transform-September-25-2026/main.pdf) | [build/](../../../../preprints/An-explicit-power-saving-for-the-exact-discrete-Fourier-transform-September-25-2026/build/) | [README.md](../../../../preprints/An-explicit-power-saving-for-the-exact-discrete-Fourier-transform-September-25-2026/README.md) | yes | [main.tex](../../../../preprints/An-explicit-power-saving-for-the-exact-discrete-Fourier-transform-September-25-2026/build/main.tex) | — |
| [`Finite-tensor-savings-and-exact-Fourier-circuits-September-25-2026`](../../../../preprints/Finite-tensor-savings-and-exact-Fourier-circuits-September-25-2026/) | [main.pdf](../../../../preprints/Finite-tensor-savings-and-exact-Fourier-circuits-September-25-2026/main.pdf) | [build/](../../../../preprints/Finite-tensor-savings-and-exact-Fourier-circuits-September-25-2026/build/) | [README.md](../../../../preprints/Finite-tensor-savings-and-exact-Fourier-circuits-September-25-2026/README.md) | yes | [main.tex](../../../../preprints/Finite-tensor-savings-and-exact-Fourier-circuits-September-25-2026/build/main.tex) | — |

## Lean

| Config | Declaration | File | Module dir |
|---|---|---|---|
| [ExactFourier](../../../../lean/ComparatorChallenges/ExactFourier.json) | `OAI.ExactFourier.main_theorem` | [Main.lean](../../../../lean/OAI/Computability/FourierCircuit/Main.lean) | [`OAI/Computability/FourierCircuit`](../../../../lean/OAI/Computability/FourierCircuit/) |
| [ExactFourier](../../../../lean/ComparatorChallenges/ExactFourier.json) | `OAI.LinearAlgebra.FiniteFourier.batchedFourierComplexity` | [BatchedTheorem.lean](../../../../lean/OAI/LinearAlgebra/FiniteFourier/BatchedTheorem.lean) | [`OAI/LinearAlgebra/FiniteFourier`](../../../../lean/OAI/LinearAlgebra/FiniteFourier/) |
| [ExactFourier](../../../../lean/ComparatorChallenges/ExactFourier.json) | `OAI.LinearAlgebra.FiniteFourier.fourierComplexity` | [Main.lean](../../../../lean/OAI/LinearAlgebra/FiniteFourier/Main.lean) | [`OAI/LinearAlgebra/FiniteFourier`](../../../../lean/OAI/LinearAlgebra/FiniteFourier/) |
| [UniformFourier](../../../../lean/ComparatorChallenges/UniformFourier.json) | `OAI.PowerSaving.convolution_main` | [Main.lean](../../../../lean/OAI/Computability/FourierTransform/Main.lean) | [`OAI/Computability/FourierTransform`](../../../../lean/OAI/Computability/FourierTransform/) |
| [UniformFourier](../../../../lean/ComparatorChallenges/UniformFourier.json) | `OAI.PowerSaving.transform_main` | [Main.lean](../../../../lean/OAI/Computability/FourierTransform/Main.lean) | [`OAI/Computability/FourierTransform`](../../../../lean/OAI/Computability/FourierTransform/) |

The release ships no manuscript→Lean edge (`notes/development/index-design.md`): `sources:` and `main_results:` are two flat lists that nothing joins, so the table above is a family-level link and the formalized count above is a manuscript-level flag.

## Comparator configs

| Config | Statement | Solution | Theorems | Definitions | nanoda | In `main_results` |
|---|---|---|---|---|---|---|
| `ExactFourier` | [.json](../../../../lean/ComparatorChallenges/ExactFourier.json) | [.lean](../../../../lean/ComparatorChallenges/ExactFourier.lean) | 3 | 0 | no | yes |
| `UniformFourier` | [.json](../../../../lean/ComparatorChallenges/UniformFourier.json) | [.lean](../../../../lean/ComparatorChallenges/UniformFourier.lean) | 2 | 0 | no | yes |

## Verification bundles

No `verification/` bundle ships with this family's manuscripts.

## Abstract (`overview.tex`, verbatim)

Gives a deterministic length-$n$ discrete Fourier transform algorithm using $O(n(\log n)^{1-\delta})$ operations for every $n$, with explicit $\delta=10^{-13}$. The model uses exact complex arithmetic, unrestricted coefficients and a supplied root of unity, and counts scalar preparation and logarithmic-word indexing.

