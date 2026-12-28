"""
speletaju_picks.py – "Player picks": kuri spēlētāji šovakar visticamāk tiks pie punkta (POINT) un kuri gūs vārtus (GOAL).
(v1.1.183, 28.12.2026) Lietotnē: Predictions → Player picks. To pašu formulu lieto Shorts picks video (shorts_picks.py), tāpēc procenti sakrīt.

Aprēķins (tikai no spēlēm PIRMS attiecīgās dienas):
  1. spēlētāja vidējais spēlē – sezona + pēdējās 21 dienas, pievilkts pie līgas vidējā (jo mazāk spēļu, jo vairāk);
     vārtiem – 35 % gūtie vārti, 65 % xG (gaidāmie vārti pēc metienu kvalitātes);
  2. pretinieks – cik xG tas atļauj spēlē pēdējās 30 dienās pret līgas vidējo (robežās 0.80–1.25);
  3. mājas ledus;
  P(vismaz viens) = 1 − exp(−exp(b0 + b1·ln(vidējais) + b2·ln(pretinieks) + b3·mājās)).
  Koeficienti KAL sakalibrēti uz 2023.–2026. gada sezonām un pārbaudīti uz šīs (tā kalibrēšanā nav izmantota).
Izvēle: dienas labākie (līdz 3 katram veidam) starp tiem, kas spēlēja kādā no komandas pēdējām 2 spēlēm un nav OUT / IR / diskvalificēti.

Vēsture: sezonas/speletaju_picks.csv – NHL Daily Update (fantasy_adv.py beigās) katru rītu ~08:45 saglabā dienas izvēles un vairs tās nemaina;
ja saglabātais spēlētājs vēlāk ir OUT, bet viņa spēle nav sākusies, tiek pielikts nākamais. Nespēlēja (DNP) – neskaita.
Dienām pirms arhīva sākuma lietotne izvēles pārrēķina ar to pašu formulu tikai no iepriekšējo dienu datiem (atzīmētas "recalculated").

Komandrinda:  python speletaju_picks.py            → šodienas izvēles (neko nesaglabā)
              python speletaju_picks.py --saglabat → saglabā arhīvā (to dara darbplūsma)
              python speletaju_picks.py --parbaude → šīs sezonas rezultāti, katra diena rēķināta tikai no datiem pirms tās
"""
import os
import sys

import numpy as np
import pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))
FAILS = os.path.join(BASE, "sezonas", "speletaju_picks.csv")
KAL = {"GOAL": (.2988, 1.1881, .9544, .0817), "POINT": (-.0562, 1.0169, .967, .0958)}
VEIDI = ("POINT", "GOAL")
N_PICK = 3                       # izvēles dienā katram veidam
MIN_P = {"POINT": .55, "GOAL": .30}      # vājākas izvēles nerāda (mazie vakari)
MIN_SPELES = 8
NESPELE = ("OUT", "INJURY_RESERVE", "SUSPENSION")
KOLONNAS = ["diena", "game_id", "sakums_utc", "veids", "vieta", "playerId", "vards", "numurs", "pozicija", "komanda", "pret", "majas", "p", "saglabats"]
SP_KOL = ["datums", "game_id", "team", "playerId", "vards", "numurs", "pozicija", "goals", "assists", "points", "sog"]


def _dn(x):
    """Datums → vesels dienu skaits (salīdzināšanai)."""
    return (pd.to_datetime(pd.Series(x).astype(str).str[:10], errors="coerce") - pd.Timestamp("2000-01-01")).dt.days.to_numpy()


