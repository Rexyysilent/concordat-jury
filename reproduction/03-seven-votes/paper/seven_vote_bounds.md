# Sharp bounds for seven-vote plurality

**Fixed correctness and wrong-answer collisions on finite and countable alphabets**  
Research note · 25 November 2026 · AI-assisted draft

How good or bad can seven-vote plurality be if we know single-call accuracy and how often two wrong answers agree? We give sharp bounds for each finite alphabet and a finite exact algorithm for the countably unlimited case. Extremizers at each finite cap can be chosen with only two different positive probabilities. The number of labels carrying those probabilities can diverge. Applied to 5,300 recorded answer pools, wrong-answer collisions reduce the width of the sharp mean-accuracy interval by 98.3% at the same observed wrong-label caps. At nine votes even three different positive probabilities can be necessary.

## 1. Counting seven-vote outcomes

Fix a question, pool all equivalent correct answers, take independent draws, and break modal ties uniformly. Let $q$ be the probability of a correct draw, $w=1-q$, and $r_i$ the probability of wrong label $i$ **conditional on an error**. Let $P_7(q,r)$ be plurality accuracy and $B_7(q)=\Pr\{\mathrm{Bin}(7,q)\ge4\}$. Write $e_i$ for the elementary symmetric functions of $r$, with $e_0=e_1=1$. Knowing the collision probability $t=\sum_i r_i^2$ fixes $e_2=(1-t)/2$. Set $e_i=0$ if there are fewer than $i$ positive entries.

**Identity.** The seven-vote rescue probability is
$$
\begin{aligned}
P_7-B_7={}&720qw^6 e_6\\
 &+210q^2w^5(e_2 e_3+2e_5)\\
 &+70q^3w^4(e_2+e_2^2-e_3-2e_4).
\end{aligned}
$$

**Proof.** With one correct draw, six distinct wrong labels give a seven-way tie. With two correct draws, the allowable wrong multiplicities are $221$, $2111$, and $11111$. After counting positions and assigning tie credit, the coefficients per distinct monomial are $210,630,2520$. In $e_2e_3$ these coefficients are $1,3,10$, giving the second line. With three correct draws, four identical wrong answers cause a loss and exactly three identical wrong answers give a tie. Writing $p_i=\sum_j r_j^i$, the conditional success probability is $1-2p_3+p_4$. Newton's identities and $\binom73=35$ give the last line. Four or more correct draws win outright. Countable alphabets follow by continuity.

With $q,t$ fixed, the objective is affine in $e_3,e_4,e_5,e_6$. This feature is the basis for the proof and algorithms below.

<div class="break"></div>

## 2. Sharp bounds for a finite alphabet

**Theorem 1.** Fix a wrong-label cap $L$ and $1/L\le t\le1$. The sharp endpoints are the smallest and largest scores in §1 over the following list.

* Include the uniform law on $k$ labels whenever $kt=1$ and $k\le L$.
* For each $2\le k\le L$ and $1\le j<k$ with $kt>1$ and $jt<1$, use $j$ copies of $a$ and $k-j$ copies of $b$, and pad with zeros. The two masses are
$$
a=\frac{1+\sqrt{(k-j)(kt-1)/j}}{k},\qquad
b=\frac{1-\sqrt{j(kt-1)/(k-j)}}{k}.
$$

**Proof.** The feasible slice of the simplex is compact. Among all maximizers choose one also maximizing $e_3$. Use the same tie-break among minimizers. Suppose three positive coordinates $x,y,z$ are distinct. Keep their sum and pair sum fixed and vary their product $v$. Their cubic retains three positive simple roots for sufficiently small perturbations of either sign. The selected coordinates have generating polynomial $1+(x+y+z)u+(xy+yz+zx)u^2+vu^3$. Multiplying by the untouched coordinates' generating polynomial shows that every global $e_i$ is affine in $v$, and that global $e_3$ has slope exactly one. At an extremum the score's slope must vanish. Increasing $v$ would preserve its value while increasing $e_3$, contradicting the tie-break. Solving the two moment constraints for the surviving one- and two-level profiles gives the list. This perturbation specializes established geometry of real-rooted polynomials [2].

