# Voting research: theory, identification, and reproducible evidence

Prepared for Souparna Majumder, 25 November 2026. These are AI-assisted research drafts. Human authorship and submission decisions remain open; internal proof reviews are not external peer review.

## Read the papers

1. `manuscripts/log_concave_voting.pdf`: **Sharp thresholds for majority voting with log-concave difficulty.** Complete proofs of endpoint reduction at all odd budgets, attainment, strict threshold ordering, and first-order convergence. The global limiting threshold is enclosed by exact outward integer arithmetic:

   `0.57878796230648 < mu_infinity < 0.57878796230649`.

2. `manuscripts/collision_aware_voting.pdf`: **What correctness counts reveal about plurality voting: exact diagnostics and sharp collision bounds.** Exact three/five-vote identities, sharp five-vote collision-conditioned bounds, exact subset estimators, and two public-data reanalyses.

3. `manuscripts/replication_protocol.md`: a prospective matched-checkpoint experiment. This experiment has **not** been run. No new training or inference is represented by this package.

## Main findings and their status

| Result | Status |
|---|---|
| Finite-budget log-concave threshold attained by a decreasing exponential on `[a,1]` | Analytic proof; internally cross-reviewed |
| Strictly increasing odd-budget thresholds and a positive `1/n` leading gap | Analytic proof; no optimizer-uniqueness assumption |
| Limiting threshold interval above | Global integer-arithmetic certificate, internally cross-reviewed and independently rerun during AI-assisted preparation |
| Finite-budget numerical values | Numerical optima after scalar reduction; not global interval certificates |
| Numerical leading coefficient near `0.3525793492` | Stationary-candidate value; the theorem defines the true coefficient over all limiting maximizers |
| Sharp five-vote bounds at fixed correctness and pair collision | Analytic global extremum proof; corroborated by enumeration and numerical falsification checks |
| Integer-sharp finite-pool five-vote rescue bounds from correct count, wrong count, and wrong pair collisions | Exact partition dynamic program; 1,055 comparisons with exhaustive integer partitions passed |
| RL binary interaction at three votes: `-1.49004` percentage points | Exact recorded-pool estimate; question-bootstrap uncertainty reported separately |
| RL plurality interaction at three votes: `[-6.57508, +0.54483]` points | Sharp identification interval from missing answer labels; not a confidence interval |
| Ding answer plurality improves while strict binary majority deteriorates at three/five votes | Exact descriptive recorded-pool averages; not an RL effect or independent generation replication |

## Reproduce the core results

Python 3.11+ and Node.js with BigInt support are sufficient. Install the versions listed in `requirements.txt` in an isolated environment if needed. The computations use CPUs and make no model or paid API calls.

```bash
python data/rl/fetch_counts.py
python reproduce.py
```

This reruns the refined threshold certificate, exact finite-pool subset checks, the finite-collision bound check, the paired correctness-count analysis, and the real-label plurality analysis. Detailed outputs are written under `results/`. The wrapper preserves deterministic seeds and limits numerical libraries to one thread.

```bash
python reproduce.py --figures
python reproduce.py --figures --pdf
```

`--figures` also recomputes the finite-budget numerical table and all figures. `--pdf` compiles both LaTeX manuscripts twice using `code/build_papers.py` and rejects unresolved references, missing glyphs, or overfull boxes. An installed TeX distribution with the packages listed in the sources is required. On minimal TeX installations, the helper can create temporary format/font-map caches from the installed files without downloading packages or changing system configuration. The prebuilt PDFs and all figures are included.

Optional audits:

```bash
python code/prepare_ding_data.py
python code/verify_plurality.py
node code/verify_threshold.js
```

The ingestion audit uses the included original Parquet/CSV files and requires `pyarrow`. The extended plurality check performs exhaustive small examples and constrained numerical optimizations; these checks corroborate, but do not replace, the analytic proofs. The last command reproduces the original coarser `0.578788` certificate. The supplied pilot is retained unchanged in `data/rl/pilot.py`; running it reproduces `data/rl/original_pilot_results.csv` exactly with the recorded environment.


