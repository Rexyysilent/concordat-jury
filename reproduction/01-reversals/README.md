# Log-Concavity Does Not Make Majority Voting Monotone

**Research draft · 19 September 2026 · Prepared by ChatGPT**

Read `paper/paper.pdf` for the 13-page article, including proofs, figures,
prior-work attribution, computational methods, limitations, and an exact
curvature certificate. This is an AI-generated, unreviewed research note.
All newly generated experiment data are synthetic. No language-model API
or external benchmark was run.

## Main results

A polynomial density

    f(q) = (3/2) q^2 (1-q) (42q^2 - 63q + 29),   0 <= q <= 1,

is strongly log-concave and has an exactly computable binary majority-vote
accuracy curve:

    A(n) = (67n^3 + 819n^2 + 2981n + 3189)
           / (128(n+2)(n+4)(n+6)),   positive odd n.

Single-call accuracy is 52.5%. The unique odd-budget maximum is at five
calls (52.9220779%); the first odd budget below single-call accuracy is 65;
the infinite-budget limit is 52.34375%.

More generally, every finite sequence of increment signs can be realized
by a strongly log-concave polynomial density arbitrarily close to Beta(2,2),
with single-call accuracy above chance. The amplitudes and single-call
margin can become extremely small. This is not a construction of infinitely
many reversals for one density, nor a theorem about arbitrary high-accuracy
LLMs, multiclass plurality, adaptive inference, or verifiers.

## What was actually run

- Exact construction of all 126 sign patterns of lengths 1 through 6,
  plus two alternating patterns of lengths 7 and 8: **128 constructions**.
- Exact integration versus the closed form at **53 odd budgets**.
- A **404-point** parameter grid: 333 strictly log-concave cases,
  including 266 with early improvement and a limit below single-call accuracy.
  The other 71 have an exact rational witness of non-log-concavity.
- **Two independent runs of 1,000,000 synthetic tasks each**, with fixed
  seeds and all results retained. They support the later decline, not the
  exact location of the shallow optimum. The primary run contains paired
  confidence intervals that miss the true differences at seven and eleven
  votes; these are discussed in the paper.
- A second arithmetic implementation using only `fractions.Fraction`
  verifies the curvature certificates, all 53 accuracy values, and 44
  prescribed moments for the eight archived alternating constructions.

## Reproduction

The full environment was tested with Python 3.13.5. Package versions are
pinned in `requirements.txt`. Install these in a virtual environment, then run:

```sh
python -m pip install -r requirements.txt
python src/run_all.py
```

To verify the archived exact certificates without installing any packages:

```sh
python src/run_all.py --verify-only
```

This verification uses only Python's standard library. It checks the
mathematical certificates supplied here; it is not a third-party peer review.
Runtime depends on the machine. All scripts use paths relative to this folder.
No credentials, network connection, or paid API is required by the scripts.

To rebuild the article, install a LaTeX distribution and run twice:

```sh
cd paper
pdflatex -interaction=nonstopmode -halt-on-error paper.tex
pdflatex -interaction=nonstopmode -halt-on-error paper.tex
```

The small exact-value `.tex` files used by the table are included. The
figures are vector PDFs, with PNG previews. `make_figures.py` regenerates them.

## Contents

`src/` contains calculation, simulation, plotting, and verification scripts.
`results/` contains the per-seed aggregate CSV/JSON results and rational certificates.
Individual task draws can be regenerated from the recorded seeds; they are not
stored as separate per-task files.
`figures/` contains four separately rendered figures.
`paper/` contains the article PDF, LaTeX source, and exact table fragments.
`notes/` records the research trajectory, source audit, and validation summary.
`MANIFEST_SHA256.json` provides hashes of the shipped files.

## Prior work and priority

The immediate starting point is Yi Liu's *When Can Voting Help, Hurt, or
Change Course? Exact Structure of Binary Test-Time Aggregation*
(arXiv:2605.05592v1, May 2026). The signed increment identity, general
nonmonotone voting examples, and finite-depth nonidentifiability are prior
results, not claimed as new here. This note addresses density-shape
restrictions. Its novelty is provisional pending a broader priority check.
See the paper and `notes/source_audit.md` for references.
