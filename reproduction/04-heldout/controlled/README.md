# Controlled arithmetic policy experiment

Six policies learn addition, subtraction and multiplication modulo seven. Each uses a 64-unit tanh network with a categorical decoder over the seven residues. Supervised pretraining supplies the baseline for each initialization. Reinforcement learning starts at that baseline and receives a reward of one for a correct sampled answer. Both policies use the same inputs, output categories and sampling temperature.

The 600 training operand pairs and 220 held-out operand pairs are disjoint. Every pair has three operations, giving 660 held-out queries per seed. The experiment uses a small arithmetic classifier with explicit operand-residue features. It measures the behavior of this synthetic training procedure. Language-model evidence requires a separate comparison.

## Results

| Metric | Supervised baseline | After reinforcement learning |
|---|---:|---:|
| Exact one-call accuracy | 48.745% | 76.679% |
| Exact seven-vote accuracy | 65.075% | 88.161% |
| Seven minus one | +16.330 pp | +11.482 pp |
| Gain-prediction RMSE with calibrated correctness | 6.764 pp | 4.935 pp |
| Gain-prediction RMSE with correctness and collision | 6.415 pp | 4.555 pp |

The paired change in the incremental value of voting was −4.8485 pp (approximate 95% t interval across six seeds, −7.5023 to −2.1947). Disjoint test samples gave −4.8547 pp. The cross-validated improvement in gain-prediction RMSE was 0.3493 pp before reinforcement learning and 0.3804 pp afterward. The gain from choosing whether to vote using the extra feature was only +0.0400 and +0.0759 pp, respectively. Both paired intervals for the decision improvement include zero. The uncertainty intervals describe training and sampling seeds on this fixed task and split.

A post hoc decomposition exchanges one-call correctness and the conditional wrong-answer distributions between matched checkpoints. Averaging the two substitution orders splits the −4.8485 pp interaction into −2.6099 pp from changes in correctness and −2.2386 pp from changes in full wrong-answer distributions. The mean pair collision conditional on incorrect answers increased from 0.27395 to 0.37837. A full change in wrong-answer distribution can include higher-order changes beyond pair collision.

## Reproduction

Use Python, NumPy and SciPy. Run the following in the package directory.

    python controlled.py
    python audit.py

The original design and fixed seeds are in design.md. The first script saves one result per seed and checkpoint, paired contrasts, question-level evaluation records and all 12 trained checkpoints in one NumPy archive. Keys in the checkpoint archive encode seed, stage and weight or bias array. The second script independently checks the seven-vote expression by exhaustive label-count enumeration, recreates the training run and evaluates the post hoc decomposition. All headline quantities are also recorded in results.txt and audit.txt.
