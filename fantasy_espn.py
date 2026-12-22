"""
fantasy_espn.py – ESPN Fantasy Hockey "% rostered" (cik % ESPN līgu spēlētājs ir paņemts) → sezonas/fantasy_espn.csv

Vajadzīgs trešdienas "Fantasy pickups" video (shorts.py --veids fantasy): pickup ieteikumiem jābūt spēlētājiem,
kuri lielākajā daļā līgu vēl ir brīvi. Avots: ESPN publiskais fantasy API (bez pieteikšanās; neoficiāls – ja ESPN to
maina, skripts izdrukā brīdinājumu un vecie faili paliek).

Palaiž darbplūsma "NHL Daily Update" katru rītu (pēc spēļu datiem). Ar roku: python fantasy_espn.py
Raksta:
  sezonas/fantasy_espn.csv          – pēdējais stāvoklis: espn_id, playerId (NHL), vards, komanda, poz, rostered,
                                      trauma (ACTIVE / DAY_TO_DAY / OUT / INJURY_RESERVE), datums, elig (kopš 22.12.2026 – ESPN pozīcijas,
                                      kurās spēlētāju drīkst likt, piem. "C/LW")
  sezonas/fantasy_espn_vesture.csv  – rostered % pa dienām (pēdējās 15 dienas) – izmaiņām "▲ +3% šonedēļ"
  sezonas/traumas_vesture.csv       – (kopš 10.12.2026) visas sezonas ESPN statusi, kas nav ACTIVE, pa dienām: datums, espn_id,
                                      playerId, vards, komanda, poz, trauma – vēlākai sastāva korekcijas pārbaudei ar traumu ziņām
NHL playerId tiek atrasts pēc vārda no sezonas/speletaji.csv un vartsargi.csv – šīs un pagājušās sezonas (sk. sasaistit): pilns vārds → bez vidējā iniciāļa →
uzvārds + vārda sākums (Zack / Zachary, Sam / Samuel); vienādus vārdus (divi Elias Pettersson, VAN) atšķir pēc komandas un pozīcijas.
Pēc saraksta izmaiņām bez ielādes: python fantasy_espn.py --sasaistit (pārrēķina playerId esošajā failā).
"""
import csv
import json
import os
import sys
import unicodedata
from datetime import date, datetime, timedelta, timezone

BASE = os.path.dirname(os.path.abspath(__file__))
MAPE = os.path.join(BASE, "sezonas")
FAILS = os.path.join(MAPE, "fantasy_espn.csv")
VESTURE = os.path.join(MAPE, "fantasy_espn_vesture.csv")
TRAUMU_VESTURE = os.path.join(MAPE, "traumas_vesture.csv")
URL = "https://lm-api-reads.fantasy.espn.com/apis/v3/games/fhl/seasons/{}/segments/0/leaguedefaults/1?view=kona_player_info"
URL_REZERVE = "https://lm-api-reads.fantasy.espn.com/apis/v3/games/fhl/seasons/{}/players?view=players_wl"   # bez traumu statusa
VESTURES_DIENAS = 15
MIN_VESTUREI = 0.1          # vēsturē glabā tikai spēlētājus ar ≥ 0,1 % (pārējie ir praktiski neizmantoti)

# ESPN proTeamId → NHL saīsinājums (0 = brīvais aģents)
ESPN_KOMANDAS = {1: "BOS", 2: "BUF", 3: "CGY", 4: "CHI", 5: "DET", 6: "EDM", 7: "CAR", 8: "LAK", 9: "DAL", 10: "MTL",
                 11: "NJD", 12: "NYI", 13: "NYR", 14: "OTT", 15: "PHI", 16: "PIT", 17: "COL", 18: "SJS", 19: "STL",
                 20: "TBL", 21: "TOR", 22: "VAN", 23: "WSH", 25: "ANA", 26: "FLA", 27: "NSH", 28: "WPG", 29: "CBJ",
                 30: "MIN", 37: "VGK", 124292: "SEA", 129764: "UTA"}
