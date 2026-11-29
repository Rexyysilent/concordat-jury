# Plurality mechanism, sharp collision bounds, and exact estimation

**Status:** all propositions stated below have analytic proofs supplied here. Computational checks corroborate the five-vote formulas and extrema; they are not the proof. The completed targeted literature comparison is in `notes/AUDIT.md`; no broad priority claim is made. The standard nonidentification of plurality from correctness alone is already in Liu (2026), Theorem 7.4, arXiv:2605.05592. Canonical probability vectors under fixed power sums are familiar from Sakai–Iwata, arXiv:1605.00019. The specific mixed quartic arising from five-vote plurality is the potentially useful new result.

## Setup

Fix one question. The pooled correct label has probability q, with 0<q<1. Write w=1−q and let r=(r_1,...,r_L) be the conditional distribution of wrong labels, so the unconditional probabilities are p_i=w r_i. Zero entries are allowed. Set s_j=sum r_i^j, t=s_2. Draw answers independently and break ties uniformly among the labels with maximal count. Let P_k be plurality success, B_k(q) strict binary-majority success for odd k, and R_k=P_k−B_k(q). Correct aliases must be pooled before applying these identities. Parse failures must have a specified label policy.

## Proposition 1: exact low-budget mechanism

For three votes,

R_3 = q w² (1−t),

P_3−q = q w [q−w t].

Thus three-vote plurality improves on one call on this question if and only if q>w t. Correctness and pairwise wrong-label collision identify the entire three-vote gain. This is a population statement; averages over questions require the corresponding within-question products, not merely average q and average t.

Proof: the only rescue event is one correct answer and two distinct wrong labels. Its probability is 3qw²(1−t), and uniform three-way tie-breaking credits one third. Add B_3=3q²−2q³ and simplify.

For five votes,

R_5 = 10q²w³(1−3t/2+s_3/2)
      +qw⁴(1−6t+3t²+8s_3−6s_4).

Proof: if there are two correct answers, three wrong answers produce rescue credit 1 when all are distinct, 1/2 when exactly two agree, and 0 when all agree. These pattern probabilities are 1−3t+2s_3, 3(t−s_3), and s_3. If there is one correct answer, four wrong answers must be all distinct, after which the correct label gets 1/5 credit. Their all-distinct probability is 24e_4(r)=1−6t+3t²+8s_3−6s_4 by Newton identities.

### Exact nonidentification beyond k=3

Take r=(1/2,1/2,0) and r'=(2/3,1/6,1/6). Both have t=1/2, hence equal P_3 at every q. Their P_5 differ by (5/18)q²(1−q)³. At q=2/5, P_3=0.424 for both; P_5=0.44704 and 0.45664, a difference of 0.0096 (0.96 percentage points). Both also have exactly the same pass@k for every k because pass@k depends only on q. This example strengthens correctness-only nonidentification to correctness-plus-collision nonidentification for five votes; do not call the broader phenomenon new.

## Theorem 2: sharp five-vote bounds from one collision statistic

Assume an alphabet cap L≥2 and 1/L≤t≤1. For t<1, set ell=ceil(1/t) and define the near-uniform vector

r_min=(a,...,a,b,0,...,0), with ell−1 copies of a,

a=[1+sqrt((ell t−1)/(ell−1))]/ell,

b=[1−sqrt((ell−1)(ell t−1))]/ell.

At reciprocal t, this is simply uniform on ell labels. Define the one-heavy vector with full L support by

r_max=(A,B,...,B),

A=[1+sqrt((L−1)(Lt−1))]/L,

B=[1−sqrt((Lt−1)/(L−1))]/L.

Then for every admissible wrong-label distribution,

R_5(q,r_min) ≤ R_5(q,r) ≤ R_5(q,r_max).

Both bounds are attained, and the same extremizers work for every q∈(0,1). At t=1 all wrong probability is on one label and R_5=0. The result for q=0 or q=1 is trivially R_5=0.

For an unrestricted finite or countable alphabet, the minimum is still attained at r_min. The sharp upper supremum is

10q²w³(1−3t/2+t^(3/2)/2)
+qw⁴(1−6t+8t^(3/2)−3t²).

For 0<t<1 the upper endpoint is approached by r_max as L→∞: one wrong label tends to mass sqrt(t) and the remaining mass becomes diffuse. It is generally a supremum, not an attained countable probability vector. At t=1 both endpoints coincide.

### Proof via a generic mixed-quartic extremum lemma

For fixed q,t, R_5 has a constant part plus the positive multiple qw³ of

F(r)=alpha sum r_i³ − beta sum r_i⁴,

alpha=8−3q, beta=6(1−q).

The key inequality is 3alpha−4beta=15q>0.

We prove that for **any alpha,beta>0 satisfying 3alpha>4beta**, F has the stated extrema on the compact set {r_i≥0, sum r_i=1, sum r_i²=t}.

