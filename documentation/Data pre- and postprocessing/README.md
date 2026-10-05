# Data pre- and postprocessing

Preprocessing turns admitted source bytes into model-ready shards under one state schema. Postprocessing turns model output back into a scored, decoded, chirality-checked construct with its receipt-bound provenance. Both paths sit inside the D0-admitted DAG and never cross the receipt gate; every stage reads and writes manifest-bound artefacts.

## Files

- [[Data pre- and postprocessing/00 Preprocessing contract|00 Preprocessing contract]]: normalisation, numbering, contact annotation, leakage grouping, split freezing, and shard packing.
- [[Data pre- and postprocessing/01 Postprocessing pipeline|01 Postprocessing pipeline]]: the partially latent decoder, the decoder metric $G_\phi$, chirality and stereochemistry checks, and the endpoint packer.

## Scope

The rules on this page consolidate content that already lives in the owning specifications; every subsection cross-links back with a wikilink instead of duplicating text. The [[Data curation & availability/00 Dataset Registry|Dataset registry]] owns numerical thresholds; [[Engine/00 Overview|Engine §Mathematical foundations]] owns the state schema and coordinate profiles; [[Engine/00 Overview|Engine §Generative substrate]] owns the decoder contract.

## Position in the pipeline

```mermaid
flowchart LR
    R["Admitted receipts"] --> P0["Preprocessing"]
    P0 --> P1["Numbering, QC, contact annotation"]
    P1 --> P2["Leakage grouping and split freezing"]
    P2 --> P3["Shard packing"]
    P3 --> T["Training and inference"]
    T --> Q0["Postprocessing"]
    Q0 --> Q1["Latent to atoms decoding"]
    Q1 --> Q2["Chirality and stereochemistry"]
    Q2 --> Q3["Endpoint packing"]
    Q3 --> S["Scored construct"]
```

The preprocessing block runs on Cluster A. Postprocessing runs on Cluster B against a shard whose split identifier resolves to a hash-bound `splits.json`. Every stage carries a run-card that names the tool build, input digest, output digest, and admitted parameters. Missing or blocked inputs stop the DAG rather than degrade silently.
