# Literature and data-provenance audit

**Checked 25 November 2026.** Primary-source audit of the supplied voting draft and RLVR research brief. No new model inference or training was performed.

## Conclusions and positioning

The central supplied references are real and relevant. Three newer papers materially narrow the novelty claim: Williams et al. directly demonstrate RLVR improvements in single-call accuracy alongside losses in actual answer plurality; Althoubi directly studies wrong-answer collision and minority-correct rescue; Li and Li prove monotonicity under wrong-label coarsening and show that collision alone need not rank finite-budget plurality. None of those broad observations should be presented as new.

The distinctive direction is precise low-budget analysis: an exact three-vote collision identity, sharp five-vote bounds given correctness and collision, and exact finite-pool estimators separating identification from sampling uncertainty. The log-concave binary threshold is a separate shape-restricted contribution. Targeted searches found no direct duplicate of the 0.578788 threshold or the specialized mixed-quartic five-vote extremum; that is limited search evidence, not proof of priority.

The supplied Qwen correctness counts exactly match the public reproduction audit. That audit omits normalized answer identities, so actual Qwen plurality remains unidentified. Ding's licensed release supplies 5,300 real answer-count pools and supports a direct descriptive illustration. It is a different dataset and does not supply a matched RL/base comparison.

## Verified sources and overlap

