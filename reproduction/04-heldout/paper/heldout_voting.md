# When do seven answers beat one?

**A held-out study of wrong-answer agreement and reinforcement-learning checkpoints**  
Research note · 25 November 2026 · AI-assisted analysis

When two wrong answers repeat the same mistake, they compete with the correct answer for votes. Does measuring those repeats predict how much seven-vote plurality will improve on one call? We tested that question on released model outputs, withholding both the answers used for evaluation and the questions used for fitting.

## A collision statistic predicts voting gains

On 60 AIME problems, Wen et al. released 1,024 answers per question from Qwen2.5-32B and another 1,024 from its DAPO checkpoint [1]. We used 512 per checkpoint for calibration and held out 512 for scoring. We estimated single-call accuracy $q$ and the frequency $t$ with which two distinct wrong calibration answers agreed. We compared two fitted predictors with a direct estimate that used all calibration answer counts.

| Target on held-out answers | Correctness alone | Correctness and collision | Direct from answer counts |
|:--|--:|--:|--:|
| Seven-vote gain on a question and checkpoint | 4.74 | **1.94** | **1.35** |
| Change in that gain from base to RL | 7.10 | **2.64** | **1.87** |

Entries are root mean squared errors in percentage points. For the checkpoint difference, adding collision reduced error by **4.47 points** (paired question-bootstrap 95% interval **2.51 to 6.32**). For individual checkpoint-question pairs, the reduction was **2.80 points** (1.69 to 3.80). With 512 answers, direct estimation from the full histogram performed best on both targets.

For each question, define voting gain $G=P_7-q$, where $P_7$ is the probability that the most frequent answer among seven is correct, with uniform tie-breaking. The checkpoint target is the change in $G$ from base to RL. A method can predict that difference well even when its average across questions is close to zero. In this experiment the observed mean difference was **+1.26 points**, with a 95% interval of **−2.06 to +4.62**.

<div class="break"></div>

## 1. What survives held-out evaluation?

The question is the unit held out. Both checkpoints for a question stay together. Within each question a fixed hash of response identifiers chooses disjoint halves before consulting the answers. On the evaluation half, integer combinatorics computes the uniformly tie-broken plurality result over every subset of seven. The fitted model predicting those outcomes never sees that question during training. Both predictors use the same checkpoint-specific regression procedure.

**Across exam years.** Training on AIME 2024 and evaluating on 2025, then reversing the years, gave a smaller improvement. Collision reduced error for the checkpoint difference by **1.16 points** (−1.06 to +3.43). The combined-years result supports prediction on another question from a similar mix. Performance under a shift in the exam distribution remains uncertain. In a separate check, giving both models additional quadratic flexibility in $q$ retained a checkpoint-error reduction of 5.16 points (2.87 to 7.29).

**When calibration is scarce.** An exploratory comparison kept the evaluation half fixed and reduced the available calibration data. Four fixed permutations supplied nested calibration samples. The correctness-only predictor had the lowest pooled error at 8 and 16 calls. Direct counting had the lowest error at 32, 64, 128, 256 and 512 calls. From 32 onward, retaining the collision statistic also improved on retaining correctness alone. These comparisons concern the three estimators and the budgets tested here.

<img class="budget" src="budget.svg" alt="Prediction errors by calibration sample size for correctness only, correctness and collision, and direct histogram estimation"/>

**Figure 1.** Error predicting seven-minus-one gain on held-out AIME answers. Calibration uses graded answers to the target question. A compact summary saves storage. Obtaining those calibration answers itself costs inference and grading.

<div class="break"></div>

## 2. How RL changes the value of extra calls

A second release applies the same zero-shot boxed-answer prompt and decoding settings to Qwen2.5-7B and its SimpleRL-Zoo descendant [2]. Its uniform first stage supplies 64 calls per model per AIME or AMC question and 32 on MATH500 and GSM8K. The two AIME studies independently generated answers to some of the same questions.