class Baze:
    """Sagatavotas uzkrātās summas: jebkuram spēlētājam un dienai viņa rādītājus līdz tai var nolasīt uzreiz (visa sezona – daļa sekundes)."""

    def __init__(s, sp, met):
        """sp – speletaji.csv; met – metieni ar kolonnu xg (kolonnas: datums, game_id, pretinieks, metejs, xg)."""
        d = sp[[k for k in SP_KOL if k in sp.columns]].copy()
        d["playerId"] = pd.to_numeric(d["playerId"], errors="coerce")
        d = d[d["playerId"].notna() & (d["pozicija"].astype(str) != "G")]
        d["playerId"], d["game_id"] = d["playerId"].astype("int64"), pd.to_numeric(d["game_id"], errors="coerce").astype("int64")
        for k in ("goals", "assists", "points", "sog"):
            d[k] = pd.to_numeric(d[k], errors="coerce").fillna(0)
        m = met[met["xg"].notna()]
        m = pd.DataFrame({"game_id": pd.to_numeric(m["game_id"], errors="coerce"), "metejs": pd.to_numeric(m["metejs"], errors="coerce"), "pretinieks": m["pretinieks"].astype(str),
                          "dn": _dn(m["datums"]), "xg": m["xg"].astype(float)})
        x = m[m["metejs"].notna()].groupby(["game_id", "metejs"])["xg"].sum().rename("xg").reset_index()
        x["playerId"], x["game_id"] = x["metejs"].astype("int64"), x["game_id"].astype("int64")
        d = d.merge(x[["game_id", "playerId", "xg"]], on=["game_id", "playerId"], how="left")
        d["xg"], d["dn"] = d["xg"].fillna(0.0), _dn(d["datums"])
        s.d = d = d.sort_values(["playerId", "dn", "game_id"]).reset_index(drop=True)
        s.ids, s.sak = np.unique(d["playerId"].to_numpy(), return_index=True)
        s.ats = np.searchsorted(s.ids, d["playerId"].to_numpy()) * 100000 + d["dn"].to_numpy()
        s.C = {k: np.concatenate([[0.0], d[k].to_numpy(float).cumsum()]) for k in ("goals", "points", "xg")}
        g = d.groupby("dn")[["goals", "points"]].sum()
        g["n"] = d.groupby("dn").size()
        s.l_dn, s.l = g.index.to_numpy(), g.cumsum()                    # līgas summas pa dienām
        t = m.groupby(["pretinieks", "dn", "game_id"])["xg"].sum().reset_index().sort_values(["pretinieks", "dn"])
        s.kom = np.unique(t["pretinieks"].to_numpy(str))
        s.k_ats = np.searchsorted(s.kom, t["pretinieks"].to_numpy(str)) * 100000 + t["dn"].to_numpy()
        s.k_c = np.concatenate([[0.0], t["xg"].to_numpy(float).cumsum()])
        s._aizs = {}

    def aizsardziba(s, dn):
        """Pretinieku aizsardzība dienas dn rītā: {komanda: xG pret viņiem spēlē pēdējās 30 dienās}, līgas vidējais."""
        if dn not in s._aizs:
            j = int(np.searchsorted(s.l_dn, dn, "left")) - 1
            if j < 0:
                s._aizs[dn] = ({}, np.nan)
            else:
                lidz, n = int(s.l_dn[j]), np.arange(len(s.kom)) * 100000
                a, b = np.searchsorted(s.k_ats, n + lidz - 29, "left"), np.searchsorted(s.k_ats, n + lidz, "right")
                with np.errstate(invalid="ignore", divide="ignore"):
                    v = np.where(b > a, (s.k_c[b] - s.k_c[a]) / (b - a), np.nan)
                s._aizs[dn] = ({k: float(x) for k, x in zip(s.kom, v) if np.isfinite(x)}, float(np.nanmean(v)) if np.isfinite(v).any() else np.nan)
        return s._aizs[dn]

    def varbutibas(s, pid, dn, pret, majas):
        """P(punkts), P(vārti) un sastāvdaļas; visi argumenti – vienāda garuma masīvi. n – cik spēļu spēlētājam pirms šīs dienas."""
        pid, dn = np.asarray(pid, "int64"), np.asarray(dn, "int64")
        i = np.clip(np.searchsorted(s.ids, pid), 0, len(s.ids) - 1)
        ir, k = s.ids[i] == pid, i * 100000
        j = np.searchsorted(s.l_dn, dn, "left") - 1                     # pēdējā diena ar spēlēm pirms šīs
        ir &= j >= 0
        j = np.maximum(j, 0)
        lidz = s.l_dn[j]
        b, a0, a21 = np.searchsorted(s.ats, k + dn, "left"), s.sak[i], np.searchsorted(s.ats, k + lidz - 20, "left")
        n, n21 = b - a0, b - np.maximum(a21, a0)
        S = {q: (c[b] - c[a0], c[b] - c[np.maximum(a21, a0)]) for q, c in s.C.items()}
        L = s.l.to_numpy(float)[j]
        lG, lP = L[:, 0] / L[:, 2], L[:, 1] / L[:, 2]
        sG = .35 * (S["goals"][0] + lG * 10) / (n + 10) + .65 * (S["xg"][0] + lG * 5) / (n + 5)
        sP = (S["points"][0] + lP * 8) / (n + 8)
        lam = {"GOAL": .7 * sG + .3 * (S["xg"][1] + sG * 5) / (n21 + 5), "POINT": .7 * sP + .3 * (S["points"][1] + sP * 6) / (n21 + 6)}
        fo = np.ones(len(pid))
        for q in np.unique(dn):
            az, vid = s.aizsardziba(int(q))
            m = dn == q
            if np.isfinite(vid) and vid > 0:
                fo[m] = [min(1.25, max(.8, az.get(str(o), vid) / vid)) for o in np.asarray(pret, object)[m]]
        out = pd.DataFrame({"n": np.where(ir, n, 0), "vid_g": S["goals"][0] / np.maximum(1, n), "vid_p": S["points"][0] / np.maximum(1, n), "vid_xg": S["xg"][0] / np.maximum(1, n), "pretinieks": fo})
        for v, (b0, b1, b2, b3) in KAL.items():
            out[v] = np.where(ir, 1 - np.exp(-np.exp(b0 + b1 * np.log(np.maximum(.005, lam[v])) + b2 * np.log(fo) + b3 * np.asarray(majas, float))), 0.0)
        return out