**Worked example.** At $L=4$, $t=1/3$, only three candidate profiles occur. Write $a=1/4+\sqrt3/12$ and $b=1/4-\sqrt3/12$.

| Profile | Wrong distribution | Relative score |
|:--|:--|:--|
| U | $(1/3,1/3,1/3,0)$ | $(1-2q)/(54q)$ |
| V | $(a,a,b,b)$ | $(12-25q)/(576q)$ |
| W | $(1/2,1/6,1/6,1/6)$ | $(10-21q)/(432q)$ |

The relative score is $[(1-2q)/(2q)]e_3-e_4$, obtained by a common shift and a positive rescaling. As $q$ increases from 0 to 1, the minimizer switches U → V at $4/11$ and V → W at $4/9$. The maximizer switches W → U at $2/5$. The neighboring profiles tie at each corresponding switch. The phase diagram in §6 shows the accuracy differences. More generally, two candidates' score difference after division by $qw^4$ is at most quadratic in $q$. Pairwise roots and envelope comparisons determine the entire finite-cap phase diagram.

<div class="break"></div>

## 3. Removing the alphabet cap

**Theorem 2.** For $0<t\le1$, the infimum and supremum over countable probability vectors equal the endpoints over finite supports and their limits. For rational $q,t$ only finitely many exact algebraic comparisons are required.

**Approximation at fixed collision.** Keep a finite initial segment of a countable law. With tail mass $M>0$ and tail sum of squares $S$, take $N=\lceil M^2/S\rceil$. Interpolate between a uniform tail on $N$ slots and one concentrated on one slot to obtain exactly $S$. The new law differs by at most $2M$ in $\ell^1$. Increasing the retained segment sends $M$ to zero. Coupling seven draws proves convergence of the score.

**Parameters.** On a genuine two-level branch let $j$ labels be heavy, $\ell$ light, and $h$ the total heavy mass. Necessarily $1\le j<1/t$. The uniform case is handled separately. Then
$$
a=h/j,\quad b=\frac{t-h^2/j}{1-h},\quad
\ell(h)=\frac{(1-h)^2}{t-h^2/j},\quad jt\le h<\sqrt{jt}.
$$
The function $\ell(h)$ increases strictly for $h>jt$ because its derivative has the sign of $h/j-t$. The integer multiplicities start at $\ell_0=\max(1,\lceil1/t\rceil-j)$ and the inverse is
$$h=\frac{j+\sqrt{j\ell((j+\ell)t-1)}}{j+\ell}.$$

**Finite search.** For $d\ge2$, $p_d=h^d/j^{d-1}+(1-h)b^{d-1}$ is rational in $h$. Newton's identities give a rational score $G_j(h)$. Compare its values at $\ell_0$, at feasible integer neighbors of $\ell(h)$ for each interior stationary point, and at $h=\sqrt{jt}$. This exhausts the discrete extrema because the function is monotone between turning points. A constant branch needs one evaluation. The limiting endpoint has $j$ heavy atoms and an increasingly diffuse remainder. There are finitely many branches and finitely many turning points on each nonconstant branch.

**Examples.** For $q=2/5,t=1/2$, the unrestricted interval is $[7363/15625,7384/15625]$. For $q=t=1/2$ it is $[(463+153\sqrt2)/1024,687/1024]$. Two equiprobable wrong labels attain the first lower endpoint. The second is approached by one label of mass $1/\sqrt2$ and a diffuse remainder.

