# tooling/data/ fetch scripts

Every script here is a planning artefact for a dataset row in
[[Data curation & availability/00 Dataset Registry|Data curation & availability/00 Dataset Registry]].

Contract:

- refuse to overwrite an existing snapshot directory
- write manifest.yaml alongside acquired bytes
- append one row per file to checksums.sha256
- exit non-zero on any partial download and move the partial payload to data/quarantine/

Actual retrieval only runs after Source approval (see
[[Data curation & availability/01 Source approval|Data curation & availability/01 Source approval]])
and the scoped licence review admit the requested action.
