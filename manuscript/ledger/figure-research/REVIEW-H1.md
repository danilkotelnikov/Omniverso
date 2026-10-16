# REVIEW-H1: adversarial read of fig_arch_h, fig_state_h, fig_modules_1_h

Reviewer did not build these figures. Date 2026-10-16. Sources read: `figs/<key>_h.html`,
`plots/fig_arch_h.py`, `plots/fig_modules_1_h.py`, `notes/<key>_h.md`, `tables/fig_arch.md`,
`tables/fig_state.md`, `tables/fig_modules_1.md`, `tables/fig_modules_1_contacts.csv`,
`tables/fig_modules_1_arpeggio_inter.csv`, `struct/ASSETS.md`, `struct/out_G/stateh.data.json`,
`assets/pdb/1MEL_CA.cif`, `code/training/models.py`, `code/training/configs/reference_2gpu.json`,
sections 202, 203, 205, 206, 207, 212, 600, `BRIEF-H.md`. The three PNGs in `out/` were opened to
confirm that each string below is actually drawn.

Severity: **H** = a hostile reviewer can read it as a result or as a contradiction of the text;
**M** = wrong or incomplete against code/section; **L** = wording or provenance hygiene.

---

## 1. fig_arch_h

### 1a. Drawn statements that are overclaimed, wrong or inconsistent