def ielasit_datus():
    """(speletaji, metieni ar xg, speles, kalendārs, traumas) no sezonas/ – darbplūsmai un komandrindai (lietotne dod savas kešotās tabulas)."""
    import datu_apstrade as da
    import xg as xgm
    sp, met, mod = da.ielasit_tabulu("speletaji"), da.ielasit_tabulu("metieni"), xgm.ielasit_modeli()
    if sp is None or met is None or mod is None:
        return None
    return sp, met.assign(xg=xgm.xg_varbutibas(met, mod)), da.ielasit_speles(), da.ielasit_kalendaru(), da.ielasit_tabulu("fantasy_espn")


def traumu_statusi(espn):
    """{playerId: ESPN statuss} – tikai tiem, kam tāds ir."""
    if espn is None or espn.empty or "trauma" not in espn:
        return {}
    e = espn[pd.to_numeric(espn["playerId"], errors="coerce").notna() & espn["trauma"].notna()]
    return {int(float(a)): str(b) for a, b in zip(e["playerId"], e["trauma"]) if str(b) not in ("", "ACTIVE")}


def kandidati(B, speles, diena, statusi=None):
    """
    Visi, kas šajā dienā varētu spēlēt, ar P(punkts) un P(vārti).
    speles – [(game_id, mājas, viesi, sākums UTC)]; diena – NHL datums "YYYY-MM-DD"; statusi – traumu_statusi().
    """
    dn = int(_dn([diena])[0])
    d = B.d[B.d["dn"] < dn]
    kur = {}
    for gid, h, a, sak in speles:
        kur.setdefault(str(h), (int(gid), str(a), 1, sak))
        kur.setdefault(str(a), (int(gid), str(h), 0, sak))
    if d.empty or not kur:
        return pd.DataFrame()
    d = d[d["team"].isin(list(kur))].sort_values(["dn", "game_id"])
    ped2 = d.drop_duplicates(["team", "game_id"], keep="last").groupby("team").tail(2)[["team", "game_id"]]
    akt = d.merge(ped2, on=["team", "game_id"])["playerId"].unique()
    x = B.d[(B.d["dn"] < dn) & B.d["playerId"].isin(akt)].drop_duplicates("playerId", keep="last")      # pēdējā rinda – pašreizējā komanda
    x = x[x["team"].isin(list(kur))]
    st = statusi or {}
    x = x[[st.get(int(p), "") not in NESPELE for p in x["playerId"]]]
    if x.empty:
        return pd.DataFrame()
    info = [kur[k] for k in x["team"]]
    o = pd.DataFrame({"diena": str(diena)[:10], "game_id": [i[0] for i in info], "sakums_utc": [i[3] for i in info], "playerId": x["playerId"].to_numpy(), "vards": x["vards"].to_numpy(),
                      "numurs": x["numurs"].to_numpy(), "pozicija": x["pozicija"].to_numpy(), "komanda": x["team"].to_numpy(), "pret": [i[1] for i in info], "majas": [i[2] for i in info]})
    o = pd.concat([o, B.varbutibas(o["playerId"], np.full(len(o), dn), o["pret"], o["majas"])], axis=1)
    o["statuss"] = [st.get(int(p), "") for p in o["playerId"]]
    return o[o["n"] >= MIN_SPELES].reset_index(drop=True)


