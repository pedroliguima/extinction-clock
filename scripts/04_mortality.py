"""Curvas de mortalidade por idade em função da expectativa de vida (e0), estimadas com todos os países-anos do WPP 2024.
Para cada sexo e cada um dos 22 parâmetros de sobrevivência (nascimento, 20 passagens de grupo, grupo aberto 100+):
  log h_i = g_i(e0) + delta_i(país, e0)
 - g_i: regressão não paramétrica (mediana local em e0, suavizada) usando 1950-2023 e, para e0 altos, as projeções 2024-2100 da ONU.
 - delta: desvio do país em relação à curva global, nas suas próprias idades históricas (âncoras 1950..2023, interpolado por e0).
Saída: data/mortality.json"""
import pandas as pd, numpy as np, json, sys
R = sys.argv[1]; OUT = sys.argv[2]
clk = {r["iso"] for r in json.load(open("data/clock.json"))}
cols = ["ISO3_code","Time","Sex","AgeGrp","Lx","Tx","ex","lx"]
frames = []
for f in ["Life_Table_Abridged_Medium_1950-2023","Life_Table_Abridged_Medium_2024-2100"]:
    d = pd.read_csv(f"{R}/WPP2024_{f}.csv.gz", encoding="utf-8-sig", usecols=cols, low_memory=False)
    d = d[d.ISO3_code.isin(clk) & d.Sex.isin(["Male","Female"])]
    frames.append(d); print(f, len(d), flush=True)
D = pd.concat(frames)
GR = ["0","1-4"]+[f"{a}-{a+4}" for a in range(5,100,5)]+["100+"]
def hazards(g):
    g = g.set_index("AgeGrp"); L=g.Lx; l0=g.lx["0"]
    L5=[(L["0"]+L["1-4"])]+[L[f"{a}-{a+4}"] for a in range(5,100,5)]  # 20 grupos
    L5=np.array(L5,float); T=float(g.Tx["100+"]); e100=float(g.ex["100+"])
    h=[-np.log(L5[0]/(5*l0))]+[-np.log(L5[i+1]/L5[i]) for i in range(19)]+[-np.log(T/L5[19]), 5/e100]
    return float(g.ex["0"]), np.array(h)
rows = []   # (iso, year, sex, e0, h[22])
for (iso,yr,sx),g in D.groupby(["ISO3_code","Time","Sex"]):
    try: e0,h = hazards(g)
    except Exception: continue
    if np.all(np.isfinite(h)) and np.all(h>0): rows.append((iso,int(yr),sx[0],e0,np.log(h)))
print(len(rows), "tábuas", flush=True)
GRID = np.arange(20, 98, 1.0)
out = {"grid": [float(GRID[0]), float(GRID[-1]), 1.0], "g": {}, "anch": {}}
G = {}
for sx in "FM":
    E = np.array([r[3] for r in rows if r[2]==sx]); H = np.array([r[4] for r in rows if r[2]==sx])
    g = np.zeros((len(GRID),22))
    for j,e in enumerate(GRID):
        w = 1.0
        while True:
            m = np.abs(E-e)<=w
            if m.sum()>=25 or w>6: break
            w += 0.5
        g[j] = np.median(H[m],axis=0) if m.sum()>=8 else np.nan
    for i in range(22):  # preenche vazios com extrapolação linear nas pontas e interpolação no meio
        v = g[:,i]; ok = np.isfinite(v)
        if (~ok).any():
            x = GRID[ok]; 
            lo = x.min(); hi = x.max(); k=10
            sl_hi = np.polyfit(x[-k:], v[ok][-k:],1)[0]; sl_lo = np.polyfit(x[:k], v[ok][:k],1)[0]
            for j,e in enumerate(GRID):
                if not ok[j]:
                    v[j] = np.interp(e,x,v[ok]) if lo<=e<=hi else (v[ok][-1]+sl_hi*(e-hi) if e>hi else v[ok][0]+sl_lo*(e-lo))
        # suavização (média móvel de 7 pontos, bordas preservadas)
        pad = np.pad(v,3,mode="edge"); g[:,i] = np.convolve(pad,np.ones(7)/7,mode="valid")
    G[sx]=g; out["g"][sx]=[[round(float(x),3) for x in g[:,i]] for i in range(22)]
def gat(sx,e,i): return np.interp(e,GRID,G[sx][:,i])
YEARS = [1950,1970,1990,2010,2023]
for iso in sorted(clk):
    out["anch"][iso]={}
    for sx in "FM":
        a=[]
        for yr in YEARS:
            r=[x for x in rows if x[0]==iso and x[1]==yr and x[2]==sx]
            if not r: continue
            e0,lh=r[0][3],r[0][4]
            a.append((e0,[int(round(1000*(lh[i]-gat(sx,e0,i)))) for i in range(22)]))
        a.sort(key=lambda t:t[0]); ded=[]
        for t in a:
            if ded and t[0]-ded[-1][0]<0.5: continue
            ded.append(t)
        out["anch"][iso][sx]=[[round(e,2),d] for e,d in ded]
json.dump(out,open(OUT,"w"),separators=(",",":"))
import os; print("ok", os.path.getsize(OUT)//1024,"KB")
