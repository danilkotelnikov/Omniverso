# Omniverso

Omniverso is a computational research project on antibody and nanobody design. The supplied base-model implementation trains an unconditional autoencoder and flow-matching denoiser from scratch. The manuscript also specifies the broader proposed system. No trained-model quality or biological performance result is reported.

## Current research snapshot

This snapshot reconciles the latest manuscript, translation, adopted figures and research code as of 14 October 2026. It replaces the older distribution tree; prior versions remain in Git history. The development workspace, internal reviews, session transcripts, machine logs and extracted third-party papers are not included.

| Document | Word | PDF |
|---|---|---|
| English manuscript | [DOCX](documents/Omniverso%20manuscript.docx) | [PDF](documents/Omniverso%20manuscript.pdf) |
| English supplementary information | [DOCX](documents/Omniverso%20supplementary%20information.docx) | [PDF](documents/Omniverso%20supplementary%20information.pdf) |
| Russian working manuscript | [DOCX](documents/Omniverso%20manuscript%20%28RU%29.docx) | [PDF](documents/Omniverso%20manuscript%20%28RU%29.pdf) |
| Russian working supplementary information | [DOCX](documents/Omniverso%20supplementary%20information%20%28RU%29.docx) | [PDF](documents/Omniverso%20supplementary%20information%20%28RU%29.pdf) |

The manuscript and supplement are work in progress. Results, Discussion and Conclusions are intentionally unfilled. The Russian files are working translations whose style review is incomplete; figure labels remain in English. The fourteen included figure families are the adopted manuscript figures. Later alternative designs were not adopted and are excluded.

## Sources

- [Research code](code/README.md): base-model implementation, data utilities, numerical checks, configurations and tests.
- [Omniverso code package.zip](documents/Omniverso%20code%20package.zip): the staged research code and numerical support in the archive layout used by the supplementary instructions. The complete research snapshot additionally contains the manuscript/figure rebuild inputs.
- [Manuscript source](manuscript/): Markdown sections, bibliography, adopted figures and document build inputs. Assembled Markdown contains Word cross-reference markers and is primarily build input.
- [Adopted figure exports](manuscript/figures/out/): PNG, SVG and PDF versions of eight main and six supplementary figures.
- [Snapshot manifest](MANIFEST.json) and [SHA-256 checksums](MANIFEST.sha256): exact distributed file identities.

Repository snapshots and local software tests do not establish binding, specificity, safety or model quality. Dataset downloading, model training and server deployment are not performed by this distribution update.

## Rights and access

The existing [AGPL-3.0 licence](LICENSE) is retained for the research code. Third-party scientific artwork retains its provider's rights; see [third-party notices](THIRD_PARTY.md). This update preserves the existing private access settings. Public redistribution and journal submission of the BioRender artwork require separate clearance and attribution verification.
