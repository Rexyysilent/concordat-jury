# Independent review of the refined threshold certificate

Reviewed the mathematical reduction and all arithmetic primitives in `code/verify_threshold_refined.js`; executed the current script independently.

This is an internal review by a separate assistant agent, not external human peer review.

## Conclusion

The verifier supports the strict enclosure

    0.57878796230648 < mu_infty^* < 0.57878796230649

under the localization and scalar reduction proved in the manuscript. No arithmetic or mathematical defect found in the reviewed code.

## Checks

- Signed BigInt division rounds down correctly, including negative nonintegral quotients; ceiling is its negative-dual.
- Multiplication considers all four products, and reciprocal reverses interval endpoints correctly on either side of zero.
- Point exponential bounds use termwise outward arithmetic through degree 100. On 0<=x<=7 the omitted-term ratios are at most 7/102, so twice the first omitted term is a valid tail bound. Negative arguments use reciprocal bounds.
- First and second derivative interval jets implement the product, inverse, and exponential chain rules with outward arithmetic.
- The scalar function is F_u(k)=exp(k(1-z_u(k)))-1-u(exp(k)-1), with z_u=(m(k)-(2u-1))/(2-2u), m(k)=1/k-1/(exp(k)-1). Its positivity is equivalent to the required tail inequality.
- Positive F'' on the local interval and the exact center enclosure justify F(k)>=F(c)-F'(c)^2/(2L). The fixed-point scale in the quadratic correction is correct.
- Outside the local interval, monotonicity of m(k) and of T_k(z) gives the claimed interval-cover lower bound. Rounded z is an upper bound, while rounded exponent k(1-z) is a lower bound.
- Dyadic subdivision covers each original closed interval without gaps. All unresolved boxes throw, so successful termination entails complete coverage.
- The rate tail k>=7 is eliminated analytically by m(k)<1/k<=1/7<2u-1.
- The lower witness has a rational decimal endpoint and positive rate, lies within the admissible support, and is evaluated by direct truncated-exponential formulas. Both its mean and strictly positive loss are enclosed outward.

Observed output after the strengthened curvature cutoff `v[0]>0.02`:

    outer leaves: 250; depth: 13
    curvature leaves: 517; depth: 10
    F'' lower: 0.02000964610613561858...
    local F lower: 1.80521948854233377247...e-14
    witness mean: 0.5787879623064822341306575464093144168994...
    witness loss: 3.83105234059876847277718230630791279813...e-16

A prior output with 305 curvature leaves used a weaker positive-curvature cutoff. The current output and generated artifacts should consistently use the current script's values.

This review does not certify uniqueness of the limiting optimizer or any finite-budget optimum. The threshold enclosure does not require either assertion.
