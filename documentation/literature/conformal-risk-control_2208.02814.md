# Conformal Risk Control 

Anastasios N. Angelopoulos[1] , Stephen Bates[1] , Adam Fisch[2] , Lihua Lei[3] , and Tal Schuster[4] 

> 1University of California, Berkeley 

> 2Massachusetts Institute of Technology 

> 3Stanford University 

> 4Google Research 

## **Abstract** 

We extend conformal prediction to control the expected value of any monotone loss function. The algorithm generalizes split conformal prediction together with its coverage guarantee. Like conformal prediction, the conformal risk control procedure is tight up to an _O_ (1 _/n_ ) factor. We also introduce extensions of the idea to distribution shift, quantile risk control, multiple and adversarial risk control, and expectations of U-statistics. Worked examples from computer vision and natural language processing demonstrate the usage of our algorithm to bound the false negative rate, graph distance, and token-level F1-score. 

## **1 Introduction** 

We seek to endow some pre-trained machine learning model with guarantees on its performance as to ensure its safe deployment. Suppose we have a base model _f_ that is a function mapping inputs _x ∈X_ to values in some other space, such as a probability distribution over classes. Our job is to design a procedure that takes the output of _f_ and post-processes it into quantities with desirable statistical guarantees. 

Split conformal prediction [1, 2], which we will henceforth refer to simply as “conformal prediction”, has been useful in areas such as computer vision [3] and natural language processing [4] to provide such a guarantee. By measuring the model’s performance on a _calibration dataset_ �( _Xi, Yi_ )� _ni_ =1[of][feature-response][pairs,] conformal prediction post-processes the model to construct prediction sets that bound the _miscoverage_ , 

**==> picture [291 x 19] intentionally omitted <==**

where ( _Xn_ +1 _, Yn_ +1) is a new test point, _α_ is a user-specified error rate (e.g., 10%), and _C_ is a function of the model and calibration data that outputs a prediction set. Note that _C_ is formed using the first _n_ data points, and the probability in (1) is over the randomness in all _n_ + 1 data points (i.e., the draw of both the calibration and test points). 

In this work, we extend conformal prediction to prediction tasks where the natural notion of error is not simply miscoverage. In particular, our main result is that a generalization of conformal prediction provides guarantees of the form 

**==> picture [293 x 19] intentionally omitted <==**

for any bounded _loss function ℓ_ that shrinks as _C_ ( _Xn_ +1) grows. We call this a _conformal risk control_ guarantee. Note that (2) recovers the conformal miscoverage guarantee in (1) when using the miscoverage loss, _ℓ_ � _C_ ( _Xn_ +1) _, Yn_ +1) = 1 _{Yn_ +1 _∈C/_ ( _Xn_ +1) _}_ . However, our algorithm also extends conformal prediction to situations where other loss functions, such as the false negative rate (FNR) or F1-score, are more appropriate. 

As an example, consider multilabel classification, where the _Yi ⊆{_ 1 _, ..., K}_ are sets comprising a subset of _K_ classes. Given a trained multilabel classifier _f_ : _X →_ [0 _,_ 1] _[K]_ , we want to output sets that include a large fraction of the true classes in _Yi_ . To that end, we post-process the model’s raw outputs into the set of classes with sufficiently high scores, _Cλ_ ( _x_ ) = _{k_ : _f_ ( _X_ ) _k ≥_ 1 _− λ}_ . Note that as the threshold _λ_ 

1 

grows, we include more classes in _Cλ_ ( _x_ )—i.e., it becomes more conservative. In this case, conformal risk control finds a threshold value _λ_[ˆ] that controls the fraction of missed classes, i.e., the expected value of _ℓ_ � _Cλ_ ˆ( _Xn_ +1) _, Yn_ +1� = 1 _−|Yn_ +1 _∩Cλ_ ( _Xn_ +1) _|/|Yn_ +1 _|_ . Setting _α_ = 0 _._ 1 would ensure that our algorithm produces sets _Cλ_ ˆ( _Xn_ +1) containing _≥_ 90% of the true classes in _Yn_ +1 on average. 

## **1.1 Algorithm and preview of main results** 

Formally, we will consider post-processing the predictions of the model _f_ to create a function _Cλ_ ( _·_ ). The function has a parameter _λ_ that encodes its level of conservativeness: larger _λ_ values yield more conservative outputs (e.g., larger prediction sets). To measure the quality of the output of _Cλ_ , we consider a loss function _ℓ_ ( _Cλ_ ( _x_ ) _, y_ ) _∈_ ( _−∞, B_ ] for some _B < ∞_ . We require the loss function to be non-increasing as a function of _n λ_ . Our goal is to choose _λ_[ˆ] based on the observed data �( _Xi, Yi_ )� _i_ =1[so][that][risk][control][as][in][(2)][holds.] 

We now rewrite this same task in a more notationally convenient and abstract form. Consider an exchangeable collection of non-increasing, random functions _Li_ : Λ _→_ ( _−∞, B_ ], _i_ = 1 _, . . . , n_ +1. Throughout _△_ the paper, we assume _λ_ max = sup Λ _∈_ Λ. We seek to use the first _n_ functions to choose a value of the parameter, _λ_[ˆ] , in such a way that the risk on the unseen function is controlled: 

**==> picture [273 x 19] intentionally omitted <==**

We are primarily motivated by the case where _Li_ ( _λ_ ) = _ℓ_ ( _Cλ_ ( _Xi_ ) _, Yi_ ), in which case the guarantee in (3) coincides with risk control as in (2). 

Now we describe the algorithm. Let _R_[�] _n_ ( _λ_ ) = ( _L_ 1( _λ_ )+ _. . ._ + _Ln_ ( _λ_ )) _/n_ . Given any desired risk level upper bound _α ∈_ ( _−∞, B_ ), define 

**==> picture [323 x 25] intentionally omitted <==**

When the set is empty, we define _λ_[ˆ] = _λ_ max. Our proposed _conformal risk control_ algorithm is to deploy _λ_[ˆ] on the forthcoming test point. Our main result is that this algorithm satisfies (3). When the _Li_ are i.i.d. from a continuous distribution, the algorithm satisfies a lower bound saying it is not too conservative, 

**==> picture [114 x 22] intentionally omitted <==**

We show the reduction from conformal risk control to conformal prediction in Section 2.3. Furthermore, if the risk is non-monotone, then this algorithm does not control the risk; we discuss this in Section 2.4. Finally, we provide both practical examples using real-world data and several theoretical extensions of our procedure in Sections 3 and 4, respectively. 

## **1.2 Related work** 

Conformal prediction was developed by Vladimir Vovk and collaborators beginning in the late 1990s [1, 5], and has recently become a popular uncertainty estimation tool in the machine learning community, due to its favorable model-agnostic, distribution-free, finite-sample guarantees. See [6] for a modern introduction to the area or [7] for a more classical alternative. As previously discussed, in this paper we primarily build on _split conformal prediction_ [2]; statistical properties of this algorithm including the coverage upper bound were studied in [8]. Recently there have been many extensions of the conformal algorithm, mainly targeting deviations from exchangeability [9–12] and improved conditional coverage [3, 13–16]. Most relevant to us is recent work on risk control in high probability [17–19] and its applications [20–26, _inter alia_ ]. Though these works closely relate to ours in terms of motivation, the algorithm presented herein differs greatly: it has a guarantee in expectation, and neither the algorithm nor its analysis share much technical similarity with these previous works. 

