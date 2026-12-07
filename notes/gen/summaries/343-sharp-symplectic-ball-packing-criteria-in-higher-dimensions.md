[Notes](../../README.md) / [Summaries](README.md) / [Differential geometry](../index/disciplines/differential-geometry.md) / [Family 343](../index/differential-geometry/343-sharp-symplectic-ball-packing-criteria-in-higher-dimensions.md)

# 343 — Sharp symplectic ball-packing criteria in higher dimensions

[Index page](../index/differential-geometry/343-sharp-symplectic-ball-packing-criteria-in-higher-dimensions.md)

## Original CONTENTS.md summary

[S1:8329] (family entry):

> **343. Symplectic ball packing in higher dimensions.** Resolves the Siegel–Yao conjecture for arbitrary capacities in every dimension $`2n\ge6`$. Finitely many closed symplectic balls of capacities $`R_1,\ldots,R_k`$ embed disjointly into an open ball of capacity $`R`$ exactly when $`\sum_i R_i^n<R^n`$ and $`R_i+R_j<R`$ for every distinct pair $`i, j`$.

[S2:792] carries the `\resultentry` with the single manuscript.
The scope note [S4:9] states the formalized criterion:

> The formalization proves Siegel and Yao's ball-packing criterion in every symplectic dimension $`2n`$ with $`n\ge3`$. For $`k\ge1`$ closed standard balls of positive capacities $`R_1,\ldots,R_k`$, disjoint symplectic embeddings into the interior of a ball of capacity $`R`$ exist exactly when $`\sum_i R_i^n<R^n`$ and $`R_i+R_j<R`$ for all $`i\ne j`$. Capacity is $`\pi`$ times squared Euclidean radius, and each embedding is defined on a neighborhood of its closed source ball. The linked statements include both the full equivalence and the necessity direction. [S4:9–11]

## Undergraduate summary

In **symplectic geometry**, a branch of geometry that studies
"phase spaces" from physics, there is a kind of rigidity that Euclidean
geometry lacks. You cannot freely squash and stretch a symplectic
space the way you can a rubber sheet — there are **symplectic
invariants** that are preserved.

A **symplectic ball** is a ball in this phase-space geometry. The
**ball-packing problem** asks: how many balls of given sizes can you
fit inside a bigger ball without them overlapping? In the symplectic
world, the answer is not just "do the volumes fit" — there is an extra
constraint.

The **Siegel–Yao conjecture** proposed the exact condition: a
collection of closed symplectic balls of capacities $`R_1,\ldots,R_k`$
fits inside a ball of capacity $`R`$ if and only if (1) the sum of their
$`n`$th powers is less than $`R^n`$ (a volume condition), and (2) no pair
of balls has capacities summing to more than $`R`$ (a pairwise
condition). The answer here is **yes** — in every dimension $`2n
\ge 6`$.

## Graduate summary

**Main theorem (formalized in part)** [S3:26–36, S2:786, S4:9].
For all integers $`n \ge 3`$ and $`k \ge 1`$ and all positive real
capacities $`R_1, \ldots, R_k`$, the closed standard symplectic
$`2n`$-balls of these capacities embed disjointly into the interior of
a ball of capacity $`R > 0`$ if and only if
$`\sum_{i=1}^k R_i^n < R^n`$ and $`R_i + R_j < R`$ for all
$`i \ne j`$. Capacity is $`\pi`$ times the squared Euclidean radius,
and each embedding is defined on a neighborhood of its closed source
ball. This proves Siegel and Yao's Conjecture A.

**The two formalized statements** [S4:9, S5, S6].
The scope note selects two statements. The main one [S4:9] is the
full equivalence: disjoint symplectic embeddings exist **exactly
when** the volume and pairwise capacity inequalities hold. The second
[S4:9] is the **necessity** direction: if disjoint embeddings exist,
then the inequalities must hold. The two comparator stubs correspond:
`BallPacking.lean` (43 lines) states
`theorem main_theorem` [S5:36] with the `sorry` at [S5:39];
`BallPackingNecessity.lean` (45 lines) states
`theorem packing_necessity` [S6:38] with the `sorry` at [S6:41].

## History of the conjecture

The **Siegel–Yao ball-packing conjecture** (Conjecture A) is a
central conjecture in higher-dimensional symplectic topology,
proposed by Siegel and Yao in the 2010s–2020s. It asks for a sharp
criterion for when a collection of symplectic balls fits inside a
larger ball, in dimensions $`2n \ge 6`$.

The problem is significant because symplectic ball packing is one of
the key "rigidity" phenomena in symplectic geometry: unlike Euclidean
geometry, where ball packing is governed by volume alone, symplectic
packing has extra obstructions. The **Gromov non-squeezing theorem**
(1985) established the first such obstruction in dimension 4. The
higher-dimensional case ($`2n \ge 6`$) was the open problem.

