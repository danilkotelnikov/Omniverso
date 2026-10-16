# fig_system_g (grammar prototype 4, 2026-10-16 evening; notes synced 2026-10-16)

Page `figs/fig_system_g.html`; renders from `struct/render_assets.py` (groups c1, anat, series, poses); build `node build.mjs fig_system_g 178 design_tokens_E.json` (F1, F2 tokens remap the colours). 178 x 119 mm, type 6.5 to 9 pt, Arial only.

**Message.** A campaign names an antigen and an epitope; the implemented base model is unconditional; the designed system samples, evaluates and selects proposals for the campaign.

**Panels and data.**
- a: PDB 1MEL (camel VHH cAb-Lys3, chain A, with hen egg-white lysozyme, chain L), flat render, CDR loops in the darker tone of the chain, contact patch = every lysozyme residue with any atom within 4.5 angstrom of the VHH (24 residues; a contact definition of the deposited complex, not an epitope annotation and not evidence that a designed binder would target it). Drawn labels: Antigen, VHH, CDR-H1, CDR-H2, CDR-H3, contact patch.
- b: the VHH (1MEL chain A, label 'PDB 1MEL') and the Fv (PDB 1VFB chains B and A, label 'PDB 1VFB'): two different antibodies, shown only to name the two formats. Key: heavy chain, light chain.
- c: three cards. 'Campaign' (antigen with the contact patch; the binder to be designed is a dashed silhouette with '?'; sub-line 'antigen and epitope'), a plus, 'Base model' (the straight training path from noise N(0, I) in nanometres to a deposited structure, C-alpha spheres, seed 7; sub-line 'training path, unconditional'; no antigen, no conditioning), an arrow, and 'Sample, evaluate, select' (the deposited pose and two rigid-body decoys of it, labelled 'deposited pose', 'decoy', 'decoy'; sub-line 'proposed: typed channels, then $N$ or none'). The decoys are 28 degrees about the viewing axis with a 4 angstrom shift, and minus 35 degrees about the vertical axis with a 6 angstrom shift and 3 angstrom along the view. Nothing is scored: there are no marks, ticks or crosses.
- Status bands under the cards: 'Full system, designed' (dashed), 'Base model, implemented', 'Full system, designed' (dashed).

**Drawn footnote.** 'Structures: PDB 1MEL, 1VFB.'

## Redaction of 2026-10-16

The author ordered that every line saying a figure is 'not an Omniverso result' (toy, illustration, hypothetical, chosen numbers, no Omniverso output) is deleted from the figures. Sources (PDB entries, tools) stay credited. Numbers that stay are provisional. The caption states what the picture shows. The statuses proposed, not implemented, implemented and designed stay. On this page the former footnote sentences 'Frames show the training path.' and 'No Omniverso output is shown.' are gone; the footnote credits the two PDB entries only. The words 'training path' remain in the Base model card because they say what the frames are.

## Earlier changes after the overclaim read (still in force)

The check and cross marks and the words kept and dropped are removed (they read as executed judging). The noise-to-structure frames sit under 'Base model, implemented' as the training path, not as sampling; there is no arrow from the campaign into the unconditional base model (a plus joins campaign and base model, an arrow goes to the design run). 'epitope' on the structure is 'contact patch'. Poses are labelled 'deposited pose' and 'decoy'.

## Panel titles dropped (for the caption)

a: 'Design problem on one deposited complex'; b: 'Two binder formats'; c: 'Campaign, base model and the designed run'.

## Caption text moved out of the figure

(1) The VHH has one domain; the Fv has VH and VL domains. (2) CDR loops are drawn in the darker tone of their chain. (3) The contact patch has 24 residues. (4) The frames are C-alpha atoms on the straight path x_t = (1 - t) noise + t x_1, shown at t = 0 and 1, and show the training path of the base model. (5) The three poses are the deposited pose and two rigid-body decoys of it; they are not scored. (6) Typed channels answer one question each; the selector keeps exactly N or returns INFEASIBLE_PORTFOLIO (section 201). (7) The design inputs and the eight typed outputs are listed in section 201.

## QA (`py -3 -B manuscript/figures/web/qa_fig.py fig_system_g.G`, 2026-10-16)

ink 14.9 %, empty cells 21.7 %, longest empty band 3.7 %, blank rectangle 4.1 %, smallest type 6.5 pt, smallest render 20.4 mm, words 57, size 178.1 x 119.2 mm. All marks ok.

## Open points

- The caption must be written with the dropped titles and the sentences above.
- Section 201 still describes panel b as the typed outputs; panel b now draws the two binder formats.
- Section 600 line 15 still calls the pictures BioRender schematics that do not show measured or predicted structures; they are ChimeraX renders of PDB entries and matplotlib plots. The declaration must change when the figure is adopted.
