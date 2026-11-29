# Independent proof check of threshold extension

Reviewed `notes/threshold_proofs.md` against the supplied v3.2 text. This is an internal independent agent check, not external peer review.

## Findings

No mathematical gap was found in the displayed arguments for finite-budget endpoint saturation, unique active endpoint at fixed absolute rate, attainment, strict threshold ordering, or the first-order asymptotic coefficient defined over all limiting maximizers.

Checks performed:

1. The adjacent-budget identity gives `h_n(x)=(x/2)F_m(1−x²)` with `a_j=binom(2j,j)/4^j`; checked explicitly at n=3 and algebraically against the coefficient ratio.
2. The recurrence `(1−t)F_m'=(F_m+1)/2−c_m t^m` and its derivative yield the positive expression for K_m. Differentiating `E_m(y)=−yF_m'(1−y)/F_m(1−y)` gives exactly `−K_m/F_m²`.
3. Centered dilation with d=1/(2b−1) keeps the new left endpoint nonnegative because feasible decreasing exponentials have a+b>1. Reflection changes sign from negative to positive, whereas the dilation ratio decreases, giving strict negative change of voting gain as claimed.
4. At a scalar active root the reflected-sign comparison forces mean greater than 1/2. The limiting s→0 root is a=0, and the s→∞ bound gives mean at most 1/2+1/s. Hence scalar maxima are attained.
5. For the strict threshold ordering argument, a nonpositive increment before the active budget forces every later increment to be strictly negative via the strict moment inequality. A small positive tilt then gives a larger feasible mean at the next odd budget.
6. For T_n~Beta((n+1)/2,(n+1)/2), the variance and fourth central moment are `1/[4(n+2)]` and `3/[16(n+2)(n+4)]`. Thus the displayed survival-function Taylor coefficients 1/8 and 1/128 are correct.
7. For L_infinity=E[g_infinity(Q)], differentiating the lower truncation at an active root gives `partial_a L=−a f(a)`. Differentiating the mean gives `partial_a M=f(a)(M−a)`. These yield the stated endpoint shift and C(s).
8. Maximizing rates are eventually in a common compact subinterval: high rates are excluded by mean≤1/2+1/s; rates tending to zero would produce a uniform limiting law. A uniform law on [a,1] with a>0 has limiting loss `−a²/[2(1−a)]<0`, and a=0 has mean1/2. Both contradict eventual feasible mean≥1/2+delta.
9. Given uniform expansion on this compact set, any limit point of maximizers lies in the limiting argmax. Evaluating at a minimizer of C over that argmax and bounding from the other side proves the `C_*/(n+2)+o(1/n)` result without a uniqueness assumption.

## Required qualifications

- Published localization is an external theorem and should be cited accurately; the draft's exclusion of the feasible Dirac at 1 by trimming is essential.
- The numerical stationary coefficient C≈0.352579 is not certified as C_* until all limiting maximizers are enclosed, or uniqueness is proved.
- Numerical finite-budget threshold estimates are distinct from global certificates.
- These within-model binary-majority theorems do not imply an RL-versus-base interaction sign or identify real answer plurality.
