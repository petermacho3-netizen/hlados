"""Hladoš – automatické rozpísanie krokov.

1. Prvý krok každého receptu je príprava surovín: ako nakrájať mäso, zeleninu atď.
   Spôsob krájania sa hľadá v texte receptu (napr. „mäso na prúžky“), inak sa použije bežný spôsob.
2. Zlepené kroky typu „Uvar ryžu. Opeč mäso…“ sa rozdelia na dva.
3. K základným technikám (varenie ryže, cestovín, zápražka, dusenie…) sa pridá „Ako na to“.
"""
import re

REZY = [  # (hľadaný výraz v texte, ako to napísať)
    ("na tenké prúžky", "nakrájaj na tenké prúžky"), ("na prúžky", "nakrájaj na prúžky"),
    ("na rezančeky", "nakrájaj na tenké rezančeky"), ("na rezance", "nakrájaj na tenké rezance"),
    ("na kocky", "nakrájaj na kocky"), ("na kúsky", "nakrájaj na kúsky"),
    ("na tenké plátky", "nakrájaj na tenké plátky"), ("na plátky", "nakrájaj na plátky"),
    ("na polkolieska", "nakrájaj na polkolieska"), ("na kolieska", "nakrájaj na kolieska"),
    ("na krúžky", "nakrájaj na krúžky"), ("na mesiačiky", "nakrájaj na mesiačiky"),
    ("na hranolky", "nakrájaj na hranolky"), ("na ružičky", "rozober na ružičky"),
    ("na medailón", "nakrájaj na medailóny hrubé asi 3 cm"), ("na štvrtiny", "rozštvrť"),
    ("natenko", "nakrájaj natenko"), ("nadrobno", "nakrájaj nadrobno"), ("nahrubo", "nakrájaj nahrubo"),
    ("nastrúhaj", "nastrúhaj"), ("rozpoľ", "rozpoľ"), ("nasekaj", "nasekaj nadrobno"), ("pomel", "pomeľ alebo nasekaj nadrobno"),
]

MASO_KUS = {"kuracie prsia","morčacie prsia","bravčové karé","bravčová krkovička","bravčové pliecko","bravčový bôčik",
    "bravčová panenka","hovädzie zadné","hovädzie na guláš","hovädzí steak","jahňacie mäso","teľacie mäso","kuracia pečeň","srnčie mäso","diviačina","jelenie mäso"}
MASO_CELE = {"kuracie stehná","celé kura","kuracie krídla","kačacie stehná","králik"}
RYBA = {"losos","treska","pstruh","kapor","rybie filé","tuniak (čerstvý)"}
MORSKE = {"krevety","mušle","kalamáre"}

KMENE = {  # podľa čoho spoznám surovinu v texte kroku
    "kuracie prsia": ["mäso","prsi","kurac"], "morčacie prsia": ["mäso","morč"], "kuracie stehná": ["steh","mäso"],
    "bravčové karé": ["mäso","karé","plát","kotlet","rezn"], "bravčová krkovička": ["mäso","krkov","plát"],
    "bravčové pliecko": ["mäso","plieck"], "bravčový bôčik": ["bôčik","mäso"], "bravčová panenka": ["panenk","mäso","medail"],
    "hovädzie zadné": ["mäso","plát"], "hovädzie na guláš": ["mäso"], "hovädzí steak": ["steak","mäso"],
    "jahňacie mäso": ["mäso"], "srnčie mäso": ["mäso","srnč"], "diviačina": ["mäso","diviač"], "jelenie mäso": ["mäso","jelen","medail"], "teľacie mäso": ["mäso","plát"], "kuracia pečeň": ["pečeň"],
    "losos": ["losos","ryb"], "treska": ["ryb","tresk"], "rybie filé": ["ryb","filé"], "kapor": ["kapr","ryb","porci"],
    "cibuľa": ["cibuľ"], "červená cibuľa": ["cibuľ"], "cesnak": ["cesnak"], "mrkva": ["mrkv","zelenin"],
    "zemiaky": ["zemiak"], "paprika": ["paprik","zelenin"], "paradajky": ["paradaj"], "cuketa": ["cuket","zelenin"],
    "baklažán": ["baklaž"], "šampiňóny": ["hub","šampi"], "biela kapusta": ["kapust"], "červená kapusta": ["kapust"],
    "pór": ["pór"], "slanina": ["slanin"], "klobása": ["klobás"], "párky": ["párk"], "šunka": ["šunk"], "údené mäso": ["údené","mäso"],
    "tekvica hokkaido": ["tekvic"], "bataty": ["batat"], "brokolica": ["brokolic"], "karfiol": ["karfiol"],
    "uhorka": ["uhork"], "jablká": ["jabl"], "kel": ["kel"], "zeler": ["zeler"], "petržlen": ["petržlen"],
}

