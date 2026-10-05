# Asn deamidation and Asp isomerization liability motifs in antibody variable regions

> **SUBSTITUTION NOTICE.** The requested target — Lu X, Nobrega RP, Lynaugh H, et al., "Deamidation and isomerization liability analysis of 131 clinical-stage antibodies," mAbs 2019;11(1):45–57 (PMCID **PMC6343770**, not PMC6343779) — was **not retrievable** from this environment: PMC/Europe PMC serve a reCAPTCHA, and tandfonline.com returns HTTP 403 for both the HTML and PDF. Unpaywall lists only those two locations. **No content from Lu et al. is reproduced below.** This note is instead built on two sources whose full texts were verified: **Sydow et al., PLOS ONE 2014** (primary — experimental degradation data on antibody Fv Asn/Asp sites) and **Satława et al., PLOS Comput Biol 2024 ("LAP")** (secondary — motif prevalence across therapeutic vs natural repertoires). Each statement is attributed.

## The chemistry being screened for

- **Asn (N) deamidation**: Asn → succinimide intermediate → **iso-Asp** and **Asp**. Sydow detected all three species: "the succinimide intermediate, iso-Asp, and Asp." One hotspot yielded "only one product … which was shown to be Asp," which the authors read as evidence of "a **succinimide-independent degradation pathway**" — i.e. the canonical succinimide mechanism is not universal.
- **Asp (D) isomerization**: Asp → succinimide → iso-Asp, same intermediate, different starting residue.
- Both are **backbone-altering** modifications; when they occur in a CDR they can abolish or attenuate binding, and they generate charge heterogeneity.

## Motifs assessed (Sydow et al., verified)

- **Asn motifs**: **NG, NS, NT, NN**
- **Asp motifs**: **DG, DS, DT, DD, DH**
- **"All described sequence motifs except Asp-Thr and Asp-His were observed as degradation sites in the CDRs of our antibody collection."** (i.e. DT and DH were catalogued but never actually degraded in this dataset.)

**NOT verified from Sydow:** the motifs **NH** and **NA** (deamidation) and **Asp cleavage / hydrolysis motifs such as DP** are *not* part of the Sydow motif list. Do not attribute them to this paper. (LAP, below, does include hydrolysis/fragmentation as a separate liability class.)

## Experimental design and dataset (Sydow et al., verbatim)

- **"A collection of 37 different therapeutic IgG1, IgG2 and IgG4 mAbs (in-house as well as marketed products) was investigated."**
- Stress condition: **pH 6.0, 40 °C, 2 weeks**.
- **"Out of all 559 Asn and Asp residues in the Fv regions of the 37 mAbs, 60 residues (11%) exhibit quantifiable amounts of modification."**
- Classification by degree of modification in stressed samples: **hotspot = ≥3%**, **weak spot = ≥1% and <3%**, **reactive spot = <1%**. Counts: **21 hotspots, 14 weak spots, 24 reactive spots** (8 Asp and 11 Asn hotspots are used in the classifier).

## CDR vs framework, and motif ordering

- **"Strikingly, all degradation hotspots are located in the CDR loops."** The framework contributed **zero** hotspots in this dataset. (Mechanistically consistent: CDR loops are flexible and solvent-exposed; framework Asn/Asp are conformationally constrained.)
- **Rate/frequency ordering — Gly is the dominant risk partner:**
  - **Asn-Gly (NG)** accounted for **67%** of the Asn hotspots.
  - **Asp-Gly (DG)** accounted for **36%** of the (Asp) hotspots observed.
  - A novel **Asn-Asn (NN)** hotspot was found in mAb14.
  - **DT** and **DH** produced no degradation sites at all.
  - So the practical ordering is **NG ≫ other N-x**, and **DG ≫ other D-x**, with **DT/DH effectively inert** under these conditions. The n+1 residue's small size and lack of steric bulk (Gly) is what permits succinimide ring closure.
- Motif prevalence in therapeutics vs germline: frequencies were "comparable" to naturally occurring antibodies, with one exception — **"The only exception is the NT motif that is found twice as frequently in therapeutic mAbs than in IMGT."**

## Predictive limits of sequence motifs

