# Original source objects and digests

The hash-bound register of stored original objects is maintained in [[Data curation & availability/04 Original source objects|Data curation & availability/04 Original source objects]]. That page lists every scientific paper, PMC snapshot, and official-document snapshot with its SHA-256 digest and upstream locator. This page names the on-disk layout the register indexes and the digest-verification rule.

## Layout

Stored originals live under two roots:

- `literature/full-text/`: 43 scientific full-text objects (PDF, XML, HTML) preserved for citation.
- `literature/official-docs/`: 47 snapshotted implementation documents for the pinned tools and libraries (see [[Formatting/03 Tool documentation index|Formatting §Tool documentation index]]).

An acquisition into either directory is a scientific decision and follows the [[Data curation & availability/01 Source approval|Source approval]] contract before the file is added to the register.

## Digest rule

Every entry in the register carries a lowercase-hex SHA-256 digest. Verification runs `sha256sum -c` on the stored path against the register value. A digest mismatch is a hard failure and quarantines the object.

## Related pages

- [[Data curation & availability/04 Original source objects|Data curation & availability/04 Original source objects]]. the ledger.
- [[File system/00 Repository layout|00 Repository layout]]. the enclosing directory structure.
- [[File system/03 Extraction digests|03 Extraction digests]]. the extraction outputs derived from the 10.5 PDF.
