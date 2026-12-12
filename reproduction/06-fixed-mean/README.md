# Fixed-mean losses and voting thresholds

[Read the Chapter II supplement](../../paper/FixedMean.pdf) · [LaTeX source](FixedMean.tex) · [Integer verifier](verify.py) · [Inputs](targets.txt) · [Recorded run](checked.txt)

The 12 December 2026 supplement addresses two questions left in the [November manuscript](../02-majority-and-plurality/manuscripts/log_concave_voting.tex). Chapter II already establishes strict threshold ordering and gives a sharper certificate for the unlimited threshold. Pages 1–2 of the supplement give a short proof of the ordering for context.

## What the calculation establishes

* **Worst loss at a fixed mean.** For any single-call mean strictly between one half and one, Theorem 2 reduces the optimization to a single exponential density on an interval ending at one. Page 6 gives bounds of radius 10⁻¹⁰ in probability units for 45 losses across nine means and five vote budgets.
* **Finite thresholds.** The checker encloses all 13 finite threshold values in the [original numerical table](../02-majority-and-plurality/results/threshold_numerics.csv) to radius 10⁻¹². For example, the 10,001-vote threshold lies between 0.578752724682 and 0.578752724684. Optimizer uniqueness remains open.
* **One population.** At exactly 54% single-call accuracy, the same conditional voting model gives about 54.033065% for three votes and 53.740466% for five. The worst-case bound for three votes guarantees improvement at that mean for every admissible population.

The model uses binary correctness votes that are independent given a question’s success probability. Those probabilities have a log-concave density. Additional dependence or a change to plurality voting can change the conclusion.

## Reproduce the intervals

From the repository root with Python 3.10 or later, run

```sh
python3 reproduction/06-fixed-mean/verify.py
```

The verifier uses the standard library and reads the inputs next to the script. Expect 59 verified intervals over 28,879 accepted subintervals and two checks on the worked example. The 59 include an unlimited-threshold cross-check. Use the [refined Chapter II certificate](../02-majority-and-plurality/code/verify_threshold_refined.js) for the tighter unlimited result.

Each input row gives the vote budget (0 means unlimited), a fixed mean or T for a threshold, the proposed interval center, and a trial exponential parameter k. The trial supplies a lower bound. For the upper bound the checker covers the continuous parameter interval by the curvature argument on page 4. For 501 votes and up, page 5 gives the beta calculation and the reduction of the upper parameter range to the unlimited check. The trial parameters need not be optimal.

To rebuild the supplement, run `pdflatex FixedMean.tex` twice from this directory using a TeX distribution with the packages listed in the source. The published copy is in `paper/FixedMean.pdf`.

This AI-generated research draft builds on Souparna Majumder’s question. The interval checks rely on the mathematical arguments in the supplement. The proofs await independent review. The November volume and its embedded reproduction archives are unchanged.
