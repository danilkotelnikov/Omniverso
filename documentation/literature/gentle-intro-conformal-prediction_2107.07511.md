# A Gentle Introduction to Conformal Prediction and Distribution-Free Uncertainty Quantification 

Anastasios N. Angelopoulos and Stephen Bates 

December 8, 2022 

## **Abstract** 

Black-box machine learning models are now routinely used in high-risk settings, like medical diagnostics, which demand uncertainty quantification to avoid consequential model failures. Conformal prediction (a.k.a. conformal inference) is a user-friendly paradigm for creating statistically rigorous uncertainty sets/intervals for the predictions of such models. Critically, the sets are valid in a _distribution-free_ sense: they possess explicit, non-asymptotic guarantees even without distributional assumptions or model assumptions. One can use conformal prediction with any pre-trained model, such as a neural network, to produce sets that are guaranteed to contain the ground truth with a user-specified probability, such as 90%. It is easy-to-understand, easy-to-use, and general, applying naturally to problems arising in the fields of computer vision, natural language processing, deep reinforcement learning, and so on. 

This hands-on introduction is aimed to provide the reader a working understanding of conformal prediction and related distribution-free uncertainty quantification techniques with one self-contained document. We lead the reader through practical theory for and examples of conformal prediction and describe its extensions to complex machine learning tasks involving structured outputs, distribution shift, time-series, outliers, models that abstain, and more. Throughout, there are many explanatory illustrations, examples, and code samples in Python. With each code sample comes a Jupyter notebook implementing the method on a real-data example; the notebooks can be accessed and easily run by clicking on the following icons: . 

1 

## **Contents** 

|**1**|**Conformal Prediction**|**Conformal Prediction**|**4**|
|---|---|---|---|
||1.1|Instructions for Conformal Prediction<br>. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .|5|
|**2**|**Examples of Conformal Procedures**||**6**|
||2.1|Classifcation with Adaptive Prediction Sets . . . . . . . . . . . . . . . . . . . . . . . . . . . .|6|
||2.2|Conformalized Quantile Regression . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .|8|
||2.3|Conformalizing Scalar Uncertainty Estimates . . . . . . . . . . . . . . . . . . . . . . . . . . .|9|
|||2.3.1<br>The Estimated Standard Deviation . . . . . . . . . . . . . . . . . . . . . . . . . . . . .|9|
|||2.3.2<br>Other 1-D Uncertainty Estimates . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .|9|
||2.4|Conformalizing Bayes<br>. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .|10|
|**3**|**Evaluating Conformal Prediction**||**11**|
||3.1|Evaluating Adaptivity . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .|12|
||3.2|The Efect of the Size of the Calibration Set . . . . . . . . . . . . . . . . . . . . . . . . . . . .|14|
||3.3|Checking for Correct Coverage<br>. . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .|15|
|**4**|**Extensions of Conformal Prediction**||**16**|
||4.1|Group-Balanced Conformal Prediction . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .|16|
||4.2|Class-Conditional Conformal Prediction . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .|17|
||4.3|Conformal Risk Control . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .|18|
||4.4|Outlier Detection . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .|19|
||4.5|Conformal Prediction Under Covariate Shift . . . . . . . . . . . . . . . . . . . . . . . . . . . .|20|
||4.6|Conformal Prediction Under Distribution Drift . . . . . . . . . . . . . . . . . . . . . . . . . .|21|
|**5**|**Worked Examples**||**23**|
||5.1|Multilabel Classifcation . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .|23|
||5.2|Tumor Segmentation . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .|23|
||5.3|Weather Prediction with Time-Series Distribution Shift<br>. . . . . . . . . . . . . . . . . . . . .|24|
||5.4|Toxic Online Comment Identifcation via Outlier Detection<br>. . . . . . . . . . . . . . . . . . .|25|
||5.5|Selective Classifcation . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .|25|
|**6**|**Full **|**conformal prediction**|**27**|
||6.1|Full Conformal Prediction . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .|27|
||6.2|Cross-Conformal Prediction, CV+, and Jackknife+ . . . . . . . . . . . . . . . . . . . . . . . .|28|
|**7**|**Historical Notes on Conformal Prediction**||**28**|
|**A **|**Distribution-Free Control of General Risks**||**39**|
||A.1|Instructions for Learn then Test . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . .|40|



2 

||A.1.1<br>Crash Course on Generating p-values<br>. . . . . . . . . . . . . . . . . . . . . . . . . . .|43|
|---|---|---|
||A.1.2<br>Crash Course on Familywise-Error Rate Algorithms<br>. . . . . . . . . . . . . . . . . . .|44|
|**B **|**Examples of Distribution-Free Risk Control**|**45**|
||B.1<br>Multi-label Classifcation with FDR Control . . . . . . . . . . . . . . . . . . . . . . . . . . . .|46|
||B.2<br>Simultaneous Guarantees on OOD Detection and Coverage<br>. . . . . . . . . . . . . . . . . . .|46|
|**C **|**Concentration Properties of the Empirical Coverage**|**49**|
|**D **|**Theorem and Proof: Coverage Property of Conformal Prediction**|**50**|



3 

**==> picture [75 x 75] intentionally omitted <==**

**==> picture [76 x 75] intentionally omitted <==**

**==> picture [76 x 75] intentionally omitted <==**

_**Figure 1: Prediction set examples on Imagenet.** We show three progressively more difficult examples of the class_ _`fox squirrel` and the prediction sets (i.e., C_ ( _X_ test) _) generated by conformal prediction._ 

## **1 Conformal Prediction** 

Conformal prediction [1–3] (a.k.a. conformal inference) is a straightforward way to generate prediction sets for any model. We will introduce it with a short, pragmatic image classification example, and follow up in later paragraphs with a general explanation. The high-level outline of conformal prediction is as follows. First, we begin with a fitted predicted model (such as a neural network classifier) which we will call _f_[ˆ] . Then, we will create prediction sets (a set of possible labels) for this classifier using a small amount of additional _calibration data_ —we will sometimes call this the _calibration step_ . 

Formally, suppose we have images as input and they each contain one of _K_ classes. We begin with a classifier that outputs estimated probabilities (softmax scores) for each class: _f_[ˆ] ( _x_ ) _∈_ [0 _,_ 1] _[K]_ . Then, we reserve a moderate number (e.g., 500) of fresh i.i.d. pairs of images and classes unseen during training, ( _X_ 1 _, Y_ 1) _, . . . ,_ ( _Xn, Yn_ ), for use as calibration data. Using _f_[ˆ] and the calibration data, we seek to construct a _prediction set_ of possible labels _C_ ( _X_ test) _⊂{_ 1 _, . . . , K}_ that is valid in the following sense: 

**==> picture [333 x 22] intentionally omitted <==**

where ( _X_ test _, Y_ test) is a fresh test point from the same distribution, and _α ∈_ [0 _,_ 1] is a user-chosen error rate. In words, the probability that the prediction set contains the correct label is almost exactly 1 _− α_ ; we call this property _marginal coverage_ , since the probability is marginal (averaged) over the randomness in the calibration and test points. See Figure 1 for examples of prediction sets on the Imagenet dataset. 

To construct _C_ from _f_[ˆ] and the calibration data, we will perform a simple calibration step that requires only a few lines of code; see the right panel of Figure 2. We now describe the calibration step in more detail, introducing some terms that will be helpful later on. First, we set the _conformal score si_ = 1 _− f_[ˆ] ( _Xi_ ) _Yi_ to be one minus the softmax output of the true class. The score is high when the softmax output of the true class ˆ is low, i.e., when the model is badly wrong. Next comes the critical step: define _q_ to be the _⌈_ ( _n_ +1)(1 _−α_ ) _⌉/n_ empirical quantile of _s_ 1 _, ..., sn_ , where _⌈·⌉_ is the ceiling function (ˆ _q_ is essentially the 1 _− α_ quantile, but with a small correction). Finally, for a new test data point (where _X_ test is known but _Y_ test is not), create a prediction set _C_ ( _X_ test) = _{y_ : _f_[ˆ] ( _X_ test) _y ≥_ 1 _− q_ ˆ _}_ that includes all classes with a high enough softmax output (see Figure 2). Remarkably, this algorithm gives prediction sets that are guaranteed to satisfy (1), no matter what (possibly incorrect) model is used or what the (unknown) distribution of the data is. 

**==> picture [472 x 85] intentionally omitted <==**

**----- Start of picture text -----**<br>
(1) compute scores (2) get quantile (3) construct # 1: get conformal scores. n = calib_Y.shape[0]<br>on holdout data prediction set cal_smx = model(calib_X).softmax(dim=1).numpy()<br>cal_scores = 1-cal_smx[np.arange(n),cal_labels]<br># 2: get adjusted quantile<br>q_level = np.ceil((n+1)*(1-alpha))/n<br>qhat = np.quantile(cal_scores, q_level, method='higher')<br>val_smx = model(val_X).softmax(dim=1).numpy()<br>class scores,        class prediction_sets = val_smx >= (1-qhat) # 3: form prediction sets<br>true class #<br>softmax output softmax output<br>**----- End of picture text -----**<br>


_**Figure 2: Illustration of conformal prediction** with matching Python code._ 

4 

## **Remarks** 

Let us think about the interpretation of _C_ . The function _C_ is _set-valued_ —it takes in an image, and it outputs a set of classes as in Figure 1. The model’s softmax outputs help to generate the set. This method constructs a different output set _adaptively to each particular input_ . The sets become larger when the model is uncertain or the image is intrinsically hard. This is a property we want, because the size of the set gives you an indicator of the model’s certainty. Furthermore, _C_ ( _X_ test) can be interpreted as a set of plausible classes that the image _X_ test could be assigned to. Finally, _C_ is _valid_ , meaning it satisfies (1).[1] These properties of _C_ translate naturally to other machine learning problems, like regression, as we will see. 

With an eye towards generalization, let us review in detail what happened in our classification problem. To begin, we were handed a model that had an inbuilt, but heuristic, notion of uncertainty: softmax outputs. The softmax outputs attempted to measure the conditional probability of each class; in other words, the _j_ th entry of the softmax vector estimated P( _Y_ = _j | X_ = _x_ ), the probability of class _j_ conditionally on an input image _x_ . However, we had no guarantee that the softmax outputs were any good; they may have been arbitrarily overfit or otherwise untrustworthy. Therefore, instead of taking the softmax outputs at face value, we used the holdout set to adjust for their deficiencies. 

The holdout set contained _n ≈_ 500 fresh data points that the model never saw during training, which allowed us to get an honest appraisal of its performance. The adjustment involved computing conformal scores, which grow when the model is uncertain, but are not valid prediction intervals on their own. In our case, the conformal score was one minus the softmax output of the true class, but in general, the score can ˆ be any function of _x_ and _y_ . We then took _q_ to be roughly the 1 _− α_ quantile of the scores. In this case, the quantile had a simple interpretation—when setting _α_ = 0 _._ 1, at least 90% of ground truth softmax outputs are guaranteed to be above the level 1 _− q_ ˆ (we prove this rigorously in Appendix D). Taking advantage of this fact, at test-time, we got the softmax outputs of a new image _X_ test and collected all classes with outputs above 1 _− q_ ˆ into a prediction set _C_ ( _X_ test). Since the softmax output of the new true class _Y_ test is guaranteed to be above 1 _− q_ ˆ with probability at least 90%, we finally got the guarantee in Eq. (1). 

## **1.1 Instructions for Conformal Prediction** 

As we said during the summary, conformal prediction is not specific to softmax outputs or classification problems. In fact, conformal prediction can be seen as a method for taking **any heuristic notion of uncertainty** from **any model** and converting it to a rigorous one (see the diagram below). Conformal prediction does not care if the underlying prediction problem is discrete/continuous or classification/regression. 

**==> picture [142 x 29] intentionally omitted <==**

We next outline conformal prediction for a general input _x_ and output _y_ (not necessarily discrete). 

1. Identify a heuristic notion of uncertainty using the pre-trained model. 

2. Define the score function _s_ ( _x, y_ ) _∈_ R. (Larger scores encode worse agreement between _x_ and _y_ .) 

- ˆ 

- 3. Compute _q_ as the _[⌈]_[(] _[n]_[+][1][)(] _n_[1] _[−][α]_[)] _[⌉]_ quantile of the calibration scores _s_ 1 = _s_ ( _X_ 1 _, Y_ 1) _, ..., sn_ = _s_ ( _Xn, Yn_ ). 

4. Use this quantile to form the prediction sets for new examples: 

**==> picture [292 x 11] intentionally omitted <==**

As before, these sets satisfy the validity property in (1), for any (possibly uninformative) score function and (possibly unknown) distribution of the data. We formally state the coverage guarantee next. 

> 1Due to the discreteness of _Y_ , a small modification involving tie-breaking is needed to additionally satisfy the upper bound (see [4] for details; this randomization is usually ignored in practice). We will henceforth ignore such tie-breaking. 

5 

**Theorem 1** (Conformal coverage guarantee; Vovk, Gammerman, and Saunders [5]) **.** _Suppose_ ( _Xi, Yi_ ) _i_ =1 _,...,n and_ ( _X_ test _, Y_ test) _are i.i.d. and define q_ ˆ _as in step 3 above and C_ ( _X_ test) _as in step 4 above. Then the following holds:_ 

**==> picture [126 x 19] intentionally omitted <==**

See Appendix D for a proof and a statement that includes the upper bound in (1). We note that the above is only a special case of conformal prediction, called _split conformal prediction_ . This is the most widely-used version of conformal prediction, and it will be our primary focus. To complete the picture, we describe conformal prediction in full generality later in Section 6 and give an overview of the literature in Section 7. 

## **Choice of score function** 

Upon first glance, this seems too good to be true, and a skeptical reader might ask the following question: 

_How is it possible to construct a statistically valid prediction set even if the heuristic notion of uncertainty of the underlying model is arbitrarily bad?_ 

Let’s give some intuition to supplement the mathematical understanding from the proof in Appendix D. Roughly, if the scores _si_ correctly rank the inputs from lowest to highest magnitude of model error, then the resulting sets will be smaller for easy inputs and bigger for hard ones. If the scores are bad, in the sense that they do not approximate this ranking, then the sets will be useless. For example, if the scores are random noise, then the sets will contain a random sample of the label space, where that random sample is large enough to provide valid marginal coverage. This illustrates an important underlying fact about conformal prediction: although the guarantee always holds, **the usefulness of the prediction sets is primarily determined by the score function** . This should be no surprise—the score function incorporates almost all the information we know about our problem and data, including the underlying model itself. For example, the main difference between applying conformal prediction on classification problems versus regression problems is the choice of score. There are also many possible score functions for a single underlying model, which have different properties. Therefore, constructing the right score function is an important engineering choice. We will next show a few examples of good score functions. 

## **2 Examples of Conformal Procedures** 

In this section we give examples of conformal prediction applied in many settings, with the goal of providing the reader a bank of techniques to practically deploy. Note that we will focus only on one-dimensional _Y_ in this section, and smaller conformal scores will correspond to more model confidence (such scores are called _nonconformity_ scores). Richer settings, such as high-dimensional _Y_ , complicated (or multiple) notions of error, or where different mistakes cost different amounts, often require the language of _risk control_ , outlined in Section A. 

## **2.1 Classification with Adaptive Prediction Sets** 

Let’s begin our sequence of examples with an improvement to the classification example in Section 1. The previous method produces prediction sets with the smallest average size [6], but it tends to undercover hard subgroups and overcover easy ones. Here we develop a different method called _adaptive prediction sets_ (APS) that avoids this problem. We will follow [7] and [4]. 

As motivation for this new procedure, note that if the softmax outputs _f_[ˆ] ( _X_ test) were a perfect model of _Y_ test _|X_ test, we would greedily include the top-scoring classes until their total mass just exceeded 1 _− α_ . 

6 

```
#Getscores.calib_X.shape[0]==calib_Y.shape[0]==n
cal_pi=cal_smx.argsort(1)[:,::-1];cal_srt=np.take_along_axis(cal_smx,cal_pi,axis=1).cumsum(axis=1)
cal_scores=np.take_along_axis(cal_srt,cal_pi.argsort(axis=1),axis=1)[range(n),cal_labels]
#Getthescorequantile
qhat=np.quantile(cal_scores,np.ceil((n+1)*(1-alpha))/n,interpolation='higher')
#Deploy(output=listoflengthn,eachelementistensorofclasses)
val_pi=val_smx.argsort(1)[:,::-1];val_srt=np.take_along_axis(val_smx,val_pi,axis=1).cumsum(axis=1)
prediction_sets=np.take_along_axis(val_srt<=qhat,val_pi.argsort(axis=1),axis=1)
```

## _**Figure 3: Python code for adaptive prediction sets.**_ 

Formally, we can describe this oracle algorithm as 

**==> picture [310 x 37] intentionally omitted <==**

and _π_ ( _x_ ) is the permutation of _{_ 1 _, ..., K}_ that sorts _f_[ˆ] ( _X_ test) from most likely to least likely. In practice, however, this procedure fails to provide coverage, since _f_[ˆ] ( _X_ test) is not perfect; it only provides us a heuristic notion of uncertainty. Therefore, we will use conformal prediction to turn this into a rigorous notion of uncertainty. 

To proceed, we define a score function inspired by the oracle algorithm: 

**==> picture [178 x 31] intentionally omitted <==**

In other words, we greedily include classes in our set until we reach the true label, then we stop. Unlike the score from Section 1, this one utilizes the softmax outputs of all classes, not just the true class. 

The next step, as in all conformal procedures, is to set _q_ ˆ = Quantile( _s_ 1 _, ..., sn_ ; _⌈_ ( _n_ +1)( _n_ 1 _−α_ ) _⌉_ ). Having done so, we will form the prediction set _{y_ : _s_ ( _x, y_ ) _≤ q_ ˆ _}_ , modified slightly to avoid zero-size sets: 

**==> picture [389 x 37] intentionally omitted <==**

Figure 3 shows Python code to implement this method. As usual, these uncertainty sets (with tie-breaking) satisfy (1). See [4] for details and significant practical improvements, which we implemented here: . 

**==> picture [282 x 116] intentionally omitted <==**

_**Figure 4: A visualization of the adaptive prediction sets algorithm** in Eq._ (3) _. Classes are included from most to least likely until their cumulative softmax output exceeds the quantile._ 

7 

```
#Getscores
```

```
cal_scores=np.maximum(cal_labels-model_upper(cal_X),model_lower(cal_X)-cal_labels)
#Getthescorequantile
qhat=np.quantile(cal_scores,np.ceil((n+1)*(1-alpha))/n,interpolation='higher')
#Deploy(output=lowerandupperadjustedquantiles)
prediction_sets=[val_lower-qhat,val_upper+qhat]
```

_**Figure 5: Python code for conformalized quantile regression.**_ 

## **2.2 Conformalized Quantile Regression** 

We will next show how to incorporate uncertainty into regression problems with a continuous output, following the algorithm in [8]. We use quantile regression [9] as our base model. As a reminder, the quantile regression algorithm attempts to learn the _γ_ quantile of _Y_ test _|X_ test = _x_ for each possible value of _x_ . We will withcall the true quantile5% probability _t_ and _γ_ ( _x_ above) and the fitted model _t_ 0 _._ 95( _x_ ) with 5% _t_[ˆ] _γ_ probability,( _x_ ). Since by definitionwe would expect _Y_ test _|_ the _X_ testinterval= _x_ lands below� _t_ ˆ0 _._ 05( _x_ ) _,_ ˆ _t t_ 0 _._ 095 _._ 05( _x_ ( _x_ )�) to have approximately 90% coverage. However, because the fitted quantiles may be inaccurate, we will conformalize them. Python pseudocode for conformalized quantile regression is in Figure 5. 

