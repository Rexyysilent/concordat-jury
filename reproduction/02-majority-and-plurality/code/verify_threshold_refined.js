// Outward integer interval certificate for the global log-concave threshold.
// No dependencies. All interval endpoints are integers at scale 10^60.
// The global reduction is proved in the accompanying manuscript.
'use strict';
const P=10n**60n;
const fl=(a,b)=>{ if(b<0n){a=-a;b=-b;} let q=a/b; return a<0n&&a%b!==0n?q-1n:q; };
const ce=(a,b)=>-fl(-a,b);
const pt=x=>[x,x];
function num(s){let [a,b='']=s.split('.');return BigInt(a)*P+BigInt((b+'0'.repeat(60)).slice(0,60));}
const zero=pt(0n),one=pt(P),two=pt(2n*P);
const add=(a,b)=>[a[0]+b[0],a[1]+b[1]];
const neg=a=>[-a[1],-a[0]];
const sub=(a,b)=>add(a,neg(b));
const mul=(a,b)=>{let v=[a[0]*b[0],a[0]*b[1],a[1]*b[0],a[1]*b[1]];return [fl(v.reduce((x,y)=>x<y?x:y),P),ce(v.reduce((x,y)=>x>y?x:y),P)];};
const inv=a=>{if(a[0]<=0n&&a[1]>=0n)throw Error('Division by zero interval');return [fl(P*P,a[1]),ce(P*P,a[0])];};
const div=(a,b)=>mul(a,inv(b));
function expPoint(x){
  if(x<0n)return inv(expPoint(-x));
  if(x>7n*P)throw Error('Exponential argument outside certified domain');
  let low=P,high=P,tl=P,th=P;
  for(let j=1n;j<=100n;j++){tl=fl(tl*x,j*P);th=ce(th*x,j*P);low+=tl;high+=th;}
  return [low,high+2n*ce(th*x,101n*P)];
}
const exp=a=>[expPoint(a[0])[0],expPoint(a[1])[1]];
const C=a=>[a,zero,zero];
const jadd=(a,b)=>a.map((x,i)=>add(x,b[i]));
const jneg=a=>a.map(neg);
const jsub=(a,b)=>jadd(a,jneg(b));
const jmul=(a,b)=>[mul(a[0],b[0]),add(mul(a[1],b[0]),mul(a[0],b[1])),add(add(mul(a[2],b[0]),mul(two,mul(a[1],b[1]))),mul(a[0],b[2]))];
const jinv=a=>{let v=inv(a[0]),v2=mul(v,v),v3=mul(v2,v);return [v,neg(mul(a[1],v2)),sub(mul(two,mul(mul(a[1],a[1]),v3)),mul(a[2],v2))];};
const jdiv=(a,b)=>jmul(a,jinv(b));
const jexp=a=>{let v=exp(a[0]);return [v,mul(v,a[1]),mul(v,add(a[2],mul(a[1],a[1])))];};
const U=num('0.57878796230649'),R=2n*U-P;
function jetF(lo,hi,target=U){
  const rr=2n*target-P;
  const k=[[lo,hi],one,zero],E=jexp(k);
  const mean=jsub(jinv(k),jinv(jsub(E,C(one))));
  const z=jdiv(jsub(mean,C(pt(rr))),C(pt(P-rr)));
  return jsub(jsub(jexp(jmul(k,jsub(C(one),z))),C(one)),jmul(C(pt(target)),jsub(E,C(one))));
}
// Bound curvature throughout a fixed neighborhood of the numerical minimizer.
const left=num('1.1'),right=num('1.3'),center=num('1.204747006851567866967933393812');
const curvatureBoxes=[[left,right,0]];
let curvatureLower=null,curvatureLeaves=0,curvatureDepth=0;
while(curvatureBoxes.length){
  const [a,b,j]=curvatureBoxes.pop(),v=jetF(a,b)[2];
  if(v[0]>num('0.02')){curvatureLower=curvatureLower===null||v[0]<curvatureLower?v[0]:curvatureLower;curvatureLeaves++;curvatureDepth=Math.max(curvatureDepth,j);continue;}
  if(j>=24)throw Error('Unresolved curvature interval');
  const t=(a+b)/2n;curvatureBoxes.push([a,t,j+1],[t,b,j+1]);
}
const fc=jetF(center,center),absSlope=fc[1].map(x=>x<0n?-x:x).reduce((x,y)=>x>y?x:y);
// Strong convexity gives F(k)>=F(c)-F'(c)^2/(2L).
const localLower=fc[0][0]-ce(absSlope*absSlope,2n*curvatureLower);
if(localLower<=0n)throw Error('Nonpositive local lower bound');
// Outside that neighborhood, use monotonicity of shape mean and tail.
const boxes=[[0n,left,0],[right,7n*P,0]];
let leaves=0,depth=0;
while(boxes.length){
  const [a,b,j]=boxes.pop();
  const M=a===0n?P/2n:ce(P*P,a)-fl(P*P,expPoint(a)[1]-P);
  const z=M<=R?0n:ce((M-R)*P,P-R);
  if(z<=P){
    const x=fl(b*(P-z),P);
    const lhs=(expPoint(x)[0]-P)*P;
    const rhs=U*(expPoint(b)[1]-P);
    if(lhs>rhs){leaves++;depth=Math.max(depth,j);continue;}
  }
  if(j>=30)throw Error('Unresolved outer interval');
  const t=(a+b)/2n;boxes.push([a,t,j+1],[t,b,j+1]);
}
// Lower certificate: fixed rational decimal witness, evaluated outward.
const a=pt(num('0.295688550966898')),s=pt(num('1.710531624191937')),d=sub(one,a);
const Eminus=sub(exp(mul(s,d)),one);
const mean=sub(add(a,inv(s)),div(d,Eminus));
const tail=div(sub(exp(div(s,two)),one),Eminus);
const loss=sub(mean,tail);
if(loss[0]<=0n||mean[0]<=num('0.57878796230648'))throw Error('Lower witness failed');
const fmt=x=>{const sign=x<0n?'-':'';x=x<0n?-x:x;return sign+(x/P).toString()+'.'+(x%P).toString().padStart(60,'0');};
console.log(JSON.stringify({
  lower:'0.57878796230648',upper:'0.57878796230649',scale:P.toString(),
  outer_leaves:leaves,outer_depth:depth,curvature_leaves:curvatureLeaves,curvature_depth:curvatureDepth,
  curvature_lower:fmt(curvatureLower),local_F_lower:fmt(localLower),
  witness_mean:mean.map(fmt),witness_tail:tail.map(fmt),witness_loss:loss.map(fmt)
},null,2));