def atlasit(kand, veids, n=N_PICK, izslegt=()):
    """Dienas labākie: līdz n ar lielāko varbūtību (ne zem MIN_P; "day-to-day" – tikai, ja citu nepietiek)."""
    if kand is None or kand.empty:
        return kand
    x = kand[(kand[veids] >= MIN_P[veids]) & ~kand["playerId"].isin(list(izslegt))]
    x = x.assign(_dtd=(x.get("statuss", "") == "DAY_TO_DAY")).sort_values(["_dtd", veids], ascending=[True, False]).head(n)
    return x.sort_values(veids, ascending=False).drop(columns="_dtd")


def pagatne(B, speles, no=None, lidz=None, n=N_PICK):
    """
    Katras aizvadītās dienas izvēles, rēķinot TIKAI no datiem pirms tās dienas (starp tiem, kas tajā dienā tiešām spēlēja), un kas notika.
    speles – spēļu tabula (home_team, away_team, game_id, sakums_utc). → DataFrame kā arhīvs + rezultats
    """
    if speles is None or speles.empty:
        return pd.DataFrame()
    s = speles.drop_duplicates("game_id").set_index(pd.to_numeric(speles.drop_duplicates("game_id")["game_id"], errors="coerce").astype("int64"))
    d = B.d[B.d["game_id"].isin(s.index)].copy()
    if no is not None:
        d = d[d["dn"] >= int(_dn([no])[0])]
    if lidz is not None:
        d = d[d["dn"] <= int(_dn([lidz])[0])]
    if d.empty:
        return pd.DataFrame()
    h = d["game_id"].map(s["home_team"]).astype(str).to_numpy()
    d["majas"] = (h == d["team"].astype(str).to_numpy()).astype(int)
    d["pret"] = np.where(d["majas"] == 1, d["game_id"].map(s["away_team"]).astype(str), h)
    d = pd.concat([d.reset_index(drop=True), B.varbutibas(d["playerId"], d["dn"], d["pret"], d["majas"])], axis=1)
    d = d[d["n"] >= MIN_SPELES]
    out = []
    for v in VEIDI:
        x = d[d[v] >= MIN_P[v]].sort_values(["dn", v], ascending=[True, False]).groupby("dn", sort=False).head(n).copy()
        x["veids"], x["p"], x["vieta"] = v, x[v], x.groupby("dn").cumcount() + 1
        out.append(x)
    x = pd.concat(out, ignore_index=True)
    x["diena"], x["komanda"], x["saglabats"] = x["datums"].astype(str).str[:10], x["team"], ""
    x["sakums_utc"] = x["game_id"].map(s["sakums_utc"]) if "sakums_utc" in s else ""
    return x[KOLONNAS]