ZAKLADNE = {  # bežná príprava, ak recept nič nehovorí
    "cibuľa": "ošúp a nakrájaj nadrobno", "červená cibuľa": "ošúp a nakrájaj na tenké polkolieska",
    "cesnak": "ošúp a nasekaj nadrobno (alebo prelisuj)", "mrkva": "ošúp a nakrájaj na kolieska",
    "petržlen": "ošúp a nakrájaj na kolieska", "zeler": "očisti a nakrájaj na kocky",
    "zemiaky": "ošúp a nakrájaj na kocky", "paprika": "umy, vyber jadrovník a nakrájaj na prúžky",
    "paradajky": "umy a nakrájaj na kocky", "cherry paradajky": "umy a rozpoľ",
    "cuketa": "umy a nakrájaj na kocky", "baklažán": "umy a nakrájaj na kocky",
    "brokolica": "rozober na ružičky a umy", "karfiol": "rozober na ružičky a umy",
    "šampiňóny": "očisti a nakrájaj na plátky", "biela kapusta": "odstráň vonkajšie listy a nakrájaj na tenké rezance",
    "červená kapusta": "odstráň vonkajšie listy a nakrájaj na tenké rezance", "kel": "umy a nakrájaj na rezance",
    "pór": "nakrájaj na kolieska a dôkladne umy (medzi listami býva piesok)", "jarná cibuľka": "umy a nakrájaj na kolieska",
    "uhorka": "umy a nakrájaj", "tekvica hokkaido": "umy, vyber semená a nakrájaj na kocky (šupku netreba lúpať)",
    "bataty": "ošúp a nakrájaj na kocky", "fazuľové struky": "umy a odrež konce", "špenát": "umy a nechaj odkvapkať",
    "hlávkový šalát": "umy a osuš", "ľadový šalát": "umy a nakrájaj", "rukola": "umy a osuš", "pak choi": "umy a rozpoľ",
    "kaleráb": "ošúp a nakrájaj na kocky", "cvikla": "umy (lúpe sa podľa receptu)", "fenikel": "umy a nakrájaj na plátky",
    "špargľa": "umy a odlom tvrdé spodné konce", "reďkovka": "umy a nakrájaj na plátky", "zázvor": "ošúp lyžičkou a nastrúhaj",
    "čili paprička": "zbav semienok a nasekaj nadrobno", "hríby": "očisti a nakrájaj",
    "jablká": "umy, vykroj jadrovník a nakrájaj", "hrušky": "umy, vykroj jadrovník a nakrájaj", "banány": "ošúp a nakrájaj",
    "avokádo": "rozpoľ, vyber kôstku a dužinu vyber lyžicou", "mango": "ošúp a dužinu nakrájaj na kocky",
    "citróny": "umy; vytlač šťavu (kôru nastrúhaj, ak ju recept chce)", "limetky": "umy a vytlač šťavu",
    "slanina": "nakrájaj na drobné kocky", "klobása": "nakrájaj na kolieska", "párky": "nakrájaj na kolieska",
    "šunka": "nakrájaj na kocky", "saláma": "nakrájaj na plátky", "údené mäso": "nakrájaj na kocky",
    "tvrdý syr": "nastrúhaj", "parmezán": "nastrúhaj najemno", "mozzarella": "natrhaj alebo nakrájaj",
    "balkánsky syr": "rozdrob", "údený syr": "nastrúhaj", "niva": "rozdrob",
    "petržlenová vňať": "umy a nasekaj", "kôpor": "umy a nasekaj", "pažítka": "umy a nakrájaj", "čerstvý koriander": "umy a nasekaj",
    "bazalka": "otrhaj lístky", "mäta": "otrhaj lístky a nasekaj",
    "fazuľa": "sceď a prepláchni", "červená fazuľa": "sceď a prepláchni", "cícer": "sceď a prepláchni",
    "kukurica v konzerve": "sceď", "hrášok v konzerve": "sceď", "tuniak": "sceď", "olivy": "sceď",
    "hríby (sušené)": "namoč do vlažnej vody aspoň na 15 minút",
}

