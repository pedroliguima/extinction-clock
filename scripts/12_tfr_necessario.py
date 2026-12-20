"""TFR necessário, ano a ano, para manter um número fixo de nascimentos (coortes em idade simples, passo anual, e0 +0,3/ano).
Os nascimentos-alvo entram nas coortes seguintes (consistência). Uso: python3 scripts/12_tfr_necessario.py ISO alvo saida.csv"""
import sys, json, subprocess, numpy as np, pandas as pd
iso, alvo, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
SA = "/tmp/claude-1001/s/462995043670/scratchpad/sa2024.csv.gz"; Y0, YE = 2025, 2086; ganho = 0.3
inp = json.load(open("data/inputs.json"))[iso]
p = pd.read_csv(SA, encoding="utf-8-sig", low_memory=False, usecols=["ISO3_code","Time","AgeGrp","PopMale","PopFemale"])
p = p[(p.ISO3_code==iso)&(p.Time==Y0)]; p = p.assign(a=p.AgeGrp.astype(str).str.replace("100+","100").astype(int)).sort_values("a")
PF, PM = p.PopFemale.values*1e3, p.PopMale.values*1e3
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
f = np.interp(np.arange(101), cen, [asfr[g] for g in gs], left=0, right=0); f[:10]=0; f[50:]=0; f = f/f.sum()
ffab = 1/(1+float(inp["srb"])/100)
F, M = PF.copy(), PM.copy(); rows=[]
for y in range(Y0, YE):
    yy = max(2023, min(y-2, YE)); sF = np.exp(-H0["F"]*ratio("F",yy)); sM = np.exp(-H0["M"]*ratio("M",yy))
    nF = np.zeros(101); nM = np.zeros(101)
    nF[1:100] = F[:99]*sF[:99]; nM[1:100] = M[:99]*sM[:99]; nF[100] = F[99]*sF[99]+F[100]*sF[100]; nM[100] = M[99]*sM[99]+M[100]*sM[100]
    expo = float((f*(F+nF)/2).sum())            # nascimentos por unidade de TFR
    tfr_y = alvo/expo if y>Y0 else None
    b = alvo if y>Y0 else None
    sb = np.exp(-H0["F"][0]*ratio("F",yy)[0]*0.5)
    rows.append((y, tfr_y, expo, float(F[15:50].sum())))
    if y==Y0: b = alvo   # ano-base: só a coorte de entrada é fixada
    nF[0] = b*ffab*sb; nM[0] = b*(1-ffab)*sb; F, M = nF, nM
d = pd.DataFrame(rows, columns=["ano","tfr_necessario","nasc_por_tfr","mulheres_15_49"]).set_index("ano")
d["nasc_com_tfr_1"] = d.nasc_por_tfr; d.to_csv(out); 
print(iso, "alvo", alvo); print(d.loc[[2026,2027,2028,2030,2035,2040,2045,2050,2060,2075],["tfr_necessario","mulheres_15_49"]].round(3).to_string())