| # | Exact drawn string | Problem | Evidence | Fix |
|---|---|---|---|---|
| A1 **H** | `sampling: repeat from noise, then decode` | Drawn in plain ink (`color: INK`, not dashed, no status mark) at the output of panel b, i.e. inside the solid-indigo **implemented** denoiser row. The base model has no sampler. Section 205 line 5: "The sampler, the master clock that drives it and the density formula belong to the full system, **and the base model draws no sample**." The code has no ODE integrator: `flow_sample` (`code/training/models.py:364`) is the *training* interpolation (draws `tx`, `tz`, calls `flow_interpolate`), used only at `code/training/train.py:981`. The master-clock factors `t_x'(u)`, `t_z'(u)` that a real sampler needs (205 line 55) are not drawn either. This line is also not recorded anywhere in `tables/fig_arch.md` Table 6, so it is a new claim, not demoted content. | `figs/fig_arch_h.html:177`; `sections/205-generative-model.md:5`, `:59`; `code/training/models.py:364-376` | Either delete it, or mark it as designed: dashed, white/`full` family, and reword to `sampling (full system): repeat from noise, then decode`. The grammar already has the designed mark (`fig_state_h` bands, `fig_modules_1_h` chips); this note does not use it. |
| A2 **H** | `Noised 1MEL` | The picture is `series__t1`, the toy straight interpolation at t_x = 0.4375 between Gaussian noise and the C-alpha atoms of 1MEL chain A (`struct/ASSETS.md:18`). No drawn string says it is a toy or an illustration. BRIEF-H rule 3 requires a toy panel to say so; BRIEF-H section for fig_arch states the two pictures stay "labelled 'deposited reference' and **'toy interpolation'**"; `notes/fig_arch_h.md:18` also asserts the label is "Toy interpolation". `tables/fig_arch.md` Table 6 records that the footnote sentence "Pictures: deposited 1MEL, toy interpolation." was **dropped to the caption**, so the only toy marker left the plate. As drawn, a reviewer may read the dot cloud as a noising step applied by the model to real data in training. | `figs/fig_arch_h.html:93`; `BRIEF-H.md:30`, `:50`; `tables/fig_arch.md` Table 6 row "Footnote sentence" | Restore the marker on the plate: `Toy interpolation of 1MEL` or `Noised 1MEL (toy)`. One word. |
| A3 **M** | `Latent` / `8 numbers` | No per-residue unit. The input pills carry `169 per residue` 70 mm to the left; the latent, state and velocity pills carry none. The figure's own ten-second test records the misreading: "The top row takes a protein's atom numbers, **packs them into 8 numbers** and rebuilds the atoms" (`notes/fig_arch_h.md:11`). Code: `Encoder.latent_head = Linear(width, 8)` applied per residue (`models.py:179,198`); 202 line 9 "one latent `z_i` ∈ R^8 **per residue**". A whole-complex 8-number bottleneck would be a wildly different claim. | `figs/fig_arch_h.html:66`; `notes/fig_arch_h.md:11`; `code/training/models.py:179`; `sections/202-state-and-geometry.md:9` | `Latent / 8 per residue` (same word count). Table 6 already assigns "Sizes are numbers per residue" to the caption; put it on the plate instead, where the misreading happens. |
| A4 **M** | `Encoder` `×12` / `compresses each residue`; `Decoder` `×12` / `rebuilds each residue` | "each residue" invites "independently". Both stacks are `SequenceStack` of 12 `SequenceBlock`s with full self-attention over residues (`models.py:115-160`, `163-232`), so `z_i` is contextual: it depends on every residue of the complex. Panel c's `Attention / residues read each other` is attached by dashed zoom lines to the **denoiser** block only, so it does not repair the reading for panel a. | `figs/fig_arch_h.html:62,69`; `code/training/models.py:171-178, 209-216` | Sub-line `compresses residues in context`, or add to the caption the Table 6 sentence "The encoder and the decoder use the same block without the pair features" with the word *attention* in it. |
| A5 **M** | `training: encoder latent` / `of a structure, plus noise` | Two inaccuracies. (i) **"plus noise"** describes additive noising; the code and section 205 use a convex interpolation, `z_{t_z} = (1 - t_z) z_0 + t_z z_1` (`models.py:357-361`, 205 line 51). At t_z = 0 the state is pure noise and contains none of the latent. (ii) **"encoder"** omits *frozen*: section 206 line 3 "The encoder is then frozen… the velocity network learns… from the latents that the **frozen** encoder returns in evaluation mode"; 205 line 75 the same. The dashed grey arrow from the panel-a latent pill to the panel-b state pill, with no "frozen", can be read as end-to-end training of autoencoder and denoiser together. `tables/fig_arch.md` Table 6 does carry the frozen sentence, but only for the caption. | `figs/fig_arch_h.html:175-176`; `code/training/models.py:357-376`; `sections/205-generative-model.md:51,75`; `sections/206-cycle1-training.md:3` | `training: frozen encoder latent / mixed with noise` (same length). |
| A6 **M** | `Pair builder` (block, no sub-line), fed only by the `C-alpha distances` tile | The code builds the pair tensor from **three** terms: `distance_to_pair(bins) + separation_to_pair(separation(sep)) + chain_pair(same_chain)` (`models.py:324-328`); section 205 line 87 "The pair representation is the sum of three terms". The plate shows one. The author knows (`notes/fig_arch_h.md:58`, Table 6 row "Pair builder inputs other than distances"), and BRIEF-H itself only asked for distances, so this is a completeness defect, not a brief violation — but as drawn the figure asserts a one-input pair builder. | `figs/fig_arch_h.html:105-108`; `code/training/models.py:284-287, 324-328`; `sections/205-generative-model.md:87-89` | Restore the sub-line `distances, spacing, chain flag` (Table 6 prices it at 4 words), or ensure the caption sentence is mandatory, not optional. |
| A7 **M** | `One Sequence block, enlarged` (group title of panel c) | The drawn block has no **pair update**. In the reference configuration `pair_option: "every_layer"` (`configs/reference_2gpu.json`), so `update_pair=True` in **all 14** denoiser blocks and each one runs `pair = pair + pair_mlp(pair)` before attention (`models.py:73-88, 85-88`); section 205 line 91 "The default updates it in all 14 layers". The drawn `Pair features 256` pill therefore has an input arrow and no output, which is wrong for every block of the default denoiser. The title says "One Sequence block", not "the parts of a Sequence block". | `figs/fig_arch_h.html:143-171`; `code/training/models.py:73-88`; `sections/205-generative-model.md:91` | Either draw the residual pair update (one small block + one return arrow), or retitle: `One Sequence block, enlarged (pair update not drawn)`. |
| A8 **L** | Colour key `atom positions / latent / pair / other data` (bottom strip) | Drawn, but `notes/fig_arch_h.md:21,57` and `tables/fig_arch.md` Table 6 both state "no key in the figure (word limit)". Notes and demotion table are stale against the built page. The word budget claim ("130 by qa_fig.py, limit 130, met with no slack") must be re-checked, because the key and the two new notes were added after that count. | `figs/fig_arch_h.html:179`; `notes/fig_arch_h.md:21,57`; `tables/fig_arch.md` Table 6 | Update the notes and Table 6; re-run `qa_fig.py fig_arch_h.G` and record the real word count. |
| A9 **L** | `Autoencoder` / `255,873,676 parameters`; `Denoiser` / `153,102,091 parameters` | Numbers correct (verified below), but presented bare. They are counts of a module built on the meta device, not of a trained model, and no plate string says the networks are untrained. The footnote "No Omniverso output is shown" covers outputs, not training status. | `figs/fig_arch_h.html:38,87`; `sections/205-generative-model.md:95`; `HANDOFF.md:32` "No trained model" | Caption must say "trainable parameters of the specified networks; no trained weights exist". No plate change needed. |

### 1b. Numeric verification

Verified by re-deriving every count by hand from `code/training/models.py` and
`code/training/configs/reference_2gpu.json` (no torch needed; `distance_centres` is a
`register_buffer`, correctly excluded):