To elaborate on the difference between our work and previous literature, first consider conformal prediction. The purpose of conformal prediction is to provide coverage guarantees of the form in (1). The guarantee 

2 

available through conformal risk control, (3), strictly subsumes that of conformal prediction; it is generally impossible to recast risk control as coverage control. As a second question, one might ask whether (3) can be achieved through standard statistical machinery, such as uniform concentration inequalities. Though it is possible to integrate a uniform concentration inequality to get a bound in expectation, this strategy tends to be excessively loose both in theory and in practice (see, e.g., the bound of [27]). The technique herein avoids these complications; it is simpler than concentration-based approaches, practical to implement, and tight up to a factor of _O_ (1 _/n_ ), which is comparatively faster than concentration would allow. Finally, herein we target distribution-free finite-sample control of (3), but as a side-note it is also worth pointing the reader to the rich literature on functional central limit theorems [28], which are another way of estimating risk functions. 

## **2 Theory** 

In this section, we establish the core theoretical properties of conformal risk control. All proofs, unless otherwise specified, are deferred to Appendix B. 

## **2.1 Risk control** 

We first show that the proposed algorithm leads to risk control when the loss is monotone. 

**Theorem 1.** _Assume that Li_ ( _λ_ ) _is non-increasing in λ, right-continuous, and_ 

**==> picture [346 x 17] intentionally omitted <==**

_Then_ 

**==> picture [72 x 13] intentionally omitted <==**

_Proof._ Let _R_[�] _n_ +1( _λ_ ) = ( _L_ 1( _λ_ ) + _. . ._ + _Ln_ +1( _λ_ )) _/_ ( _n_ + 1) and 

**==> picture [144 x 19] intentionally omitted <==**

Since inf _λ Li_ ( _λ_ ) = _Li_ ( _λ_ max) _≤ α_ , _λ_[ˆ] _[′]_ is well-defined almost surely. Since _Ln_ +1( _λ_ ) _≤ B_ , we know _R_[�] _n_ +1( _λ_ ) = _n_ +1 _n[R]_[�] _[n]_[(] _[λ]_[) +] _[L][n] n_[+] +1[1][(] _[λ]_[)] _≤ n_ +1 _n[R]_[�] _[n]_[(] _[λ]_[) +] _nB_ +1[.][Thus,] 

**==> picture [191 x 22] intentionally omitted <==**

This implies _λ_[ˆ] _[′] ≤ λ_[ˆ] when the LHS holds for some _λ ∈_ Λ. When the LHS is above _α_ for all _λ ∈_ Λ, by definition, _λ_[ˆ] = _λ_ max _≥ λ_[ˆ] _[′]_ . Thus, _λ_[ˆ] _[′] ≤ λ_[ˆ] almost surely. Since _Li_ ( _λ_ ) is non-increasing in _λ_ , 

**==> picture [298 x 19] intentionally omitted <==**

Let _E_ be the multiset of loss functions _{L_ 1 _, . . . , Ln_ +1 _}_ . Then _λ_[ˆ] _[′]_ is a function of _E_ , or, equivalently, _λ_[ˆ] _[′]_ is a constant conditional on _E_ . Additionally, _Ln_ +1( _λ_ ) _|E ∼_ Uniform( _{L_ 1 _, ..., Ln_ +1 _}_ ) by exchangeability. These facts combined with the right-continuity of _Li_ imply 

**==> picture [180 x 30] intentionally omitted <==**

The proof is completed by the law of total expectation and (6). 

3 

## **2.2 A risk lower bound** 

Next we show that the conformal risk control procedure is tight up to a factor 2 _B/_ ( _n_ +1). Like the standard conformal coverage upper bound, the proof will rely on a form of continuity that prohibits large jumps in the risk function. Towards that end, we will define the _jump function_ below, which quantifies the size of the discontinuity in a right-continuous input function _l_ at point _λ_ : 

**==> picture [124 x 15] intentionally omitted <==**

The jump function measures the size of a discontinuity at _l_ ( _λ_ ). When there is a discontinuity and _l_ is non-increasing, _J_ ( _l, λ_ ) _>_ 0. When there is no discontinuity, the jump function is zero. The next theorem will assume that the probability that _Li_ has a discontinuity at any pre-specified _λ_ is P( _J_ ( _Li, λ_ ) _>_ 0) = 0. Under this assumption the conformal risk control procedure is not too conservative. 

**Theorem 2.** _In the setting of Theorem 1, further assume that the Li are i.i.d., Li ≥_ 0 _, and for any λ,_ P ( _J_ ( _Li, λ_ ) _>_ 0) = 0 _. Then_ 

**==> picture [114 x 22] intentionally omitted <==**

## **2.3 Conformal prediction reduces to risk control** 

Conformal prediction can be thought of as controlling the expectation of an indicator loss function. Recall that the risk upper bound (2) specializes to the conformal coverage guarantee in (1) when the loss function is the indicator of a miscoverage event. The conformal risk control procedure specializes to conformal prediction under this loss function as well. However, the risk lower bound in Theorem 2 has a slightly worse constant than the usual conformal guarantee. We now describe these correspondences. 

First, we show the equivalence of the algorithms. In conformal prediction, we have conformal scores _s_ ( _Xi, Yi_ ) for some score function _s_ : _X × Y →_ R. Based on this score function, we create prediction sets for the test point _Xn_ +1 as 

**==> picture [150 x 14] intentionally omitted <==**

where _λ_[ˆ] is the conformal quantile, a parameter that is set based on the calibration data. In particular, conformal prediction chooses _λ_[ˆ] to be the _⌈_ ( _n_ +1)(1 _− α_ ) _⌉/n_ sample quantile of _{s_ ( _Xi, Yi_ ) _}[n] i_ =1[.][To formulate this in] the language of risk control, we consider a _miscoverage loss L_[Cvg] _i_ ( _λ_ ) = 1 _Yi ∈/ C_[�] _λ_ ( _Xi_ ) = 1 _{s_ ( _Xi, Yi_ ) _> λ}_ . � � Direct calculation of _λ_[ˆ] from (4) then shows the equivalence of the proposed procedure to conformal prediction: 

**==> picture [450 x 79] intentionally omitted <==**

Next, we discuss how the risk lower bound relates to its conformal prediction equivalent. In the setting of conformal prediction, [8] proves that P( _Yn_ +1 _∈C/ λ_ ˆ( _Xn_ +1)) _≥ α −_ 1 _/_ ( _n_ + 1) when the conformal score function follows a continuous distribution. Theorem 2 recovers this guarantee with a slightly worse constant: P( _Yn_ +1 _∈C/ λ_ ˆ( _Xn_ +1)) _≥ α −_ 2 _/_ ( _n_ + 1). First, note that our assumption in Theorem 2 about the distribution of discontinuities specializes to the continuity of the score function when the miscoverage loss is used: 

**==> picture [222 x 19] intentionally omitted <==**

