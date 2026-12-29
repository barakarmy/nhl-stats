"""
fantasy_adv.py – padziļinātā fantasy statistika visiem laukuma spēlētājiem → sezonas/fantasy_advanced.csv

Viens fails Google Sheets tabulai (caur nhl-feed: https://barakarmy.github.io/nhl-feed/advanced.csv).
Katram spēlētājam trīs periodi: visa sezona (s_), pēdējās 30 dienas (l30_) un 14 dienas (l14_):
  SKAITĪTĀJI: gp, g, a, pts, ppp (punkti vairākumā), sog, hit, blk, shp, pm, pim,
              fow (uzvarētie iemetieni – sezonas/iemetieni.csv), gwg (uzvaras vārti – no varti.csv; kopš 15.12.2026)
  INDIVIDUĀLIE (visas situācijas, bez metieniem tukšos vārtos):
    toi_gp (min), sog60, iff60 (neblokētie mēģinājumi), icf60 (visi mēģinājumi = Corsi),
    ixg60, iscf60 (iespējas, xG ≥ 0.045), ihdcf60 (bīstamās iespējas, xG ≥ 0.09), g_ixg (vārti − ixG = "veiksme")
    Kopš 28.12.2026 ixg60 un g_ixg ir ar metieniem tukšos vārtos (kā vārtos g): agrāk vārti tos skaitīja, bet ixG nē, un, piem., spēlētājs ar 4 vārtiem
    tukšos vārtos izskatījās veiksmīgs, kaut patiesībā neveicās.
  ON-ICE 5v5 (no maiņu datiem, sezonas/onice.csv):
    toi5_gp, cf60, ca60, cf_pct, xgf60, xga60, xgf_pct, scf60, sca60, hdcf60, hdca60, pdo (vārtu realizācija + atvairītie)
  ESPN: rostered (% līgu), rostered_7d (izmaiņa 7 dienās), status (ACTIVE / DAY_TO_DAY / OUT / INJURY_RESERVE)

Palaiž ikdienas darbplūsma (pēc onice.py un fantasy_espn.py). Ar roku: python fantasy_adv.py
"""
import os
import sys
from datetime import timedelta

import numpy as np
import pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
import xg as xgm  # noqa: E402

MAPE = os.path.join(BASE, "sezonas")
IZVADE = os.path.join(MAPE, "fantasy_advanced.csv")
IESPEJA, BISTAMS = 0.045, 0.09
PERIODI = (("s_", None), ("l30_", 30), ("l14_", 14))


def _lasit(nos):
    p = os.path.join(MAPE, nos)
    return pd.read_csv(p, encoding="utf-8-sig", low_memory=False) if os.path.exists(p) else None


def _toi(t):
    try:
        m, s = str(t).split(":")
        return int(m) + int(s) / 60
    except ValueError:
        return np.nan


def _r(v, n=2):
    return np.round(v, n)


def uzvaras_varti(va):
    """varti.csv → uzvaras vārtu rindas (datums, scorer_id): uzvarētājas komandas (zaudētāja vārti + 1). vārti.
    Spēles, kas izšķirtas metienu sērijā, uzvaras vārtus nedod."""
    if va is None or va.empty:
        return pd.DataFrame(columns=["datums", "scorer_id"])
    v = va[va["period_type"].astype(str) != "SO"].copy()
    v["_ord"] = pd.to_numeric(v["period"], errors="coerce").fillna(0) * 10000 + v["laiks"].map(_toi).fillna(0) * 60
    v = v.sort_values(["game_id", "_ord"])
    out = []
    for gid, g in v.groupby("game_id"):
        h, a = pd.to_numeric(g["home_score"], errors="coerce"), pd.to_numeric(g["away_score"], errors="coerce")
        if h.isna().any() or a.isna().any() or h.iloc[-1] == a.iloc[-1]:
            continue
        maj = h.iloc[-1] > a.iloc[-1]
        merk = min(h.iloc[-1], a.iloc[-1]) + 1
        sc = h if maj else a
        r = g[(sc == merk) & (sc.diff().fillna(sc) > 0)]
        if len(r):
            out.append({"datums": r.iloc[0]["datums"], "scorer_id": r.iloc[0]["scorer_id"]})
    return pd.DataFrame(out)


