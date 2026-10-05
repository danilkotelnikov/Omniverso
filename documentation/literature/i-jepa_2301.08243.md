# Self-Supervised Learning from Images with a Joint-Embedding Predictive Architecture

The complete paper is stored at [[literature/full-text/i-jepa_2301.08243.pdf]]. The approved Omniverso use is recorded as [[literature/CLAIM_APPROVAL#Mathematical foundations|MAT-IJEPA-01]]. Page numbers below refer to the stored PDF.

## Scientific question

I-JEPA asks whether an encoder can learn useful image representations by predicting the representation of a hidden image region from the representation of the visible region. The prediction target is a vector produced by a second encoder. This places the learning objective in representation space, where the target can retain object identity, position and structure while assigning less importance to individual pixel values. The paper evaluates this idea with Vision Transformers on ImageNet classification, low-shot transfer and spatial prediction tasks. [[literature/full-text/i-jepa_2301.08243.pdf]], Abstract and Sections 1–2, PDF pp. 1–3.

## Architecture

The source uses three components with two update rules:

- a context encoder, written $f_\theta$, which reads the visible patches and is
  optimized by gradient descent;
- a target encoder, written $f_{\bar\theta}$, which produces the learning targets and
  is updated by an exponential moving average of the context-encoder parameters;
- a predictor, written $g_\phi$, which receives the context representation and
  positional mask tokens, predicts each target representation, and is optimized by
  gradient descent.

These symbols belong to the source paper. Omniverso uses separate interface-encoder symbols to keep them distinct from the molecular flow field.

An image $y$ is divided into $N$ patches. The target encoder processes the image and returns one representation vector for each patch,

$$
s_y=\{s_{y_1},\ldots,s_{y_N}\}.
$$

The masking procedure selects $M$ target blocks. If $B_i$ is the set of patch indices in target block $i$, then

$$
s_y(i)=\{s_{y_j}:j\in B_i\}
$$

is the collection of target vectors for that block. A single context mask $B_x$ selects the visible patches and removes target-overlapping regions. The context encoder produces

$$
s_x=\{s_{x_j}:j\in B_x\}.
$$

Braces collect several vectors into one set. The colon reads “such that,” and $j\in B_i$ means “patch index $j$ belongs to target block $i$.” For a four-patch toy image with $B_i=\{2,4\}$, the target collection is $s_y(i)=\{s_{y_2},s_{y_4}\}$: it contains the representations of patches two and four.

For target block $i$, the predictor combines $s_x$ with positional mask tokens $m_j$ and returns

$$
\widehat s_y(i)
=\{\widehat s_{y_j}:j\in B_i\}
=g_\phi\!\left(s_x,\{m_j:j\in B_i\}\right).
$$

The mask tokens identify where the requested target lies. The predictor is called once for each target block. The target encoder sees the complete image before its output is masked, while the context encoder processes only the visible patches. Figure 3 and Section 3 describe this dependency structure. [[literature/full-text/i-jepa_2301.08243.pdf]], Figure 3 and Section 3, PDF pp. 3–4.

## Training objective

The loss averages squared representation errors over the selected targets:

$$
\mathcal L
=\frac{1}{M}\sum_{i=1}^{M}
\sum_{j\in B_i}
\left\lVert \widehat s_{y_j}-s_{y_j}\right\rVert_2^2.
$$

Read from the inside outward: subtract the target vector from the predicted vector, square its Euclidean length, add the errors for every patch in a target block, then average over the $M$ blocks. Gradients update the context encoder parameters $\theta$ and predictor parameters $\phi$. The target encoder parameters $\bar\theta$ follow an exponential moving average of the context encoder parameters. For momentum coefficient $\mu$, the update has the familiar form

$$
\bar\theta\leftarrow \mu\bar\theta+(1-\mu)\theta.
$$

Here $\mu\in[0,1]$ is the momentum coefficient, and the left arrow means “replace the old target parameters with this new value.” If one scalar target parameter is $10$, the corresponding online parameter is $14$, and $\mu=0.9$, then the update gives $0.9(10)+0.1(14)=10.4$. The target branch is stop-gradient: its vectors serve as regression targets during that optimizer step. The asymmetric online and target branches are part of the paper's collapse-control design. [[literature/full-text/i-jepa_2301.08243.pdf]], Section 3, PDF pp. 3–4; Appendix A.1, PDF p. 12.

## Mask geometry

The reported default samples four target blocks. Each target occupies a scale in $(0.15,0.20)$ of the image and uses an aspect ratio in $(0.75,1.5)$. The context block occupies a scale in $(0.85,1.0)$ with unit aspect ratio, after target-overlapping regions have been removed. This creates a spatially distributed visible context and several comparatively large targets. The ablations compare this multi-block construction with rasterized, single-block and random masking. [[literature/full-text/i-jepa_2301.08243.pdf]], Section 3 and Figure 3, PDF pp. 3–4; Section 6 and Table 6, PDF pp. 7–8.

## Reported evidence

On ImageNet-1K linear probing, the paper reports 72.9% top-1 accuracy for ViT-B/16, 77.5% for ViT-L/16 and 79.3% for ViT-H/14 at $224\times224$ resolution. The ViT-H/16 experiment at $448\times448$ reports 81.1%. The paper also reports transfer, object-counting and depth-prediction results, together with comparisons to masked-image and joint-embedding baselines. These numbers belong to the paper's datasets, architectures, schedules and evaluation protocols. [[literature/full-text/i-jepa_2301.08243.pdf]], Tables 1–4, PDF pp. 5–7.

The efficiency analysis reports fewer than 1,200 GPU-hours for its ViT-H/14 pretraining run. Representation-space targets add approximately 7% computation per iteration relative to the paper's MAE comparison, while the reported optimization reaches its selected operating point in roughly one fifth as many iterations. The comparison depends on the source's hardware accounting, model implementations and training recipes. [[literature/full-text/i-jepa_2301.08243.pdf]], Section 7 and Figure 5, PDF pp. 8–9.

The ablations support two architectural choices within that experimental system. Multi-block masking gives stronger semantic evaluations than the compared mask families, and moving the target to pixel space reduces the reported low-shot semantic result. Model and patch scaling also show a task trade-off: larger patches improve several semantic evaluations while reducing performance on some spatially local tasks. [[literature/full-text/i-jepa_2301.08243.pdf]], Tables 5–7 and Section 8, PDF pp. 7–10.

## Omniverso use

Omniverso adopts the predictive-representation pattern for antibody–antigen interfaces:

1. the online encoder reads visible, condition-aware interface tensors;
2. the EMA target encoder produces stopped-gradient target tensors;
3. the predictor reconstructs the masked target representations;
4. the training loss compares predicted and target interface vectors.

The biological objects are residues, contacts, antigen context and antibody state. Omniverso therefore defines its own mask families, molecular features, augmentations, collapse tests, endpoint heads and validation gates. I-JEPA supplies an architectural precedent for the encoder–predictor–EMA arrangement. Registered molecular experiments and evaluation endpoints will determine the interface representation's biological validity. See [[engine/04 Interface-JEPA Predictive Layer]] for the formal project contract.

## Scope and qualifications

The stored source studies images and Vision Transformers. Its quantitative conclusions apply to the reported datasets, architectures, resolutions, masks, optimizers and evaluation procedures. The masking geometry is an experimentally important component of the method. The EMA target branch and stop-gradient construction are also integral to the reported training system. Omniverso must qualify the corresponding choices on molecular interface data, including mask semantics, representation collapse, condition dependence, antigen leakage and downstream biological utility.

## Recommended citation

Use [[literature/full-text/i-jepa_2301.08243.pdf]] for the representation-space prediction architecture, multi-block masking, online/EMA encoder relation and squared representation loss. Use [[literature/CLAIM_APPROVAL#Mathematical foundations|MAT-IJEPA-01]] when connecting those source-backed elements to Omniverso. Cite [[engine/04 Interface-JEPA Predictive Layer]] for every molecular tensor, target, head and release gate defined by the project.
