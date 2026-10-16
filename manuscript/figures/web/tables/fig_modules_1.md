# fig_modules_1: content moved out of the figure (2026-10-16)

The rebuild `figs/fig_modules_1_g.html` draws real data (a residue-distance map of PDB 1MEL, an interface render, mask strips, two toy sketches). The linear chains of named boxes of the design-E page failed the drop test (no drawn object between the boxes) and are listed here with their exact text, in reading order. Text in quotation marks is the string of `figs/fig_modules_1.html`, which is the string of `alt/src/fig_modules_1.py`. Place: caption list or a Word table under the figure.

## a. Antigen conditioning (panel title of the E page: "Contact-plan antigen conditioning")

Status bands of the E page: "Full system" over steps 2 to 4, "Base model" over step 5.

1. "Antigen structure" + "+ requested epitope" (input, bold label and sub-label)
2. "Residue encoder" (full system)
3. Group of two parallel modules (full system): "Predicted contact plan", sub "soft, antibody to epitope"; and "Epitope chemistry", sub "charge, polarity, geometry"
4. "gate" (a dashed circle that both modules of step 3 feed)
5. "Base-model generator" (base model)
6. Note under step 5: "No global antigen embedding route."

Where the figure carries it: the antigen and epitope are the render and the apricot comb on the antigen axis; the colour key "Native distance, Å" of the map holds the native distances of the full chains of PDB 1MEL. The proposed plan is soft and covers movable antibody residues and requested epitope residues; the map is neither the plan nor a prediction of it. Not in the figure: steps 2 to 6.

## b. Interface-JEPA (panel title of the E page: "Interface-JEPA predicts masked latents")

Status band of the E page: "Full system" over the whole panel.

1. "Visible interface context" (input) -> "Online encoder" -> "Predictor", sub "masked units" -> "Compare in latent space", sub "predicted vs target latent"
2. "masked native target" (input) -> "Target encoder", sub "moving average, no gradient" -> up into "Compare in latent space", key "masked units" (hatched square)
3. Four heads under the online encoder: "Contact", "Complex", "Comparative maturation", "Generic polyspecificity"
4. Note under the heads: "Pair binding and affinity: separate assay heads"

Where the figure carries it: rows "visible context" and "illustrative CDR mask" on the antibody-residue axis, boxes "online encoder", "predictor", "target encoder", arrow label "no gradient", glyphs "prediction placeholder" and "target latent" (seven schematic cells per row, not width 8 and not width 256), bracket "compare". Renamed in the revision: "masked native target" is now "illustrative CDR mask" (the manuscript fixes no masking scheme), "predicted latent" is now "prediction placeholder". Not in the figure: "interface" (visible interface context), "native" (masked native target), "masked units" (sub-label of the predictor; the dashed gaps carry it), "moving average", the words "in latent space", the four heads and the note under them.

## c. Guided steps and particle resampling (panel title of the E page: "Guided steps and particle resampling")

Status bands of the E page: "Base model" over step 1, "Full system" over steps 2 to 5.

1. "Base-model generator", sub "state at time u" (base model)
2. "Clean-endpoint estimate"
3. "Utility gradient", sub "on the estimate"
4. "Metric + MGDA", sub "common direction, trust-radius cap"
5. "Weighted particles" (six discs of different sizes), note beside the loop arrow: "resample when a few weights dominate"

Where the figure carries it: panel c (label "Toy") draws step 4 (the trust-radius cap in a metric, one guided step twice): the black arrow is the capped guidance increment only, the grey arrow an "illustrative base drift", the dashed ellipse the "increment trust region"; panel d (label "Toy") draws step 5 (eight weighted particles before and after a deterministic midpoint resampling illustration, not the stratified scheme of section 208). Dropped from the figure in the revision: "state" (the dot, "state at time u"), "weighted" and "resampled" (column headers of panel d), "Native distances" (the former panel label; the key title is now "Native distance, Å"). Steps 2 and 3, the metric of the step and "MGDA" (common direction for several objectives) have no drawing; they are the clean-endpoint, utility, metric and min-norm equations of section 208 and go with the caption.