After training an algorithm to output two such quantiles (this can be done with a standard loss function, see below), _tα/_ 2 and _t_ 1 _−α/_ 2, we can define the score to be the difference between _y_ and its nearest quantile, 

**==> picture [190 x 14] intentionally omitted <==**

ˆ _⌈_ ( _n_ +1)(1 _−α_ ) _⌉_ After computing the scores on our calibration set and setting _q_ = Quantile( _s_ 1 _, ..., sn_ ; _n_ ), we can form valid prediction intervals by taking 

**==> picture [313 x 13] intentionally omitted <==**

Intuitively, the set _C_ ( _x_ ) just grows or shrinks the distance between the quantiles by _q_ ˆ to achieve coverage. 

**==> picture [61 x 42] intentionally omitted <==**

_**Figure 6: A visualization of the conformalized quantile regrssion algorithm** in Eq._ (4) _. We adjust the quantiles by the constant q_ ˆ _, picked during the calibration step._ 

As before, _C_ satisfies the coverage property in Eq. (1). However, unlike our previous example in Section 1, _C_ is no longer a set of classes, but instead a _continuous interval_ in R. Quantile regression is not the only way to get such continuous-valued intervals. However, it is often the best way, especially if _α_ is known in advance. The reason is that the intervals generated via quantile regression even without conformal prediction, i.e. [ _t_[ˆ] _α/_ 2( _x_ ) _, t_[ˆ] 1 _−α/_ 2( _x_ )], have good coverage to begin with. Furthermore, they have asymptotically valid conditional coverage (a concept we will explain in Section 3). These properties propagate through the conformal procedure and lead to prediction sets with good performance. 

One attractive feature of quantile regression is that it can easily be added on top of any base model simply by changing the loss function to a _quantile loss_ (informally referred to as a _pinball loss_ ), 

**==> picture [266 x 13] intentionally omitted <==**

8 

The reader can think of quantile regression as a generalization of L1-norm regression: when _γ_ = 0 _._ 5, the loss function reduces to _L_ 0 _._ 5 = _|t_[ˆ] _γ_ ( _x_ ) _− y|/_ 2, which encourages _t_[ˆ] 0 _._ 5( _x_ ) to converge to the conditional median. Changing _γ_ just modifies the L1 norm as in the illustration above to target other quantiles. In practice, one can just use a quantile loss instead of MSE at the end of any algorithm, like a neural network, in order to regress to a quantile. 

## **2.3 Conformalizing Scalar Uncertainty Estimates** 

## **2.3.1 The Estimated Standard Deviation** 

As an alternative to quantile regression, our next example is a different way of constructing prediction sets for continuous _y_ with a less rich but more common notion of heuristic uncertainty: an estimate of the standard ˆ deviation _σ_ ( _x_ ). For example, one can produce uncertainty scalars by assuming _Y_ test _| X_ test = _x_ follows some parametric distribution—like a Gaussian distribution—and training a model to output the mean and variance of that distribution. To be precise, in this setting we choose to model _Y_ test _| X_ test = _x ∼N_ ( _µ_ ( _x_ ) _, σ_ ( _x_ )), and we have models _f_[ˆ] ( _x_ ) and ˆ _σ_ ( _x_ ) trained to maximize the likelihood of the data with respect to E [ _Y_ test _| X_ test=x] ˆ and ~~�~~ Var [ _Y_ test _| X_ test = _x_ ] respectively. Then, _f_[ˆ] ( _x_ ) gets used as the point prediction and _σ_ ( _x_ ) gets used as the uncertainty. This strategy is so common that it is commoditized: there are inbuilt PyTorch losses, such as `GaussianNLLLoss` , that enable training a neural network this way. However, we usually know _Y_ test _| X_ test isn’t Gaussian, so even if we had infinite data, _σ_ ˆ( _x_ ) would not necessarily be reliable. We can use conformal prediction to turn this heuristic uncertainty notion into rigorous prediction intervals of the form _f_[ˆ] ( _x_ ) _±q_ ˆ _σ_ ˆ( _x_ ). 

## **2.3.2 Other 1-D Uncertainty Estimates** 

More generally, we assume there is a function _u_ ( _x_ ) such that larger values encode more uncertainty. This single number can have many interpretations beyond the standard deviation. For example, one instance of an uncertainty scalar simply involves the user creating a model for the magnitude of the residual. In that setting, the user would first fit a model _f_[ˆ] that predicts _y_ from _x_ . Then, they would fit a second model ˆ ˆ ˆ _r_ (possibly the same neural network), that predicts _y − f_ ( _x_ ) . If _r_ were perfect, we would expect the set ��� ��� ˆ ˆ ˆ ˆ _f_ ( _x_ ) _− r_ ( _x_ ) _, f_ ( _x_ ) + ˆ _r_ ( _x_ ) to have perfect coverage. However, our learned model of the error _r_ is often poor � � in practice. 

There are many more such uncertainty scalars than we can discuss in this document in detail, including 

1. measuring the variance of _f_[ˆ] ( _x_ ) across an ensemble of models, 

2. measuring the variance of _f_[ˆ] ( _x_ ) when randomly dropping out a fraction of nodes in a neural net, 

3. measuring the variance of _f_[ˆ] ( _x_ ) to small, random input perturbations, 

4. measuring the variance of _f_[ˆ] ( _x_ ) over different noise samples input to a generative model, 

5. measuring the magnitude of change in _f_[ˆ] ( _x_ ) when applying an adversarial perturbation, etc. 

These cases will all be treated the same way. There will be some point prediction _f_[ˆ] ( _x_ ), and some uncertainty scalar _u_ ( _x_ ) that is large when the model is uncertain and small otherwise (in the residual setting, _u_ ( _x_ ) := _r_ ˆ( _x_ ), and in the Gaussian setting, _u_ ( _x_ ) := _σ_ ˆ( _x_ )). We will proceed with this notation for the sake of generality, but the reader should understand that _u_ can be replaced with any function. 

Now that we have our heuristic notion of uncertainty in hand, we can define a score function, 

**==> picture [90 x 32] intentionally omitted <==**

9 

```
#model(X)[:,0]=E(Y|X),andmodel(X)[:,1]=stddev(Y|X)
scores=abs(model(calib_X)[:,0]-calib_Y)/model(calib_X)[:,1]
#Getthescorequantile
qhat=torch.quantile(scores,np.ceil((n+1)*(1-alpha))/n)
#Deploy(representsetsastupleoflowerandupperendpoints)
muhat,stdhat=(model(test_X)[:,0],model(test_X)[:,1])
prediction_sets=(muhat-stdhat*qhat,muhat+stdhat*qhat)
```

## _**Figure 7: Python code for conformalized uncertainty scalars.**_ 

This score function has a natural interpretation: it is a multiplicative correction factor of the uncertainty scalar (i.e., _s_ ( _x, y_ ) _u_ ( _x_ ) = _y − f_ ˆ( _x_ ) ). As before, taking _q_ ˆ to be the _⌈_ (1 _−α_ )( _n n_ +1) _⌉_ quantile of the calibration ��� ��� scores guarantees us that for a new example, 

**==> picture [338 x 19] intentionally omitted <==**

Naturally, we can then form prediction sets using the rule 

**==> picture [316 x 19] intentionally omitted <==**

**==> picture [52 x 29] intentionally omitted <==**

_**Figure 8: A visualization of the uncertainty scalars algorithm** in Eq._ (5) _. We produce the set by_ ˆ ˆ _adding and subtracting qu_ ( _x_ ) _. The constant q is picked during the calibration step._ 

Let’s reflect a bit on the nature of these prediction sets. The prediction sets are valid, as we desired. Due to our construction, they are also symmetric about the prediction, _f_[ˆ] ( _x_ ), although symmetry could be relaxed with minor modifications. However, uncertainty scalars do not necessarily scale properly with _α_ . In other words, there is no reason to believe that a quantity like _σ_ ˆ would be directly related to quantiles of the label distribution. We tend to prefer quantile regression when possible, since it directly estimates this quantity and thus should be a better heuristic (and in practice it usually is; see [10] for some evaluations). Nonetheless, uncertainty scalars remain in use because they are easy to deploy and have been commoditized in popular machine learning libraries. See Figure 7 for a Python implementation of this method. 

## **2.4 Conformalizing Bayes** 

Our final example of conformal prediction will use a Bayesian model. Bayesian predictors, like Bayesian neural networks, are commonly studied in the field of uncertainty quantification, but rely on many unverifiable and/or incorrect assumptions to provide coverage. Nonetheless, we should incorporate any prior information we have into our prediction sets. We will now show how to create valid prediction sets that are also Bayes optimal among all prediction sets that achieve 1 _− α_ coverage. These prediction sets use the posterior predictive density as a conformal score. The Bayes optimality of this procedure was first proven in [11], and was previously studied in [12, 13]. Because our algorithm reduces to picking the labels with high posterior predictive density, the Python code will look exactly the same as in Figure 2. The only difference is interpretation, since the softmax now represents an approximation of a continuous distribution rather than a categorical one. 

10 

Let us first describe what a Bayesian would do, given a Bayesian model _f_[ˆ] ( _y | x_ ), which estimates the value of the posterior distribution of _Y_ test at label _y_ with input _X_ test = _x_ . If one believed all the necessary assumptions—mainly, a correctly specified model and asymptotically large _n_ —the following would be the optimal prediction set: 

**==> picture [320 x 32] intentionally omitted <==**

However, because we cannot make assumptions on the model and data, we can only consider _f_[ˆ] ( _y | x_ ) to be a heuristic notion of uncertainty. 

Following our now-familiar checklist, we can define a conformal score, 

**==> picture [86 x 13] intentionally omitted <==**

which is high when the model is uncertain and otherwise low. After computing _q_ ˆ over the calibration data, we can then construct prediction sets: 

**==> picture [297 x 19] intentionally omitted <==**

**==> picture [56 x 9] intentionally omitted <==**

_**Figure 9: A visualization of the conformalized Bayes algorithm** in Eq._ (6) _. The prediction set is a superlevel set of the posterior predictive density._ 

This set is valid because we chose the threshold _q_ ˆ via conformal prediction. Furthermore, when certain technical assumptions are satisfied, it has the best Bayes risk among all prediction sets with 1 _− α_ coverage. To be more precise, under the assumptions in [11], _C_ ( _X_ test) has the smallest average size of any conformal procedure with 1 _− α_ coverage, where the average is taken over the data _and_ the parameters. This result should not be a surprise to those familiar with decision theory, as the argument we are making feels similar to that of the Neyman-Pearson lemma. This concludes the final example. 

## **Discussion** 

As our examples have shown, conformal prediction is a simple and pragmatic technique with many use cases. It is also easy to implement and computationally trivial. Additionally, the above four examples serve as roadmaps to the user for designing score functions with various notions of optimality, including average size, adaptivity, and Bayes risk. Still more is yet to come—conformal prediction can be applied more broadly than it may first seem at this point. We will outline extensions of conformal prediction to other prediction tasks such as outlier detection, image segmentation, serial time-series prediction, and so on in Section 4. Before addressing these extensions, we will take a deep dive into diagnostics for conformal prediction in the standard setting, including the important topic of conditional coverage. 

## **3 Evaluating Conformal Prediction** 

We have spent the last two sections learning how to form valid prediction sets satisfying rigorous statistical guarantees. Now we will discuss how to evaluate them. Our evaluations will fall into one of two categories. 

11 

1. **Evaluating adaptivity.** It is extremely important to keep in mind that the conformal prediction procedure with the smallest average set size is not necessarily the best. A good conformal prediction procedure will give small sets on easy inputs and large sets on hard inputs in a way that faithfully reflects the model’s uncertainty. This _adaptivity_ is not implied by conformal prediction’s coverage guarantee, but it is non-negotiable in practical deployments of conformal prediction. We will formalize adaptivity, explore its consequences, and suggest practical algorithms for evaluating it. 

2. **Correctness checks.** Correctness checks help you test whether you’ve implemented conformal prediction correctly. We will empirically check that the coverage satisfies Theorem 1. Rigorously evaluating whether this property holds requires a careful accounting of the finite-sample variability present with real datasets. We develop explicit formulae for the size of the benign fluctuations—if one observes deviations from 1 _− α_ in coverage that are larger than these formulae dictate, then there is a problem with the implementation. 

Many of the evaluations we suggest are computationally intensive, and require running the entire conformal procedure on different splits of data at least 100 times. Na¨ıve implementations of these evaluations can be slow when the score takes a long time to compute. With some simple computational tricks and strategic caching, we can speed this process up by orders of magnitude. Therefore to aid the reader, we intersperse the mathematical descriptions with code to efficiently implement these computations. 

## **3.1 Evaluating Adaptivity** 

Although any conformal procedure yields prediction intervals that satisfy (1), there are many such procedures, and they differ in other important ways. In particular, a key design consideration for conformal prediction is _adaptivity_ : we want the procedure to return larger sets for harder inputs and smaller sets for easier inputs. While most reasonable conformal procedures will satisfy this to some extent, we now discuss precise metrics for adaptivity that allow the user to check a conformal procedure and to compare multiple alternative conformal procedures. 

**Set size.** The first step is to plot histograms of set sizes. This histogram helps us in two ways. Firstly, a large average set size indicates the conformal procedure is not very precise, indicating a possible problem with the score or underlying model. Secondly, the spread of the set sizes shows whether the prediction sets properly adapt to the difficulty of examples. A wider spread is generally desirable, since it means that the procedure is effectively distinguishing between easy and hard inputs. 

**==> picture [272 x 66] intentionally omitted <==**

**----- Start of picture text -----**<br>
set size set size<br># #<br>**----- End of picture text -----**<br>


It can be tempting to stop evaluations after plotting the coverage and set size, but certain important questions remain unanswered. A good spread of set sizes is generally better, but it does not necessarily indicate that the sets adapt properly to the difficulty of _X_ . Above seeing that the set sizes have dynamic range, we will need to verify that large sets occur for hard examples. We next formalize this notion and give metrics for evaluating it. 

**Conditional coverage.** Adaptivity is typically formalized by asking for the _conditional coverage_ [14] property: 

**==> picture [310 x 11] intentionally omitted <==**

12 

That is, for every value of the input _X_ test, we seek to return prediction sets with 1 _− α_ coverage. This is a stronger property than the _marginal coverage_ property in (1) that conformal prediction is guaranteed to achieve—indeed, in the most general case, conditional coverage is impossible to achieve [14]. In other words, conformal procedures are not guaranteed to satisfy (7), so we must check how close our procedure comes to approximating it. 

The difference between marginal and conditional coverage is subtle but of great practical importance, so we will spend some time think about the differences here. Imagine there are two groups of people, group A and group B, with frequencies 90% and 10%. The prediction sets always cover _Y_ among people in group A and never cover _Y_ when the person comes from group B. Then the prediction sets have 90% coverage, but not conditional coverage. Conditional coverage would imply that the prediction sets cover _Y_ at least 90% of the time in both groups. This is necessary, but not sufficient; conditional coverage is a very strong property that states the probability of the prediction set needs to be _≥_ 90% _for a particular person_ . In other words, for any subset of the population, the coverage should be _≥_ 90%. See Figure 10 for a visualization of the difference between conditional and marginal coverage. 

**==> picture [422 x 198] intentionally omitted <==**

**----- Start of picture text -----**<br>
no coverage marginal conditional<br>correctly covered example<br>incorrectly covered example<br>Group 1 Group 2 Group 1 Group 2 Group 1 Group 2<br>5% coverage 14% coverage 100% coverage 80% coverage 90% coverage 90% coverage<br>errors by group<br>regression<br>**----- End of picture text -----**<br>


_**Figure 10: Prediction sets with various notions of coverage:** no coverage, marginal coverage, or conditional coverage (at a level of 90%). In the marginal case, all the errors happen in the same groups and regions in X-space. Conditional coverage disallows this behavior, and errors are evenly distributed._ 

**Feature-stratified coverage metric.** As a first metric for conditional coverage, we will formalize the example we gave earlier, where coverage is unequal over some groups. The reader can think of these groups as discrete categories, like race, or as a discretization of continuous features, like age ranges. Formally, suppose we have features _Xi,_[(val)] 1 that take values in _{_ 1 _, . . . , G}_ for some _G_ . (Here, _i_ = 1 _, . . . , n_ val indexes the example in the validation set, and the first coordinate of each feature is the group.) Let _Ig ⊂{_ 1 _, . . . , n_ val _}_ be the set of observations such that _Xi,_[(val)] 1 = _g_ for _g_ = 1 _, . . . , G_ . Since conditional coverage implies that the procedure has the same coverage for all values of _X_ test, we use the following measure: 

**==> picture [274 x 28] intentionally omitted <==**

In words, this is the observed coverage among all instances where the discrete feature takes the value _g_ . If conditional coverage were achieved, this would be 1 _− α_ , and values farther below 1 _− α_ indicate a greater violation of conditional coverage. Note that this metric can also be used with a continuous feature by binning the features into a finite number of categories. 

13 

**Size-stratified coverage metric.** We next consider a more general-purpose metric for how close a conformal procedure comes to satisfying (7), introduced in [4]. First, we discretize the possible cardinalities of _C_ ( _x_ ), into _G_ bins, _B_ 1 _, . . . , BG_ . For example, in classification we might divide the observations into three groups, depending on whether _C_ ( _x_ ) has one element, two elements, or more than two elements. Let _Ig ⊂{_ 1 _, . . . , n_ val _}_ be the set of observations falling in bin _g_ for _g_ = 1 _, . . . , G_ . Then we consider the following 

**==> picture [274 x 28] intentionally omitted <==**

In words, this is the observed coverage for all units for which the set size _|C_ ( _x_ ) _|_ falls into bin _g_ . As before, if conditional coverage were achieved, this would be 1 _− α_ , and values farther below 1 _− α_ indicate a greater violation of conditional coverage. Note that this is the same expression as for the FSC metric, except that the definition of _Ig_ has changed. Unlike the FSC metric, the user does not have to define an important set of discrete features a-priori—it is a general metric that can apply to any example. 

See [15] and [16] for additional metrics of conditional coverage. 

## **3.2 The of the Size of the Calibration Set** 

We first pause to discuss how the size of the calibration set affects conformal prediction. We consider this question for two reasons. First, the user must choose this for a practical deployment. Roughly speaking, our conclusion will that be choosing a calibration set of size _n_ = 1000 is sufficient for most purposes. Second, the size of the calibration set is one source of finite-sample variability that we will need to analyze to correctly check the coverage. We will build on the results here in the next section, where we give a complete description of how to check coverage in practice. 

How does the size of the calibration set, _n_ , affect conformal prediction? The coverage guarantee in (1) holds for any _n_ , so we can see that our prediction sets have coverage at least 1 _− α_ even with a very small calibration set. Intuitively, however, it may seem that larger _n_ is better, and leads to more stable procedures. This intuition is correct, and it explains why using a larger calibration set is beneficial in practice. The details are subtle, so we carefully work through them here. 

The key idea is that _the coverage of conformal prediction conditionally on the calibration set is a random quantity_ . That is, if we run the conformal prediction algorithm twice, each time sampling a new calibration dataset, then check the coverage on an infinite number of validation points, those two numbers will not be equal. The coverage property in (1) says that coverage will be at least 1 _− α_ on average over the randomness in the calibration set, but with any one fixed calibration set, the coverage on an infinite validation set will be some number that is not exactly 1 _− α_ . Nonetheless, we can choose _n_ large enough to control these fluctuations in coverage by analyzing its distribution. 