| Drawn | Independent recomputation | Verdict |
|---|---|---|
| `255,873,676 parameters` (Autoencoder) | block without pair path = 2×LN(768) + Lin(256→4608) + Lin(768→2304) + Lin(768→768) + Lin(768→6144) + Lin(3072→768) = **10,634,496** (= 205 line 95). Encoder = 130,560 + 197,376 + 256 + 12×10,634,496 + 1,536 + 6,152 = **127,949,832**. Decoder = 9,216 + 197,376 + 256 + 12×10,634,496 + 1,536 + 85,359 + 16,149 = **127,923,844**. Sum = **255,873,676** | exact ✔ |
| `153,102,091 parameters` (Denoiser) | 9,216 + 197,376 + 197,120 + 33,024 + 33,024 + 512 + 7,936 + 14×(10,634,496 + 3,072 + 263,424) + 1,536 + 2,307 + 6,152 = **153,102,091** | exact ✔ |
| `169 per residue` = `111` + `37` + `21` | `Encoder.input = nn.Linear(111 + 37 + 21, width)` (`models.py:167`); 202 line 9 | ✔ |
| `Latent` `8` | `latent_width: 8` (config); `latent_head = Linear(768, 8)` | ✔ |
| `Noisy state, 11` = `3` + `8` | `FlowDenoiser.input = Linear(3 + latent_width, width)` (`models.py:278`); 202 line 15 "11 numbers per residue" | ✔ |
| `projected to 768`, `Hidden stream 768` | `width: 768` (config); 205 line 81 | ✔ |
| `pair features, 256`, `Pair features 256` | `pair_width: 256` | ✔ |
| `condition, 256`, `Condition 256` | `cond_width: 256`; time MLP 512→256→256 (`models.py:281-283`) | ✔ |
| `Encoder ×12`, `Decoder ×12` | `ae_layers: 12`; 205 line 81 "The encoder and decoder have 12 blocks" | ✔ |
| `Sequence block ×14` | `denoiser_layers: 14`; 205 line 81 "and the denoiser has 14" | ✔ |
| `Atom positions 111` / `Residue scores 21` (outputs) | `coordinate_head = Linear(768, 111)`, `residue_head = Linear(768, 21)` (`models.py:217-218`) | ✔ |
| `Coordinate velocity 3` / `Latent velocity 8` | `Linear(768, 3)`, `Linear(768, 8)` (`models.py:299-300`); 205 line 85 | ✔ |
| `3 coordinates kept` (bypass) | `Decoder.input = Linear(3 + latent_width, ...)`, fed `atoms[:, :, 1]`, the centred C-alpha (`models.py:205, 245`); 202 line 9 | ✔ |
| `Modulation / shift, scale, gate` | `modulation = Linear(cond_width, 6*width)` → `shift1, scale1, gate1, shift2, scale2, gate2` (`models.py:64, 89-91`) | ✔ |
| `Gated feed-forward` | `ff_in = Linear(768, 8*768)`, split into value and gate, `ff_out = Linear(4*768, 768)`, `SiLU(gate) * value` (`models.py:68-69, 108-111`); 205 line 83 | ✔ |
| tile = C-alpha distances binned to 30 centres 1…30 Å | `plots/fig_arch_h.py:52` vs `distance_centres = linspace(1, 30, 30)` and `torch.bucketize` on midpoints (`models.py:288, 313-318`); 205 line 89 | ✔ |
| `training: encoder latent of a structure, plus noise` | **FAILS**: interpolation, not addition; encoder is frozen. See A5 | ✘ |
| `sampling: repeat from noise, then decode` | **FAILS**: 205 line 5, the base model draws no sample; no sampler in `code/`. See A1 | ✘ |

### 1c. Verdict

**FIX.** The arithmetic and every tensor size are exact; the problems are claim status and units.
Blocking: A1, A2. Should fix: A3, A4, A5, A6, A7. Hygiene: A8, A9.

---

## 2. fig_state_h

### 2a. Drawn statements that are overclaimed, wrong or inconsistent

