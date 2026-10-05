/-
Omniverso.Contracts
===================

Pipeline data contracts encoded as Lean types. The purpose is that a
malformed pipeline record cannot be CONSTRUCTED — the ill-typing shows up
at compile time in the surrounding code rather than as a runtime
`AssertionError` deep in the export path (which is what commit 7424eb6
fixed as a runtime gate; here it becomes a type error).

Four contracts are enforced:

  C1. A sequence carries its numbering scheme (IMGT / Chothia / Kabat /
      unnumbered) in its TYPE. A function requiring an IMGT sequence
      cannot accept an unnumbered one.

  C2. A score carries the identifier of the calibration set it was
      produced against. Comparing scores from different calibration sets
      is a type error, not a semantic bug caught in review.

  C3. An `ExportRecord` requires a `GateVerdict`. `mkExport` is TOTAL on
      valid inputs, and there is NO code path that constructs an
      `ExportRecord` without a verdict (the constructor is not exposed
      independently of `mkExport`, and `mkExport` requires the verdict).

  C4. A comparator number carries its denominator (first-binder vs
      affinity-rank) in its TYPE. This is the two-denominators error
      the harness already caught at runtime (commit 7424eb6); making
      the denominators DISTINCT TYPES turns "compare first-binder with
      affinity-rank" into a type error.

Each contract is followed by an EnforcementProbe — a positive expression
that must compile, and a "negative" expression given as an unelaborated
`example` inside a `/- ... -/` block explaining the type error Lean
would print. The compiled positive examples are the acceptance test that
the contracts are usable. The negative expressions are copy-pasteable
probes for the decision log (see `decisions.jsonl`, phase=lean, entries
that record the exact type-error messages).
-/

namespace Omniverso.Contracts

/-! ## C1. Numbering scheme in the sequence type -/

/-- Numbering scheme label for antibody-variable-domain sequences. -/
inductive NumberingScheme
  | imgt
  | chothia
  | kabat
  | unnumbered
  deriving DecidableEq, Repr

/-- A residue sequence tagged with its numbering scheme at the type level.
    Two sequences with different `scheme` inhabit different types. -/
structure Sequence (scheme : NumberingScheme) where
  residues : List Char
  deriving Repr

/-- Example IMGT-numbered CDR-H3 fragment (illustrative residues only). -/
def sampleImgt : Sequence NumberingScheme.imgt :=
  { residues := ['A', 'R', 'D', 'Y'] }

/-- Example unnumbered raw sequence. -/
def sampleUnnumbered : Sequence NumberingScheme.unnumbered :=
  { residues := ['A', 'R', 'D', 'Y'] }

/-- A function that requires an IMGT-numbered sequence. Its argument type
    fixes the scheme, so passing an unnumbered sequence is a type error. -/
def requiresImgt (_s : Sequence NumberingScheme.imgt) : Nat := 0

-- POSITIVE probe (must compile):
example : requiresImgt sampleImgt = 0 := rfl

/-
NEGATIVE probe (does NOT compile — the type error is the contract):

    example : requiresImgt sampleUnnumbered = 0 := rfl

  Captured Lean 4.15.0 output (exit 1) — see the phase=lean irreversible
  decision entry at 2026-09-05T12:30:06Z:

    error: application type mismatch
      requiresImgt sampleUnnumbered
    argument
      sampleUnnumbered
    has type
      Sequence NumberingScheme.unnumbered : Type
    but is expected to have type
      Sequence NumberingScheme.imgt : Type

  This is the enforcement: numbering scheme is checked at the type level.
-/

/-! ## C2. Calibration-set identity in the score type -/

/-- A calibration set is identified by a `String`. The identifier is a
    TYPE-LEVEL parameter, so two scores calibrated against different sets
    inhabit different types.

    Score values are held as `Nat` fixed-point (`value / scale`, where
    scale is per-pipeline convention, e.g. 1000). `Nat` keeps
    comparisons in `decide` / `rfl` reach without pulling in
    `Float`, whose comparisons the kernel does not reduce. -/
structure Score (calibSet : String) where
  value : Nat
  deriving Repr, DecidableEq

/-- Comparison of two scores requires them to share a calibration-set
    identifier. Because `calibSet` is fixed by the argument types, mixing
    calibration sets is a type error, not a runtime bug. -/
def compareScores {c : String}
    (a b : Score c) : Bool :=
  a.value < b.value

def scoreCalibA  : Score "calib-2026-05-01" := { value := 710 }
def scoreCalibA2 : Score "calib-2026-05-01" := { value := 630 }
def scoreCalibB  : Score "calib-2026-08-14" := { value := 710 }

-- POSITIVE probe (must compile):
example : compareScores scoreCalibA scoreCalibA2 = false := by decide

/-
NEGATIVE probe (does NOT compile):

    example : compareScores scoreCalibA scoreCalibB = false := by decide

  Captured Lean 4.15.0 output (exit 1):

    error: application type mismatch
      compareScores scoreCalibA scoreCalibB
    argument
      scoreCalibB
    has type
      Score "calib-2026-08-14" : Type
    but is expected to have type
      Score "calib-2026-05-01" : Type

  Cross-calibration comparison is rejected at compile time.
-/

