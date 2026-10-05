# Multi-Task Learning as Multi-Objective Optimization

## Core claim

Multi-task learning is standardly cast as minimising a **fixed weighted sum** of per-task losses. That is only correct when the tasks do not conflict. This paper recasts MTL as **multi-objective optimisation** with a vector-valued loss, targets **Pareto optimality**, and solves it with the **multiple-gradient descent algorithm (MGDA)** of Désidéri (2012), made scalable by (i) a Frank–Wolfe solver for the min-norm point and (ii) an upper bound (MGDA-UB) requiring **one** backward pass through the shared encoder.

## 1. From weighted sum to vector objective

Standard MTL objective (Eq. 1) over shared parameters $\theta^{\mathrm{sh}}$ and task-specific $\theta^1,\dots,\theta^T$:

$$
\min_{\theta^{\mathrm{sh}},\,\theta^1,\dots,\theta^T} \ \sum_{t=1}^{T} c^t\, \hat{\mathcal L}^t\big(\theta^{\mathrm{sh}}, \theta^t\big). \tag{1}
$$

Multi-objective reformulation with a **vector-valued** loss (Eq. 2):

$$
\min_{\theta^{\mathrm{sh}},\,\theta^1,\dots,\theta^T} \ \boldsymbol{L}\big(\theta^{\mathrm{sh}},\theta^1,\dots,\theta^T\big)
= \min_{\theta^{\mathrm{sh}},\,\theta^1,\dots,\theta^T}\Big[\hat{\mathcal L}^1(\theta^{\mathrm{sh}},\theta^1),\ \dots,\ \hat{\mathcal L}^T(\theta^{\mathrm{sh}},\theta^T)\Big]^{\!\top}. \tag{2}
$$

**Definition 1 (Pareto optimality for MTL).**
(a) A solution $\theta$ **dominates** $\bar\theta$ if $\hat{\mathcal L}^t(\theta^{\mathrm{sh}},\theta^t) \le \hat{\mathcal L}^t(\bar\theta^{\mathrm{sh}},\bar\theta^t)$ for all tasks $t$ and $\boldsymbol{L}(\theta) \ne \boldsymbol{L}(\bar\theta)$.
(b) A solution $\theta^\star$ is **Pareto optimal** if there exists no solution $\theta$ that dominates $\theta^\star$.

## 2. Multi-objective KKT conditions

A point is **Pareto stationary** when the multi-objective KKT conditions hold:

- There exist $\alpha^1,\dots,\alpha^T \ge 0$ with $\displaystyle\sum_{t=1}^{T}\alpha^t = 1$ and
  $$\sum_{t=1}^{T} \alpha^t\, \nabla_{\theta^{\mathrm{sh}}} \hat{\mathcal L}^t(\theta^{\mathrm{sh}},\theta^t) = 0 .$$
- For all tasks $t$: $\ \nabla_{\theta^t}\hat{\mathcal L}^t(\theta^{\mathrm{sh}},\theta^t) = 0$.

**Necessary, not sufficient.** The paper states explicitly: *"Although every Pareto optimal point is Pareto stationary, the reverse may not be true."* Pareto stationarity is the **only** stationarity notion the method targets.

## 3. The min-norm point problem (the heart of MGDA)

Désidéri's MGDA finds the coefficients by solving the **minimum-norm-point** quadratic program over the probability simplex (Eq. 3):

$$
\min_{\alpha^1,\dots,\alpha^T}\ \left\{ \left\| \sum_{t=1}^{T} \alpha^t\, \nabla_{\theta^{\mathrm{sh}}} \hat{\mathcal L}^t(\theta^{\mathrm{sh}},\theta^t) \right\|_2^2 \ \Bigg|\ \sum_{t=1}^{T}\alpha^t = 1,\ \ \alpha^t \ge 0\ \ \forall t \right\}. \tag{3}
$$

**The guarantee, as stated in the paper:**

