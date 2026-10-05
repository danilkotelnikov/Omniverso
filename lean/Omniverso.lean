-- Root module for the Omniverso Lean development.
-- Wired into `.lean-toolchain-local/proj` (see its lakefile.toml, srcDir="../../lean").
-- Contents live under `Omniverso/`. This file is intentionally minimal.

import Omniverso.Contracts
import Omniverso.Theorems

/-! # Omniverso: machine-checked pipeline contracts and theorems

  See `Omniverso/Contracts.lean` for the four pipeline-data contracts
  (numbering scheme, calibration set, gate verdict, comparator denominator).

  See `Omniverso/Theorems.lean` for the formalized theorems (T5, T3, T6;
  T1/T7 as far as core Mathlib supports them).
-/