However, the bound for the conformal case is better than the bound for the general case in Theorem 2 by a factor of two. We do not know whether this factor of 2 is improvable. However, this factor is of little practical importance, as the difference between 1 _/_ ( _n_ +1) and 2 _/_ ( _n_ +1) is small even for moderate values of _n_ . 

4 

## **2.4 Controlling general loss functions** 

We next show that the conformal risk control algorithm does _not_ control the risk if the _Li_ are not assumed to be monotone. In particular, (3) does not hold. We show this by example. 

**Proposition 1.** _For any ϵ, there exists a non-monotone loss function such that_ 

**==> picture [96 x 19] intentionally omitted <==**

Notice that for any desired level _α_ , the expectation in (3) can be arbitrarily close to _B_ . Since the function values here are in [0 _, B_ ], this means that even for bounded random variables, risk control can be violated by an arbitrary amount—unless further assumptions are placed on the _Li_ . However, the algorithms developed may still be appropriate for near-monotone loss functions. Simply ‘monotonizing’ all loss functions _Li_ and running conformal risk control will guarantee (3), but this strategy will only be powerful if the loss is near-monotone. For concreteness, we describe this procedure below as a corollary of Theorem 1. 

**Corollary 1.** _Allow Li_ ( _λ_ ) _to be any (possibly non-monotone) function of λ satisfying 5. Take_ 

_Then,_ 

**==> picture [386 x 65] intentionally omitted <==**

If the loss function is already monotone, then _λ_[˜] reduces to _λ_[ˆ] . We propose a further algorithm for picking _λ_ in Appendix A that provides an asymptotic risk-control guarantee for _non-monotone_ loss functions. However, this algorithm again is only powerful when the risk E[ _Ln_ +1( _λ_ )] is near-monotone and reduces to the standard conformal risk control algorithm when the loss is monotone. 

## **3 Examples** 

To demonstrate the flexibility and empirical effectiveness of the proposed algorithm, we apply it to four tasks across computer vision and natural language processing. All four loss functions are non-binary, monotone losses bounded by 1. They are commonly used within their respective application domains. Our results validate that the procedure bounds the risk as desired and gives useful outputs to the end-user. We note that the choices of _Cλ_ used herein are _only for the purposes of illustration_ ; any nested family of sets will work. For each example use case, for a representative _α_ (details provided for each task) we provide both qualitative results, as well as quantitative histograms of the risk and set sizes over 1000 random data splits that demonstrate valid risk control (i.e., with mean _≤ α_ ). Code to reproduce our examples is available at the following GitHub link: `https://github.com/aangelopoulos/conformal-risk` . 

## **3.1 FNR control in tumor segmentation** 

In the tumor segmentation setting, our input is a _d × d_ image and our label is a set of pixels _Yi ∈ ℘_ ( _{_ (1 _,_ 1) _,_ (1 _,_ 2) _, ...,_ ( _d, d_ ) _}_ ), where _℘_ denotes the power set. We build on an image segmentation model _f_ : _X →_ [0 _,_ 1] _[d][×][d]_ outputting a probability for each pixel and measure loss as the fraction of false negatives, 

**==> picture [385 x 24] intentionally omitted <==**

The expected value of _L_[FNR] _i_ is the FNR. Since _L_[FNR] _i_ is monotone, so is the FNR. Thus, we use the technique in Section 2.1 to pick _λ_[ˆ] by (4) that controls the FNR on a new point, resulting in the following guarantee: 

**==> picture [274 x 18] intentionally omitted <==**

5 

**==> picture [468 x 189] intentionally omitted <==**

**==> picture [469 x 118] intentionally omitted <==**

**----- Start of picture text -----**<br>
10 [0]<br>30<br>20 10 1<br>10 10 2<br>0<br>0.06 0.07 0.08 0.09 0.10 0.11 0.12 0.13 0 5 10 15 20 25<br>risk set size as a fraction of polyp size<br>density<br>**----- End of picture text -----**<br>


Figure 1: **FNR control in tumor segmentation** . The top figure shows examples of our procedure with correct pixels in white, false positives in blue, and false negatives in red. The bottom plots report FNR and set size over 1000 independent random data splits. The dashed gray line marks _α_ . 

For evaluating the proposed procedure we pool data from several online open-source gut polyp segmentation datasets: Kvasir, Hyper-Kvasir, CVC-ColonDB, CVC-ClinicDB, and ETIS-Larib. We choose a PraNet [29] as our base model _f_ and used _n_ = 1000, and evaluated risk control with the 781 remaining validation data points. We report results with _α_ = 0 _._ 1 in Figure 1. The mean and standard deviation of the risk over 1000 trials are 0.0987 and 0.0114, respectively. 

## **3.2 FNR control in multilabel classification** 

In the multilabel classification setting, our input _Xi_ is an image and our label is a set of classes _Yi ⊂ {_ 1 _, . . . , K}_ for some number of classes _K_ . Using a multiclass classification model _f_ : _X →_ [0 _,_ 1] _[K]_ , we form prediction sets and calculate the number of false positives exactly as in (7). By Theorem 1, picking _λ_[ˆ] as in (4) again yields the FNR-control guarantee in (8). 

We use the Microsoft Common Objects in Context (MS COCO) computer vision dataset [30], a largescale 80-class multiclass classification baseline dataset commonly used in computer vision, to evaluate the proposed procedure. We choose a TResNet [31] as our base model _f_ and used _n_ = 4000, and evaluated risk control with 1000 validation data points. We report results with _α_ = 0 _._ 1 in Figure 2. The mean and standard deviation of the risk over 1000 trials are 0.0996 and 0.0052, respectively. 

6 

**==> picture [469 x 307] intentionally omitted <==**

**----- Start of picture text -----**<br>
backpack<br>h ndbag<br>suitcase<br>train<br>dining table<br>potted plant<br>80 0.30<br>0.25<br>60<br>0.20<br>40 0.15<br>0.10<br>20<br>0.05<br>0 0.00<br>0.09 0.10 0.11 0.12 0 2 4 6 8 10 12<br>risk size<br>density<br>**----- End of picture text -----**<br>


Figure 2: **FNR control on MS COCO** . The top figure shows examples of our procedure with correct classes in black, false positives in blue, and false negatives in red. The bottom plots report FNR and set size over 1000 independent random data splits. The dashed gray line marks _α_ . 

## **3.3 Control of graph distance in hierarchical image classification** 

In the _K_ -class hierarchical classification setting, our input _Xi_ is an image and our label is a leaf node _Yi ∈{_ 1 _, ..., K}_ on a tree with nodes _V_ and edges _E_ . Using a single-class classification model _f_ : _X →_ ∆ _[K]_ , we calibrate a loss in graph distance between the interior node we select and the closest ancestor of the ˆ true class. For any _x ∈X_ , let _y_ ( _x_ ) = arg max _k f_ ( _x_ ) _k_ be the class with the highest estimated probability. Further, let _d_ : _V ×V →_ Z be the function that returns the length of the shortest path between two nodes, let _A_ : _V →_ 2 _[V]_ be the function that returns the ancestors of its argument, and let _P_ : _V →_ 2 _[V]_ be the function that returns the set of leaf nodes that are descendants of its argument. We also let _g_ ( _v, x_ ) = � _f_ ( _x_ ) _k_ be _k∈P_ ( _v_ ) 

