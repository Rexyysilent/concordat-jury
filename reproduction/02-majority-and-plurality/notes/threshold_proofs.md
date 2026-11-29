# Threshold theory: audited proofs and extensions

These derivations extend the supplied v3.2 draft. They are not a claim of independent peer review or priority. Main additions: endpoint b=1 at every finite-budget optimum; attainment and strict threshold ordering; a scalar reduction with a unique active endpoint; and an exact 1/n convergence rate with coefficient defined without assuming a unique limiting optimizer.

## 1. Localization audit

For odd n=2m+1>=3, put B_n(q)=P(Bin(n,q)>n/2), g_n(q)=q-B_n(q), and let mu_n^* be the supremum of E Q over nondegenerate log-concave densities on intervals in [0,1] satisfying E g_n(Q)>=0. Define g_infty(q)=q-1{q>1/2}, with g_infty(1/2)=1/2 for upper semicontinuity. Densities give the point zero mass.

On K=[0,1-epsilon], g_n is upper semicontinuous, the mean objective is continuous and affine, and s=0 in Fradelizi--Guedon Theorem 2 is the log-concave case. The theorem yields either a Dirac measure or a log-affine density on a segment. All feasible Dirac measures in K lie at or below 1/2. To remove the otherwise fatal feasible Dirac mass at 1, first truncate any feasible density to [0,1-epsilon]. Only points q>1/2 are removed, and g_n(q)<0 there except at q=1, a null set. Feasibility persists; means tend to the original mean. If it exceeds 1/2, the localized maximizer cannot be a Dirac measure for small epsilon. Thus the supremum above 1/2 is unchanged on restriction to nondegenerate truncated exponentials. The reverse bound is inclusion.

Reference: M. Fradelizi and O. Guedon, *The Extreme Points of Subsets of s-Concave Probabilities and a Geometric Localization Theorem*, Discrete Comput. Geom. 31 (2004), 327--335, DOI 10.1007/s00454-003-2868-y. Author PDF: https://perso.math.u-pem.fr/fradelizi.matthieu/pdf/localizationDCG.pdf (alternative https://perso.math.u-pem.fr/guedon.olivier/Articles/02/Fradelizi-Guedon.pdf). Theorem 2 also imposes a partial-integral sign condition on actual extreme points. A converse classification of all truncated exponentials is not needed here.

## 2. Reflection and the possible losing shape

Set X=2Q-1 with density rho(x); for x>0 define D(x)=rho(x)-rho(-x). For n finite,

    h_n(x)=B_n((1+x)/2)-(1+x)/2=(x/2)F_m(1-x^2),
    F_m(t)=sum_{j=1}^m a_j t^j,    a_j=binom(2j,j)/4^j.

This sums the adjacent-budget identity

    B_{2j+1}(q)-B_{2j-1}(q)
       =binom(2j-1,j)(2q-1)[q(1-q)]^j.

Hence h_n(x)>0 and h_n(x)/x strictly decreases for 0<x<1. At infinity h_infty(x)=(1-x)/2 has the same property. Also

    2mu-1=int_0^1 xD(x)dx,
    A_n-mu=int_0^1 h_n(x)D(x)dx.

A feasible exponential with mean >1/2 must straddle 1/2. With positive slope, D is positive on the reflected-support overlap. Either it is nonnegative everywhere, or its signs are positive then negative. In the latter case, with crossing c and r(x)=h_n(x)/x,

    int h_nD=r(c)int xD+int x[r(x)-r(c)]D>0.

The first term is positive, the second nonnegative, contradicting feasibility. Uniform densities are excluded by the sign of the unmatched tail. Thus any feasible exponential of mean >1/2 is decreasing, proportional to exp(-sq), s>0.

Its mean lies below its support midpoint (a+b)/2, so a+b>1. Set L=1-2a and R=2b-1. Then 0<L<R<=1, D<0 on (0,L), D>0 on (L,R), and D=0 beyond R.

## 3. Polynomial identity and endpoint saturation

### Strict geometric concavity

The function y -> F_m(1-y), 0<y<1, is strictly log-concave in log y. Equivalently E_m(y)=y(d/dy)log F_m(1-y) strictly decreases.

Put c_m=(m+1/2)a_m. The coefficient recurrence gives

    (1-t)F_m'=(F_m+1)/2-c_m t^m,
    (1-t)F_m''=3F_m'/2-c_m m t^{m-1}.

Thus

    K_m(t)=F_m F_m'+(1-t)[(F_m')^2-F_m F_m'']
          =F_m'/2+c_m t^{m-1}[mF_m-tF_m']>0.

Indeed F_m'>0 and mF_m-tF_m'=sum_{j=1}^{m-1}(m-j)a_j t^j>=0. Differentiation gives E_m'(y)=-K_m(1-y)/F_m(1-y)^2<0.

For d>1, the ratio

    r_d(x)=h_n(dx)/(d h_n(x))
          =F_m(1-d^2x^2)/F_m(1-x^2)