| Checkpoint comparison | One call, base → RL | Seven votes, base → RL | Change in seven-minus-one gain |
|:--|--:|--:|--:|
| DAPO · AIME 2024–25, 60 questions | 6.16% → 43.45% | 8.79% → 47.34% | +1.26 pp [−2.06, +4.62] |
| SimpleRL · AIME 2024, 30 | 8.23% → 14.58% | 10.39% → 18.26% | +1.52 pp [−1.00, +4.89] |
| SimpleRL · AMC 2023, 40 | 36.21% → 55.90% | 49.58% → 60.95% | −8.31 pp [−13.00, −3.79] |
| SimpleRL · AIME and AMC, 70 | 24.22% → 38.19% | 32.78% → 42.65% | −4.10 pp [−7.08, −1.15] |

Brackets in the table are paired, question-bootstrap 95% intervals. The averages weight each question equally. On AMC the RL checkpoint’s absolute seven-vote accuracy rose by **11.38 points**, while the extra benefit of spending six more calls shrank by **8.31 points**.

**Larger benchmarks.** The release records extracted answers and the correct count per question, leaving some per-answer grades ambiguous. Keeping all 500 MATH500 and all 1,319 GSM8K questions, we bounded the score over the remaining label ambiguity within each pool. Every allowed resolution implies a loss in seven-minus-one gain of **8.85–11.09 points on MATH500** and **6.12–6.44 points on GSM8K**. These are identification ranges for the recorded outputs. On GSM8K, even correctness counts alone force a contraction, by at least **1.90 points**. That contraction by itself tells us little about changes in error concentration.

**Prediction on the second model pair.** For the 70 AIME/AMC questions, adding collision reduced individual checkpoint-question prediction error from 8.80 to 7.23 points. For the checkpoint difference the reduction was 1.60 points (−0.32 to +3.47). Treating different malformed answers separately also weakened the pooled result. The second model pair and smaller calibration sample give a less precise estimate than the 32B experiment.

<div class="break"></div>

## 3. What changed about the wrong answers?

We combined the base or RL model’s correctness distribution with either model’s conditional wrong-answer distribution, using disjoint half-samples for the two factors. Averaging the two orders of substitution gives separate contributions to voting gain. Some near-perfect RL pools have too few wrong calls to perform every substitution.

| Feasible subgroup | Questions | Correctness contribution | Full wrong-answer distribution contribution |
|:--|--:|--:|--:|
| DAPO · AIME | 48 of 60 | +7.15 pp | −2.84 pp [−4.36, −1.42] |
| SimpleRL · AIME and AMC | 54 of 70 | +3.21 pp | −2.51 pp [−4.35, −0.74] |

The 12 excluded DAPO questions had 99.85% mean RL one-call accuracy. In the 16 excluded SimpleRL questions the figure was 93.95%. To include them, we bounded each missing tie-credit term over its possible range. The same missing term receives the same value wherever it enters the calculation. For the **entire recorded cohorts**, the wrong-answer contribution stays negative across these completions, at **−4.31 to −1.42 points for DAPO** and **−3.82 to −1.64 points for SimpleRL**. These are sensitivity ranges for a distribution substitution. They do not measure sampling uncertainty or isolate the causal effect of pair collision. Higher-order features can also change when an entire error distribution changes.

**Parsing and the prompt.** All 60 Wen problem bodies and keys match. All 60 prompt wrappers differ. The base model was asked for a boxed answer and DAPO for an “Answer:” line. The main analysis pools source-credited correct answers, canonicalizes valid integer wrong answers and groups other errors into one malformed label. A strict integer-only scorer that determines the mode before consulting the key gives a checkpoint interaction of +1.21 points. Collision still reduces checkpoint-difference prediction error from 7.31 to 2.70 points. Letting malformed answers abstain gives a different interaction, +3.92 points.

**A third checkpoint series.** On a selected 512-question frontier panel, Qwen3-8B’s seven-vote accuracy rose from **63.54% to 75.76–77.80%** across six 60-update lineages [4]. This calculation votes on parsed answer strings before grading. Among pairs where both answers parsed and were wrong, repeat frequency also rose, from **25.58% to 34.24–47.64%**. Higher wrong-answer agreement can coexist with higher absolute plurality accuracy. Eight calls per checkpoint and question supplied the direct voting scores.

