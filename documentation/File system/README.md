# File system

This section names every path, format, transfer, and index record that Omniverso keeps on disk. It is the specification the automation controller and the campaign runbook resolve their inputs and outputs against.

## Files

- [[File system/00 Repository layout|00 Repository layout]]. The real v11 repository as built: Obsidian vault, tooling tree, decision log, data plane, and figure sources.
- [[File system/01 Data plane and provenance|01 Data plane and provenance]]. Cluster A and B roles, the curated build DAG, the MSA and self-surface services, split freezing, and the Cluster-B training input contract.
- [[File system/02 Original source objects and digests|02 Original source objects and digests]]. Pointer to the hash-bound register of stored primary objects.
- [[File system/03 Extraction digests|03 Extraction digests]]. The register of extracted 10.5 chapter markdown files and their content hashes.

## Position in the pipeline

The file system straddles the D0 admission gate. Everything upstream of D0 lives in `data/quarantine/` and carries typed `blocked` records. Everything downstream of D0 lives under receipt-bound object stores that no consumer resolves without a `data.lock` profile identifier. The transfer to Cluster B is a manifest-checked action, never an ambient copy.
