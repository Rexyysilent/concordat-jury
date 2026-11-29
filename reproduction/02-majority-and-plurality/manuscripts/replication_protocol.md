# Prospective matched-checkpoint answer-voting replication

**Status:** a proposed protocol, not a preregistration or completed experiment. The current work reused existing counts; it did not generate the responses described below. The existing Qwen binary analysis and Ding plurality analysis are exploratory. The endpoint choices below apply prospectively to a new, separately identified collection.

## Question and estimands

For the same questions and call budget, does the specified RLVR checkpoint change the extra accuracy obtained from answer plurality? For model m and odd k, let P_m(k) be normalized-answer plurality accuracy with uniform tie credit, B_m(k) strict correct-majority accuracy, and R_m(k)=P_m(k)−B_m(k). Estimate

I_P(k) = [P_RL(k)−P_RL(1)] − [P_base(k)−P_base(1)].

**Primary endpoint:** I_P(3), with the decomposition I_P(3)=I_B(3)+R_RL(3)−R_base(3). **Secondary endpoint:** I_P(31). Report each model's single-call accuracy, P, B, R, the absolute checkpoint advantage, and pass@k separately. An absolute gain interaction is not a pure measure of wrong-answer concentration, because changing correctness also changes the opportunity for rescue. Report within-question collision alongside its full weighting in the exact rescue identity.

Freeze this protocol and a machine-readable configuration with a timestamp/hash before inspecting new evaluation outputs. Any later change must be documented and labeled exploratory. Do not describe these endpoints as preregistered for the already observed data.

## Fixed collection plan

Use the 500 MATH500 question IDs from the audited source, retaining the dataset file hash. This is a prospective response replication on a previously studied benchmark; it is not an untouched question holdout. Freeze parsing on separate development examples, then use an independently selected second benchmark for external validation.

The first matched pair is the audited pair:

- Base: `Qwen/Qwen2.5-7B`, revision `d149729398750b98c0af14eb82c78cfe92750796`.
- RL: `hkust-nlp/Qwen-2.5-7B-SimpleRL-Zoo`, revision `d630142f26acc8adf8051298cba8023232169d56`.
- Zero-shot `qwen-boxed` prompt; temperature 0.6; top-p 0.95; maximum generated tokens 16,384; all other sampling defaults explicitly recorded rather than inherited silently.
- N=128 completions per question per checkpoint, in four documented streams of 32. Proposed new stream seeds are 11, 23, 37, and 53. Freeze question/call scheduling, tokenizer, precision, inference-engine version, model hashes, and batch settings.

The fixed design totals 128,000 completions across the pair. This is a design specification, not authorization for a paid inference job or a claim that it has run. Randomize/interleave checkpoint and question order where operationally feasible to reduce temporal confounding. Each call starts a fresh context with the same prompt; there is no cross-call feedback, shared transcript, or answer-dependent retry. A seed number is a reproducibility aid, not proof of independent draws. Record separate stream IDs so pooled and stream-specific summaries can be compared.

## Labels, invalid outputs, and required records

Keep question ID, benchmark/version, checkpoint/revision, stream seed, call index, prompt hash, raw extracted answer, normalized answer, gold-equivalence verdict, parser version, parse status, finish reason, generated tokens, and generation timestamp. Save raw generations when licensing permits. If raw text cannot be released, release stable blinded normalized-label IDs and per-question histograms while retaining an auditable private mapping.

Freeze extraction and equivalence rules before evaluation: handle boxed answers, numeric forms, fractions, signs, units, and multiple final answers deterministically. Pool mathematically equivalent correct outputs into one correct category. Use one fixed, gold-independent equivalence rule among wrong outputs; do not invent unique labels or merge errors because doing so improves a vote. Audit a stratified development set for erroneous merges and splits, then lock the parser. Report parser errors discovered later and rerun the entire deterministic grading pass after a documented correction.

The primary rule maps unparseable/truncated-without-valid-final-answer outputs to a shared incorrect `_UNPARSEABLE_` category; every completion consumes a call. Report a prespecified sensitivity that gives each invalid output a unique wrong identity while keeping the call denominator fixed. This brackets the effect of that invalid-label equivalence convention; it is not a correction for missing data. Infrastructure failures before a completion exists follow a fixed retry limit and are logged separately; generation failures after budget consumption remain in the audit. Never rerun only low-scoring answers.

For every subset, return the gold category's fraction among tied modal categories. Integrating tie credit is deterministic and avoids random tie-breaking noise. Alternative deployment tie rules require their own explicitly named estimand.

## Estimation and uncertainty

For each recorded pool, calculate B3 and B31 by exact hypergeometric tails. Calculate R3 exactly from counts c correct, W wrong, and wrong-label counts v_j:

R3_hat = c[W(W−1)−sum_j v_j(v_j−1)] / [N(N−1)(N−2)].

Calculate plurality at k=31 using a tie-aware occupancy dynamic program, or a fixed-seed subset estimator with its Monte Carlo error separately reported if exact calculation is impractical. Fix any approximation budget and precision criterion before evaluation. Do not substitute the population formula evaluated at q_hat for the unbiased finite-pool statistic. Do not treat population sharp bounds at fitted moments as exact finite-pool confidence bounds.

Pair checkpoint contrasts within question before aggregation. Report exact recorded-pool averages as the primary descriptive estimand. A 10,000-replicate bootstrap of whole paired questions may describe question resampling while preserving both models and every stream; state that it conditions on the observed checkpoint pair and pools. It does not measure training-seed variation or guarantee coverage for a new benchmark. Report stream-specific sensitivity instead of declaring individual completions independent units. When multiple trained checkpoints are collected, preserve question × training-replicate structure; evaluation seeds are not training replicates.

Use a two-sided 95% interval for the primary endpoint. Label the k=31 interval secondary and pointwise; any additional budgets are exploratory unless a simultaneous procedure was specified. Compare the newly estimated rescue difference with the newly estimated binary break-even value, not an old pilot point estimate. Fixed-budget marginal summaries do not identify conditional dependence from cross-question correlation.

## Compute and stopping

Equal calls are primary. Report actual generated-token distributions and truncation rates by checkpoint, since the audited source averages about 606 base versus 685 RL output tokens per call. An equal-token deployment comparison requires a separate, fixed stopping policy—such as a fixed total generated-token cap with a documented policy for the last unfinished completion—and its own estimand. Do not retrospectively truncate long reasoning traces to make their cost favorable.

Stop collection at the prespecified complete design, regardless of effect direction. Pause for infrastructure or parser-integrity failures using fixed criteria, document missingness, and resume without selecting on correctness. No significance-triggered extension, best-seed selection, or repeated unreported peeking is allowed. If resources force early termination, release the partial collection with an incomplete-study label rather than relabel the outcome confirmatory.

A broader RLVR claim requires independent training/checkpoint replication and an external benchmark; ideally include at least three independent training seeds and a second model family with matched decoding. Without those, report a checkpoint-pair result. A negative or mixed finding still completes this experiment if the protocol, complete pools, exact estimators, and limitations are reported.

## Source context

Protocol baseline: [the public Qwen reproduction](https://github.com/clarachen07/limit-of-rlvr-reproduction/tree/7d4ba4179288953b3b5c7f333a83a3557de5b3f3). Prior direct RLVR-voting results: [Williams et al.](https://arxiv.org/abs/2610.00991). Collision/rescue and selection cautions: [Althoubi](https://arxiv.org/abs/2609.32035). The present prospective study tests the specific checkpoint contrast and diagnostic; it does not claim first discovery of the broad mechanism.