<div class="break"></div>

## 4. Predicting when extra calls pay off

Ding’s release contains 5,300 pools of 50 answers from 394 unique AIME and GPQA Diamond cases [3]. We split each pool into 25 graded calibration answers and 25 evaluation answers, repeated over four fixed random splits. Five case-grouped outer folds held every version of a question together. The two predictors used the same nested ridge selection, with either calibration correctness alone or correctness plus a smoothed collision estimate.

On unseen cases the error predicting seven-minus-one gain fell from **6.60 to 5.86 points**. The reduction of **0.74 points** had a clustered 95% interval of **0.56 to 0.94**. The improvement was 1.00 points on AIME and 0.52 on GPQA. Directly counting seven-vote outcomes from the 25 calibration answers scored 6.21 points. The fitted compressed predictor benefited from sharing information across training questions. A learned predictor using full histograms was outside this comparison.

**Decision value at the same inference budget.** Rank cases by predicted gain, spend seven calls on a fixed fraction and use one call on the rest. Tied ranks share the boundary slots uniformly. Allocation is within benchmark, split and held-out fold. The table reports average increases in accuracy over always using one scored call.

| Share receiving seven | Mean scored calls | Correctness-only ranking | Collision-aware ranking | Additional accuracy |
|:--|--:|--:|--:|--:|
| 10% | 1.6 | +2.050 pp | +2.205 pp | +0.155 pp [0.054, 0.258] |
| 25% | 2.5 | +3.310 pp | +3.427 pp | +0.117 pp [0.075, 0.161] |
| 50% | 4.0 | +3.457 pp | +3.604 pp | +0.147 pp [0.103, 0.195] |
| 75% | 5.5 | +3.366 pp | +3.509 pp | +0.143 pp [0.101, 0.188] |

This exploratory policy scores the same number of evaluation calls at each budget. It presumes 25 separately graded calibration answers per case. The improvement measures the value of recording collision information when that calibration is already available. Deployment on fresh, ungraded questions would require another source for the features.

**Research implication.** The data support wrong-answer collision as a compact diagnostic of inference-time scaling. A practical next experiment is to predict it from information available before grading a new question, then test allocation on a new question set under an end-to-end token budget. The measured equal-budget advantage here, roughly 0.1–0.2 accuracy points, gives that experiment an effect size to aim for.

<div class="break"></div>

## 5. Does collision carry information at fixed measured accuracy?

The larger SimpleRL benchmarks let us check whether the extra feature is merely compensating for an inflexible correctness-only predictor. We applied the fixed paired prediction method to every MATH500 and GSM8K question for which we could determine each draw’s grade in both checkpoints from its own recorded pool. This retained **429 of 500 MATH500** and **1,260 of 1,319 GSM8K** questions, totaling **108,096 responses**. Each model-question pair provided 16 calibration and 16 evaluation draws. The two endpoints used identical prompt and decoding settings.

| Held-out prediction target | Correctness alone | Correctness and collision | Error reduction, 95% interval |
|:--|--:|--:|--:|
| Seven-minus-one gain | 7.88 pp | 7.29 pp | 0.59 pp [0.38, 0.81] |
| RL-minus-base change in gain | 10.84 pp | 10.33 pp | 0.52 pp [0.23, 0.81] |

**Negative control.** We randomly reassigned observed collision rates among questions with exactly the same calibration correct count, benchmark and checkpoint. This preserves the predictors’ dependence on measured accuracy and gives the regression the same extra columns. It breaks the link between a question and its own error pattern. After refitting on each of 499 shuffles, the median pooled error reduction was −0.022 points. The middle 95% ranged from −0.050 to +0.055 points. None reached the measured 0.593-point reduction (plus-one permutation value 0.002). The paired interaction also exceeded all shuffled reductions.

