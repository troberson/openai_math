# What the dependency record implies about automated formalization

Measured 2026-10-07 from three sources only: `notes/gen/tables/formalization-deps.tsv` (53 rows, 8 fields),
`lean/lakefile.lean` (380 lines), and `lean/patches/` (27 `*-lean4341.patch` files plus `README.md`).
No `lake`, `lean`, `lake exe cache get`, or comparator run, and **no build was attempted** — every pin
below is a declared pin, and every patch below is an asserted-applicable patch, not a verified one.
Quote each number with the rule that yields it.

## The record is a pinned, patched, toolchain-converged tree

| Fact | Measured | Anchor |
|---|---|---|
| `require … from git "url" @ "commit"` declarations | **35**, every one pinned to a **40-char** commit | `lean/lakefile.lean:11`–`:100` |
| Patch files | **27**, **161,077** lines, **759** `diff --git` file hunks | `lean/patches/` |
| Declared libraries with **no** patch | **8** | `notes/gen/tables/formalization-deps.tsv` |
| Patches that rewrite the dependency's `lean-toolchain` | **22 of 27** | `lean/patches/*.patch` |
| Patches that rewrite the dependency's `lakefile.*` | **23 of 27** | `lean/patches/*.patch` |
| Distinct toolchain versions the patches migrate **from** | **8**, all migrating **to** `v4.34.1` | `lean/patches/*.patch` |
| Release toolchain | `leanprover/lean4:v4.34.1` | `lean/lean-toolchain:1` |
| Toolchain pinned by the package, not by the environment | `fixedToolchain := true` | `lean/lakefile.lean:8` |

The 27 patch filenames all end `-lean4341.patch`, and the name is built by code, not chosen by hand:

> `lean/lakefile.lean:237:   let patch := root / "patches" / s!"{label}-lean4341.patch"`

so a library's compatibility patch is keyed to the toolchain version in its filename. The 22 toolchain
hunks move 8 distinct upstream versions onto the release's own: `v4.32.0` ×13, `v4.34.0` ×3, and one
each of `v4.18.0`, `v4.21.0`, `v4.29.0`, `v4.32.2`, `v4.33.0-rc2`, `v4.34.0-rc2`. The single patch
with no toolchain hunk is `rellich-kondrachov-lean4341.patch`.

**What that implies.** A 191,168-file agent-generated Lean tree does not sit on the published
ecosystem. It sits on 35 pinned commits plus 161,077 lines of release-specific edits to 27 of them,
22 of which have had their toolchain rewritten to match. The compatibility layer is 0.8 lines of patch
per source file in the tree it supports. Upstream is consumed as a starting point, not as a dependency.

## Drift is a build error, not a silent event

`planDependencyPatch` (`lean/lakefile.lean:230`) runs six checks before it will touch a checkout, and
each failure is a hard error:

| Check | Anchor | Error text |
|---|---|---|
| The dependency is a Git dependency pinned to a commit | `:232`–`:233` | `compatibility patches require a Git dependency pinned to a commit.` |
| The revision is 40 chars of lowercase hex | `:234`–`:236` | `expected a full lowercase Git commit, got {revision}.` |
| The patch file exists | `:238`–`:239` | `Missing compatibility patch: {patch}` |
| The checkout's `HEAD` equals the pinned revision | `:244`–`:246` | `expected commit {revision}, got {head.stdout}` |
| The checkout's `origin` URL equals the declared URL | `:247`–`:249` | `expected origin {url}, got {origin.stdout}` |
| The patch applies forward **or** reverses cleanly | `:250`–`:256` | `compatibility patch conflicts with local changes.` |

The last one is the interesting pair: the reverse check runs first (`:250`), the forward check next
(`:253`) — both through the same `checkPatch` helper (`:213`–`:215`) — and a checkout that is
neither patched nor patchable is an error naming both stderr streams (`:256`–`:257`). A dependency
that has drifted — a moved HEAD, a different remote, a hand-edit in the working tree — cannot be
silently absorbed. `post_update` re-runs the same plan after resolution and fails if the patch is no
longer applied:

> `lean/lakefile.lean:335:     | _ => error s!"{label}: compatibility patch was lost during dependency resolution."`

**What that implies.** The release treats its upstream tree as a reproducible artifact, not as a cache.
For an agent-generated formalization program, the binding constraint is not only "does the proof
elaborate" but "is the ecosystem it elaborates against the same one yesterday's proof ran against",
and this lakefile makes that a checked property with named failure modes.

## The tree is materialized by the build, not fetched into a cache

When a pinned checkout is absent, `preparePatchedDependencies` builds it itself
(`lean/lakefile.lean:268`): a staging directory built from `s!".{plan.label}-bootstrap-{pid}-{stamp}"`
(`:284`),
a git clone with `--no-checkout` (`:287`–`:288`), a detached checkout at the pinned revision
(`:292`), a `rev-parse` re-verification of `HEAD` against the pin (`:295`–`:297`), the patch applied
in the staging tree (`:298`), then `IO.FS.rename` into `.lake/packages/<label>` (`:299`) with
`removeDirAll` on the staging path in a `finally` (`:301`–`:303`). The patch is applied *before* the
tree becomes the package directory, and the checkout is detached at the pinned commit rather than
tracking a branch.

