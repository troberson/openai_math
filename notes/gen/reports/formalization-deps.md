# The upstream library graph

Measured 2026-10-07 by `python3 notes/scripts/extract_formalization_deps.py`, which writes
`notes/gen/tables/formalization-deps.tsv` — **53 rows, 8 fields**. No `lake`, `lean`, `lake exe cache get`, or
comparator run, and **no build was attempted**, so every pin below is a declared pin, not a verified
buildable pin. The generator report is the test; quote a number below with the rule that yields it.

## The four layers, and what each one says

| Layer | What it declares | Measured |
|---|---|---|
| `lean/lakefile.lean` | `require … from git "url" @ "commit"` | **35** declarations, every one pinned to a **40-char** commit |
| `lean/formalization.yaml` | `related_formalizations:` → `id:` + `relationship:` | **42** entries, all `relationship: builds-on` |
| `lean/OAI/**/*.lean` | `import` statements | **436,856** OAI-rooted, **74,603** Mathlib-rooted, **6** `all`-prefixed |
| `lean/patches/` | `*-lean4341.patch` | **27** patches, **161,077** lines (plus `README.md`) |

The 35 lakefile declarations and the 42 yaml entries cross-match: 35 declared in both
layers, 0 declared in the lakefile only, 1 declared in the yaml only (`formal-conjectures`). The row
set is the union of the declared libraries, the yaml-only entry, and the import roots that are
imported but undeclared, so **53 rows = 35 declared + 18 undeclared**.

## A fifth layer the spec does not name: `lean/lake-manifest.json`

`lean/lake-manifest.json` is tracked (426 lines, `"version": "1.2.0"`, `"packagesDir":
".lake/packages"`, `"fixedToolchain": true`) and lists **59 resolved git packages**, every `rev`
40 chars. It reconciles with the declared set with no residue:

- **35 of 59** are the declared libraries, and **all 35 manifest revs equal the lakefile pins** — 0
  mismatches, and 0 declared libraries absent from the manifest.
- **24 of 59** are transitive-only: `BibtexQuery`, `Cli`, `HexArith`, `HexBareissMathlib`, `HexBasic`, `HexDeterminant`, `HexDeterminantMathlib`, `HexGramSchmidt`, `HexGramSchmidtMathlib`, `HexLLL`, `HexMatrix`, `HexMatrixMathlib`, `HexRowReduce`, `HexRowReduceMathlib`, `LeanSearchClient`, `MD4Lean`, `Qq`,
  `UnicodeBasic`, `aesop`, `batteries`, `importGraph`, `leansqlite`, `plausible`, `proofwidgets`.
  These are the Mathlib-ecosystem closure; none is declared in `lakefile.lean` and none is an import
  root in `lean/OAI/`.

