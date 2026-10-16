# fig_arch, design E (web kit), 2026-10-12

Page `web/figs/fig_arch.html`; build `out/fig_arch.{html,pdf,png}`. Canvas 178 x 151.2 mm (alt 178 x 146). No data plots, so no plot layer. Content, strings and numbers are those of `alt/src/fig_arch.py`.

## Dropped panel titles (for the caption)

- a: "Autoencoder: 169 numbers per residue to 8 and back"
- b: "Denoiser, 14 blocks, two heads"
- c: "Sequence block, all three networks"

The word "denoiser" no longer stands in panel b itself (it stays in c: "denoiser only", "× 14 (denoiser)"). The caption must name b. If the author wants it in the figure, add one bold object label "Denoiser" at the top of b.

## Words

Alt 220 words (PDF text). Now 201. The difference is exactly the three titles above; nothing else was removed or added.

## Grammar used

- Grey module boxes only. Colour sits on the data: striped tensors, coloured arrows.
- Stream: black arrows, indigo tensors (Sequence stream h, 768 shapes, latent, outputs, velocity heads). Pair: rose arrows and tensors (pair 256, pair bias 256 → 12). Condition: periwinkle arrows and tensors (cond 256, shift, scale, gate). Three families plus grey. No legend: the labels beside each tensor name the data.
- a: the residue packet is one tensor with proportional segments, 37 groups of 3 (coordinates, 111), 37 (atom mask), 21 (category). This is the bar that the alt version left as text. The 3-number C-alpha skip carries a 3-cell tensor, the latent is an 8-cell tensor.
- b: tensors with shape labels on the three input arrows; two output arrows with tensors. Repeat bracket × 14.
- c: two residual plus nodes with their skip routes and junction dots, bracket "× 12 (encoder, decoder), × 14 (denoiser)", pair bias on a rose arrow into attention, modulation on a periwinkle bus into attention and feed-forward.
- Panel letters bold lower case, 8 pt, no markers. Type 5.8 to 6.8 pt, strokes 0.5 to 0.75 pt.

## Caption hints

Colour sentence: indigo, stream; rose, pair; periwinkle, condition. Colours are on tensors and arrows, modules are grey. All modules belong to the base model, so there is no status colour.

## Checks

`overflowingCards` empty, `errors` empty. PDF: one page, 178.14 x 151.3 mm (Chrome rounds the page size to whole pixels; every build of the kit does this), fonts Arial and Arial Bold only, no images.

## Not solved, kit requests

- The kit has no right-hand bracket; local helper `bracketR` in the page (decoder in a).
- `f.tensor` only has equal stripes; local helper `seg` in the page (weighted segments, cell separators). `flow` and `tcen` in the page are small wrappers (tensor on an arrow).
