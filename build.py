#!/usr/bin/env python3
"""Hladoš – zostaví databázu receptov.

Recepty sa píšu do priečinka recepty/*.txt v jednoduchom formáte:

    # Názov | pôvod | typy | čas v min | náročnosť 1-3 | porcie
    Krátky popis jedla (1–2 vety).
    - 500 g kyslá kapusta
    - 2 ks cibuľa
    - * soľ
    > Čo urobiť. | minúty čakania | rada kuchára

Typy: polievka, hlavne, salat, cestoviny, ryza, jednohrnec, snack, ranajky,
sladke, pecenie, lahke. Mäso/vegán/kuchyňa sa odvodia automaticky.

Spustenie:  python3 build.py   → vytvorí data/recepty.json a data/suroviny.json
"""
import json, re, sys, glob, os, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from priprava import priprava, rozpis_kroky

# ---------------------------------------------------------------- suroviny
KARTY = [
 ("Mäso a ryby", ["kuracie prsia","kuracie stehná","celé kura","kuracie krídla","morčacie prsia","kačacie stehná",
   "bravčové karé","bravčová krkovička","bravčové pliecko","bravčový bôčik","bravčová panenka","mleté mäso",
   "hovädzie zadné","hovädzie na guláš","hovädzí steak","jahňacie mäso","teľacie mäso","králik",
   "mleté hovädzie","mleté bravčové","mleté mäso mix","mleté kuracie",
   "srnčie mäso","diviačina","jelenie mäso",
   "slanina","šunka","klobása","párky","údené mäso","saláma","kuracia pečeň",
   "losos","treska","pstruh","kapor","rybie filé","tuniak (čerstvý)","krevety","mušle","kalamáre"]),
 ("Mliečne a vajcia", ["vajcia","mlieko","maslo","smotana na varenie","smotana na šľahanie","kyslá smotana","crème fraîche",
   "biely jogurt","grécky jogurt","tvaroh","bryndza","tvrdý syr","parmezán","mozzarella","balkánsky syr",
   "niva","údený syr","cottage","mascarpone","ricotta","halloumi","kefír","syr na pizzu","tavený syr"]),
 ("Bez laktózy", ["bezlaktózové mlieko","bezlaktózové maslo","bezlaktózová smotana na varenie","bezlaktózová smotana na šľahanie",
   "bezlaktózová kyslá smotana","bezlaktózový jogurt","bezlaktózový grécky jogurt","bezlaktózový tvaroh","bezlaktózový syr",
   "bezlaktózová mozzarella","bezlaktózový kefír","bezlaktózové mascarpone","rastlinné mlieko","rastlinná smotana na varenie",
   "rastlinný jogurt","rastlinné maslo"]),
 ("Zelenina", ["zemiaky","cibuľa","červená cibuľa","cesnak","mrkva","petržlen","zeler","paradajky","cherry paradajky","paprika",
   "uhorka","cuketa","baklažán","brokolica","karfiol","biela kapusta","červená kapusta","kyslá kapusta","kel",
   "ružičkový kel","špenát","hlávkový šalát","rukola","ľadový šalát","pór","jarná cibuľka","šampiňóny","hríby",
   "tekvica hokkaido","hrášok","kukurica","fazuľové struky","cvikla","bataty","reďkovka","kaleráb","chren",
   "čili paprička","zázvor","pak choi","fenikel","špargľa"]),
 ("Ovocie", ["jablká","banány","citróny","limetky","pomaranče","hrušky","slivky","marhule","broskyne","jahody",
   "čučoriedky","maliny","višne","hrozno","mango","ananás","avokádo","mrazené ovocie","hrozienka","sušené slivky","datle"]),
 ("Špajza a prílohy", ["špagety","krátke cestoviny","lasagne","tagliatelle","rezance","ryžové rezance","vaječné rezance",
   "ryža","ryža basmati","ryža na rizoto","kuskus","bulgur","quinoa","pohánka","jačmenné krúpy","pšeno",
   "červená šošovica","hnedá šošovica","ovsené vločky","hladká múka","polohrubá múka","hrubá múka","celozrnná múka",
   "kukuričná krupica","detská krupica","strúhanka","chlieb","rožky","toastový chlieb","bagetka","tortilly",
   "lístkové cesto","gnocchi","tofu","cukor","práškový cukor","med","javorový sirup","olivový olej","olej",
   "ocot","balzamikový ocot","sójová omáčka","rybacia omáčka","horčica","kečup","majonéza","pesto","tahini",
   "arašidové maslo","bujón","biele víno","červené víno","pivo","rum","vlašské orechy","lieskové orechy","mandle",
   "kešu","arašidy","sezam","slnečnicové semienka","tekvicové semienka","chia semienka","kokos","mak",
   "kakao","čokoláda","želatína","droždie","prášok do pečiva","sóda bikarbóna","škrob","piškóty","džem",
   "kukuričné lupienky"]),
 ("Konzervované", ["krájané paradajky","paradajkový pretlak","passata","fazuľa","červená fazuľa","cícer","kukurica v konzerve",
   "hrášok v konzerve","tuniak","sardinky","olivy","kyslé uhorky","kokosové mlieko","lečo","šampiňóny v náleve",
   "sušené paradajky","kapary","ananásový kompót","broskyňový kompót","čalamáda","pečená paprika","ančovičky","kari pasta"]),
 ("Koreniny a bylinky", ["soľ","čierne korenie","sladká paprika","údená paprika","štipľavá paprika","rasca","majorán",
   "bobkový list","nové korenie","oregano","bazalka","tymián","rozmarín","šalvia","kari","kurkuma","rímska rasca",
   "koriander","garam masala","škorica","muškátový oriešok","klinčeky","badián","čili vločky","vegeta",
   "sušený cesnak","petržlenová vňať","pažítka","kôpor","mäta","čerstvý koriander","provensálske bylinky",
   "vanilkový cukor","vanilka","citrónová kôra"]),
]
# bezlaktózové náhrady: surovina z receptu -> čím ju nahradiť (prvá sa ukáže v recepte)
BEZLAKTOZY = {
 "mlieko": ["bezlaktózové mlieko","rastlinné mlieko"],
 "maslo": ["bezlaktózové maslo","rastlinné maslo"],
 "smotana na varenie": ["bezlaktózová smotana na varenie","rastlinná smotana na varenie"],
 "smotana na šľahanie": ["bezlaktózová smotana na šľahanie"],
 "kyslá smotana": ["bezlaktózová kyslá smotana"],
 "crème fraîche": ["bezlaktózová kyslá smotana"],
 "biely jogurt": ["bezlaktózový jogurt","rastlinný jogurt"],
 "grécky jogurt": ["bezlaktózový grécky jogurt","bezlaktózový jogurt"],
 "tvaroh": ["bezlaktózový tvaroh"],
 "cottage": ["bezlaktózový tvaroh"],
 "ricotta": ["bezlaktózový tvaroh"],
 "tvrdý syr": ["bezlaktózový syr"],
 "údený syr": ["bezlaktózový syr"],
 "tavený syr": ["bezlaktózový syr"],
 "syr na pizzu": ["bezlaktózová mozzarella"],
 "mozzarella": ["bezlaktózová mozzarella"],
 "kefír": ["bezlaktózový kefír"],
 "mascarpone": ["bezlaktózové mascarpone"],
 "parmezán": ["parmezán (prirodzene takmer bez laktózy)"],
}
# všeobecné náhrady: surovina z receptu -> čo z výberu ju nahradí
NAHRADY = {"mleté mäso": ["mleté mäso mix","mleté hovädzie","mleté bravčové","mleté kuracie"]}
SKRYTE = ["mleté mäso"]          # v receptoch áno, vo výbere nie (nahrádzajú ich konkrétne druhy)
ZASOBY = ["hladká múka","polohrubá múka","hrubá múka","cukor","ocot","bujón","vegeta","paradajkový pretlak","škrob","prášok do pečiva","sóda bikarbóna"]
ZAKLAD = {"soľ","čierne korenie","olej","voda"}           # predpokladá sa v každej domácnosti

