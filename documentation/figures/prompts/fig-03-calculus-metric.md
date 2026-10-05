# Local derivatives connect a transported antibody state to decoded molecular change and constrained optimization

**Slug.** `fig-03-calculus-metric`.

**Target section.** Formatting.

**Panels (from build source).** A, B, C, D, E, F, G.

**Canvas.** 183 mm wide by 232 mm tall.

**Width class.** double_column.

**Aspect ratio.** 0.7888.

**Minimum text size.** 8 pt on a white background at hexadecimal `#FFFFFF`.

## Claim

For the toy scalar function $f(q)=q^2$, the derivative at $q=3$ is $6$, so $\Delta q=0.01$ gives the first-order estimate $\Delta f\approx0.06$.

## Prose prompt block

```
A print-ready scientific figure titled "Local derivatives connect a transported antibody state to decoded molecular change and constrained optimization". The plate is a single vector figure, 183 millimetres wide by 232 millimetres tall, aspect ratio 0.7888. Minimum text size is 8 pt in a sans-serif family, Nimbus Sans or IBM Plex Sans. The background is white at hexadecimal `#FFFFFF`. Panel layout: panels A and B on the top; panels C and D on the second; panels E and F on the third; panel G on the bottom, spanning most of the width. The colour semantics are fixed by role and every drawn element uses one of the seven role pairs below. Role input, data or observation uses fill `#E8F0FE` with stroke `#3F67A6`. Role learned or trainable component uses fill `#F1EAFE` with stroke `#685099`. Role qualified, validated or accepted state uses fill `#E7F6F2` with stroke `#247A73`. Role conditional, external or optional step uses fill `#FFF1D6` with stroke `#A46300` and is drawn with a dashed edge. Role failure, exclusion or blocked state uses fill `#FBE8E7` with stroke `#A14E47`. Role neutral structure or context uses fill `#EEF1F4` with stroke `#5D6773`. Primary type is `#16202A`. Secondary type is `#46515D`. Neutral lines and arrows are `#56616D`. Grid rules are `#D8DDE3`. The plate carries no journal logo, no watermark, no photograph or photograph-like rendering, and no stock-photo laboratory scene. Panel A is scalar derivative and local linearization. Panel A draws only the labels listed for panel A below, verbatim, in the order given. Panel A label: "one state coordinate q". Panel A label: "toy penalty $f(q)=q^2$". Panel A label: "A". Panel A label: "Derivative: local slope". Panel A label: "$df/dq=6$ at $q=3$". Panel A label: "$\Delta q=0.01\Rightarrow\Delta f\approx0.06$". Panel B is gradient of one loss over many inputs. Panel B draws only the labels listed for panel B below, verbatim, in the order given. Panel B label: "$q=(2,0.5)$". Panel B label: "$-\nabla L$". Panel B label: "state coordinate $q_1$". Panel B label: "state coordinate $q_2$". Panel B label: "B". Panel B label: "Gradient: one slope per input". Panel B label: "$\nabla L(2,0.5)=(2,4)^\mathsf{T}$". Panel C is divergence of a vector field. Panel C draws only the labels listed for panel C below, verbatim, in the order given. Panel C label: "C". Panel C label: "Divergence: crowd expansion or compression". Panel C label: "$\nabla\!\cdot v=+0.90$". Panel C label: "$\nabla\!\cdot v=-0.70$". Panel D is chain rule through a decoder. Panel D draws only the labels listed for panel D below, verbatim, in the order given. Panel D label: "D". Panel D label: "Chain rule through the decoder". Panel D label: "State q". Panel D label: "Decoded\nfeatures". Panel D label: "Loss L(h)". Panel D label: "$\nabla_q[L\circ h](q)=J_h(q)^\mathsf{T}\nabla_hL(h(q))$". Panel D label: "$h(q)=2q,\ L(h)=h^2\ \Rightarrow\ \mathrm{d}(L\circ h)/\mathrm{d}q=8q$". Panel D label: "Backpropagation repeatedly applies this rule.". Panel E is decoder Jacobian sensitivity. Panel E draws only the labels listed for panel E below, verbatim, in the order given. Panel E label: "state input". Panel E label: "decoded feature". Panel E label: "E". Panel E label: "Jacobian: decoded sensitivity table". Panel E label: "$J_h=\mathrm{diag}(2,1)$". Panel E label: "$\Delta q=(0.1,0.1)$". Panel E label: "$J_h\Delta q=(0.2,0.1)$". Panel E label: "[per-item label: each value from the numeric table below, formatted to 0 decimal places]". Panel F is pullback metric and trust-region comparison. Panel F draws only the labels listed for panel F below, verbatim, in the order given. Panel F label: "F". Panel F label: "Decoder metric and local step cost". Panel F label: "Euclidean equal steps". Panel F label: "Equal decoded-feature cost". Panel F label: "$\Delta q$". Panel F label: "$G=J_h^\mathsf{T}WJ_h+\tau I$". Panel F label: "$\|\Delta q\|_G\approx0.292$". Panel G is constrained optimization language. Panel G draws only the labels listed for panel G below, verbatim, in the order given. Panel G label: "G". Panel G label: "Optimization: choose the best allowed state". Panel G label: "current $q$". Panel G label: "$q^*$". Panel G label: "feasible set $A$". Panel G label: "$q^*=\arg\min L(q),\quad q\in A$". Every equation is set in a mathematical typeface with variables italic and operators upright. LaTeX-source labels are rendered as their mathematical output, not as source strings. Every derived number is reproduced exactly as listed in the arithmetic section of this prompt. Do not round differently and do not introduce any other number. Do not add axis tick numbers other than those explicitly listed. Do not add text that is not in the label inventory above. Do not paraphrase, translate or extend the labels. Do not invent data points, trend lines, error bars, tolerance bands, confidence intervals or scale bars. Do not add three-dimensional extrusion, bevels, gradients, drop shadows, or hatched or dotted fill patterns. Do not add legends beyond what the label list contains. Do not misspell the domain terms named in the negative-constraints section.
```

## Verbatim label inventory per panel

### Panel A drawable labels

- `one state coordinate q`

- `toy penalty $f(q)=q^2$`

- `A`

- `Derivative: local slope`

- `$df/dq=6$ at $q=3$`

- `$\Delta q=0.01\Rightarrow\Delta f\approx0.06$`

### Panel A source-only strings (present in build source, not drawn on canvas)

- `axes fraction`

### Panel B drawable labels

- `$q=(2,0.5)$`

- `$-\nabla L$`

- `state coordinate $q_1$`

- `state coordinate $q_2$`

- `B`

- `Gradient: one slope per input`

- `$\nabla L(2,0.5)=(2,4)^\mathsf{T}$`

### Panel B source-only strings (present in build source, not drawn on canvas)

- `equal`

- `box`

### Panel C drawable labels

- `C`

- `Divergence: crowd expansion or compression`

- `$\nabla\!\cdot v=+0.90$`

- `$\nabla\!\cdot v=-0.70$`

### Panel D drawable labels

- `D`

- `Chain rule through the decoder`

- `State q`

- `Decoded
features`

- `Loss L(h)`

- `$\nabla_q[L\circ h](q)=J_h(q)^\mathsf{T}\nabla_hL(h(q))$`

- `$h(q)=2q,\ L(h)=h^2\ \Rightarrow\ \mathrm{d}(L\circ h)/\mathrm{d}q=8q$`

- `Backpropagation repeatedly applies this rule.`

### Panel E drawable labels

- `state input`

- `decoded feature`

- `E`

- `Jacobian: decoded sensitivity table`

- `$J_h=\mathrm{diag}(2,1)$`

- `$\Delta q=(0.1,0.1)$`

- `$J_h\Delta q=(0.2,0.1)$`

- `[per-item label: each value from the numeric table below, formatted to 0 decimal places]`

### Panel E source-only strings (present in build source, not drawn on canvas)

- `jac`

- `equal`

- `$q_1$`

- `$q_2$`

- `$h_1$`

- `$h_2$`

- `.0f`

### Panel F drawable labels

- `F`

- `Decoder metric and local step cost`

- `Euclidean equal steps`

- `Equal decoded-feature cost`

- `$\Delta q$`

- `$G=J_h^\mathsf{T}WJ_h+\tau I$`

- `$\|\Delta q\|_G\approx0.292$`

### Panel G drawable labels

- `G`

- `Optimization: choose the best allowed state`

- `current $q$`

- `$q^*$`

- `feasible set $A$`

- `$q^*=\arg\min L(q),\quad q\in A$`

## Numeric values captured from build source per panel

### Panel A numeric literals

- 0, 4, 240, 1.25, 28, 16, 8, 8.5, 0.5, 0.04

### Panel B numeric literals

- -0.5, 3.0, 180, -1.8, 1.6, 0.75, 30, 4, 1.25, 10, 8, 8.5, 0.5, 0.04

### Panel C numeric literals

- -1.25, -0.92, 9.0, 1.25, 0.75, 7, 0.035

### Panel D numeric literals

- 0.5, 0.31, 9, 0.16, 8, 0.07

### Panel E numeric literals

- 0, 2, 8, 1.35, 0.3, 9, 0.78, 8.5, 1.14, -0.5, 3.55, 1.5, -0.85, 0.75

### Panel F numeric literals

- -1.35, 1.02, 8.5, 0.75, 1.25, 9, 0.8, 8, 0, -0.9, 4.1, 1.1, 1.0

### Panel G numeric literals

- 0, 240, 0.75, -2.2, 2.2, 180, -0.95, 1.35, 160, 0.5, 28, 5, 1.25, 10, 46, 6, -0.92, 0.72, 8, -0.05, 8.5, -1.48, -0.58, -1.55, 9

## Panel geometry (grid position and span)

The 12-column grid is used by every plate.

Panel positions in the current plate follow the build source when the build renders more panels than the layout skeleton declares; otherwise they follow the layout skeleton.

panels A and B on the top; panels C and D on the second; panels E and F on the third; panel G on the bottom, spanning most of the width.

## Palette hexes with semantic roles

- `#247A73`, Qualified, validated or accepted state (stroke).