For developability filters based on sequence motifs, the paper quantifies the resulting false-positive rate.

> **"This is a significant improvement to prediction based on solely primary sequence information, which led to a strong over-prediction in our dataset (Asp TPR = 1.0, FPR = 0.31; Asn TPR = 0.91, FPR = 0.41)."**

Read literally: **sequence-motif matching catches essentially all true degradation sites (TPR 1.0 / 0.91) at the cost of a 31–41% false-positive rate.** Only **60 of 559 (11%)** Fv Asn/Asp residues showed any quantifiable modification, and only 21 were hotspots. The authors state the problem plainly: **"the discrimination of both Asn/Asp degradation hotspots and stable Asn/Asp residues only based on primary sequence is prone to massive over-prediction."**

Their structure-based classifier (using local structural/dynamic descriptors rather than sequence alone) reaches **Asp: TPR = 0.94, FPR = 0.02; Asn: TPR = 0.95, FPR = 0.04**.

**Implication:** a liability-motif count is a *screening* signal with high recall and poor precision. It flags candidates for empirical forced-degradation study; it does not establish that a molecule will degrade, and removing every motif hit will discard mostly-innocent sequences.

## Corroboration from LAP (Satława et al., PLOS Comput Biol 2024 — verified full text)

- Scope: **618 therapeutic antibodies** (479 clinical-stage, 124 marketed) versus natural repertoires including **1,332,050 paired sequences** plus GenBank/patent/literature sequences.
- Motif catalogue: **"We cataloged a total of 70 motifs, of which we used 30 for further analysis that were repeated between sources or had strong scientific evidence."** Liability classes covered: **deamidation** (three severity tiers: high / medium / low), **isomerization**, **methionine oxidation**, **tryptophan oxidation**, **unpaired (extra) cysteine**, **fragmentation/hydrolysis** (two tiers), and **N-glycosylation**. *(The literal per-row motif strings live in the paper's Table 1, which is served as an image and could not be read verbatim — do not cite specific LAP regexes from this note.)*
- **Localisation:** "As expected, most of them are located in the Complementarity-Determining Regions (CDRs), confirming the typical approach of focusing on CDRs for liability detection that can reduce drug efficiency."
- **Baseline burden:** **"almost all antibodies contain an average of 3–4 such liability motifs in their paratopes, irrespective of the source dataset."** Motif presence is therefore *normal*, including in approved drugs — it cannot by itself be disqualifying.
- **Explicit caveat, verbatim:** **"Not all susceptible motifs will undergo a chemical reaction. Structural conformation or chemical conditions such as pH stress all impact the rate at which the sequence motifs will undergo modifications."**
- Also: **"The list of motifs employed here is not exhaustive as motifs outside of this compilation were also noted to undergo chemical modifications."**

## Limitations (stated)

- Sydow: **"the relatively small number of hotspots (8 Asp, 11 Asn) compared to non-hotspots"** — the classifier is trained on a small positive set. Also: "Classification with only residues embedded in the CDR loop led to less predictive statistical values."
- Sydow's result is conditioned on **one** stress condition (pH 6.0 / 40 °C / 2 weeks) in **37** IgG1/IgG2/IgG4 mAbs; hotspot rankings under low-pH or high-pH stress, or in other formats, may differ.
- The frequency statistics quoted are for **Fv/variable domains**; constant-domain liabilities are out of scope here.

## Supported use

Asn deamidation and Asp isomerization proceed via a succinimide intermediate to iso-Asp/Asp. **NG** and **DG** account for **67%** of Asn hotspots and **36%** of Asp hotspots, respectively; **DT and DH did not degrade under the tested conditions**, and **all** degradation hotspots occurred **in CDR loops**, with none in the framework. Only **11%** of Fv Asn/Asp residues showed measurable degradation, and sequence-motif screening produced **FPR 0.31 (Asp) / 0.41 (Asn)**; structure-aware prediction reduced these values to **0.02 / 0.04**. LAP independently reports an average of **3–4 liability motifs per paratope** in both therapeutic and natural antibodies and states that **"Not all susceptible motifs will undergo a chemical reaction."** These results support motif counts as a high-recall triage signal that requires empirical or structure-aware follow-up.
