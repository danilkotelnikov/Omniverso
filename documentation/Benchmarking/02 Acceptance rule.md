# Acceptance rule

A panel is exportable only when **every** item below is present in its run-card. A missing value blocks export:

1. data-profile hash;
2. stack-lock hash, `sif_sha256`, and a verified image signature;
3. passing `Q-PLATFORM` digest for every enabled GPU profile;
4. model-checkpoint hash for every trained component;
5. antigen and self-panel provenance, including the pre-registered `reference_measure_id`;
6. contact-bottleneck gate result;
7. separate-family co-folder / reranker result, with disclosed training-cutoff and overlap status for each co-folder;
8. decoy / self-background margin;
9. MD stability result for the selected complex poses, with the physics tier each candidate reached;
10. developability audit scores with their interval and calibration-set id;
11. preconditioner-weighted neighbourhood fields $d_{\mathcal G}$ and $n_{\mathrm{eff}}$ ([[Engine/07 Cross-Reactivity Coverage-Gap Instrument]]);
12. IMGT-contract conformance and declared VHH scaffold-profile conformance;
13. the adjudicated sequence-liability record;
14. the signed cross-reactivity feasibility diagnostic: the empirical $\lambda$-set and its `empty` flag;
15. the residual-dependence diagnostics with uncertainty, reported without changing the risk bound.

**An estimated effect or risk gate passes on a fixed-horizon one-sided empirical bound in its failure direction.** A floor reads a lower bound, a ceiling reads an upper bound, and a two-sided band reads both. Each bound is read once after the committed sample is complete. The run card records direction, nominal confidence level, method, evaluation-set digest, and named sample-unit counts ([[Architecture/00 Automation Controller]] §3). F-J1c records its registered paired-permutation $p$-value as `value`, $10^{-3}$ as `threshold`, `le` as `comparison`, and `bound: null`; F-J1a supplies the practical-magnitude bound for the same experiment. Registry-declared deterministic-enumeration arms also use `bound: null`. Items 1–15 map onto the campaign artefacts of [[Engine/00 Mathematical Foundations]] §1.

Every estimated consumer binds the canonical evidence tuple `(P, U, n, T, I, alpha, tau, M_mult)` from [[Engine/00 Mathematical Foundations]] §16. The gate record's population digest, independent-unit fields, terminal sample counts, statistic, interval method, confidence level, threshold direction, and multiplicity digest must reproduce that tuple. A tuple mismatch is a malformed record.