POZICIJAS = {1: "C", 2: "LW", 3: "RW", 4: "D", 5: "G"}
SLOTI = {0: "C", 1: "LW", 2: "RW", 4: "D", 5: "G"}            # eligibleSlots: tikai īstās pozīcijas (F, UTIL, BE, IR izriet no tām)


_BURTI = str.maketrans({"ø": "o", "Ø": "O", "ł": "l", "Ł": "L", "đ": "d", "Đ": "D", "ð": "d", "æ": "ae", "Æ": "Ae", "œ": "oe", "ß": "ss", "ı": "i"})


def norm_pilns(v):
    """Vārds salīdzināšanai: bez diakritikas, mazie burti; punkti un apostrofi pazūd ("J.J." = "JJ", "O'Reilly" = "OReilly"), defise – atstarpe."""
    v = unicodedata.normalize("NFKD", str(v).translate(_BURTI)).encode("ascii", "ignore").decode().lower()
    v = v.replace(".", "").replace("'", "").replace("`", "")
    return " ".join("".join(c if c.isalpha() else " " for c in v).split())


def norm(v):
    """Kā norm_pilns, bet bez viena burta iniciāļiem ("Elias N. Pettersson" → "elias pettersson")."""
    return " ".join(t for t in norm_pilns(v).split() if len(t) > 1)


def espn_sezona(d=None):
    d = d or date.today()
    return d.year + 1 if d.month >= 7 else d.year


def ielasit_espn(sezona):
    """Galvenais avots: 2000 spēlētāji ar lielāko % rostered (+ traumu statuss, ~3 MB). Rezerve: visi aktīvie bez traumām."""
    import requests
    galvenes = {"User-Agent": "Mozilla/5.0"}
    try:
        filtrs = {"players": {"limit": 2000, "sortPercOwned": {"sortPriority": 1, "sortAsc": False},
                              "filterStatsForTopScoringPeriodIds": {"value": 1, "additionalValue": [f"00{sezona}"]}}}
        r = requests.get(URL.format(sezona), headers={**galvenes, "X-Fantasy-Filter": json.dumps(filtrs)}, timeout=60)
        r.raise_for_status()
        dati = [x.get("player") or {} for x in r.json().get("players", [])]
        if len(dati) >= 300:
            return dati
        print(f"::warning::ESPN galvenais avots atgrieza {len(dati)} spēlētājus – izmantoju rezervi (bez traumām)")
    except Exception as ex:                                            # noqa: BLE001
        print(f"::warning::ESPN galvenais avots neatbild ({type(ex).__name__}) – izmantoju rezervi (bez traumām)")
    filtrs = {"players": {"filterActive": {"value": True}}}
    r = requests.get(URL_REZERVE.format(sezona), headers={**galvenes, "X-Fantasy-Filter": json.dumps(filtrs)}, timeout=60)
    r.raise_for_status()
    return r.json()


def parset(dati):
    """ESPN atbilde → [{espn_id, vards, komanda, poz, rostered}] tikai spēlētājiem ar ownership datiem."""
    out = []
    for p in dati or []:
        o = p.get("ownership") or {}
        if o.get("percentOwned") is None:
            continue
        elig = [SLOTI[x] for x in sorted(p.get("eligibleSlots") or []) if x in SLOTI]      # vietas sastāvā, kurās ESPN viņu ļauj likt
        out.append({"espn_id": p.get("id"), "vards": p.get("fullName", ""),
                    "komanda": ESPN_KOMANDAS.get(p.get("proTeamId"), ""), "poz": POZICIJAS.get(p.get("defaultPositionId"), ""),
                    "rostered": round(float(o["percentOwned"]), 2), "trauma": p.get("injuryStatus") or "", "elig": "/".join(elig)})
    return out


