# Rapid simulation of glycoprotein structures by grafting and steric exclusion of glycan conformer libraries (GlycoSHIELD)

*Source: According to PubMed / Europe PMC (PMID 38428397). Cell 2024;187(5):1296-1311.e26. DOI: [10.1016/j.cell.2024.01.034](https://doi.org/10.1016/j.cell.2024.01.034)*

> Access note: This is an ABSTRACT-ONLY record for the published Cell paper (subscription-required, not in PMC). Two abstracts are provided: the published version and the more detailed open-access bioRxiv preprint version.

## Published abstract (Cell 2024)

Most membrane proteins are modified by covalent addition of complex sugars through N- and O-glycosylation. Unlike proteins, glycans do not typically adopt specific secondary structures and remain very mobile, shielding potentially large fractions of protein surface. High glycan conformational freedom hinders complete structural elucidation of glycoproteins. Computer simulations may be used to model glycosylated proteins but require hundreds of thousands of computing hours on supercomputers, thus limiting routine use. Here, we describe GlycoSHIELD, a reductionist method that can be implemented on personal computers to graft realistic ensembles of glycan conformers onto static protein structures in minutes. Using molecular dynamics simulation, small-angle X-ray scattering, cryoelectron microscopy, and mass spectrometry, we show that this open-access toolkit provides enhanced models of glycoprotein structures. Focusing on N-cadherin, human coronavirus spike proteins, and gamma-aminobutyric acid receptors, we show that GlycoSHIELD can shed light on the impact of glycans on the conformation and activity of complex glycoproteins.

Keywords: Glycoproteins; Mass spectrometry; N-cadherin; Molecular dynamics; GABA_A receptor; SAXS; Glycans; Cryo-EM; Coronavirus S Protein.

## Open-access preprint abstract (bioRxiv 2021, DOI 10.1101/2021.08.04.455134)

More than 75% of surface and secreted proteins are modified by covalent addition of complex sugars through N- and O-glycosylation. Unlike proteins, glycans do not typically adopt specific secondary structures and remain very mobile, influencing protein dynamics and interactions with other molecules. Glycan conformational freedom impairs complete structural elucidation of glycoproteins. Computer simulations may be used to model glycan structure and dynamics. However, such simulations typically require thousands of computing hours on specialized supercomputers, thus limiting routine use. Here, we describe a reductionist method that can be implemented on personal computers to graft ensembles of realistic glycan conformers onto static protein structures in a matter of minutes. Using this open-source pipeline, we reconstructed the full glycan cover of SARS-CoV-2 Spike protein (S-protein) and a human GABA_A receptor. Focusing on S-protein, we show that GlycoSHIELD recapitulates key features of extended simulations of the glycosylated protein, including epitope masking, and provides new mechanistic insights on N-glycan impact on protein structural dynamics.

## Method summary (from abstracts)

- **GlycoSHIELD** is a reductionist, open-access "grafting and steric exclusion" pipeline: precomputed libraries of glycan conformers (from MD) are grafted onto static protein structures, and conformers clashing with the protein (steric exclusion) are discarded, yielding a realistic glycan shield ensemble in minutes on a personal computer rather than supercomputer-hours of full glycoprotein MD.
- Validated against full MD, small-angle X-ray scattering (SAXS), cryo-EM, and mass spectrometry.
- Applications demonstrated on N-cadherin, human coronavirus spike proteins (incl. SARS-CoV-2 S-protein epitope masking), and GABA_A receptors — characterizing glycan shielding and the impact of glycans on conformation and activity.
- Relevance to antibody work: provides a fast way to model the glycan shield around an epitope (e.g., the influenza HA / viral glycoprotein epitopes targeted by de novo antibody design), where glycans can occlude or reshape the accessible antigenic surface.