> *"Désidéri (2012) showed that either the solution to this optimization problem is 0 and the resulting point satisfies the KKT conditions, or the solution gives a descent direction that improves all tasks."*

So the dichotomy is:
- **min-norm value $=0$** $\Rightarrow$ the current point is **Pareto-stationary** (satisfies the multi-objective KKT conditions); MGDA halts.
- **min-norm value $>0$** $\Rightarrow$ the resulting combined gradient $\sum_t \alpha^t \nabla_{\theta^{\mathrm{sh}}}\hat{\mathcal L}^t$ yields a **descent direction that decreases every objective simultaneously** — no task is traded off against another at that step.

The resulting MTL algorithm: gradient descent on task-specific $\theta^t$ with $\nabla_{\theta^t}\hat{\mathcal L}^t$, and on shared $\theta^{\mathrm{sh}}$ with $\sum_t \alpha^t \nabla_{\theta^{\mathrm{sh}}}\hat{\mathcal L}^t$ where $\alpha$ solves (3).

## 4. Solving (3): analytical two-task case + Frank–Wolfe

**Two tasks ($T=2$) — closed form (Eq. 4).** With $\theta = \nabla_{\theta^{\mathrm{sh}}}\hat{\mathcal L}^1$ and $\bar\theta = \nabla_{\theta^{\mathrm{sh}}}\hat{\mathcal L}^2$, $\min_{\alpha\in[0,1]}\|\alpha\theta + (1-\alpha)\bar\theta\|_2^2$ has solution

$$
\hat\alpha \;=\; \left[ \frac{(\bar\theta - \theta)^{\!\top}\bar\theta}{\|\theta - \bar\theta\|_2^2} \right]_{+,\,\frac{1}{\ }}
\tag{4}
$$

where $[\cdot]_{+,\frac1{}}$ denotes clipping to $[0,1]$: $[a]_{+,\frac1{}} = \max\big(\min(a,1),\,0\big)$. In words: take the unconstrained minimiser $(\bar\theta-\theta)^{\!\top}\bar\theta / \|\theta-\bar\theta\|_2^2$ and clip it to $[0,1]$, returning the boundary value $0$ or $1$ when the dot-product tests show one gradient alone already achieves the minimum norm. **Algorithm 1** in the paper is exactly this analytical line search.

**Arbitrary $T$ — Frank–Wolfe (Algorithm 2).** (3) is a QP over the simplex; the authors use **Frank–Wolfe**, which is projection-free: each iteration picks the task $t$ minimising the linear approximation (the task whose gradient has smallest inner product with the current combined gradient), then performs the **line search of Algorithm 1** between the current $\alpha$-combination and that vertex. Frank–Wolfe is well suited here because the linear subproblem over the simplex is solved by a single $\arg\min$ over $T$ inner products.

## 5. MGDA-UB: making it one backward pass

**Encoder–decoder assumption (Eq. 5).** All tasks share a representation function $g$:
$$f^t\big(x;\theta^{\mathrm{sh}},\theta^t\big) = \big(f^t(\cdot;\theta^t)\circ g(\cdot;\theta^{\mathrm{sh}})\big)(x) = f^t\big(g(x;\theta^{\mathrm{sh}});\theta^t\big). \tag{5}$$
Write $Z = g(x;\theta^{\mathrm{sh}})$ for the shared representation.

**Upper bound (Eq. 6).** By the chain rule and Cauchy–Schwarz,
$$
\left\| \sum_{t=1}^{T} \alpha^t \nabla_{\theta^{\mathrm{sh}}} \hat{\mathcal L}^t(\theta^{\mathrm{sh}},\theta^t) \right\|_2^2
\ \le\ \left\| \frac{\partial Z}{\partial \theta^{\mathrm{sh}}} \right\|_2^2 \,
\left\| \sum_{t=1}^{T} \alpha^t \nabla_{Z} \hat{\mathcal L}^t(\theta^{\mathrm{sh}},\theta^t) \right\|_2^2 .
\tag{6}
$$

