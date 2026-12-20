"""Projeção por coortes em IDADE SIMPLES e ANOS (não passos de 5), com e0 subindo `ganho` anos/ano, para achar o ano em que o saldo natural fica negativo.
Uso: python3 scripts/10_coortes_pais.py ISO ganho TFR1,TFR2,... saida_dir
Requer: arquivo WPP PopulationBySingleAgeSex_Medium_2024-2100 (em SA), tábua abreviada 1950-2023 (data_raw), data/inputs.json, e a saída de 10_surv_schedule.js."""
import sys, json, subprocess, numpy as np, pandas as pd
iso, ganho, tfrs, out = sys.argv[1], float(sys.argv[2]), [float(x) for x in sys.argv[3].split(",")], sys.argv[4]
DEATHS25 = float(sys.argv[5]) if len(sys.argv)>5 else None   # mortes de 2025 (calibração); None = tábua de 2023 sem ajuste
SA = "/tmp/claude-1001/s/462995043670/scratchpad/sa2024.csv.gz"; Y0, YE = 2025, 2085
inp = json.load(open("data/inputs.json"))[iso]
# 1) população de 1/jul/2025 por idade simples (0..100+)
p = pd.read_csv(SA, encoding="utf-8-sig", low_memory=False, usecols=["ISO3_code","Time","AgeGrp","PopMale","PopFemale"])
p = p[(p.ISO3_code==iso)&(p.Time==Y0)]; p = p.assign(a=p.AgeGrp.astype(str).str.replace("100+","100").astype(int)).sort_values("a")
PF, PM = p.PopFemale.values*1e3, p.PopMale.values*1e3; assert len(PF)==101
# 2) mortalidade de base por idade simples: log-mx interpolado da tábua abreviada de 2023
lt = pd.read_csv("data_raw/WPP2024_Life_Table_Abridged_Medium_1950-2023.csv.gz", encoding="utf-8-sig", low_memory=False,
                 usecols=["ISO3_code","Time","Sex","AgeGrpStart","AgeGrpSpan","mx"])
lt = lt[(lt.ISO3_code==iso)&(lt.Time==2023)]
def base_h(sex):
    t = lt[lt.Sex==sex].sort_values("AgeGrpStart"); st = t.AgeGrpStart.values; sp = t.AgeGrpSpan.values.astype(float); sp[-1]=5
    mid = st + np.where(sp>0, sp/2, 2.5); lm = np.log(t.mx.values)
    a = np.arange(101); h = np.exp(np.interp(a, mid, lm)); h[0] = t.mx.values[0]   # idade 0 = mx do primeiro ano
    return h
H0 = {"F": base_h("Female"), "M": base_h("Male")}
# 3) razões de risco por grupo (modelo e0 do site) -> aplicadas à mortalidade de base
sch = json.loads(subprocess.run(["node","scripts/10_surv_schedule.js",iso,str(ganho),str(YE)],capture_output=True,text=True,check=True).stdout)
knots_age = [2.5]+[5*(i+1) for i in range(20)]
def ratio(sx, y):
    b, c = sch["base"][sx], sch["years"][str(y)][sx]
    r0 = np.log(c["b0"])/np.log(b["b0"]); ri = [np.log(c["s"][i])/np.log(b["s"][i]) for i in range(20)]
    return np.interp(np.arange(101), knots_age, [r0]+ri)
# 4) fecundidade por idade simples, perfil de 2023 reescalado
asfr = inp["asfr"]; gs = list(asfr.keys()); cen = [ (int(g.split("-")[0])+int(g.split("-")[1])+1)/2 for g in gs]
f = np.interp(np.arange(101), cen, [asfr[g] for g in gs], left=0, right=0); f[:10]=0; f[50:]=0
srb = float(inp["srb"]); ffab = 1/(1+srb/100)
def run(tfr, e0_sobe, k=1.0):
    F, M = PF.copy(), PM.copy(); res=[]; fs = f*tfr/f.sum()
    for y in range(Y0, YE):
        yy = y-2 if e0_sobe else 2023   # e0 sobe a partir de 2026 (2025 = tábua de 2023)
        sF = np.exp(-k*H0["F"]*(ratio("F",min(yy,YE)) if e0_sobe else 1)); sM = np.exp(-k*H0["M"]*(ratio("M",min(yy,YE)) if e0_sobe else 1))
        nF = np.zeros(101); nM = np.zeros(101)
        nF[1:100] = F[:99]*sF[:99]; nM[1:100] = M[:99]*sM[:99]; nF[100] = F[99]*sF[99]+F[100]*sF[100]; nM[100] = M[99]*sM[99]+M[100]*sM[100]
        births = float((fs*(F+nF)/2).sum())
        # nascidos sobrevivem até 1/jul do ano seguinte (meia exposição no ano, mortalidade de idade 0)
        sb = np.exp(-k*H0["F"][0]*(ratio("F",min(yy,YE))[0] if e0_sobe else 1)*0.5)
        nF[0] = births*ffab*sb; nM[0] = births*(1-ffab)*sb
        deaths = float((F*(1-sF)).sum()+(M*(1-sM)).sum()+births*(1-sb))
        res.append((y, births, deaths, births-deaths, float(F.sum()+M.sum())))
        F, M = nF, nM
    return pd.DataFrame(res, columns=["ano","nasc","mortes","saldo","pop"]).set_index("ano")
K = 1.0
if DEATHS25:
    for _ in range(4): K *= DEATHS25/run(tfrs[0], False, K).mortes[2025]
    print("fator de calibração da mortalidade:", round(K,3))
R = {}
for tfr in tfrs:
    for e in (True, False): R[(tfr,e)] = run(tfr, e, K)
pd.to_pickle(R, out+f"/{iso}_res.pkl")
for (tfr,e),d in R.items():
    neg=[y for y in d.index if (d.saldo.loc[y:]<0).all()]; prim=[y for y in d.index if d.saldo[y]<0]
    print(f"TFR {tfr} | e0 {'+%.1f/ano'%ganho if e else 'constante'}: nasc2025={d.nasc[2025]/1e3:.0f} mil, mortes2025={d.mortes[2025]/1e3:.0f} mil, saldo 2026/2030/2035/2040 = {[round(d.saldo[y]/1e3) for y in (2026,2030,2035,2040)]} mil, 1º ano negativo {prim[0] if prim else '-'}; negativo para sempre desde {neg[0] if neg else 'nunca até %d'%(YE-1)}")