def ielasit_arhivu(fails=FAILS):
    if not os.path.exists(fails):
        return pd.DataFrame(columns=KOLONNAS)
    try:
        return pd.read_csv(fails, encoding="utf-8-sig")
    except (OSError, ValueError, pd.errors.EmptyDataError):
        return pd.DataFrame(columns=KOLONNAS)


def rezultati(x, sp, speles):
    """Pieliek rezultats: W (izdevās), L (neizdevās), N (nespēlēja – neskaita) vai None (spēle vēl nav datos) un teksts "1 G, 1 A, 4 SOG"."""
    if x is None or x.empty:
        return pd.DataFrame(columns=KOLONNAS + ["rezultats", "teksts"])
    beig = set()
    if speles is not None and not speles.empty:
        beig = set(pd.to_numeric(speles.loc[speles["home_total"].notna(), "game_id"], errors="coerce").dropna().astype("int64"))
    q = sp[pd.to_numeric(sp["game_id"], errors="coerce").isin(set(pd.to_numeric(x["game_id"], errors="coerce")))]
    kas = {(int(g), int(p)): (int(a or 0), int(b or 0), int(c or 0)) for g, p, a, b, c in
           zip(pd.to_numeric(q["game_id"], errors="coerce").fillna(0), pd.to_numeric(q["playerId"], errors="coerce").fillna(0),
               *(pd.to_numeric(q[k], errors="coerce").fillna(0) for k in ("goals", "points", "sog")))}
    rez, tx = [], []
    for g, p, v in zip(x["game_id"], x["playerId"], x["veids"]):
        r = kas.get((int(g), int(p)))
        if int(g) not in beig:
            rez.append(None)
            tx.append("")
        elif r is None:
            rez.append("N")
            tx.append("did not play")
        else:
            rez.append("W" if (r[0] if v == "GOAL" else r[1]) > 0 else "L")
            tx.append(f"{r[0]} G, {r[1] - r[0]} A, {r[2]} SOG")
    return x.assign(rezultats=rez, teksts=tx)


def visa_vesture(B, sp, speles, arhivs):
    """Arhīvs + pārrēķinātās dienas pirms tā, ar rezultātiem (jaunākās augšā). Kolonna "saglabats" tukša → pārrēķināts."""
    a = arhivs if arhivs is not None else pd.DataFrame(columns=KOLONNAS)
    pirma = str(a["diena"].min())[:10] if len(a) else None
    v = pagatne(B, speles)
    if len(v) and pirma:
        v = v[v["diena"] < pirma]
    d = [z for z in (v, a) if z is not None and len(z)]
    if not d:
        return rezultati(None, sp, speles)
    return rezultati(pd.concat(d, ignore_index=True), sp, speles).sort_values(["diena", "veids", "vieta"], ascending=[False, False, True]).reset_index(drop=True)


def ieskaite(x, veids=None):
    """(izdevās, kopā, vidējā solītā varbūtība) – bez neizšķirtajiem un DNP."""
    if x is None or x.empty:
        return 0, 0, float("nan")
    y = x[x["rezultats"].isin(["W", "L"])]
    if veids:
        y = y[y["veids"] == veids]
    return int((y["rezultats"] == "W").sum()), len(y), float(y["p"].mean()) if len(y) else float("nan")