def _vety(r):
    out = []
    for x in r["x"]:
        for v in re.split(r"(?<=[.!?])\s+", x[0]):
            out.append(v.lower())
    return out

def _rez_z_textu(meno, vety, cele_txt):
    kmene = KMENE.get(meno, [meno.split()[0][:5].lower()])
    for v in vety:
        v2 = re.sub(r"na (väčšie|menšie|hrubé|hrubšie|malé|drobné|veľké|podobne veľké|rovnaké) ", "na ", v)
        for k in kmene:
            p = v2.find(k)
            if p < 0:
                continue
            okno = v2[p:p + 70]
            najlepsi = None
            for hl, txt in REZY:
                q = okno.find(hl)
                if q >= 0 and (najlepsi is None or q < najlepsi[0]):
                    najlepsi = (q, txt)
            if najlepsi:
                if meno == "cesnak" and "kock" in najlepsi[1]:
                    continue
                return najlepsi[1]
    return None

def priprava(r):
    vety = _vety(r)
    txt = " ".join(vety) + " " + r["n"].lower()
    out = []
    for i, s in enumerate(r["s"]):
        meno = s[2]
        pozn = s[3] if len(s) > 3 else ""
        if meno in ("soľ", "čierne korenie", "olej", "voda"):
            continue
        rez = _rez_z_textu(meno, vety, txt)
        if meno == "hríby" and "sušen" in pozn:
            out.append([i, "namoč do vlažnej vody aspoň na 15 minút"]); continue
        if meno in MASO_KUS:
            if rez is None:
                if any(w in txt for w in ("celé", "pečienk", "pečen", "pečený", "koleno", "šiško", "rolk", "plnen", "steak", "medail", "pulled", "rebierk", "bôčik pečen")) or (re.search(r"peč\w* .*na 1[5-9]0|peč na 1[5-9]0", txt) and r["c"] >= 60):
                    rez = None
                elif any(w in txt for w in ("rezn", "plátk", "naklep", "na prírodno", "kotlet")):
                    rez = "nakrájaj na plátky hrubé asi 1 cm"
                elif any(w in txt for w in ("soté", "wok", "stroganov", "fajitas", "gyros", "rezance", "stir")):
                    rez = "nakrájaj na prúžky"
                elif any(w in txt for w in ("guláš", "kari", "perkelt", "paprikáš", "dus", "špíz", "ražni", "kocky", "ragú")):
                    rez = "nakrájaj na kocky asi 2–3 cm"
                else:
                    rez = "nakrájaj na kúsky veľkosti sústa (asi 2 cm)"
            if meno == "kuracia pečeň":
                out.append([i, "očisti od blán a žiliek" + (", " + rez if rez and "kúsk" not in rez else "")]); continue
            out.append([i, "opláchni, osuš papierovou utierkou" + (" a " + rez if rez else "")])
            continue
        if meno in MASO_CELE:
            out.append([i, "opláchni a osuš papierovou utierkou" + (" a " + rez if rez and rez not in ("rozpoľ",) else "")]); continue
        if meno in RYBA:
            out.append([i, "osuš papierovou utierkou a skontroluj, či nemá kosti" + (" a " + rez if rez else "")]); continue
        if meno in MORSKE:
            out.append([i, "ak sú mrazené, rozmraz ich, opláchni a osuš" if meno != "mušle" else "očisti a vyhoď tie, ktoré sú otvorené"]); continue
        if meno == "zemiaky":
            if "v šupke" in txt:
                out.append([i, "umy (varia sa v šupke)"]); continue
            if rez == "nastrúhaj":
                out.append([i, "ošúp (budeš ich strúhať)"]); continue
        if rez and meno in ZAKLADNE:
            zakl = ZAKLADNE[meno]
            prvy = zakl.split(" a ")[0] if " a " in zakl else ""
            if prvy and any(prvy.startswith(w) for w in ("ošúp", "umy", "očisti", "odstráň")):
                out.append([i, prvy + " a " + rez]); continue
            out.append([i, rez]); continue
        if meno in ZAKLADNE:
            out.append([i, ZAKLADNE[meno]])
    return out

# --- rozdelenie zlepených krokov a „Ako na to“ ---
DELIT = re.compile(r"^(Uvar (?:ryžu|cestoviny|špagety|rezance|zemiaky|tagliatelle)[^.]*\.|Ryžu (?:prepláchni a )?uvar[^.]*\.|Uvar ryžu, [^.]*\.)\s+(.+)$")

