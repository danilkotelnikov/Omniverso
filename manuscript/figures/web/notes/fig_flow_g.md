# fig_flow_g (grammar prototype 4, 2026-10-16 evening; notes synced 2026-10-16)

Page `figs/fig_flow_g.html`; plot layer `plots/fig_flow_g.py` (panel b); frames from `struct/render_assets.py` group series. 178 x 128 mm, type 6.5 to 9 pt, Arial only.

**Message.** Training regresses velocity heads on a straight path with two independent times; a sampler walks one curve through the square of times with one master clock.

**Panels and data.**
- a: heading 'straight interpolation path, clock u'. The C-alpha atoms of PDB 1MEL chain A on the straight interpolation x_t = (1 - t) x_0 + t x_1, with noise x_0 ~ N(0, I) in nanometres (10 angstrom per coordinate, seed 7), at t_x = 0, 0.4375, 0.75, 1, which are the values of the candidate clock t_x = 2u - u^2 at u = 0, 0.25, 0.5, 1; t_z = u^2 gives 0, 0.0625, 0.25, 1 (bars). Cards are titled 'u = 0', 'u = 0.25', 'u = 0.5', 'u = 1'. The last frame adds the real cartoon as a transparent tint. The latent clock has no picture. Drawn footnote: 'Structure: PDB 1MEL, chain A.'
- b: matplotlib. Axes 'coordinate time t_x' and 'latent time t_z'. 400 uniform sampled times (seed 20261011), the candidate curve (t_x = 2u - u^2, t_z = u^2), the reference curve t_x = (1 - 10^(-2u))/(1 - 10^(-2)) with t_z = u^2, the equal clock, and the points of panel a ('frames of a', marked u = 0.25 and u = 0.5). Key entries: sampled times, candidate, reference, equal clock, frames of a.
- c: two lanes. 'TRAIN, base model' (indigo): Endpoint + path (q_0 to q_1), Target velocity (q_1 - q_0), Regress (v_theta). 'SAMPLE, full system' (dashed): Noise (q_0 ~ p_0), Integrate (f_theta), Endpoint (q_1). A dashed arrow from Regress into Integrate is labelled 'frozen heads'. Training regresses the velocity heads v_theta on the straight path; sampling integrates the master-clock field f_theta from noise q_0 ~ p_0 to the endpoint q_1 with the heads frozen (section 205).

## Redaction of 2026-10-16

The author ordered that every line saying a figure is 'not an Omniverso result' (toy, illustration, hypothetical, chosen numbers, no Omniverso output) is deleted from the figures. Sources (PDB entries, tools) stay credited. Numbers that stay are provisional. The caption states what the picture shows. The statuses proposed, not implemented, implemented and designed stay. On this page the footnote 'Interpolation to deposited PDB 1MEL chain A; not model sampling. No Omniverso output.' is gone and the key word 'toy' of 'toy training times' is now 'sampled times'; the footnote credits the structure only. The caption states that panel a shows the straight interpolation path between noise and the deposited chain, and that this is the training path of the base model, not a sample from a trained model.

## Earlier changes after the overclaim read (still in force)

Heading 'straight interpolation path, clock u' instead of 'master clock'; training uses v_theta (the heads) and the arrow into sampling is labelled 'frozen heads'. The noise follows the implemented law, N(0, I) in nanometres.

## Panel titles dropped (for the caption)

a: 'The same backbone along the master clock'; b: 'The two clocks on the square of times'; c: 'Training and sampling use the field differently'.

## Caption text moved out

n = 400 training times, uniform on the unit square; the key names the candidate and reference sampling curves and the equal clock; t_x = 2u - u^2, t_z = u^2 for the candidate (section 205, worked example at u = 0.25: t = 0.4375 and 0.0625, slopes 1.5 and 0.5).

## QA (`py -3 -B manuscript/figures/web/qa_fig.py fig_flow_g.G`, 2026-10-16)

ink 14.6 %, empty cells 10.0 %, longest empty band 3.5 %, blank rectangle 4.3 %, smallest type 6.5 pt, smallest render 32.0 mm, words 110, size 178.1 x 128.1 mm. All marks ok.

## Open points

- Section 205 cites panels d and e of the old figure; the caption must map to a, b, c.
- The velocity heads and the master-clock field are different objects: the caption should say that f_theta = (t_x' v^x, t_z' v^z).
- The caption must say that the lane SAMPLE is the designed full system and that the base model draws no sample (section 205).