def _iepr_sezonas_mape():
    """(v1.1.161) Pēdējās arhivētās sezonas mape (sezonas/vesture/<sezona>) vai None."""
    v = os.path.join(MAPE, "vesture")
    sez = sorted((d for d in (os.listdir(v) if os.path.isdir(v) else []) if len(d) == 8 and d.isdigit()
                  and os.path.exists(os.path.join(v, d, "speletaji.csv"))), reverse=True)
    return os.path.join(v, sez[0]) if sez else None


def nhl_speletaji():
    """[{pid, vards, kom, grupa ("F" / "D" / "G"), poz}] no speletaji.csv un vartsargi.csv (pēdējā zināmā komanda).
    (v1.1.161) Arī no pagājušās sezonas – citādi pirms sezonas un tās pirmajās dienās gandrīz nevienu ESPN spēlētāju nevar sasaistīt
    (2026/27 pēc 1. spēļu dienas – tikai 111 no 362 populārākajiem), un tāpat tos, kas traumas dēļ šosezon vēl nav spēlējuši."""
    pec_id = {}
    for mape in (_iepr_sezonas_mape(), MAPE):
        for fails in ("speletaji.csv", "vartsargi.csv"):
            p = os.path.join(mape, fails) if mape else ""
            if not p or not os.path.exists(p):
                continue
            with open(p, encoding="utf-8-sig") as f:
                for r in csv.DictReader(f):
                    try:
                        pid = int(float(r.get("playerId") or 0))
                    except ValueError:
                        continue
                    if pid:
                        vecs = pec_id.get(pid)
                        if vecs is None or r["datums"] >= vecs[2]:
                            pec_id[pid] = (r.get("vards", ""), r.get("team", ""), r["datums"], "G" if fails == "vartsargi.csv" else r.get("pozicija", ""))
    return [_nhl_rinda(pid, v, kom, poz) for pid, (v, kom, _, poz) in pec_id.items()]


def _nhl_rinda(pid, vards, kom, poz):
    return {"pid": int(pid), "vards": vards, "kom": kom, "poz": {"L": "LW", "R": "RW"}.get(poz, poz), "grupa": _grupa(poz)}