**Transfer.** Training on MATH500 and testing on GSM8K, then reversing the direction, retained a pooled reduction of 0.63 points (0.39 to 0.88) and a checkpoint-difference reduction of 0.64 points (0.30 to 0.98). Direct calibration-histogram estimation also had higher pooled error than the compressed fit by 0.53 points (0.32 to 0.73). These results concern this complete-case cohort. The 130 ambiguous questions remain in the identification bounds in §2.

**Scarce wrong answers.** In 2,322 of 3,378 calibration halves there were fewer than two wrong calls. The prespecified estimator assigns zero to its collision feature in those cells. Zero there means no estimable pair. The negative control leaves each correct-count stratum intact. A noisy estimate of correctness can leave collision partially predictive of true accuracy. This comparison establishes information beyond measured correctness. At 16 calibration calls this cohort favored including collision, whereas Wen’s AIME sweep favored correctness alone at that budget.

<div class="break"></div>

## Methods, verification and sources

**Prediction.** In the paired studies, calibration correctness sets the binomial majority offset. Three basis functions give the probabilities of exactly one, two or three correct votes among seven. Only these counts can be rescued by fragmentation of wrong votes. The augmented fit includes each basis times wrong-pair collision. Leave-one-question-out ridge fitting keeps checkpoint-specific slopes in both models. The main Wen design and alternate malformed-label policy were written before the paired outcomes were inspected. Direct-histogram, calibration-budget and equal-budget policy comparisons are exploratory. The archive includes the plans and scored predictions.

**Uncertainty.** Paired bootstraps resample questions together across checkpoints and retain the benchmark strata. Ding intervals also retain repeated splits and all observations of a case. Intervals for differences in prediction error condition on fitted out-of-fold predictions. Refitting could add variability. Seven-vote scores are analytic averages over subsets. The 32B release has 122,880 recorded answers but only 60 paired questions for between-question inference.

**Controlled training check.** A supplementary CPU experiment trained six small modular-arithmetic policies by supervised learning followed by reward-based policy optimization, with matched inputs and disjoint training and evaluation operand pairs. Mean one-call accuracy rose from 48.74% to 76.68%, while seven-vote accuracy rose from 65.07% to 88.16%. Seven-minus-one gain contracted by 4.85 points, with a 95% seed interval of 2.19–7.50 points of contraction. The archive includes the six training runs.

**Prior work.** Chen et al. study how ensembles scale with additional LLM calls. Williams et al. report that an RL-trained adapter can improve single-call accuracy while degrading voting at a larger budget. The narrower question here is whether measured wrong-pair agreement predicts the held-out seven-vote gain. [Chen et al., NeurIPS 2024](https://proceedings.nips.cc/paper_files/paper/2024/hash/51173cf34c5faac9796a47dc2fdd3a71-Abstract-Conference.html) · [Williams et al., 2026](https://arxiv.org/abs/2610.00991)

### Data sources

1. X. Wen and colleagues. [*Reinforcement Learning with Verifiable Rewards Implicitly Incentivizes Correct Reasoning in Base LLMs*](https://arxiv.org/abs/2506.14245), ICLR 2026. [Rollout data](https://huggingface.co/datasets/XumengWen/AIME24-25_CoT_Verification).
2. Y. Kim. [*Mix Your Base and RLVR Weights*](https://github.com/Kim-Ai-gpu/rlvr-interp-passk), November 2026 preprint and released evaluation outputs. We use the base and RL endpoints of the interpolation.
3. K. Ding. [*When LLMs Agree, Are They Right?*](https://arxiv.org/abs/2607.08065). [De-identified answer-count data](https://github.com/dingkaihua/self_consistency_as_predictor_of_accuracy).
4. [RLVR selection outputs](https://huggingface.co/datasets/tianyi0216/rlvr-selection-outputs), released Qwen3-8B initialization and six policy histories. The shared frontier panel was preselected for challenge.

The language-model analyses reuse released outputs. The synthetic training run generated new observations. Research draft, pending independent review.