In particular, the distribution of coverage has an analytic form, first introduced by Vladimir Vovk in [14], namely, 

**==> picture [244 x 14] intentionally omitted <==**

where 

**==> picture [66 x 10] intentionally omitted <==**

Notice that the conditional expectation above is the coverage with an infinite validation data set, holding the calibration data fixed. A simple proof of this fact is available in [14]. We plot the distribution of coverage for several values of _n_ in Figure 11. 

Inspecting Figure 11, we see that choosing _n_ = 1000 calibration points leads to coverage that is typically between _._ 88 and _._ 92, hence our rough guideline of choosing about 1000 calibration points. More formally, we can compute exactly the number of calibration points _n_ needed to achieve a coverage of 1 _− α ± ϵ_ with probability 1 _− δ_ . Again, the average coverage is always at least 1 _− α_ ; the parameter _δ_ controls the tail probabilities of the coverage conditionally on the calibration data. For any _δ_ , the required calibration set size _n_ can be explicitly computed from a simple expression, and we report on several values in Table 1 for the reader’s reference. Code allowing the user to produce results for any choice of _n_ and _α_ accompanies the table. 

14 

**==> picture [282 x 189] intentionally omitted <==**

**----- Start of picture text -----**<br>
Distribution of coverage (infinite validation set)<br>n=100<br>n=1000<br>n=10000<br>1<br>0.82 0.84 0.86 0.88 0.90 0.92 0.94 0.96 0.98<br>**----- End of picture text -----**<br>


_**Figure 11: The distribution of coverage** with an infinite validation set is plotted for different values of n with α_ = 0 _._ 1 _. The distribution converges to_ 1 _− α with rate O_ � _n[−]_[1] _[/]_[2][�] _._ 

**==> picture [182 x 25] intentionally omitted <==**

Table 1: **Calibration set size** _n_ ( _ϵ_ ) **required** for coverage slack _ϵ_ with _δ_ = 0 _._ 1 and _α_ = 0 _._ 1. 

## **3.3 Checking for Correct Coverage** 

As an obvious diagnostic, the user will want to assess whether the conformal procedure has the correct coverage. This can be accomplished by running the procedure over _R_ trials with new calibration and validation sets, and then calculating the empirical coverage for each, 

**==> picture [242 x 29] intentionally omitted <==**

where _n_ val is the size of the validation set, ( _Xi,j_[(val)] _, Yi,j_[(val)] ) is the _i_ th validation example in trial _j_ , and _Cj_ is calibrated using the calibration data from the _j_ th trial. A histogram of the _Cj_ should be centered at roughly 1 _− α_ , as in Figure 11. Likewise, the mean value, 

**==> picture [64 x 32] intentionally omitted <==**

should be approximately 1 _− α_ . 

With real datasets, we only have _n_ + _n_ val data points total to evaluate our conformal algorithm and therefore cannot draw new data for each of the _R_ rounds. So, we compute the coverage values by randomly splitting the _n_ + _n_ val data points _R_ times into calibration and validation datasets, then running conformal. Notice that rather than splitting the data points themselves many times, we can instead first cache all conformal scores and then compute the coverage values over many random splits, as in the code sample in Figure 12. 

If properly implemented, conformal prediction is guaranteed to satisfy the inequality in (1). However, if the reader sees minor fluctuations in the observed coverage, they may not need to worry: the finiteness of _n_ , _n_ val, and _R_ can lead to benign fluctuations in coverage which add some width to the Beta distribution in Figure 11. Appendix C gives exact theory for analyzing the mean and standard deviation of _C_ . From this, we will be able to tell if any deviation from 1 _− α_ indicates a problem with the implementation, or 

15 

```
try:#tryloadingthescoresfirst
scores=np.load('scores.npy')
except:
#XandYhaven+n_valrowseach
scores=get_scores(X,Y)
np.save(scores,'scores.npy')
#calculatethecoverageRtimesandstoreinlist
coverages=np.zeros((R,))
forrinrange(R):
np.random.shuffle(scores)#shuffle
calib_scores,val_scores=(scores[:n],scores[n:])#split
qhat=np.quantile(calib_scores,np.ceil((n+1)*(1-alpha)/n),method='higher')#calibrate
coverages[r]=(val_scores<=qhat).astype(float).mean()#seecaption
average_coverage=coverages.mean()#shouldbecloseto1-alpha
plt.hist(coverages)#shouldberoughlycenteredat1-alpha
```

_**Figure 12: Python code for computing coverage** with efficient score caching. Notice that from the expression for conformal sets in_ (2) _, a validation point is covered if and only if s_ ( _X, Y_ ) _≤ q_ ˆ _, which is how the third to last line is succinctly computing the coverage._ 

if it is benign. Code for checking the coverage at all different values of _n_ , _n_ val, and _R_ is available in the accompanying Jupyter notebook of Figure 12. 

## **4 Extensions of Conformal Prediction** 

At this point, we have seen the core of the matter: how to construct prediction sets with coverage in any standard supervised prediction problem. We now broaden our horizons towards prediction tasks with different structure, such as side information, covariate shift, and so on. These more exotic problems arise quite frequently in the real world, so we present practical conformal algorithms to address them. 

## **4.1 Group-Balanced Conformal Prediction** 

In certain settings, we might want prediction intervals that have equal error rates across certain subsets of the data. For example, we may require our medical classifier to have coverage that is correct for all racial and ethnic groups. To formalize this, we suppose that the first feature of our inputs, _Xi,_ 1, _i_ = 1 _, ..., n_ takes values in some discrete set _{_ 1 _, ..., G}_ corresponding to categorical groups. We then ask for _group-balanced_ coverage: 

P ( _Y_ test _∈C_ ( _X_ test) _| X_ test _,_ 1 = _g_ ) _≥_ 1 _− α,_ (8) 

for all groups _g ∈{_ 1 _, . . . , G}_ . In words, this means we have a 1 _− α_ coverage rate for all groups. Notice that the group output could be a post-processing of the original features in the data. For example, we might bin the values of _X_ test into a discrete set. 

Recall that a standard application of conformal prediction will not necessarily yield coverage within each group simultaneously—that is, (8) may not be satisfied. We saw an example in Figure 10; the marginal guarantee from normal conformal prediction can still be satisfied even if all errors happen in one group. 

In order to achieve group-balanced coverage, we will simply run conformal prediction seperately for each group, as visualized below. 

16 

**==> picture [280 x 97] intentionally omitted <==**

Making this formal, given a conformal score function _s_ , we stratify the scores on the calibration set by group, 

**==> picture [266 x 15] intentionally omitted <==**

Then, within each group, we calculate the conformal quantile 

**==> picture [442 x 31] intentionally omitted <==**

Finally, we form prediction sets by first picking the relevant quantile, 

**==> picture [126 x 19] intentionally omitted <==**

That is, for a point _x_ that we see falls in group _x_ 1, we use the threshold _q_ ˆ[(] _[x]_[1][)] to form the prediction set, and so on. This choice of _C_ satisfies (8), as was first documented by Vovk in [14]. 

**Proposition 1** (Error control guarantee for group-balanced conformal prediction) **.** _Suppose_ ( _X_ 1 _, Y_ 1) _, . . . ,_ ( _Xn, Yn_ ) _,_ ( _Xtest, Ytest_ ) _are an i.i.d. sample from some distribution. Then the set C defined above satisfies the error control property in_ (8) _._ 

## **4.2 Class-Conditional Conformal Prediction** 

In classification problems, we might similarly ask for coverage on _every_ ground truth class. For example, if we had a medical classifier assigning inputs to class normal or class cancer, we might ask that the prediction sets are 95% accurate both when the ground truth is class cancer and also when the ground truth is class normal. Formally, we return to the classification setting, where _Y_ = _{_ 1 _, ..., K}_ . We seek to achieve _class-balanced_ coverage, 

**==> picture [319 x 11] intentionally omitted <==**

for all classes _y ∈{_ 1 _, . . . , K}_ . 

To achieve class-balanced coverage, we will calibrate within each class separately. The algorithm will be similar to the group-balanced coverage of Section 4.1, but we must modify it because we do not know the correct class at test time. (In contrast, in Section 4.1, we observed the group information _X_ test _,_ 1 as an input feature.) See the visualization below. 

**==> picture [155 x 93] intentionally omitted <==**

17 

Turning to the algorithm, given a conformal score function _s_ , stratify the scores on the calibration set by class, _s_[(] _i[k]_[)] = _s_ ( _Xj, Yj_ ), where _Yj_ is the _i_ th occurrence of class _k._ 

Then, within each class, we calculate the conformal quantile, 

**==> picture [438 x 30] intentionally omitted <==**

Finally, we iterate through our classes and include them in the prediction set based on their quantiles: 

**==> picture [122 x 19] intentionally omitted <==**

Notice that in the preceding display, we take a provisional value of the response, _y_ , and then use the conformal threshold _q_ ˆ[(] _[y]_[)] to determine if it is included in the prediction set. This choice of _C_ satisfies (9), as proven by Vovk in [14]; another version can be found in [6]. 

**Proposition 2** (Error control guarantee for class-balanced conformal prediction) **.** _Suppose_ ( _X_ 1 _, Y_ 1) _, . . . ,_ ( _Xn, Yn_ ) _,_ ( _Xtest, Ytest_ ) _are an i.i.d. sample from some distribution. Then the set C defined above satisfies the error control property in_ (9) _._ 

## **4.3 Conformal Risk Control** 

So far, we have used conformal prediction to construct prediction sets that bound the _miscoverage_ , 

**==> picture [289 x 19] intentionally omitted <==**

However, for many machine learning problems, the natural notion of error is not miscoverage. Here we show that conformal prediction can also provide guarantees of the form 

**==> picture [291 x 19] intentionally omitted <==**

for any bounded _loss function ℓ_ that shrinks as _C_ grows. This is called a _conformal risk control_ guarantee. Note that (11) recovers (10) when using the miscoverage loss, _ℓ_ � _C_ ( _X_ test) _, Y_ test� = 1 _{Y_ test _∈/ C_ ( _X_ test) _}_ . However, this algorithm also extends conformal prediction to situations where other loss functions, such as the false negative rate (FNR), are more appropriate. 

As an example, consider multilabel classification. Here, the response _Yi ⊆{_ 1 _, ..., K}_ a subset of _K_ classes. Given a trained model _f_ : _X →_ [0 _,_ 1] _[K]_ , we wish to output sets that include a large fraction of the true classes in _Yi_ . To that end, we post-process the model’s raw outputs into the set of classes with sufficiently high scores, _Cλ_ ( _x_ ) = _{k_ : _f_ ( _X_ ) _k ≥_ 1 _− λ}_ . Note that as the threshold _λ_ grows, we include more classes in _Cλ_ ( _x_ )—it becomes more conservative in that we are less likely to omit true classes. Conformal risk control can be used to find a threshold value _λ_[ˆ] that controls the fraction of missed classes. That is, _λ_[ˆ] can be chosen so that the expected value of _ℓ_ � _Cλ_ ˆ( _X_ test) _, Y_ test� = 1 _−|Y_ test _∩Cλ_ ( _X_ test) _|/|Y_ test _|_ is guaranteed to fall below a user-specified error rate _α_ . For example, setting _α_ = 0 _._ 1 ensures that _Cλ_ ˆ( _X_ test) contains 90% of the true classes in _Y_ test on average. We will work through a multilabel classification example in detail in Section 5.1. 

Formally, we will consider post-processing the predictions of the model _f_ to create a prediction set _Cλ_ ( _·_ ). The prediction set has a parameter _λ_ that encodes its level of conservativeness: larger _λ_ values yield more conservative outputs (e.g., larger prediction sets). To measure the quality of the output of _Cλ_ , we consider a loss function _ℓ_ ( _Cλ_ ( _x_ ) _, y_ ) _∈_ ( _−∞, B_ ] for some _B < ∞_ . We require the loss function to be non-increasing as a function of _λ_ . The following algorithm picks _λ_[ˆ] so that risk control as in (11) holds: 

**==> picture [310 x 25] intentionally omitted <==**

18 

where _R_[�] ( _λ_ ) = � _ℓ_ � _Cλ_ ( _X_ 1) _, Y_ 1� + _. . ._ + _ℓ_ � _Cλ_ ( _Xn_ ) _, Yn_ �� _/n_ is the empirical risk on the calibration data. Note that this algorithm simply corresponds to tuning based on the empirical risk at a slightly more conservative level than _α_ . For example, if _B_ = 1, _α_ = 0 _._ 1, and we have _n_ = 1000 calibration points, then we select _λ_[ˆ] to be the value where empirical risk hits level _λ_[ˆ] = 0 _._ 0991 instead of 0 _._ 1. 

Then the prediction set _Cλ_ ˆ( _X_ test) satisfies (11). 

**Theorem 2** (Conformal Risk Control [17]) **.** _Suppose_ ( _X_ 1 _, Y_ 1) _, . . . ,_ ( _Xn, Yn_ ) _,_ ( _Xtest, Ytest_ ) _are an i.i.d. sample from some distribution. Further, suppose ℓ is a monotone function of λ, i.e., one satisfying_ 

**==> picture [293 x 13] intentionally omitted <==**

**==> picture [141 x 11] intentionally omitted <==**

**==> picture [116 x 13] intentionally omitted <==**

_where λ_[ˆ] _is picked as in_ (12) _._ 

Theory and worked examples of conformal risk control are presented in [17]. In Sections 5.1 and 5.2 we show a worked example of conformal risk control applied to tumor segmentation. Furthermore, Appendix A describes a more powerful technique called Learn then Test [18] capable of controlling general risks that do not satisfy (13). 

## **4.4 Outlier Detection** 

Conformal prediction can also be adapted to handle unsupervised outlier detection. Here, we have access to a clean dataset _X_ 1 _, . . . , Xn_ and wish to detect when test points do not come from the same distribution. As before, we begin with a heuristic model that tries to identify outliers; a larger score means that the model judges the point more likely to be an outlier. We will then use a variant of conformal prediction to calibrate it to have statistical guarantees. In particular, we will guarantee that it does not return too many false positives. 

Formally, we will construct a function that labels test points as outliers or inliers, _C_ : _X →{_ outlier _,_ inlier _}_ , such that 

**==> picture [293 x 11] intentionally omitted <==**

where the probability is over _X_ test, a fresh sample from the clean-data distribution. The algorithm for achieving (14) is similar to the usual conformal algorithm. We start with a conformal score _s_ : _X →_ R (note that since we are in the unsupervised setting, the score only depends on the features). Next, we compute the conformal score on the clean data: _si_ = _s_ ( _Xi_ ) for _i_ = 1 _, . . . , n_ . Then, we compute the conformal threshold in the usual way: 

**==> picture [196 x 31] intentionally omitted <==**

Lastly, when we encounter a test point, we declare it to be an outlier if the score exceeds _q_ ˆ: 

**==> picture [134 x 31] intentionally omitted <==**

This construction guarantees error control, as we record next. 

19 

**Proposition 3** (Error control guarantee for outlier detection) **.** _Suppose X_ 1 _, . . . , Xn, Xtest are an i.i.d. sample from some distribution. Then the set C defined above satisfies the error control property in_ (14) _._ 

As with standard conformal prediction, the score function is very important for the method to perform well—that is, to be effective at flagging outliers. Here, we wish to choose the score function to effectively distinguish the type of outliers that we expect to see in the test data from the clean data. The general problem of training models to distinguish outliers is sometimes called _anomaly detection_ , _novelty detection_ , or _one-class classification_ , and there are good out-of-the box methods for doing this; see [19] for an overview of outlier detection. Conformal outlier detection can also be seen as a hypothesis testing problem; points that are rejected as outliers have a p-value less than _alpha_ for the null hypothesis of exchangeability with the calibration data. This interpretation is closely related to the classical permutation test [20, 21]. See [22–24] for more on this interpretation and other statistical properties of conformal outlier detection. 

## **4.5 Conformal Prediction Under Covariate Shift** 

All previous conformal methods rely on Theorem 1, which assumes that the incoming test points come from the same distribution as the calibration points. However, past data is not necessarily representative of future data in practice. 

One type of distribution shift that conformal prediction can handle is _covariate shift_ . Covariate shift refers to the situation where the distribution of _X_ test changes from _P_ to _P_ test, but the relationship between _X_ test and _Y_ test, i.e. the distribution of _Y_ test _|X_ test, stays fixed. 

**==> picture [39 x 40] intentionally omitted <==**

Imagine our calibration features _{Xi}[n] i_ =1[are][drawn][independently][from] _[P]_[but][our][test][feature] _[X]_[test][is] drawn from _P_ test. Then, there has been a covariate shift, and the data are no longer i.i.d. This problem is common in the real world. For example, 

- You are trying to predict diseases from MRI scans. You conformalized on a balanced dataset of 50% infants and 50% adults, but in reality, the frequency is 5% infants and 95% adults. Deploying the model in the real world would invalidate coverage; the infants are over-represented in our sample, so diseases present during infancy will be over-predicted. This was a covariate shift in age. 

- You are trying to do instance segmentation, i.e., to segment each object in an image from the background. You collected your calibration images in the morning but seek to deploy your system in the afternoon. The amount of sunlight has changed, and more people are eating lunch. This was a covariate shift in the time of day. 

To address the covariate shift from _P_ to _P_ test, one can form valid prediction sets with _weighted conformal prediction_ , first developed in [25]. 

In weighted conformal prediction, we account for covariate shift by upweighting conformal scores from calibration points that would be more likely under the new distribution. We will be using the _likelihood ratio_ 

**==> picture [80 x 25] intentionally omitted <==**

20 

usually this is just the ratio of the new PDF to the old PDF at the point _x_ . Now we define our weights, 

**==> picture [278 x 38] intentionally omitted <==**

Intuitively, the weight _p[w] i_[(] _[x]_[)][is][large][when] _[X][i]_[is][likely][under][the][new][distribution,][and] _[ p][w]_ test[(] _[x]_[)][is][large][when] the input _x_ is likely under the new distribution. We can then express our conformal quantile as the 1 _− α_ quantile of a reweighted distribution, 

**==> picture [210 x 31] intentionally omitted <==**

where above for notational convenience we assume that the scores are ordered from smallest to largest a-priori. The choice of quantile is the key step in this algorithm, so we pause to parse it. First of all, notice that the quantile is now a function of an input _x_ , although the dependence is only minor. Choosing 1 _p[w] i_[(] _[x]_[)][=] _[p][w]_ test[(] _[x]_[)][=] _n_ +1[gives][the][familiar][case][of][conformal][prediction—all][points][are][equally][weighted,][so] we end up choosing the �( _n_ + 1)(1 _− α_ )�th-smallest score as our quantile. When there is covariate shift, we instead re-weight the calibration points with non-equal weights to match the test distribution. If the covariate shift makes easier values of _x_ more likely, it makes our quantile smaller. This happens because the covariate shift puts more weight on small scores—see the diagram below. Of course, the opposite holds the covariate shift upweights difficult values of _x_ : so the covariate-shift-adjusted quantile grows. 

**==> picture [378 x 126] intentionally omitted <==**

**----- Start of picture text -----**<br>
Standard conformal Covariate shift conformal<br>1.0 1.0<br>0.5 q 0.5 q<br>0.0 0.0<br>0.0 0.5 1.0 0.0 0.5 1.0<br>score score<br>weighted CDF of scores weighted CDF of scores<br>**----- End of picture text -----**<br>