the sum of scores of leaves descended from _v_ . Further, define a hierarchical distance 

**==> picture [118 x 17] intentionally omitted <==**

For a set of nodes _Cλ ∈_ 2 _[V]_ , we then define the set-valued loss 

**==> picture [340 x 25] intentionally omitted <==**

This loss returns zero if _y_ is a child of any element in _Cλ_ , and otherwise returns the minimum distance between any element of _Cλ_ and any ancestor of _y_ , scaled by the depth _D_ . Thus, it is a monotone loss function and can be controlled by choosing _λ_[ˆ] as in (4) to achieve the guarantee 

**==> picture [82 x 18] intentionally omitted <==**

7 

**==> picture [469 x 273] intentionally omitted <==**

**----- Start of picture text -----**<br>
soup bowl Loafer poncho candle<br>dish shoe cloak lamp<br>hot pot sandal cloak jack-o'-lantern<br>meat loaf table lamp spotlight soup bowl<br>dish lamp lamp dish<br>burrito candle candle consomme<br>10 [0]<br>10 1<br>100 10 2<br>0<br>0.047 0.048 0.049 0.050 0.051 0.052 0.053 0 1 2 3 4 5 6 7 8<br>risk height<br>density<br>**----- End of picture text -----**<br>


Figure 3: **Control of graph distance on hierarchical ImageNet** . The top figure shows examples of our procedure with correct classes in black, false positives in blue, and false negatives in red. The bottom plots report our minimum hierarchical distance loss and set size over 1000 independent random data splits. The dashed gray line marks _α_ . 

For this experiment, we use the ImageNet dataset [32], which comes with an existing label hierarchy, WordNet, of maximum depth _D_ = 14. We choose a ResNet152 [33] as our base model _f_ and used _n_ = 30000, and evaluated risk control with the remaining 20000. We report results with _α_ = 0 _._ 05 in Figure 3. The mean and standard deviation of the risk over 1000 trials are 0.0499 and 0.0011, respectively. 

## **3.4 F1-score control in open-domain question answering** 

In the open-domain question answering setting, our input _Xi_ is a question and our label _Yi_ is a set of (possibly non-unique) correct answers. For example, the input 

**==> picture [194 x 11] intentionally omitted <==**

could have the answer set 

**==> picture [310 x 11] intentionally omitted <==**

Formally, here we treat all questions and answers as being composed of sequences (up to size _m_ ) of tokens in a vocabulary _V_ —i.e., assuming _k_ valid answers, we have _Xi ∈Z_ and _Yi ∈Z[k]_ , where _Z_ := _V[m]_ . Using an open-domain question answering model that individually scores candidate output answers _f_ : _Z ×Z →_ R, we calibrate the _best_ token-based F1-score of the prediction set, taken over all pairs of predictions and answers: 

**==> picture [214 x 27] intentionally omitted <==**

We define the F1-score following popular QA evaluation metrics [34], where we treat predictions and ground truth answers as bags of tokens and compute the geometric average of their precision and recall (while ignoring punctuation and articles _{_ “a”, “an”, “the” _}_ ). Since _L_[F1] _i_[,][as][defined][in][this][way,][is][monotone][and][upper] 

8 

**==> picture [470 x 260] intentionally omitted <==**

**----- Start of picture text -----**<br>
{1 august 1965, 1965, 11 january 2006, …}<br>when were cigarette ads banned from tv uk?<br>Answers = {1 august 1965, …} F1 = 1.0<br>{robert wilkins, jesus, david, keith green, …}<br>who told the story of the prodigal son?<br>Answers = {Jesus Christ} F1 = 0.66<br>{richard bedford bennett, mike lake, …}<br>who was the 11th prime minister of canada?<br>Answers = {r.b. bennett, …} F1 = 0.40<br>{desert, desert climate, arid, …}<br>what is the year round weather in dubai?<br>Answers = {tropical desert climate} F1 = 0.80<br>25<br>10 1<br>20<br>15<br>10<br>5 10 2<br>0<br>0.26 0.28 0.30 0.32 0.34 20 22 24 26 28 30<br>risk set size<br>density<br>**----- End of picture text -----**<br>


Figure 4: **F1-score control on Natural Questions** . The top figure shows examples of our procedure with fully correct answers in green, partially correct answers in blue, and false positives in gray. Note that due to the nature of the evaluation, answers that are technically correct may still be down-graded if they do not match the reference. We treat this as part of the randomness in the task. The bottom plots report the F1 risk and average set size over 1000 independent random data splits. The dashed gray line marks _α_ . 

bounded by 1, it can be controlled by choosing _λ_[ˆ] as in Section 2.1 to achieve the following guarantee: 

**==> picture [78 x 19] intentionally omitted <==**

We use the Natural Questions (NQ) dataset [35], a popular open-domain question answering baseline, to evaluate our method. We use the splits distributed as part of the Dense Passage Retrieval (DPR) package [36]. Our base model is the DPR Retriever-Reader model [36], which retrieves passages from Wikipedia that might contain the answer to the given query, and then uses a reader model to extract text sub-spans from the retrieved passages that serve as candidate answers. Instead of enumerating all possible answers to a given question (which is intractable), we retrieve the top several hundred candidate answers, extracted from the top 100 passages (which is sufficient to control all risks of interest). We use _n_ = 2500 calibration points, and evaluate risk control with the remaining 1110. We report results with _α_ = 0 _._ 3 (chosen empirically as the lowest F1 score which typically results in nearly correct answers) in Figure 4. The mean and standard deviation of the risk over 1000 trials are 0.2996 and 0.0150, respectively. 

## **4 Extensions** 

In this section, we discuss several theoretical extensions of our procedure. 

9 

## **4.1 Risk control under distributional shift** 

Suppose the researcher wants to control the risk under a distribution shift. Then the goal in (3) can be redefined as 

**==> picture [358 x 19] intentionally omitted <==**

where _P_ test denotes the test distribution that is different from the training distribution _P_ train that ( _Xi, Yi_ ) _[n] i_ =1 are sampled from. Assuming that _P_ test is absolutely continuous with respect to _P_ train, the weighted objective (9) can be rewritten as 

**==> picture [386 x 46] intentionally omitted <==**

When _w_ is known and bounded, we can apply our procedure on the loss function _L_[˜] _n_ +1( _λ_ ) = _w_ ( _Xn_ +1 _, Yn_ +1) _Ln_ +1( _λ_ ), which is non-decreasing, bounded, and right-continuous in _λ_ whenever _Ln_ +1 is. Thus, Theorem 1 guarantees that the resulting _λ_[ˆ] satisfies (10). 

In the setting of transductive learning, _Xn_ +1 is available to the user. If the conditional distribution of _Y_ given _X_ remains the same in the training and test domains, the distributional shift reduces to a covariate shift and 

**==> picture [196 x 25] intentionally omitted <==**

In this case, we can achieve the risk control even when _w_ is unbounded. In particular, assuming _Li ∈_ [0 _, B_ ], for any potential value _x_ of the covariate, we define 

**==> picture [220 x 26] intentionally omitted <==**

