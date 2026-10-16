# Figure research brief (2026-10-13)

## Why

The author judged the design-E schematics: too much free space, too many vector rectangles with no reason or logic, structures too small and unexplained, some schematics too simple to be worth drawing. The colour and type system is accepted; what is drawn with it is not. The task is to learn, from a substantial number of published papers, how top-tier figures turn methods and structures into pictures that carry information, and to turn that into rules we can build against.

This is a study of figure construction, not of the science. Do not summarise the papers' results.

## What to do

1. For each paper on your list, obtain the paper (open-access PDF from arXiv, bioRxiv, PMC / Europe PMC, Nature or Science open access; search with Firecrawl, Exa or the web tools if a link fails). Do not use `curl` or `wget` (denied). Download with Python (`urllib`) or Node `fetch` into your own scratch folder `C:/Users/danil/omniverso-work/scratch/figres/<your-id>/`, one subfolder per paper. Render the figure pages to PNG with PyMuPDF (`fitz`, installed in the repo venv, or any Python that has it) at about 130 dpi and open them with the Read tool. Look at the images. Reading the text of the paper is not enough; the study is visual.
2. Look at every main figure that contains a schematic, an architecture, a pipeline or a structure (at least three figures per paper where they exist, fewer for short papers). Measure by eye and write down numbers.
3. Write one report, `manuscript/ledger/figure-research/<your-id>.md`, with (a) a table with one row per figure viewed and (b) distilled rules (section below). Third-party figure images stay in scratch; never copy them into the repository, never reproduce or trace them. Say what the figure does, in your own words.

## What to record for each figure

| Field | Meaning |
|---|---|
| Paper, figure id | citation (authors, venue, year, DOI or URL) and "Fig. 2" |
| Panels | count, letters, layout (grid, columns, rows, free) |
| Fill | share of the figure area that carries ink (low under 50 %, medium, high over 75 %); where the empty areas are and why they work or fail |
| Words | rough count of words in the figure, smallest type you can judge |
| Structures | present? renderer (PyMOL, ChimeraX, Mol*, flat cartoon, backbone trace, surface); width of one render as a share of its panel (under 25 %, 25 to 50 %, over 50 %); how many per panel; colour rule (by chain, domain, confidence, role); what sits directly under or beside each render (label, metric, legend, scale) and how a close-up is shown (inset with zoom lines, second render, none) |
| Abstract concept | how the figure shows something that has no shape (a diffusion process, a mask, conditioning, a loop of design and selection, a loss, a training schedule). Name the device: running example, trajectory strip, small multiples, matrix or heat strip, tensor drawing, annotated equation, icon, table, plain box |
| Boxes | where boxes are used, what each box buys (a named module with tensor shapes? a stage?) and where the authors avoided boxes |
| Annotation | leaders, callouts, numbered steps, colour keys, units; where the explanation lives (inside figure, caption, text) |
| Adopt or avoid | one line: the move to copy as a principle (not a copy of the picture), or the move that fails |

## Distilled rules

At the end, 12 to 20 numbered rules, each concrete and checkable ("a structure render is at least 35 mm wide in a 178 mm figure and carries a one-line label with its role and one metric"), each backed by the figures that show it (paper and figure ids). Add 5 or more anti-patterns seen in the papers or in the author's complaint. Then answer, for your paper group: (1) how do the best figures use a running example; (2) when is a schematic better replaced by a table, a list in the caption or the text; (3) what size and annotation make a structure panel readable at 178 mm width; (4) how much empty space is acceptable and where.

## Limits

- At least 8 papers actually viewed per agent (a paper you could not open does not count; say so). Report the count.
- Final message under 150 words: papers viewed, the five most useful rules, the report path.
- Write only to `manuscript/ledger/figure-research/` and your scratch folder. Do not touch anything else in the repository.