With this quantile function in hand, we form our prediction set in the standard way, 

**==> picture [120 x 11] intentionally omitted <==**

By accounting for the covariate shift in our choice of _q_ ˆ, we were able to make our calibration data look exchangeable with the test point, achieving the following guarantee. 

**Theorem 3** (Conformal prediction under covariate shift [25]) **.** _Suppose_ ( _X_ 1 _, Y_ 1) _, ...,_ ( _Xn, Yn_ ) _are drawn i.i.d. from P × PY |X and that_ ( _X_ test _, Y_ test) _is drawn independently from P_ test _× PY |X . Then the choice of C above satisfies_ 

**==> picture [122 x 11] intentionally omitted <==**

Conformal prediction under various distribution shifts is an active and important area of research with many open challenges. This algorithm addresses a somewhat restricted case—that of a known covariate shift—but is nonetheless quite practical. 

## **4.6 Conformal Prediction Under Distribution Drift** 

Another common form of distribution shift is _distribution drift_ : slowly varying changes in the data distribution. For example, when collecting time-series data, the data distribution may change—furthermore, it may 

21 

change in a way that is unknown or difficult to estimate. Here, one can imagine using weights that give more weight to recent conformal scores. The following theory provides some justification for such _weighted conformal_ procedures; in particular, they always satisfy marginal coverage, and are exact when the magnitude of the distribution shift is known. 

More formally, suppose the calibration data _{_ ( _Xi, Yi_ ) _}[n] i_ =1[are][drawn][independently][from][different][distri-] butions _{Pi}[n] i_ =1[and][the][test][point][(] _[X]_[test] _[, Y]_[test][)][is][drawn][from] _[P]_[test][.][Given][some][weight][schedule] _[w]_[1] _[, ..., w][n]_[,] _wi ∈_ [0 _,_ 1], we will consider the calculation of weighted quantiles using the calibration data: 

**==> picture [174 x 31] intentionally omitted <==**

where the _w_ ˜ _i_ are normalized weights, 

**==> picture [108 x 21] intentionally omitted <==**

Then we can construct prediction sets in the usual way, 

**==> picture [108 x 11] intentionally omitted <==**

We now state a theorem showing that when the distribution is shifting, it is a good idea to apply a discount factor to old samples. In particular, let _ϵi_ = dTV�( _Xi, Yi_ ) _,_ ( _X_ test _, Y_ test)� be the TV distance between the _i_ th data point and the test data point. The TV distance is a measure of how much the distribution has shifted—a large _ϵi_ (close to 1) means the _i_ th data point is not representative of the new test point. The result states that if _w_ discounts those points with large shifts, the coverage remains close to 1 _− α_ . 

**Theorem 4** (Conformal prediction under distribution drift [26]) **.** _Suppose ϵi_ = dTV�( _Xi, Yi_ ) _,_ ( _X_ test _, Y_ test)� _. Then the choice of C above satisfies_ 

**==> picture [176 x 29] intentionally omitted <==**

When either factor in the product _w_ ˜ _iϵi_ is small, that means that the _i_ th data point doesn’t result in loss of coverage. In other words, if there isn’t much distribution shift, we can place a high weight on that data point without much penalty, and vice versa. Setting _ϵi_ = 0 above, we can also see that when there is no distribution shift, there is no loss in coverage regardless of what choice of weights is used—this fact had been observed previously in [25, 27]. 

The _ϵi_ are never known exactly in advance—we only have some heuristic sense of their size. In practice, for time-series problems, it often suffices to pick either a rolling window of size _K_ or a smooth decay using some domain knowledge about the speed of the drift: 

**==> picture [244 x 14] intentionally omitted <==**

We give a worked example of this procedure for a distribution shifting over time in Section 5.3. 

As a final point on this algorithm, we note that there is some cost to using this or any other weighted conformal procedure. In particular, the weights determine the _effective sample size_ of the distribution: 

**==> picture [150 x 23] intentionally omitted <==**

This is quite important in practice, since the variance of the weighted conformal procedure can explode when _n_[eff] is small; as in Section 3, the variance of coverage scales as 1 _/√n_[eff] , which can be large if too many of the _wi_ are small. To see more of the theory of weighted conformal prediction under distribution drift, see [26]. 

22 

## **5 Worked Examples** 

We now show several worked examples of the techniques described in Section 4. For each example, we provide Jupyter notebooks that allow the results to be conveniently replicated and extended. 

## **5.1 Multilabel** 

**==> picture [468 x 91] intentionally omitted <==**

**----- Start of picture text -----**<br>
personbed giraffe wine glassforkbowl personbusbackpack bicyclebottleknife<br>laptop sandwichorange handbagsuitcase spoonsandwich<br>dining table train cake<br>cake boat dining table<br>potted plant<br>person<br>**----- End of picture text -----**<br>


_**Figure 13: Examples of false negative rate control in multilabel classification** on the MS COCO dataset with α_ = 0 _._ 1 _. False negatives are red, false positives are blue, and true positives are black._ 

In the multilabel classification setting, we receive an image and predict which of _K_ objects are in an image. We have a pretrained model _f_[ˆ] that outputs estimated probabilities for each of the _K_ classes. We wish to report on the possible classes contained in the image, returning most of the true labels. To this end, we will threshold the model’s outputs to get the subset of _K_ classes that the model thinks is most likely, _Cλ_ ( _x_ ) = _{y_ : _f_[ˆ] ( _x_ ) _≥ λ}_ , which we call the prediction. We will use conformal risk control (Section 4.3) to pick the threshold value _λ_ certifying a low _false negative rate_ (FNR), i.e., to guarantee the average fraction of ground truth classes that the model missed is less than _α_ . 

More formally, our calibration set _{_ ( _Xi, Yi_ ) _}[n] i_ =1[contains exchangeable images] _[ X][i]_[and sets of classes] _[ Y][i][⊆] {_ 1 _, ..., K}_ . With the notation of Section 4.3, we set our loss function to be _ℓ_ FNR( _Cλ_ ( _x_ ) _, y_ ) = 1 _−|Cλ_ ( _x_ ) _∩y|/|y|_ . Then, picking _λ_[ˆ] as in 12 yields a bound on the false negative rate, 

**==> picture [134 x 13] intentionally omitted <==**

Figure 13 gives results and code for FNR control on the Microsoft Common Objects in Context dataset [28]. 

## **5.2 Tumor Segmentation** 

**==> picture [47 x 47] intentionally omitted <==**

**==> picture [47 x 47] intentionally omitted <==**

**==> picture [47 x 47] intentionally omitted <==**

**==> picture [47 x 47] intentionally omitted <==**

**==> picture [47 x 47] intentionally omitted <==**

**==> picture [47 x 47] intentionally omitted <==**

**==> picture [47 x 47] intentionally omitted <==**

**==> picture [47 x 47] intentionally omitted <==**

**==> picture [47 x 47] intentionally omitted <==**

**==> picture [47 x 47] intentionally omitted <==**

**==> picture [47 x 48] intentionally omitted <==**

**==> picture [47 x 48] intentionally omitted <==**

**==> picture [47 x 48] intentionally omitted <==**

**==> picture [47 x 48] intentionally omitted <==**

**==> picture [47 x 48] intentionally omitted <==**

**==> picture [47 x 48] intentionally omitted <==**

**==> picture [47 x 48] intentionally omitted <==**

**==> picture [47 x 48] intentionally omitted <==**

**==> picture [47 x 48] intentionally omitted <==**

**==> picture [47 x 48] intentionally omitted <==**

_**Figure 14: Examples of false negative rate control in tumor segmentation** with α_ = 0 _._ 1 _. False negatives are red, false positives are blue, and true positives are black._ 

In the tumor segmentation setting, we receive an _M × N ×_ 3 image of a tumor and predict an _M × N_ binary mask, where ‘1’ indicates a tumor pixel. We start with a pretrained segmentation model _f_[ˆ] that outputs an _M × N_ grid of the estimated probabilities that each pixel is a tumor pixel. We will threshold the model’s outputs to get our predicted binary mask, _Cλ_ ( _x_ ) = _{_ ( _i, j_ ) : _f_[ˆ] ( _x_ )( _i,j_ ) _≥ λ}_ , which we call the 

23 

prediction. We will use conformal risk control (Section 4.3) to pick the threshold value _λ_ certifying a low FNR, i.e., guaranteeing the average fraction of tumor pixels missed is less than _α_ . 

More formally, our calibration set _{_ ( _Xi, Yi_ ) _}[n] i_ =1[contains exchangeable images] _[ X][i]_[and sets of tumor pixels] _Yi ⊆{_ 1 _, . . . , M } × {_ 1 _, . . . , N }_ . As in the previous example, we let the loss be the false negative proportion, _ℓ_ FNR. Then, picking _λ_[ˆ] as in 12 yields the bound on the FNR in 5.1. Figure 14 gives results and code on a dataset of gut polyps. 

## **5.3 Weather Prediction with Time-Series Distribution Shift** 

**==> picture [452 x 102] intentionally omitted <==**