When _λ_ does not exist, we simply set _λ_[ˆ] ( _x_ ) = max Λ. It is not hard to see that _λ_[ˆ] ( _x_ ) _≡ λ_[ˆ] in the absence of covariate shifts. We can prove the following result. 

**Proposition 2.** _In the setting of Theorem 1,_ 

**==> picture [270 x 14] intentionally omitted <==**

It is easy to show that the weighted conformal procedure [9] is a special case with _Li_ ( _λ_ ) = 1 _{Yi ̸∈Cλ_ ( _Xi_ ) _}_ where _Cλ_ ( _Xi_ ) is the prediction set that thresholds the conformity score at _λ_ . Thus, Proposition 2 generalizes [9] to any monotone risk. When the covariate shift _w_ ( _x_ ) is unknown but unlabeled data in the test domain are available, it can be estimated, up to a multiplicative factor that does not affect _λ_[ˆ] ( _x_ ), by any probabilistic classification algorithm; see [37] and [38] in the context of missing and censored data, respectively. We leave the full investigation of weighted conformal risk control with an estimated covariate shift for future research. 

## **Total variation bound** 

Finally, for arbitrary distribution shifts, we give a total variation bound describing the way standard (unweighted) conformal risk control degrades. The bound is analogous to that of [11]for independent but non-identically distributed data (see their Section 4.1), though the proof is different. Here we will use the notation _Zi_ = ( _Xi, Yi_ ), and _λ_[ˆ] ( _Z_ 1 _, . . . , Zn_ ) to refer to that chosen in (4). 

**Proposition 3.** _Let Z_ = ( _Z_ 1 _, . . . , Zn_ +1) _be a sequence of random variables. Then, under the conditions in Theorem 1,_ 

**==> picture [174 x 28] intentionally omitted <==**

10 

_If further the assumptions of Theorem 2 hold,_ 

**==> picture [230 x 31] intentionally omitted <==**

## **4.2 Quantile risk control** 

[39] generalizes [18] to control the quantile of a monotone loss function conditional on ( _Xi, Yi_ ) _[n] i_ =1[with][prob-] ability 1 _− δ_ over the calibration dataset for any user-specified tolerance parameter _δ_ . In some applications, it may be sufficient to control the unconditional quantile of the loss function, which alleviates the burden of the user to choose the tolerance parameter _δ_ . 

For any random variable _X_ , let 

**==> picture [174 x 13] intentionally omitted <==**

Analogous to (3), we want to find _λ_[ˆ] based on ( _Xi, Yi_ ) _[n] i_ =1[such][that] 

**==> picture [295 x 19] intentionally omitted <==**

By definition, 

**==> picture [280 x 19] intentionally omitted <==**

As a consequence, quantile risk control is equivalent to expected risk control (3) with loss function _L_[˜] _i_ ( _λ_ ) = 1 _{Li_ ( _λ_ ) _> α}_ . Let 

**==> picture [272 x 31] intentionally omitted <==**

**Proposition 4.** _In the setting of Theorem 1,_ (11) _is achieved._ 

[39] considers the high-probability control of a wider class of quantile-based risks which include the conditional value-at-risk (CVaR). It is unclear whether those more general risks can be controlled unconditionally. We leave this open problem for future research. 

## **4.3 Controlling multiple risks** 

Let _Li_ ( _λ_ ; _γ_ ) be a family of loss functions indexed by _γ ∈_ Γ for some domain Γ that may have infinitely many elements. A researcher may want to control E[ _Li_ ( _λ_ ; _γ_ )] at level _α_ ( _γ_ ). Equivalently, we need to find an _λ_[ˆ] based on ( _Xi, Yi_ ) _[n] i_ =1[such][that] 

**==> picture [282 x 31] intentionally omitted <==**

Though the above worst-case risk is not an expectation, it can still be controlled. Towards this end, we define 

**==> picture [387 x 31] intentionally omitted <==**

Then the risk is controlled. 

**Proposition 5.** _In the setting of Theorem 1,_ (12) _is satisfied._ 

11 

## **4.4 Adversarial risks** 

We next show how to control risks defined by adversarial perturbations. We adopt the same notation as Section 4.3. [18] (Section 6.3) discusses the adversarial risk where Γ parametrizes a class of perturbations of _Xn_ +1, e.g., _Li_ ( _λ_ ; _γ_ ) = _L_ ( _Xi_ + _γ, Yi_ ) and Γ = _{γ_ : _∥γ∥∞ ≤ ϵ}_ . A researcher may want to find an _λ_[ˆ] based on ( _Xi, Yi_ ) _[n] i_ =1[such][that] 

**==> picture [278 x 19] intentionally omitted <==**

This can be recast as a conformal risk control problem by taking _L_[˜] _i_ ( _λ_ ) = sup _γ∈_ Γ _Li_ ( _λ_ ; _γ_ ). Then, the following choice of _λ_ leads to risk control: 

**==> picture [192 x 31] intentionally omitted <==**

**Proposition 6.** _In the setting of Theorem 1,_ (14) _is satisfied._ 

## **4.5 U-risk control** 

For ranking and metric learning, [18] considered loss functions that depend on two test points. In general, _λ_ forˆ _k_ basedany _k_ on _>_ 1( _X_ and _i, Yi_ subset) _[n] i_ =1[such] _S ⊂{_[that] 1 _, . . . , n_ + _k}_ with _|S|_ = _k_ , let _LS_ ( _λ_ ) be a loss function. Our goal is to find 

**==> picture [294 x 19] intentionally omitted <==**

We call the LHS a U-risk since, for any fixed _λ_[ˆ] _k_ , it is the expectation of an order- _k_ U-statistic. As a natural extension, we can define 

**==> picture [409 x 37] intentionally omitted <==**

Again, we define _λ_[ˆ] _k_ = _λ_ max when the right-hand side is an empty set. Then we can prove the following result. 

**Proposition 7.** _Assume that LS_ ( _λ_ ) _is non-increasing in λ, right-continuous, and_ 

**==> picture [228 x 17] intentionally omitted <==**

_Then_ (15) _is achieved._ 

## **5 Conclusion** 

This generalization of conformal prediction broadens its scope to new applications, as shown in Section 3. The mathematical tools developed in Section 2, Section 4, and the Appendix may be of independent technical interest, since they provide a new and more general language for studying conformal prediction along with new results about its validity. 

## **Acknowledgements** 

The authors thank Christopher Yeh for pointing out that the factor of 2 in Theorem 2 may not be tight, correcting an error in an earlier draft. The incorrect proposition stating that it was tight has been removed; 

12 

the tightness of this factor remains an open question. The authors would like to thank Nicolas Christianson, Amit Kohli, Sherrie Wang, and Tijana Zrni´c for comments on early drafts. A. A. would like to thank Ziheng (Tony) Wang for helpful conversations. A. A. is funded by the NSF GRFP and a Berkeley Fellowship. S. B. is supported by the NSF FODSI fellowship and the Simons institute. A. F. is partially funded by the NSF GRFP and MIT MLPDS. 

## **References** 

- [1] V. Vovk, A. Gammerman, and G. Shafer, _Algorithmic Learning in a Random World_ . New York, NY, USA: Springer, 2005. 

