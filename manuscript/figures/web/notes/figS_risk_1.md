# figS_risk_1, design E (web kit)

Files: `web/figs/figS_risk_1.html`, `web/plots/figS_risk_1.py` (+ `.svg`), output `web/out/figS_risk_1.{html,pdf,png}`. Size 178 x 90 mm. Build: `py -3 -B manuscript/figures/web/plots/figS_risk_1.py`, then from `manuscript/figures/web`: `node build.mjs figS_risk_1 178 design_tokens_E.json`. Build report: no overflowing cards, no errors.

## Dropped panel titles (for the caption)

- a: Three ambiguity families
- b: Entropic reweighting of two worlds
- c: Penalty and ball both limit the shift

Letters a, b, c are unchanged.

## Colour and the Figure Note

Panel a: indigo = entropic penalty, grey = hard KL ball, apricot = Wasserstein ball (the optional family). The alt Figure Note says "Blue: entropic penalty; grey: KL ball; yellow: optional family"; for this version read "Indigo: entropic penalty; grey: KL ball; apricot: optional family". Data colours in b and c are the same Okabe-Ito colours as in the alt script (grey reference bars, orange adversarial bars, blue and vermilion curve and markers, green KL-ball marker).

## What moved

- Formula boxes are kit modules with the title and the two sub-lines at the top and the formulas (KaTeX, 7.5 pt) in the lower part. "subject to" stays Arial, the inequality is KaTeX.
- Panel b: legend and the four result lines sit in one unlabelled hairline group beside the bars. The tick labels "world j" and "U = ..." are page text; the bars and the value labels are in the plot layer.
- Panel c: legend glyphs are drawn in the plot layer, the legend words and the x-axis label in the page.

## Words

Same method for both (PyMuPDF word count of the PDF): alt 134, this version 152. No string was added or changed; the rise comes from KaTeX, which splits each formula into several PDF words (operators, indices, brackets).

## Checks

PDF: one page; fonts Arial (regular, bold) and KaTeX (Main, Math, Size1) only; no images; smallest text 5.6 pt (the double index of W with index c with index W; everything else 5.67 pt or larger).

## Unsolved or for the kit

- Chrome writes the PDF page 178.14 mm wide (rounded up to whole points); the same happens for `pipeline_E.pdf`. The PNG is 178 mm exactly.
- `kit.css` has a KaTeX override for the index size under the old class name `.sizing`; KaTeX 0.19 uses `.katex-sizing`, so the override does nothing and indices are 0.7 x 1.21 = 0.85 of the base size. The page carries one local rule for the double index (`.katex .katex-sizing.reset-size3.size1`, 0.88 em). A fix in `kit.css` would make the local rule unnecessary.
- Requests for the kit: a text helper that mixes Arial text with inline KaTeX (written locally as `fm` and `M` in the page), and a module option that anchors the text to the top (written locally as `fbox`).
