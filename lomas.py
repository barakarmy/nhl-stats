"""
lomas.py – kurš spēlē pirmajā vairākuma vienībā (PP1) un kurā maiņā, no NHL maiņu datiem (shift charts) → sezonas/lomas.csv (kopš v1.1.187).

Fantasy spēlētājam tas ir svarīgākais agrais signāls: kad spēlētāju paceļ uz PP1 vai pirmo maiņu, punkti parasti nāk pēc dažām spēlēm, bet
pārējie viņu paņem tikai tad, kad punkti jau ir. Lietotne to rāda My team, Pickups un Fantasy card (lapas/fantasy/loma.py).

Katrai spēlei un laukuma spēlētājam viena rinda:
  poz        F / D
  pp         sekundes laukumā, kad komanda spēlē vairākumā;  pp_kom – komandas vairākuma laiks šajā spēlē;  pp1 = 1, ja viņš ir viens no pieciem,
             kas šajā spēlē vairākumā bija visvairāk, un laukumā bija vismaz trešdaļu tā laika
  pk, pk_kom tas pats mazākumam
  l5         sekundes laukumā 5 pret 5
  maina      maiņa pēc laika 5 pret 5: uzbrucējiem 1–4 (trijnieks, kas visvairāk bija laukumā kopā), aizsargiem 1–3 (pāris); 0 – pastāvīgas maiņas nebija
  biedri     maiņas biedru NHL ID ar "-"

Avots – tie paši dati, ko ielādē onice.py (https://api.nhle.com/stats/rest/en/shiftcharts). Glabā tikai pēdējās DIENAS dienas: lomas salīdzina pēdējās
spēles ar iepriekšējām, sezonas sākums nav vajadzīgs. Spēles bez NHL maiņu datiem izlaiž.
(v1.1.188) NHL maiņas prasa tikai par pēdējām JAUTA dienām. Vecākām spēlēm tā 30.12.2026 atbildēja ar tukšu sarakstu (izņemot 21.–22.11.), kaut kad spēles bija
jaunas, dati bija; tāpēc vēsture krājas šajā failā, un veco spēļu prasīšana katru dienu tikai kavētu darbplūsmu par ~3 minūtēm.

Palaiž onice.py --aktiva pats (ikdienas darbplūsmā). Ar roku: python lomas.py [--dienas 14] [--max 400]
"""
import csv
import os
import sys
import time
from datetime import date, timedelta
from itertools import combinations

import numpy as np
import pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)

IZVADE = os.path.join(BASE, "sezonas", "lomas.csv")
KOL = ["datums", "game_id", "team", "playerId", "poz", "pp", "pp_kom", "pp1", "pk", "pk_kom", "l5", "maina", "biedri"]
DIENAS = 45                  # tik dienas glabā (~18 spēles katrai komandai)
JAUTA = 14                   # tik senas spēles vēl prasa NHL
MAKS_KL = 6                  # tik spēles pēc kārtas NHL neatbild → šoreiz pietiek (pārējās nākamajā palaidienā)
MIN_SEK = 8                  # īsāks skaitliskais pārsvars nav noraidījums, bet maiņas brīdis
PP_MIN = 40                  # tik sekundes vairākumā komandai vajag, lai spēlē varētu pateikt, kurš ir PP1
MAINA_MIN = 90               # tik sekundes kopā 5 pret 5, lai trijnieku (pāri) sauktu par maiņu


def _bez_isiem(v):
    """True posmi, kas īsāki par MIN_SEK, → False (maiņas brīdī vienai komandai sekundi divas ir mazāk spēlētāju); īsas pauzes starp posmiem aizpilda."""
    v = v.copy()
    for vert in (False, True):                               # vispirms aizpilda īsās pauzes, tad izmet īsos posmus
        r = np.flatnonzero(np.diff(np.concatenate(([0], (v == vert).astype(int), [0]))))
        for a, b in zip(r[::2], r[1::2]):
            if b - a < MIN_SEK and (vert or (a > 0 and b < len(v))):
                v[a:b] = not vert
    return v