# alergény a obmedzenia – kód: ingrediencie
A = {
 "L": "mlieko|maslo|smotana na varenie|smotana na šľahanie|kyslá smotana|crème fraîche|biely jogurt|grécky jogurt|tvaroh|bryndza|tvrdý syr|parmezán|mozzarella|balkánsky syr|niva|údený syr|cottage|mascarpone|ricotta|halloumi|kefír|syr na pizzu|tavený syr|čokoláda|piškóty",
 "G": "špagety|krátke cestoviny|lasagne|tagliatelle|rezance|vaječné rezance|kuskus|bulgur|jačmenné krúpy|ovsené vločky|hladká múka|polohrubá múka|hrubá múka|celozrnná múka|detská krupica|strúhanka|chlieb|rožky|toastový chlieb|bagetka|tortilly|lístkové cesto|gnocchi|sójová omáčka|pivo|piškóty|bujón|párky",
 "V": "vajcia|majonéza|vaječné rezance|piškóty|lasagne|tagliatelle",
 "O": "vlašské orechy|lieskové orechy|mandle|kešu|pesto",
 "A": "arašidy|arašidové maslo",
 "R": "losos|treska|pstruh|kapor|rybie filé|tuniak (čerstvý)|tuniak|sardinky|ančovičky|rybacia omáčka",
 "M": "krevety|mušle|kalamáre",
 "S": "sójová omáčka|tofu",
 "Z": "sezam|tahini",
 "C": "zeler|bujón|vegeta",
 "H": "horčica|majonéza",
 "B": "mleté bravčové|mleté mäso mix|bravčové karé|bravčová krkovička|bravčové pliecko|bravčový bôčik|bravčová panenka|slanina|šunka|klobása|párky|údené mäso|saláma",
 "K": "biele víno|červené víno|pivo|rum",
 "I": "kyslá kapusta|údené mäso|slanina|saláma|klobása|šunka|parmezán|niva|tvrdý syr|údený syr|tuniak|sardinky|ančovičky|sójová omáčka|rybacia omáčka|ocot|balzamikový ocot|špenát|avokádo|baklažán|kyslé uhorky|čalamáda|biele víno|červené víno|pivo|krevety|mušle|kalamáre|kapary|olivy",
 "D": "cukor|práškový cukor|med|javorový sirup|čokoláda|džem|ananásový kompót|broskyňový kompót|piškóty|vanilkový cukor|datle|hrozienka|kukuričné lupienky",
}
# vegánske a mäsové skupiny
MASO = set(KARTY[0][1]) - {"losos","treska","pstruh","kapor","rybie filé","tuniak (čerstvý)","krevety","mušle","kalamáre"}
HYDINA = {"kuracie prsia","kuracie stehná","celé kura","kuracie krídla","morčacie prsia","kačacie stehná","kuracia pečeň"}
RYBA = {"losos","treska","pstruh","kapor","rybie filé","tuniak (čerstvý)","krevety","mušle","kalamáre","tuniak","sardinky","ančovičky","rybacia omáčka"}
NEVEGAN = set(KARTY[1][1]) | {"med","majonéza","vaječné rezance","želatína","piškóty","lasagne","tagliatelle","čokoláda","maslo"}
NEVEGETAR = {"želatína"}