1. Work on the relative interior of the support of a nonuniform extremizer. The two equality-constraint gradients are independent. Lagrange multipliers give

   f'(x)=3alpha x²−4beta x³=lambda+2nu x

   at each positive coordinate x. If there were three distinct positive coordinates a,b,c, they would be the three roots of this cubic, whose sum is 3alpha/(4beta)>1. Since each appears in a probability vector, a+b+c≤1, contradiction. Thus there are at most two positive coordinate values.

2. Suppose they are a>b>0. Subtracting their stationarity equations gives

   2nu=3alpha(a+b)−4beta(a²+ab+b²).

   Hence

   f''(a)−2nu=(a−b)[3alpha−4beta(2a+b)],

   f''(b)−2nu=−(a−b)[3alpha−4beta(a+2b)].

   If the smaller value b appears at least twice, the tangent vector that adds to one such coordinate and subtracts from the other preserves both constraints to first order. Since a+2b≤1, its second variation is strictly negative. This is impossible at a minimum. Therefore a minimum has one small coordinate and every other positive coordinate equal to a.

   If the larger value a appears at least twice, the analogous tangent direction has strictly positive second variation, because 2a+b≤1. This is impossible at a maximum. Therefore a maximum has one large coordinate and all other positive coordinates equal to b.

3. A minimum with ell positive coordinates, ell−1 at a and one at b, gives exactly r_min upon solving the constraints. Positivity of b requires 1/ell<t<1/(ell−1), which fixes ell=ceil(1/t). The uniform case t=1/ell gives the same limiting formula. Thus every possible global minimum has the claimed value.

4. A nonuniform maximum cannot leave an available coordinate at zero. Indeed, solving for lambda from the two positive roots gives

   lambda=ab[4beta(a+b)−3alpha]<0.

   Introduce a new coordinate epsilon>0 and adjust one a-coordinate and one b-coordinate to preserve the sum and sum of squares. The implicit function theorem applies since a≠b. The directional derivative of F at epsilon=0 is −lambda>0, contradicting maximality.

5. The remaining boundary case is a maximum uniform on ell<L positive coordinates, so t=1/ell. For ell≥2 put a new coordinate epsilon, shift each old coordinate down by epsilon/ell, and perturb two of them by ±d, where

   d²=epsilon/ell−epsilon²(1+1/ell)/2.

   This preserves both constraints exactly. Writing u=1/ell, the change in F is

   epsilon u²(3alpha−8beta u)+O(epsilon²)>0,

   because u≤1/2 and 3alpha>4beta. Thus the maximum has full L support. The case ell=1 is t=1 and already settled. Solving the constraints yields r_max.

6. Every finite-dimensional extremum has now been exhausted. For the countable-alphabet extension, truncate and merge the tail into one coordinate. The collision and F converge; the lower envelope is continuous across reciprocal t values, and the finite-L upper converges to the stated formula. Sharpness follows by the explicit r_max sequence.

This proof establishes exact global extrema, not merely stationary candidates.

## Theorem 3: balancing wrong-label probabilities improves plurality at every budget

At fixed q, P_k is Schur-concave as a function of r, for every positive integer k under uniform modal tie-breaking. Therefore a mean-preserving balancing transfer between any two wrong-label probabilities cannot reduce plurality accuracy. Full concentration minimizes accuracy; the uniform vector maximizes it for a fixed alphabet size. Splitting a wrong label into sublabels also cannot reduce success, by a direct samplewise coupling.

Proof: condition on the correct count j, all wrong-label counts except a chosen pair, and the total s of that pair. The first pair count is Bin(s,theta), where theta is the first probability divided by the pair's fixed total. The correct label's tie credit, as a function h(a,s−a), is symmetric and increases when the two counts are balanced. To check this, an integer transfer from a≥b+2 to (a−1,b+1) cannot raise the wrong maximum; if the old maximum equals j, it can only remove a competing tie and cannot create another. Thus h is a nonnegative linear combination of indicators of symmetric central integer intervals [r,s−r]. For such an interval,

d/dtheta Pr{r≤Bin(s,theta)≤s−r}
=s[Pr{Bin(s−1,theta)=r−1}−Pr{Bin(s−1,theta)=s−r}]≤0

when theta≥1/2; the two endpoint indices are reflections. Hence every pair balancing increases expected tie credit. Pairwise balancing characterizes majorization, giving the theorem. Cases j=0 have zero success; j>k/2 have unit success and cause no issue.

This is a probability-vector comparison at fixed q, not a statement that increasing sample budget always helps. Do not conflate the two monotonicities. General multinomial majorization results are classical; this elementary proof specializes them to tie-aware plurality and avoids an unsupported novelty claim.

## Proposition 4: sharp identification with no wrong labels retained

For any fixed finite answer pool with c correct out of N and uniformly sampled k-subsets (k odd), let J~Hypergeom(N,c,k). Over all possible assignments of wrong labels,

Pr(J>k/2) ≤ P_k ≤ Pr(J≥2)+Pr(J=1)/k.