def periods(sp, m, bl, oi, va, no, lidz, pfx, fo=None, gw=None, mv=None):
    """Viena perioda rādītāji (indekss: playerId). m – metieni ar vārtsargu vārtos, mv – visi metieni (arī tukšos vārtos) ixG aprēķinam."""
    s = sp[(sp["datums"] >= no) & (sp["datums"] <= lidz)]
    g = s.groupby("playerId").agg(gp=("game_id", "nunique"), G=("goals", "sum"), A=("assists", "sum"), P=("points", "sum"),
                                  SOG=("sog", "sum"), HIT=("hits", "sum"), BLK=("blockedShots", "sum"), TOI=("toi_m", "sum"),
                                  PM=("plusMinus", "sum"), PIM=("pim", "sum"))
    if va is not None:
        v0 = va[(va["datums"] >= no) & (va["datums"] <= lidz)]
        for k, sit in (("PPP", "pp"), ("SHP", "sh")):                # vairākuma / mazākuma punkti
            v = v0[v0["strength"].astype(str).str.lower() == sit]
            pp = pd.concat([pd.to_numeric(v[c], errors="coerce") for c in ("scorer_id", "assist1_id", "assist2_id")]).dropna().astype(int).value_counts()
            g[k] = pp.reindex(g.index).fillna(0).astype(int)
    else:
        g["PPP"], g["SHP"] = np.nan, np.nan
    if fo is not None:                                               # uzvarētie iemetieni
        f0 = fo[(fo["datums"] >= no) & (fo["datums"] <= lidz)]
        g["FOW"] = f0.groupby("playerId")["fow"].sum().reindex(g.index).fillna(0).astype(int)
    else:
        g["FOW"] = np.nan
    if gw is not None and len(gw):                                   # uzvaras vārti
        w0 = gw[(gw["datums"] >= no) & (gw["datums"] <= lidz)]
        g["GWG"] = pd.to_numeric(w0["scorer_id"], errors="coerce").dropna().astype(int).value_counts().reindex(g.index).fillna(0).astype(int)
    else:
        g["GWG"] = 0 if va is not None else np.nan
    mm = m[(m["datums"] >= no) & (m["datums"] <= lidz)]
    mg = mm.groupby("metejs")
    g["iFF"] = mg.size().reindex(g.index).fillna(0)
    mv = m if mv is None else mv
    g["ixG"] = mv[(mv["datums"] >= no) & (mv["datums"] <= lidz)].groupby("metejs")["xg"].sum().reindex(g.index).fillna(0)
    g["iSC"] = mm[mm["xg"] >= IESPEJA].groupby("metejs").size().reindex(g.index).fillna(0)
    g["iHD"] = mm[mm["xg"] >= BISTAMS].groupby("metejs").size().reindex(g.index).fillna(0)
    if bl is not None:
        b = bl[(bl["datums"] >= no) & (bl["datums"] <= lidz)]
        g["iCF"] = g["iFF"] + b.groupby("metejs").size().reindex(g.index).fillna(0)
    else:
        g["iCF"] = np.nan
    h = (g["TOI"] / 60).where(g["TOI"] > 0)
    out = pd.DataFrame(index=g.index)
    out["gp"] = g["gp"]
    for k in ("G", "A", "P", "PPP", "SOG", "HIT", "BLK", "SHP", "PM", "PIM", "FOW", "GWG"):
        out[k.lower() if k != "P" else "pts"] = g[k]
    out["toi_gp"] = _r(g["TOI"] / g["gp"])
    for k, n in (("SOG", "sog60"), ("iFF", "iff60"), ("iCF", "icf60"), ("ixG", "ixg60"), ("iSC", "iscf60"), ("iHD", "ihdcf60")):
        out[n] = _r(g[k] / h, 3 if n == "ixg60" else 2)
    out["g_ixg"] = _r(g["G"] - g["ixG"], 3)                       # (v1.1.184) ar 2 zīmēm 7,746 → 7,75 → lapā "+7.8", bet profila kartītē "+7.7"
    if oi is not None:
        o = oi[(oi["datums"] >= no) & (oi["datums"] <= lidz) & (oi["sit"] == "5v5")]
        a = o.groupby("playerId")[["toi", "CF", "CA", "xGF", "xGA", "SCF", "SCA", "HDCF", "HDCA", "GF", "GA", "SF", "SA"]].sum()
        a["gp5"] = o.groupby("playerId")["game_id"].nunique()
        h5 = (a["toi"] / 60).where(a["toi"] > 0)
        a2 = pd.DataFrame(index=a.index)
        a2["toi5_gp"] = _r(a["toi"] / a["gp5"])
        for k, n in (("CF", "cf60"), ("CA", "ca60"), ("xGF", "xgf60"), ("xGA", "xga60"), ("SCF", "scf60"), ("SCA", "sca60"),
                     ("HDCF", "hdcf60"), ("HDCA", "hdca60")):
            a2[n] = _r(a[k] / h5)
        a2["cf_pct"] = _r(a["CF"] / (a["CF"] + a["CA"]).where(a["CF"] + a["CA"] > 0) * 100, 1)
        a2["xgf_pct"] = _r(a["xGF"] / (a["xGF"] + a["xGA"]).where(a["xGF"] + a["xGA"] > 0) * 100, 1)
        sh = a["GF"] / a["SF"].where(a["SF"] > 0)
        sv = 1 - a["GA"] / a["SA"].where(a["SA"] > 0)
        a2["pdo"] = _r((sh + sv) * 100, 1)
        out = out.join(a2)
    return out.add_prefix(pfx)