**Attainment.** At $0<q<1$, an actually attained endpoint must have finite support. On the fixed-$e_1,e_2$ slice, differentiate the affine form of §1 at a coordinate $x$. The derivative is a polynomial $D(x)$ of degree five with leading coefficient $-720qw^6$, since $\partial e_k/\partial x=e_{k-1}-xe_{k-2}+\cdots+(-x)^{k-1}$. Fix two unequal positive coordinates. Stationarity on the sum-and-collision slice through them and any third distinct positive coordinate forces $D(x)=\lambda+\mu x$, with the same line fixed by the first two. An infinite-support probability vector has infinitely many distinct positive masses. A polynomial of degree five cannot agree with that line at all of them.

<div class="break"></div>

## 4. No universal finite support bound

**Theorem 3 (computer-assisted).** Even at $t=1/2$, no finite cap suffices for every $q$ at which a finite minimizer exists. At $q=403/1000$ the minimum is approximately $0.477309430895394$ and its smallest attaining alphabet contains **1,147 wrong labels**. Near that minimum changing the support by one can affect accuracy by less than $10^{-14}$ in this example.

**Proof.** Only the $j=1$ branch is needed. Its heavy probability $x$ ranges from $1/2$ (including the uniform law on two labels) to $b_0=1/\sqrt2$. Remove terms independent of the profile and divide by $qw^4$ to get
$$F=35q\{[3(1-t)w-2q]e_3-4qe_4+12we_5\}+720w^2e_6.$$
Use §3 to compute $e_i$ and set $H=(x-1)^5F_x/(2x-1)$, a polynomial after cancellation. Define $q_*$ by $H(b_0,q_*)=0$ in $J=[.40314,.40315]$. The included exact certificate verifies the bracket, uniqueness, and the following signs throughout the indicated rectangles for $q\in J$. Numerically $q_*=0.40314756262909\ldots$.

| $x$ interval | Sign | $x$ interval | Sign |
|:--|:--|:--|:--|
| $[.50,.63]$ | $H<0$ | $[.63,.66]$ | $H_x>0$ |
| $[.66,.69]$ | $H>0$ | $[.69,.708]$ | $H_x<0$ |
| $[.707,.708]$ | $H_q>0$ | $[.707,.708]$ | $F<0$ |

For $x>1/2$, $F_x$ and $H$ have opposite signs. At $q=q_*$ this gives one interior maximum. Since $F(1/2,q_*)=0>F(b_0,q_*)$, the diffuse endpoint uniquely minimizes the continuous branch. No finite vector attains its value by Theorem 1 applied to each cap. Section 3 also rules out infinite-support attainment.

For $q<q_*$ sufficiently close, $H(b_0,q)<0$, so $F_x(b_0,q)>0$. Some sufficiently large finite multiplicity beats the diffuse limit, and the discrete minimum is attained. Its minimizing multiplicities diverge as $q$ increases to $q_*$. A bounded subsequence would yield a finite minimizer at $q_*$ by continuity. The finite-cap reduction rules out tied optimizers with a bounded number of labels of any other form.

**Rate.** The near-endpoint minimum $x(q)$ solves $H(x,q)=0$. The signs above give $x'(q_*)=-H_q/H_x>0$ and isolate this minimum. For $q$ close enough it beats the other endpoint. The minimizing integers are neighbors of $\ell(x(q))$. Consequently the smallest attaining support is asymptotic to $K/(q_*-q)$, where $K=(1-b_0)^2(-H_x)/(2b_0 H_q)\approx0.16923$ and derivatives are evaluated at $(b_0,q_*)$.

**Certificate.** On each rectangle the sign checker expands the target in the tensor Bernstein basis after affine rescaling to the unit square. Every value lies between its extreme coefficients. The checks use rationals and signs in $\mathbb Q(\sqrt2)$. For the 1,147-label example, the separate evaluator isolates integer neighbors of all turning points and compares algebraic values exactly.

<div class="break"></div>

## 5. Where the two-level theorem stops

