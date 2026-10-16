# figS_math_2: panels a and b

Source: `figures/alt/src/figS_math_2.py`, `figures/web/figs/figS_math_2.html`, `figures/web/notes/figS_math_2.md`, `figures/out/figS_math.png`, caption `figures/captions/figS_math.md`. Panel c (circle and ellipse, the decoder metric) stays a picture. The plate has the panels a, b and c only, so there is no panel d to turn into a caption sentence. The old panel d of the combined plate is the present panel a.

Place for both blocks: `s01-mathematical-supplement.md`, "Decoder pullback metric and common descent" (`sec_s1_decoder`), after the paragraph that ends "The ridge covers directions that the features do not see." (line 509). That section already defines $h_\phi$, $J_h$ and $G_\phi$ (line 505) and has no worked example for $J_h$. Its opening paragraph (line 503) cites {{REF:figS_math}}, which will need the new plate key.

## a. Derivative and chain rule: equation block

Markdown:

```markdown
For the toy penalty $f(q)=q^2$ the tangent at $q=3$ has slope 6, so a step $\Delta q=0.01$ changes $f$ by about 0.06:

$$
\frac{\mathrm{d}f}{\mathrm{d}q}=6,\qquad \Delta q=0.01\ \Rightarrow\ \Delta f\approx0.06 .
$$

A loss $L$ of decoded features $h(q)$ passes its gradient back to the state through the Jacobian of $h$:

$$
\nabla_q\,[L\circ h](q)=J_h(q)^{\top}\,\nabla_hL\big(h(q)\big).
$$

For $h=2q$ and $L=h^2$ this gives

$$
\frac{\mathrm{d}(L\circ h)}{\mathrm{d}q}=8q .
$$
```

Check lines:

- "toy penalty $f(q)=q^2$", "tangent at $q=3$": `alt/src/figS_math_2.py:82,84`; `web/figs/figS_math_2.html:50,52`.
- $\mathrm{d}f/\mathrm{d}q=6$, $\Delta q=0.01$, $\Rightarrow\Delta f\approx0.06$: `figS_math_2.py:85-87` (asserted at 67: slope 6.0, slope times 0.01 is 0.06); html:53-55.
- $\nabla_q[L\circ h](q)=J_h(q)^{\top}\nabla_hL(h(q))$: `figS_math_2.py:96`; html:67. The figure writes the transpose as a sans T (`\mathsf{T}`). The manuscript writes $^{\top}$ (s01 line 505 and following), and the block uses that.
- $h=2q$, $L=h^2\Rightarrow\mathrm{d}(L\circ h)/\mathrm{d}q=8q$: `figS_math_2.py:97` (asserted at 98-99); html:68.
- Chain of three boxes (state $q$, decoded features, loss $L(h)$) and the key "solid: values forward; dashed: gradients back": `figS_math_2.py:90,95`; html:66. The sentence "passes its gradient back to the state" is the dashed arrows.

## b. Jacobian times a step: equation block with the same numbers

Markdown:

```markdown
A small step $\Delta q$ in the state changes the decoded features by about $J_h\,\Delta q$:

$$
h(\bar q+\Delta q)-h(\bar q)\approx J_h\,\Delta q .
$$

Take $J_h=\mathrm{diag}(2,1)$, with rows $h_1,h_2$ (decoded features) and columns $q_1,q_2$ (state), and $\Delta q=(0.1,0.1)$. Then

$$
J_h\,\Delta q=\begin{bmatrix}2&0\\0&1\end{bmatrix}\begin{bmatrix}0.1\\0.1\end{bmatrix}=\begin{bmatrix}0.2\\0.1\end{bmatrix}.
$$

The first state direction moves its decoded feature twice as strongly.
```

Check lines:

- $h(\bar q+\Delta q)-h(\bar q)\approx J_h\Delta q$: `figS_math_2.py:110`; html:72.
- $J_h=\mathrm{diag}(2,1)$, $\Delta q=(0.1,0.1)$, $J_h\Delta q=(0.2,0.1)$: `figS_math_2.py:146-148` (values built at 104-106, asserted at 107); html:93-95.
- Row labels $h_1,h_2$, column labels $q_1,q_2$, "decoded feature", "state input": `figS_math_2.py:133-135`; html:81-86.
- "The first state direction moves its decoded feature twice as strongly.": `figS_math_2.py:149`; html:96.
- The matrix entries 2, 0, 0, 1 are the cells of the drawn table (`np.diag([2.0, 1.0])`, `figS_math_2.py:104,133`).

Flag: the same $J_h=\mathrm{diag}(2,1)$ feeds panel c ($G=\mathrm{diag}(4.1,1.1)$ with $W=I$, $\tau=0.1$; `figS_math_2.py:154-159`). If panel c stays, its caption can cite this block.