AKO = [
    (r"(uvar|var) ryž|ryžu (prepláchni a )?uvar", "Ryžu prepláchni v sitku, zalej dvojnásobkom osolenej vody, priveď k varu a pod pokrievkou var na najmenšom ohni asi 15 minút. Potom ju nechaj 5 minút postáť a rozvoľni vidličkou."),
    (r"uvar (cestovin|špaget|tagliatell|rezanc|kolienk)", "Priveď k varu veľký hrniec vody (asi 1 liter na 100 g), osoľ a var cestoviny podľa času na obale, kým sú mäkké, ale v strede ešte trochu pevné. Pred scedením si odlož hrnček vody z varenia."),
    (r"uvar zemiak|zemiaky .*uvar", "Zemiaky zalej studenou osolenou vodou a var 15–20 minút, kým do nich vidlička vojde bez odporu."),
    (r"natvrdo", "Vajcia vlož do vriacej vody a var 9–10 minút, potom ich zalej studenou vodou – lepšie sa ošúpu."),
    (r"speň cibuľ", "Cibuľu opekaj na strednom ohni za stáleho miešania 4–5 minút, kým nezmäkne a nie je sklovitá. Nemá zhnednúť."),
    (r"zápražk", "Múku opraž na tuku za stáleho miešania 1–2 minúty. Potom postupne prilievaj studenú tekutinu a šľahaj metličkou, aby nevznikli hrudky."),
    (r"smotan\w* (rozmiešaj )?s múkou|zahusti smotanou", "Smotanu najprv dohladka rozmiešaj s múkou a trochou horúcej tekutiny z hrnca, až potom ju vlej dnu a za miešania 2–3 minúty povar."),
    (r"(nechaj )?(vy)?kysn", "Cesto prikry utierkou a nechaj na teplom mieste bez prievanu, kým nezväčší objem asi na dvojnásobok."),
    (r"vyprážaj|smaž", "Olej zohrej asi na 170 °C – kúsok chleba v ňom musí hneď syčať. Vyprážaj po menších dávkach a hotové nechaj odkvapkať na papierovej utierke."),
    (r"opeč mäso|mäso .*opeč|opeč (kuracie|bravčové|hovädzie|stehná|prsia)", "Panvicu dobre rozpáľ, mäso daj v jednej vrstve a chvíľu ho nehýb, nech sa zatiahne a zhnedne. Ak je ho veľa, opekaj na dvakrát."),
    (r"\bduš\b|duš prikryté|duš do mäkka|duš pod", "Duš pod pokrievkou na miernom ohni. Občas premiešaj a podlej trochou vody, keď sa šťava odparí."),
    (r"\bpeč na \d+|zapeč", "Rúru zapni vopred, aby bola nahriata na uvedenú teplotu, kým tam jedlo vložíš."),
    (r"rizot|postupne prilievaj", "Vývar prilievaj vždy po jednej naberačke a ďalšiu pridaj, až keď ryža tú predošlú vpije. Stále miešaj – vďaka tomu bude rizoto krémové."),
    (r"halušk", "Halušky pretláčaj cez haluškár priamo do vriacej osolenej vody. Keď vyplávajú na hladinu, var ich ešte 2 minúty."),
    (r"vyšľahaj .*sneh|sneh z bielk", "Bielky šľahaj v suchej a čistej miske, kým nie sú tuhé – po otočení misky nesmú vytiecť."),
]

def rozpis_kroky(r):
    nove = []
    for x in r["x"]:
        txt, mins = x[0], x[1]
        rada = x[2] if len(x) > 2 else ""
        m = DELIT.match(txt)
        if m and mins:
            nove.append([m.group(1), mins, ""])
            nove.append([m.group(2), 0, rada])
        else:
            nove.append([txt, mins, rada])
    pouzite = set()
    for x in nove:
        low = x[0].lower()
        ako = ""
        for i, (vzor, vysv) in enumerate(AKO):
            if i in pouzite:
                continue
            if re.search(vzor, low):
                ako = vysv; pouzite.add(i); break
        x.append(ako)
    # odstráň prázdne polia na konci kvôli veľkosti
    r["x"] = [[a, b] + ([c] if c or d else []) + ([d] if d else []) for a, b, c, d in nove]