strictly decreases on 0<x<1/d: its derivative in log(x^2) has sign E_m(d^2x^2)-E_m(x^2)<0. It extends to zero at x=1/d.

### Every finite optimum has b=1

For a feasible decreasing exponential on [a,b] with mean >1/2 and b<1, let Q'=1/2+d(Q-1/2), d=1/(2b-1)>1. Its right endpoint is 1, left endpoint positive (a+b>1), and mean mu'=1/2+d(mu-1/2)>mu. It remains a decreasing exponential. The reflection sign pattern gives

    (A_n'-mu')/d=int_0^R h_n(x)D(x)r_d(x)dx
                 <r_d(L)int_0^R h_n(x)D(x)dx<=0.

Strictness holds on positive-length intervals on each side of L. Dilation increases the mean and makes loss strict. Thus no finite optimum can have b<1. At infinity centered dilation keeps P(Q>1/2) fixed and raises mu, proving the same conclusion.

This proves endpoint saturation, not numerical global optimality or uniqueness of the remaining scalar optimizer.

## 4. One scalar parameter and a unique active endpoint

Fix the *absolute rate* s>0, not shape s(1-a), and define

    H_n(a,s)=int_a^1 g_n(q)exp(-sq)dq.

Reflection gives H_n(0,s)>0, whereas H_n(1/2,s)<0. For 0<a<1/2,

    partial_a H_n=-g_n(a)exp(-sa)<0.

There is exactly one root a_n(s) in (0,1/2). Endpoints a<=a_n(s) are feasible; larger endpoints are not. Since the truncated mean strictly increases with a, this root is the unique best endpoint at fixed s. The proof also holds at infinity, where g_infty(a)=a on this interval.

Let

    M(a,s)=a+1/s-(1-a)/(exp(s(1-a))-1),
    phi_n(s)=M(a_n(s),s).

Then mu_n^*=max_{s>0}phi_n(s), for every finite odd n>=3 and infinity.

Every root has phi_n(s)>1/2. Its reflected density has signs negative then positive. Since h_n(x)/x strictly decreases, int h_nD=0 forces int xD>0 by the crossing comparison in Section 2 with signs reversed.

As s->0, H_n converges to the uniform expression, whose only root in [0,1/2] is a=0. Hence a_n(s)->0 and phi_n(s)->1/2. As s->infinity,

    1/2<phi_n(s)<a_n(s)+1/s<1/2+1/s,

so again phi_n(s)->1/2. Continuity follows from the nonzero endpoint derivative. Each threshold attains its maximum at finite positive rate and endpoint strictly between 0 and 1/2.

At infinity put v=s a_infty(s) and r=exp(-s/2). Direct integration gives

    (1+v)exp(-v)=r(s+r),    0<v<s/2,
    phi_infty(s)=(1+v)(1-r)/(s-rv).

The first equation has a unique root because its left side decreases for v>0. Equivalently v=-1-W_{-1}(-r(s+r)/e). The integral root is more stable near s=0.

An extra monotonicity observation (additional derivation): at any active root,

    H_{n,s}=-int_a^1 q g_n(q)exp(-sq)dq
           =-int_a^1 (q-1/2)g_n(q)exp(-sq)dq>0,

because (q-1/2)g_n(q)<0 away from 1/2. Therefore a_n'(s)=-H_s/H_a>0. On a rate interval [alpha,beta], monotonicity of the mean in a and its decrease in s imply

    phi_n(s)<=M(a_n(beta),alpha).

Together with a certified upper enclosure for a_n(beta), this yields a simple monotone interval scheme for finite-budget global upper certificates. The tail s>=1/(u-1/2) is excluded for a proposed upper bound u>1/2 by M<a+1/s<1/2+1/s. This scheme is justified analytically; its numerical implementation is separate.

## 5. Strict ordering

Let a decreasing exponential attain mu_n^*>1/2, so A_n=mu. Extend its q-density by zero and define D_q(q)=f(q)-f(1-q), q>1/2. It is negative on (1/2,1-a), positive on (1-a,1). Set w(q)=q(1-q), c=1-a, h=w(c)>0, and

    M_j=int_{1/2}^1 (2q-1)w(q)^jD_q(q)dq.

Then M_0=2mu-1>0 and A_{2j+1}-A_{2j-1}=binom(2j-1,j)M_j. Since w strictly decreases,

    M_{j+1}-hM_j
      =int_{1/2}^1 (2q-1)w(q)^j[w(q)-h]D_q(q)dq<0.

The tie A_n-A_1=0 implies a nonpositive increment through n. Every subsequent M_j is strictly negative. Thus A_{n+2}<A_n=mu. A small positive exponential tilt raises the mean (derivative Var(Q)>0), while continuity preserves strict loss at n+2. Therefore

    1/2<mu_3^*<mu_5^*<...<mu_n^*<mu_{n+2}^*<mu_infty^*.

