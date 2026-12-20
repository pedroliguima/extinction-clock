// Sobrevivência por grupo quinquenal (modelo e0 do site) para uma trajetória de e0 que sobe `ganho` anos por ano.
// ganho: "0.3" (constante) ou "a:N:b" (a por ano nos primeiros N anos depois de 2023, depois b por ano).
// Uso: node scripts/10_surv_schedule.js ISO ganho ano_final > saída.json
const fs=require("fs");
const [,, iso, ganho, yEnd]=process.argv;
global.MORT=JSON.parse(fs.readFileSync("data/mortality.json")); global.MP={};
const html=fs.readFileSync("docs/index.html","utf8"); const m=html.match(/const CD=(\{.*?\});/s); const CD=JSON.parse(m[1]);
const c=Object.assign({iso},CD[iso]);
const {e0of,schedule}=require("./model.js");
// precisamos de e0sex e survs0: reimplementa leve (mesmas fórmulas do model.js)
const N=21;
function survs0(L,T){const s=new Float64Array(N);for(let i=0;i<19;i++)s[i]=L[i+1]/L[i];s[19]=T/L[19];s[20]=Math.exp(-5/ (c.eF||2.5));return s}
function e0from(b0,s){let cur=5*b0,tot=cur;for(let i=0;i<19;i++){cur*=s[i];tot+=cur}return tot+cur*s[19]}
const base={F:{b0:c.LF[0]/5,s:survs0(c.LF,c.TF)},M:{b0:c.LM[0]/5,s:survs0(c.LM,c.TM)}};
const e23={F:e0from(base.F.b0,base.F.s),M:e0from(base.M.b0,base.M.s)};
const out={base:{F:{b0:base.F.b0,s:[...base.F.s]},M:{b0:base.M.b0,s:[...base.M.s]}},e23,years:{}};
const gs=String(ganho).split(":").map(Number);const dE=n=>gs.length===1?gs[0]*n:gs[0]*Math.min(n,gs[1])+gs[2]*Math.max(n-gs[1],0);
for(let y=2023;y<=+yEnd;y++){const d=dE(y-2023);
  const r={};for(const sx of ["F","M"]){const e=Math.min(e23[sx]+d,96.5);if(d===0){r[sx]={b0:base[sx].b0,s:[...base[sx].s]}}else{const a=schedule(iso,sx,e);r[sx]={b0:a.b0,s:[...a.s]}}}
  out.years[y]=r}
console.log(JSON.stringify(out));
