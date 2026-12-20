"""Nascimentos, mortes e saldo natural por coortes (idade simples, passo anual) com TFR constante a partir de 2026.
Uso: python3 scripts/13_projecao_tfr_fixo.py ISO tfr ("0.93" ou rampa "0.77:1.0:2026:2040") nasc2025 mortes2025 ganho_e0 ("0.15" ou "0.2:20:0.12") saida.csv [tfr2025_observado]"""
import sys, json, subprocess, numpy as np, pandas as pd
iso, tfr_arg, b25, d25, ganho, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), sys.argv[5], sys.argv[6]
TFR25 = float(sys.argv[7]) if len(sys.argv)>7 else None
POP25 = float(sys.argv[8]) if len(sys.argv)>8 else None   # população de 1/jul/2025 desejada (ex.: registro civil); escala a base da ONU   # TFR observado em 2025: calibra nascimentos por unidade de TFR ao observado
SA = "/tmp/claude-1001/s/462995043670/scratchpad/sa2024.csv.gz"; Y0, YE = 2025, 2101
inp = json.load(open("data/inputs.json"))[iso]
p = pd.read_csv(SA, encoding="utf-8-sig", low_memory=False, usecols=["ISO3_code","Time","AgeGrp","PopMale","PopFemale"])
p = p[(p.ISO3_code==iso)&(p.Time==Y0)]; p = p.assign(a=p.AgeGrp.astype(str).str.replace("100+","100").astype(int)).sort_values("a")
PF, PM = p.PopFemale.values*1e3, p.PopMale.values*1e3
if POP25: _sc = POP25/(PF.sum()+PM.sum()); PF, PM = PF*_sc, PM*_sc
lt = pd.read_csv("data_raw/WPP2024_Life_Table_Abridged_Medium_1950-2023.csv.gz", encoding="utf-8-sig", low_memory=False, usecols=["ISO3_code","Time","Sex","AgeGrpStart","AgeGrpSpan","mx"])
lt = lt[(lt.ISO3_code==iso)&(lt.Time==2023)]
def base_h(sex):
    t = lt[lt.Sex==sex].sort_values("AgeGrpStart"); st = t.AgeGrpStart.values; sp = t.AgeGrpSpan.values.astype(float); sp[-1]=5
    mid = st + np.where(sp>0, sp/2, 2.5); h = np.exp(np.interp(np.arange(101), mid, np.log(t.mx.values))); h[0]=t.mx.values[0]; return h
H0 = {"F": base_h("Female"), "M": base_h("Male")}
sch = json.loads(subprocess.run(["node","scripts/10_surv_schedule.js",iso,str(ganho),str(YE)],capture_output=True,text=True,check=True).stdout)
ka = [2.5]+[5*(i+1) for i in range(20)]
def ratio(sx, y):
    b, c = sch["base"][sx], sch["years"][str(y)][sx]
    return np.interp(np.arange(101), ka, [np.log(c["b0"])/np.log(b["b0"])]+[np.log(c["s"][i])/np.log(b["s"][i]) for i in range(20)])
asfr = inp["asfr"]; gs = list(asfr.keys()); cen = [(int(g.split("-")[0])+int(g.split("-")[1])+1)/2 for g in gs]
f = np.interp(np.arange(101), cen, [asfr[g] for g in gs], left=0, right=0); f[:10]=0; f[50:]=0; fn = f/f.sum()
# TFR: "0.93" (constante desde 2026) ou "a:b:y0:y1" (a até y0, sobe linearmente até b em y1, depois b)
_t = tfr_arg.split(":")
def tfr_at(y):
    if len(_t)==1: return float(_t[0])
    a,b,y0,y1 = float(_t[0]),float(_t[1]),int(_t[2]),int(_t[3]); return a if y<=y0 else (b if y>=y1 else a+(b-a)*(y-y0)/(y1-y0))
ffab = 1/(1+float(inp["srb"])/100)
def run(k):
    F, M = PF.copy(), PM.copy(); res=[]; kb = 1.0
    for y in range(Y0, YE):
        yy = max(2023, min(y-2, 2085)); sF = np.exp(-k*H0["F"]*ratio("F",yy)); sM = np.exp(-k*H0["M"]*ratio("M",yy))
        nF = np.zeros(101); nM = np.zeros(101)
        nF[1:100] = F[:99]*sF[:99]; nM[1:100] = M[:99]*sM[:99]; nF[100] = F[99]*sF[99]+F[100]*sF[100]; nM[100] = M[99]*sM[99]+M[100]*sM[100]
        if y==Y0 and TFR25: kb = b25/TFR25/float((fn*(F+nF)/2).sum())   # calibração do nível de fecundidade ao observado em 2025
        births = b25 if y==Y0 else kb*tfr_at(y)*float((fn*(F+nF)/2).sum())
        sb = np.exp(-k*H0["F"][0]*ratio("F",yy)[0]*0.5)
        deaths = float((F*(1-sF)).sum()+(M*(1-sM)).sum()+births*(1-sb))
        pop = float(F.sum()+M.sum())
        res.append((y, births, deaths, births-deaths, pop, (births-deaths)/pop*1000))
        nF[0] = births*ffab*sb; nM[0] = births*(1-ffab)*sb; F, M = nF, nM
    return pd.DataFrame(res, columns=["ano","nasc","mortes","saldo","pop","taxa_cresc_veg_mil"]).set_index("ano")
K = 1.0
for _ in range(4): K *= d25/run(K).mortes[Y0]
r = run(K); r.to_csv(out); print(iso, "k=%.3f"%K, "(calibração de nascimentos por TFR: ver fórmula)" if TFR25 else ""); 
print(r.loc[[2025,2026,2027,2030,2035,2040,2050,2060,2075,2100]].assign(nasc=lambda x:(x.nasc/1e3).round(1),mortes=lambda x:(x.mortes/1e3).round(1),saldo=lambda x:(x.saldo/1e3).round(1),pop=lambda x:(x['pop']/1e6).round(2)).round(2).to_string())
