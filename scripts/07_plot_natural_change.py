"""Imagem estática do crescimento natural do mundo, dividido entre países com saldo positivo e negativo (data/natchange.json)."""
import json, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
d = json.load(open("data/natchange.json", encoding="utf-8")); out = sys.argv[1]
Y = np.array(d["years"]); pos = np.array(d["pos"])/1e6; neg = np.array(d["neg"])/1e6; net = np.array(d["net"])/1e6; pn = np.array(d["popneg"])*100
BLUE, RED, INK, MUT = "#2a7ab8", "#d9480f", "#1f2328", "#6e7781"
plt.rcParams.update({"font.family":"DejaVu Sans","axes.spines.top":False,"axes.spines.right":False})
fig, (a, b) = plt.subplots(2, 1, figsize=(12, 8.2), gridspec_kw={"height_ratios":[3.2,1],"hspace":0.12}, sharex=True)
fig.patch.set_facecolor("white")
proj = Y > 2023
for ax in (a, b): ax.axvspan(2023.5, 2100.5, color="#f3f4f6", zorder=0)
a.bar(Y, pos, width=0.85, color=BLUE, zorder=2, label="Países com saldo natural positivo")
a.bar(Y, neg, width=0.85, color=RED, zorder=2, label="Países com saldo natural negativo")
a.plot(Y, net, color=INK, lw=2, zorder=3, label="Saldo total (crescimento da população)")
a.axhline(0, color=INK, lw=0.8, zorder=3)
a.set_ylabel("Milhões de pessoas por ano", color=INK); a.set_ylim(-38, 116)
a.set_xlim(1949, 2101); a.grid(axis="y", color="#e5e7eb", zorder=0)
h,l=a.get_legend_handles_labels();fig.legend(h,l,loc="upper left",bbox_to_anchor=(0.068,0.895),ncol=3,frameon=False,fontsize=10)
BOX=dict(boxstyle="round,pad=0.3",fc="white",ec="#d0d7de",alpha=0.95)
a.text(2062, 108, "Projeção da ONU (variante média)", color=MUT, fontsize=10, ha="center")
i90 = int(np.argmax(net)); a.annotate(f"Pico em {Y[i90]}:\n+{net[i90]:.0f} mi/ano", (Y[i90], net[i90]), (1960, 104), color=INK, fontsize=10, bbox=BOX, arrowprops=dict(arrowstyle="-", color=MUT))
a.annotate("1960: fome do Grande Salto\nAdiante (China negativa)", (1960, net[list(Y).index(1960)]), (1952, 22), color=INK, fontsize=9.5, bbox=BOX, arrowprops=dict(arrowstyle="-", color=MUT))
i22 = list(Y).index(2022); a.annotate(f"2022: a China entra\nno vermelho ({d['nneg'][i22]} países)", (2022, neg[i22]), (1993, -28), color=INK, fontsize=9.5, bbox=BOX, arrowprops=dict(arrowstyle="-", color=MUT))
iz = next(i for i, v in enumerate(net) if v < 0 and Y[i] > 2023)
a.annotate(f"{Y[iz]}: o saldo do mundo\nfica negativo", (Y[iz], 0), (2050, -29), color=INK, fontsize=9.5, bbox=BOX, arrowprops=dict(arrowstyle="-", color=MUT))
b.fill_between(Y, 0, pn, color=RED, alpha=0.3, zorder=2); b.plot(Y, pn, color=RED, lw=1.8, zorder=3)
b.set_ylim(0, 62); b.set_yticks([0, 20, 40, 60]); b.set_yticklabels(["0%", "20%", "40%", "60%"]); b.grid(axis="y", color="#e5e7eb", zorder=0)
b.set_ylabel("% da pop. mundial", color=INK, fontsize=9.5); b.text(1952, 52, "População mundial que vive em países com saldo natural negativo", color=INK, fontsize=10)
b.set_xticks(range(1950, 2101, 25))
fig.suptitle("O mundo desde 1950: quem cresce e quem encolhe", x=0.075, ha="left", fontsize=17, fontweight="bold", color=INK, y=0.975)
fig.text(0.075, 0.915, "Crescimento natural (nascimentos menos mortes) somado separadamente entre os países com saldo positivo e negativo em cada ano.", fontsize=10.5, color=MUT)
fig.text(0.075, 0.018, "Fonte: ONU, World Population Prospects 2024 (196 países independentes de fato, incl. Taiwan, Kosovo e Palestina;\nprojeção a partir de 2024, variante média). Classificação refeita a cada ano.   Extinction Clock", fontsize=8.5, color=MUT)
fig.subplots_adjust(left=0.075, right=0.98, top=0.85, bottom=0.095)
fig.savefig(out, dpi=200, facecolor="white"); print("ok", out)