| # | Exact drawn string | Problem | Evidence | Fix |
|---|---|---|---|---|
| S1 **H** | `in the model ($m$): 130` with definition `assembled residues of the molecule` | The definition is asserted as a property of the molecule on screen, and it is false for 1MEL. The page's own `observed` lane shows 132 positions with coordinates (2–133) out of a 148-position entity sequence, yet `m` stops at 131, so residues 132 and 133 carry coordinates and letters and are outside "the model". 130 is the manuscript's **chosen example count** (202 line 25, "with n_m = 130"), not a count of this chain. The author records the point (`notes/fig_state_h.md:63` "130 is not the chain"). The footnote "masks and loop spans are illustrative" is 100 mm away at the page floor and does not attach to the word "assembled". | `figs/fig_state_h.html:74`; `struct/out_G/stateh.data.json` (`with_coords: 132`, `m: [[2,131]]`); `sections/202-state-and-geometry.md:25` | Put the status in the entry itself: `in the model ($m$): 130` / `assembled residues; count chosen for this example`. Three words. The sub-line "illustration, not to scale" currently qualifies only the box sizes. |
| S2 **M** | `may move ($e$): 20` with definition `transported residues: coordinates change` | Incomplete and therefore wrong in kind. The transported state is `q_i = (x_Cα,i, z_i)`, 3 coordinates **and** 8 latent numbers; 202 line 9 "The flow transports only the C-alpha position **and the latent** of each residue"; 209 line 5 "the C-alpha positions **and 8-number latents** of the n_e transported residues". A reader of this figure plus fig_arch_h learns that `e` moves coordinates only, which would make the latent block unconditioned on the mask. | `figs/fig_state_h.html:75`; `sections/202-state-and-geometry.md:9,23`; `sections/209-maturation.md:5` | `transported residues: coordinates and latent change` (two words), or `transported residues: their 11 numbers move`. |
| S3 **M** | `loops` lane with `H1`, `H2`, `H3` boxes (spans 26–32, 52–57, 99–122 drawn only as positions on the ruler) | No "not IMGT" anywhere on the plate. BRIEF-H for fig_state asks explicitly for "loops (chosen spans, **not IMGT**)"; `notes/fig_state_h.md:17` claims the figure says it; it does not. The sister plate `fig_modules_1_h` does draw "chain A numbering (not IMGT)". Section 203 line 39 states masks are selected from **IMGT labels**, and 203 line 23 "Masks are built from IMGT labels and chain identifiers, **never from raw indices**"; the IMGT windows are CDR1 27–38, CDR2 56–65, CDR3 105–117 (203 Table `tab_203_regions`). A reviewer who maps the drawn numbers onto that table concludes the figure's masks violate the contract. | `figs/fig_state_h.html:38,113`; `BRIEF-H.md:53`; `sections/203-immunoglobulin-contract.md:23,25-32,39` | Add `(not IMGT)` to the `b` sub-line, which already reads "sequence and observed: data; m, e, d: illustration". Two words. |
| S4 **M** | `Base model` / `three sets equal` and `Full system` / `nested sets` (status bands) | Two issues. (i) BRIEF-H asks to "keep the statement **'base model: e = d = m'** visible as a small status chip"; the equation is gone, replaced by the prose "three sets equal", which does not say *which* three or that the base model **sets** them equal (202 line 27: "The base model sets e_res = d_res = m_res for every complex"). (ii) In the built PNG the `Full system` band shows no dashed outline, so the designed-versus-implemented contrast rests on the two words alone; the page passes `dashed: true` but the kit/band path appears to drop it (the same kit defect is documented for pills and stages in `notes/fig_modules_1_h.md:105`). | `figs/fig_state_h.html:87-88`; `out/fig_state_h.G.png`; `BRIEF-H.md:53`; `sections/202-state-and-geometry.md:27` | Restore `$e = d = m$` as the base-model sub-line; add a local CSS rule for `.band.fam-full` as the sister page does for `.pill.dashed` and `.stage.fam-full`. |
| S5 **L** | `may mutate ($d$): 12` / `design-mutable: the amino acid may change` | Correct against 202 line 23 ("the residues whose category may change"). Noted only because `notes/fig_state_h.md` is stale: it documents the words as "rebuild (m)", "move (e)", "redesign (d)" and the bands as "Base model e = d = m" / "Full system d ≤ e ≤ m" throughout (lines 12, 17, 18, 61). The built page uses "in the model / may move / may mutate". The notes do not describe the figure that exists. | `figs/fig_state_h.html:26,76`; `notes/fig_state_h.md:12,17,18,61` | Rewrite the notes against the built page before the author's read, or the next reviewer audits the wrong strings. |
| S6 **L** | colour of `d` | Three different values for the same set: page `DARK = '#7E2F2F'` (`figs/fig_state_h.html:24`), render record `"d": "#7C2D2D"` (`struct/out_G/stateh.data.json`), notes "d dark rose `#AC3F3F` (rose edge tone)" (`notes/fig_state_h.md:16,25,57`). The contrast argument in the notes (5.9:1, "decide whether a text-bearing dark rose is allowed") is computed for `#AC3F3F`, which is not what is drawn. | as cited | Pick one value, propagate to page, render script and notes, recompute the white-on-dark contrast for the value actually used. |
| S7 **M** (section side) | — | The plate is inconsistent with its own cross-references. 202 line 3 "`fig_state` **a to c** draws the residue packet, the masks and the coordinate profiles" — the plate draws a VHH render, a sequence viewer and a set key, no residue packet and no coordinate profiles. 202 line 81 "`fig_state` **c** shows the first two counts" (D = 1,427 and D = 1,430) — panel c shows the nested sets, and neither number appears anywhere on the plate. `{{IMG:fig_state}}` sits in 204 (data), not in 202. 202 line 25 and 203 line 39 cite **panel b** for the masks on one VHH sequence, and that one is correct. | `sections/202-state-and-geometry.md:3,25,81`; `sections/204-data.md:5`; `sections/203-immunoglobulin-contract.md:39`; `tables/INDEX.md:56` | Lead must edit 202 lines 3 and 81 and move `{{IMG:fig_state}}` to 202 after "Masks and the state schema". Flagged in `notes/fig_state_h.md:64`; listing it here so it is not lost. |

