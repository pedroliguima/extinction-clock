"""Número de países com saldo natural negativo, por ano (data/natchange.json)."""
import json, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
d = json.load(open("data/natchange.json", encoding="utf-8")); out = sys.argv[1]
Y = np.array(d["years"]); n = np.array(d["nneg"]); tot = np.array(d["npos"]) + n
RED, INK, MUT = "#d9480f", "#1f2328", "#6e7781"
plt.rcParams.update({"font.family":"DejaVu Sans","axes.spines.top":False,"axes.spines.right":False})
fig, ax = plt.subplots(figsize=(12, 6.6)); fig.patch.set_facecolor("white")
ax.axvspan(2023.5, 2100.5, color="#f3f4f6", zorder=0)
ax.fill_between(Y, 0, n, color=RED, alpha=0.28, step="mid", zorder=2); ax.step(Y, n, where="mid", color=RED, lw=2.2, zorder=3)
half = tot.max()/2; ax.axhline(half, color=MUT, ls="--", lw=1); ax.text(1952, half+3, "metade dos países", color=MUT, fontsize=10)
ax.set_xlim(1949, 2101); ax.set_ylim(0, 172); ax.set_ylabel("Número de países", color=INK)
ax.grid(axis="y", color="#e5e7eb", zorder=0); ax.set_xticks(range(1950, 2101, 25))
ax.text(2050, 165, "Projeção da ONU (variante média)", color=MUT, fontsize=10, ha="center")
BOX = dict(boxstyle="round,pad=0.3", fc="white", ec="#d0d7de", alpha=0.95)
def note(year, text, xy_off):
    i = list(Y).index(year); ax.annotate(f"{text}\n({n[i]} países)", (year, n[i]), xy_off, color=INK, fontsize=9.5, bbox=BOX, arrowprops=dict(arrowstyle="-", color=MUT), zorder=5)
note(1995, "1990–95: Leste Europeu\ne ex-URSS", (1952, 56))
note(2021, "2020–21: pandemia", (1994, 70))
yh = next(y for y,a,b in zip(Y,n,tot) if a>b-a and y>2023)
ax.annotate(f"{yh}: mais da metade\nestá em queda natural", (yh, n[list(Y).index(yh)]), (2024, 140), color=INK, fontsize=9.5, bbox=BOX, arrowprops=dict(arrowstyle="-", color=MUT), zorder=5)
ax.annotate(f"2100: {n[-1]} de {tot[-1]}", (2100, n[-1]), (2072, 150), color=INK, fontsize=9.5, bbox=BOX, arrowprops=dict(arrowstyle="-", color=MUT), zorder=5)
fig.suptitle("Quantos países têm mais mortes que nascimentos", x=0.075, ha="left", fontsize=17, fontweight="bold", color=INK, y=0.975)
fig.text(0.075, 0.905, "Países independentes de fato com mais mortes que nascimentos em cada ano (sem contar migração).", fontsize=10.5, color=MUT)
fig.text(0.075, 0.03, "Fonte: ONU, World Population Prospects 2024 (196 países independentes de fato, incl. Taiwan, Kosovo e Palestina; projeção a partir de 2024, variante média). Extinction Clock", fontsize=8.5, color=MUT)
fig.subplots_adjust(left=0.075, right=0.98, top=0.87, bottom=0.11)
fig.savefig(out, dpi=200, facecolor="white"); print("ok", out)