**----- Start of picture text -----**<br>
0.95<br>prediction<br>40 ground truth<br>0.90<br>weighted conformal interval<br>0.85<br>20<br>0.80 weighted<br>unweighted<br>0<br>0 20000 40000 60000 80000 100000 99700 99800 99900 100000<br>timestamp timestamp<br>)C<br>coverage temperature (<br>(size 500 sliding window)<br>**----- End of picture text -----**<br>


_**Figure 15: Conformal prediction for time-series temperature estimation** with α_ = 0 _._ 1 _. On the left is a plot of coverage over time; ‘weighted’ denotes the procedure in Section 5.3 while ‘unweighted’ denotes the procedure that simply computes the conformal quantile on all conformal scores seen so far. Note that we compute coverage using a sliding window of 500 points, which explains some of the variability in the coverage. Running the notebook with a trailing average of 5000 points reveals that the unweighted version systematically undercovers before the change-point as well. On the right is a plot showing the intervals resulting from the weighted procedure._ 

In this example we seek to predict the temperature of different locations on Earth given covariates such as the latitude, longitude, altitude, atmospheric pressure, and so on. We will make these predictions serially in time. Dependencies between adjacent data points induced by local and global weather changes violate the standard exchangeability assumption, so we will need to apply the method from Section 4.6. 

_T_ In this setting, we have a time series �( _Xt, Yt_ )� _t_ =1[,][where][the] _[X][t]_[are][tabular][covariates][and][the] _[Y][t][∈]_[R] are temperatures in degrees Celsius. Note that these data points are not exchangeable or i.i.d.; adjacent data points will be correlated. We start with a pretrained model _f_[ˆ] taking features and predicting temperature and an uncertainty model _u_ ˆ takes features and outputs a scalar notion of uncertainty. Following Section 2.3, we compute the conformal scores 

**==> picture [82 x 27] intentionally omitted <==**

Since we observe the data points sequentially, we also observe the scores sequentially, and we will need to pick a different conformal quantile for each incoming data point. More formally, consider the task of predicting the temperature at time _t ≤ T_ . We use the weighted conformal technique in Section 5.3 with the fixed _K_ -sized window _wt[′]_ = 1 _{t[′] ≥ t − K}_ for all _t[′] < t_ . This yields the quantiles 

**==> picture [280 x 31] intentionally omitted <==**

With these adjusted quantiles in hand, we form prediction sets at each time step in the usual way, 

**==> picture [204 x 19] intentionally omitted <==**

24 

We run this procedure on the Yandex Weather Prediction dataset. This dataset is part of the Shifts Project [29], which also provides an ensemble of 10 pretrained CatBoost [30] models for making the temperature predictions. We take the average prediction of these models as our base model _f_[ˆ] . Each of the models ˆ has its own internal variance; we take the average of these variances as our uncertainty scalar _u_ . The dataset includes an in-distribution split of fresh data from the same time frame that the base model was trained and an out-of-distribution split consisting of time windows the model has never seen. We concatenate these datasets in time, leading to a large change point in the score distribution. Results in Figure 15 show that the weighted method works better than a naive unweighted conformal baseline, achieving the desired coverage in steady-state and recovering quickly from the change point. There is no hope of measuring the TV distance between adjacent data points in order to apply Theorem 4, so we cannot get a formal coverage bound. Nonetheless, the procedure is useful with this simple fixed window of weights, which we chose with only a heuristic understanding of the distribution drift speed. It is worth noting that conformal prediction for time-series applications is a particularly active area of research currently, and the method we have presented is not clearly the best. See [31–33] and [34] for two differing perspectives. 

## **5.4 Toxic Online Comment via Outlier Detection** 

ХОТЕЛОСЬ БЫ УЗНАТЬ ,КАК В ЭТОМ ГОДУ БУДУ ТПРОИЗВОДИТЬ СПУСК ВОДЫ И БУДУТ ЛИ ЗАТОПЛЕНИЯ True Negative: I would like to know how water will be drained this year and whether there will be flooding. votre petit discours provocateur à souhait n a pas plus d effet sur moi qu un pet de lapin sur une toile cirée False Negative: your provocative little speech has no more effect on me than a rabbit fart on an oilcloth Bah, sono completamente d accordo con te, e questa dovrebbe essere un enciclopedia libera???? veramente ridicolo! False Positive: Bah, I completely agree with you, and this is supposed to be a free encyclopedia ???? CALLATE BOT DE M****A SIN VIDA SOCIAL True Positive: SHUT UP, BOT OF S**T WITHOUT A SOCIAL LIFE 

_**Figure 16: Examples of toxic online comment identification with type-1 error control** at level α_ = 0 _._ 1 _on the Jigsaw Multilingual Toxic Comment Classification dataset._ 

We provide a type-1 error guarantee on a model that flags toxic online comments, such as threats, obscenity, insults, and identity-based hate. Suppose we are given _n_ non-toxic text samples _X_ 1 _, ..., Xn_ and asked _f_ ˆ( _x_ ) _∈_ whether[0 _,_ 1], wherea newvaluestext closersampleto _X_ 1testindicateis toxic.a higherWe levelalso haveof toxicity.a pre-trainedThe goaltoxicityis to flagpredictionas manymodeltoxic comments as possible while not flagging more than _α_ proportion of non-toxic comments. 

The outlier detection procedure in Section 4.4 applies immediately. First, we run the model on each ˆ calibration point, yielding conformal scores _si_ = _f_[ˆ] ( _Xi_ ). Taking the toxicity threshold _q_ to be the _⌈_ ( _n_ + 1)(1 _− α_ ) _⌉_ -smallest of the _si_ , we construct the function 

**==> picture [120 x 31] intentionally omitted <==**

This gives the guarantee in Proposition 3—no more than _α_ fraction of future nontoxic text will be classified as toxic. 

Figure 16 shows results of this procedure using the Unitary Detoxify BERT-based model [35, 36] on the Jigsaw Multilingual Toxic Comment Classification dataset from the WILDS benchmark [37]. It is composed of comments from the talk channels of Wikipedia pages. With a type-1 error of _α_ = 10%, the system correctly flags 70% of all toxic comments. 

## **5.5 Selective** 

In many situations, we only want to show a model’s predictions when it is confident. For example, we may only want to make medical diagnoses when the model will be 95% accurate, and otherwise to say “I don’t 

25 

**==> picture [469 x 143] intentionally omitted <==**

**----- Start of picture text -----**<br>
prediction kept prediction abstained<br>1.0<br>0.8<br>0.6<br>0.4 accuracy<br>fraction kept<br>0.2<br>1<br>0.0<br>0.0 0.2 0.4 0.6 0.8 1.0<br>Y=stingray, Y=stingray Y=red fox, Y=kit fox<br>**----- End of picture text -----**<br>


_**Figure 17: Results using selective classification on Imagenet** with α_ = 0 _._ 1 _._ 

know.” We next demonstrate a system that strategically abstains in order to achieve a higher accuracy than the base model in the problem of image classification. 

More formally, given image-class pairs _{_ ( _Xi, Yi_ ) _}[n] i_ =1[and][an][image][classifier] _[f]_[ˆ][,][we][seek][to][ensure] 

**==> picture [331 x 19] intentionally omitted <==**

where _Y_[�] ( _x_ ) = arg max _y f_[ˆ] ( _x_ ) _y_ , _P_[�] ( _X_ test) = max _y f_[ˆ] ( _x_ ) _y_ , and _λ_[ˆ] is a threshold chosen using the calibration data. This is called a _selective accuracy_ guarantee, because the accuracy is only computed over a subset of high-confidence predictions. This quantity cannot be controlled with techniques we’ve seen so far, since we are not guaranteed that model accuracy is monotone in the cutoff _λ_ . Nonetheless, it can be handled with Learn then Test—a framework for controlling arbitrary risks (see Appendix A). We show only the special case of controlling selective classification accuracy here. 

We pick the threshold using based on the empirical estimate of selective accuracy on the calibration set, 

**==> picture [374 x 28] intentionally omitted <==**

Since this function is not monotone in _λ_ , we will choose _λ_[ˆ] differently than in Section 4.3. In particular, we will scan across values of _λ_ looking at a conservative upper bound for the true risk (i.e., the top end of a confidence interval for the selective misclassification rate). Realizing that _R_[�] ( _λ_ ) is a Binomial random variable with _n_ ( _λ_ ) trials, we upper-bound the misclassification error as 

**==> picture [222 x 19] intentionally omitted <==**

for some user-specified failure rate _δ ∈_ [0 _,_ 1]. Then, scan the upper bound until the last time the bound exceeds _α_ , 

**==> picture [176 x 19] intentionally omitted <==**

Deploying the threshold _λ_[ˆ] will satisfy (15) with high probability. 

**Proposition 4.** _Assume the {_ ( _Xi, Yi_ ) _}[n] i_ =1 _[and]_[(] _[X]_[test] _[, Y]_[test][)] _[are][i.i.d.][and][λ]_[ˆ] _[is][chosen][as][above.][Then]_[(15)] _is satisfied with probability_ 1 _− δ._ 

See results on Imagenet at level _α_ = 0 _._ 1 in Figure 17. For a deeper dive into this procedure and techniques for controlling other non-monotone risks, see Appendix A. 

26 

## **6 Full conformal prediction** 

Up to this point, we have only considered _split conformal prediction_ , otherwise known as inductive conformal prediction. This version of conformal prediction is computationally attractive, since it only requires fitting the model one time, but it sacrifices statistical efficiency because it requires splitting the data into training and calibration datasets. Next, we consider _full conformal prediction_ , or transductive conformal prediction, which avoids data splitting at the cost of many more model fits. Historically, full conformal prediction was developed first, and then split conformal prediction was later recognized as an important special case. Next, we describe full conformal prediction. This discussion is motivated from three points of view. First, full conformal prediction is an elegant, historically important idea in our field. Second, the exposition will reveal a complimentary interpretation of conformal prediction as a hypothesis test. Lastly, full conformal prediction is a useful algorithm when statistical efficiency is of paramount importance. 

## **6.1 Full Conformal Prediction** 

This topic requires expanded notation. Let ( _X_ 1 _, Y_ 1) _, . . . ,_ ( _Xn_ +1 _, Yn_ +1) be _n_ + 1 exchangeable data points. As before, the user sees ( _X_ 1 _, Y_ 1) _, . . . ,_ ( _Xn, Yn_ ) and _Xn_ +1, and wishes to make a prediction set that contains _Yn_ +1. But unlike split conformal prediction, we allow the model to train on all the data points, so there is no separate calibration dataset. 

The core idea of full conformal prediction is as follows. We know that the true label, _Yn_ +1, lives somewhere in _Y_ — so if we loop over all possible _y ∈Y_ , then we will eventually hit the data point ( _Xn_ +1 _, Yn_ +1), which is exchangeable with the first _n_ data points. Full conformal prediction is so-named because it directly computes this loop. For each _y ∈Y_ , we fit a new model _f_[ˆ] _[y]_ to the augmented dataset ( _X_ 1 _, Y_ 1) _, . . . ,_ ( _Xn_ +1 _, y_ ). Importantly, the model fitting for _f_[ˆ] must be invariant to permutations of the data. Then, we compute a score function _s[y] i_[=] _[s]_[(] _[X][i][, Y][i][,][f]_[ˆ] _[ y]_[)][for][i][=][1,. . . ,n][and] _[s][y] n_ +1[=] _[s]_[(] _[X][n]_[+1] _[, y,][f]_[ˆ] _[ y]_[).][This][score][function][is][exactly] the same as those from Section 2, except that the model _f_[ˆ] _[y]_ is now given as an argument because it is no longer fixed. Then, we calculate the conformal quantile, 

**==> picture [202 x 25] intentionally omitted <==**

Then, we collect all values of _y_ that are sufficiently consistent with the previous data ( _X_ 1 _, Y_ 1) _, . . . ,_ ( _Xn, Yn_ ) are collected into a confidence set for the unknown value of _Yn_ +1: 

**==> picture [294 x 12] intentionally omitted <==**

This prediction set has the same validity guarantee as before: 

**Theorem 5** (Full conformal coverage guarantee [1]) **.** _Suppose_ ( _X_ 1 _, Y_ 1) _, ...,_ ( _Xn_ +1 _, Yn_ +1) _are drawn i.i.d. from P, and that f_[ˆ] _is a symmetric algorithm. Then the choice of C above satisfies_ 

**==> picture [126 x 11] intentionally omitted <==**

More generally, the above holds for exchangeable random variables ( _X_ 1 _, Y_ 1) _, ...,_ ( _Xn_ +1 _, Yn_ +1); the proof of Theorem 5 critically relies on the fact that the score _sn[Y][n]_ +1[+1][is exchangeable with] _[ s][Y]_ 1 _[n]_[+1] _, . . . , sn[Y][n]_[+1] . We defer the proof to [1], and note that upper bound in (1) also holds when the score function is continuous. 

What about computation? In principle, to compute (16), we must iterate over all _y ∈Y_ , which leads to a substantial computational burden. (When _Y_ is continuous, we would typically first discretize the space and then check each element in a finite set.) For example, if _|Y |_ = _K_ , then computing (16) requires ( _n_ + 1) _· K_ model fits. For some specific score functions, the set in (16) can actually be computed exactly even for continuous _Y_ , and we refer the reader to [1] and [38] for a summary of such cases and [39, 40] for recent developments. Still, full conformal prediction is generally computationally costly. 

27 

Lastly, we give a statistical interpretation for the prediction set in (16). The condition 

_s[y] n_ +1 _[≤][q]_[ˆ] _[y]_ 

is equivalent to the acceptance condition of a certain permutation test. To see this, consider a level _α_ permutation test for the exchangeability of _s[y]_ 1 _[, . . . , s] n[y]_[and][the][test][score] _[s][y] n_ +1[,][rejecting][when][the][score] function is large. The values of _y_ such that the test does not reject are exactly those in (16). In words, the confidence set is all values of _y_ such that the hypothetical data point is consistent with the other data, as judged by this permutation test. We again refer the reader to [1] for more on this viewpoint on conformal prediction. 

## **6.2 Cross-Conformal Prediction, CV+, and Jackknife+** 

Split conformal prediction requires only one model fitting step, but sacrifices statistical efficiency. On the other hand, full conformal prediction requires a very large number of model fitting steps, but has high statistical efficiency. These are not the only two achievable points on the spectrum—there are techniques that fall in between, trading off statistical efficiency and computational efficiency differently. In particular, cross-conformal prediction [41] and CV+/Jackknife+ [42] both use a small number of model fits, but still use all data for both model fitting and calibration. We refer the reader to those works for a precise description of the algorithms and corresponding statistical guarantees. 

## **7 Historical Notes on Conformal Prediction** 

We hope the reader has enjoyed reading the technical content in our gentle introduction. As a d´enouement, we now pay homage to the history of conformal prediction. Specifically, we will trace the history of techniques related to conformal prediction that are distribution-free, i.e., (1) agnostic to the model, (2) agnostic to the data distribution, and (3) valid in finite samples. There are other lines of work in statistics with equal claim to the term “distribution-free” especially when it is interpreted asymptotically, such as permutation tests [43], quantile regression [9], rank tests [44–46], and even the bootstrap [47, 48]—the following is not a history of those topics. Rather, we focus on the progenitors and progeny of conformal prediction. 

## **Origins** 

The story of conformal prediction begins sixty-three kilometers north of the seventh-largest city in Ukraine, in the mining town of Chervonohrad in the Oblast of Lviv, where Vladimir Vovk spent his childhood. Vladimir’s parents were both medical professionals, of Ukrainian descent, although the Lviv region changed hands many times over the years. During his early education, Vovk recalls having very few exams, with grades mostly based on oral answers. He did well in school and eventually took first place in the Mathematics Olympiad in Ukraine; he also got a Gold Medal, meaning he was one of the top graduating secondary school students. Perhaps because he was precocious, his math teacher would occupy him in class by giving him copies of a magazine formerly edited by Isaak Kikoin and Andrey Kolmogorov, Kvant, where he learned about physics, mathematics, and engineering—see Figure 18. Vladimir originally attended the Moscow Second Medical Institute (now called the Russian National Research Medical University) studying Biological Cybernetics, but eventually became disillusioned with the program, which had too much of a medical emphasis and imposed requirements to take classes like anatomy and physiology (there were “too many bones with strange Latin names”). Therefore, he sat the entrance exams a second time and restarted school at the Mekh-Mat (faculty of mechanics and mathematics) in Moscow State University. In his third year there, he became the student of Andrey Kolmogorov. This was when the seeds of conformal prediction were first laid. Today, Vladimir Vovk is widely recognized for being the co-inventor of conformal prediction, along with collaborators Alexander Gammerman, Vladimir Vapnik, and others, whose contributions we will soon discuss. First, we will relay some of the historical roots of conformal prediction, along with some oral history related by Vovk that may be forgotten if never written. 

28 

**==> picture [366 x 127] intentionally omitted <==**

**==> picture [103 x 118] intentionally omitted <==**

**==> picture [423 x 14] intentionally omitted <==**

**----- Start of picture text -----**<br>
Vladimir Vovk<br>Figure 18: Pages from the 1976 edition of Kvant magazine.<br>**----- End of picture text -----**<br>


Kolmogorov and Vovk met approximately once a week during his three remaining years as an undergraduate at MSU. At that time, Kolmogorov took an interest in Vovk, and encouraged him to work on difficult mathematical problems. Ultimately, Vovk settled on studying a topic of interest to Kolmogorov: algorithmically random sequences, then known as _collectives_ , and which were modified into _Bernoulli sequences_ by Kolmogorov. 

Work on collectives began at the turn of the 20th century, with Gustav Fechner’s _Kollectivmasslehre_ [49], and was developed significantly by von Mises [50], Abraham Wald [51], Alonzo Church [52], and so on. A long debate ensued among these statisticians as to whether von Mises’ axioms formed a valid foundation for probability, with Jean Ville being a notable opponent [53]. Although the theory of von Mises’ collectives is somewhat defunct, the mathematical ideas generated during this time continue to have a broad impact on statistics, as we will see. More careful historical reviews of the original debate on collectives exist elsewhere [52, 54–56]. We focus on its connection to the development of conformal prediction. 

Kolmogorov’s interest in _Bernoulli sequences_ continued into the 1970s and 1980s, when Vovk was his student. Vovk recalls that, on the way to the train station, Kolmogorov told him (not in these exact words), 

“Look around you; you do not only see infinite sequences. There are finite sequences.” 

Feeling that the finite case was practically important, Kolmogorov extended the idea of collectives via Bernoulli sequences. 

**Definition 1** (Bernoulli sequence, informal) **.** _A deterministic binary sequence of length n with k 1s is Bernoulli if it is a “random” element of the set of all_ � _nk_ � _sequences of the same length and with the same n number of 1s. “Random” is defined as having a Kolmogorov complexity close to the maximum,_ log � _k_ � _._ 

As is typical in the study of random sequences, the underlying object itself is not a sequence of random variables. Rather, Kolmogorov quantified the “typicality” of a sequence via Kolmogorov complexity: he asked how long a program we would need to write in order to distinguish it from other sequences in the same space [57–59]. Vovk’s first work on random sequences modified Kolmogorov’s [60] definition to better reflect the randomness in an event like a coin toss. Vovk discusses the history of Bernoulli sequences, including the important work done by Martin-L¨of and Levin, in the Appendix of [61]. Learning the theory of Bernoulli sequences brought Vovk closer to understanding finite-sample exchangeability and its role in prediction problems. 

We will make a last note about the contributions of the early probabilists before moving to the modern day. The concept of a nonconformity score came from the idea of (local) _randomness deficiency_ . Consider the sequence 

00000000000000000000000000000000000000000000000000000000000000000001 _._ 

With a computer, we could write a very short program to identify the ‘1’ in the sequence, since it is atypical — it has a _large_ randomness deficiency. But to identify any particular ‘0’ in the sequence, we must specify its 

29 

location, because it is so typical — it has a _small_ randomness deficiency. A heuristic understanding suffices here, and we defer the formal definition of randomness deficiency to [62], avoiding the notation of Turing machines and Kolmogorov complexity. When randomness deficiency is large, a point is atypical, just like the scores we discussed in Section 2. These ideas, along with the existing statistical literature on tolerance intervals [63–66] and works related to de Finetti’s theorems on exchangeability [67–72] formed the seedcorn for conformal prediction: the rough notion of collectives eventually became exchangeability, and the idea of randomness deficiency eventually became nonconformity. Furthermore, the early literature on tolerance intervals was quite close mathematically to conformal prediction—indeed, the fact that order statistics of a uniform distribution are Beta distributed was known at the time, and this was used to form prediction regions in high probability, much like [14]; more on this connection is available in Edgar Dobriban’s lecture notes [73]. 

## **Enter Conformal Prediction** 

The framework we now call conformal prediction was hatched by Vladimir Vovk, Alexander Gammerman, Craig Saunders, and Vladimir Vapnik in the years 1996-1999, first using e-values [74] and then with p- values [5, 75]. For decades, Vovk and collaborators developed the theory and applications of conformal prediction. Key moments include: 

- the 2002 proof that in online conformal prediction, the probability of error is independent across time-steps [76]; 

- the 2002 development, along with Harris Papadopoulos and Kostas Proedrou, of split-conformal predictors [2]; 

- Glenn Shafer coins the term “conformal predictor” on December 1, 2003 while writing _Algorithmic Learning in a Random World_ with Vovk [1]. 

- the 2003 development of Venn Predictors [77] (Vovk says this idea came to him on a bus in Germany during the Dagstuhl seminar “Kolmogorov Complexity & Applications”); 

- the 2012 founding of the Symposium on Conformal and Probabilistic Prediction and its Applications (COPA), hosted in Greece by Harris Papadopoulos and colleagues; 

- the 2012 creation of cross-conformal predictors [41] and Venn-Abers predictors [78]; 

- The 2017 invention of conformal predictive distributions [79]. 

_Algorithmic Learning in a Random World_ [1], by Vovk, Gammerman, and Glenn Shafer, contains further perspective on the history described above in the bibliography of Chapter 2 and the main text of Chapter 10. Also, the book’s website links to several dozen technical reports on conformal prediction and related topics. We now help the reader understand some of these key developments. 

Conformal prediction was recently popularized in the United States by the pioneering work of Jing Lei, Larry Wasserman, and colleagues [3, 80–83]. Vovk himself remembers Wasserman’s involvement as a landmark moment in the history of the field. In particular, their general framework for distribution-free predictive inference in regression [83] has been a seminal work. They have also, in the special cases of kernel density estimation and kernel regression, created efficient approximations to full conformal prediction [3, 84]. Jing Lei also created a fast and exact conformalization of the Lasso and elastic net procedures [85]. Another equally important contribution of theirs was to introduce conformal prediction to thousands of researchers, including the authors of this paper, and also Rina Barber, Emmanuel Cand`es, Aaditya Ramdas, Ryan Tibshirani who themselves have made recent fundamental contributions. Some of these we have already touched upon in Section 2, such as adaptive prediction sets, conformalized quantile regression, covariate-shift conformal, and the idea of conformal prediction as indexing nested sets [86]. 

This group also did fundamental work circumscribing the conditions under which distribution-free conditional guarantees can exist [87], building on previous works by Vovk, Lei, and Wasserman that showed for an 

30 

arbitrary continuous distribution, conditional coverage is impossible [3, 14, 83]. More fine-grained analysis of this fact has also recently been done in [88], showing that vanishing-width intervals are achievable if and only if the effective support size of the distribution of _X_ test is smaller than the square of the sample size. 

## **Current Trends** 

We now discuss recent work in conformal prediction and distribution-free uncertainty quantification more generally, providing pointers to topics we did not discuss in earlier sections. Many of the papers we cite here would be great starting points for novel research on distribution-free methods. 

Many recent papers have focused on designing conformal procedures to have good practical performance according to specific desiderata like small set sizes [6], coverage that is approximately balanced across regions of feature space [4, 7, 15, 27, 87, 89], and errors balanced across classes [6, 23, 90, 91]. This usually involves adjusting the conformal score; we gave many examples of such adjustments in Section 2. Good conformal scores can also be trained with data to optimize more complicated desiderata [92]. 

Many statistical extensions to conformal prediction have also emerged. Such extensions include the ideas of risk control [4, 18] and covariate shift [25] that we previously discussed. One important and continual area of work is distribution shift, where our test point has a different distribution from our calibration data. For example, [93] builds a conformal procedure robust to shifts of known _f_ -divergence in the score function, and adaptive conformal prediction [31] forms prediction sets in a data stream where the distribution varies over time in an unknown fashion by constantly re-estimating the conformal quantile. A weighted version of conformal prediction pioneered by [26] provides tools for addressing non-exchangeable data, most notably slowly changing time-series. This same work develops techniques for applying full conformal prediction to asymmetric algorithms. Beyond distribution shift, recent statistical extensions also address topics such as creating reliable conformal prediction intervals for counterfactuals and individual treatment effects [94– 96], covariate-dependent lower bounds on survival times [97], prediction sets that preserve the privacy of the calibration data [98], handling dependent data [99–101], and achieving ‘multivalid’ coverage that is conditionally valid with respect to several possibly overlapping groups [102, 103]. 

Furthermore, prediction sets are not the only important form of distribution-free uncertainty quantification. One alternative form is a _conformal predictive distribution_ , which outputs a probability distribution over the response space _Y_ in a regression problem [79]. Recent work also addresses the issue of calibrating a scalar notion of uncertainty to have probabilistic meaning via histogram binning [104, 105]—this is like a rigorous version of Platt scaling or isotonic regression. The tools from conformal prediction can also be used to identify times when the distribution of data has changed by examining the score function’s behavior on new data points. For example, [24] performs outlier detection using conformal prediction, [61, 106] detect change points in time-series data, [107] tests for covariate shift between two datasets, and [108] tracks the risk of a predictor on a data-stream to identify when harmful changes in its distribution (one that increases the risk) occur. 

Developing better estimators of uncertainty improves the practical effectiveness of conformal prediction. The literature on this topic is too wide to even begin discussing; instead, we point to quantile regression as an example of a fruitful line of work that mingled especially nicely with conformal prediction in Section 2.2. Quantile regression was first proposed in [9] and extended to the locally polynomial case in [109]. Under sufficient regularity, quantile regression converges uniformly to the true quantile function [109–113]. Practical and accessible references for quantile regression have been written by Koenker and collaborators [114, 115]. Active work continues today to analyze the statistical properties of quantile regression and its variants under different conditions, for example in additive models [116] or to improve conditional coverage when the size of the intervals may correlate with miscoverage events [16]. The Handbook of Quantile Regression [115] includes more detail on such topics, and a memoir of quantile regression for the interested reader. Since quantile regression provides intervals with near-conditional coverage asymptotically, the conformalized version inherits this good behavior as well. 

Along with such statistical advances has come a recent wave of practical applications of conformal prediction. Conformal prediction in large-scale deep learning was studied in [4], focusing on image classification. 

31 

One compelling use-case of conformal prediction is speeding up and decreasing the computational cost of the test-time evaluation of complex models [117, 118]. The same researchers pooled information across multiple tasks in a meta-learning setup to form tight prediction sets for few-shot prediction [119]. There is also an earlier line of work, appearing slightly after that of Lei and Wasserman, applying conformal prediction to decision trees [120–122]. Closer to end-users, we are aware of several real applications of conformal prediction. The Washington Post estimated the number of outstanding Democratic and Republican votes in the 2020 United States presidential election using conformal prediction [123]. Early clinical experiments in hospitals underscore the utility of conformal prediction in that setting as well, although real deployments are still to come [124, 125]. Fairness and reliability of algorithmic risk forecasts in the criminal justice system improves (on controlled datasets) when applying conformal prediction [125–127]. Conformal prediction was recently applied to create safe robotic planning algorithms that avoid bumping into objects [128, 129]. Recently a `scikit-learn` compatible open-source library, `MAPIE` , has been developed for constructing conformal prediction intervals. There remains a mountain of future work in these applications of conformal prediction and many others. 

Today, the field of distribution-free uncertainty quantification remains small, but grows rapidly year-onyear. The promulgation of machine learning deployments has caused a reckoning that point predictions are not enough and shown that we still need rigorous statistical inference for reliable decision-making. Many researchers around the world have keyed into this fact and have created new algorithms and software using distribution-free ideas like conformal prediction. These developments are numerous and high-quality, so most reviews are out-of-date. To keep track of what gets released, the reader may want to see the `Awesome Conformal Prediction` repository [130], which provides a frequently-updated list of resources in this area. 

We will end our Gentle Introduction with a personal note to the reader—you can be part of this story too. The infant field of distribution-free uncertainty quantification has ample room for significant technical contributions. Furthermore, the concepts are practical and approachable; they can easily be understood and implemented in code. Thus, we encourage the reader to try their hand at distribution-free uncertainty quantification; there is a lot more to be done! 

## **References** 

- [1] V. Vovk, A. Gammerman, and G. Shafer, _Algorithmic Learning in a Random World_ . Springer, 2005. 

- [2] H. Papadopoulos, K. Proedrou, V. Vovk, and A. Gammerman, “Inductive confidence machines for regression,” in _Machine Learning: European Conference on Machine Learning_ , 2002, pp. 345–356. 

- [3] J. Lei and L. Wasserman, “Distribution-free prediction bands for non-parametric regression,” _Journal of the Royal Statistical Society: Series B: Statistical Methodology_ , pp. 71–96, 2014. 

- [4] A. N. Angelopoulos, S. Bates, J. Malik, and M. I. Jordan, “Uncertainty sets for image classifiers using conformal prediction,” in _International Conference on Learning Representations_ , 2021. 

- [5] V. Vovk, A. Gammerman, and C. Saunders, “Machine-learning applications of algorithmic randomness,” in _International Conference on Machine Learning_ , 1999, pp. 444–453. 

- [6] M. Sadinle, J. Lei, and L. Wasserman, “Least ambiguous set-valued classifiers with bounded error levels,” _Journal of the American Statistical Association_ , vol. 114, pp. 223–234, 2019. 

- [7] Y. Romano, M. Sesia, and E. J. Cand`es, “Classification with valid and adaptive coverage,” _arXiv:2006.02544_ , 2020. 

- [8] Y. Romano, E. Patterson, and E. Cand`es, “Conformalized quantile regression,” in _Advances in Neural Information Processing Systems_ , vol. 32, 2019, pp. 3543–3553. 

- [9] R. Koenker and G. Bassett Jr, “Regression quantiles,” _Econometrica: Journal of the Econometric Society_ , vol. 46, no. 1, pp. 33–50, 1978. 

- [10] A. N. Angelopoulos, A. P. Kohli, S. Bates, M. I. Jordan, J. Malik, T. Alshaabi, S. Upadhyayula, and Y. Romano, “Image-to-image regression with distribution-free uncertainty quantification and applications in imaging,” _arXiv preprint arXiv:2202.05265_ , 2022. 

32 

- [11] P. Hoff, “Bayes-optimal prediction with frequentist coverage control,” _arXiv:2105.14045_ , 2021. 

- [12] L. Wasserman, “Frasian inference,” _Statistical Science_ , vol. 26, no. 3, pp. 322–325, 2011. 

- [13] T. Melluish, C. Saunders, I. Nouretdinov, and V. Vovk, “Comparing the bayes and typicalness frameworks,” in _European Conference on Machine Learning_ , Springer, 2001, pp. 360–371. 

- [14] V. Vovk, “Conditional validity of inductive conformal predictors,” in _Proceedings of the Asian Conference on Machine Learning_ , vol. 25, 2012, pp. 475–490. 

- [15] M. Cauchois, S. Gupta, and J. Duchi, “Knowing what you know: Valid and validated confidence sets in multiclass and multilabel prediction,” _arXiv:2004.10181_ , 2020. 

- [16] S. Feldman, S. Bates, and Y. Romano, “Improving conditional coverage via orthogonal quantile regression,” in _Advances in Neural Information Processing Systems_ , 2021. 

- [17] A. N. Angelopoulos, S. Bates, A. Fisch, L. Lei, and T. Schuster, “Conformal risk control,” _arXiv preprint arXiv:2208.02814_ , 2022. 

- [18] A. N. Angelopoulos, S. Bates, E. J. Cand`es, M. I. Jordan, and L. Lei, “Learn then test: Calibrating predictive algorithms to achieve risk control,” _arXiv:2110.01052_ , 2021. 

- [19] M. A. Pimentel, D. A. Clifton, L. Clifton, and L. Tarassenko, “A review of novelty detection,” _Signal Processing_ , vol. 99, pp. 215–249, 2014. 

- [20] R. A. Fisher, “Design of experiments,” _British Medical Journal_ , vol. 1, no. 3923, p. 554, 1936. 

- [21] E. J. Pitman, “Significance tests which may be applied to samples from any populations,” _Supplement to the Journal of the Royal Statistical Society_ , vol. 4, no. 1, pp. 119–130, 1937. 

- [22] V. Vovk, I. Nouretdinov, and A. Gammerman, “Testing exchangeability on-line,” in _Proceedings of the 20th International Conference on Machine Learning (ICML-03)_ , 2003, pp. 768–775. 

- [23] L. Guan and R. Tibshirani, “Prediction and outlier detection in classification problems,” _arXiv:1905.04396_ , 2019. 

- [24] S. Bates, E. Cand`es, L. Lei, Y. Romano, and M. Sesia, “Testing for outliers with conformal p-values,” _arXiv:2104.08279_ , 2021. 

- [25] R. J. Tibshirani, R. Foygel Barber, E. Candes, and A. Ramdas, “Conformal prediction under covariate shift,” in _Advances in Neural Information Processing Systems 32_ , 2019, pp. 2530–2540. 

- [26] R. F. Barber, E. J. Candes, A. Ramdas, and R. J. Tibshirani, “Conformal prediction beyond exchangeability,” _arXiv:2202.13415_ , 2022. 

- [27] L. Guan, “Conformal prediction with localization,” _arXiv:1908.08558_ , 2020. 

- [28] T.-Y. Lin, M. Maire, S. Belongie, J. Hays, P. Perona, D. Ramanan, P. Doll´ar, and C. L. Zitnick, “Microsoft coco: Common objects in context,” in _European conference on computer vision_ , Springer, 2014, pp. 740–755. 

- [29] A. Malinin, N. Band, G. Chesnokov, Y. Gal, M. J. Gales, A. Noskov, A. Ploskonosov, L. Prokhorenkova, I. Provilkov, V. Raina, _et al._ , “Shifts: A dataset of real distributional shift across multiple large-scale tasks,” _arXiv preprint arXiv:2107.07455_ , 2021. 

- [30] A. V. Dorogush, V. Ershov, and A. Gulin, “Catboost: Gradient boosting with categorical features support,” _arXiv preprint arXiv:1810.11363_ , 2018. 

- [31] I. Gibbs and E. Cand`es, “Adaptive conformal inference under distribution shift,” _arXiv:2106.00170_ , 2021. 

- [32] M. Zaffran, O. F´eron, Y. Goude, J. Josse, and A. Dieuleveut, “Adaptive conformal predictions for time series,” in _International Conference on Machine Learning_ , PMLR, 2022, pp. 25 834–25 866. 

- [33] I. Gibbs and E. Cand`es, “Conformal inference for online prediction with arbitrary distribution shifts,” _arXiv preprint arXiv:2208.08401_ , 2022. 

- [34] C. Xu and Y. Xie, “Conformal prediction interval for dynamic time-series,” in _International Conference on Machine Learning_ , PMLR, 2021, pp. 11 559–11 569. 

33 

- [35] L. Hanu and Unitary team, _Detoxify_ , Github. https://github.com/unitaryai/detoxify, 2020. 

- [36] J. Devlin, M.-W. Chang, K. Lee, and K. Toutanova, “Bert: Pre-training of deep bidirectional transformers for language understanding,” _arXiv preprint arXiv:1810.04805_ , 2018. 

- [37] P. W. Koh, S. Sagawa, H. Marklund, S. M. Xie, M. Zhang, A. Balsubramani, W. Hu, M. Yasunaga, R. L. Phillips, I. Gao, _et al._ , “Wilds: A benchmark of in-the-wild distribution shifts,” in _International Conference on Machine Learning_ , PMLR, 2021, pp. 5637–5664. 

- [38] G. Shafer and V. Vovk, “A tutorial on conformal prediction,” _Journal of Machine Learning Research_ , vol. 9, no. Mar, pp. 371–421, 2008. 

- [39] E. Ndiaye and I. Takeuchi, “Computing full conformal prediction set with approximate homotopy,” in _Advances in Neural Information Processing Systems_ , 2019. 

- [40] E. Ndiaye and I. Takeuchi, “Root-finding approaches for computing conformal prediction set,” _Machine Learning_ , 2022. 

- [41] V. Vovk, “Cross-conformal predictors,” _Annals of Mathematics and Artificial Intelligence_ , vol. 74, no. 1-2, pp. 9–28, 2015. 

- [42] R. F. Barber, E. J. Candes, A. Ramdas, and R. J. Tibshirani, “Predictive inference with the jackknife+,” _The Annals of Statistics_ , vol. 49, no. 1, pp. 486–507, 2021. 

- [43] E. Chung and J. P. Romano, “Exact and asymptotically robust permutation tests,” _The Annals of Statistics_ , vol. 41, no. 2, pp. 484–507, 2013. 

- [44] H. B. Mann and D. R. Whitney, “On a test of whether one of two random variables is stochastically larger than the other,” _The Annals of Mathematical Statistics_ , pp. 50–60, 1947. 

- [45] E. L. Lehmann, “The power of rank tests,” _The Annals of Mathematical Statistics_ , pp. 23–43, 1953. 

- [46] Z. Sidak, P. K. Sen, and J. Hajek, _Theory of rank tests_ . Elsevier, 1999. 

- [47] B. Efron and R. J. Tibshirani, _An introduction to the bootstrap_ . CRC press, 1994. 

- [48] S. Chatterjee and P. Qiu, “Distribution-free cumulative sum control charts using bootstrap-based control limits,” _The Annals of Applied Statistics_ , vol. 3, no. 1, pp. 349–369, 2009. 

- [49] G. T. Fechner, _Kollektivmasslehre_ . Engelmann, 1897. 

- [50] R. von Mises, “Grundlagen der wahrscheinlichkeitsrechnung,” _Mathematische Zeitschrift_ , vol. 5, no. 1, pp. 52–99, 1919. 

- [51] A. Wald, “Die widerspruchfreiheit des kollectivbegriffes der wahrscheinlichkeitsrechnung,” _Ergebnisse Eines Mathematischen Kolloquiums_ , vol. 8, no. 38-72, p. 37, 1937. 

- [52] A. Church, “On the concept of a random sequence,” _Bulletin of the American Mathematical Society_ , vol. 46, no. 2, pp. 130–135, 1940. 

- [53] J. Ville, “Etude critique de la notion de collectif,” _Bull. Amer. Math. Soc_ , vol. 45, no. 11, p. 824, 1939. 

- [54] G. Shafer and V. Vovk, “The sources of Kolmogorov’s Grundbegriffe,” _Statistical Science_ , vol. 21, no. 1, pp. 70–98, 2006. 

- [55] V. Vovk, “Kolmogorov’s complexity conception of probability,” _Synthese Library_ , pp. 51–70, 2001. 

- [56] C. P. Porter, “Kolmogorov on the role of randomness in probability theory,” _Mathematical Structures in Computer Science_ , vol. 24, no. 3, 2014. 

- [57] A. N. Kolmogorov, “Three approaches to the quantitative definition of information,” _Problems of Information Transmission_ , vol. 1, no. 1, pp. 1–7, 1965. 

- [58] A. Kolmogorov, “Logical basis for information theory and probability theory,” _IEEE Transactions on Information Theory_ , vol. 14, no. 5, pp. 662–664, 1968. 

- [59] A. N. Kolmogorov, “Combinatorial foundations of information theory and the calculus of probabilities,” _Russian Mathematical Surveys_ , vol. 38, no. 4, pp. 29–40, 1983. 

34 

- [60] V. G. Vovk, “On the concept of the Bernoulli property,” _Russian Mathematical Surveys_ , vol. 41, no. 1, p. 247, 1986. 

- [61] V. Vovk, “Testing randomness online,” _Statistical Science_ , vol. 36, no. 4, pp. 595–611, 2021. 

- [62] F. Mota, S. Aaronson, L. Antunes, and A. Souto, “Sophistication as randomness deficiency,” in _International Workshop on Descriptional Complexity of Formal Systems_ , Springer, 2013, pp. 172– 181. 

- [63] S. S. Wilks, “Determination of sample sizes for setting tolerance limits,” _Annals of Mathematical Statistics_ , vol. 12, no. 1, pp. 91–96, 1941. 

- [64] ——, “Statistical prediction with special reference to the problem of tolerance limits,” _Annals of Mathematical Statistics_ , vol. 13, no. 4, pp. 400–409, 1942. 

- [65] A. Wald, “An extension of Wilks’ method for setting tolerance limits,” _Annals of Mathematical Statistics_ , vol. 14, no. 1, pp. 45–55, 1943. 

- [66] J. W. Tukey, “Non-parametric estimation II. Statistically equivalent blocks and tolerance regions–the continuous case,” _Annals of Mathematical Statistics_ , vol. 18, no. 4, pp. 529–539, 1947. 

- [67] P. Diaconis and D. Freedman, “Finite exchangeable sequences,” _The Annals of Probability_ , pp. 745– 764, 1980. 

- [68] D. J. Aldous, “Exchangeability and related topics,” in _Ecole[´] d’Et´e[´] de Probabilit´es de Saint-Flour XIII—1983_ , 1985, pp. 1–198. 

- [69] B. De Finetti, “Funzione caratteristica di un fenomeno aleatorio,” in _Atti del Congresso Internazionale dei Matematici: Bologna del 3 al 10 de Settembre di 1928_ , 1929, pp. 179–190. 

- [70] D. A. Freedman, “Bernard Friedman’s urn,” _The Annals of Mathematical Statistics_ , pp. 956–970, 1965. 

- [71] E. Hewitt and L. J. Savage, “Symmetric measures on Cartesian products,” _Transactions of the American Mathematical Society_ , vol. 80, no. 2, pp. 470–501, 1955. 

- [72] J. F. Kingman, “Uses of exchangeability,” _The Annals of Probability_ , vol. 6, no. 2, pp. 183–197, 1978. 

- [73] E. Dobriban, _Topics in Modern Statistical Learning (STAT 991, UPenn, 2022 Spring)_ , Dec. 2022. 

- [74] A. Gammerman, V. Vovk, and V. Vapnik, “Learning by transduction,” _Proceedings of the Fourteenth Conference on Uncertainty in Artificial Intelligence_ , vol. 14, pp. 148–155, 1998. 

- [75] C. Saunders, A. Gammerman, and V. Vovk, “Transduction with confidence and credibility,” 1999. 

- [76] V. Vovk, “On-line confidence machines are well-calibrated,” in _The 43rd Annual IEEE Symposium on Foundations of Computer Science_ , IEEE, 2002, pp. 187–196. 

- [77] V. Vovk, G. Shafer, and I. Nouretdinov, “Self-calibrating probability forecasting.,” in _Neural Information Processing Systems_ , 2003, pp. 1133–1140. 

- [78] V. Vovk and I. Petej, “Venn-Abers predictors,” _arXiv:1211.0025_ , 2012. 

- [79] V. Vovk, J. Shen, V. Manokhin, and M.-g. Xie, “Nonparametric predictive distributions based on conformal prediction,” _Machine Learning_ , pp. 1–30, 2017. 

- [80] J. Lei, J. Robins, and L. Wasserman, “Efficient nonparametric conformal prediction regions,” _arXiv:1111.1418_ , 2011. 

- [81] ——, “Distribution-free prediction sets,” _Journal of the American Statistical Association_ , vol. 108, no. 501, pp. 278–287, 2013. 

- [82] B. P´oczos, A. Singh, A. Rinaldo, and L. Wasserman, “Distribution-free distribution regression,” in _Artificial Intelligence and Statistics_ , PMLR, 2013, pp. 507–515. 

- [83] J. Lei, M. G’Sell, A. Rinaldo, R. J. Tibshirani, and L. Wasserman, “Distribution-free predictive inference for regression,” _Journal of the American Statistical Association_ , vol. 113, no. 523, pp. 1094– 1111, 2018. 

- [84] J. Lei, A. Rinaldo, and L. Wasserman, “A conformal prediction approach to explore functional data,” _Annals of Mathematics and Artificial Intelligence_ , vol. 74, pp. 29–43, 2015. 

35 

- [85] J. Lei, “Fast exact conformalization of the lasso using piecewise linear homotopy,” _Biometrika_ , vol. 106, no. 4, pp. 749–764, 2019. 

- [86] C. Gupta, A. K. Kuchibhotla, and A. Ramdas, “Nested conformal prediction and quantile out-of-bag ensemble methods,” _Pattern Recognition_ , p. 108 496, 2021. 

- [87] R. Foygel Barber, E. J. Candes, A. Ramdas, and R. J. Tibshirani, “The limits of distribution-free conditional predictive inference,” _Information and Inference: A Journal of the IMA_ , vol. 10, no. 2, pp. 455–482, 2021. 

- [88] Y. Lee and R. F. Barber, “Distribution-free inference for regression: Discrete, continuous, and in between,” _arXiv:2105.14075_ , 2021. 

- [89] R. Izbicki, G. Shimizu, and R. Stern, “Flexible distribution-free conditional predictive bands using density estimators,” in _Proceedings of Machine Learning Research_ , vol. 108, PMLR, 2020, pp. 3068– 3077. 

- [90] J. Lei, “Classification with confidence,” _Biometrika_ , vol. 101, no. 4, pp. 755–769, Oct. 2014. 

- [91] Y. Hechtlinger, B. Poczos, and L. Wasserman, “Cautious deep learning,” _arXiv:1805.09460_ , 2018. 

- [92] D. Stutz, K. D. Dvijotham, A. T. Cemgil, and A. Doucet, “Learning optimal conformal classifiers,” in _International Conference on Learning Representations_ , 2022. 

- [93] M. Cauchois, S. Gupta, A. Ali, and J. C. Duchi, “Robust validation: Confident predictions even when distributions shift,” _arXiv:2008.04267_ , 2020. 

- [94] L. Lei and E. J. Cand`es, “Conformal inference of counterfactuals and individual treatment effects,” _arXiv:2006.06138_ , 2020. 

- [95] M. Yin, C. Shi, Y. Wang, and D. M. Blei, “Conformal sensitivity analysis for individual treatment effects,” _arXiv:2112.03493_ , 2021. 

- [96] V. Chernozhukov, K. W¨uthrich, and Y. Zhu, “An exact and robust conformal inference method for counterfactual and synthetic controls,” _Journal of the American Statistical Association_ , pp. 1–16, 2021. 

- [97] E. J. Cand`es, L. Lei, and Z. Ren, “Conformalized survival analysis,” _arXiv:2103.09763_ , 2021. 

- [98] A. N. Angelopoulos, S. Bates, T. Zrnic, and M. I. Jordan, “Private prediction sets,” _arXiv:2102.06202_ , 2021. 

- [99] V. Chernozhukov, K. W¨uthrich, and Z. Yinchu, “Exact and robust conformal inference methods for predictive machine learning with dependent data,” in _Conference On Learning Theory_ , PMLR, 2018, pp. 732–749. 

- [100] R. Dunn, L. Wasserman, and A. Ramdas, “Distribution-free prediction sets with random effects,” _arXiv:1809.07441_ , 2018. 

- [101] R. I. Oliveira, P. Orenstein, T. Ramos, and J. V. Romano, “Split conformal prediction for dependent data,” _arXiv:2203.15885_ , 2022. 

- [102] O. Bastani, V. Gupta, C. Jung, G. Noarov, R. Ramalingam, and A. Roth, “Practical adversarial multivalid conformal prediction,” in _Advances in Neural Information Processing Systems_ , A. H. Oh, A. Agarwal, D. Belgrave, and K. Cho, Eds., 2022. 

- [103] C. Jung, G. Noarov, R. Ramalingam, and A. Roth, “Batch multivalid conformal prediction,” _arXiv preprint arXiv:2209.15145_ , 2022. 

- [104] C. Gupta and A. Ramdas, “Distribution-free calibration guarantees for histogram binning without sample splitting,” in _International Conference on Machine Learning_ , vol. 139, 2021, pp. 3942–3952. 

- [105] S. Park, S. Li, O. Bastani, and I. Lee, “PAC confidence predictions for deep neural network classifiers,” in _International Conference on Learning Representations_ , 2021. 

- [106] D. Volkhonskiy, E. Burnaev, I. Nouretdinov, A. Gammerman, and V. Vovk, “Inductive conformal martingales for change-point detection,” in _Conformal and Probabilistic Prediction and Applications_ , PMLR, 2017, pp. 132–153. 

36 

- [107] X. Hu and J. Lei, “A distribution-free test of covariate shift using conformal prediction,” _arXiv:2010.07147_ , 2020. 

- [108] A. Podkopaev and A. Ramdas, “Tracking the risk of a deployed model and detecting harmful distribution shifts,” _arXiv:2110.06177_ , 2021. 

- [109] P. Chaudhuri, “Global nonparametric estimation of conditional quantile functions and their derivatives,” _Journal of Multivariate Analysis_ , vol. 39, no. 2, pp. 246–269, 1991. 

- [110] I. Steinwart and A. Christmann, “Estimating conditional quantiles with the help of the pinball loss,” _Bernoulli_ , vol. 17, no. 1, pp. 211–225, 2011. 

- [111] I. Takeuchi, Q. V. Le, T. D. Sears, and A. J. Smola, “Nonparametric quantile estimation,” _Journal of Machine Learning Research_ , vol. 7, pp. 1231–1264, 2006. 

- [112] K. Q. Zhou, S. L. Portnoy, _et al._ , “Direct use of regression quantiles to construct confidence sets in linear models,” _The Annals of Statistics_ , vol. 24, no. 1, pp. 287–306, 1996. 

- [113] K. Q. Zhou and S. L. Portnoy, “Statistical inference on heteroscedastic models based on regression quantiles,” _Journal of Nonparametric Statistics_ , vol. 9, no. 3, pp. 239–260, 1998. 

- [114] R. Koenker, _Quantile Regression_ . Cambridge University Press, 2005. 

- [115] R. Koenker, V. Chernozhukov, X. He, and L. Peng, “Handbook of quantile regression,” 2018. 

- [116] R. Koenker, “Additive models for quantile regression: Model selection and confidence bandaids,” _Brazilian Journal of Probability and Statistics_ , vol. 25, no. 3, pp. 239–262, 2011. 

- [117] A. Fisch, T. Schuster, T. S. Jaakkola, and R. Barzilay, “Efficient conformal prediction via cascaded inference with expanded admission,” in _International Conference on Learning Representations_ , 2021. 

- [118] T. Schuster, A. Fisch, T. Jaakkola, and R. Barzilay, “Consistent accelerated inference via confident adaptive transformers,” _Empirical Methods in Natural Language Processing_ , 2021. 

- [119] A. Fisch, T. Schuster, T. Jaakkola, and D. Barzilay, “Few-shot conformal prediction with auxiliary tasks,” in _International Conference on Machine Learning_ , vol. 139, 2021, pp. 3329–3339. 

- [120] U. Johansson, H. Bostr¨om, T. L¨ofstr¨om, and H. Linusson, “Regression conformal prediction with random forests,” _Machine learning_ , vol. 97, no. 1, pp. 155–176, 2014. 

- [121] H. Linusson, U. Norinder, H. Bostr¨om, U. Johansson, and T. L¨ofstr¨om, “On the calibration of aggregated conformal predictors,” in _Conformal and probabilistic prediction and applications_ , PMLR, 2017, pp. 154–173. 

- [122] H. Bostr¨om, H. Linusson, T. L¨ofstr¨om, and U. Johansson, “Accelerating difficulty estimation for conformal regression forests,” _Annals of Mathematics and Artificial Intelligence_ , vol. 81, no. 1, pp. 125– 144, 2017. 

- [123] J. Cherian and L. Bronner, “How the Washington Post estimates outstanding votes for the 2020 presidential election,” _Washington Post_ , 2021, https://s3.us-east-1.amazonaws.com/elex-models-prod/2020general/write-up/election ~~m~~ odel ~~w~~ riteup.pdf. 

- [124] C. Lu and J. Kalpathy-Cramer, “Distribution-free federated learning with conformal predictions,” _arXiv:2110.07661_ , 2021. 

- [125] C. Lu, A. Lemay, K. Chang, K. Hoebel, and J. Kalpathy-Cramer, “Fair conformal predictors for applications in medical imaging,” _arXiv:2109.04392_ , 2021. 

- [126] Y. Romano, R. F. Barber, C. Sabatti, and E. Cand`es, “With malice toward none: Assessing uncertainty via equalized coverage,” _Harvard Data Science Review_ , vol. 2, no. 2, Apr. 30, 2020. 

- [127] A. K. Kuchibhotla and R. A. Berk, “Nested conformal prediction sets for classification with applications to probation data,” _arXiv:2104.09358_ , 2021. 

- [128] L. Lindemann, M. Cleaveland, G. Shim, and G. J. Pappas, “Safe planning in dynamic environments using conformal prediction,” _arXiv preprint arXiv:2210.10254_ , 2022. 

- [129] A. Dixit, L. Lindemann, M. Cleaveland, S. Wei, G. J. Pappas, and J. W. Burdick, “Adaptive conformal prediction for motion planning among dynamic agents,” _arXiv preprint arXiv:2212.00278_ , 2022. 

37 

- [130] V. Manokhin, _Awesome Conformal Prediction_ , version v1.0.0, Apr. 2022. 

- [131] S. Bates, A. Angelopoulos, L. Lei, J. Malik, and M. Jordan, “Distribution-free, risk-controlling prediction sets,” _Journal of the Association for Computing Machinery_ , vol. 68, no. 6, Sep. 2021. 

- [132] F. Bretz, W. Maurer, W. Brannath, and M. Posch, “A graphical approach to sequentially rejective multiple test procedures,” _Statistics in Medicine_ , vol. 28, no. 4, pp. 586–604, 2009. 

38 

**==> picture [469 x 158] intentionally omitted <==**

_**Figure 19: Object detection with simultaneous distribution-free guarantees** on the expected intersection-over-union, recall, and coverage rate._ 

## **A Distribution-Free Control of General Risks** 

For many prediction tasks, the relevant notion of reliability is not coverage. Indeed, many applications have problem-specific performance metrics—from false-discovery rate to fairness—that directly encode the soundness of a prediction. In Section 4.3, we saw how to control the expectation of monotone loss functions using conformal risk control. Here, we generalize further to control _any_ risk and multiple risks in a distribution-free way without retraining the model. As an example, in instance segmentation, we are given an image and asked to identify all objects in the image, segment them, and classify them. All three of these sub-tasks have their own risks: recall, _intersection-over-union_ (IOU), and coverage respectively. These risks can be automatically controlled using distribution-free statistics, as we preview in Figure 19. 

We first re-introduce the theory of risk control below, then give a list of illustrative examples. As in conformal risk control, we start with a pretrained model _f_[ˆ] . The model also has a _parameter λ_ , which we are free to choose. We use _f_[ˆ] ( _x_ ) and _λ_ to form our prediction, _Tλ_ ( _x_ ), which may be a set or some other object. For example, when performing regression, _λ_ could threshold the estimated probability density, as below. 

We then define a notion of risk _R_ ( _λ_ ). The risk function measures the quality of _Tλ_ according to the user. The goal of risk control is to use our calibration set to pick a parameter _λ_[ˆ] so that the risk is small with high probability. In formal terms, for a user-defined _risk tolerance α_ and _error rate δ_ , we seek to ensure 

**==> picture [285 x 19] intentionally omitted <==**

where the probability is taken over the calibration data used to pick _λ_[ˆ] . Note that this guarantee is highprobability, unlike that in Section 4.3, which is in expectation. We will soon introduce a distribution-free technique called _Learn then Test_ (LTT) for finding _λ_[ˆ] that satisfy (17). Below we include two example applications of risk control which would be impossible with conformal prediction and conformal risk control. 

- _Multi-label Classification with FDR Control:_ In this setting, _X_ test is an image and _Y_ test is a subset of _K_ classes contained in the image. Our model _f_[ˆ] gives us the probability each of the _K_ classes is contained in the image. We will include a class in our estimate of _y_ if _f_[ˆ] _k > λ_ — i.e., the parameter 

39 

_λ_ thresholds the estimated probabilities. We seek to find the _λ_[ˆ] s that guarantees our predicted set of labels is sufficiently reliable as measured by the _false-discovery rate_ (FDR) risk _R_ ( _λ_[ˆ] ). 

- _Simultaneous Guarantees on OOD Detection and Coverage:_ For each input _X_ test with true class _Y_ test, we want to decide if it is out-of-distribution. If so, we will flag it as such. Otherwise, we want to output a prediction set that contains the true class with 90% probability. In this case, we have two models: OOD( _x_ ), which tells us how OOD the input is, and _f_[ˆ] ( _x_ ), which gives the estimated probability that the input comes from each of _K_ classes. In this case, _λ_ has two coordinates, and we also have two risks. The first coordinate _λ_ 1 tells us where to threshold OOD( _x_ ) such that the fraction of false alarms _R_ 1 is controlled. The second coordinate _λ_ 2 tells us how many classes to include in the prediction set to control the miscoverage _R_ 2 among points identified as in-distribution. We will find _λ_[ˆ] s that control both _R_ 1( _λ_[ˆ] ) and _R_ 2( _λ_[ˆ] ) jointly. 

We will describe each of these examples in detail in Section B. Many more worked examples, including the object detection example in Figure 19, are available in the cited literature on risk control [18, 131]. First, however, we will introduce the general method of risk control via Learn then Test. 

## **A.1 Instructions for Learn then Test** 

First, we will describe the formal setting of risk control. We introduce notation and the risk-control property in Definition 2. Then, we describe the calibration algorithm. 

## **Formal notation for error control** 

Let ( _Xi, Yi_ ) _i_ =1 _,...,n_ be an independent and identically distributed (i.i.d.) set of variables, where the features _Xi_ take values in _X_ and the responses _Yi_ take values in _Y_ . The researcher starts with a pre-trained predictive model _f_[ˆ] . We show how to subsequently create predictors from _f_[ˆ] that control a risk, regardless of the quality of the initial model or the distribution of the data. 

Next, let _Tλ_ : _X →Y[′]_ be a function with parameter _λ_ that maps a feature to a prediction ( _Y[′]_ can be any space, including the space of responses _Y_ or prediction sets 2 _[Y]_ ). This function _Tλ_ would typically be constructed from the predictive model, _f_[ˆ] , as in our earlier regression example. We further assume _λ_ takes values in a (possibly multidimensional) discrete set Λ. If Λ is not naturally discrete, we usually discretize it finely. For example, Λ could be the set _{_ 0 _,_ 0 _._ 001 _,_ 0 _._ 002 _, ...,_ 0 _._ 999 _,_ 1 _}_ . 

We then allow the user to choose a _risk_ for the predictor _Tλ_ . This risk can be any function of _Tλ_ , but often we take the risk function to be the expected value of a _loss function_ , 

**==> picture [308 x 38] intentionally omitted <==**

The loss function is a deterministic function that is high when _Tλ_ ( _X_ test) does badly at predicting _Y_ test. The risk then averages this loss over the distribution of ( _X_ test _, Y_ test). For example, taking 

**==> picture [288 x 13] intentionally omitted <==**

gives us the familiar case of controlling miscoverage. 

To aid the reader, we point out some facts about (18) that may not be obvious. The input _Tλ_ to the risk is a function; this makes the risk a _functional_ (a function of a function). When we plug _Tλ_ into the risk, we take an expectation of the loss over the randomness in a single test point. At the end of the process, for a deterministic _λ_ , we get a deterministic scalar _R_ ( _Tλ_ ). Henceforth, for ease of notation, we abbreviate this number as _R_ ( _λ_ ) := _R_ ( _Tλ_ ). 

Our goal is control the risk in the following sense: 

40 

**Definition 2** (Risk control) **.** _Let λ_[ˆ] _be a random variable taking values in_ Λ _(i.e., the output of an algorithm atrunleaston the_ 1 _−calibrationδ, we havedata).R_ � _λ_ ˆ� _≤Weα.say that Tλ_ ˆ _is a_ ( _α, δ_ )-risk-controlling prediction _(RCP) if, with probability_ 

In Definition 2, we plug in a _random parameter λ_[ˆ] which is chosen based on our calibration data; therefore, _R_ ( _λ_[ˆ] ) is random even though the risk is a deterministic function. The high-probability portion of Definition 2 therefore says that _λ_[ˆ] can only violate risk control if we choose a bad calibration set; this happens with probability at most _δ_ . The distribution of the risk over many resamplings of the calibration data should therefore look as below. 

**==> picture [172 x 86] intentionally omitted <==**

**----- Start of picture text -----**<br>
α<br>δ<br>risk<br>#<br>**----- End of picture text -----**<br>


41 

## **The Learn then Test procedure** 

Recalling Definition 2, our goal is to find a set function whose risk is less than some user-specified threshold _α_ . To do this, we search across the collection of functions _{Tλ}λ∈_ Λ and estimate their risk on the calibration data ( _X_ 1 _, Y_ 1) _, . . . ,_ ( _Xn, Yn_ ). The output of the procedure will be a set of _λ_ values which are all guaranteed to control the risk, Λ[�] _⊆_ Λ. The Learn then Test procedure is outlined below. 

1. For each _λ ∈_ Λ, associate the null hypothesis _Hλ_ : _R_ ( _λ_ ) _> α_ . Notice that _rejecting_ the _Hλ_ means you selected _λ_ as a point where the risk is controlled. Here we denote each null with a blue dot; the yellow dot is highlighted, so we can keep track of it as we explain the procedure. 

**==> picture [294 x 26] intentionally omitted <==**

0.0 0.5 1.0 

2. For each null hypothesis, compute a p-value using a concentration inequality. For example, Hoeffding’s inequality yields _pλ_ = _e[−]_[2] _[n]_[(] _[α][−] R_[�] ( _λ_ ))[2] +, where _R_ �( _λ_ ) = _n_[1] � _n L_ ( _Tλ_ ( _Xi_ ) _, Yi_ ). We remind the reader what a _i_ =1 

p-value is, why it is relevant to risk control, and point to references with stronger p-values in A.1.1. 

**==> picture [454 x 150] intentionally omitted <==**

**----- Start of picture text -----**<br>
1.0 1.0<br>0.5 0.5<br>0.38 [:][ R][(0.38) >]<br>0.38 [:][ R][(0.38) >]<br>/N<br>0.0 0.0<br>0.0 0.5 1.0 0.0 0.5 1.0<br>)<br>( p<br>R<br>**----- End of picture text -----**<br>


3. Return Λ[�] = _A_ � _{pλ}λ∈_ Λ�, where _A_ is an algorithm that controls the familywise-error rate (FWER). For example, the Bonferroni correction yields Λ =[�] � _λ_ : _pλ < |_ Λ _δ |_ �. We define the FWER and preview ways to design good FWER-controlling procedures in Section A.1.2. The nulls with red crosses through them below have been rejected by the procedure; i.e., they all control the risk with high probability. 

0.0 0.5 1.0 

By following the above procedure, we get the statistical guarantee in Theorem A.1. 

**Theorem A.1.** _The_ Λ[�] _returned by the Learn then Test procedure satisfies_ 

**==> picture [128 x 31] intentionally omitted <==**

_Thus, selecting any λ_[ˆ] _∈_ Λ[�] _, Tλ_ ˆ _is an_ ( _α, δ_ ) _-RCP._ 

The LTT procedure decomposes risk control into two subproblems: computing p-values and combining them with multiple testing. We will now take a closer look at each of these subproblems. 

42 

```
#ImplementationofLTT.AssumeaccesstoX,Ywheren=X.shape[0]=Y.shape[0]
lambdas=torch.linspace(0,1,N)#CommonlychooseN=1000
losses=torch.zeros((n,N))#Computethelossfunctionnext
for(i,j)in[(i,j)foriinrange(n)forjinrange(N)]:
prediction_set=T(X[i],lambdas[j])#T()isproblemdepemdent
losses[i,j]=get_loss(prediction_set,Y[i])#Lossisproblemdependent
risk=losses.mean(dim=0)
pvals=torch.exp(-2*n*(torch.relu(alpha-risk)**2))#Oranyp-value
lambda_hat=lambdas[pvals<delta/lambdas.shape[0]]#OranyFWER-controllingalgorithm
```

## _**Figure 20: PyTorch code for running Learn then Test.**_ 

## **A.1.1 Crash Course on Generating p-values** 

**What is a p-value, and why is it related to risk control?** In Step 1 of the LTT procedure, we associated a null hypothesis _Hλ_ to every _λ ∈_ Λ. When the null hypothesis at _λ_ holds, the risk is _not_ controlled for that value of the parameter. In this reframing, our task is to automatically identify points _λ_ where the null hypothesis does not hold—i.e., to _reject the null hypotheses_ for some subset of _λ_ such that _R_ ( _λ_ ) _≤ α_ . The process of accepting or rejecting a null hypothesis is called _hypothesis testing_ . 

Rejecting the null hypothesis _Hλ →_ the risk _is_ controlled at _λ_ . Accepting the null hypothesis _Hλ →_ the risk _is not_ controlled at _λ_ . 

In order to reject a null hypothesis, we need to have empirical evidence that at _λ_ , the risk is controlled. We use our calibration data to summarize this information in the form of a _p-value pλ_ . A p-value must satisfy the following condition, which we sometimes refer to as _validity_ or _super-uniformity_ , 

**==> picture [126 x 11] intentionally omitted <==**

where P _Hλ_ refers to the probability under the null hypothesis. Parsing the super-uniformity condition carefully tells us that when _pλ_ is low, there is evidence against the null hypothesis _Hλ_ . In other words, for a particular _λ_ , we can reject _Hλ_ if _pλ <_ 5% and expect to be wrong no more than 5% of the time. This process is called _testing the hypothesis at level δ_ , where in the previous sentence, _δ_ = 5%. 

**==> picture [454 x 150] intentionally omitted <==**

**----- Start of picture text -----**<br>
PDFs of p-values CDFs of p-values<br>1.0 uniform p-value<br>super-uniform p-value<br>0.5<br>0.0<br>0.0 0.5 1.0 0.0 0.5 1.0<br>**----- End of picture text -----**<br>


One of the key ingredients in Learn then Test is a p-value with distribution-free validity: it is valid under without assumptions on the data distribution. For example, when working with risk functions that take values in [0 _,_ 1]—like coverage, IOU, FDR, and so on—the easiest choice of p-value is based on Hoeffding’s inequality: 

**==> picture [120 x 20] intentionally omitted <==**

43 

More powerful p-values based on tighter concentration bounds are included in [18]. In particular, many of the practical examples in that reference use a stronger p-value called the _Hoeffding-Bentkus_ (HB) p-value, 

**==> picture [290 x 47] intentionally omitted <==**

Note that any valid p-value will work—it is fine for the reader to keep _p_[Hoeffding] _λ_ in mind for the rest of this manuscript, with the understanding that more powerful choices are available. 

## **A.1.2 Crash Course on Familywise-Error Rate Algorithms** 

If we only had one hypothesis _Hλ_ , we could simply test it at level _δ_ . However, we have one hypothesis for each _λ ∈_ Λ, where _|_ Λ _|_ is often very large (in the millions or more). This causes a problem: the more hypotheses we test, the higher chance we incorrectly reject at least one hypothesis. We can formally reason about this with the _familywise-error rate_ (FWER). 

**Definition 3** (familywise-error rate) **.** _The familywise-error rate of a procedure returning_ Λ[ˆ] _is the probability of making at least one false rejection, i.e.,_ 

**==> picture [170 x 19] intentionally omitted <==**

As a simple example to show how naively thresholding the p-values at level _δ_ fails to control FWER, consider the case where all the hypotheses are null, and we have uniform p-values independently tested at level _δ_ . The FWER then approaches 1; see below. 

**==> picture [268 x 13] intentionally omitted <==**

This simple toy analysis exposes a deeper problem: without an intelligent strategy for combining the information from many p-values together, we can end up making false rejections with high probability. Our challenge is to intelligently combine the p-values to avoid this issue of multiplicity (without assuming the p-values are independent). 

This fundamental statistical challenge has led to a decades-long and continually rich area of research called _multiple hypothesis testing_ . In particular, a genre of algorithms called _FWER-controlling algorithms_ seek to select the largest set of Λ that guarantees FWER([�] Λ)[�] _≤ δ_ . The simplest FWER-controlling algorithm is the _Bonferroni correction_ , 

**==> picture [150 x 25] intentionally omitted <==**

Under the hood, the Bonferroni correction simply tests each hypothesis at level _δ/|_ Λ _|_ , so the probability there exists a failed test is no more than _δ_ by a union bound. It should not be surprising that there exist improvements on Bonferroni correction. 

First, we will discuss one important improvement in the case of a monotone loss function: _fixed-sequence testing_ . As the name suggests, in fixed-sequence testing, we construct a sequence of hypotheses _{Hλj }[N] j_ =1 where N = _|_ Λ _|_ , before looking at our calibration data. Usually, we just sort our hypotheses from most- to least-promising based on information we knew a-priori. For example, if large values of _λ_ are more likely to control the risk, _{λj}[N] j_ =1[just][sorts][Λ][from][greatest][to][least.][Then,][we][test][the][hypotheses][sequentially][in] some fixed order at level _δ_ , including them in Λ[�] as we go, and stopping when we make our first acceptance: 

**==> picture [336 x 14] intentionally omitted <==**

44 

**==> picture [468 x 189] intentionally omitted <==**

**----- Start of picture text -----**<br>
suitcase car<br>chair skateboard<br>handbag bicycle<br>potted plant vase<br>dining table potted plant<br>vase<br>cup<br>**----- End of picture text -----**<br>


_**Figure 22: Examples of multi-label classification with FDR control** on the MS-COCO dataset. Black classes are true positives, blue classes are spurious, and red classes are missed. The FDR is controlled at level α_ = 0 _._ 1 _, δ_ = 0 _._ 1 _._ 

**==> picture [188 x 81] intentionally omitted <==**

**----- Start of picture text -----**<br>
p-value<br>.01 .01 .02 .03 .04 .04 .05 .06 .06 .09<br>1<br>2<br>T<br>λ1 λ2 λ3 λ4 λ5 λ6 λ7 λ8 λ9 λ10<br>step<br>**----- End of picture text -----**<br>


_**Figure 21: An example of fixed-sequence testing** with δ_ = 0 _._ 05 _. Each blue circle represents a null, and each row a step of the procedure. The nulls with a red cross have been rejected at that step._ 

This sequential procedure, despite testing all hypotheses it encounters at level _δ_ , still controls the FWER. For monotone and near-monotone risks, such as the false-discovery rate, it works quite well. 

It is also possible to extend the basic idea of fixed-sequence testing to non-monotone functions, creating powerful and flexible FWER-controlling procedures using an idea called sequential graphical testing [132]. Good graphical FWER-controlling procedures can be designed to have high power for particular problems, or alternatively, automatically discovered using data. This topic is given a detailed treatment in [18], and we omit it here for simplicity. 

We have described a general-purpose pipeline for distribution-free risk control. It is described in PyTorch code in Figure 20. Once the user sets up the problem (i.e., picks Λ, _Tλ_ , and _R_ ), the LTT pipeline we described above automatically produces Λ.[�] We now go through three worked examples which teach the reader how to choose Λ, _T_ and _R_ in practical circumstances. 

## **B Examples of Distribution-Free Risk Control** 

In this section, we will walk through several examples of distribution-free risk control applied to practical machine learning problems. The goal is again to arm the reader with an arsenal of pragmatic prototypes of distribution-free risk control that work on real problems. 

45 

## **B.1 Multi-label with FDR Control** 

We begin our sequence of examples with a familiar and fundamental setup: multi-label classification. Here, the features _X_ test can be anything (e.g. an image), and the label _Y_ test _⊆{_ 1 _, ..., K}_ must be a set of classes (e.g. those contained in the image _X_ test). We have a pre-trained machine learning model _f_[ˆ] ( _x_ ), which gives us an estimated probability _f_[ˆ] ( _x_ ) _k_ that class _k_ is in the corresponding set-valued label. We will use these probabilities to include the estimated most likely classes in our prediction set, 

**==> picture [142 x 14] intentionally omitted <==**

where Λ = _{_ 0 _,_ 0 _._ 001 _, ...,_ 1 _}_ (a discretization of [0 _,_ 1]). However, one question remains: _how do we choose λ_ ? 

LTT will allow us to identify values of _λ_ that satisfy a precise probabilistic guarantee—in this case, a bound on the _false-discovery rate_ (FDR), 

**==> picture [174 x 55] intentionally omitted <==**

As annotated in the underbrace, the FDR is the expectation of a loss function, the _false-discovery proportion_ (FDP). The FDP is low when our prediction set _Tλ_ ( _X_ test) contains mostly elements from _Y_ test. In this sense, the FDR measures the quality of our prediction set: if we have a low FDR, it means most of the elements in our prediction set are good. By setting _α_ = 0 _._ 1 and _δ_ = 0 _._ 1, we desire that 

**==> picture [112 x 19] intentionally omitted <==**

where the probability is over the randomness in the calibration set used to pick _λ_[ˆ] . 

```
#modelisamulti-classneuralnetwork,X.shape[0]=Y.shape[0]=n
lambdas=torch.linspace(0,1,N)#Ncanbetakentoinfinitywithoutpenalty
losses=torch.zeros((n,N))#lossforexampleiwithparameterlambdas[j]
foriinrange(n):#Inrealityweparallelizetheseloopsmassively
sigmoids=model(X[i].unsqueeze(0)).sigmoid().squeeze()#Carewithdims
forjinrange(N):
T=sigmoids>lambdas[j]#Thisisthepredictionset
set_size=T.float().sum()
ifset_size!=0:
losses[i,j]=1-(T[Y]==True).float().sum()/set_size
risk=losses.mean(dim=0)
pvals=torch.exp(-2*n*(torch.relu(alpha-risk)**2))#OrtheHBp-value
#Fixed-sequenceteststartingatlambdas[-1]andendingatlambdas[0]
below_delta=(pvals<=delta).float()
valid=torch.tensor([(below_delta[j:].mean()==1)forjinrange(N)])
lambda_hat=lambdas[valid]
```

## _**Figure 23: PyTorch code for performing FDR control with LTT.**_ 

Now that we have set up our problem, we can just run the LTT procedure via the code in Figure 23. We use fixed-sequence testing because the FDR is a nearly monotone risk. In practice, we also wish to use the HB p-value, which is stronger than the simple Hoeffding p-value in Figure 23. The result of this procedure on the MS-COCO image dataset is in Figure 22. 

## **B.2 Simultaneous Guarantees on OOD Detection and Coverage** 

In our next example, we perform classification with two goals: 

46 

1. Flag _out-of-distribution_ (OOD) inputs without too many false flags. 

2. If an input is deemed _in-distribution_ (In-D), output a prediction set that contains the true class with high probability. 

Part of the purpose of this example is to teach the reader how to deal with multiple risk functions (one of which is a conditional risk) and a multi-dimensional parameter _λ_ . 

Our setup requires two different models. The first, OOD( _x_ ), outputs a scalar that should be larger when theˆ input is OOD. The second, _f_[ˆ] ( _x_ ) _y_ , estimates the probability that input _x_ is of class _y_ ; for example, _f_ ( _x_ ) could represent the softmax outputs of a neural net. Similarly, the construction of _Tλ_ ( _x_ ) has two substeps, each of which uses a different model. In our first substep, when OOD( _x_ ) becomes sufficiently large, exceeding _λ_ 1, we flag the example as OOD by outputting _∅_ . Otherwise, we essentially use the APS method from Section 2.1 to form prediction sets. We precisely describe this procedure below: 

**==> picture [194 x 31] intentionally omitted <==**

> _k_ ˆ ˆ where _K_ = inf _{k_ : � _f_ ( _x_ ) _πj_ ( _x_ ) _> λ_ 2 _}_ and _π_ ( _x_ ) sorts _f_ ( _x_ ) from greatest to least. We usually take Λ = _j_ =1 _{_ 0 _,_ 1 _/N,_ 2 _/N, ...,_ 1 _}_[2] , i.e., we discretize the box [0 _,_ 1] _×_ [0 _,_ 1] into _N_[2] smaller boxes, with _N ≈_ 1000. The intuition of _Tλ_ ( _x_ ) is very simple. If the example is sufficiently atypical, we give up. Otherwise, we create a prediction set using a procedure similar to (but not identical to) conformal prediction. 

**==> picture [69 x 69] intentionally omitted <==**

**==> picture [154 x 127] intentionally omitted <==**

**----- Start of picture text -----**<br>
O<br>"I've never seen<br>anything like this before!"<br>yes<br>OOD?<br>no<br>{ [squirrel, chipmunk]<br>"I'm 90% certain this is<br>a squirrel or a chipmunk."<br>{<br>**----- End of picture text -----**<br>


Along the same lines, we control two risk functions simultaneously, 

**==> picture [336 x 14] intentionally omitted <==**

The first risk function _R_ 1 is the probability of a false flag, and the second risk function _R_ 2 is the coverage conditionally on being deemed in-distribution. The user must define risk-tolerances for each, so _α_ is a twovector, where _α_ 1 determines the desired fraction of false flags and _α_ 2 determines the desired miscoverage rate. Setting _α_ = (0 _._ 05 _,_ 0 _._ 1) will guarantee that we falsely throw out no more than 5% of in-distribution data points, and also that among the data points we claim are in-distribution, we will output a prediction set containing the correct class with 90% probability. In order to control both risks, we now need to associate a composite null hypothesis to each _λ ∈_ Λ. Namely, we choose 

**==> picture [80 x 14] intentionally omitted <==**

where _Hλ_ is the union of two intermediate null hypotheses, 

**==> picture [180 x 15] intentionally omitted <==**

We summarize our setup in the below table. 

47 

```
#oodisanOODdetector,modelisclassifierwithsoftmaxoutput
lambda1s=torch.linspace(0,1,N)#UsuallyN~=1000
lambda2s=torch.linspace(0,1,N)
losses=torch.zeros((2,n,N,N))#2losses,ndatapoints,NxNlambdas
#Thefollowingloopcanbemassivelyparallelized(andGPUaccelerated)
for(i,j,k)in[(i,j,k)foriinrange(n)forjinrange(N)forkinrange(N)]:
softmaxes=model(X[i].unsqueeze(0)).softmax(1).squeeze()#Carewithdims
cumsum=softmaxes.sort(descending=True)[0].cumsum(0)[Y[i]]
ifodd(X)>lambda1s[j]:
losses[0,i,j,k]=1
continue
losses[1,i,j,k]=int(cumsum>lambda2s[k])
risks=losses.mean(dim=1)#2xNxN
risks[1]=risks[1]-alpha2*risks[0]
pval1s=torch.exp(-2*n*(torch.relu(alpha1-risks[0])**2))#OrHBp-value
pval2s=torch.exp(-2*n*(torch.relu(alpha2-risks[1])**2))#Ditto
pvals=torch.maximum(pval1s,pval2s)
#BonferronicanbereplacedbysequentialgraphicaltestasinLTTpaper
valid=torch.where(pvals<=delta/(N*N))
lambda_hat=[lambda1s[valid[0]],lambda2s[valid[1]]]
```

_**Figure 24: PyTorch code for simultaneously controlling the type-1 error of OOD detection and prediction set coverage.**_ 

**Goal Null hypothesis Parameter** Do not incorrectly label too many images as OOD. _Hλ_[(1)] : _R_ 1( _λ_ ) _> α_ 1 _λ_ 1 Return a set of labels guaranteed to contain the true one. _Hλ_[(2)] : _R_ 2( _λ_ ) _> α_ 2 _λ_ 2 

Having completed our setup, we can now apply LTT. The presence of multiple risks creates some wrinkles, which we will now iron out with the reader. The null hypothesis _Hλ_ has a different structure than the ones we saw before, but we can use the same tools to test it. To start, we produce p-values for the intermediate nulls, 

**==> picture [226 x 19] intentionally omitted <==**

where 

**==> picture [440 x 28] intentionally omitted <==**

Since the maximum of two p-values is also a p-value (you can check this manually by verifying its superuniformity), we can form the p-value for our union null as 

**==> picture [96 x 19] intentionally omitted <==**

In practice, as before, we use the p-values from the HB inequality as opposed to those from Hoeffding. Then, instead of Bonferroni correction, we combine them with a less conservative form of sequential graphical testing; see [18] for these more mathematical details. For the purposes of this development, it suffices to return the Bonferroni region, 

**==> picture [94 x 25] intentionally omitted <==**

Then, every element of Λ[�] controls both risks simultaneously. See Figure 24 for a PyTorch implementation of this procedure. 

> 2The second empirical risk, _R_ �2, looks different from a standard empirical risk because of the conditioning. In other words, not all of our calibration data points have nonempty prediction sets; see Section 4 of [18] to learn more about this point. 

48 

## **C Concentration Properties of the Empirical Coverage** 

We adopt the same notation as Section 3. 

The variation in _C_ has three components. First, _n_ is finite. We analyzed how this leads to fluctuations in the coverage in Section 3.2. The second source of fluctuations is the finiteness of _n_ val, the size of the validation set. A small number of validation points can result in a high-variance estimate of the coverage. This makes the histogram of the _Cj_ wider than the beta distribution above. However, as we will now show, _Cj_ has an analytical distribution that allows us to exactly understand the histogram’s expected properties. 

We now examine the distribution of _Cj_ . Because _Cj_ is an average of indicator functions, it looks like it is a binomially distributed random variable. This is true conditionally on the calibration data, but not marginally. This is because the mean of the binomial is beta distributed; as we showed in the above analysis, E � _Cj_ �� _{_ ( _Xi,j, Yi,j_ ) _}ni_ =1� _∼_ Beta( _n_ + 1 _− l, l_ ), where ( _Xi,j, Yi,j_ ) is the _i_ th calibration point in the _j_ th trial. Conveniently, binomial random variables with beta-distributed mean, 

**==> picture [236 x 23] intentionally omitted <==**

are called _beta-binomial_ random variables. We refer to this distribution as BetaBinom( _n_ val _, n_ + 1 _− l, l_ ); its properties, such as moments and probability mass function, can be found in standard references. 

Knowing the analytic form of the _Cj_ allows us to directly plot its distribution. After a sufficient number of trials _R_ , the histogram of _Cj_ should converge almost exactly to its analytical PMF (which is only a function of _α_ , _n_ , and _n_ val). The plot in Figure 25 shows how the histograms should look with different values of _n_ val and large _R_ . Code for producing these plots is also available in the aforementioned Jupyter notebook. 

**==> picture [282 x 188] intentionally omitted <==**

**----- Start of picture text -----**<br>
Distribution of coverage with nval validation points (n = 1000)<br>nval=100<br>nval=1000<br>nval=10000<br>nval=100000<br>1<br>0.75 0.80 0.85 0.90 0.95 1.00<br>**----- End of picture text -----**<br>


_**Figure 25: The distribution of empirical coverage** converges to the Beta distribution in Figure 11 as n_ val _grows. However, for small values of n_ val _, the histogram can have an inflated variance._ 

The final source of fluctuations is due to the finite number of experiments, _R_ . We have now shown that the _Cj_ are independent beta-binomial random variables. Unfortunately, the distribution of _C_ —the mean of _R_ independent beta-binomial random variables—does not have a closed form. However, we can simulate the distribution easily, and we visualize it for several realistic choices of _R_ , _n_ val, and _n_ in Figure 26. 

49 

**==> picture [462 x 154] intentionally omitted <==**

**----- Start of picture text -----**<br>
Distribution of C with n = 1000, nval = 1000 Distribution of C with n = 10000, nval = 10000<br>R = 100<br>R = 1000<br>R = 10000<br>0.896 0.898 0.900 0.902 0.904 0.896 0.898 0.900 0.902 0.904<br>**----- End of picture text -----**<br>


_**Figure 26: The distribution of average empirical coverage** over R trials with n calibration points and n_ val _validation points._ 

Furthermore, we can analytically reason about the tail properties of _C_ . Since _C_ is the average of _R_ i.i.d. beta-binomial random variables, its mean and standard deviation are 

**==> picture [418 x 32] intentionally omitted <==**

The best way for a practitioner to carefully debug their procedure is to compute _C_ empirically, and then cross-reference with Figure 26. We give code to simulate histograms with any _n_ , _R_ , and _n_ val in the linked notebook of Figure 26. If the simulated average empirical coverage does not align well with the coverage observed on the real data, there is likely a problem in the conformal implementation. 

## **D Theorem and Proof: Coverage Property of Conformal Prediction** 

This is a standard proof of validity for split-conformal prediction first appearing in [2], but we reproduce it here for completeness. Let us begin with the lower bound. 

**Theorem D.1** (Conformal calibration coverage guarantee) **.** _Suppose_ ( _Xi, Yi_ ) _i_ =1 _,...,n and_ ( _X_ test _, Y_ test) _are i.i.d. Then define q_ ˆ _as_ 

**==> picture [238 x 25] intentionally omitted <==**

_and the resulting prediction sets as_ 

_Then,_ 

**==> picture [126 x 47] intentionally omitted <==**

This is the same coverage property as (1) in the introduction, but written more formally. As a technical remark, the theorem also holds if the observations to satisfy the weaker condition of exchangeability; see [1]. Below, we prove the lower bound. 

_Proof of Theorem 1._ Let _si_ = _s_ ( _Xi, Yi_ ) for _i_ = 1 _, . . . , n_ and _s_ test = _s_ ( _X_ test _, Y_ test). To avoid handling ties, we consider the case where the _si_ are distinct with probability 1. See [25] for a proof in the general case. 

50 

Without loss of generality we assume the calibration scores are sorted so that _s_ 1 _< · · · < sn_ . In this case, we have that _q_ ˆ = _s⌈_ ( _n_ +1)(1 _−α_ ) _⌉_ when _α ≥ n_ +11[and] _[q]_[ˆ][=] _[∞]_[otherwise.][Note][that][in][the][case] _[q]_[ˆ][=] _[∞]_[,] _C_ ( _X_ test) = _Y_ , so the coverage property is trivially satisfied; thus, we only have to handle the case when _α ≥ n_ +11[.][We][proceed][by][noticing][the][equality][of][the][two][events] 

**==> picture [140 x 11] intentionally omitted <==**

Combining this with the definition of _q_ ˆ yields 

**==> picture [190 x 12] intentionally omitted <==**

Now comes the crucial insight. By exchangeability of the variables ( _X_ 1 _, Y_ 1) _, . . . ,_ ( _X_ test _, Y_ test), we have 

**==> picture [95 x 23] intentionally omitted <==**

for any integer _k_ . In words, _s_ test is equally likely to fall in anywhere between the calibration points _s_ 1 _, . . . , sn_ . Note that above, the randomness is over all variables _s_ 1 _, . . . , sn, s_ test 

From here, we conclude 

**==> picture [232 x 25] intentionally omitted <==**

which implies the desired result. 

Now we will discuss the upper bound. Technically, the upper bound only holds when the distribution of the conformal score is continuous, avoiding ties. In practice, however, this condition is not important, because the user can always add a vanishing amount of random noise to the score. We will state the theorem now, and defer its proof. 

**Theorem D.2** (Conformal calibration upper bound) **.** _Additionally, if the scores s_ 1 _, ..., sn have a continuous joint distribution, then_ 

**==> picture [198 x 22] intentionally omitted <==**

_Proof._ See Theorem 2.2 of [83]. 

51 