def _mainas(on5, idx, k):
    """Maiņas: nesaistītas k spēlētāju grupas ar lielāko kopīgo laiku; [(biedri, vidējais 5v5 laiks)] – garākā vispirms."""
    if len(idx) < k:
        return []
    L = sorted(((int(np.logical_and.reduce(on5[list(c)]).sum()), c) for c in combinations(idx, k)), key=lambda x: -x[0])
    out, izm = [], set()
    for t, c in L:
        if t < MAINA_MIN:
            break
        if not izm & set(c):
            izm |= set(c)
            out.append((c, float(on5[list(c)].sum(axis=1).mean())))
    return sorted(out, key=lambda x: -x[1])


def spele(gid, datums, mainas, vartsargi, pozicijas):
    """Vienas spēles rindas. mainas – [(playerId, komanda, sākums_s, beigas_s)] (onice.mainas_no_api); vartsargi – ID kopa; pozicijas – {ID: C/L/R/D}."""
    sp = sorted({(p, t) for p, t, _, _ in mainas if p not in vartsargi and p in pozicijas})
    kom = sorted({t for _, t in sp})
    if len(kom) != 2:
        return []
    idx, T = {p: i for i, (p, _) in enumerate(sp)}, max(b for _, _, _, b in mainas) + 1
    on, gk = np.zeros((len(sp), T + 1), dtype=bool), np.zeros((2, T + 1), dtype=bool)
    for p, t, a, b in mainas:
        if p in idx:
            on[idx[p], a + 1:b + 1] = True
        elif p in vartsargi and t in kom:
            gk[kom.index(t), a + 1:b + 1] = True
    kk = np.array([kom.index(t) for _, t in sp])
    sk = np.vstack([on[kk == i].sum(axis=0) for i in (0, 1)])
    pieci = np.all(sk == 5, axis=0) & np.all(gk, axis=0)
    # vairākums: pretiniekiem laukumā ne vairāk kā 4 un mazāk nekā mums (6 pret 5 ar tukšiem vārtiem nav vairākums); abiem jābūt laukumā vismaz trim
    par = [_bez_isiem((sk[1 - i] <= 4) & (sk[1 - i] >= 3) & (sk[i] > sk[1 - i])) for i in (0, 1)]
    F = [pozicijas[p] != "D" for p, _ in sp]
    out = []
    for i, t in enumerate(kom):
        savi = [j for j in range(len(sp)) if kk[j] == i]
        ppk, pkk = int(par[i].sum()), int(par[1 - i].sum())
        pp = {j: int((on[j] & par[i]).sum()) for j in savi}
        pirmie = set(sorted(savi, key=lambda j: -pp[j])[:5]) if ppk >= PP_MIN else set()
        on5 = on & pieci
        maina = {}
        for grupa, k in (([j for j in savi if F[j]], 3), ([j for j in savi if not F[j]], 2)):
            for n, (c, _t) in enumerate(_mainas(on5, grupa, k), 1):
                for j in c:
                    maina[j] = (n, "-".join(str(sp[x][0]) for x in c if x != j))
        for j in savi:
            m, b = maina.get(j, (0, ""))
            out.append({"datums": datums, "game_id": gid, "team": t, "playerId": sp[j][0], "poz": "F" if F[j] else "D", "pp": pp[j], "pp_kom": ppk,
                        "pp1": int(j in pirmie and pp[j] * 3 >= ppk), "pk": int((on[j] & par[1 - i]).sum()), "pk_kom": pkk, "l5": int(on5[j].sum()), "maina": m, "biedri": b})
    return out


