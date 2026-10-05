# ANARCI and IMGT numbering

ANARCI gives an antibody or T-cell-receptor variable-domain sequence a consistent residue numbering. Omniverso uses that numbering to identify framework and CDR positions across sequences of different lengths. Germline gene and allele calls are separate annotations and require a dedicated germline-alignment step.

Complete sources: [[literature/full-text/PMC4708101.xml]] for ANARCI, [[literature/official-docs/imgt-v-domain-numbering.html]] and [[literature/official-docs/imgt-cdr3-gaps.html]] for IMGT numbering, and [[literature/full-text/PMC3692102.xml]] with [[literature/official-docs/ncbi-igblast-documentation.html]] for germline alignment. Their object digests and upstream locations are recorded in [[literature/ORIGINALS]]. Claim scope is approved under `BIO-ANARCI-01`, `BIO-IMGT-01`, and `BIO-IGBLAST-01` in [[literature/CLAIM_APPROVAL]].

## What ANARCI computes

ANARCI accepts one or more amino-acid sequences. The 2016 implementation aligns each sequence with HMMER3 against 24 hidden Markov models. Each HMM represents one variable-domain type and species combination assembled from IMGT V- and J-gene segments. Six species are represented: human, mouse, rat, rabbit, pig, and rhesus macaque. For heavy-chain models, the D segment was omitted when the HMMs were built. [[literature/full-text/PMC4708101.xml]], Algorithm §§2.1–2.2.

For a query sequence $a$, the paper's decision can be written as

$$
h^*(a)=\underset{h\in\mathcal H}{\arg\max}\;B(a,h),
$$

where:

- $\mathcal H$ is the stored HMM collection;
- $B(a,h)$ is the HMMER bit score for sequence $a$ against model $h$;
- $h^*(a)$ is the highest-scoring admitted alignment.

Alignments below a bit score of 100 are discarded. The winning admitted alignment supplies the domain-type classification, its species and chain-type header, and the HMM state path used to render the requested numbering scheme. This species label means “best match among the stored species/domain HMMs.” [[literature/full-text/PMC4708101.xml]], §2.2, “Numbering an input sequence.”

The paper supports five schemes:

| Scheme | Scope stated in the paper |
|---|---|
| Kabat | $V_H$, $V_\lambda$, and $V_\kappa$ |
| Chothia | $V_H$, $V_\lambda$, and $V_\kappa$ |
| Enhanced Chothia | $V_H$, $V_\lambda$, and $V_\kappa$; the paper associates this structural correction with Abhinandan and Martin |
| IMGT | antibody and TCR variable domains covered by the models |
| AHo | antibody and TCR variable domains covered by the models |

The abstract uses “Enhanced Chothia,” while §2.2 prints “Extended Chothia.” This documentation follows the abstract and introduction. Software features added after the stored paper require a release-specific software record before they enter the contract.

### Worked classification example

Suppose a query produces these hypothetical scores:

| HMM | Bit score |
|---|---:|
| human $V_H$ | 182 |
| rhesus $V_H$ | 171 |
| human $V_\kappa$ | 48 |

The two heavy-chain alignments pass the paper's threshold, and the human $V_H$ model has the highest score. ANARCI would classify the domain through that model and translate its state path into the selected numbering scheme. A separate alignment against an explicitly versioned germline database supplies IGHV gene or allele candidates.

## Numbering, domain classification, and germline assignment

These outputs answer different questions:

| Output | Question | Required input and method |
|---|---|---|
| Residue numbering | Which positions are equivalent under IMGT, Kabat, Chothia, Enhanced Chothia, or AHo? | Amino-acid sequence plus the admitted ANARCI HMM build |
| Domain classification | Which stored receptor/chain/species HMM best explains the sequence above the threshold? | Amino-acid sequence plus the admitted ANARCI HMM build |
| Germline gene or allele similarity | Which entries in a versioned V/D/J reference database align best to the query? | IgBLAST or an equivalent germline aligner plus the exact database release and invocation |
| Rearrangement and lineage provenance | Which nucleotide rearrangement, junction, and synonymous substitutions produced the sequence? | Nucleotide sequence and suitable V(D)J/lineage analysis |

