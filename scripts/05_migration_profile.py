"""Perfil etário (por sexo) de quem entra e de quem sai, por país, estimado como resíduo demográfico (WPP 2024).
Para cada período de 5 anos entre 2003 e 2023: migrantes da coorte = população observada no fim - população esperada só com
mortalidade (tábua de 2023) e nascimentos. Soma de 4 períodos; a parte positiva vira o perfil de entrada e a negativa, o de saída.
Quando o fluxo bruto é pequeno perto da população (resíduo = ruído), mistura-se com o perfil padrão.
Saída: data/migprof.json  {iso: {in:[42], out:[42], w: peso do dado do país, recent: migração líquida média 2015-2023 (pessoas/ano)}}"""
import pandas as pd, numpy as np, json, sys
R = sys.argv[1]; OUT = sys.argv[2]
inp = json.load(open("data/inputs.json")); clk = [r["iso"] for r in json.load(open("data/clock.json"))]
AG = [f"{a}-{a+4}" for a in range(0,100,5)]+["100+"]
pop = pd.read_csv(f"{R}/WPP2024_PopulationByAge5GroupSex_Medium.csv.gz", encoding="utf-8-sig", usecols=["ISO3_code","Time","AgeGrp","PopMale","PopFemale"], low_memory=False)
pop = pop[pop.ISO3_code.isin(clk)&pop.Time.isin([2003,2008,2013,2018,2023])]
di = pd.read_csv(f"{R}/WPP2024_Demographic_Indicators_Medium.csv.gz", encoding="utf-8-sig", usecols=["ISO3_code","Time","Births","SRB","NetMigrations"], low_memory=False)
di = di[di.ISO3_code.isin(clk)]
GEN = np.array([.06,.05,.04,.08,.18,.20,.15,.09,.05,.03,.02,.02,.01,.01,.005,.005,0,0,0,0,0]); GEN = GEN/GEN.sum()
def surv(L,T,e):
    s=np.zeros(21)
    for i in range(19): s[i]=L[i+1]/L[i]
    s[19]=T/L[19]; s[20]=np.exp(-5/e); return s
out={}
for iso in clk:
    c=inp[iso]; sx={"F":surv(c["LF"],c["T100F"],c["e100F"]),"M":surv(c["LM"],c["T100M"],c["e100M"])}
    b0={"F":c["LF"][0]/(5*1e5),"M":c["LM"][0]/(5*1e5)}   # sobrevivência do nascimento ao grupo 0-4 (média)
    P=pop[pop.ISO3_code==iso]; d=di[di.ISO3_code==iso].set_index("Time")
    res={"F":np.zeros(21),"M":np.zeros(21)}; pos={"F":np.zeros(21),"M":np.zeros(21)}; neg={"F":np.zeros(21),"M":np.zeros(21)}
    ffab=1/(1+c["srb"]/100)
    for t in [2003,2008,2013,2018]:
        for k,col in (("F","PopFemale"),("M","PopMale")):
            a=P[P.Time==t].set_index("AgeGrp")[col].reindex(AG).values*1000; b=P[P.Time==t+5].set_index("AgeGrp")[col].reindex(AG).values*1000
            exp=np.zeros(21); exp[1:]=a[:-1]*sx[k][:-1]; exp[20]+=a[20]*sx[k][20]
            births=1000*(sum(d.Births[y] for y in range(t+1,t+5))+0.5*(d.Births[t]+d.Births[t+5]))
            exp[0]=births*(ffab if k=="F" else 1-ffab)*b0[k]*5/5
            r=b-exp; pos[k]+=np.maximum(r,0); neg[k]+=np.maximum(-r,0); res[k]+=r
    pop0=sum(P[P.Time==2023].PopFemale)*1000+sum(P[P.Time==2023].PopMale)*1000
    gen=np.concatenate([GEN/2,GEN/2])
    def prof(x):
        v=np.concatenate([x["F"],x["M"]]); v[[19,20,40,41]]=0   # 95+ é ruído de mortalidade
        return v/v.sum() if v.sum()>0 else gen
    pin,pout=prof(pos),prof(neg)
    rate_in=(pos["F"].sum()+pos["M"].sum())/4/pop0; rate_out=(neg["F"].sum()+neg["M"].sum())/4/pop0
    win=min(1,rate_in/0.01); wout=min(1,rate_out/0.01)   # >=1% da população por 5 anos de fluxo bruto residual: confia no país
    pin=win*pin+(1-win)*gen; pout=wout*pout+(1-wout)*gen
    rec=d.NetMigrations.reindex(range(2015,2024)).mean()*1000
    out[iso]={"in":[round(float(x),4) for x in pin],"out":[round(float(x),4) for x in pout],"w":[round(win,2),round(wout,2)],"recent":round(float(rec))}
json.dump(out,open(OUT,"w"),separators=(",",":"))
print("ok",len(out))
for k in ["QAT","ESP","MEX","SGP","USA","BRA","SYR","IND"]:
    o=out[k]; f=lambda v:[round(sum(v[i]+v[21+i] for i in r),2) for r in (range(0,4),range(4,8),range(8,14),range(14,21))]
    print(k,"recent",o["recent"],"w",o["w"],"in 0-19/20-39/40-69/70+:",f(o["in"]),"out:",f(o["out"]),"homens(in):",round(sum(o["in"][21:]),2))
