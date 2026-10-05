# Style guide

## Scientific role before renderer

The renderer is selected from the question the panel answers.

| Panel purpose | Source of record | Final panel |
|---|---|---|
| Numeric estimate, curve, distribution or comparison | Python script and immutable values | SVG and PDF plot |
| Mathematical construction or worked calculation | Python coordinates and typeset equation | SVG and PDF explainer |
| Compact topology, branch or event order | Mermaid source with stable identifiers | Validated SVG diagram |
| Dense engineering workflow | Node-and-edge specification with recorded layout decisions | Editable vector diagram |
| Biological mechanism | Identified and licensed biological assets, or a deliberately abstract schematic | Provenance-bound vector or raster panel |
| Molecular structure | PDB or mmCIF accession and scripted rendering state | Transparent high-resolution render |
| Multi-panel figure | Validated panel exports and placement record | Figma-composed SVG and PDF |

Mermaid is not used as a universal plotting or illustration language. Figma does not calculate statistics or alter scientific topology.

## Master sizes

Until a target journal is selected, figures use three neutral final widths.

| Class | Width | Typical use |
|---|---:|---|
| Single column | 89 mm | One small plot or mechanism |
| Intermediate | 136 mm | Two related panels |
| Double column | 183 mm | Architecture or three to four panels |

Double-column plates use a 12-column grid, 4 mm panel gutters and 4 mm outer safe margins. A figure deeper than 225 mm is split unless the scientific reading order requires a full-depth plate.

## Typography

The local reproducible renderer uses Nimbus Sans or DejaVu Sans. The editable Figma composition uses IBM Plex Sans. A Figma export records the font substitution explicitly.

| Element | Final size | Weight |
|---|---:|---:|
| Panel label | 10 pt | 600–700 |
| Panel heading | 9.5 pt | 600–700 |
| Direct series or node label | 8.5 pt | 500–600 |
| Body, axis, tick and edge label | 8 pt minimum | 400 |
| Mathematical notation | 8.5–10 pt | 400 |

Figure titles and explanatory subtitles remain in the Markdown caption. A node contains a short noun or action phrase rather than a paragraph.

## Palette

The canvas is white. Text remains near-black and never inherits the semantic colour.

| Meaning | Surface | Accent |
|---|---|---|
| Input, data or observation | `#E8F0FE` | `#3F67A6` |
| Learned or trainable component | `#F1EAFE` | `#685099` |
| Qualified, validated or accepted state | `#E7F6F2` | `#247A73` |
| Conditional, external or optional step | `#FFF1D6` | `#A46300` |
| Failure, exclusion or blocked state | `#FBE8E7` | `#A14E47` |
| Neutral structure or context | `#EEF1F4` | `#5D6773` |

Primary text is `#16202A`; secondary text is `#46515D`; neutral structure is `#56616D`. Colour is paired with a label, shape, line style or border style.

## Geometry

- Grid and secondary boundary: 0.5 pt.
- Ordinary connector and node outline: 0.75 pt.
- Principal path or selected state: 1.25 pt.
- Maximum scientific emphasis: 1.5 pt.
- Corner radius: 1.5 mm.
- Required flow: solid arrow.
- Conditional or external flow: dashed arrow.
- Association: blunt line.
- Block: inhibition bar or explicit `Fail closed` terminal.

Shadows, gradients, glow, bevels, glass effects and decorative outlines are excluded.

## Density

One panel carries one principal message and one reading direction.

- At most seven process nodes per panel.
- At most five nodes on one horizontal rank.
- At most seven words per line.
- At most three branch points per panel.
- No crossing connectors.
- No equations inside ordinary process nodes.
- No paragraph text inside nodes.
- No more than twelve nodes in a complete figure without lettered subdivision.

Content that exceeds these limits becomes a table, a plot, an overview-detail split or a second panel.

## Panels and captions

Panel labels run `A`, `B`, `C`, and so on in reading order. They occupy the same upper-left offset and remain outside coloured artwork. Insets use `A1`, `A2`, and so on only when the caption refers to them independently.

A figure caption follows this form:

> **Figure N. Declarative statement of the scientific message.** **A,** the fixed inputs and displayed object. **B,** the operation and visual encoding. **C,** the output, evaluation or use. Solid arrows denote required execution; dashed arrows denote conditional or external execution. Abbreviations: … .

The caption identifies measured, learned, derived, conditional and proposed quantities. It does not repeat every node label.

## Required exports

Each manuscript figure produces:

- an editable SVG archive with a white canvas;
- a PDF print master;
- a white-background PNG review image at a declared 600 ppi equivalent;
- a panel-level provenance record;
- sorted source and output checksums.

Raster-only journal formats are derived from the vector master after the target journal is selected.

## Scientific provenance

Each panel records its input, source code, renderer and version, random seed, transformation steps, units, axis limits, statistical definitions, external asset identifiers, licences and citations. A molecular panel additionally records the structure accession, entry DOI, assembly, chain map, residue selections, camera and rendering commands.

Generic icons are limited to exact computing concepts such as storage, processor or warning. They are not used to represent antibody anatomy, antigen chemistry or molecular structure.

## Release checks

1. Rebuild every source in a clean environment.
2. Parse SVG and PDF exports independently.
3. Inspect at final print width and at 200% zoom.
4. Reject text below 8 pt, clipped labels, crossed connectors and unreadable marks.
5. Verify every number, formula and edge against the owning source.
6. Inspect grayscale and colour-vision-deficiency previews.
7. Verify input, output, asset and licence checksums.
8. Confirm panel order, caption references and alt text.
9. Confirm PDF fonts and page geometry in a second renderer.
10. Record the Figma file and frame identifiers for the composed plate.

