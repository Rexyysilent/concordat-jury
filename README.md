# Concordat Jury

## When does voting beat one call?

Condorcet’s jury theorem gives a reason to ask a model the same question again. If independent votes each have the same chance of being correct, and that chance is above one half and below one, adding two voters makes an odd-sized majority more reliable. What happens when one model finds some questions easy and others nearly impossible? And when several answers are possible, how much does it matter that the model keeps making the *same* mistake? [Background on Condorcet’s jury theorem](https://plato.stanford.edu/entries/jury-theorems/)

**[Read the research draft (PDF, 69 pages)](paper/Concordat-Jury.pdf)** · [Reproduction materials](reproduction/) · [Data sources and reuse](DATA_SOURCES.md)

This AI-assisted research compilation was prepared for Souparna Majumder. The chapters are dated 25 November 2026. This public edition incorporates corrections on 29 November 2026. The proofs await independent mathematical review.

### Chapter II supplement · 12 December 2026

At **54% single-call accuracy**, three votes always improve expected accuracy under the binary model below. Five votes can hurt. One population gives **54.033065%** with three votes and **53.740466%** with five.

[Fixed-mean losses and voting thresholds (PDF, 6 pages)](paper/FixedMean.pdf) gives a one-variable formula for the worst loss at a fixed mean and bounds all 45 entries in the loss table. It also certifies the 13 finite thresholds from 3 through 10,001 votes to within 10⁻¹² in probability units. Chapter II already proves strict ordering and retains the tighter unlimited bound.

[Proof source and reproduction instructions](reproduction/06-fixed-mean/) · [Verification output](reproduction/06-fixed-mean/checked.txt)

### Three results

* **More votes can undo an early gain.** In an exact example with a smooth, strongly log-concave distribution of question difficulties, one call scores 52.5000% and five score 52.9221%. At 65 calls, accuracy first falls below the one-call score. Chapter I gives the distribution and the calculation.
* **There is a sharp worst-case threshold for binary majority.** Suppose correctness draws are independent given each question’s success probability, and those probabilities have a nondegenerate log-concave density. A mean above 0.57878796230649 guarantees that every finite odd majority of at least three beats one call. Chapter II encloses the limiting threshold between 0.57878796230648 and 0.57878796230649. The December supplement gives global bounds for all 13 finite thresholds listed in Chapter II.
* **Repeating a wrong answer changes the value of plurality.** Plurality selects the most frequent answer and splits ties uniformly. At 33% one-call accuracy, two error distributions have the same 50% chance that a pair of wrong answers match. Seven-vote plurality scores 32.663% with one and 33.153% with the other. Chapter IV gives both distributions on page 58.

### What the checkpoint results measure

On 60 AIME questions, including wrong-answer agreement reduced the root mean squared error for the predicted base-to-RL change in seven-vote gain from 7.10 to 2.64 percentage points. Direct estimation from all 512 graded calibration answers per question and checkpoint scored 1.87 points. The two checkpoints also used different answer-format instructions.

Under a common prompt and decoding protocol, the same extra statistic reduced prediction error for seven-vote gain from 7.88 to 7.29 points on 1,689 MATH500 and GSM8K questions with resolved grades. In a separate allocation study, using it to decide which half of cases received seven calls added 0.147 accuracy points. That comparison used **25 graded calibration calls plus four scored calls per case on average**.

### Explore or reproduce a result

| Question | Volume pages | Materials |
| --- | --- | --- |
| Can a smooth difficulty distribution produce voting reversals? | 5–17 | [Exact examples and simulations](reproduction/01-reversals/) |
| At what mean does majority reliably improve accuracy? | 18–33 | [Threshold certificate](reproduction/02-majority-and-plurality/code/verify_threshold_refined.js) · [Historical Figure 1, page 1](reproduction/05-history/LogConcave_Voting_ChatGPT_v3_2.pdf) |
| How much can voting hurt at a given mean? | [Supplement, pp. 3–6](paper/FixedMean.pdf#page=3) | [Fixed-mean and finite-threshold verifier](reproduction/06-fixed-mean/verify.py) |
| What can correctness counts and error collisions tell us about plurality? | 34–60 | [Three and five votes](reproduction/02-majority-and-plurality/) · [Seven votes](reproduction/03-seven-votes/) |
| How well do wrong-answer collisions predict the gain on held-out responses? | 61–68 | [Checkpoint studies and reproduction commands](reproduction/04-heldout/) |

From the repository root, use Node.js for the original limiting certificate and Python 3.10 or later for the supplement. Neither command needs extra packages.

```sh
node reproduction/02-majority-and-plurality/code/verify_threshold_refined.js
python3 reproduction/06-fixed-mean/verify.py
```

The original 69-page PDF embeds five reproduction archives for offline reading. The MATH500 audit count table and the Qwen3 frontier response records have pinned retrieval instructions in their respective packages. The chapter analyses reuse some answer pools and questions. Page 69 lists the overlap.