**Not a finding, checked and clean:** the nested boxes are drawn far from the area ratio of
130 : 20 : 12, but the panel sub-line says `illustration, not to scale`, which covers it.
The five zero-occupancy residues 73–77 are drawn inside `m` and carry a distinct hatch and a
key entry, so the plate does not hide them. The proposed caption clause in
`notes/fig_state_h.md:35` ("as the text allows modelled gaps in pretraining rows") has **no
support in section 202** — 204 line 42 gates atoms into the *contact set* above occupancy 0.50
and says nothing about masks. Do not use that clause.

### 2b. Numeric verification

Re-derived from `assets/pdb/1MEL_CA.cif` and `struct/out_G/stateh.data.json`:

| Drawn | Check | Verdict |
|---|---|---|
| 148-letter sequence in panel b | `len(SEQ) == 148`; chain A C-alpha records of `1MEL_CA.cif` = 132 rows, `label_seq_id` 2…133, and the three-letter codes map exactly onto `SEQ[1:133]` (zero mismatches) | ✔ |
| `coordinates, occupancy above 0: 127` | 132 with coordinates − 5 at occupancy 0 = 127 | ✔ |
| `occupancy 0: 5` | positions 73–77, sequence `DNAKN` (`SEQ[72:77]` = `DNAKN`); the CIF header records "Residues A73-A77 have occupancy 0 in the entry" | ✔ (the committed CIF drops the occupancy column, so 127/5 rests on `stateh.data.json` + that header comment, not on the committed file) |
| `no coordinates: 16` | 148 − 132 = 16, runs [1,1] and [134,148]; 127 + 5 + 16 = 148 | ✔ |
| `in the model ($m$): 130` | `m = [[2,131]]` → 130 | ✔ as a count of the drawn run; ✘ as a property of 1MEL (S1) |
| `may move ($e$): 20` | `[[27,31],[52,56],[97,106]]` → 5 + 5 + 10 = 20 | ✔ |
| `may mutate ($d$): 12` | `[[28,29],[54,55],[99,106]]` → 2 + 2 + 8 = 12 | ✔ |
| nesting d ⊆ e ⊆ m | holds entry by entry; the page asserts it at build time and throws otherwise (`figs/fig_state_h.html:43-45`) | ✔ |
| 130, 20, 12 against the manuscript | 202 line 25 "n_m = 130, n_e = 20 and n_d = 12" | ✔ |
| loop spans 26–32, 52–57, 99–122 | `struct/ASSETS.md:7` "CDRs by sequence index (label_seq_id) … H1 26-32, H2 52-57, H3 99-122" | ✔ against ASSETS.md; ✘ against the IMGT contract of 203 unless labelled (S3) |

### 2c. Verdict

**FIX.** Every count and the whole sequence are exact and the data/illustration split is drawn
honestly. Blocking: S1, S3. Should fix: S2, S4. Hygiene: S5, S6. S7 is for the lead.

---

## 3. fig_modules_1_h

### 3a. Drawn statements that are overclaimed, wrong or inconsistent