The present result resolves the conjecture in every dimension
$`2n \ge 6`$ with the criterion being the conjunction of a volume
condition ($`\sum R_i^n < R^n`$) and a pairwise condition
($`R_i + R_j < R`$ for all $`i \ne j`$). The proof draws on
symplectic comparison techniques, surface constructions, and a
six-dimensional reduction (the manuscript's section titles).

**Prior (my training data, not this repo).** The Siegel–Yao
ball-packing conjecture in higher dimensions is a genuine open
problem in symplectic topology as of my training cutoff. The specific
construction (surface reduction, six-dimensional case, and the
general $`n \ge 3`$ extension) is the novel contribution claimed
here. I cannot verify the symplectic analysis independently from
training alone.

## Consequences

- **Siegel and Yao's Conjecture A is resolved in every dimension
  $`2n \ge 6`$** [S3:26–36, S2:786, S4:9]: the exact ball-packing
  criterion is the volume condition plus the pairwise capacity
  condition.
- **The criterion is an iff, not just a sufficient condition**
  [S4:9, S5, S6]: both the sufficiency (the inequalities imply
  packability) and the necessity (packability implies the
  inequalities) are proved.
- **Arbitrary capacities** [S3:26–36]: the criterion holds for
  positive real capacities, not just special discrete values.
- **Embeddings on a neighborhood** [S4:9]: each embedding is
  defined on a neighborhood of its closed source ball, a
  regularity condition stronger than pointwise embedding.

## Section skeleton

One manuscript [S3:26–36]. Root `build/main.tex` (49 lines;
`\documentclass` at [S3:2], title at [S3:21], date at [S3:23],
abstract at [S3:26–36]). Seven `input` section files under
`sections/`: `introduction`, `comparison`, `surface`, `geometry`,
`applications`, `sixdim`, `conclusion`. A `bibliography`
input. **No verification bundle.**

## Comparison with the formalized statement

The release formalizes this family at tier **T2** with a scope note
[S4:9–11], two comparator stubs [S5, S6], and **no** `main_results` entry
and **no** OAI tree. The T2 shape is "scope note and comparator stubs
present, no proved OAI tree and no `main_results` entry."

The scope note [S4:9] selects two statements. The main one is the
full equivalence (Siegel and Yao's criterion): disjoint symplectic
embeddings of closed standard balls of capacities
$`R_1, \ldots, R_k`$ into the interior of a ball of capacity $`R`$
exist exactly when $`\sum_i R_i^n < R^n`$ and $`R_i + R_j < R`$
for all $`i \ne j`$, in every symplectic dimension $`2n`$ with
$`n \ge 3`$. The second is the necessity direction.

The two comparator stubs each carry 1 `sorry`.
`BallPacking.lean` (43 lines) states
`theorem main_theorem` [S5:36] with the `sorry` at [S5:39].
`BallPackingNecessity.lean` (45 lines) states
`theorem packing_necessity` [S6:38] with the `sorry` at [S6:41].
Neither comparator config carries a `main_results` entry, and no
proved OAI tree exists under `lean/OAI/` for this family. The reading
is of source text only.

## Coverage

The ledger row `fam=343` [S7] records the tier and the counts:
`tier=T2`, `paps=1`, `paps_form=0`, `chal=2`, `mainres=0`,
`scope_note=1`, `scope_chars=545`, `verification=0`, `trace=`. The T2
shape is "scope note and comparator stubs present, no `main_results`
entry, no proved OAI tree." The two comparator stubs together carry 2
`sorry`. The shape flags are `shapes=resolution|uniform`,
`resolves_named=1`, `counterex_broad=0`, `covmd=0` — a
resolution family (the Siegel–Yao conjecture is resolved), with a
named conjecture in the title, with no counterexample and no coverage
document in the manuscript directory. Note `paps_form=0`: the scope
note names the manuscript, but the manuscript does not appear in
`formalization.yaml`'s `sources:` list (there is no `main_results`
entry), so the per-manuscript formalized flag stays 0 even at tier T2.

## Sources

| # | File | Lines | Role |
| --- | --- | --- | --- |
| S1 | [`CONTENTS.md`](../../../CONTENTS.md) | 9323 | the release's catalog — family entry [S1:8329] |
| S2 | [`overview.tex`](../../../overview.tex) | 867 | the release's `\resultentry` list — 343 at [S2:792] |
| S3 | [`preprints/Symplectic-Ball-Packings-in-Higher-Dimensions-September-23-2026/build/main.tex`](../../../preprints/Symplectic-Ball-Packings-in-Higher-Dimensions-September-23-2026/build/main.tex) | 50 | the `\documentclass` root — title [S3:21], date [S3:23], abstract [S3:26–36] |
| S4 | [`lean/docs/343.md`](../../../lean/docs/343.md) | 18 | scope note — Scope at [S4:9], comparator links at [S4:15–17] |
| S5 | [`lean/ComparatorChallenges/BallPacking.lean`](../../../lean/ComparatorChallenges/BallPacking.lean) | 43 | comparator stub 1 (exact criterion) — 43 lines, 1 `sorry` |
| S6 | [`lean/ComparatorChallenges/BallPackingNecessity.lean`](../../../lean/ComparatorChallenges/BallPackingNecessity.lean) | 45 | comparator stub 2 (necessity direction) — 45 lines, 1 `sorry` |
| S7 | [`notes/gen/tables/catalog.tsv`](../../../notes/gen/tables/catalog.tsv) | 377 | the ledger row `fam=343`; regenerate with `python3 notes/scripts/build_catalog.py`. Ours, not in the release |
