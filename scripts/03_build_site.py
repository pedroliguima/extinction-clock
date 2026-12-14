"""Gera docs/index.html: tabela + mapa SVG (Equal Earth, Natural Earth 50m) com nomes em português do Brasil."""
import json, math
R = json.load(open("data/clock.json"))
G = json.load(open("data_raw/geo/ne50.geojson"))

# --- nomes em pt-BR (NAME_PT do Natural Earth, corrigindo grafias de Portugal e casos especiais)
FIX = {"BLM":"São Bartolomeu","MAF":"São Martinho (França)","SXM":"Sint Maarten","TWN":"Taiwan","MAC":"Macau","HKG":"Hong Kong",
 "LVA":"Letônia","KEN":"Quênia","IRN":"Irã","YEM":"Iêmen","VNM":"Vietnã","EST":"Estônia","POL":"Polônia","SVN":"Eslovênia","ARM":"Armênia",
 "ROU":"Romênia","MUS":"Maurício","MKD":"Macedônia do Norte","MCO":"Mônaco","BLR":"Belarus","BGR":"Bulgária","CZE":"Tchéquia","BTN":"Butão",
 "USA":"Estados Unidos","GBR":"Reino Unido","IRL":"Irlanda","COG":"República do Congo","CIV":"Costa do Marfim","TLS":"Timor-Leste",
 "SWZ":"Eswatini","BWA":"Botsuana","MMR":"Mianmar","LAO":"Laos","BHR":"Bahrein","TCA":"Ilhas Turcas e Caicos","FLK":"Ilhas Malvinas",
 "CPV":"Cabo Verde","MDV":"Maldivas","FSM":"Micronésia","PSE":"Palestina","SHN":"Santa Helena","VGB":"Ilhas Virgens Britânicas",
 "AUS":"Austrália","ARE":"Emirados Árabes Unidos","KNA":"São Cristóvão e Nevis","LCA":"Santa Lúcia","VCT":"São Vicente e Granadinas",
 "DJI":"Djibuti","PYF":"Polinésia Francesa","CYM":"Ilhas Cayman","MNE":"Montenegro","LUX":"Luxemburgo","MLT":"Malta","NLD":"Países Baixos",
 "BES":"Bonaire, Santo Eustáquio e Saba","XKX":"Kosovo","GIB":"Gibraltar","MTQ":"Martinica","MYT":"Mayotte","REU":"Reunião",
 "GLP":"Guadalupe","GUF":"Guiana Francesa","TKL":"Tokelau","SPM":"Saint-Pierre e Miquelon","PRK":"Coreia do Norte","KOR":"Coreia do Sul",
 "VAT":"Vaticano","WLF":"Wallis e Futuna","IMN":"Ilha de Man","COK":"Ilhas Cook","MNP":"Ilhas Marianas do Norte","GRL":"Groenlândia",
 "FRO":"Ilhas Faroé","ASM":"Samoa Americana","VIR":"Ilhas Virgens Americanas","SLB":"Ilhas Salomão","MHL":"Ilhas Marshall","STP":"São Tomé e Príncipe",
 "GNQ":"Guiné Equatorial","SSD":"Sudão do Sul","CAF":"República Centro-Africana","COD":"República Democrática do Congo","ESH":"Saara Ocidental",
 "LTU":"Lituânia","ISL":"Islândia","SVK":"Eslováquia","HRV":"Croácia","SRB":"Sérvia","BIH":"Bósnia e Herzegovina","MDA":"Moldávia","GEO":"Geórgia"}
ne = {}
CODES = {r["iso"] for r in R}
ALIAS = {"KOS":"XKX","SOL":"SOM","CYN":"CYP"}
feats = []
for f in G["features"]:
    p = f["properties"]; a3 = p["ADM0_A3"]; eh = p["ISO_A3_EH"]
    code = ALIAS.get(a3) or (a3 if a3 in CODES else (eh if eh in CODES else None))
    if code is None or p["NAME"]=="Antarctica": continue
    feats.append((code, f["geometry"])); ne.setdefault(code, p["NAME_PT"])
