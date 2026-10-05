# Omniverso

De novo antibody and nanobody generation with flow-matching and co-design.

Omniverso is a software project for generating antibodies and nanobodies de novo (VHH, Fv and scFv) for a chosen antigen and epitope. The same modules edit, judge and improve existing antibodies.

Status: specification and early tooling. There is no trained model yet, and no result in this repository claims binding or specificity.

## Layout

| Path | Content |
|---|---|
| `documentation/` | The specification and the seed of the technical report and the journal article |
| `omniverso-pkg/` | Pipeline skeleton in plain Python: data fetch, split certificate, toy trainer, tests (the torch backend is a stub) |
| `tooling/` | Checks, dataset fetch scripts, hardware probe, prose guard |
| `lean/` | Lean 4 formalisation of the maths (in progress) |
| `.xtalk/` | Numerical verification of the four proved propositions |
| `pdf/pdf/source/` | LaTeX monograph, sources only |
| `notes/` | Research findings and plans |
| `HANDOFF.md` | Full project briefing. Read it first. |

The checks in the `Makefile` need Linux (WSL works). Some of them read third-party text that is not in this repository.

## Licence

AGPL-3.0, see `LICENSE`. `documentation/literature/` holds extracted text of third-party papers for reference. It is not covered by the AGPL. Keep this repository private.