- `#D8DDE3`, Grid rule.

- `#E8F0FE`, Input, data or observation (fill).

- `#3F67A6`, Input, data or observation (stroke).

- `#F1EAFE`, Learned or trainable component (fill).

- `#685099`, Learned or trainable component (stroke).

- `#56616D`, Neutral line.

- `#EEF1F4`, Neutral structure or context (fill).

- `#5D6773`, Neutral structure or context (stroke).

- `#46515D`, Secondary text.

- `#16202A`, Primary text.

- `#FFFFFF`, Background.

## Aspect ratio (from declared millimetres, not from rendered pixels)

aspect_ratio = width_mm / depth_mm = 183 / 232 = 0.788800.

## Target section

Target section for the manuscript: Formatting.

Purpose recorded in the build source: Derivatives, chain rule, decoder sensitivity, pullback metric.

## Derived arithmetic (each identity must be reproducible from the constants shown)

- **derivative_q_squared_at_3** (panel A). Identity: d/dq q^2 = 2q; at q=3 the value is 6. Independent recomputation passes. Expected value: `6`.

- **first_order_delta_f** (panel A). Identity: Delta f = f'(3) * Delta q = 6 * 0.01 = 0.06. Independent recomputation passes. Expected value: `0.06`.

## Negative constraints

- No axis tick numbers other than those listed in the label inventory above.

- No text of any kind that is not in the label inventory above; the image agent must not paraphrase, translate or extend the labels.

- No invented data points, trend lines, error bars, tolerance bands, confidence intervals or scale bars.

- No three-dimensional extrusion, bevels, gradients, drop shadows, or hatched or dotted fill patterns.

- No misspellings of domain terms; the terms at risk on this plate are: none identified beyond the generic set.

- Across the manuscript, the spelling-sensitive terms are paratope, epitope, VHH (variable domain of a heavy-chain-only antibody), CDR (complementarity-determining region), nanobody, Boltz, AlphaFold; every occurrence must match the spelling on the plate.

- No journal logo, no watermark, no photograph-like rendering, no stock-photo laboratory imagery.

- No molecular depiction that could be read as a specific experimental complex; the biological forms are abstract residue-index geometry as recorded in the caption.

- Palette is limited to the hexes listed above; no additional saturated colours and no gradients between them.
