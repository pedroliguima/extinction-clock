"""Extrai do WPP 2024 (ONU) só o que o modelo precisa, para países, e salva em data/inputs.json."""
import pandas as pd, json, sys
R = sys.argv[1]; OUT = sys.argv[2]
rd = lambda f, **k: pd.read_csv(f"{R}/WPP2024_{f}.csv.gz", encoding="utf-8-sig", low_memory=False, **k)

di = rd("Demographic_Indicators_Medium", usecols=["ISO3_code","LocTypeName","Location","Time","TFR","SRB","TPopulation1July","LEx"])
di = di[(di.LocTypeName=="Country/Area")&(di.Time<=2025)]
countries = di[di.Time==2023][["ISO3_code","Location"]].drop_duplicates()
iso = dict(zip(countries.Location, countries.ISO3_code))

fe = rd("Fertility_by_Age5", usecols=["Location","Time","AgeGrp","ASFR"])
fe = fe[(fe.Time==2023)&fe.Location.isin(iso)]
pop = rd("PopulationByAge5GroupSex_Medium", usecols=["Location","Time","AgeGrp","PopMale","PopFemale"])
pop = pop[(pop.Time==2025)&pop.Location.isin(iso)]
lt = rd("Life_Table_Abridged_Medium_1950-2023", usecols=["Location","Time","Sex","AgeGrp","lx","Lx","Tx","ex"])
lt = lt[(lt.Time==2023)&lt.Location.isin(iso)&lt.Sex.isin(["Male","Female"])]

ages = [f"{a}-{a+4}" for a in range(0,100,5)]+["100+"]
out = {}
for loc, code in iso.items():
    d23 = di[(di.Location==loc)&(di.Time==2023)].iloc[0]
    p = pop[pop.Location==loc].set_index("AgeGrp")
    f = fe[fe.Location==loc].set_index("AgeGrp").ASFR
    rec = dict(name=loc, tfr23=float(d23.TFR), srb=float(d23.SRB), e0_23=float(d23.LEx),
               popM=[float(p.PopMale[a])*1000 for a in ages], popF=[float(p.PopFemale[a])*1000 for a in ages],
               asfr={a: float(f.get(a,0))/1000 for a in ["10-14","15-19","20-24","25-29","30-34","35-39","40-44","45-49"]})
    for sx in ["Male","Female"]:
        t = lt[(lt.Location==loc)&(lt.Sex==sx)].set_index("AgeGrp")
        L = t.Lx; l = t.lx; T = t.Tx
        L5 = [L["0"]+L["1-4"]] + [float(L[f"{a}-{a+4}"]) for a in range(5,100,5)]  # 20 grupos 0-4..95-99
        L5[0] = float(L5[0])
        T100 = float(T["100+"]); e100 = float(t.ex["100+"])
        rec["L"+sx[0]] = L5; rec["T100"+sx[0]] = T100; rec["e100"+sx[0]] = e100; rec["l0"+sx[0]] = float(l["0"])
    out[code] = rec
json.dump(out, open(OUT,"w"), separators=(",",":"))
print(len(out), "países")
