import json
R = json.load(open("data/clock.json"))
for r in R:
    if r["iso"]=="TWN": r["name"]="Taiwan"
rows = [[r["iso"], r["name"], r["tfr"], r["tfr_year"], r["source"], r["pop2025"], r["extinct_year"], r["halflife_years"]] for r in R]
tpl = open("scripts/template.html", encoding="utf-8").read()
open("docs/index.html","w",encoding="utf-8").write(tpl.replace("/*DATA*/[]", json.dumps(rows, ensure_ascii=False, separators=(",",":"))))
print("ok", len(rows))