The weak bound by infinity follows from the same recurrence: any finite failure of mean >1/2 persists at all higher odd budgets and in the limit. To prove convergence, trim arbitrarily little mass above 1/2 from an infinity-feasible density, making its loss strict at arbitrarily small change in mean. Dominated convergence B_n(q)->1{q>1/2} makes all sufficiently large odd finite budgets lose. Taking suprema gives mu_n^*->mu_infty^*.

An elementary witness, useful before scalar reduction, is Q=1/4+(3/4)X with X~Beta(1,2): E Q=1/2, E(Q-1/2)^3=1/320, and A_3-A_1=-1/160. A small positive exponential tilt raises mean and preserves loss and log-concavity.

## 6. First-order convergence without uniqueness

### Beta-threshold identity

Let T_n~Beta((n+1)/2,(n+1)/2). Since B_n(q)=P(T_n<=q),

    A_n=E S_Q(T_n),    S_Q(t)=P(Q>t).

The beta law is symmetric about 1/2, with second and fourth central moments

    1/[4(n+2)],    3/[16(n+2)(n+4)].

For a density smooth around 1/2, Taylor expansion yields

    A_n-A_infty=-f'(1/2)/[8(n+2)]+O(n^-2).

This is uniform over compact truncated-exponential families whose lower endpoints stay below 1/2 by a fixed positive amount: beta tails outside a fixed neighborhood are exponentially small and derivatives inside it are uniformly bounded. Alternatively extend the exponential survival function below its support and bound the exponentially small correction.

For f_{a,s}(q)=s exp(-s(q-a))/(1-exp(-s(1-a))), a<=q<=1,

    A_n-A_infty=s f_{a,s}(1/2)/[8(n+2)]+O(n^-2).

At fixed (a,s) a further term is

    A_n-A_infty=s f(1/2)/[8(n+2)]
              +s^3 f(1/2)/[128(n+2)(n+4)]+O(n^-3),

plus the exponentially small support correction.

### Active-curve expansion

Set a(s)=a_infty(s), phi(s)=phi_infty(s); let f_s be the active density. At its endpoint, for L_infty=M-A_infty,

    partial_a M=f_s(a)[phi(s)-a],
    partial_a L_infty=-a f_s(a)<0.

The uniform beta expansion and implicit function theorem give

    a_n(s)=a(s)-s f_s(1/2)/[8a(s)f_s(a(s))(n+2)]+O(n^-2),
    phi_n(s)=phi(s)-C(s)/(n+2)+O(n^-2),
    C(s)=s f_s(1/2)[phi(s)-a(s)]/[8a(s)]>0.

These hold uniformly on compact rate intervals inside (0,infinity).

### Threshold expansion

Let S=argmax_{s>0}phi(s), a nonempty compact set, and C_*=min_{s in S}C(s)>0. Then

    mu_infty^*-mu_n^*=C_*/(n+2)+o(1/n).

No optimizer-uniqueness or Hessian assumption is needed.

Proof: finite maximizing rates s_n lie in a common compact interval for large n. Their means eventually exceed 1/2+delta, so s_n<1/delta. They cannot tend to zero: take a convergent endpoint subsequence and pass to the uniform limiting density by dominated convergence, using B_n(q)->1{q>1/2}. A feasible uniform limit of mean >1/2 is impossible. Uniform convergence then forces all limit points of s_n into S. Evaluate phi_n at a point of S minimizing C to obtain

    mu_n^*>=mu_infty^*-C_*/(n+2)+O(n^-2).

Conversely,

    mu_n^*=phi(s_n)-C(s_n)/(n+2)+O(n^-2)
           <=mu_infty^*-C(s_n)/(n+2)+O(n^-2),

and liminf C(s_n)>=C_*. This proves the result. Since C_*>0, convergence is exactly order 1/n.

If the limiting maximizer is unique, C_* is C there. If it is also a strict nondegenerate stationary point, smooth perturbation improves the remainder to O(n^-2). These assertions require proof or a validated calculation; optimization alone does not establish them.

Numerical stationary candidate computed at high precision (not a uniqueness certificate):

    a =0.29568855096689854444805687592854577214526580300991504999
    s =1.710531624191937252520157318932156332127903738628207581317
    mu=0.57878796230648260092492769590298676733504420448268845319
    C =0.35257934917227910458.

The theorem defines C_* over all global limiting maximizers. Calling the displayed C a certified value requires enclosing every maximizing parameter; a uniqueness proof is one sufficient route.

## 7. Scope

Proven using published localization: finite-budget endpoint saturation b=1; unique active endpoint at each absolute rate; attainment; strict threshold ordering; and a positive 1/n coefficient characterized over all limiting maximizers.

Not established in these notes: numerical finite-budget global certificates; unique maximizing scalar rate; exact fixed-mean loss extremizers among general log-concave densities; empirical log-concavity of model question-difficulty distributions; or implications about differences of voting gains between base and RL-trained checkpoints. Those empirical claims must stay separate.