The finite-collision check validates 1,065 exact mixed-quartic expansions and 1,055 integer-sharp bounds against complete wrong-label count partitions with `W <= 12` and `c` in `{0, 1, 2, 5}`, including a three-label cap. Its machine-readable output is `results/check_finite_collision_results.json`; the wrapper also captures `results/finite_collision_checks.log`. It can be rerun on its own:

```bash
python code/check_finite_collision.py
```

`code/finite_collision_bounds.py` exposes `rescue5_collision_bounds(c, W, K, max_labels=None)`. Here `K = sum(comb(v_i, 2))` is an integer count of wrong-answer collision pairs, not a collision probability estimate. The returned `Fraction` endpoints are sharp over compatible integer label-count vectors. This finite-pool dynamic program is distinct from the population theorem and its continuous relaxation. The independent internal review of the threshold proofs is retained in `notes/threshold_independent_review.md`.

## Data and provenance

**Qwen checkpoint comparison.** `data/rl/counts.csv` is reconstructed locally from the pinned 500-question audit by `python data/rl/fetch_counts.py`. Run this once before the checkpoint analyses. Every entry was checked against the public reproduction at <https://github.com/clarachen07/limit-of-rlvr-reproduction>, commit `7d4ba4179288953b3b5c7f333a83a3557de5b3f3`. The source audit blob is `4d30e11fcf4ca89ca41b699c682627f6d5195a08`. There are 128 recorded responses per question per checkpoint, with 39,291 base and 49,877 RL successes out of 64,000 each. The public source omits raw normalized answers. This package does not infer them. The source has no explicit repository license; no open license is assigned to it here. Source hashes and transcription validation are in `results/qwen_source_validation.json`.

**Ding answer-distribution release.** `data/ding/` contains original and transformed material from Kaihua Ding's *When LLMs Agree, Are They Right? Auditing Self-Consistency and Cross-Model Agreement as Confidence Signals*, <https://arxiv.org/abs/2607.08065v2>, repository <https://github.com/dingkaihua/self_consistency_as_predictor_of_accuracy>, commit `daa16cf0da38d6a4acb4cc30400959ba9bb41d01`. The source is licensed CC BY 4.0; see `data/ding/DING_LICENSE.txt` and <https://creativecommons.org/licenses/by/4.0/>. Changes here join model/prompt metadata to the answer histograms, recompute modal ties, and calculate exact subset voting statistics. Original question text is not redistributed. No endorsement by the source author is implied.

The Ding release has 5,300 pools, 394 cases, and 53 anonymous runners. Overlapping rows are not 5,300 independent questions. The main analysis preserves the released answer labels and gold label, with `_UNPARSEABLE_` as one shared wrong label. Thirty supplied majority-answer metadata fields are not modal; the calculations use the histograms instead, and exclusion sensitivities are included. Zero-frequency answer keys explain the difference between some reported distinct-key counts and observed positive-frequency supports. The original gold labels have not been independently regraded from question text.

## Interpreting the evidence

- Recorded-pool subset averages are exact without assuming independent generation. Their interpretation as unbiased scores for new independent calls requires conditional i.i.d. sampling.
- Correctness-only bounds describe missing label information. Bootstrap intervals describe a separate sampling model. They must not be interchanged.
- The 20,000-resample paired question bootstrap uses seed `20261125`. Its simultaneous band covers all 63 odd budgets from 3 to 127 under the stated bootstrap approximation. It does not quantify training-seed replication or establish a causal effect of RL in general.
- Population collision bounds and finite-pool subset estimators are different objects. Plugging estimated probabilities into population formulas is not an exact substitute for sampling without replacement.
- The log-concavity assumption is mathematical, not established for either empirical dataset. The empirical analyses are distribution-free over the supplied questions.
- Wrong-answer concentration and RL/plurality degradation have substantial prior literature. `notes/AUDIT.md` explains the overlap; the distinctive results are the sharpened threshold structure and exact collision-conditioned analysis.

## Package contents

`code/` contains executable analysis and verifiers; `data/` contains retained inputs; `results/` contains machine-readable outputs; `figures/` contains vector PDFs and PNG previews; `manuscripts/` contains editable LaTeX and finished PDFs; `notes/` contains detailed proof notes and literature/provenance review. Full-text caches of third-party papers are deliberately not included. `SHA256SUMS.json` records the delivered files.
