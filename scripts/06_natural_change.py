"""Crescimento vegetativo (nascimentos - mortes) dos 196 países independentes de fato, 1950-2100 (WPP 2024), separado entre países com saldo natural positivo e negativo em cada ano.
Saída: data/natchange.json"""
import pandas as pd, numpy as np, json, sys
R = sys.argv[1]; OUT = sys.argv[2]
d = pd.read_csv(f"{R}/WPP2024_Demographic_Indicators_Medium.csv.gz", encoding="utf-8-sig", low_memory=False,
                usecols=["ISO3_code","LocTypeName","Location","Time","NatChange","TPopulation1July","Births","Deaths"])
d = d[(d.LocTypeName=="Country/Area")&(d.Time<=2100)].dropna(subset=["ISO3_code"]).copy()
d = d[d.ISO3_code.isin({r["iso"] for r in json.load(open("data/clock.json"))})].copy()
d["nat"] = d.NatChange*1000; d["popu"] = d.TPopulation1July*1000
pt = json.load(open("data/nomes_pt.json"))
INDEP = {r["iso"] for r in json.load(open("data/clock.json"))}   # 196 países independentes de fato (193 da ONU + Palestina, Taiwan, Kosovo)
yrs = sorted(d.Time.unique()); out = {"years":[int(y) for y in yrs],"pos":[],"neg":[],"net":[],"npos":[],"nneg":[],"popneg":[],"pop":[],"top_neg":[],"top_pos":[],"births":[],"deaths":[]}
for y in yrs:
    g = d[d.Time==y]; p = g[g.nat>0]; n = g[g.nat<0]
    out["pos"].append(round(p.nat.sum())); out["neg"].append(round(n.nat.sum())); out["net"].append(round(g.nat.sum()))
    out["npos"].append(int(len(p))); out["nneg"].append(int(len(n)))
    out["pop"].append(round(g.popu.sum())); out["popneg"].append(round(float(n.popu.sum()/g.popu.sum()),4))
    out["births"].append(round(g.Births.sum()*1000)); out["deaths"].append(round(g.Deaths.sum()*1000))
    f=lambda x,asc:[[pt.get(r.ISO3_code,r.Location),round(r.nat)] for r in x.sort_values("nat",ascending=asc).head(6).itertuples()]
    out["top_neg"].append(f(n[n.ISO3_code.isin(pt)],True)); out["top_pos"].append(f(p[p.ISO3_code.isin(pt)],False))
json.dump(out,open(OUT,"w"),ensure_ascii=False,separators=(",",":"))
for y in [1950,1975,2000,2010,2020,2023,2030,2050,2075,2100]:
    i=out["years"].index(y); print(y,"+",out["pos"][i]//10**6,"mi  −",out["neg"][i]//10**6,"mi  líquido",out["net"][i]//10**6,"mi | países neg:",out["nneg"][i],"/",out["npos"][i]+out["nneg"][i],"| pop em países neg:",round(100*out["popneg"][i]),"%")