## Panel titles dropped from the figure (for the caption)

- a: Contact-plan antigen conditioning
- b: Interface-JEPA predicts masked latents
- c: Guided steps and particle resampling (in the rebuild the particles are panel d)

## Legend of the E page that the rebuild replaces

"Base model" (indigo, solid) and "Full system" (white, dashed) bands; hatched square "masked units"; grey: inputs. The rebuild keeps one band, "Full system" "designed" (all three modules are specified as a design in section 201), placed between panel a and panels b to d so that it covers b, c and d only; panel a is a measurement on a deposited structure.

---

# fig_modules_1_h (2026-10-16, palette G): what left the figure, and the contact table

The rework `figs/fig_modules_1_h.html` has two panels: a typed native contact profile of PDB 1MEL (data) with a 3D close-up, and the proposed JEPA training scheme (blocks, dashed). Everything below was in `fig_modules_1_g` and is not drawn in the new figure.

## Demoted from fig_modules_1_g

The two toys move to `figS_guid` (lead's decision). Exact strings of the old page, for the caption of that plate:

- Old panel c, "Toy": one guided step drawn twice. Legends "illustrative base drift" (grey arrow), "guidance increment" (black arrow), "increment trust region" (dashed ellipse), "uncapped" (dashed black arrow, right sketch only). Toy parameters: utility an anisotropic Gaussian; decoder metric G with semi-axes 14 and 4.6 (trust radius 1 in the G-norm); d = G^-1 grad U; alpha = min(1, 1 / norm of the step in G); step norms 0.72 and 1.75 give alpha = 1 and 0.571. The black arrow is the capped guidance increment of section 208 only; the grey arrow is an illustrative base drift drawn from the same point and not added to it.
- Old panel d, "Toy": eight weighted particles before and after a deterministic midpoint resampling illustration. Legends "area = weight" and "resample". Weights (0.50, 0.04, 0.02, 0.28, 0.03, 0.06, 0.04, 0.03); ESS = 1 / sum of squares = 2.96, below N_p / 2 = 4 (the trigger of section 208); offspring counts (4, 0, 0, 3, 0, 0, 1, 0). Not the stratified scheme of section 208 and not a run of it.
- Old panel a, the residue-distance map (127 x 132 cells, minimum heavy-atom distance, colour key "Native distance, Å" from 4.5 to 20, epitope comb on the antigen axis): replaced by the typed profile of the 55 residue pairs within 4.5 Å. The distances of all other pairs are no longer drawn.
- Old panel b strings: "visible context", "illustrative CDR mask", "online encoder", "predictor", "target encoder", "no gradient", "prediction placeholder", "target latent", "compare", "antibody residues" (axis title) and the ticks 50 and 100. The seven-cell latent glyphs (schematic, not 8 and not 256) are replaced by the two latent pills. Status band "Full system designed" is replaced by the dashed outline of every block, the dashed stage strip "Proposed training step" and the key chip "dashed = proposed, not implemented".
- Second pass of the new panel b (a single-chain masked-loop scheme; replaced in the third pass after the adversarial review because it had no antigen and no pair target): "Proposed training scheme: JEPA (not implemented)", "Visible context", "CDR loops hidden", "Hidden CDR loops", "choice of loops is illustrative", "Units: residues (features, coordinates); latent = learned code", "reads the visible part", "guesses the hidden part", "reads the hidden part", "distance between the two latents is made small", "code per hidden residue" (cut from the pills), and the footnote line "Native contacts of a deposited complex, not predicted. Scheme is proposed. No Omniverso output." (removed under the author's rule of 2026-10-16: no toy, illustration or not-a-result disclaimers in figures).
- Text kept out of the new figure, for the caption: the target encoder is an exponential moving average of the online encoder; the loss is the squared distance between the normalised predicted latent and the stop-gradient normalised target latent; anchor terms (contact BCE, distance Huber, residue term) and the variance and covariance anti-collapse terms act on the online branch; the four typed heads (contact, complex, comparative maturation, generic polyspecificity); "Pair binding and affinity: separate assay heads". All from section 207, Interface-JEPA.

## Contact table of PDB 1MEL (panel a)

Residue pair = one VHH residue (chain A) and one lysozyme residue (chain L), first copy, with any two heavy atoms within 4.5 Å (the contact definition of `struct/ASSETS.md` and of the epitope and contact target in section 207: heavy atoms, 4.5 Å, whole variable domain). 55 pairs, 18 VHH residues (CDR-H1 4, CDR-H2 4, CDR-H3 10) and 24 lysozyme residues. Numbering is the deposited author numbering of chain A of 1MEL (equal to the sequence index; not IMGT); loops by sequence index as in `struct/ASSETS.md`: CDR-H1 26-32, CDR-H2 52-57, CDR-H3 99-122. Types are the contact names that PDBe Arpeggio 1.4.4 reports for that residue pair (atom-atom records between the chains plus its ring and plane contacts). Files: `tables/fig_modules_1_contacts.csv` (this table with the hydrogen-bond atoms), `tables/fig_modules_1_arpeggio_inter.csv` (the 526 inter-chain atom records), `tables/fig_modules_1_arpeggio_raw.json.gz` (all 5,825 records of the run).

Mapping of Arpeggio contact names to the display classes (key order): h hydrogen bond = hbond; p polar contact = polar, or weak_polar when the pair has no hbond and no weak_hbond (polar contact is the distance-only superset of the hydrogen bond, weak_polar of the weak hydrogen bond); w weak hydrogen bond (C-H to O or N) = weak_hbond; c carbonyl contact = carbonyl; phi hydrophobic = hydrophobic; pi aromatic or ring contact = aromatic, OF, FE, EF, FT, OT, ET (ring against ring: stacking), CARBONPI, AMIDERING, DONORPI, CATIONPI, METSULPHURPI (ring against a non-ring group). Not types: proximal, vdw, vdw_clash, covalent. Codes are lower case so that they are not read as one-letter residue codes.

| VHH residue | Loop | Lysozyme residue | Min. distance (Å) | Display type | Hydrogen-bond atoms (VHH-lysozyme, Å); backbone atom in the bond | All Arpeggio contact names (count of atom records) |
|---|---|---|---|---|---|---|
| Ile29 | CDR-H1 | Leu75 | 3.83 | hydrophobic (phi) |  | hydrophobic:2, proximal:5 |
| Ile29 | CDR-H1 | Asp101 | 3.83 | no specific type |  | proximal:3 |
| Gly30 | CDR-H1 | Trp62 | 4.48 | no specific type |  | proximal:3 |
| Pro31 | CDR-H1 | Trp62 | 3.95 | no specific type |  | proximal:4 |
| Tyr32 | CDR-H1 | Trp62 | 3.21 | hydrophobic (phi); aromatic or ring (pi) |  | OF:2, aromatic:7, hydrophobic:6, proximal:28, vdw_clash:1 |
| Met53 | CDR-H2 | Arg61 | 4.15 | no specific type |  | proximal:2 |
| Met53 | CDR-H2 | Trp62 | 3.87 | no specific type |  | proximal:7 |
| Met53 | CDR-H2 | Arg73 | 4.4 | no specific type |  | proximal:2 |
| Gly54 | CDR-H2 | Arg61 | 4.16 | no specific type |  | proximal:11 |
| Gly54 | CDR-H2 | Arg73 | 3.4 | no specific type |  | proximal:5 |
| Gly55 | CDR-H2 | Asp48 | 3.52 | no specific type |  | proximal:11 |
| Gly55 | CDR-H2 | Arg61 | 3.22 | no specific type |  | proximal:14, vdw:1, vdw_clash:1 |
| Ile57 | CDR-H2 | Thr47 | 3.29 | polar contact (p) |  | proximal:10, vdw:1, weak_polar:2 |
| Ile57 | CDR-H2 | Asp48 | 4.01 | hydrophobic (phi) |  | hydrophobic:1, proximal:6 |
| Thr101 | CDR-H3 | Asn103 | 3.57 | hydrophobic (phi) |  | hydrophobic:1, proximal:13 |
| Thr101 | CDR-H3 | Ala107 | 4.34 | no specific type |  | proximal:3 |
| Ile102 | CDR-H3 | Trp62 | 3.87 | hydrophobic (phi) |  | hydrophobic:6, proximal:10 |
| Ile102 | CDR-H3 | Trp63 | 3.33 | weak hydrogen bond (w); hydrophobic (phi) |  | hydrophobic:4, proximal:16, vdw:1, weak_hbond:1, weak_polar:1 |
| Ile102 | CDR-H3 | Leu75 | 4.09 | hydrophobic (phi) |  | hydrophobic:1, proximal:1 |
| Ile102 | CDR-H3 | Asn103 | 2.81 | hydrogen bond (h) | N-OD1 2.81; backbone: yes | hbond:1, polar:2, proximal:20, vdw_clash:1, weak_polar:1 |
| Ile102 | CDR-H3 | Ala107 | 4.06 | no specific type |  | proximal:3 |
| Tyr103 | CDR-H3 | Trp63 | 2.89 | hydrogen bond (h) | O-NE1 2.89; backbone: yes | hbond:1, polar:1, proximal:10, vdw_clash:1 |
| Tyr103 | CDR-H3 | Asn106 | 3.61 | no specific type |  | proximal:5 |
| Tyr103 | CDR-H3 | Ala107 | 3.48 | polar contact (p); carbonyl contact (c) |  | carbonyl:1, proximal:25, weak_polar:1 |
| Tyr103 | CDR-H3 | Val109 | 4.3 | hydrophobic (phi) |  | hydrophobic:1, proximal:4 |
| Tyr103 | CDR-H3 | Arg112 | 3.81 | no specific type |  | proximal:11 |
| Ala104 | CDR-H3 | Gln57 | 3.29 | no specific type |  | proximal:4 |
| Ala104 | CDR-H3 | Ile58 | 3.36 | weak hydrogen bond (w); carbonyl contact (c) |  | carbonyl:1, proximal:9, weak_hbond:1, weak_polar:1 |
| Ala104 | CDR-H3 | Asn59 | 2.67 | hydrogen bond (h) | O-N 2.67; backbone: yes | hbond:1, polar:1, proximal:8, vdw_clash:2, weak_polar:1 |
| Ala104 | CDR-H3 | Trp63 | 3.6 | no specific type |  | proximal:14 |
| Ala104 | CDR-H3 | Ile98 | 3.79 | hydrophobic (phi) |  | hydrophobic:3, proximal:8 |
| Ala104 | CDR-H3 | Ala107 | 2.71 | hydrogen bond (h); hydrophobic (phi) | N-O 2.71; backbone: yes | hbond:1, hydrophobic:1, polar:1, proximal:12, vdw_clash:1, weak_polar:1 |
| Ala104 | CDR-H3 | Trp108 | 3.6 | hydrophobic (phi); aromatic or ring (pi) |  | AMIDERING:1, CARBONPI:1, hydrophobic:3, proximal:13 |
| Ser105 | CDR-H3 | Glu35 | 3.12 | hydrogen bond (h) | OG-OE2 3.12; backbone: no | hbond:1, polar:1, proximal:5, vdw:1 |
| Ser105 | CDR-H3 | Asp52 | 3.83 | no specific type |  | proximal:9 |
| Ser105 | CDR-H3 | Gln57 | 3.35 | polar contact (p) |  | proximal:9, weak_polar:2 |
| Ser105 | CDR-H3 | Asn59 | 4.36 | no specific type |  | proximal:8 |
| Ser105 | CDR-H3 | Ala107 | 3.45 | hydrogen bond (h) | N-O 3.45; backbone: yes | hbond:1, polar:1, proximal:8 |
| Ser105 | CDR-H3 | Trp108 | 3.83 | no specific type |  | proximal:11 |
| Ser105 | CDR-H3 | Val109 | 3.23 | hydrogen bond (h) | OG-N 3.23; backbone: yes | hbond:1, polar:1, proximal:10 |
| Tyr106 | CDR-H3 | Asn46 | 3.21 | weak hydrogen bond (w); hydrophobic (phi); aromatic or ring (pi) |  | AMIDERING:1, CARBONPI:1, hydrophobic:5, proximal:25, vdw:3, vdw_clash:3, weak_hbond:1, weak_polar:3 |
| Tyr106 | CDR-H3 | Thr47 | 3.26 | polar contact (p) |  | polar:1, proximal:8 |
| Tyr106 | CDR-H3 | Asp48 | 3.12 | polar contact (p) |  | proximal:20, vdw_clash:1, weak_polar:1 |
| Tyr106 | CDR-H3 | Ser50 | 4.1 | no specific type |  | proximal:3 |
| Tyr106 | CDR-H3 | Asp52 | 3.11 | hydrogen bond (h) | N-OD1 3.53, N-OD2 3.11; backbone: yes | hbond:2, polar:1, proximal:9, vdw:1 |
| Tyr106 | CDR-H3 | Asn59 | 4.11 | no specific type |  | proximal:8 |
| Tyr106 | CDR-H3 | Val109 | 3.58 | weak hydrogen bond (w) |  | proximal:4, weak_hbond:1 |
| Tyr107 | CDR-H3 | Val109 | 3.88 | hydrophobic (phi) |  | hydrophobic:1, proximal:6 |
| Tyr107 | CDR-H3 | Arg112 | 3.23 | no specific type |  | proximal:13, vdw_clash:1 |
| Glu108 | CDR-H3 | Thr47 | 4.18 | no specific type |  | proximal:1 |
| His111 | CDR-H3 | Arg112 | 4.4 | no specific type |  | proximal:2 |
| His111 | CDR-H3 | Asn113 | 4.14 | no specific type |  | proximal:4 |
| Tyr118 | CDR-H3 | Asn106 | 4.01 | no specific type |  | proximal:3 |
| Tyr118 | CDR-H3 | Arg112 | 3.26 | no specific type |  | proximal:13, vdw:2 |
| Tyr118 | CDR-H3 | Lys116 | 3.28 | hydrogen bond (h) | OH-NZ 3.28; backbone: no | hbond:1, polar:1, proximal:4 |

Counts: 55 pairs; 27 with no specific type (only proximal, vdw or vdw_clash records); 28 typed: hydrogen bond 9, polar contact 5, weak hydrogen bond 4, carbonyl contact 2, hydrophobic 13, aromatic or ring 3 (a pair with two or three types counts in each: 21 pairs have one type, 6 two types and 1 pair, Tyr106 with Asn46, three). Ring pairs: Tyr32 with Trp62 is a ring-ring contact (stacking, aromatic and OF records); Ala104 with Trp108 and Tyr106 with Asn46 are carbon-pi and amide-ring contacts. CDR-H3 holds 41 pairs, CDR-H2 9 and CDR-H1 5; all 9 hydrogen-bond pairs are in CDR-H3.

Backbone atoms in the hydrogen bonds (atom names N and O of the Arpeggio table): 7 of the 9 pairs have a backbone atom on one side or both (Ile102 N, Tyr103 O, Ala104 O and N, Ser105 N, Tyr106 N, Val109 N, Asn59 N, Ala107 O); the two pairs with side-chain atoms only are Ser105 OG with Glu35 OE2 and Tyr118 OH with Lys116 NZ. The Ala104, Ala107 and Val109 bonds are backbone bonds (alanine has no side-chain donor or acceptor; Val109 N and Ser105 N and Ala107 O are amide groups).

## Types that do not occur between the chains (checked in the raw table)

- ionic: 0 inter-chain records (17 records in the whole run, all within one chain). No salt bridge between the VHH and lysozyme under Arpeggio's ionic rule (opposite charges within 4.0 Å).
- cation-pi (CATIONPI): 0 inter-chain records (2 in the run, within one chain). DONORPI (5) and METSULPHURPI (2) also occur only within a chain. Halogen bond, metal complex: 0.
- Arg112 (lysozyme) against Tyr103, Tyr107, His111 and Tyr118 (VHH): Arpeggio reports only proximal (and vdw) for all four, so the tiles are "no specific type". A geometry check on the deposited coordinates (guanidinium C to the ring centroid, angle between that vector and the ring normal) gives Tyr103 5.30 Å and 66 degrees, Tyr107 4.80 Å and 35 degrees, His111 6.18 Å and 42 degrees, Tyr118 5.39 Å and 66 degrees. Tyr107 with Arg112 has a cation-pi-like geometry that Arpeggio does not call; a reviewer who requires a cation-pi class would need a second classifier (PLIP lists it as pi-cation).
- pi stacking: occurs once (Tyr32 with Trp62, aromatic and OF records), inside the pi class.
- carbonyl (2 pairs: Tyr103-Ala107, Ala104-Ile58), weak polar (14 inter-chain records) and weak hydrogen bond (4 records, 4 pairs) occur and have classes c, p and w.

## Hydrogen-bond cross-check (ChimeraX 1.10.dev202504170618 `hbonds`, default relaxed criteria, hydrogens from `addh`)

| Arpeggio hbond (VHH atom, lysozyme atom, distance Å) | Backbone atom | ChimeraX hbonds (donor, acceptor, D..A Å) |
|---|---|---|
| Ile102 N, Asn103 OD1, 2.81 | yes | Ile102 N, Asn103 OD1, 2.811 |
| Tyr103 O, Trp63 NE1, 2.89 | yes | Trp63 NE1, Tyr103 O, 2.886 |
| Tyr118 OH, Lys116 NZ, 3.28 | no | Lys116 NZ, Tyr118 OH, 3.284 |
| Ala104 O, Asn59 N, 2.67 | yes | Asn59 N, Ala104 O, 2.668 |
| Ala104 N, Ala107 O, 2.71 | yes | Ala104 N, Ala107 O, 2.713 |
| Ser105 N, Ala107 O, 3.45 | yes | Ser105 N, Ala107 O, 3.455 |
| Ser105 OG, Val109 N, 3.23 | yes | Val109 N, Ser105 OG, 3.230 |
| Ser105 OG, Glu35 OE2, 3.12 | no | Ser105 OG, Glu35 OE2, 3.123 |
| Tyr106 N, Asp52 OD2, 3.11 | yes | Tyr106 N, Asp52 OD2, 3.110 |
| Tyr106 N, Asp52 OD1, 3.53 | yes | (not reported) |

The same 9 residue pairs; 9 of the 10 Arpeggio atom pairs are also ChimeraX hydrogen bonds. The tenth, Tyr106 N to Asp52 OD1, is the second arm of a bifurcated bond that Arpeggio reports at 3.53 Å. The 3D picture draws one dashed line per residue pair (nine lines; for Tyr106 the OD2 arm).

ChimeraX `contacts` (van der Waals overlap at least -0.4 Å, a stricter test than 4.5 Å between heavy atoms) lists 33 residue pairs, all among the 55; it is not used in the figure.

