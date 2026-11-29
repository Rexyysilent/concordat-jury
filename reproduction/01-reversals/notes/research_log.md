# Research trajectory and decisions

Date: 19 September 2026. This is a narrative provenance record, not a preregistration.

1. The initial candidate topic was predicting large-budget voting accuracy
   from small voting panels. Exact moment matching suggested that finite
   prefixes can agree while large-budget performance differs.
2. The literature search located Yi Liu (2026), arXiv:2605.05592, whose
   Appendix B.2 already proves a general finite-repeat nonidentifiability
   result. This eliminated the broad proposed novelty claim. Preliminary
   moment-matching observations were not used as a contribution in the paper.
3. The same paper's discussion identifies unimodality and log-concavity as
   density-shape restrictions worth studying. The research pivoted to that
   question.
4. An antisymmetric polynomial perturbation of the symmetric Beta(2,2)
   density yielded a simple rise-and-fall example. Exact integration, an
   all-budget recurrence, and rational curvature certificates replaced
   reliance on a numerical curve or a sampled concavity test.
5. The perturbation was generalized through a positive-definite moment
   matrix. Smallness controls positive density and strong log-concavity,
   while the matrix prescribes a finite list of increment signs. A separate
   polynomial-degree argument proves eventual constant sign for each fixed
   member of the construction family.
6. All finite sign patterns through length six and alternating patterns of
   lengths seven and eight were generated and checked. The shrinking
   amplitudes are reported explicitly, rather than hidden by rescaled figures.
7. The primary million-task simulation showed the later loss but selected
   seven votes, not the true five-vote optimum. An independent seed block
   was then used for an exploratory replication. Both runs' aggregate outputs are kept; individual draws are reproducible from the recorded seeds.
   The primary seven- and eleven-vote paired intervals miss their exact
   values. No seeds or adverse outcomes were discarded.
8. A 404-point exact parameter grid and a Beta control with matched mean
   and variance were added to distinguish robustness from one chosen example.
9. The final PDF was compiled twice without LaTeX warnings and all 13 pages
   were rendered and visually reviewed. The archive includes source and
   a standard-library rational certificate checker.

The note does not assert a solved global classification of log-concave voting
curves, infinite oscillation for one log-concave density, or effects of practical
size for high-accuracy deployed models. All proposed novelty remains subject
to external review.