Both phases are two-pass: plan everything, then change anything.

> `lean/lakefile.lean:270:   -- Check all existing checkouts before changing any of them.`
> `lean/lakefile.lean:337:   -- Preflight every dependency before changing any of them.`

**What that implies.** No partial-patch state is reachable: a dependency is patched and verified
(`applyDependencyPatch` applies, then re-checks `--reverse`: `:259`–`:265`), or the build stops. That
is the property a large unattended formalization effort needs, because the failure mode it prevents is
a half-patched library — the state in which an agent's proof stops compiling for reasons that are not
in its own source.

## Two patch phases, and why the earlier one exists

| Phase | Anchor | Libraries | Patch lines |
|---|---|---|---|
| Pre-resolution (`run_cmd`) | `lean/lakefile.lean:205`–`:208`, driven at `:315`–`:319` | **11** | **6,658** |
| `post_update` preflight | `lean/lakefile.lean:339`–`:342` | **16** | **154,419** |

The two sets are **disjoint** and their union is **exactly** the 27 patched libraries — every patch
file on disk is named by one of the two arrays, and neither array names a library without a patch.

The 11 pre-resolution libraries are **exactly** the 11 declared libraries whose URL is under
`github.com/lana-agents/`. The reason that phase exists is the comment above the `run_cmd`:

> ``lean/lakefile.lean:306: -- Configuration elaboration precedes dependency resolution, unlike `post_update`.``

A dependency's own configuration is elaborated as part of resolution, so a library whose manifest
picks a different mathlib has already voted before `post_update` runs. Patching before resolution is
how the release overrules that vote for the 11 libraries it controls the source of. The same
mechanism, applied by hand to a third-party library, is visible in the AINTLIB patch:

> `lean/patches/AINTLIB-lean4341.patch:9: -rev = "e4b72ca0d01c"     # daily steady-state bump 2026-08-25, toolchain v4.34.0-rc2`
> `lean/patches/AINTLIB-lean4341.patch:10: +rev = "d13f23b723b8a846827a245b89c10fc7d3f11612"     # Zauner compatibility: Lean/Mathlib v4.34.1`

The added revision is the mathlib pin OAI declares at `lean/lakefile.lean:99` and the manifest
resolves. The removed line carries upstream's own provenance — a dated "steady-state bump" onto
`v4.34.0-rc2` — so the patch is not fixing a broken pin; it is overwriting a current one.

## Ordering is used as a pin mechanism

> `lean/lakefile.lean:85: -- Declare shared dependencies last: Lake resolves later requirements first.`
> `lean/lakefile.lean:86: -- These pins override the older versions in the upstream packages' manifests.`

The block those comments introduce is **7** requires (`lean/lakefile.lean:87`–`:100`):
PrimeNumberTheoremAnd, leancert, LeanArchitect, PrimeCert, `«doc-gen4»`, checkdecls, mathlib. **6 of
those 7 ship no patch** — all except PrimeNumberTheoremAnd. The shared layer is pinned clean; the
mathematics layer is pinned *and* patched.

**What that implies.** One mathlib across 35 pinned third-party trees is not achieved by asking
upstream to agree. It is achieved by last-wins ordering plus 22 patches that rewrite each
dependency's own toolchain, plus patches that rewrite a dependency's own mathlib revision. The
release's mathlib version is imposed on the ecosystem, 22 times.

## Patch size tracks upstream surgery, not use

Direct imports come from `notes/gen/tables/formalization-deps.tsv` (`direct_imports`, measured over
`lean/OAI/**/*.lean`); patch lines are the file's line count. The table is all **27** declared
libraries with a patch, ordered by patch lines.

| Library | Direct imports | Patch lines |
|---|---|---|
| PrimeNumberTheoremAnd | 244 | 39,904 |
| ClassFieldTheory | 4 | 31,757 |
| StrongPNT | 12 | 26,284 |
| AINTLIB | **0** | 23,288 |
| gromov | 2 | 18,638 |
| carleson | **0** | 4,374 |
| Zeta3Irrational | **0** | 3,240 |
| rellich-kondrachov | 9 | 2,697 |
| schoenflies-lean | 2 | 2,575 |
| oka | **0** | 2,014 |
| iut | **0** | 1,164 |
| orbicurve-cores | **0** | 695 |
| elliptic-curves | **0** | 668 |
| lemmata | **0** | 650 |
| fixed-point-theorems | 4 | 640 |
| heights | **0** | 494 |
| pi1 | **0** | 418 |
| belyi | **0** | 408 |
| tempered-fundamental-groups | **0** | 272 |
| formal-schemes | **0** | 193 |
| genl | **0** | 189 |
| HexBareiss | **0** | 180 |
| tate-curves-theta | **0** | 143 |
| AbsorptionCutoff | 1 | 111 |
| complexitylib | **0** | 43 |
| SphereEversion | 2 | 21 |
| cslib | **0** | 17 |