def atjaunot(dienas=JAUTA, maks=400):
    """Ielādē trūkstošās pēdējo dienu spēles un pārraksta sezonas/lomas.csv."""
    import requests
    from onice import PILNS, URL, _boxscore_toi, mainas_no_api
    mape = os.path.dirname(IZVADE)
    no, no_j = ((date.today() - timedelta(days=d)).isoformat() for d in (max(DIENAS, dienas), dienas))      # no kuras dienas glabā un no kuras prasa
    sg = pd.read_csv(os.path.join(mape, "speles.csv"), encoding="utf-8-sig", low_memory=False)
    sg = sg[sg["home_total"].notna() & (sg["datums"].astype(str) >= no_j)]
    pl = pd.read_csv(os.path.join(mape, "speletaji.csv"), encoding="utf-8-sig", low_memory=False, usecols=["datums", "game_id", "playerId", "pozicija"])
    vg = pd.read_csv(os.path.join(mape, "vartsargi.csv"), encoding="utf-8-sig", low_memory=False, usecols=["game_id", "playerId"])
    poz = {int(p): str(z) for p, z in zip(pd.to_numeric(pl["playerId"], errors="coerce").fillna(0), pl["pozicija"]) if str(z) != "G" and p}
    vid = {g: set(pd.to_numeric(x, errors="coerce").dropna().astype(int)) for g, x in vg.groupby("game_id")["playerId"]}
    L = []
    if os.path.exists(IZVADE):
        with open(IZVADE, encoding="utf-8-sig", newline="") as f:
            L = list(csv.DictReader(f))
    vecas = [r for r in L if r.get("datums", "") >= no] if L and list(L[0]) == KOL else []
    ir = {str(r["game_id"]) for r in vecas}
    gf = os.path.join(mape, "onice_gatavs.txt")               # spēles, kurām NHL maiņu datus nav publicējusi
    bez = {x.split(",")[0].strip() for x in open(gf, encoding="utf-8") if x.strip().endswith("bez_datiem")} if os.path.exists(gf) else set()
    darbs = [(int(r.game_id), str(r.datums)) for r in sg.itertuples(index=False) if str(r.game_id) not in ir | bez][-maks:]
    print(f"lomas.csv: jāielādē {len(darbs)} spēles no {no_j} (glabā no {no})")
    box, ses, jaunas, tuksas, kl = _boxscore_toi(mape), requests.Session(), [], 0, 0
    for gid, datums in darbs:
        dati = None
        for k in range(2):
            try:
                r = ses.get(URL.format(gid), timeout=30)
                if r.status_code == 200:
                    dati = r.json()
                    break
            except Exception:                                 # noqa: BLE001
                pass
            time.sleep(1 + k)
        kl = kl + 1 if dati is None else 0
        if kl >= MAKS_KL:
            print("  NHL neatbild – pārējās spēles nākamajā palaidienā")
            break
        m, v = mainas_no_api(dati), vid.get(gid, set())
        laiks = sum(b - a for p, _, a, b in m if p not in v) / 60
        if not m or (box.get(str(gid), 0) > 0 and laiks / box[str(gid)] < PILNS):      # datu vēl nav vai tie nav pilni – mēģinās nākamreiz
            tuksas += 1
            continue
        jaunas += spele(gid, datums, m, v, poz)
        time.sleep(0.15)
    if tuksas:
        print(f"  bez (pilniem) NHL maiņu datiem: {tuksas}")
    if not jaunas and len(vecas) == len(L):                   # nekas nav mainījies
        return 0
    visas = sorted(vecas + jaunas, key=lambda r: (str(r["datums"]), int(r["game_id"]), str(r["team"]), -int(r["l5"])))
    if not visas:
        return 0
    with open(IZVADE, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=KOL)
        w.writeheader()
        w.writerows(visas)
    print(f"  gatavs: {len({str(r['game_id']) for r in jaunas})} jaunas spēles, failā {len({str(r['game_id']) for r in visas})}")
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    sys.exit(atjaunot(int(a[a.index("--dienas") + 1]) if "--dienas" in a else JAUTA, int(a[a.index("--max") + 1]) if "--max" in a else 400))
