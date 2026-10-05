# Nanobody fundamentals (Muyldermans reviews)

## Primary source and why it was substituted

Full text verified: **Jovčevska I, Muyldermans S. "The Therapeutic Potential of Nanobodies." BioDrugs. 2020;34(1):11-26. PMC6985073.** Open access, Muyldermans senior author.

The two reviews named in the original request are paywalled (see front-matter `note`). Where this note quotes numbers, they come from the BioDrugs 2020 full text unless explicitly labelled otherwise.

## Numbering scheme

The review states that "amino acid numbering is according to the international ImMunoGeneTics (IMGT) information system." **All positions below are IMGT positions**, not Kabat. (IMGT↔Kabat for the hallmark tetrad: IMGT 42/49/50/52 = Kabat 37/44/45/47. That correspondence is verified from IMGT, not from this review — see `anarci-numbering.md`.)

## The hallmark tetrad (framework-2)

Classical VH → VHH substitutions at the four framework-2 hallmark positions, IMGT numbering:

| IMGT position | Classical VH | VHH / Nanobody |
|---|---|---|
| **42** | **V** (Val) | **F or Y** (Phe/Tyr) |
| **49** | **G** (Gly) | **E** (Glu) |
| **50** | **L** (Leu) | **R** (Arg) |
| **52** | **W** (Trp) | **G** (Gly) |

These four positions are the side of the domain that, in a conventional VH, is buried against VL. The review's functional statement is about the *polarity* change, quoted verbatim:

> "This increased frequency of occurrence of polar and charged amino acids at the solvent-exposed site of the autonomous VHH explains their enhanced solubility in polar solvents (i.e. water)."

That is the mechanism the parent documentation can cite for VHH solubility: the hydrophobic VL-facing patch (V/G/L/W) is replaced by a polar/charged patch (F-Y/E/R/G), so the domain is soluble as a monomer with no partner chain.

## CDR3 length statistics — exact numbers

Verbatim:

> "The CDR3 of nanobodies is on average **18 amino acids** long, which is substantially longer than the average **12- or 14-amino acid-long CDR3 loop of VH domains from mouse or human antibodies**, respectively."

So: **VHH mean CDR3 ≈ 18 aa; mouse VH ≈ 12 aa; human VH ≈ 14 aa.**

Species exception, verbatim:

> "A notable exception to this extended nanobody CDR3 loop are the llama nanobodies, where a fraction has a significantly shorter CDR3 consisting of only **4-8 amino acids**."

## Interloop disulfide bond — which CDRs, which species

Verbatim:

> "The presence of an additional interloop disulphide bond between either **CDR1 (in camels)** or **CDR2 (in llamas)** and **CDR3** reduces this entropic penalty..."

Scope note: the review gives the **CDR pairing and the species split** but **not** the cysteine residue numbers and **not** any prevalence percentage. Do not cite exact Cys positions (e.g. "Cys50-Cys100b") from this note — they are not in this source.

Paratope shape, verbatim: the long CDR3 forms "a finger-like structure or a convex paratope."

## Limitation — one requested claim NOT verified

The statement that **CDR3 folds back over the former VL interface** does **not** appear in this review. It is a real and widely made claim in the VHH structural literature, but it is not grounded by any source read for this corpus. The parent documentation must either (a) source it from a structural paper read in full (e.g. De Genst et al., PNAS 2006), or (b) not make it. Related-but-weaker claims that *are* grounded here: the hallmark tetrad occupies the solvent-exposed former-VL side, and the tetrad substitution is what makes the domain autonomously soluble.

Also not in this source: quantitative aggregation-resistance comparisons of VHH vs human VH domains. The review supports only the qualitative statement that nanobodies show "tolerance to increased temperature" and "resistance to proteolytic degradation", "all of which barely harm their antigen-binding capacity."

---

## Secondary source — abstract only

**Muyldermans S. "Applications of Nanobodies." Annu Rev Anim Biosci. 2021;9:401-421.** DOI 10.1146/annurev-animal-021419-083831. `access: abstract-only` — annualreviews.org serves abstract + metadata only; not in PMC.

Abstract, verbatim:

> "Unique, functional, homodimeric heavy chain–only antibodies, devoid of light chains, are circulating in the blood of Camelidae. These antibodies recognize their cognate antigen via one single domain, known as VHH or Nanobody. This serendipitous discovery made three decades ago has stimulated a growing number of researchers to generate highly specific Nanobodies against a myriad of targets. The small size, strict monomeric state, robustness, and easy tailoring of these Nanobodies have inspired many groups to design innovative Nanobody-based multi-domain constructs to explore novel applications. As such, Nanobodies have been employed as an exquisite research tool in structural, cell, and developmental biology. Furthermore, Nanobodies have demonstrated their benefit for more sensitive diagnostic tests. Finally, several Nanobody-based constructs have been designed to develop new therapeutic products."

Citable from this abstract only: heavy-chain-only antibodies are homodimeric and light-chain-devoid; antigen recognition is by a **single** domain (VHH/Nanobody); the domain is a **strict monomer**; discovery ≈ three decades before 2021.

## Cross-check with Muyldermans, FEBS J 2021 (also verified full text)

**Muyldermans S. "A guide to: generation and design of nanobodies." FEBS J. 2021;288(7):2084-2102. PMC8048825.** Open access. This source independently gives the hallmark tetrad as "predominantly **F/Y42, G/Q49, R50, G52**" — i.e. the same four IMGT positions, with a slightly broader allowed set at position 49 (G/Q as well as E). It also notes the "extra interloop disulphide bond" and that it is "frequently observed in camel-derived Nbs", consistent with the CDR1-CDR3 camel pairing above. It gives **no** CDR3 length statistics, so the 18/12/14 aa numbers rest solely on BioDrugs 2020.