The lower endpoint is realized by making all wrong answers identical. The upper is realized by giving every wrong response its own label. Both endpoints hold simultaneously for every subset, so the bounds are sharp for the finite-pool estimand. For i.i.d. population sampling, replace Hypergeom by Binomial; the upper endpoint is a supremum approached by diffuse wrong distributions. With a finite alphabet cap, Theorem 3 gives a sharper upper by using uniform wrong labels.

These bounds are identification bounds, not confidence intervals. Subtract opposite endpoints when comparing checkpoints; do not subtract lower from lower.

## Proposition 5: exact finite-pool plurality and unbiased estimators

Let c correct responses and wrong-label counts v_1,...,v_L form a pool of N=c+W samples. Let e_j(v) be the jth elementary symmetric polynomial in these counts. For k=3,

Rhat_3 = c[W(W−1)−sum_i v_i(v_i−1)]/[N(N−1)(N−2)].

For k=5,

Rhat_5 = {choose(c,2)[e_3(v)+(1/2)sum_i choose(v_i,2)(W−v_i)] +(c/5)e_4(v)}/choose(N,5).

Proof: enumerate subsets by the same wrong-label occupancy patterns used for Proposition 1. Both are exact averages of the corresponding fractional-success kernels over all k-subsets of the observed pool. Therefore, under conditional i.i.d. sampling, they are unbiased U-statistics for fresh-k rescue probabilities. Plugging qhat and an estimated collision ratio into population formulas is generally biased and is unnecessary.

For any k, an exact occupancy dynamic program is available. For fixed correct count j≥1 define

G_i(z,u;j)=sum_{ell=0}^{min(v_i,j−1)} choose(v_i,ell)z^ell
          +1{v_i≥j} choose(v_i,j)z^j u.

Then

Phat_k = [1/choose(N,k)] sum_{j=1}^{min(c,k)} choose(c,j)
         [z^(k−j)] integral_0^1 product_i G_i(z,u;j) du.

The coefficient of u^h counts subsets with h wrong labels tying the correct count; integration contributes the required 1/(h+1) tie credit. Dynamic programming truncates the z degree to k−j. This avoids Monte Carlo voting noise and supports exact rational arithmetic on small and moderate pools.

Logging requirements: retaining question ID, checkpoint/seed, the correct count, and a histogram of normalized wrong-label counts suffices for every fixed-budget plurality estimand. Raw text is useful for parser audits, but blinded label IDs preserve the occupancy information. Correctness-only counts suffice for binary voting and pass@k, and cannot reconstruct this histogram.

## Computation

`verify_plurality.py` and its JSON output independently checked:

- 64 exhaustive sequence enumerations for k=3 and k=5, with up to four wrong labels: maximum identity error 9.44e−15.
- 3,800 random probability vectors with 2–20 wrong labels: maximum sharp-bound numerical violation 1.50e−16.
- 1,150 successful constrained SLSQP optimizations across 3–8 wrong labels and a grid of q,t: maximum numerical violation 2.87e−13.

The theorem's analytic proof is primary. Optimization is a falsification check and does not substitute for global certification.

## Selected source context

- Yi Liu, *When can voting help, hurt, or change course? Exact structure of binary test-time aggregation*, arXiv:2605.05592, especially Theorem 7.4. Existing plurality nonidentification from q.
- Yuta Sakai and Ken-ichi Iwata, *Sharp Bounds Between Two Rényi Entropies of Distinct Positive Orders*, arXiv:1605.00019. Canonical extremizers for separate power sums under a fixed norm; relevant background, not automatically a proof for the mixed quartic.
- Maciej Skorski, *Towards More Efficient Rényi Entropy Estimation*, Entropy 2023, https://pmc.ncbi.nlm.nih.gov/articles/PMC9955260/. Collision power sums and U-statistics are established statistical tools.
- Marshall, Olkin, Arnold, *Inequalities: Theory of Majorization and Its Applications*, second edition, Chapter 11 E.11; multinomial box-event Schur concavity is classical. We give a self-contained specialized proof and do not claim a new general majorization theorem.

## Critical estimand distinction

The sharp five-vote bounds in Theorem 2 concern independent draws from a probability vector. They cannot be applied as exact finite-pool bounds by substituting qhat=c/N and an unbiased pair-collision estimate. The finite-pool target draws without replacement. If Theorem 2 is illustrated on an empirical categorical distribution, use qhat=c/N and t=sum_i(v_i/W)^2, and label the result as the with-replacement empirical-law target. For inferential claims about the population target, uncertainty in q,t and model assumptions must also be accounted for. Proposition 5 instead estimates the target by an unbiased U-statistic and exactly describes the without-replacement recorded-pool average.

Exact finite-pool API: `plurality_exact.py`; exhaustive rational checks: `check_exact_pool.py`, 60 passed. Functions accept `[c, *wrong_label_counts]` and return `fractions.Fraction`. `binary_pool` is strict binary majority, while `plurality_pool` supports odd or even k with the prescribed uniform modal tie rule.