- [2] H. Papadopoulos, K. Proedrou, V. Vovk, and A. Gammerman, “Inductive confidence machines for regression,” in _Machine Learning: European Conference on Machine Learning_ , 2002, pp. 345–356. 

- [3] A. N. Angelopoulos, S. Bates, J. Malik, and M. I. Jordan, “Uncertainty sets for image classifiers using conformal prediction,” in _International Conference on Learning Representations (ICLR)_ , 2021. 

- [4] A. Fisch, T. Schuster, T. S. Jaakkola, and R. Barzilay, “Efficient conformal prediction via cascaded inference with expanded admission,” in _International Conference on Learning Representations_ , 2021. 

- [5] V. Vovk, A. Gammerman, and C. Saunders, “Machine-learning applications of algorithmic randomness,” in _International Conference on Machine Learning_ , 1999, pp. 444–453. 

- [6] A. N. Angelopoulos and S. Bates, _A gentle introduction to conformal prediction and distribution-free uncertainty quantification_ , 2021. 

- [7] G. Shafer and V. Vovk, “A tutorial on conformal prediction,” _Journal of Machine Learning Research_ , vol. 9, no. Mar, pp. 371–421, 2008. 

- [8] J. Lei, M. G’Sell, A. Rinaldo, R. J. Tibshirani, and L. Wasserman, “Distribution-free predictive inference for regression,” _Journal of the American Statistical Association_ , vol. 113, no. 523, pp. 1094–1111, 2018. 

- [9] R. J. Tibshirani, R. Foygel Barber, E. Candes, and A. Ramdas, “Conformal prediction under covariate shift,” in _Advances in Neural Information Processing Systems_ , vol. 32, 2019, pp. 2530–2540. 

- [10] I. Gibbs and E. Candes, “Adaptive conformal inference under distribution shift,” _Advances in Neural Information Processing Systems_ , vol. 34, pp. 1660–1672, 2021. 

- [11] R. F. Barber, E. J. Candes, A. Ramdas, and R. J. Tibshirani, “Conformal prediction beyond exchangeability,” _arXiv preprint arXiv:2202.13415_ , 2022. 

- [12] C. Fannjiang, S. Bates, A. N. Angelopoulos, J. Listgarten, and M. I. Jordan, “Conformal prediction for the design problem,” _arXiv preprint arXiv:2202.03613_ , 2022. 

- [13] R. Barber, E. Cand`es, A. Ramdas, and R. Tibshirani, “The limits of distribution-free conditional predictive inference,” _Information and Inference_ , vol. 10, Aug. 2020. 

- [14] Y. Romano, E. Patterson, and E. Cand`es, “Conformalized quantile regression,” in _Advances in Neural Information Processing Systems_ , vol. 32, 2019, pp. 3543–3553. 

- [15] L. Guan, “Conformal prediction with localization,” 2020. 

- [16] Y. Romano, M. Sesia, and E. Cand`es, “Classification with valid and adaptive coverage,” in _Advances in Neural Information Processing Systems_ , H. Larochelle, M. Ranzato, R. Hadsell, M. F. Balcan, and H. Lin, Eds., vol. 33, Curran Associates, Inc., 2020, pp. 3581–3591. 

- [17] V. Vovk, “Conditional validity of inductive conformal predictors,” in _Proceedings of the Asian Conference on Machine Learning_ , vol. 25, 2012, pp. 475–490. 

- [18] S. Bates, A. Angelopoulos, L. Lei, J. Malik, and M. I. Jordan, “Distribution-free, risk-controlling prediction sets,” _Journal of the ACM_ , vol. 68, no. 6, Sep. 2021. 

- [19] A. N. Angelopoulos, S. Bates, E. J. Cand`es, M. I. Jordan, and L. Lei, “Learn then Test: Calibrating predictive algorithms to achieve risk control,” _arXiv preprint arXiv:2110.01052_ , 2021. 

13 

- [20] S. Park, O. Bastani, N. Matni, and I. Lee, “PAC confidence sets for deep neural networks via calibrated prediction,” in _International Conference on Learning Representations (ICLR)_ , 2020. 

- [21] A. Fisch, T. Schuster, T. Jaakkola, and R. Barzilay, “Conformal prediction sets with limited false positives,” _arXiv preprint arXiv:2202.07650_ , 2022. 

- [22] T. Schuster, A. Fisch, T. Jaakkola, and R. Barzilay, “Consistent accelerated inference via confident adaptive transformers,” in _Proceedings of the 2021 Conference on Empirical Methods in Natural Language Processing_ , Association for Computational Linguistics, 2021. 

- [23] T. Schuster, A. Fisch, J. Gupta, M. Dehghani, D. Bahri, V. Q. Tran, Y. Tay, and D. Metzler, “Confident adaptive language modeling,” _arXiv preprint arXiv:2207.07061_ , 2022. 

- [24] S. Sankaranarayanan, A. N. Angelopoulos, S. Bates, Y. Romano, and P. Isola, “Semantic uncertainty intervals for disentangled latent spaces,” _arXiv preprint arXiv:2207.10074_ , 2022. 

- [25] A. N. Angelopoulos, A. P. Kohli, S. Bates, M. Jordan, J. Malik, T. Alshaabi, S. Upadhyayula, and Y. Romano, “Image-to-image regression with distribution-free uncertainty quantification and applications in imaging,” in _International Conference on Machine Learning_ , PMLR, 2022, pp. 717–730. 

- [26] A. N. Angelopoulos, K. Krauth, S. Bates, Y. Wang, and M. I. Jordan, “Recommendation systems with distribution-free reliability guarantees,” _arXiv preprint arXiv:2207.01609_ , 2022. 

- [27] M. Anthony and J. Shawe-Taylor, “A result of vapnik with applications,” _Discrete Applied Mathematics_ , vol. 47, no. 3, pp. 207–217, 1993. 

- [28] J. Davidson and R. M. De Jong, “The functional central limit theorem and weak convergence to stochastic integrals ii: Fractionally integrated processes,” _Econometric Theory_ , vol. 16, no. 5, pp. 643– 666, 2000. 

- [29] D.-P. Fan, G.-P. Ji, T. Zhou, G. Chen, H. Fu, J. Shen, and L. Shao, “Pranet: Parallel reverse attention network for polyp segmentation,” in _International Conference on Medical Image Computing and Computer-Assisted Intervention_ , 2020, pp. 263–273. 

- [30] T.-Y. Lin, M. Maire, S. Belongie, J. Hays, P. Perona, D. Ramanan, P. Doll´ar, and C. L. Zitnick, “Microsoft COCO: Common objects in context,” in _European conference on computer vision_ , Springer, 2014, pp. 740–755. 

- [31] T. Ridnik, H. Lawen, A. Noy, and I. Friedman, “TResNet: High performance GPU-dedicated architecture,” _arXiv:2003.13630_ , 2020. 

- [32] J. Deng, W. Dong, R. Socher, L.-J. Li, K. Li, and L. Fei-Fei, “Imagenet: A large-scale hierarchical image database,” in _Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR)_ , 2009, pp. 248–255. 

- [33] K. He, X. Zhang, S. Ren, and J. Sun, “Deep residual learning for image recognition,” in _Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR)_ , 2016, pp. 770–778. 