At nine votes allow at most three wrong labels and set $v=e_3$. With two or fewer correct draws the correct label cannot tie or win. Enumeration at three and four correct draws gives
$$
\begin{aligned}
P_9-B_9={}&q^3w^6(840e_2v+560e_2^3+1680v^2)\\
&+q^4w^5(315e_2-315v+315e_2^2-945e_2v).
\end{aligned}
$$
This is strictly convex in $v$ for $0<q<1$. Take $q=40/109$, $t=7/18$ and $r=(1/2,1/3,1/6)$. Then $e_2=11/36$ and $v=1/36$. Completing the square gives the following exact excess above this profile's score.
$$1680q^3w^6(v-1/36)^2.$$
Equality forces $v=1/36$. Since $e_1,e_2,e_3$ determine the cubic roots, **every minimizer at this cap has three different positive probabilities** up to permutation.

**Higher-budget corollary.** For odd $k\ge5$ and finite $L$, at least one maximizer and one minimizer have at most $d=\max(2,(k-3)/2)$ distinct positive probabilities at fixed $t$. Select an optimizer and preserve its $e_1,\ldots,e_d$. When exactly one draw is correct the success term is proportional to $e_{k-1}$. Every other nonconstant term is symmetric of weighted degree at most $k-2$, giving weight $i$ to $e_i$. As $2(d+1)>k-2$, these terms are affine in the remaining elementary functions once the first $d$ are fixed. Among optimizers in the chosen slice maximize $e_{d+1}$. Apply the §2 perturbation to $d+1$ distinct positive coordinates, preserving their first $d$ elementary functions while varying their product. The same contradiction proves the result. At nine votes the bound of three levels can be necessary.

<div class="break"></div>

## 6. When does sampling seven answers help?

If the lower endpoint exceeds $q$, seven draws guarantee an improvement for every wrong-label distribution consistent with the inputs. If the upper endpoint is below $q$, every such distribution loses accuracy. When the interval straddles $q$, the sign itself is unidentified.

At $q=0.33$ and $t=1/2$, consider the two conditional error profiles below. Both have the same single-call accuracy and pair collision. Enumerating seven draws gives opposite conclusions about voting.

| Wrong-label probabilities | Seven-vote accuracy | Change from one call |
|:--|--:|--:|
| $(1/2,1/2)$ | 32.66265% | −0.33735 percentage points |
| $(2/3,1/6,1/6)$ | 33.15335% | +0.15335 percentage points |

The lower bound at $q=2/5$, $t=1/2$ is $7363/15625=47.1232\%$. Even the least favorable wrong-answer profile gains 7.1232 percentage points on a single call.

<img src="phase_diagram.svg" alt="Accuracy differences and optimizer switches for the three profiles in section 2" class="phase-plot"/>

**Figure 1.** Four possible wrong labels and collision $t=1/3$. The vertical axis is the change in seven-vote accuracy relative to profile U. The two rows below the curves identify the profiles attaining the sharp bounds. Profile definitions are in §2.

**Interpretation.** The bounds concern independent draws conditional on one question. They can be averaged over questions when question-specific inputs are known. Exact sharpness and practical accuracy differences have different scales, as the 1,147-label example illustrates. Recorded pools sampled without replacement and adaptive generation require separate scores. Section 7 applies both sampling rules to recorded answer pools.

<div class="break"></div>

## 7. Recorded-pool results on AIME and GPQA Diamond

We reanalyzed Kaihua Ding’s released answer histograms [4]. Each of 5,300 recorded pools contains 50 calls. The 265,000 calls include 95,226 correct answers. We weight each pool equally, use the recorded gold answer and keep the shared unparseable category as one wrong label. The same benchmark question can appear in several pools.

| Sampling rule and benchmark | One call | Majority correct, seven | Answer plurality, seven |
|:--|--:|--:|--:|
| With replacement · all | 35.9343% | 35.5151% | 38.2964% |
| Without replacement · all | 35.9343% | 35.4943% | 38.4858% |
| Without replacement · AIME | 23.8755% | 23.6580% | 27.5668% |
| Without replacement · GPQA Diamond | 47.9932% | 47.3305% | 49.4049% |