**MGDA-UB** drops the $\|\partial Z/\partial\theta^{\mathrm{sh}}\|_2^2$ factor (it does not depend on $\alpha$) and solves (3) with $\nabla_Z \hat{\mathcal L}^t$ in place of $\nabla_{\theta^{\mathrm{sh}}} \hat{\mathcal L}^t$. The saving: *"$\nabla_Z \hat{\mathcal L}^t$ can be computed in a single backward pass for all tasks"* — the shared-encoder Jacobian is never formed, and the per-task backward passes through the full shared trunk are avoided. Cost drops from $O(T)$ backward passes to $O(1)$.

**Theorem 1.** *Assume $\dfrac{\partial Z}{\partial\theta^{\mathrm{sh}}}$ is full-rank. If $\alpha^{1,\dots,T}$ is the solution of MGDA-UB, one of the following is true:*
*(a) $\sum_t \alpha^t \nabla_{\theta^{\mathrm{sh}}}\hat{\mathcal L}^t = 0$ and the current parameters are Pareto stationary; or*
*(b) $\sum_t \alpha^t \nabla_{\theta^{\mathrm{sh}}}\hat{\mathcal L}^t$ is a descent direction that decreases all objectives.*

i.e. the cheap surrogate inherits exactly the MGDA guarantee — **conditional on the full-rank Jacobian assumption**.

## 6. What is and is not guaranteed — read this before citing

**Guaranteed:**
- At any non-stationary iterate, the MGDA direction is a **common descent direction: every task loss decreases simultaneously** for a sufficiently small step. This is a *per-step* statement.
- The min-norm value being $0$ certifies **Pareto stationarity** (multi-objective KKT).
- Under the full-rank $\partial Z/\partial\theta^{\mathrm{sh}}$ assumption, MGDA-UB gives the same dichotomy (Theorem 1).

**NOT guaranteed:**
- **No convergence to a specific Pareto point.** The method has no mechanism to select *which* point on the Pareto front it reaches; the endpoint depends on initialisation and the trajectory. There is no preference vector, no scalarisation weight to steer to a chosen trade-off.
- **Pareto stationarity ≠ Pareto optimality.** The paper says this outright: *"Although every Pareto optimal point is Pareto stationary, the reverse may not be true."* The certificate delivered at termination is stationarity, not optimality, and (for non-convex deep nets) not even local optimality.
- No claim of coverage of the Pareto front, no rate of convergence, and no guarantee for the MGDA-UB surrogate if the Jacobian is rank-deficient.
- The descent guarantee is for the **shared** parameters' combined gradient; per-task heads are trained by ordinary gradient descent on their own loss.

## 7. Empirical results (reported)

| Setting | Result |
|---|---|
| **MultiMNIST** (two digits per image) | 97.26% (left digit) / 95.90% (right digit) accuracy — matching single-task performance and beating all MTL baselines |
| **Cityscapes** (semantic seg. + instance seg. + depth) | 66.63% mIoU, 10.25 px instance error, 2.54 px disparity error — outperforming baselines on all three metrics |
| **CelebA** (40 binary attributes, i.e. 40 tasks) | 8.25% average error vs. 8.77% for 40 independent single-task models and 8.44% for GradNorm |

The CelebA result is the scalability argument: 40 tasks is intractable for $O(T)$-backward-pass MGDA, and MGDA-UB handles it while beating both the single-task ensemble and the uniform-weighting/GradNorm baselines.

## Relation to Désidéri (2012)

Equation (3) and its dichotomy are **not new to this paper** — they are Désidéri's MGDA (see `desideri-mgda.md`, Lemma 2.1 / Theorem 2.2). The contributions here are: the framing of deep MTL as multi-objective optimisation; the Frank–Wolfe solver for (3); the encoder–decoder upper bound (6) with Theorem 1; and the large-scale empirical validation.
