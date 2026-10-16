# figS_math_1: panels a and b

Source: `figures/alt/src/figS_math_1.py`, `figures/web/figs/figS_math_1.html`, `figures/web/notes/figS_math_1.md`, `figures/out/figS_math.png`, caption `figures/captions/figS_math.md`. Panel c (probability mass and density) stays a picture and is not covered here.

## a. Counting formula: one sentence and an equation block

Place: `202-state-and-geometry.md`, after the paragraph "Masks and the state schema" that ends "The design mask $d_{\mathrm{res}}$ marks the residues whose category may change." (line 23). That paragraph already names the sums $n_d$, $n_e$ and $n_m$ without writing the sum. The block writes it.

Markdown:

```markdown
The transported-residue count is the sum of the binary switch $e_{\mathrm{res},i}$ over the padded record:

$$
n_e=\sum_{i=1}^{L_{\max}}e_{\mathrm{res},i}=20 .
$$

In the worked example, 20 of the 25 positions shown have the switch set to 1 and the other 5 are padding, so the sum adds 20 ones.
```

Check lines:

- $n_e=\sum_{i=1}^{L_{\max}}e_{\mathrm{res},i}=20$: `alt/src/figS_math_1.py:94`; `web/figs/figS_math_1.html:77-84`.
- Names of the four parts (transported-residue count, binary residue switch, sum over padded record, example count): `figS_math_1.py:96-97`; html:78-83.
- 20 ones then 5 padding cells, 25 cells in all: `figS_math_1.py:90-91` (`n_e = 20`, `np.r_[np.ones(n_e), np.zeros(5)]`); html:85 (`NE = 20, NP = 5`).
- "20 switches set to 1: add them", "padding": `figS_math_1.py:114,116`; html:90,92.
- Caption of the old plate says the same: `captions/figS_math.md` line 1, panel a ("the strip shows 20 switches set to 1, then padding").
- The strip is a toy of 25 positions, separate from the 130-residue VHH of `fig_state` b, where $n_e=20$ also appears (202 line 25). The sentence does not link the two.

## b. Scalar, vector, matrix, tensor: a table

Place: `s01-mathematical-supplement.md`, "Notation and conventions", directly after the caption block of `tab_s01_notation` (line 32) and before "Norms are Euclidean unless a subscript names another." New table key `tab_s01_shapes`. It becomes the next Supplement table after the notation table.

Markdown:

```markdown
The text uses four kinds of array. {{REF:tab_s01_shapes}} gives one example of each.

| Object | Example | Shape | Symbol |
|---|---|---|---|
| Scalar | one value | one number | $u\in\mathbb{R}$ |
| Vector | one C$\alpha$ position | 3 numbers | $x_i\in\mathbb{R}^3$ |
| Matrix | contact table | 20 rows by 10 columns | $C\in\mathbb{R}^{20\times10}$ |
| Tensor | padded batch of coordinates | $B$ by $L_{\max}$ by 3 | $X\in\mathbb{R}^{B\times L_{\max}\times3}$ |

::: {custom-style="Table Caption"}
{{TAB:tab_s01_shapes}} Shape tells how values are organised. The sizes 20 by 10 for the contact table are those of the worked example.
:::
```

Check lines:

- Scalar, "one value", $u\in\mathbb{R}$: `figS_math_1.py:123`; html:98.
- Vector, "one C$\alpha$ position", $x_i\in\mathbb{R}^3$: `figS_math_1.py:124`; html:99. Three cells drawn: `figS_math_1.py:136-137`; html:109.
- Matrix, "contact table", $C\in\mathbb{R}^{20\times10}$: `figS_math_1.py:125,121` (`rng.rand(20, 10)`); html:100,111 (`grid ... 20, 10`).
- Tensor, "padded batch", $X\in\mathbb{R}^{B\times L_{\max}\times3}$: `figS_math_1.py:126`; html:101. "padded batch of coordinates" is the wording of `captions/figS_math.md` line 1 ("padded batch of coordinates (tensor)").
- Panel title "Shape tells how values are organised" is the caption title of the table: `figS_math_1.py:119`; `notes/figS_math_1.md` line 7.
- Shape column is read off the symbol and the drawing (1 cell, 3 cells, 20 by 10 grid, three sheets of $L_{\max}$ rows by 3 columns, `figS_math_1.py:145`).

Flag: `tab_s01_notation` uses $C$ for the cost matrix (S1.4). Here $C$ is a contact table. The figure and its caption already use $C$ this way. The author may prefer another letter.
