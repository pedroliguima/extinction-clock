"""Gráfico: nascimentos, mortes e saldo natural por coortes em idade simples. Uso: python3 scripts/11_plot_coortes_pais.py pkl titulo saida.png"""
import sys, pandas as pd, numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
R = pd.read_pickle(sys.argv[1]); titulo, out = sys.argv[2], sys.argv[3]
BLUE, RED, INK, MUT = "#2a7ab8", "#d9480f", "#1f2328", "#6e7781"
plt.rcParams.update({"font.family":"DejaVu Sans","axes.spines.top":False,"axes.spines.right":False})
fig, (a, b) = plt.subplots(1, 2, figsize=(13, 5.6)); fig.patch.set_facecolor("white")
d1, d0 = R[(1.19, True)], R[(1.19, False)]; x = d1.index; m = (x >= 2025) & (x <= 2060)
a.plot(x[m], d1.nasc[m]/1e3, color=BLUE, lw=2.4, label="Nascimentos (TFR 1,19)")
a.plot(x[m], d0.mortes[m]/1e3, color=RED, lw=2, ls="--", label="Mortes, e0 constante")
a.plot(x[m], d1.mortes[m]/1e3, color=RED, lw=2.4, label="Mortes, e0 +0,3/ano")
for d, c, lab in ((d0, RED, None), (d1, RED, None)):
    y = next(y for y in d.index if (d.saldo.loc[y:] < 0).all()); a.plot([y], [d.mortes[y]/1e3], "o", color=INK, zorder=5)
    a.annotate(str(y), (y, d.mortes[y]/1e3), (y+0.8, d.mortes[y]/1e3-14), fontsize=10, color=INK)
a.set_ylabel("Mil pessoas por ano", color=INK); a.set_xlim(2025, 2060); a.grid(axis="y", color="#e5e7eb"); a.legend(frameon=False, fontsize=9.5, loc="upper left")
a.set_title("Onde as curvas se cruzam", loc="left", fontsize=12, color=INK, fontweight="bold")
cores = {1.30:"#9ecae1", 1.19:BLUE, 1.10:"#08306b"}
for t in (1.30, 1.19, 1.10):
    b.plot(x[m], R[(t, True)].saldo[m]/1e3, color=cores[t], lw=2.4, label=f"TFR {str(t).replace('.',',')}, e0 +0,3/ano")
    b.plot(x[m], R[(t, False)].saldo[m]/1e3, color=cores[t], lw=1.4, ls="--")
b.axhline(0, color=INK, lw=0.8); b.set_xlim(2025, 2060); b.grid(axis="y", color="#e5e7eb")
b.set_ylabel("Saldo natural (mil/ano)", color=INK)
b.plot([], [], color=MUT, lw=1.4, ls="--", label="tracejado: e0 constante"); b.legend(frameon=False, fontsize=9.5, loc="upper right")
b.set_title("Saldo natural por cenário", loc="left", fontsize=12, color=INK, fontweight="bold")
fig.suptitle(titulo, x=0.06, ha="left", fontsize=16, fontweight="bold", color=INK, y=0.99)
fig.text(0.06, 0.012, "Projeção por coortes em idade simples e passo anual, pop. de 1/jul/2025 (ONU, WPP 2024), mortalidade calibrada a ~357 mil mortes em 2025; e0 sobe a partir de 2026 pelo modelo do Extinction Clock.\nNascimentos 2025 ≈ 402 mil (DEIS prelim. 401.245). Estimativa própria, não projeção oficial.", fontsize=8.3, color=MUT)
fig.subplots_adjust(left=0.07, right=0.98, top=0.88, bottom=0.14, wspace=0.2); fig.savefig(out, dpi=200, facecolor="white"); print("ok", out)
