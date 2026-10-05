# Extraction digests

The v11 build regenerates a markdown corpus from `Omniverso-production-10.5-latex.pdf` (448 pages, 39 chapters) using `tooling/extract/extract_105.py`. The extractor is pypdfium2-based; each chapter is written as one `.md` file under `.omniverso/extracted-10.5/`, alongside `index.json` and `VALIDATION.md`. The 39 validated chapter files total 120,170 words.

The digest register is `.omniverso/inventory-10.5.json`. Each chapter row binds an extracted markdown file's path (`file`), byte count (`bytes`), SHA-256 (`sha256`), page span in the source PDF (`start_page`/`end_page`), the extractor-declared word counts (`extractor_declared`), and pattern-based structural counts (`n_sections`, `unrecoverable_equations`, `table_hints`, `code_fences`, `figure_references`, `citation_tokens`). The header carries the source PDF's own SHA-256 (`source_sha256`). A cross-audit against the original PMC / arXiv / preprint objects lives in the [[Data curation & availability/04 Original source objects|Data curation & availability/04 Original source objects]] ledger and 10.5 Chapter 38 preserves the same rows with page anchors.

## Verification

Verification for the extraction path:

```bash
python3 tooling/extract/inventory_105.py --verify
```

The verifier is read-only. It walks every chapter `file` listed in `inventory-10.5.json`, recomputes the SHA-256 of the file on disk under `.omniverso/extracted-10.5/`, and compares it against the recorded `sha256`; it also re-hashes `Omniverso-production-10.5-latex.pdf` against `source_sha256`. A digest mismatch or a missing file is a hard failure and returns a non-zero exit status; the failing paths are printed as a JSON summary with `problems: [ {kind, file, recorded, computed} ]`. On a clean pass the summary reads `chapters_ok: 39`, `chapters_failed: 0`, `source_pdf_status: "ok"`, `problems: []`. When a mismatch is real the file is quarantined until a re-extraction reproduces the ledger digest or the ledger is amended through the decision log with a linked evidence hash. The verifier never rewrites the ledger; only the bare `python3 tooling/extract/inventory_105.py` invocation does that.

## Cross-reference

- [[File system/02 Original source objects and digests|02 Original source objects and digests]]. the primary-object ledger.
- [[Data curation & availability/04 Original source objects|Data curation & availability/04 Original source objects]]. the on-disk canonical register.
- `Omniverso-production-10.5-md.txt`: the reference plain-text extraction retained alongside the source PDF for reader convenience.

The extraction digest register is derived evidence, not a source of truth: the source of truth is the source PDF plus the immutable extractor binary and options recorded in the inventory row.
