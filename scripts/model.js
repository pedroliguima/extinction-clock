// Modelo de coortes (Leslie, 5 anos, 2 sexos). Mesmo modelo do scripts/02_model.py, rodando no navegador.
const N=21, START=2025.5, ASFR_AGES=8;
// perfil etário de quem migra (0-4 … 100+), soma 1
const MIGPROF=(()=>{const w=[.06,.05,.04,.08,.18,.20,.15,.09,.05,.03,.02,.02,.01,.01,.005,.005,0,0,0,0,0];const s=w.reduce((a,b)=>a+b,0);return w.map(x=>x/s)})();
function survs(L,T,e,k){ // L: 20 valores (per l0=1), T=T100/l0, e=e100 ; k = fator de hazard
  const s=new Float64Array(N);
  for(let i=0;i<19;i++) s[i]=Math.pow(L[i+1]/L[i],k);
  s[19]=Math.pow(T/L[19],k); s[20]=Math.exp(-5*k/e); return s}
function e0sex(L,T,k){const s=survs(L,T,1,k);let cur=5*Math.pow(L[0]/5,k),tot=cur;
  for(let i=0;i<19;i++){cur*=s[i];tot+=cur} return tot+cur*s[19]}
function e0of(c,k){const w=1/(1+c.srb/100);return w*e0sex(c.LF,c.TF,k)+(1-w)*e0sex(c.LM,c.TM,k)}
function kForE0(c,target){let lo=0.02,hi=6;for(let i=0;i<60;i++){const m=(lo+hi)/2;(e0of(c,m)>target)?lo=m:hi=m}return (lo+hi)/2}
function simulate(c,{tfr,k=1,mig=0}){
  const base=5*c.asfr.reduce((a,b)=>a+b,0), sc=base>0?tfr/base:0;
  const f=new Float64Array(N+1);for(let j=0;j<ASFR_AGES;j++)f[2+j]=c.asfr[j]*sc;
  const sF=survs(c.LF,c.TF,c.eF,k),sM=survs(c.LM,c.TM,c.eM,k),ffab=1/(1+c.srb/100);
  const b0F=Math.pow(c.LF[0]/5,k)*5, b0M=Math.pow(c.LM[0]/5,k)*5; // L0'/l0 (≈ 5 * sobrevivência)
  const fert=new Float64Array(N);for(let i=0;i<N-1;i++)fert[i]=b0F/2*(f[i]+f[i+1]*sF[i]);
  let F=Float64Array.from(c.pF),M=Float64Array.from(c.pM);
  const tot=()=>{let t=0;for(let i=0;i<N;i++)t+=F[i]+M[i];return t};
  let t0=tot(),prev=t0,k_=0,traj=[[START,t0]],ext=null,eq=null,note=null;
  const add=5*mig/2;
  while(k_<20000){
    let b=0;for(let i=0;i<N-1;i++)b+=fert[i]*F[i];
    const nF=new Float64Array(N),nM=new Float64Array(N);
    nF[0]=b*ffab;nM[0]=b*(1-ffab);
    for(let i=0;i<N-1;i++){nF[i+1]+=sF[i]*F[i];nM[i+1]+=sM[i]*M[i]}
    nF[N-1]+=sF[N-1]*F[N-1];nM[N-1]+=sM[N-1]*M[N-1];
    if(mig!==0)for(let i=0;i<N;i++){nF[i]=Math.max(0,nF[i]+add*MIGPROF[i]);nM[i]=Math.max(0,nM[i]+add*MIGPROF[i])}
    F=nF;M=nM;k_++;const t=tot();const yr=START+5*k_;
    if(k_<=200||k_%20==0)traj.push([yr,t]);
    if(t<1){ext=START+5*(k_-1+Math.log(prev)/(Math.log(prev)-Math.log(Math.max(t,1e-300))));traj.push([ext,1]);break}
    const r=t/prev;
    if(t>1e13){note="cresce";break}
    if(k_>=600){
      if(mig===0){ if(r>=1-1e-12){note="cresce";break}
        ext=yr+5*Math.log(t)/(-Math.log(r));traj.push([ext,1]);break}
      else if(Math.abs(r-1)<1e-11){eq=t;note="equilibrio";break}
    }
    prev=t;
  }
  if(ext==null&&!note)note="longo";
  return {ext,eq,note,traj,pop0:t0,lam:0}}
if(typeof module!=="undefined")module.exports={simulate,e0of,kForE0};