- [34] P. Rajpurkar, J. Zhang, K. Lopyrev, and P. Liang, “SQuAD: 100,000+ questions for machine comprehension of text,” in _Proceedings of the 2016 Conference on Empirical Methods in Natural Language Processing_ , Nov. 2016, pp. 2383–2392. 

- [35] T. Kwiatkowski, J. Palomaki, O. Redfield, M. Collins, A. Parikh, C. Alberti, D. Epstein, I. Polosukhin, J. Devlin, K. Lee, K. Toutanova, L. Jones, M. Kelcey, M.-W. Chang, A. M. Dai, J. Uszkoreit, Q. Le, and S. Petrov, “Natural questions: A benchmark for question answering research,” _Transactions of the Association for Computational Linguistics_ , vol. 7, pp. 452–466, 2019. 

- [36] V. Karpukhin, B. Oguz, S. Min, P. Lewis, L. Wu, S. Edunov, D. Chen, and W.-t. Yih, “Dense passage retrieval for open-domain question answering,” in _Proceedings of the 2020 Conference on Empirical Methods in Natural Language Processing (EMNLP)_ , Online: Association for Computational Linguistics, Nov. 2020. 

- [37] L. Lei and E. J. Cand`es, “Conformal inference of counterfactuals and individual treatment effects,” 2020. 

- [38] E. Cand`es, L. Lei, and Z. Ren, “Conformalized survival analysis,” _Journal of the Royal Statistical Society Series B: Statistical Methodology_ , vol. 85, no. 1, pp. 24–45, 2023. 

14 

- [39] J. C. Snell, T. P. Zollo, Z. Deng, T. Pitassi, and R. Zemel, “Quantile risk control: A flexible framework for bounding the probability of high-loss predictions,” _arXiv preprint arXiv:2212.13629_ , 2022. 

- [40] J. DeHardt, “Generalizations of the Glivenko-Cantelli theorem,” _The Annals of Mathematical Statistics_ , vol. 42, no. 6, pp. 2050–2055, 1971. 

## **A Monotonizing non-monotone risks** 

We next show that the proposed algorithm leads to asymptotic risk control for non-monotone risk functions when applied to a monotonized version of the empirical risk. We set the _monotonized empirical risk_ to be 

then define 

**==> picture [118 x 58] intentionally omitted <==**

**Theorem A.1.** _Let the Li_ ( _λ_ ) _be right-continuous, i.i.d., bounded (both above and below) functions satisfying_ (5) _. Then,_ 

**==> picture [102 x 19] intentionally omitted <==**

Theorem A.1 implies that an analogous procedure to 4 also controls the risk asymptotically. In particular, taking 

**==> picture [152 x 25] intentionally omitted <==**

also results in asymptotic risk control (to see this, plug _λ_[˜] _[↑]_ into Theorem A.1 and see that the risk level _B_ is bounded above by _α − n_ +1[).][Note][that][in][the][case][of][a][monotone][loss][function,] _[λ]_[˜] _[↑]_[=] _[λ]_[ˆ][.][However,][the] counterexample in Proposition 1 does not apply to _λ_[˜] _[↑]_ , and it is currently unknown whether this procedure does or does not provide finite-sample risk control. 

## **B Proofs** 

The proof of Theorem 2 uses the following lemma on the approximate continuity of the empirical risk. 

**Lemma 1** (Jump Lemma) **.** _In the setting of Theorem 2, any jumps in the empirical risk are bounded, i.e.,_ 

**==> picture [88 x 23] intentionally omitted <==**

_Proof of Jump Lemma, Lemma 1._ By boundedness, the maximum contribution of any single point to the jump is _[B] n_[,][so] 

**==> picture [326 x 22] intentionally omitted <==**

Call _Di_ = _{λ_ : _J_ ( _Li, λ_ ) _>_ 0 _}_ the sets of discontinuities in _Li_ . Since _Li_ is bounded monotone, _Di_ has countably many points. The union bound then implies that 

**==> picture [202 x 29] intentionally omitted <==**

15 

Rewriting each term of the right-hand side using tower property and law of total probability gives 

**==> picture [300 x 53] intentionally omitted <==**

Where the second inequality is because the union of the events _λ ∈Dj_ is the entire sample space, but they are not disjoint, and the third equality is due to the independence between _Di_ and _Dj_ . Rewriting in terms of the jump function and applying the assumption P ( _J_ ( _Li, λ_ ) _>_ 0) = 0, 

**==> picture [234 x 37] intentionally omitted <==**

Chaining the above inequalities yields P � _∃λ_ : _J_ ( _R_[�] _n, λ_ ) _>[B] n_ � _≤_ 0, so P � _∃λ_ : _J_ ( _R_[�] _n, λ_ ) _>[B] n_ � = 0. 

_Proof of Theorem 2._ If _Li_ ( _λ_ max) _≥ α −_ 2 _B/_ ( _n_ +1), then E[ _Ln_ +1( _λ_[ˆ] )] _≥ α −_ 2 _B/_ ( _n_ +1). Throughout the rest of the proof, we assume that _Li_ ( _λ_ max) _< α −_ 2 _B/_ ( _n_ + 1). Define the quantity 

**==> picture [166 x 25] intentionally omitted <==**

Since� _Li_ ( _λ_ max) _< α −_ 2ˆ _B/_ ( _n_ ˆ + 1) _< α − B/_ ( _n_ + 1), _λ_[ˆ] _[′′]_ exists almost surely. Deterministically, _n_ +1 _n[R]_[�] _[n]_[(] _[λ]_[)] _[ ≤] Rn_ +1( _λ_ ), which yields _λ ≤ λ[′′]_ . Again since _Li_ ( _λ_ ) is non-increasing in _λ_ , 

**==> picture [130 x 19] intentionally omitted <==**

By exchangeability and the fact that _λ_[ˆ] _[′′]_ is a symmetric function of _L_ 1 _, . . . , Ln_ +1, 

**==> picture [136 x 19] intentionally omitted <==**

For the remainder of the proof we focus on lower-bounding _R_[�] _n_ +1� _λ_ ˆ _′′_ �. We begin with the following identity: 

**==> picture [228 x 22] intentionally omitted <==**

Rearranging the identity, 

**==> picture [228 x 22] intentionally omitted <==**

Using the Jump Lemma to bound � _R_ � _n_ +1� _λ_ ˆ _′′_ � + _nB_ +1 _[−][α]_ � below by _− n[B]_ +1[gives] 

**==> picture [104 x 22] intentionally omitted <==**

Finally, chaining together the above inequalities, 

**==> picture [186 x 25] intentionally omitted <==**

16 

_Proof of Proposition 1._ Without loss of generality, we assume _B_ = 1. Assume _λ_[ˆ] takes values in [0 _,_ 1] and _α ∈_ (1 _/_ ( _n_ + 1) _,_ 1). Let _p ∈_ (0 _,_ 1), _N_ be any positive integer, and _Li_ ( _λ_ ) be i.i.d. right-continuous piecewise constant (random) functions with 

**==> picture [298 x 14] intentionally omitted <==**

By definition, _λ_[ˆ] is independent of _Ln_ +1. Thus, for any _j_ = 0 _,_ 1 _, . . . , N −_ 1, 

