"""Modelo de componentes de coorte (Leslie, passo de 5 anos, 2 sexos).
Hipóteses: fecundidade (ASFR) constante no nível mais recente, mortalidade constante (tábua de 2023), migração zero.
Saída: data/clock.json com o ano em que a população chega a 1 pessoa (ou 'nunca' se λ>=1)."""
import json, math, sys
import numpy as np

IN, OVR, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
D = json.load(open(IN)); OV = json.load(open(OVR))
AGES = ["10-14","15-19","20-24","25-29","30-34","35-39","40-44","45-49"]
START = 2025.5   # população de 1/jul/2025 (WPP 2024, variante média)
N = 21           # 0-4 ... 95-99, 100+

def surv(L, T100, e100):
    s = np.zeros(N)                       # s[i]: de i -> i+1 ; s[N-1]: permanência no 100+
    for i in range(19): s[i] = L[i+1]/L[i]          # i -> i+1 até 95-99
    s[19] = T100/L[19]
    s[20] = math.exp(-5/e100)
    return s

def leslie(rec, tfr_target):
    asfr = np.array([rec["asfr"][a] for a in AGES])
    scale = 1.0
    if tfr_target is not None:
        cur = 5*asfr.sum()
        scale = tfr_target/cur
    f = np.zeros(N); f[2:10] = asfr*scale             # grupos 10-14 .. 45-49
    sF = surv(rec["LF"], rec["T100F"], rec["e100F"]); sM = surv(rec["LM"], rec["T100M"], rec["e100M"])
    ffab = 1/(1+rec["srb"]/100)
    # sobrevivência do nascimento ao grupo 0-4 no fim do passo: L0/(5 l0)
    b0F = rec["LF"][0]/(5*1e5)*5/2; b0M = rec["LM"][0]/(5*1e5)*5/2
    # linha de nascimentos (fêmeas): 5 * f_i * (F_i + F_i+1 ...)/2 * L0/(5 l0)
    fertF = np.zeros(N)
    for i in range(N-1):
        fertF[i] = rec["LF"][0]/(2*1e5) * (f[i] + f[i+1]*sF[i])
    A = np.zeros((2*N, 2*N))                         # [F(0..N-1), M(0..N-1)]
    A[0,:N] = fertF*ffab                             # filhas
    A[N,:N] = fertF*(1-ffab)                         # filhos
    for i in range(N-1):
        A[i+1,i] = sF[i]; A[N+i+1,N+i] = sM[i]
    A[N-1,N-1] = sF[N-1]; A[2*N-1,2*N-1] = sM[N-1]
    return A

def run(rec, tfr_target):
    A = leslie(rec, tfr_target)
    v = np.array(rec["popF"]+rec["popM"], float)
    ev = np.linalg.eigvals(A); lam = float(np.max(ev.real))   # autovalor dominante por 5 anos
    TFR = 5*sum(rec["asfr"][a] for a in AGES)*(tfr_target/(5*sum(rec["asfr"][a] for a in AGES)) if tfr_target else 1)
    logs = 0.0; P0 = v.sum()
    traj = [(START, P0)]
    t = START
    if lam >= 1-1e-9:
        # cresce/estabiliza: simulamos 100 anos só para o gráfico
        w = v.copy()
        for k in range(1,21):
            w = A@w; traj.append((START+5*k, w.sum()))
        return lam, None, traj, TFR
    # simula com renormalização; acha primeiro cruzamento de P=1
    w = v.copy(); k = 0; prev = math.log(P0); ext=None
    while k < 4000:
        w = A@w; k += 1
        s = w.sum()
        cur = math.log(s)+logs
        if k<=60 or k%10==0: traj.append((START+5*k, math.exp(cur) if cur<700 else float("inf")))
        if cur <= 0:
            frac = prev/(prev-cur)
            ext = START + 5*(k-1+frac); break
        prev = cur
        if s < 1e-100 or s > 1e100:
            logs += math.log(s); w /= s; prev = math.log(1)+logs  # renorma (prev já inclui logs)
            prev = cur
        if k>=600 and ext is None:
            # estrutura etária estabilizada: extrapola exponencialmente
            ext = START + 5*(k + cur/(-math.log(lam))); break
    return lam, ext, traj, TFR

# Só países independentes: fora territórios/dependências e a Santa Sé (Vaticano).
# Mantidos: membros da ONU + Palestina (observador), Taiwan e Kosovo (de fato independentes).
EXCLUDE = set("MNP VIR GUM ASM PRI SHN AIA CYM BMU VGB TCA MSR NIU COK SPM WLF MAF BLM PYF NCL FRO JEY GGY IMN ABW CUW SXM GRL MAC HKG FLK ESH BES GIB MTQ MYT REU GLP GUF TKL VAT".split())
res = []
for iso, rec in D.items():
    if iso in EXCLUDE: continue
    o = OV.get(iso)
    tfr_t = o["tfr"] if o else None
    base_year = o["year"] if o else 2023
    lam, ext, traj, tfr_used = run(rec, tfr_t)
    P0 = float(sum(rec["popF"])+sum(rec["popM"]))
    r = dict(iso=iso, name=rec["name"], tfr=round(tfr_used,3), tfr_year=base_year, tfr_wpp23=round(rec["tfr23"],3),
             source=(o["source"] if o else "ONU WPP 2024 (estimativa 2023)"),
             pop2025=round(P0), lam5=lam, r_year=math.log(lam)/5,
             extinct_year=(None if ext is None else round(ext,1)),
             halflife_years=(None if lam>=1 else round(5*math.log(2)/(-math.log(lam)),1)),
             traj=[(round(a,1), (None if b==float("inf") else round(b,1))) for a,b in traj[:40]])
    res.append(r)
res.sort(key=lambda r: (r["extinct_year"] is None, r["extinct_year"] or 0))
json.dump(res, open(OUT,"w"), ensure_ascii=False, indent=0)
ex=[r for r in res if r["extinct_year"]]; print(len(res), "países;", len(ex), "com extinção;", len(res)-len(ex), "nunca")
for r in ex[:12]: print(r["name"], r["tfr"], r["extinct_year"])