| # | Exact drawn string | Problem | Evidence | Fix |
|---|---|---|---|---|
| M1 **H** | Whole of panel b: `Proposed training scheme: JEPA (not implemented)`, `Visible context` / `CDR loops hidden`, `Hidden CDR loops`, `Online encoder / reads the visible part`, `Target encoder / reads the hidden part`, `Compare / distance between the two latents is made small` | **There is no antigen anywhere in panel b.** The drawn scheme is a single-chain masked-loop JEPA on the VHH residue axis (1 to 133). Section 207 specifies something else: "Interface-JEPA … is a predictive representation layer for antibody-**antigen interfaces**. It reconstructs masked **interface** targets in latent space" (207 line 68); the contact target is a pair tensor of shape `|V_B| × |V_A| × (4 + B_d + B_o)` over antibody **and** antigen residues (207 line 70); `V_B` is "taken over the full variable domain R_V and **not the loops alone**" (207 line 70). The figure therefore depicts a different architecture from the one the manuscript specifies, and the drawn masked units (CDR loops of one chain) are the opposite of the specified scope. The title also drops "Interface", so the plate names a generic method. `notes/fig_modules_1_h.md:116` only says the loop choice is illustrative; it does not say the antigen is missing. | `figs/fig_modules_1_h.html:78, 91-92, 102-103, 105, 116`; `sections/207-conditioning-and-jepa.md:66-70` | Draw the antigen side: a second strip or token lane entering both encoders, and a pair-shaped target. At minimum retitle `Proposed training scheme: Interface-JEPA (not implemented)` and add one drawn line `antigen side not drawn; targets are antibody-antigen pairs`. As it stands this is a rework, not a label fix. |
| M2 **H** (plate × manuscript) | panel letters `a`, `b` | The manuscript treats `fig_modules` as one six-panel figure. 207 line 3: "**Panel a** of `fig_modules` shows **the conditioning path** and panel b shows Interface-JEPA" — panel a of this plate is a native contact map, not the conditioning path. 212 line 3: "Panels a and b show **antigen conditioning** and Interface-JEPA", plus panels c (guidance/SMC, 208 line 3), d (maturation, 209 line 3), e (judging + liability, 210 line 3, 211 line 3) and f (selection, 212 line 3) — none of which exist on this plate. Worst: **600 line 15** declares "The schematic pictures of antigens and antibody variable domains in `fig_system` and **`fig_modules`** … were created with BioRender … They are schematic and **do not show measured or predicted structures**." The 3D inset of this plate is a ChimeraX render of the **deposited coordinates of 1MEL**. If this plate ships as `fig_modules`, the declarations section carries a false provenance statement about artwork and about measured structures. | `sections/207…:3`; `sections/208…:3`; `sections/209…:3`; `sections/210…:3`; `sections/211…:3`; `sections/212…:3`; `sections/600-declarations.md:15`; `notes/fig_modules_1_h.md:38,121` | Lead decision, then edits: either this plate gets a new key (and `fig_modules` keeps its six panels) or 207, 208, 209, 210, 211, 212 and **600** are all rewritten. The 600 edit is not optional. |
| M3 **M** | `PDB 1MEL, chain A numbering (not IMGT); atoms within 4.5 Å` (panel a sub-line) | True of the **pair set**, false of some **tile types**. The residue pair set is the minimum heavy-atom distance ≤ 4.5 Å (max in the table 4.48 Å). The Arpeggio classes come from a separate run at interacting distance 5.0 Å with each class's own geometry, and three typed records exceed 4.5 Å: `TYR32`–`TRP62` `OF` (offset face-to-face) at **4.82 Å** and **5.20 Å** (plane–plane), and `ALA104`–`TRP108` `AMIDERING` at **5.26 Å** (group–plane). Those three records are what produces the `π` mark on two tiles. The sub-line as drawn says every mark on the map follows from atoms within 4.5 Å. | `figs/fig_modules_1_h.html:34`; `tables/fig_modules_1_arpeggio_inter.csv` (526 records; `type` field has 2 plane-plane, 2 atom-plane, 2 group-plane); `notes/fig_modules_1_h.md:48` (`-i 5.0`) | Sub-line: `pairs within 4.5 Å; types by Arpeggio (5.0 Å run, own geometry)`, or move the qualifier into the key line that already exists ("No specific type: within 4.5 Å, no interaction class reported"). |
| M4 **M** | key entry `Star: backbone atom` | Ambiguous about which side. Of the 9 hydrogen-bond pairs, **7** have a backbone N/O on **either** side (that is the drawn rule) but only **6** have one on the **VHH** side: `SER105`(OG) – `VAL109`(N) is starred although the nanobody atom is a side chain. The ten-second test in the notes records exactly the wrong reading: "all the hydrogen bonds are there, **mostly through the backbone**" (`notes/fig_modules_1_h.md:101`), which is a claim about paratope chemistry (backbone-mediated bonds are far less sequence-specific) and is the kind of sentence that ends up in a caption. | `figs/fig_modules_1_h.html:69`; `tables/fig_modules_1_contacts.csv` (`hbond_backbone` = yes on 7 rows; atom pairs `N-OD1`, `O-NE1`, `O-N`, `N-O`, `N-O`, `OG-N`, `N-OD1;N-OD2`) | `Star: backbone atom on either side`, and keep "6 of 9 on the nanobody side" for the caption. |
| M5 **M** | key entry `Polar contact` (code `p`, 5 tiles) | The class folds **two** Arpeggio contact names: `polar` (donor/acceptor ≤ 3.5 Å, no angle test) and `weak_polar` (the distance-only superset of the weak hydrogen bond, i.e. C–H donors), per the mapping in `notes/fig_modules_1_h.md:48`. The raw inter table holds 11 `polar` and 14 `weak_polar` atom records. Nothing on the plate says the `p` tile may rest on a weak-polar record only. | `figs/fig_modules_1_h.html:68`; `tables/fig_modules_1_arpeggio_inter.csv`; `notes/fig_modules_1_h.md:48` | Caption sentence listing the mapping; no plate change needed, but it must be in the caption, not only in the notes. |
| M6 **M** | `VHH (nanobody) residues, by CDR (binding loop)` + strips `CDR-H1 26–32`, `CDR-H2 52–57`, `CDR-H3 99–122` | True for this complex under these spans (all 18 contacting VHH residues fall inside them), but the reading "the paratope is loop-only" is exactly what section 207 argues against and builds its scope rule on: "The scope is the full domain because **framework residues often contact antigen** in single-domain antibodies. In 345 non-redundant single-domain complexes, IMGT position 66 lies in 50.4 percent of interaction-defined paratopes…" (207 line 58). The drawn `CDR-H3 99–122` is a 24-position structural-loop span; the IMGT CDR3 window of the manuscript's own Table `tab_203_regions` is 105–117, so by the manuscript's region table residues 99–104 and 118 are framework. The `(not IMGT)` sub-line is present and does most of the work, but nothing says the strips are wider than the IMGT CDRs. | `figs/fig_modules_1_h.html:36`; `plots/fig_modules_1_h.py:129`; `struct/ASSETS.md:7`; `sections/203…:25-32`; `sections/207…:58` | Caption: "H1/H2/H3 are structural loop spans by chain-A sequence index and are wider than the IMGT CDR windows of Table 203; no framework contact is implied to be absent in general." |
| M7 **L** | `Sticks: contact residues. Dashed: 9 hydrogen bonds` | The notes concede a reader cannot count nine in the dense left cluster because the lines overlap (`notes/fig_modules_1_h.md:37` point 5c, `:120`). The plate asserts a countable number the picture does not support. | `figs/fig_modules_1_h.html:53` | Keep the number (the table backs it) but add to the caption "several dashed lines overlap in the projection". |
| M8 **L** | source comment / notes, **not drawn**: `H3 Tyr108` | Wrong residue. The CDR-H3 leader ends on anchor `ca_A_108`; VHH position 108 is **GLU108** (`tables/fig_modules_1_contacts.csv`, and `SEQ[107] = 'E'` from the verified entity sequence). `Tyr107` and `Tyr106` are the nearby tyrosines. The error is in `figs/fig_modules_1_h.html:48` and repeated in `notes/fig_modules_1_h.md:37`. Nothing wrong is drawn, but an anchor described wrongly is an anchor nobody can re-check. | `figs/fig_modules_1_h.html:48`; `notes/fig_modules_1_h.md:37`; `tables/fig_modules_1_contacts.csv` | Correct both to `Glu108` (or move the leader to `ca_A_107`, Tyr107, which is a contact residue of the same loop). |
| M9 **L** | `Look for: CDR-H3 has 41 of 55 pairs and all 9 hydrogen bonds.` | Arithmetically exact (verified below) and correctly framed as an observation about a deposited complex. One residual risk: a "Look for" line next to a proposed-method panel reads as a lesson the method exploits. The footnote line "a: the 4.5 Å contact rule of training labels, JEPA targets and gate F-EPI" is the right defence and is drawn. No change required. | `figs/fig_modules_1_h.html:72, 120` | — |