Then, 

Note that 

**==> picture [258 x 99] intentionally omitted <==**

Since _α >_ 1 _/_ ( _n_ + 1), 

**==> picture [376 x 92] intentionally omitted <==**

As a result, 

**==> picture [278 x 31] intentionally omitted <==**

Now let _N_ be sufficiently large such that 

Then 

**==> picture [224 x 67] intentionally omitted <==**

For any _α >_ 0, we can take _p_ close enough to 1 to render the claim false. 

_Proof of Theorem A.1._ Define the _monotonized population risk_ as 

**==> picture [108 x 22] intentionally omitted <==**

Note that the independence of _Ln_ +1 and _λ_[ˆ] _[↑] n_[implies][that][for][all] _[n]_[,] 

**==> picture [124 x 19] intentionally omitted <==**

Since _R[↑]_ is bounded, monotone, and one-dimensional, a generalization of the Glivenko-Cantelli Theorem given in Theorem 1 of [40] gives that uniformly over _λ_ , 

**==> picture [132 x 20] intentionally omitted <==**

17 

As a result, 

**==> picture [136 x 20] intentionally omitted <==**

which implies that 

**==> picture [128 x 17] intentionally omitted <==**

By definition, _R_[�] _[↑]_ ( _λ_[ˆ] _[↑]_ ) _≤ α_ almost surely and thus this directly implies 

**==> picture [114 x 18] intentionally omitted <==**

Finally, since for all _n_ , _R[↑]_[�] _λ_[ˆ] _[↑] n_ � _≤ B_ , by Fatou’s lemma, 

**==> picture [294 x 21] intentionally omitted <==**

_Proposition 2._ Let 

**==> picture [172 x 31] intentionally omitted <==**

Since inf _λ Li_ ( _λ_ ) _≤ α_ , _λ_[ˆ] _[′]_ exists almost surely. Using the same argument as in the proof of Theorem 1, we can show that _λ_[ˆ] _[′] ≤ λ_[ˆ] ( _Xn_ +1). Since _Ln_ +1( _λ_ ) is non-increasing in _λ_ , 

**==> picture [148 x 13] intentionally omitted <==**

Let _E_ be the multiset of loss functions _{_ ( _X_ 1 _, Y_ 1) _, . . . ,_ ( _Xn_ +1 _, Yn_ +1) _}_ . Then _λ_[ˆ] _[′]_ is a function of _E_ , or, equivalently, _λ_[ˆ] _[′]_ is a constant conditional on _E_ . Lemma 3 of [9] implies that 

**==> picture [355 x 30] intentionally omitted <==**

where _δz_ denotes the Dirac measure at _z_ . Together with the right-continuity of _Li_ , the above result implies 

**==> picture [192 x 29] intentionally omitted <==**

The proof is then completed by the law of total expectation. 

_i.i.d. Proposition 3._ Define the vector _Z[′]_ = ( _Z_ 1 _[′][, . . . , Z] n[′][, Z][n]_[+1][),][where] _[Z] i[′] ∼L_ ( _Zn_ +1) for all _i ∈_ [ _n_ ]. Let 

By sublinearity, 

**==> picture [277 x 61] intentionally omitted <==**

It is a standard fact that (17) implies 

**==> picture [130 x 19] intentionally omitted <==**

where _F_ 1 = _{f_ : _Z �→_ [0 _,_ 1] _}_ . Let _ℓ_ : _Z ×_ Λ _→_ [0 _, B_ ] be a bounded loss function. Furthermore, let _g_ ( _z_ ) = _ℓ_ ( _zn_ +1; _λ_[ˆ] ( _z_ 1 _, . . . , zn_ )). Since _g_ ( _Z_ ) _∈_ [0 _, B_ ], 

**==> picture [114 x 12] intentionally omitted <==**

18 

Furthermore, since _Z_ 1 _[′][, . . . , Z] n[′]_ +1[are][exchangeable,][we][can][apply][Theorems][1][and][2][to][E][[] _[g]_[(] _[Z][′]_[)],][recovering] 

**==> picture [116 x 22] intentionally omitted <==**

A final step of triangle inequality implies the result: 

**==> picture [162 x 22] intentionally omitted <==**

_Proposition 4._ It is left to prove that _L_[˜] _i_ ( _λ_ ) satisfies the conditions of Theorem 1. It is clear that _L_[˜] _i_ ( _λ_ ) _≤_ 1 and _L_[˜] _i_ ( _λ_ ) is non-increasing in _λ_ when _Li_ ( _λ_ ) is. Since _Li_ ( _λ_ ) is non-increasing and right-continuous, for any sequence _λm ↓ λ_ , 

_Li_ ( _λm_ ) _↑ Li_ ( _λ_ ) = _⇒_ 1 _{Li_ ( _λm_ ) _> α} →_ 1 _{Li_ ( _λ_ ) _> α} ._ 

Thus, _L_[˜] _i_ ( _λ_ ) is right-continuous. Finally, _Li_ ( _λ_ max) _≤ α_ implies _L_[˜] _i_ ( _λ_ max) = 0 _≤_ 1 _− β_ . 

_Proposition 5._ Examining (13), for each _γ ∈_ Γ, we have 

**==> picture [152 x 19] intentionally omitted <==**

_L_ ( _λ_[ˆ] _,γ_ ) Thus, dividing both sides by _α_ ( _γ_ ) and taking the supremum, we get that sup _γ∈_ Γ E � _α_ ( _γ_ ) � _≤_ 1, and the worst-case risk is controlled. 

_PropositionL_ ˜ _i_ ( _λ_ ) is bounded and _6._ Becausemonotone. _Li_ ( _λ, γ_ ) isFurthermore,bounded andthe pointwise supremum of right-continuous functions is alsomonotone in _λ_ for all choices of _γ_ , it is also true that right-continuous. Therefore, the _L_[˜] _i_ satisfy the assumptions of Theorem 1. 

_Proposition 7._ Let 

**==> picture [234 x 37] intentionally omitted <==**

Since _LS_ ( _λ_ max) _≤ α_ , _λ_[ˆ] _[′] k_[exists][almost][surely.][Since] _[L][S]_[(] _[λ]_[)] _[ ≤][B]_[,][we][have] 

**==> picture [307 x 135] intentionally omitted <==**

Since _LS_ ( _λ_ ) is non-increasing in _λ_ , we conclude that _λ_[ˆ] _[′] k[≤][λ]_[ˆ] _[k]_[if][the][right-hand][side][of][(16)][is][not][empty;] otherwise, by definition, _λ_[ˆ] _[′] k[≤][λ]_[max][=] _[λ]_[ˆ] _[k]_[.][Thus,] _[λ]_[ˆ] _[′] k[≤][λ]_[ˆ] _[k]_[almost][surely.][Let] _[E]_[be][the][multiset][of][loss] functions _{LS_ : _S ⊂{_ 1 _, . . . , n_ + _k}, |S|_ = _k}_ . Using the same argument in the end of the proof of Theorem 1 and the right-continuity of _LS_ , we can show that 

**==> picture [288 x 29] intentionally omitted <==**

The proof is then completed by the law of iterated expectation. 

19 