IgBLAST accepts nucleotide and protein queries and reports matches to germline V, D, and J databases under the supplied configuration. Nucleotide input retains codons and junction bases. Amino-acid input collapses synonymous codons to the same residue string, so it can support similarity to translated germline references while leaving the original codons and synonymous mutation history indeterminate. [[literature/full-text/PMC3692102.xml]], Abstract, Algorithm, and Output sections; [[literature/official-docs/ncbi-igblast-documentation.html]], input and germline-database instructions.

For example, leucine has six codons. A leucine observation identifies the amino acid while leaving six codon histories possible before other nucleotide evidence is considered. Amino-acid input therefore defines an equivalence class of nucleotide histories; the unique codon path remains indeterminate.

Omniverso records the outputs in separate fields:

```yaml
numbering:
  scheme: "IMGT"
  tool_build_sha256: "<ANARCI build digest>"
  domain_type: "<classified domain type>"
  model_species: "<winning HMM species label>"
germline_alignment:
  tool_build_sha256: "<IgBLAST build digest>"
  database_sha256: "<germline database digest>"
  input_alphabet: "amino-acid | nucleotide"
  v_candidate: "<reference match>"
  d_candidate: "<reference match or null>"
  j_candidate: "<reference match>"
  allele_resolution: "<declared resolution>"
```

The manifest keeps the exact tool build, database digest, input alphabet, and invocation. This makes a reported gene or allele candidate reproducible and preserves the information limit imposed by the input alphabet.

## IMGT V-domain coordinates

IMGT fixes framework and CDR ranges within a 128-position V-domain coordinate system. [[literature/official-docs/imgt-v-domain-numbering.html]], “IMGT unique numbering for V-DOMAIN and V-LIKE-DOMAIN,” V-domain delimitations.

| Region | IMGT positions |
|---|---:|
| FR1-IMGT | 1–26 |
| CDR1-IMGT | 27–38 |
| FR2-IMGT | 39–55 |
| CDR2-IMGT | 56–65 |
| FR3-IMGT | 66–104 |
| CDR3-IMGT | 105–117 |
| FR4-IMGT | 118–128 |

The same chart identifies conserved landmarks at Cys23, Trp41, a hydrophobic residue at position 89, Cys104, and Phe or Trp at position 118. These positions provide QC anchors. A record still requires the complete numbering path and domain-level acceptance check; an anchor match alone is only one component of that check.

### How an 18-residue CDR3 fits the coordinate system

The base CDR3 interval 105–117 has 13 positions. A CDR3 with 18 residues needs five inserted labels. IMGT places positions longer than 13 between 111 and 112, alternating from the two sides of the loop apex:

$$
112.1,\;111.1,\;112.2,\;111.2,\;112.3,\ldots
$$

Thus the five extra residues receive `112.1`, `111.1`, `112.2`, `111.2`, and `112.3`. Positions 105–111 and 112–117 retain their ordinary labels. [[literature/official-docs/imgt-v-domain-numbering.html]], long-CDR3 rule; [[literature/official-docs/imgt-cdr3-gaps.html]], CDR3 correspondence table.

Short CDR3s use gaps around the loop apex according to the order given by the IMGT chart. CDR1 and CDR2 also place gaps at the top of their loops when their lengths fall below the chart's standard spans. These rules keep positions outside the insertion region comparable across sequences of different loop lengths.

## Project contract

IMGT is the canonical Omniverso coordinate system for CDR masks, mutation budgets, structural contacts, split construction, and reported residue positions. Each curated record must carry:

- the ANARCI build digest and exact invocation;
- the selected numbering scheme;
- the domain classification and winning-model species label;
- a complete position map, including insertion labels;
- a typed numbering outcome and failure reason;
- a separate germline-alignment record whenever a V, D, J, or allele candidate is consumed.

Numbering failures are rejected at curation. Germline-dependent operators run only when the germline analysis has its own database identity, tool digest, input alphabet, and accepted output.