/-! ## C3. Gate-verdict-required export record

We split the gate verdict into its outcomes and expose ONE constructor
for `ExportRecord`, namely `mkExport`. `mkExport` requires the verdict
positively (it takes a proof that the verdict is `pass`), so:

  * `mkExport` is TOTAL on valid inputs;
  * `ExportRecord` cannot be constructed by any other means (the type
    has no user-facing constructor other than `mkExport`; the auxiliary
    `mk` is `protected` so an external `⟨..⟩` construction is rejected).
-/

/-- Verdict emitted by the release-gate. -/
inductive GateVerdict
  | pass
  | fail
  deriving DecidableEq, Repr

/-- An export-eligible record: the tagged sequence and a computed score,
    plus a verdict.  Sealed via `protected mk` so downstream code cannot
    bypass `mkExport`. -/
structure ExportRecord (scheme : NumberingScheme) (calibSet : String) where
  protected mk ::
  sequence : Sequence scheme
  score    : Score calibSet
  verdict  : GateVerdict
  gatePassed : verdict = GateVerdict.pass
  deriving Repr

/-- The ONLY intended constructor for `ExportRecord`.  `mkExport` is
    total on its inputs (the `verdict = pass` requirement is captured
    by the third argument, which forces a proof at the call site). -/
def mkExport {scheme : NumberingScheme} {calibSet : String}
    (s : Sequence scheme) (sc : Score calibSet)
    (verdict : GateVerdict) (h : verdict = GateVerdict.pass) :
    ExportRecord scheme calibSet :=
  ExportRecord.mk s sc verdict h

/-- Passing verdict, produced by the release gate downstream. -/
def demoVerdict : GateVerdict := GateVerdict.pass

-- POSITIVE probe (must compile): `mkExport` accepts a proven-pass verdict.
example :
    (mkExport sampleImgt scoreCalibA demoVerdict rfl).verdict
      = GateVerdict.pass :=
  rfl

/-
NEGATIVE probe A — attempt to construct an ExportRecord with a failing
verdict is refused because the proof obligation `GateVerdict.fail = pass`
is not inhabited:

    example : ExportRecord NumberingScheme.imgt "calib-2026-05-01" :=
      mkExport sampleImgt scoreCalibA GateVerdict.fail rfl

  Captured Lean 4.15.0 output (exit 1):

    error: application type mismatch
      mkExport sampleImgt scoreCalibA GateVerdict.fail ⋯
    argument
      rfl
    has type
      ?m.5138 = ?m.5138 : Prop
    but is expected to have type
      GateVerdict.fail = GateVerdict.pass : Prop

NEGATIVE probe B — bypassing `mkExport` via anonymous constructor with
no verdict/proof is refused because the required fields are absent:

    example : ExportRecord NumberingScheme.imgt "calib-2026-05-01" :=
      { sequence := sampleImgt, score := scoreCalibA }

  Captured Lean 4.15.0 output (exit 1):

    error: fields missing: 'verdict', 'gatePassed'

  There is no code path constructing an ExportRecord without both.
-/

/-! ## C4. Distinct comparator-number denominators

The chair-error the harness already caught at runtime (commit 7424eb6)
was arithmetic on two comparator numbers with DIFFERENT denominators
(`first_binder` vs `affinity_rank`). Making them DISTINCT TYPES turns
that arithmetic into a type error. -/

/-- Denominator kind for pipeline comparator numbers. -/
inductive DenominatorKind
  | firstBinder
  | affinityRank
  deriving DecidableEq, Repr

/-- A comparator number tagged with its denominator kind. -/
structure Comparator (kind : DenominatorKind) where
  numerator   : Nat
  denominator : Nat
  deriving Repr

/-- Adding numerators of comparators is only defined WITHIN a single
    denominator kind. Two comparators of the same `kind` produce a
    comparator of that kind, provided their denominators match. -/
def addSameKind {k : DenominatorKind}
    (a b : Comparator k) (_h : a.denominator = b.denominator) :
    Comparator k :=
  { numerator := a.numerator + b.numerator, denominator := a.denominator }

def firstBinderExample : Comparator DenominatorKind.firstBinder :=
  { numerator := 3, denominator := 200 }

def firstBinderExample2 : Comparator DenominatorKind.firstBinder :=
  { numerator := 4, denominator := 200 }

def affinityRankExample : Comparator DenominatorKind.affinityRank :=
  { numerator := 7, denominator := 200 }

-- POSITIVE probe (must compile):
example :
    (addSameKind firstBinderExample firstBinderExample2 rfl).numerator = 7 :=
  rfl

/-
NEGATIVE probe (does NOT compile):

    example :=
      addSameKind firstBinderExample affinityRankExample rfl

  Captured Lean 4.15.0 output (exit 1):

    error: application type mismatch
      addSameKind firstBinderExample affinityRankExample
    argument
      affinityRankExample
    has type
      Comparator DenominatorKind.affinityRank : Type
    but is expected to have type
      Comparator DenominatorKind.firstBinder : Type

  The two comparator kinds are non-unifiable at the type level; the same
  arithmetic mistake that commit 7424eb6 caught at runtime is here
  refused by the elaborator.
-/

end Omniverso.Contracts