**Decision point (recorded, provisional).** The spec names four sources and fixes 8 columns, so the
manifest is *not* a column — it is recorded here. Revisit condition: if a later bead needs resolved
pins machine-readably (a per-library pin table, or `math-el4.2`'s link graph), add a `manifest_rev`
column then; the change is additive and provable by diffing the TSV column by column.

The manifest is a **generated** artifact — Lake wrote it, so a `lake update`/`lake resolve` happened
somewhere. It is evidence of a resolution event, not of a build in this repo: `.lake/packages` is
absent, so no upstream source is vendored.

One hunk of the AINTLIB patch corroborates the mathlib pin directly: it rewrites AINTLIB's own
`[[require]] name = "mathlib"` from `rev = "e4b72ca0d01c"` to
`rev = "d13f23b723b8a846827a245b89c10fc7d3f11612"`, annotated `# Zauner compatibility:
Lean/Mathlib v4.34.1` — the same 40-char commit OAI pins and the manifest resolves. The patches are
what make the pins agree on one mathlib.

## The import rule, and the scope it is measured over

Root = the first dotted token after `^\s*import\s+`. `import all Mathlib` is rooted at `all`, not at
Mathlib, so it contributes 3 to `all` and 0 to Mathlib. Comments are not stripped; stripping `--` and
`/- -/` changes no count, because no import statement is commented out.

The counts above are over **`lean/OAI/**/*.lean` (191,168 files)**, which is what the acceptance line
reproduces. Over the whole tree `lean/**/*.lean` (191,856 files) the same rule yields **OAI 437,788 /
Mathlib 75,532** — the additions are `lean/OAI.lean`, the top-level module file whose 928
`import OAI.…` statements sit outside the `OAI/` glob, and `lean/ComparatorChallenges/`, whose 686
files import Mathlib **929** times and import OAI **4** times, those 4 statements sitting in 3 files
(`CartierChartCompactnessSupport.lean:1-2`, `CharacterVarietiesAllSeamsSupport.lean:1`,
`HodgeConjectureCMAbelianVarieties/Solution.lean:1`). The 688-file
gap between the two scopes is those two trees plus `lean/OAI.lean` and `lean/lakefile.lean`, the
latter importing `Lake` twice. Quote the scope with the number.

Upstream sources are **not vendored** (there is no `lean/.lake`), so import roots are the only
in-repo evidence that a library is used. There are **21 external import roots** carrying **74,935**
import statements; 20 are aliased to a declared URL, 1 is not.

## The join key is a trap

The lakefile writes `https://github.com/leanprover-community/mathlib4.git` and `formalization.yaml`
writes the same repo **without** `.git`; `schoenflies-lean` in the lakefile has no `.git` either. A
naive normalization keys mathlib as `mathlib4git` and every join fails — the first run of the
extractor printed 90 `PROBLEM` lines and refused to write the TSV. `url_key()` strips `.git` from the
last path segment before normalizing.

The three layers also name one library three ways: lakefile `«fixed-point-theorems»`, yaml
`harfe/fixed-point-theorems-lean4`, source `import FixedPointTheorems…`. The alias map in the
extractor is hand-written for that reason, and every alias is asserted to resolve to a declared URL,
so a stale alias fails loudly rather than silently zeroing an import count.

## `formalization.yaml` claims an ordering it does not satisfy

The comment above `related_formalizations:` reads, verbatim:

> `  # Imported libraries, ordered by direct import count in project Lean sources.`

Measured against the import counts, **6 entries are out of order** — each has a measured count
*greater* than the entry directly above it:

| Position | Entry | Imports | Above it | Imports |
|---|---|---|---|---|
| 3 | `PrimeNumberTheoremAnd` | 244 | `lean4` | 0 |
| 5 | `strongpnt` | 12 | `batteries` | 0 |
| 10 | `TauCeti` | 5 | `hex-lll` | 0 |
| 12 | `ClassFieldTheory` | 4 | `hex-lll-theory` | 0 |
| 15 | `gromov` | 2 | `hex-gram-schmidt-mathlib` | 0 |

The extractor prints these five lines in the report, so the count is reproducible.

The claim is recorded, not asserted true. The obvious rescue — that the list is ordered by
*transitive* use, so a library can sit high in it while importing nothing directly — is not supported
by the manifest: the transitive closure is 12 packages (`Qq`, `aesop`, `batteries`, …) and **none of
them is one of the 19 zero-import declared libraries**. The 19 are declared by OAI itself, so their
zero counts are not a transitivity artifact at the direct-import level; they are simply libraries
that OAI pins and never imports.

## 24 declared libraries import nothing directly

`AINTLIB`, `HexBareiss`, `HexLLLMathlib`, `LeanArchitect`, `PrimeCert`, `Zeta3Irrational`,
`belyi`, `carleson`, `checkdecls`, `complexitylib`, `cslib`, `doc-gen4`, `elliptic-curves`,
`formal-schemes`, `genl`, `heights`, `iut`, `leancert`, `lemmata`, `oka`, `orbicurve-cores`, `pi1`, `tate-curves-theta`, `tempered-fundamental-groups` — recorded with
`direct_imports=0`, not dropped.

Only **21 of 53** rows have any direct import: mathlib 74,603, then PrimeNumberTheoremAnd 244, Batteries 21, StrongPNT 12,
rellich-kondrachov 9, Lemmata 7, Complexity 6, TauCeti 5, ClassFieldTheory 4, fixed-point-theorems 4, HexGramSchmidtMathlib 3, HexLLL 3,
HexLLLMathlib 2, HexMatrixMathlib 2, SphereEversion 2, gromov 2, schoenflies-lean 2, AbsorptionCutoff 1, BernoulliRegular 1, Cslib 1, HexMatrix 1. Mathlib is
74,603 of the 74,935 external statements — **99.6%** — so the OAI tree is a Mathlib project with a
thin layer of specialist libraries on top.

**8 declared libraries ship no patch**: mathlib, TauCeti, HexLLLMathlib, LeanArchitect, PrimeCert, checkdecls,
doc-gen4, leancert. The last four are tooling, not mathematics. Patch size tracks how much upstream
surgery was needed, not how much a library is used: PrimeNumberTheoremAnd 39,904 lines,
ClassFieldTheory 31,757, StrongPNT 26,284, AINTLIB 23,288, gromov 18,638 — while TauCeti, with 5
direct imports, needs no patch at all.

## BernoulliRegular: imported, declared nowhere

`lean/OAI/NumberTheory/Ostmann/Quadratic/QuadraticGaussSign.lean:2` is the only import:

> `import BernoulliRegular.GaussSum.QuadraticEndpoint`

`BernoulliRegular` appears **zero** times in `lean/lakefile.lean` and **zero** times in
`lean/formalization.yaml`. It is recorded as a row with `lakefile_declared=n`, `repo_url=none`,
`pinned_commit=none` — a row, not a dropped count, and not a silent alias.

Where it comes from is recoverable from the patches: `lean/patches/AINTLIB-lean4341.patch` touches
`projects/FltRegularBernoulli/BernoulliRegular/BernoulliGeneralized.lean` (patch line 4055),
`Characters.lean` (4131), `GaussSum/Basic.lean` (4165), and
`GaussSum/SignInvariant/BlockDeterminant.lean` (4287). So **BernoulliRegular ships inside the AINTLIB
repo** as one project in a multi-project tree — the same patch touches 127 files, of which
`projects/HasseWeil` (89), `projects/Chebotarev` (14), `projects/DedekindResidue` (13), and
`projects/FltRegularBernoulli` (9), plus `lakefile.toml` and `lean-toolchain`. The patch's
`lakefile.toml` hunk shows AINTLIB declaring `[[lean_lib]]` blocks with globs such as
`CebotarevDensity`, which is the mechanism by which a project inside a dependency becomes a top-level
import root reachable from OAI without appearing in OAI's lakefile. The specific imported module
`BernoulliRegular.GaussSum.QuadraticEndpoint` is **not** touched by the patch, so it exists upstream
unpatched.

`BernoulliRegular` is also **absent from `lean/lake-manifest.json`**. That is consistent with the
subproject explanation and proves nothing on its own: the manifest lists *packages*, not the
`lean_lib`s inside them, and AINTLIB is present as a package. So the absence is not evidence that the
import fails to resolve, and this record does not claim it is.

What the divergence does establish: this is the one library in the release with **no pin of its own**.
Every other library is pinned to a 40-char commit by OAI; `QuadraticGaussSign.lean` resolves
BernoulliRegular from AINTLIB's tree at whatever revision *AINTLIB's* declaration selects, so OAI's
pin list does not pin it.

## Not checked

- **No build was run**, so no pin is verified as buildable and no patch is verified as applicable.
  Patch applicability is asserted by the release, not by this record.
- Upstream repos were not fetched: no commit was checked to exist, and no URL was checked to resolve.
- Import counts are **direct statements only**, not the transitive closure. The 19 zero-import rows
  are evidence of *no direct import*, not of non-use — that is precisely the gap the yaml ordering
  comment is about.
- The BernoulliRegular → AINTLIB link is read from patch file paths. No AINTLIB `lakefile.toml`
  `[[lean_lib]]` entry naming `BernoulliRegular` appears in the patch hunks — the patch carries only
  two `lakefile.toml` hunks, not the file — so the mechanism is inferred from the sibling
  `CebotarevDensity` block, not observed. AINTLIB's full `lakefile.toml` is not shipped here.
- The manifest's 42 revs were compared with the 30 declared pins; they were **not** checked against
  upstream, so a rev that matches its declaration is a matching string, not a commit that was shown
  to exist.
- The 12 transitive-only packages were identified by set difference. Which declared library pulls in
  each one is not recorded — the manifest does not carry the dependency edges that produced them.
- `lean/docs/` ships 0 `.lean` files, so it contributes nothing to the import counts; it was not
  checked for dependency prose.
- Whether each declared library is *needed* is not measured — 30 declarations, 12 with direct
  imports, and no build to say which are load-bearing.
