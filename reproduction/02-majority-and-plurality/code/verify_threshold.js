// Integer-arithmetic certificate transcribed from the supplied v3.2 draft.
const P = 10n**36n, u = 578788n*P/1000000n, r = 2n*u-P;
const up = (v,w) => (v+w-1n)/w;
function expBounds(x) {
  let low=P, high=P, termLow=P, termHigh=P;
  for (let j=1n; j<=60n; j++) {
    termLow = termLow*x/(j*P);
    termHigh = up(termHigh*x,j*P);
    low += termLow; high += termHigh;
  }
  return [low, high+2n*up(termHigh*x,61n*P)];
}
const boxes = [[0n,7n*P,0]];
let leaves=0, depth=0;
const t0=Date.now();
while (boxes.length) {
  const [a,b,j] = boxes.pop();
  const M = a===0n ? P/2n : up(P*P,a)-P*P/(expBounds(a)[1]-P);
  const z = M<=r ? 0n : up((M-r)*P,P-r);
  if (z<=P) {
    const x = b*(P-z)/P;
    const lhs = (expBounds(x)[0]-P)*P;
    const rhs = u*(expBounds(b)[1]-P);
    if (lhs>rhs) { leaves++; depth=Math.max(depth,j); continue; }
  }
  if (j>=35) throw Error('Unresolved interval');
  const t=(a+b)/2n;
  boxes.push([a,t,j+1],[t,b,j+1]);
}
if (leaves!==23821 || depth!==25) throw Error('Check failed');
console.log(JSON.stringify({upper_bound: '0.578788',accepted_subintervals:leaves,max_depth:depth,scale:P.toString(),runtime_ms:Date.now()-t0}));