Median patch lines: **2,575** for declared libraries with any direct import, **232** for declared
libraries with none. The largest patch in the release, PrimeNumberTheoremAnd at 39,904 lines, sits
beside the largest import count, mathlib at 74,603 — and mathlib itself ships **no** patch. The
largest patch on a library OAI never imports directly is AINTLIB at 23,288 lines.

**What that implies.** Patch volume is a measure of how far a library has drifted from the release's
toolchain, not of how much mathematics the release takes from it. A library can be load-bearing and
untouched (mathlib, TauCeti at 5 imports) or unused and heavily rewritten (AINTLIB, carleson).

## The pin list is a resolution list, not a usage list

**24 of the 35** declared libraries have `direct_imports = 0`: `AINTLIB`, `HexBareiss`, `HexLLLMathlib`, `LeanArchitect`,
`PrimeCert`, `Zeta3Irrational`, `belyi`, `carleson`, `checkdecls`, `complexitylib`, `cslib`, `doc-gen4`, `elliptic-curves`,
`formal-schemes`, `genl`, `heights`, `iut`, `leancert`, `lemmata`, `oka`, `orbicurve-cores`, `pi1`,
`tate-curves-theta`, `tempered-fundamental-groups`. **18 of those 24 ship a patch**; the 6 that do not
are `HexLLLMathlib`, `LeanArchitect`, `PrimeCert`, `checkdecls`, `doc-gen4`, `leancert`. All 11 pre-resolution
libraries are in the zero-import set, and 7 of the 16 `post_update` libraries are
(`AINTLIB`, `HexBareiss`, `Zeta3Irrational`, `carleson`, `complexitylib`, `cslib`, `lemmata`).

`lean/formalization.yaml` claims the list is ordered by import count — the comment above
`related_formalizations:` reads, verbatim:

> `lean/formalization.yaml:948: # Ordered by explicit imports in project Lean sources, excluding vendored library sources.`

**That claim is recorded, not asserted true, and 3 entries violate it** (measured in
`notes/gen/reports/formalization-deps.md`: TauCeti 5 above complexitylib 0;
ClassFieldTheory 4 above hex-lll-theory 0;
AbsorptionCutoff 1 above AINTLIB 0). The 24 zero-import libraries sit beside that claim: an ordering-by-import
comment over a list in which 24 of 35 entries import nothing directly is a claim about a list that is
mostly not a usage list.

**Transitive imports are not measured and are not guessed here.** Counting them needs `lake` — the
resolved graph lives in the dependency graph Lake builds, and this repo ships `lean/lake-manifest.json`
(59 resolved packages) without `.lake/packages`, so no upstream source is present to walk. The
manifest's 24 transitive-only packages (`Qq`, `aesop`, `batteries`, …) are none of the 24 zero-import
libraries, so the obvious rescue — "they import nothing directly because they arrive transitively" —
is not supported by the manifest, and the direct-import counts are the floor they are: **no direct
import**, not non-use.

**What that implies.** 35 declarations, 11 with direct imports, 24 with none, 27 patched. The declared
set is what the build must *resolve*, which is a larger set than what the proofs *use*. For an
agent-generated formalization, declaring a dependency is cheap and pinning it is cheap; the cost lands
in the compatibility layer, and it lands on libraries the proofs never import.

## Not checked

- **No build was run.** No pin is verified as buildable; no patch is verified as applicable. Patch
  applicability is asserted by the release's own checks (`:250`–`:256`), not by this record.
- Patch hunks were counted, not classified. The 759 `diff --git` hunks are counted by filename
  suffix for `lean-toolchain` and `lakefile.*` only; the remaining hunks were not read, so nothing
  here says how much of the 161,077 lines is toolchain-compat renaming and how much is mathematics.
- Upstream repos were not fetched: no pinned commit was checked to exist, no URL was checked to resolve.
- Import counts are **direct statements only** over `lean/OAI/**/*.lean`. Transitive use is
  unmeasurable without `lake` and is not estimated here.
- The 11/16 phase split is read from two hard-coded arrays (`lean/lakefile.lean:205`–`:208`,
  `:339`–`:342`). Why a given library sits in one array and not the other is inferred from the
  `:306` comment and the AINTLIB `lakefile.toml` hunk; the release states no per-library reason.
- `lean/lake-manifest.json` was read for package/rev reconciliation only (in
  `notes/gen/reports/formalization-deps.md`); it carries no dependency edges, so which declared library pulls in
  each transitive-only package is not recorded.
- Whether each declared library is *needed* is not measured, and whether each patch is *needed* is
  not measured — 35 declarations, 27 patches, no build to say which are load-bearing.
- **The line citations are located, not independently verified.** Each `path:N` above is read out of
  the file it names by the construct it cites, and the blockquotes below are checked verbatim against
  their line; but a citation whose needle names the wrong construct would still render. The drift
  table's error text is the exception: the checker re-reads the cited range and requires the text to
  be in it.