def jaunaka_komanda(t, sp, e):
    """(22.12.2026) Komanda pēc maiņas vai waivers: ja ESPN šorīt rāda citu komandu nekā spēlētāja pēdējā spēle, ņem ESPN komandu –
    citādi līdz pirmajai spēlei jaunajā komandā viņam rādītu vecās komandas grafiku. Komandai, kurā viņš šosezon jau ir spēlējis agrāk, netic
    (tā ir novecojusi ziņa)."""
    if "komanda" not in e or "datums" not in e:
        return t["team"]
    ped = sp.groupby("playerId")["datums"].max()
    bijusas = sp.groupby("playerId")["team"].agg(set)
    ek, ed = e["komanda"].reindex(t.index), e["datums"].reindex(t.index)
    out = []
    for pid, kom in t["team"].items():
        k, d = ek.get(pid), ed.get(pid)
        der = isinstance(k, str) and k and k != kom and k not in bijusas.get(pid, set()) and str(d) >= str(ped.get(pid))
        out.append(k if der else kom)
    return out


def _tikai_rs(t):
    """(v1.1.161) Tikai regulārā sezona (spēles id 5.–6. cipars 02) – fantasy līgas izslēgšanas spēles neskaita."""
    return t if t is None or "game_id" not in t.columns else t[(pd.to_numeric(t["game_id"], errors="coerce") // 10000) % 100 == 2].copy()


def main():
    sp = _tikai_rs(_lasit("speletaji.csv"))
    m = _tikai_rs(_lasit("metieni.csv"))
    if sp is None or m is None or sp.empty:
        print("Nav speletaji.csv vai metieni.csv (vai tajos vēl nav regulārās sezonas spēļu) – fails netiek mainīts")
        return 1
    sp = sp[sp["pozicija"] != "G"].copy()
    sp["playerId"] = pd.to_numeric(sp["playerId"], errors="coerce")
    sp["toi_m"] = sp["toi"].map(_toi)
    mod = xgm.ielasit_modeli()
    m["xg"], tuksi = xgm.xg_varbutibas(m, mod), getattr(xgm, "tuksu_xg", lambda *_: None)(m, mod)
    m["metejs"] = pd.to_numeric(m["metejs"], errors="coerce")
    mv = m.assign(xg=m["xg"].fillna(tuksi)) if tuksi is not None else m
    mv = mv[mv["xg"].notna()]                                        # visi metieni, arī tukšos vārtos (bez metienu sērijas)
    m = m[m["xg"].notna()].copy()                                    # bez tukšajiem vārtiem un metienu sērijas
    bl = _tikai_rs(_lasit("bloketi.csv"))
    if bl is not None:
        bl = bl[pd.to_numeric(bl["tuksi"], errors="coerce").fillna(0) == 0].copy()
        bl["metejs"] = pd.to_numeric(bl["metejs"], errors="coerce")
    va = _tikai_rs(_lasit("varti.csv"))
    oi = _tikai_rs(_lasit("onice.csv"))
    fo = _tikai_rs(_lasit("iemetieni.csv"))
    if fo is not None:
        fo["playerId"] = pd.to_numeric(fo["playerId"], errors="coerce")
        fo["fow"] = pd.to_numeric(fo["fow"], errors="coerce").fillna(0)
    gw = uzvaras_varti(va)
    if oi is not None and "SCF" not in oi:
        oi["SCF"], oi["SCA"] = np.nan, np.nan
    lidz = sp["datums"].max()
    pamats = sp.sort_values("datums").groupby("playerId").agg(name=("vards", "last"), team=("team", "last"), pos=("pozicija", "last"))
    dfs = [pamats]
    for pfx, dienas in PERIODI:
        no = sp["datums"].min() if dienas is None else (pd.Timestamp(lidz) - timedelta(days=dienas - 1)).strftime("%Y-%m-%d")
        dfs.append(periods(sp, m, bl, oi, va, no, lidz, pfx, fo, gw, mv))
    t = pd.concat(dfs, axis=1).copy()
    t["rostered"], t["rostered_7d"], t["status"] = np.nan, np.nan, ""
    e = _lasit("fantasy_espn.csv")
    if e is not None:
        e = e[pd.to_numeric(e["playerId"], errors="coerce").notna()].copy()
        e["playerId"] = e["playerId"].astype(int)
        e = e.drop_duplicates("playerId").set_index("playerId")
        t["rostered"] = e["rostered"].reindex(t.index)
        t["status"] = e["trauma"].reindex(t.index) if "trauma" in e else ""
        t["team"] = jaunaka_komanda(t, sp, e)
        v = _lasit("fantasy_espn_vesture.csv")
        if v is not None and len(v):
            mer = (pd.Timestamp(e["datums"].max()) - timedelta(days=7)).strftime("%Y-%m-%d")
            vec = v[v["datums"] <= mer].sort_values("datums").drop_duplicates("espn_id", keep="last").set_index("espn_id")["rostered"]
            t["rostered_7d"] = _r(t["rostered"] - e["espn_id"].reindex(t.index).map(vec), 2) if len(vec) else np.nan
    t.index.name = "player_id"
    t = t[t["s_gp"].fillna(0) > 0].reset_index()
    t.insert(4, "stats_through", lidz)
    t = t.sort_values(["rostered", "s_toi_gp"], ascending=False, na_position="last")
    t.to_csv(IZVADE, index=False, encoding="utf-8")
    print(f"fantasy_advanced.csv: {len(t)} spēlētāji, {len(t.columns)} kolonnas, dati līdz {lidz}")
    return 0


def speletaju_izveles():
    """(v1.1.183) Dienas "Player picks" → sezonas/speletaju_picks.csv. Te, jo šis ir pēdējais solis pēc jauniem spēlētāju datiem un ESPN statusiem,
    un ikdienas darbplūsma saglabā visu mapi sezonas/. Kļūda galveno tabulu neietekmē."""
    try:
        import speletaju_picks
        speletaju_picks.saglabat()
    except Exception as ex:                                              # noqa: BLE001
        print(f"Player picks netika saglabāti: {type(ex).__name__}: {ex}")


if __name__ == "__main__":
    _rez = main()
    speletaju_izveles()
    sys.exit(_rez)