def nhl_sastavi(komandas):
    """(v1.1.161) Komandu pašreizējie sastāvi no NHL (api-web.nhle.com/v1/roster/<KOM>/current) – jaunpienācējiem, kas NHL vēl nav spēlējuši.
    Ja kāda komanda neielādējas, tā tiek izlaista."""
    import requests
    out = []
    for kom in komandas:
        try:
            r = requests.get(f"https://api-web.nhle.com/v1/roster/{kom}/current", headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
            r.raise_for_status()
            d = r.json()
            for x in (d.get("forwards") or []) + (d.get("defensemen") or []) + (d.get("goalies") or []):
                vards = " ".join(str((x.get(k) or {}).get("default") or "") for k in ("firstName", "lastName")).strip()
                if x.get("id") and vards:
                    out.append(_nhl_rinda(x["id"], vards, kom, str(x.get("positionCode") or "")))
        except Exception as ex:                                        # noqa: BLE001
            print(f"NHL sastāvs {kom}: {type(ex).__name__}")
    return out


MIN_ROST_SASTAVAM = 1.0      # nesasaistīts spēlētājs ar vismaz tik % rostered → meklē viņa komandas NHL sastāvā


def sasaistit_ar_sastaviem(rindas, nhl):
    """(v1.1.161) sasaistit() un, ja kāds populārs spēlētājs palicis bez NHL id, – vēlreiz kopā ar viņa komandas pašreizējo sastāvu."""
    n = sasaistit(rindas, nhl)
    kom = sorted({r["komanda"] for r in rindas if not r["playerId"] and r.get("komanda") and float(r.get("rostered") or 0) >= MIN_ROST_SASTAVAM})
    if not kom:
        return n
    zin = {x["pid"] for x in nhl}
    jauni = [x for x in nhl_sastavi(kom) if x["pid"] not in zin]
    if jauni:
        n = sasaistit(rindas, nhl + jauni)
        print(f"NHL sastāvi ({', '.join(kom)}): +{len(jauni)} spēlētāji, kas NHL datos vēl nav bijuši")
    return n


def _grupa(poz):
    return poz if poz in ("D", "G") else "F"


def sasaistit(rindas, nhl):
    """Ieraksta rindām playerId (NHL id vai ""). Katrs NHL spēlētājs – ne vairāk kā vienam ESPN spēlētājam (vispirms populārākajiem).
    Soļi: 1) pilns vārds, 2) bez iniciāļiem, 3) uzvārds + vārda pirmie 2 burti + pozīciju grupa, 4) NHL īsais vārds ("A. Tuch" – tā bieži ir
    pagājušās sezonas arhīvā): uzvārds + iniciālis + grupa, 5) uzvārds + komanda + grupa, ja tāds ir tikai viens un iniciālis neatšķiras."""
    from collections import defaultdict
    pilni, bez, sais, uzv, isie = (defaultdict(list) for _ in range(5))
    for x in nhl:
        n1, n2 = norm_pilns(x["vards"]), norm(x["vards"])
        d = n2.split() or [""]
        pilni[n1].append(x)
        bez[n2].append(x)
        sais[(" ".join(d[1:]), d[0][:2], x["grupa"])].append(x)
        uzv[(d[-1], x["kom"], x["grupa"])].append(x)
        x["ini"] = (n1.split() or [""])[0][:1]
        if len((n1.split() or [""])[0]) == 1:                                            # "a tuch"
            isie[(" ".join(d), x["ini"], x["grupa"])].append(x)
    aiznemti = set()
    for r in rindas:
        r["playerId"] = ""
    sec = sorted(rindas, key=lambda r: -float(r.get("rostered") or 0))

    def izvele(kand, r, stingri):
        """Viens derīgs kandidāts vai None. stingri – arī vienīgajam jāsakrīt komandai (ja ESPN to dod)."""
        g = _grupa(r.get("poz") or "")
        kand = [k for k in kand if k["pid"] not in aiznemti and (k["grupa"] == "G") == (g == "G")]
        if stingri:
            kand = [k for k in kand if k["grupa"] == g]
        for f in (lambda k: k["kom"] == r.get("komanda"), lambda k: k["grupa"] == g, lambda k: k["poz"] == r.get("poz")):
            if len(kand) <= 1:
                break
            kand = [k for k in kand if f(k)] or kand
        return kand[0] if len(kand) == 1 else None

    def lieto(kand_f, stingri=False, tikai_viens=False):
        for r in sec:
            if r["playerId"]:
                continue
            kand = kand_f(r)
            if tikai_viens and len(kand) != 1:
                continue
            k = izvele(kand, r, stingri)
            if k is not None:
                r["playerId"] = k["pid"]
                aiznemti.add(k["pid"])
    lieto(lambda r: pilni.get(norm_pilns(r["vards"]), []))
    lieto(lambda r: bez.get(norm(r["vards"]), []))
    dal = lambda r: (norm(r["vards"]).split() or [""])                                  # noqa: E731
    lieto(lambda r: sais.get((" ".join(dal(r)[1:]), dal(r)[0][:2], _grupa(r.get("poz") or "")), []), stingri=True)
    ini = lambda r: (norm_pilns(r["vards"]).split() or [""])[0][:1]                      # noqa: E731
    lieto(lambda r: isie.get((" ".join(dal(r)[1:]), ini(r), _grupa(r.get("poz") or "")), []), stingri=True)      # (v1.1.161)
    lieto(lambda r: [k for k in uzv.get((dal(r)[-1], r.get("komanda"), _grupa(r.get("poz") or "")), []) if k["ini"] == ini(r)]
          if r.get("komanda") and float(r.get("rostered") or 0) >= 0.05 else [], stingri=True, tikai_viens=True)
    return sum(1 for r in rindas if r["playerId"])


def saglabat(rindas, sodien):
    kol = ["espn_id", "playerId", "vards", "komanda", "poz", "rostered", "trauma", "datums", "elig"]
    with open(FAILS, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=kol)
        w.writeheader()
        for r in sorted(rindas, key=lambda x: -x["rostered"]):
            w.writerow({**{k: r.get(k, "") for k in kol}, "datums": sodien})
    # vēsture: šodienas rindas aizstāj iepriekšējās šodienas rindas; vecākas par 15 dienām tiek dzēstas
    robeza = (date.fromisoformat(sodien) - timedelta(days=VESTURES_DIENAS)).isoformat()
    vecas = []
    if os.path.exists(VESTURE):
        with open(VESTURE, encoding="utf-8") as f:
            vecas = [r for r in csv.DictReader(f) if robeza <= r["datums"] < sodien]
    jaunas = [{"datums": sodien, "espn_id": r["espn_id"], "rostered": r["rostered"]} for r in rindas if r["rostered"] >= MIN_VESTUREI]
    with open(VESTURE, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["datums", "espn_id", "rostered"])
        w.writeheader()
        w.writerows(vecas + jaunas)
    # traumu vēsture: visa sezona (šodienas rindas aizstāj iepriekšējās šodienas rindas)
    tk = ["datums", "espn_id", "playerId", "vards", "komanda", "poz", "trauma"]
    vecas_t = []
    if os.path.exists(TRAUMU_VESTURE):
        with open(TRAUMU_VESTURE, encoding="utf-8") as f:
            vecas_t = [r for r in csv.DictReader(f) if r["datums"] != sodien]
    jaunas_t = [{**{k: r.get(k, "") for k in tk}, "datums": sodien} for r in rindas if r.get("trauma") and r["trauma"] != "ACTIVE"]
    with open(TRAUMU_VESTURE, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=tk)
        w.writeheader()
        w.writerows(vecas_t + jaunas_t)


def parsasaistit():
    """--sasaistit: pārrēķina playerId esošajā fantasy_espn.csv (bez ielādes no ESPN)."""
    with open(FAILS, encoding="utf-8") as f:
        rd = csv.DictReader(f)
        kol, rindas = rd.fieldnames, list(rd)
    n0 = sum(1 for r in rindas if r["playerId"])
    n = sasaistit(rindas, nhl_speletaji())
    with open(FAILS, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=kol)
        w.writeheader()
        w.writerows(rindas)
    print(f"Sasaistīti ar NHL: {n} (bija {n0}) no {len(rindas)}. → {FAILS}")
    return 0


def main():
    if "--sasaistit" in sys.argv:
        return parsasaistit()
    sodien = datetime.now(timezone.utc).date().isoformat()
    sez = espn_sezona()
    try:
        dati = ielasit_espn(sez)
    except Exception as ex:                                            # noqa: BLE001
        print(f"::warning::ESPN fantasy dati neielādējās ({type(ex).__name__}: {ex}) – paliek vecais fails.")
        return 0
    rindas = parset(dati)
    if len(rindas) < 300:
        print(f"::warning::ESPN atgrieza tikai {len(rindas)} spēlētājus ar % rostered – iespējams, mainījies API. Fails netiek mainīts.")
        return 0
    n = sasaistit_ar_sastaviem(rindas, nhl_speletaji())
    saglabat(rindas, sodien)
    virs1 = sum(r["rostered"] >= 1 for r in rindas)
    traumas = sum(r["trauma"] in ("OUT", "INJURY_RESERVE", "DAY_TO_DAY") for r in rindas)
    print(f"ESPN {sez}: {len(rindas)} spēlētāji ar % rostered ({virs1} ≥ 1 %), sasaistīti ar NHL: {n}, ar traumu: {traumas}. → {FAILS}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