| Source | Primary source | Established result and consequence for this paper |
|---|---|---|
| Chen et al. (2024) | [arXiv:2403.02419v2](https://arxiv.org/abs/2403.02419v2) | Nonmonotone voting accuracy due to heterogeneous difficulty is established. The log-concave class and certified sharp threshold are narrower questions. The NeurIPS and arXiv titles differ; the bibliography deliberately uses the verified arXiv title. |
| Liu (2026) | [arXiv:2605.05592v2](https://arxiv.org/abs/2605.05592v2), full PDF, Sections 6–7 | Signed voting signature classifies binary curves for arbitrary mixing laws. Theorem 7.4 already proves correctness-only plurality nonidentification; splitting one wrong label into two changes three-vote accuracy by q(1−q)^2/2. No log-concavity restriction, 0.578788 threshold, or smooth-density 1/n expansion was located in the inspected text. |
| Yue et al. (2025) | [arXiv:2504.13837v5](https://arxiv.org/abs/2504.13837v5), [official code](https://github.com/LeapLabTHU/limit-of-RLVR) | Large-budget oracle pass@k coverage may favor the base checkpoint. Oracle discovery and selecting an answer by plurality are distinct. The reproduction reanalysis must be attributed separately. |
| Cordero-Encinar and Duncan (2025) | [arXiv:2510.17472v2](https://arxiv.org/abs/2510.17472v2), primary HTML | Finite-sample/anytime certification that a vote agrees with the terminal mode, exact multinomial computation, and TTRL mode-sharpening. A certificate of selecting the mode does not establish that the mode is correct. |
| Zhang et al. (2026) | [arXiv:2608.18795](https://arxiv.org/abs/2608.18795), full primary HTML | Wrong-consensus agreement decomposed into case-preference and residual components; the residual is not an identified causal mechanism. Uses Ding and later fixed-protocol open-weight data; explicitly acknowledges family/protocol confounding. Initial title includes “A GPT-4.1 Case Study”; current HTML omits it. Extractor metadata misnames an author, so bibliography follows the document body. |
| Williams, Tureci, Narasimhan (2026) | [arXiv:2610.00991v2](https://arxiv.org/abs/2610.00991v2), full primary HTML; [author page](https://jonwill8.github.io/) | At 160 calls, full-budget RLVR improves single-call accuracy on four tested models but reduces answer-vote accuracy on three, by up to 4.8 points; adapter splitting and early stopping are compared. Direct RLVR × plurality degradation is not new. Cross-question error correlation alone does not distinguish question heterogeneity, conditional dependence, and wrong-label concentration. |
| Li and Li (2026) | [arXiv:2610.01014](https://arxiv.org/abs/2610.01014), Proposition 4.1, Appendix C | Fixed-budget recoverability, endpoint probabilities, decision locking; merging wrong labels cannot improve gold plurality under fixed tie priority. A k=16 example has lower collision and lower accuracy. No sharp k=5 fixed-collision interval or mixed-quartic extremum was located. Their realized-prefix/deterministic-tie problem differs from the empty-prefix/uniform-tie analysis. |
| Althoubi (2026) | [arXiv:2609.32035](https://arxiv.org/abs/2609.32035), Sections 4–5, Appendix D | Unbiased wrong-pair collision, same-weights reasoning on/off, k=8 minority-correct rescue, and headroom/selection cautions. No exact k=3/k=5 rescue polynomial or sharp k=5 collision-conditioned bound was located. An absolute voting interaction is a valid estimand, but does not isolate error diversity. |
| Ding (2026) | [arXiv:2607.08065v2](https://arxiv.org/abs/2607.08065v2), full HTML and repository | Agreement as a regime-dependent confidence signal; public normalized-answer histograms. Supports a descriptive real-label application, not an RL training-effect claim. |
| Fradelizi and Guédon (2004) | [published author PDF](https://perso.math.u-pem.fr/fradelizi.matthieu/pdf/localizationDCG.pdf), [author preprint](https://perso.math.u-pem.fr/guedon.olivier/Articles/02/Fradelizi-Guedon.pdf) | Theorem 2 maximizes an upper-semicontinuous convex functional over s-concave probabilities on compact convex K subject to one upper-semicontinuous integral constraint. For s=0, extremizers are feasible Dirac masses or log-affine segment measures with active constraint. The exact theorem was retrieved from primary-source indexing; full downloads timed out. Degenerate point masses must be handled in the application. |
| Sakai and Iwata (2016) | [arXiv:1605.00019v2](https://arxiv.org/abs/1605.00019v2), full primary PDF | Sharp bounds between individual power sums/Rényi entropies; canonical one-heavy/full-support and near-uniform/small-support extremizers. These vector forms are classical. Separate s3/s4 bounds do not automatically prove a sharp bound on a positive s3 minus s4 combination. |
| Harremoës and Topsøe (2001) | [author PDF](https://web.math.ku.dk/~topsoe/Inf.Diagrams.pdf) | Index-of-coincidence/Shannon entropy extremizers. Relevant background, not an identified prior statement of the mixed-quartic five-vote theorem. |

Also screened: Gao [2606.05932](https://arxiv.org/abs/2606.05932), a simulator plus small real-GRPO reward-partition study with [aggregate code](https://github.com/Gyyz/rlvr_reward_partition); Wilson et al. [2610.20898](https://arxiv.org/abs/2610.20898), majority rewards and gradient alignment; Liu [2605.03379](https://arxiv.org/abs/2605.03379), two-call/two-moment partial identification. None was relied on for a theorem claim here. Althoubi claims a CC BY 4.0 supplement containing 74,944 normalized-answer records, but no public supplement/repository URL was located. Zhang's additional replication data/code were described as local/venue supplements without an accessible public release URL. These were not silently treated as available datasets.

## Qwen reproduction provenance

Source repository: [clarachen07/limit-of-rlvr-reproduction](https://github.com/clarachen07/limit-of-rlvr-reproduction), commit `7d4ba4179288953b3b5c7f333a83a3557de5b3f3`. The independently fetched `audit/results.json` matches all 1,000 supplied per-problem counts.

| Check | Value |
|---|---|
| Source file | 345,200 bytes; generated 2026-08-14 08:39:09 UTC |
| Git blob SHA-1 | `4d30e11fcf4ca89ca41b699c682627f6d5195a08` |
| SHA-256 | `527c5a7dfdb0b411110239b875971ec9be0b434d48a2fba7070081adfb34627e` |
| Design | 500 MATH500 questions × 128 completions × 2 checkpoints |
| Correct calls | Base 39,291/64,000; RL 49,877/64,000 |
| Mean output tokens | Base 606.0535; RL 685.447296875 |
| Failures | Base six source parse failures; RL one length-truncated output |

Documented protocol: zero-shot `qwen-boxed`, temperature 0.6, top-p 0.95, maximum output 16,384, four seeds with 32 completions each. Model revisions: `Qwen/Qwen2.5-7B@d149729398750b98c0af14eb82c78cfe92750796` and `hkust-nlp/Qwen-2.5-7B-SimpleRL-Zoo@d630142f26acc8adf8051298cba8023232169d56`. Evaluator: `LeapLabTHU/limit-of-RLVR@79c348f4543330bb78b01a5332df09fea2700f70`. MATH500 SHA-256: `35dc41080a3680858b27fa7e0533d2d547825316fc5dafe5d316f4ccc5a06132`.

The README explicitly states that raw generation files are not committed; only their hashes are supplied. A recursive tree inspection found no explicit repository license. Attribute the numerical reanalysis and avoid assigning an open license to this third-party corpus. The official evaluator tree also lacks the matched output pools. Matching counts verifies transcription/provenance, not generation, grading, or independence. Four pooled seeds do not establish identically distributed conditional sampling. Uniform finite-pool subset scores remain exact without that assumption; fresh-call claims require it.

## Ding validation and analysis

Source: [Ding repository at pinned commit](https://github.com/dingkaihua/self_consistency_as_predictor_of_accuracy/tree/daa16cf0da38d6a4acb4cc30400959ba9bb41d01). **CC BY 4.0**; exact license in `data/ding/DING_LICENSE.txt`. The paper and README state 53 runners, 394 cases, 5,300 pools, and K=50; recomputation from the fetched files matches all totals.

| Source file | Bytes | Git blob SHA-1 | SHA-256 |
|---|---:|---|---|
| `data/answer_distributions_deid.parquet` | 225,337 | `20a106a88c1e770102f448a08a37a5fb69ba8059` | `a4303eddab350fbc8d0f46b53906c72c405c48d713042016282c57af30e3f85b` |
| `data/case_results_deid.csv` | 660,703 | `4000f9cbb98a9d8ff0dab016e77f993fb72845f5` | `ebbeadcd989cc9c62a58ecfbd066ee36eaa8a8e658d8ef034377a553968f0db9` |

Files join one-to-one on `(student_id, axis, condition, case_id)`. All 11 shared non-key fields match after numeric/NA normalization. Every count is a nonnegative integer, every map sums to 50, all A fields equal gold-count/50, all C fields equal maximum-count/50, all parser-failure totals match `_UNPARSEABLE_`, and every case has a consistent gold label across runners. Totals: **265,000 calls, 95,226 correct, 11,590 parser failures**. These files omit question text and complete prompts/completions, so gold grading and normalization cannot be independently re-audited.

Two auxiliary fields need explicit treatment:

1. **Thirty S003/axis-C/condition-a rows** (21 AIME, 9 GPQA) report a majority label that is not a histogram mode. Histogram-based A and C remain exact. We flag these rows and recompute modes and all voting scores; we do not speculate about cause or overwrite the source.
2. **485 rows** have zero-frequency keys. Source `n_distinct_answers` counts all JSON keys; every value agrees with that definition. We add positive-frequency support size. This is a definition difference, not unexplained corruption.

There are 220 full-pool modal ties, of which 29 include gold. Our uniform modal tie credit differs from choosing one source modal label. The source majority field is never used to calculate P3 or P5.

### Dependence and selection

Runners belonged to a graduate course; the paper acknowledges possible code/discussion sharing. Each runner supplies both conditions on its assigned cases, with cases overlapping across runners. Prompt wording varies. Nominal temperature is 1.0, but exact backend snapshots and timestamps were not logged. These are heterogeneous GPT-4.1-family pools, not 5,300 independent questions, a controlled model ranking, or an RL comparison.

Primary summaries weight recorded pools equally within benchmark/model/prompt cells. A secondary table first averages repeated pools per case within each cell, then weights cases equally. Neither uses iid-row confidence intervals. `_UNPARSEABLE_` remains one shared wrong label, a substantive parser convention that affects collision and plurality.

### Exact descriptive results

Each score averages uniformly over k-subsets of its recorded 50-answer pool with uniform modal tie-breaking. Rational arithmetic was used before decimal conversion. Eighty-two selected pool/budget combinations matched the independent occupancy dynamic program exactly. All 5,300 pools obey binary ≤ plurality ≤ correctness-only upper bound at k=3 and k=5.

| Benchmark | Model / prompt | Pools | One call % | Binary 3 % | Plurality 3 % | Rescue 3 pp | Binary 5 % | Plurality 5 % | Rescue 5 pp |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| AIME | gpt-4.1 / zero-shot | 450 | 12.302 | 11.891 | 13.299 | 1.408 | 11.828 | 14.273 | 2.444 |
| AIME | mini / CoT | 425 | 37.544 | 37.683 | 39.884 | 2.201 | 37.738 | 41.894 | 4.156 |
| AIME | mini / zero-shot | 1,325 | 25.989 | 25.879 | 27.470 | 1.591 | 25.843 | 28.786 | 2.943 |
| AIME | nano / zero-shot | 450 | 16.316 | 15.947 | 17.931 | 1.985 | 15.848 | 19.674 | 3.826 |
| GPQA | gpt-4.1 / zero-shot | 450 | 47.373 | 47.324 | 47.801 | 0.478 | 47.346 | 47.984 | 0.638 |
| GPQA | mini / CoT | 425 | 54.965 | 54.858 | 56.615 | 1.757 | 54.614 | 57.372 | 2.758 |
| GPQA | mini / zero-shot | 1,325 | 49.192 | 48.706 | 49.882 | 1.176 | 48.545 | 50.268 | 1.723 |
| GPQA | nano / zero-shot | 450 | 38.498 | 37.611 | 39.302 | 1.691 | 37.359 | 39.588 | 2.229 |

These are our derived figures, not reported Ding-paper results. Across all recorded pools, one-call accuracy is 35.934%; binary accuracy is 35.642% at k=3 and 35.545% at k=5, whereas answer plurality reaches 37.123% and 38.041%. This sign difference concretely illustrates why correctness voting cannot substitute for answer plurality. It does not establish model superiority or any RL effect.

Excluding the 30 nonmodal-majority rows changes any cell's R3 by at most 0.0066 percentage points and R5 by 0.0177 points. Excluding all 100 S003 rows gives maxima 0.0396 and 0.0547 points. Exact sensitivity and equal-case-weight tables are included.

## Reproducible outputs

- `code/prepare_ding_data.py`: decode/join/source validation and flags; pandas, numpy, pyarrow dependencies.
- `data/ding/ding_answer_counts.jsonl`: all 5,300 histograms with gold, model/prompt, runner/case IDs, and recomputed modes.
- `data/ding/ding_data_audit.json`: hashes, shared-field agreement, checks, and all 30 discrepancy records.
- `code/analyze_ding_plurality.py`: exact k=3/k=5 analysis; imports the included `code/plurality_exact.py`.
- `results/ding_pool_plurality.csv`: per-pool q, B3/P3/R3/U3, B5/P5/R5/U5 and collision.
- `results/ding_plurality_aggregates.csv`: eight cells × two weighting schemes × three sensitivity samples.
- `results/ding_plurality_summary.json`: estimand, validation, overall figures, and sensitivity maxima.
- `notes/bibliography.bib`: verified primary-source citations.

The package excludes third-party full-text reading caches. The manuscripts use “Prepared for Souparna Majumder” and disclose AI assistance; human authorship and submission decisions remain open.
