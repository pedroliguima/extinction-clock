// Modelo de coortes (Leslie, 5 anos, 2 sexos). Mesmo modelo do scripts/02_model.py, rodando no navegador.
// Mortalidade: tábua do país em 2023 (exata) ou, se a expectativa de vida for alterada, curvas por idade estimadas
// com todos os países-anos do WPP em função de e0 (MORT.g) + desvio do próprio país ao longo da sua trajetória (MORT.anch).
const N=21, START=2025.5, ASFR_AGES=8;
const MIGGEN=(()=>{const w=[.06,.05,.04,.08,.18,.20,.15,.09,.05,.03,.02,.02,.01,.01,.005,.005,0,0,0,0,0];const s=w.reduce((a,b)=>a+b,0);return w.map(x=>x/s)})();
// perfil por sexo (42 pesos: 21 mulheres + 21 homens, soma 1): do país (MP, resíduo demográfico) ou o genérico
function migProfile(iso,sign){const m=(typeof MP!=="undefined"&&MP[iso])||null;if(m)return sign>0?m.in:m.out;return MIGGEN.map(x=>x/2).concat(MIGGEN.map(x=>x/2))}
function survs0(L,T,e){const s=new Float64Array(N);for(let i=0;i<19;i++)s[i]=L[i+1]/L[i];s[19]=T/L[19];s[20]=Math.exp(-5/e);return s}
function e0from(b0,s){let cur=5*b0,tot=cur;for(let i=0;i<19;i++){cur*=s[i];tot+=cur}return tot+cur*s[19]}
function e0sex(L,T,e){return e0from(L[0]/5,survs0(L,T,e))}
function e0of(c){const w=1/(1+c.srb/100);return w*e0sex(c.LF,c.TF,c.eF)+(1-w)*e0sex(c.LM,c.TM,c.eM)}
function gAt(sx,i,e){const [a,b,st]=MORT.grid,v=MORT.g[sx][i];let x=(Math.min(Math.max(e,a),b)-a)/st,j=Math.min(Math.floor(x),v.length-2);return v[j]+(v[j+1]-v[j])*(x-j)}
function deltaAt(iso,sx,i,e){const A=MORT.anch[iso]&&MORT.anch[iso][sx];if(!A||!A.length)return 0;
  if(e<=A[0][0])return A[0][1][i]/1000;const n=A.length;if(e>=A[n-1][0])return A[n-1][1][i]/1000;
  for(let k=1;k<n;k++)if(e<=A[k][0]){const[e0,d0]=A[k-1],[e1,d1]=A[k];const f=(e-e0)/(e1-e0);return(d0[i]+(d1[i]-d0[i])*f)/1000}return 0}
// sobrevivência de um sexo para uma e0-alvo desse sexo
function schedule(iso,sx,e){
  const base=[];for(let i=0;i<22;i++)base.push(gAt(sx,i,e)+deltaAt(iso,sx,i,e));
  const mk=cc=>{const h=base.map(x=>Math.exp(x)*cc),s=new Float64Array(N);for(let i=0;i<19;i++)s[i]=Math.exp(-h[1+i]);s[19]=Math.exp(-h[20]);s[20]=Math.exp(-h[21]);return {b0:Math.exp(-h[0]),s}};
  let lo=0.2,hi=5;for(let it=0;it<50;it++){const m=Math.sqrt(lo*hi),r=mk(m);(e0from(r.b0,r.s)>e)?lo=m:hi=m}
  return mk(Math.sqrt(lo*hi))}
function simulate(c,{tfr,e0=null,mig=0}){
  const base=5*c.asfr.reduce((a,b)=>a+b,0), sc=base>0?tfr/base:0;
  const f=new Float64Array(N+1);for(let j=0;j<ASFR_AGES;j++)f[2+j]=c.asfr[j]*sc;
  const ffab=1/(1+c.srb/100);
  let sF,sM,b0F,b0M;
  const eNow=e0of(c);
  if(e0==null||Math.abs(e0-eNow)<0.06){sF=survs0(c.LF,c.TF,c.eF);sM=survs0(c.LM,c.TM,c.eM);b0F=c.LF[0]/5;b0M=c.LM[0]/5}
  else{const d=e0-eNow,eF=e0sex(c.LF,c.TF,c.eF)+d,eM=e0sex(c.LM,c.TM,c.eM)+d;
    const a=schedule(c.iso,"F",eF),b=schedule(c.iso,"M",eM);sF=a.s;sM=b.s;b0F=a.b0;b0M=b.b0}
  const fert=new Float64Array(N);for(let i=0;i<N-1;i++)fert[i]=5*b0F/2*(f[i]+f[i+1]*sF[i]);
  let F=Float64Array.from(c.pF),M=Float64Array.from(c.pM);
  const tot=()=>{let t=0;for(let i=0;i<N;i++)t+=F[i]+M[i];return t};
  let t0=tot(),prev=t0,k_=0,traj=[[START,t0]],ext=null,eq=null,note=null;
  const add=5*mig, pr=mig!==0?migProfile(c.iso,mig):null;
  while(k_<20000){
    let b=0;for(let i=0;i<N-1;i++)b+=fert[i]*F[i];
    const nF=new Float64Array(N),nM=new Float64Array(N);
    nF[0]=b*ffab;nM[0]=b*(1-ffab);
    for(let i=0;i<N-1;i++){nF[i+1]+=sF[i]*F[i];nM[i+1]+=sM[i]*M[i]}
    nF[N-1]+=sF[N-1]*F[N-1];nM[N-1]+=sM[N-1]*M[N-1];
    if(mig!==0)for(let i=0;i<N;i++){nF[i]=Math.max(0,nF[i]+add*pr[i]);nM[i]=Math.max(0,nM[i]+add*pr[N+i])}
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
if(typeof module!=="undefined")module.exports={simulate,e0of,schedule};