### 3b. Numeric verification

Re-derived from `tables/fig_modules_1_contacts.csv` (55 rows) and
`tables/fig_modules_1_arpeggio_inter.csv` (526 INTER atom records):

| Drawn | Check | Verdict |
|---|---|---|
| `41 of 55 pairs` (CDR-H3) | pairs by group: H3 **41**, H2 **9**, H1 **5**; total **55**; `plots/fig_modules_1_h.py:34` asserts 55 | ✔ |
| `all 9 hydrogen bonds` | 9 residue pairs carry an `hbond` record, **all 9 in H3** (Ile102, Tyr103, Ala104 ×2, Ser105 ×3, Tyr106, Tyr118) | ✔ |
| grid 18 columns × 24 rows | 18 distinct VHH residues, 24 distinct lysozyme residues; `plots/fig_modules_1_h.py:54` asserts (18, 24); matches `struct/ASSETS.md:10` "24 residues by C-alpha count" | ✔ |
| backbone stars | `hbond_backbone == yes` on **7** of 9; the two without are `SER105`–`GLU35` (OG–OE2) and `TYR118`–`LYS116` (OH–NZ); on the VHH side alone it is 6 of 9 | ✔ as drawn, ambiguous as labelled (M4) |
| star placement in the one split h-tile | `ALA104`–`ALA107`, types `hbond;hydrophobic`, star replaces the `h` letter (`plots/fig_modules_1_h.py:108-112`) | ✔ |
| class counts behind the key | hbond 9, polar 5, weak hbond 4, carbonyl 2, hydrophobic 13, ring 3, no specific type 27; tiles with 1/2/3 types = 48/6/1; the three-type tile is `TYR106`–`ASN46` (w, φ, π), drawn without letters | ✔ (matches `notes/fig_modules_1_h.md:33-34`) |
| `ionic` absent between the chains | the INTER table contains no `ionic` and no `CATIONPI` record; classes present: proximal 498, hydrophobic 35, weak_polar 14, vdw_clash 12, polar 11, vdw 10, hbond 10, aromatic 7, weak_hbond 4, carbonyl 2, OF 2, CARBONPI 2, AMIDERING 2 | ✔ |
| `atoms within 4.5 Å` | max pair distance in the contact table **4.48 Å** ✔; but 3 typed records at 4.82, 5.20, 5.26 Å feed the `π` class (M3) | ✘ as a blanket statement |
| the three drawn H-bond tags | `Tyr118–Lys116` (OH–NZ 3.28 Å), `Ser105–Glu35` (OG–OE2 3.12 Å), `Tyr106–Asp52` (N–OD2 3.11 Å, second arm N–OD1 3.53 Å not drawn) — all real rows | ✔ |
| `CDR-H1 26–32`, `CDR-H2 52–57`, `CDR-H3 99–122` | `struct/ASSETS.md:7`, sequence index of chain A; also `struct/cx_common.py` `VHH_CDR` | ✔ against ASSETS.md; see M6 for the IMGT point |
| 4.5 Å contact rule shared by labels / JEPA target / gate F-EPI (footnote) | 207 line 49 `d_c = 4.5 Å`; 207 line 60 "Training labels (Y_ij = 1 when antibody residue i and antigen residue j lie within d_c), the contact target of Interface-JEPA and gate F-EPI share one residue scope, one atom mask and one cutoff" | ✔ |
| `moving average of weights` (online → target) | 207 line 72 `θ̄_{k+1} = μ_k θ̄_k + (1 − μ_k) θ_k`, μ from 0.996 to 1.0 | ✔ |
| `no gradient` | 207 line 68 "A target encoder, an exponential moving average of the online encoder, sees the masked native target and **passes no gradient**"; 207 line 75 `stopgrad` in the loss | ✔ |
| `Compare / distance between the two latents is made small` | 207 line 75, squared L2 between the normalised prediction and the stop-gradient normalised target | ✔ |
| `CDR loops hidden` / `choice of loops is illustrative` | 207 fixes no masking scheme, so the disclaimer is correct | ✔ as a disclaimer; ✘ as a depiction of the module, see M1 |