In the first row, each draw independently resamples the histogram. In the other rows, seven distinct recorded calls form a uniformly chosen subset. We compute both scores from exact occupancy counts and split ties uniformly. In the subset analysis, seven-vote plurality gains 2.5515 percentage points over one call while binary majority loses 0.4401 points.

**How much do collisions tell us?** For each pool, retain its correct fraction, conditional wrong-answer collision probability under resampling and observed number of wrong labels as a cap. Applying Theorem 1 separately and averaging gives a sharp interval for mean with-replacement plurality of **[38.2561%, 38.3239%]**. The full-histogram score is 38.2964%. With only correctness and the same caps, the interval is **[35.5151%, 39.5068%]**. The collision statistic reduces the width from **3.9918 to 0.0677 percentage points**, or 98.30%.

Among the 2,449 pools containing both correct and wrong answers, the entire interval lies strictly above one-call accuracy in 1,425 pools and strictly below in 1,004. Fifteen intervals straddle the one-call score, one has its lower endpoint there and four collapse to equality. Strict direction is determined in 2,429 of 2,449 mixed pools (99.18%), up from 1,931 using only correctness and the same caps. The number straddling the baseline falls from 477 to 15. The cap describes the empirical distribution. Future calls can produce unseen labels. This analysis uses existing outputs and estimates no RL training effect.

<div class="break"></div>

## Reproducing the results

**Analytical results.** The finite-alphabet evaluator uses rational and quadratic-surd arithmetic. For each proposed accuracy and collision rate, the unrestricted evaluator isolates all relevant turning points and compares real algebraic numbers. The supplied checks include 279 exact seven-vote multinomial identities, 279 bound checks, a strict comparison with the best profile on 1,146 wrong labels and 1,425 nine-vote coefficient checks.

**Data analysis.** The archive includes the original de-identified Parquet file used in §7, a SHA-256 checksum and scripts for each reported sampling rule. The histogram scores enumerate correct-answer counts and distribute the remaining votes over the observed wrong labels with exact credit for ties. A second implementation checks that the with-replacement score in every pool lies within its calculated bounds. Pool scores use equal row weights. No question text or fresh generations are needed.

**Comparison with correctness and label cap alone.** The least favorable wrong distribution concentrates all errors on one label. The most favorable distributes them uniformly over the cap. For the upper bound, condition on the correct count, counts outside a pair of wrong labels and their combined count. Correct-answer tie credit is symmetric in the pair and decreases with count imbalance. Moving the pair’s binomial parameter toward one half increases the probability of each central interval. Thus averaging two probabilities cannot lower the score, which gives the uniform maximizer by continuity.

**A test for the RL hypothesis.** A prospective comparison would pair base and RL checkpoints on the same questions and prompts. Use one batch to estimate correctness, wrong-label collisions and support coverage. Use a separate batch to measure seven-vote accuracy, retaining normalized answer identities and ties. A prespecified endpoint is the difference between checkpoints in seven-vote gain over one call. Interval estimates from finite calibration samples would need to account for unseen wrong labels and uncertainty in both inputs.

### References

1. *What correctness counts reveal about plurality voting: exact diagnostics and sharp collision bounds*, supplied research draft, 25 November 2026. This note extends its fixed-collision question from five to seven votes.
2. C. Riener and R. Schabert, [Linear slices of hyperbolic polynomials and positivity of symmetric polynomial functions](https://arxiv.org/abs/2203.08727), Journal of Pure and Applied Algebra 228 (2024), 107552.
3. Y. Sakai and K. Iwata, [Sharp bounds between two Rényi entropies of distinct positive orders](https://arxiv.org/abs/1605.00019), 2016. This treats individual norm bounds at fixed norm.
4. K. Ding, [*When LLMs Agree, Are They Right?*](https://arxiv.org/abs/2607.08065), 2026. [De-identified answer histograms](https://github.com/dingkaihua/self_consistency_as_predictor_of_accuracy), CC BY 4.0. The package gives the revision and checksum.

The package includes the editable note, evaluators, exact checks and recorded-pool analysis. Research draft, pending independent review.