for r in R:
    r["name"] = FIX.get(r["iso"]) or ne.get(r["iso"]) or r["name"]
    assert r["name"], r["iso"]

# --- projeção Equal Earth
A1,A2,A3,A4 = 1.340264,-0.081106,0.000893,0.003796
def proj(lon,lat):
    l = math.radians(lon); t = math.asin(math.sqrt(3)/2*math.sin(math.radians(lat))); t2=t*t; t6=t2**3
    x = 2*math.sqrt(3)*l*math.cos(t)/(3*(A1+3*A2*t2+t6*(7*A3+9*A4*t2)))
    y = t*(A1+A2*t2+t6*(A3+A4*t2))
    return x,y
xmax,_ = proj(180,0); _,ytop = proj(0,84); _,ybot = proj(0,-58)
S = 1000/(2*xmax)
def pt(lon,lat):
    x,y = proj(lon,lat); return (x*S+500, (ytop-y)*S)
H = (ytop-ybot)*S
def ring(rg):
    out=[];last=None
    for lon,lat in rg:
        if lat<-58: continue
        x,y = pt(lon,lat)
        if last and abs(x-last[0])<0.7 and abs(y-last[1])<0.7: continue
        out.append((x,y)); last=(x,y)
    if len(out)<3: return ""
    # descarta anéis minúsculos
    xs=[p[0] for p in out]; ys=[p[1] for p in out]
    if (max(xs)-min(xs))*(max(ys)-min(ys))<1.2: return ""
    return "M"+"L".join(f"{x:.1f} {y:.1f}" for x,y in out)+"Z"
paths = {}
for code,geom in feats:
    polys = geom["coordinates"] if geom["type"]=="MultiPolygon" else [geom["coordinates"]]
    d = "".join(ring(rg) for poly in polys for rg in poly)
    if d: paths[code] = paths.get(code,"")+d

INP = json.load(open("data/inputs.json")); CD = {}
for r in R:
    c = INP[r["iso"]]; a = [c["asfr"][k] for k in ["10-14","15-19","20-24","25-29","30-34","35-39","40-44","45-49"]]
    CD[r["iso"]] = dict(pF=[round(x) for x in c["popF"]], pM=[round(x) for x in c["popM"]], asfr=[round(x,5) for x in a],
        LF=[round(x/1e5,5) for x in c["LF"]], LM=[round(x/1e5,5) for x in c["LM"]], TF=round(c["T100F"]/1e5,5), TM=round(c["T100M"]/1e5,5),
        eF=round(c["e100F"],3), eM=round(c["e100M"],3), srb=c["srb"], tfr=r["tfr"])
rows = [[r["iso"], r["name"], r["tfr"], r["tfr_year"], r["source"], r["pop2025"], r["extinct_year"], r["halflife_years"]] for r in R]
tpl = open("scripts/template.html", encoding="utf-8").read()
MODEL = open("scripts/model.js", encoding="utf-8").read().split("if(typeof module")[0]
html = tpl.replace("/*MODEL*/", MODEL).replace("/*NC*/{}", open("data/natchange.json",encoding="utf-8").read()).replace("/*MP*/{}", open("data/migprof.json").read()).replace("/*MORT*/{}", open("data/mortality.json").read()).replace("/*CD*/{}", json.dumps(CD, separators=(",",":"))).replace("/*DATA*/[]", json.dumps(rows, ensure_ascii=False, separators=(",",":")))
html = html.replace("/*PATHS*/{}", json.dumps(paths, separators=(",",":"))).replace("__VBH__", f"{H:.0f}")
open("docs/index.html","w",encoding="utf-8").write(html)
json.dump({r["iso"]:r["name"] for r in R}, open("data/nomes_pt.json","w"), ensure_ascii=False, indent=0)
print("ok", len(rows), "países;", len(paths), "no mapa;", len(html)//1024, "KB")