### 3c. Verdict

**REWORK (panel b), FIX (panel a).**

Reason for rework: panel b draws a single-chain masked-loop JEPA with no antigen on either
encoder and no pair-shaped target, which is not the Interface-JEPA that section 207 specifies
(interface targets, antibody × antigen pair tensor, full variable domain scope). The dashed
"not implemented" marking makes the *status* honest but not the *content*; a reader who takes
this plate as the module's picture will have the wrong architecture. M1 is not reachable by
relabelling.

Panel a is sound data work and can ship after the FIX list: M3 (4.5 Å qualifier), M4 (star
side), M5 and M6 and M7 (caption sentences), M8 (anchor residue name). M2 is a lead decision
with a mandatory edit to section 600.

---

## Cross-cutting

1. **Status marking is not uniform.** `fig_state_h` and `fig_modules_1_h` carry an
   implemented/designed contrast (bands, dashed chips); `fig_arch_h` carries none, and its two
   free-text notes (A1, A5) are the only strings on that plate that describe a procedure rather
   than a tensor. Both landed in plain ink. The designed procedure (`sampling`) got the same
   visual weight as the implemented one (`training`).
2. **Three notes files are stale against their built pages** (A8, S5, and `tables/fig_arch.md`
   Table 6's "no key in the figure"). A later reviewer auditing from the notes audits strings
   that are not on the plate.
3. **Toy/illustration markers are drifting off the plates into the captions.** `fig_arch_h`
   lost "toy interpolation" (A2) and `fig_state_h` lost "not IMGT" (S3), both to word limits,
   both against explicit BRIEF-H wording. A caption is editable by a copy editor; the plate is
   the artefact that circulates. Each costs one to three words.
4. **The `fig_modules` identity question (M2) blocks three sections and the declarations.**
   Nothing in the figure workspace can fix it; it needs the lead.