def atjaunot_arhivu(kand, statusi, tagad, fails=FAILS):
    """Pievieno dienas izvēles (tikai spēlēm, kas vēl nav sākušās). Saglabātās nemaina; ja kāds no tām tagad ir OUT – pieliek nākamo. → cik pievienoti"""
    a = ielasit_arhivu(fails)
    if kand is None or kand.empty:
        return 0
    diena, jauni = kand["diena"].iloc[0], []
    k = kand[pd.to_datetime(kand["sakums_utc"], utc=True, errors="coerce") > tagad]
    for v in VEIDI:
        ir = a[(a["diena"].astype(str) == diena) & (a["veids"] == v)] if len(a) else a
        der = [int(p) for p in ir["playerId"] if statusi.get(int(p), "") not in NESPELE] if len(ir) else []
        x = atlasit(k, v, N_PICK - len(der), [int(p) for p in ir["playerId"]] if len(ir) else ()) if len(der) < N_PICK else None
        if x is None or x.empty:
            continue
        for j, r in enumerate(x.to_dict("records"), len(ir) + 1):
            jauni.append({**{q: r.get(q) for q in KOLONNAS}, "veids": v, "vieta": j, "p": round(float(r[v]), 4), "saglabats": tagad.strftime("%Y-%m-%dT%H:%M:%SZ")})
    if jauni:
        a = pd.concat([z for z in (a, pd.DataFrame(jauni)) if len(z)], ignore_index=True)[KOLONNAS]
        a.to_csv(fails, index=False, encoding="utf-8")
    return len(jauni)


def dienas_speles(kal, tagad):
    """Šodienas (ASV austrumu datums) spēles, kas vēl nav sākušās: (diena, [(game_id, mājas, viesi, sākums)])."""
    diena = tagad.tz_convert("America/New_York").strftime("%Y-%m-%d")
    if kal is None or kal.empty:
        return diena, []
    k = kal[(kal["datums"].astype(str).str[:10] == diena) & (pd.to_datetime(kal["sakuma_laiks_utc"], utc=True, errors="coerce") > tagad)]
    if "speles_tips" in k:
        k = k[k["speles_tips"].astype(str).isin(["RS", "PO", "2", "3"])]
    return diena, [(int(g), str(h), str(a), str(s)) for g, h, a, s in zip(k["game_id"], k["majas_komanda"], k["viesu_komanda"], k["sakuma_laiks_utc"])]


def saglabat(tagad=None, fails=FAILS):
    """Darbplūsmai: šodienas izvēles → sezonas/speletaju_picks.csv. Kļūda neaptur datu atjaunināšanu."""
    tagad = tagad or pd.Timestamp.now(tz="UTC")
    dati = ielasit_datus()
    if dati is None:
        print("Player picks: nav spēlētāju vai metienu datu.")
        return 0
    sp, met, _, kal, espn = dati
    diena, speles = dienas_speles(kal, tagad)
    if not speles:
        print(f"Player picks: {diena} vairs nav nesāktu spēļu.")
        return 0
    st = traumu_statusi(espn)
    n = atjaunot_arhivu(kandidati(Baze(sp, met), speles, diena, st), st, tagad, fails)
    print(f"Player picks: {diena} – {len(speles)} spēles, +{n} izvēles saglabātas (kopā {len(ielasit_arhivu(fails))}).")
    return n


if __name__ == "__main__":
    sys.path.insert(0, BASE)
    if "--saglabat" in sys.argv:
        saglabat()
    else:
        sp_, met_, speles_, kal_, espn_ = ielasit_datus()
        B_ = Baze(sp_, met_)
        if "--parbaude" in sys.argv:
            v_ = rezultati(pagatne(B_, speles_), sp_, speles_)
            for ve in VEIDI:
                t_, n_, p_ = ieskaite(v_, ve)
                print(f"{ve}: {t_} no {n_} ({100 * t_ / max(1, n_):.1f} %), modelis solīja vidēji {100 * p_:.1f} %")
        else:
            diena_, sp_l = dienas_speles(kal_, pd.Timestamp.now(tz="UTC"))
            k_ = kandidati(B_, sp_l, diena_, traumu_statusi(espn_))
            for ve in VEIDI:
                print(f"\n{ve} – {diena_}")
                for r_ in atlasit(k_, ve, 6).to_dict("records") if len(k_) else []:
                    print(f"  {100 * r_[ve]:3.0f} %  {r_['vards']} ({r_['komanda']} pret {r_['pret']})")