KUCHYNA = {
 "sk": {"Slovensko","Česko"},
 "it": {"Taliansko"},
 "azia": {"Čína","Japonsko","Thajsko","Vietnam","Kórea","India","Indonézia","Malajzia","Filipíny","Ázia","Srí Lanka","Nepál"},
 "mex": {"Mexiko","Tex-Mex"},
}
TYPY = {"polievka","hlavne","salat","cestoviny","ryza","jednohrnec","snack","ranajky","sladke","pecenie","lahke","priloha"}
JEDNOTKY = {"kelímok","cm","g","kg","ml","l","ks","PL","ČL","štipka","strúčik","strúčiky","plátok","plátky","hrnček","balenie","konzerva","hrsť","zväzok","vetvička","vetvičky","list","listy","kocka"}

ALIAS = {}  # prípadné preklepy -> kanonický názov

def kanon():
    out = {}
    for karta, zoz in KARTY:
        for s in zoz:
            if s in out: sys.exit("Duplicitná surovina v zozname: " + s)
            out[s] = karta
    return out

def cislo(t):
    t = t.replace(",", ".")
    if "/" in t:
        a, b = t.split("/"); return float(a) / float(b)
    return float(t)

def norm(s):
    return unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode()

def main():
    K = kanon()
    alerg = {k: set(v.split("|")) for k, v in A.items()}
    for k, zoz in alerg.items():
        for s in zoz:
            if s not in K: sys.exit(f"Alergén {k}: neznáma surovina {s}")
    recepty, chyby, mena, nepouzite = [], [], {}, set(K)
    for subor in sorted(glob.glob(os.path.join(os.path.dirname(__file__) or ".", "recepty", "*.txt"))):
        blok, riadok0 = None, 0
        def zavri():
            if blok: spracuj(blok, subor)
        def spracuj(b, sub):
            r = b["r"]; kde = f"{os.path.basename(sub)}:{b['l']} {r['n']}"
            if not r.get("d"): chyby.append(kde + ": chýba popis")
            if len(r["s"]) < 2: chyby.append(kde + ": málo surovín")
            if len(r["x"]) < 2: chyby.append(kde + ": málo krokov")
            mn = norm(r["n"])
            if mn in mena: chyby.append(kde + ": duplicitný názov s " + mena[mn])
            mena[mn] = kde
            names = {s[2] for s in r["s"]}
            for s in names: nepouzite.discard(s)
            r["a"] = "".join(k for k in "LGVOAMRSZCHBKID" if names & alerg[k])
            if "sladke" in r["t"]: r["a"] += "" if "D" in r["a"] else "D"
            tg = set(r["t"])
            m = names & MASO; f = names & RYBA
            if m: tg.add("maso")
            if names & HYDINA: tg.add("hydina")
            if names & {"srnčie mäso","diviačina","jelenie mäso"}: tg.add("divina")
            if f: tg.add("ryba")
            if not m and not f and not names & NEVEGETAR:
                tg.add("veget")
                if not names & NEVEGAN: tg.add("vegan")
            for kod, krajiny in KUCHYNA.items():
                if r["o"] in krajiny: tg.add(kod)
            r["t"] = sorted(tg)
            krokmin = sum(x[1] for x in r["x"])
            if krokmin > r["c"] * 1.15 + 5: chyby.append(f"{kde}: kroky trvajú {krokmin} min, recept má {r['c']} min")
            r["pr"] = priprava(r)
            rozpis_kroky(r)
            recepty.append(r)
        with open(subor, encoding="utf-8") as fh:
            for i, line in enumerate(fh, 1):
                line = line.rstrip("\n").strip()
                if not line or line.startswith("//"): continue
                if line.startswith("# "):
                    zavri()
                    p = [x.strip() for x in line[2:].split("|")]
                    if len(p) != 6: chyby.append(f"{subor}:{i}: hlavička musí mať 6 častí"); blok = None; continue
                    typy = [t.strip() for t in p[2].split(",") if t.strip()]
                    for t in typy:
                        if t not in TYPY: chyby.append(f"{subor}:{i}: neznámy typ {t}")
                    try: c, q, por = int(p[3]), int(p[4]), int(p[5])
                    except ValueError: chyby.append(f"{subor}:{i}: čas/náročnosť/porcie nie sú čísla"); blok=None; continue
                    blok = {"l": i, "r": {"n": p[0], "o": p[1], "t": typy, "c": c, "q": q, "p": por, "d": "", "s": [], "x": []}}
                elif blok is None:
                    continue
                elif line.startswith("- "):
                    t = line[2:].strip().split()
                    if t[0] == "*":
                        mnoz, jed, meno = None, "", " ".join(t[1:])
                    else:
                        try: mnoz = cislo(t[0])
                        except ValueError: chyby.append(f"{subor}:{i}: zlé množstvo '{line}'"); continue
                        if len(t) > 2 and t[1] in JEDNOTKY: jed, meno = t[1], " ".join(t[2:])
                        else: jed, meno = "", " ".join(t[1:])
                    pozn = ""
                    if "(" in meno and not meno.startswith("tuniak (čerstvý)"):
                        meno, pozn = meno.split("(", 1); meno = meno.strip(); pozn = pozn.rstrip(")").strip()
                    meno = ALIAS.get(meno, meno)
                    if meno not in K and meno not in ZAKLAD:
                        chyby.append(f"{subor}:{i}: neznáma surovina '{meno}'")
                    blok["r"]["s"].append([mnoz, jed, meno] + ([pozn] if pozn else []))
                elif line.startswith("> "):
                    p = [x.strip() for x in line[2:].split("|")]
                    try: mins = int(p[1]) if len(p) > 1 and p[1] else 0
                    except ValueError: chyby.append(f"{subor}:{i}: minúty nie sú číslo"); mins = 0
                    blok["r"]["x"].append([p[0], mins] + ([p[2]] if len(p) > 2 and p[2] else []))
                else:
                    blok["r"]["d"] = (blok["r"]["d"] + " " + line).strip()
            zavri()
    os.makedirs("data", exist_ok=True)
    for i, r in enumerate(recepty): r["id"] = i
    with open("data/recepty.json", "w", encoding="utf-8") as fh:
        json.dump(recepty, fh, ensure_ascii=False, separators=(",", ":"))
    with open("data/suroviny.json", "w", encoding="utf-8") as fh:
        for k, v in BEZLAKTOZY.items():
            if k not in K: sys.exit("Bez laktózy: neznáma surovina " + k)
        json.dump({"karty": KARTY, "zaklad": sorted(ZAKLAD), "bezlaktozy": BEZLAKTOZY, "laktoza": sorted(alerg["L"]), "nahrady": NAHRADY, "skryte": SKRYTE, "zasoby": ZASOBY}, fh, ensure_ascii=False, separators=(",", ":"))
    # nová verzia offline vyrovnávacej pamäte, aby sa zmeny ukázali hneď
    import hashlib
    h = hashlib.md5(open("data/recepty.json","rb").read() + open("index.html","rb").read()).hexdigest()[:8]
    sw = open("sw.js", encoding="utf-8").read()
    sw = re.sub(r'const VERZIA = "[^"]*";', f'const VERZIA = "hlados-{h}";', sw)
    open("sw.js", "w", encoding="utf-8").write(sw)
    # štatistika
    from collections import Counter
    c = Counter(t for r in recepty for t in r["t"])
    print(f"Receptov: {len(recepty)}  |  " + ", ".join(f"{k} {v}" for k, v in sorted(c.items())))
    if "-v" in sys.argv: print("Nepoužité suroviny:", ", ".join(sorted(nepouzite)))
    if chyby:
        print(f"\n{len(chyby)} chýb:"); print("\n".join(chyby[:80])); sys.exit(1)

if __name__ == "__main__":
    main()
