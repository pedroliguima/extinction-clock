"""Crescimento natural por continente (regiões da ONU), 1950-2100, separado entre países com saldo positivo e negativo.
Uso: python3 scripts/09_plot_continentes.py data_raw img"""
import json, sys, pandas as pd, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
R, OUT = sys.argv[1], sys.argv[2]
d = pd.read_csv(f"{R}/WPP2024_Demographic_Indicators_Medium.csv.gz", encoding="utf-8-sig", low_memory=False,
                usecols=["LocID","ParentID","ISO3_code","LocTypeName","Location","Time","NatChange","TPopulation1July"])
d = d[d.Time <= 2100]
loc = d[["LocID","ParentID","Location","LocTypeName"]].drop_duplicates("LocID").set_index("LocID")
REG = {"Africa":"África","Asia":"Ásia","Europe":"Europa","Northern America":"América do Norte","Latin America and the Caribbean":"América Latina e Caribe","Oceania":"Oceania"}
def region(pid):
    for _ in range(4):
        if pid not in loc.index: return None
        n = loc.loc[pid, "Location"]
        if n in REG: return REG[n]
        pid = loc.loc[pid, "ParentID"]
indep = {r["iso"] for r in json.load(open("data/clock.json"))}
c = d[(d.LocTypeName=="Country/Area") & d.ISO3_code.isin(indep)].copy()
c["reg"] = c.ParentID.map(region); c.loc[c.ParentID==918,"reg"] = "América do Norte"   # 918 (Northern America, subregião) não vem no arquivo; assert c.reg.notna().all(), c[c.reg.isna()].Location.unique()
c["nat"] = c.NatChange*1000; c["popu"] = c.TPopulation1July*1000
BLUE, RED, INK, MUT = "#2a7ab8", "#d9480f", "#1f2328", "#6e7781"
plt.rcParams.update({"font.family":"DejaVu Sans","axes.spines.top":False,"axes.spines.right":False})
BOX = dict(boxstyle="round,pad=0.3", fc="white", ec="#d0d7de", alpha=0.95)
slug = lambda s: s.lower().replace(" ","_").replace("á","a").replace("é","e").replace("í","i").replace("ç","c").replace("ã","a")
resumo = []
for reg, g in c.groupby("reg"):
    Y = np.array(sorted(g.Time.unique())); pos=[];neg=[];net=[];pn=[];nn=[];n=[]
    for y in Y:
        h = g[g.Time==y]; p = h[h.nat>0]; q = h[h.nat<0]
        pos.append(p.nat.sum()/1e6); neg.append(q.nat.sum()/1e6); net.append(h.nat.sum()/1e6)
        pn.append(100*q.popu.sum()/h.popu.sum()); nn.append(len(q)); n.append(len(h))
    pos,neg,net,pn,nn = map(np.array,(pos,neg,net,pn,nn)); N = n[0]
    top = max(pos.max(), net.max()); bot = min(neg.min(), net.min(), 0)
    span = top - bot; ylo = bot - 0.28*span if bot < -0.02*span else -0.05*span; yhi = top + 0.30*span
    fig, (a, b) = plt.subplots(2, 1, figsize=(12, 8.2), gridspec_kw={"height_ratios":[3.2,1],"hspace":0.12}, sharex=True)
    for ax in (a, b): ax.axvspan(2023.5, 2100.5, color="#f3f4f6", zorder=0)
    a.bar(Y, pos, width=0.85, color=BLUE, zorder=2, label="Países com saldo natural positivo")
    a.bar(Y, neg, width=0.85, color=RED, zorder=2, label="Países com saldo natural negativo")
    a.plot(Y, net, color=INK, lw=2, zorder=3, label="Saldo total da região")
    a.axhline(0, color=INK, lw=0.8, zorder=3); a.set_ylim(ylo, yhi); a.set_xlim(1949, 2101)
    a.set_ylabel("Milhões de pessoas por ano", color=INK); a.grid(axis="y", color="#e5e7eb", zorder=0)
    hh, ll = a.get_legend_handles_labels(); fig.legend(hh, ll, loc="upper left", bbox_to_anchor=(0.068,0.895), ncol=3, frameon=False, fontsize=10)
    a.text(2062, yhi - 0.06*span, "Projeção da ONU (variante média)", color=MUT, fontsize=10, ha="center")
    ip = int(np.argmax(net)); lab = f"Pico em {Y[ip]}:\n{net[ip]:+.1f} mi/ano"
    xt = Y[ip] - 18 if Y[ip] > 1985 else Y[ip] + 14
    a.annotate(lab, (Y[ip], net[ip]), (xt, net[ip] + 0.17*span), color=INK, fontsize=10, bbox=BOX, arrowprops=dict(arrowstyle="-", color=MUT))
    iz = next((i for i in range(len(Y)) if net[i] < 0 and Y[i] > Y[ip]), None)
    if iz is not None:
        a.annotate(f"{Y[iz]}: o saldo da região\nfica negativo", (Y[iz], net[iz]), (Y[iz] - 6, ylo + 0.1*span), color=INK, fontsize=9.5, bbox=BOX, arrowprops=dict(arrowstyle="-", color=MUT))
    b.fill_between(Y, 0, pn, color=RED, alpha=0.3, zorder=2); b.plot(Y, pn, color=RED, lw=1.8, zorder=3)
    b.set_ylim(0, 108); b.set_yticks([0,50,100]); b.set_yticklabels(["0%","50%","100%"]); b.grid(axis="y", color="#e5e7eb", zorder=0)
    b.set_ylabel("% da pop. da região", color=INK, fontsize=9.5); b.text(1952, 78, "População da região que vive em países com saldo natural negativo", color=INK, fontsize=10)
    b.set_xticks(range(1950, 2101, 25))
    fig.suptitle(f"{reg}: quem cresce e quem encolhe", x=0.075, ha="left", fontsize=17, fontweight="bold", color=INK, y=0.975)
    fig.text(0.075, 0.915, f"Crescimento natural (nascimentos menos mortes) somado separadamente entre os países com saldo positivo e negativo ({N} países).", fontsize=10.5, color=MUT)
    fig.text(0.075, 0.018, "Fonte: ONU, World Population Prospects 2024 (países independentes de fato, incl. Taiwan, Kosovo e Palestina; regiões da ONU;\nprojeção a partir de 2024, variante média). Classificação refeita a cada ano.   Extinction Clock", fontsize=8.5, color=MUT)
    fig.subplots_adjust(left=0.075, right=0.98, top=0.85, bottom=0.095)
    f = f"{OUT}/natural_{slug(reg)}.png"; fig.savefig(f, dpi=200, facecolor="white"); plt.close(fig)
    ix = lambda y: list(Y).index(y)
    resumo.append((reg, N, Y[ip], net[ip], Y[iz] if iz is not None else None, [(y, int(nn[ix(y)]), round(pn[ix(y)])) for y in (1990, 2023, 2050, 2100)], f))
for r in resumo: print(r)
