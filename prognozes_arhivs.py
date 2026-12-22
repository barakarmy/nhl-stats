"""
prognozes_arhivs.py – modeļa prognožu "momentuzņēmums" katrā koeficientu ielādē → sezonas/prognozes_arhivs.csv

Palaiž darbplūsma "NHL Odds" uzreiz pēc koeficienti.py. Katrai vēl nesāktajai spēlei, kurai ir koeficienti, saglabā:
- modeļa varbūtības TAJĀ BRĪDĪ (tikai no datiem, kas bija pieejami pirms spēles): 1X2 pamatlaikā, uzvarētājs ar OT,
  over pilnai spēlei (ar OT) Pinnacle galvenajai totāla līnijai;
- tā paša brīža Pinnacle koeficientus un labākos koeficientus (1, X, 2, uzvarētājs ar OT, over, under).
Vēlāk (lietotnē) tos salīdzina ar spēles rezultātu un ar pēdējiem zināmajiem koeficientiem pirms spēles (CLV).
Viena rinda = spēle × ielāde; vecās rindas netiek mainītas (godīga pārbaude bez "skatīšanās nākotnē").

Tajā pašā reizē tiek atlasīti arī "Picks" (picks.py): izvēles ar pietiekamu vērtību (EV) visos tirgos (1X2, ar OT, totāli, ±1.5)
→ sezonas/picks_arhivs.csv (vēsture "picks pret realitāti"). Ja picks atlase neizdodas, prognožu arhīvs tik un tā tiek saglabāts.

(v1.1.137) python prognozes_arhivs.py --pec-vartsargiem
  Palaiž darbplūsma "NHL Starting Goalies", kad mainījies kāds sākuma vārtsarga statuss, bet jauni koeficienti netika ielādēti.
  Picks tiek atlasīti ar PĒDĒJIEM ielādētajiem koeficientiem un jaunajiem vārtsargiem – tieši tā, kā tos tobrīd rāda lietotne –
  un saglabāti vēsturē (ielade = šī brīža laiks, avots "vārtsargi"). Prognožu arhīvs šajā režīmā netiek papildināts (tas paliek
  "viena rinda = spēle × koeficientu ielāde"), un noslēguma koeficienti netiek mainīti (koeficienti nav jauni).
  Iemesls: agrāk picks vēsturē nonāca tikai koeficientu ielādes brīdī. GitHub grafiks vakara ielādi bieži nokavē par 1–3 h
  (pēc spēļu sākuma), un papildu ielādes ir ierobežotas (2 dienā) – tāpēc lietotnē redzami picks pēc vārtsargu paziņošanas
  pazuda, sākoties spēlei, un vēsturē tie neparādījās.
"""
import os
import sys

import numpy as np
import pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
import datu_apstrade as da          # noqa: E402
import modelis                      # noqa: E402
import picks                        # noqa: E402

FAILS = os.path.join(BASE, "sezonas", "prognozes_arhivs.csv")


def _et_datums(t):
    """Spēles datums pēc ASV austrumu laika (kā NHL kalendārā) – atpūtas dienu skaitīšanai."""
    return (pd.Timestamp(t).tz_convert("America/New_York")).tz_localize(None).normalize()


def atputas_pazimes(g, kal, tagad):
    """Atpūta un ceļš nākamajām spēlēm: aizvadītās spēles (g) + kalendārā ieplānotās (ieskaitot citas nākotnes spēles)."""
    nak = kal[kal["sakums_utc"] > tagad].copy()
    nak = pd.DataFrame({"game_id": pd.to_numeric(nak["game_id"], errors="coerce").astype("int64"),
                        "datums": nak["sakums_utc"].map(_et_datums), "home": nak["majas_komanda"], "away": nak["viesu_komanda"],
                        "sezona": int(g["sezona"].max()), "po": (nak.get("speles_tips", "RS") == "PO").astype(int) if "speles_tips" in nak else 0,
                        "hg": 0, "ag": 0})
    pag = g[["game_id", "datums", "home", "away", "sezona", "po", "hg", "ag"]]
    viss = pd.concat([pag, nak], ignore_index=True).sort_values(["datums", "game_id"]).reset_index(drop=True)
    viss = modelis.pievienot_atputu(viss.drop(columns=[c for c in ("b2b_h", "b2b_a", "cels_h", "cels_a") if c in viss.columns]))
    return viss[viss["game_id"].isin(set(nak["game_id"]))].set_index("game_id")


def _koef(x, bk, tirgus, izn, lin=None):
    y = x[(x["tirgus"] == tirgus) & (x["iznakums"] == izn)]
    if lin is not None:
        y = y[(y["linija"] - lin).abs() < 1e-9]
    if bk:
        y = y[y["bukmeikers"] == bk]
    if y.empty:
        return np.nan
    return float(y["koef"].iloc[0]) if bk else float(y["koef"].max())


def _tiesnesi(gid):
    """Paziņotie galvenie tiesneši spēlei (sezonas/tiesnesi_planotie.csv) – Telegram ziņai."""
    c = os.path.join(BASE, "sezonas", "tiesnesi_planotie.csv")
    try:
        t = pd.read_csv(c, encoding="utf-8-sig")
        t = t[(pd.to_numeric(t["game_id"], errors="coerce") == int(gid)) & (t["loma"].astype(str).str.lower() == "referee")]
        return [str(v) for v in t["vards"].dropna().unique()]
    except Exception:                                     # noqa: BLE001
        return []


def _telegram_rinda(apskati):
    """(21.12.2026) Jaunajiem picks sagatavo Telegram ziņas (telegram_picks.py --sutit tās nosūta pēc saglabāšanas GitHub)."""
    if not picks.JAUNIE:
        return
    try:
        import telegram_picks
        zinas = []
        for r in picks.JAUNIE:
            info = dict(apskati.get(int(r["game_id"])) or {})
            info["tiesnesi"] = _tiesnesi(r["game_id"])
            zinas.append(telegram_picks.veidot_zinu(r, info))
        telegram_picks.pievienot_rindai(zinas)
        print(f"Telegram: {len(zinas)} ziņas rindā.")
    except Exception as e_:                               # noqa: BLE001
        print(f"Telegram ziņas netika sagatavotas: {e_}")


def _ticamie(vr, vu, statusi, kal, kom, b2b, gid):
    """(v1.1.161) Ticamie sākuma vārtsargi – ar komandas vēl neaizvadītajām spēlēm līdz šai (sk. modelis.ticamie_vartsargi)."""
    ped = vr.loc[vr["team"] == kom, "datums"].max()
    k = kal[(kal["majas_komanda"] == kom) | (kal["viesu_komanda"] == kom)]
    d = pd.to_datetime(k["datums"], errors="coerce")
    sis = d[pd.to_numeric(k["game_id"], errors="coerce") == gid]
    dn = list(d[(d > ped) & (d <= sis.iloc[0])]) if len(sis) and pd.notna(ped) else None
    return modelis.ticamie_vartsargi(vr, kom, b2b, vu, statusi, dn)


def _galvenais(vs):
    """Ticamākā vārtsarga vārds ("" – nav zināms)."""
    z = [x for x in vs or [] if x[1]]
    return max(z, key=lambda x: x[2])[1] if z else ""


def main(pec_vartsargiem=False):
    koef, meta = da.ielasit_koeficientus()
    if koef is None:
        print("Nav koeficientu – prognožu arhīvs netiek papildināts.")
        return 0
    tagad = pd.Timestamp.now(tz="UTC")
    koef["sakums_utc"] = pd.to_datetime(koef["sakums_utc"], utc=True)
    koef = koef[koef["sakums_utc"] > tagad]
    if koef.empty:
        print("Nav nesāktu spēļu ar koeficientiem.")
        return 0
    raw_db, _ = da.ielasit_db()
    raw_t = da.ielasit_speles()
    vg_d = [x for x in (da.ielasit_db_tabulu("vartsargi"), da.ielasit_tabulu("vartsargi")) if x is not None and not x.empty]
    vg = pd.concat(vg_d, ignore_index=True) if vg_d else None
    p, _ = modelis.ielasit_parametrus()
    metieni, xmod = None, None
    if modelis.vajag_metienus(p):
        import xg as xgm
        m_d = [x for x in (da.ielasit_db_tabulu("metieni"), da.ielasit_tabulu("metieni")) if x is not None and not x.empty]
        metieni = pd.concat(m_d, ignore_index=True) if m_d else None
        xmod = xgm.ielasit_modeli()
    raw_all = pd.concat([x for x in (raw_db, raw_t) if x is not None and not x.empty], ignore_index=True)
    kal = da.ielasit_kalendaru()
    sez = max(int(raw_all["sezona"].max()), da.gaidama_sezona(kal))      # (v1.1.161) pirms jaunās sezonas 1. spēles pagājusī jau ir "iepriekšējā"
    sodiena = tagad.tz_convert(da.LV_TZ).tz_localize(None).normalize()
    sp_d = [x for x in (da.ielasit_db_tabulu("speletaji"), da.ielasit_tabulu("speletaji")) if x is not None and not x.empty]
    speletaji = pd.concat(sp_d, ignore_index=True) if sp_d else None      # sastāva korekcijai (kopš 10.12.2026)
    traumas = da.ielasit_tabulu("fantasy_espn")                          # ESPN OUT / IR statusi
    g, mod, vr, vu, p = modelis.sagatavot(raw_all, vg, metieni, p, sodiena, sez, xmod, speletaji=speletaji, traumas=traumas)
    svs = da.ielasit_sakuma_vartsargus()
    kal["sakums_utc"] = pd.to_datetime(kal["sakuma_laiks_utc"], utc=True)
    pazimes = atputas_pazimes(g, kal, tagad)
    statusi = modelis.vartsargu_statusi(traumas, tagad)                 # (v1.1.161) traumētos vārtsargus neparedz
    ielade = (meta or {}).get("ielade") or tagad.strftime("%Y-%m-%dT%H:%M:%SZ")
    rindas, pick_kand, apskati = [], [], {}
    for gid, x in koef.groupby("game_id"):
        home, away = x["majas"].iloc[0], x["viesi"].iloc[0]
        f = pazimes.loc[int(gid)] if int(gid) in pazimes.index else None
        fk = {k: int(f[k]) for k in ("b2b_h", "b2b_a", "cels_h", "cels_a")} if f is not None else {}
        po = int(f["po"]) if f is not None else 0
        sak = x["sakums_utc"].iloc[0]
        vs_h = _ticamie(vr, vu, statusi, kal, home, fk.get("b2b_h", 0), int(gid)) if vr is not None else []
        vs_a = _ticamie(vr, vu, statusi, kal, away, fk.get("b2b_a", 0), int(gid)) if vr is not None else []
        vs_h, st_h = modelis.apstiprinatie_vartsargi(vs_h, vr, home, *da.sakuma_vartsargs(svs, home, away, home, sak), vu)
        vs_a, st_a = modelis.apstiprinatie_vartsargi(vs_a, vr, away, *da.sakuma_vartsargs(svs, home, away, away, sak), vu)
        pr = modelis.prognoze(mod, g, home, away, p, po=po, vg_h=modelis.sagaidama_attieciba(vs_h),
                              vg_a=modelis.sagaidama_attieciba(vs_a), **fk)
        tot = x[(x["tirgus"] == "tot") & (x["bukmeikers"] == "pinnacle")]
        lin = float(tot["linija"].mode().iloc[0]) if not tot.empty else np.nan
        over_m = modelis.pilnas_speles_over(pr, lin) if not np.isnan(lin) else None
        apskati[int(gid)] = {                             # (21.12.2026) spēles apskats Telegram ziņai
            "lh": float(pr["lh"]), "la": float(pr["la"]), "x12": {k: float(v) for k, v in pr["1x2"].items()},
            "ml": {k: float(v) for k, v in pr["ar_ot"].items()}, "ticamiba": pr["ticamiba"],
            "tot_linija": None if np.isnan(lin) else float(lin), "over": None if over_m is None else float(over_m),
            "vartsargi": [(away, _galvenais(vs_a), st_a), (home, _galvenais(vs_h), st_h)],
        }
        try:                                              # Picks: visas izvēles ar šīs ielādes koeficientiem
            spele = {"game_id": int(gid), "sakums_utc": x["sakums_utc"].iloc[0].strftime("%Y-%m-%dT%H:%M:%SZ"), "majas": home, "viesi": away,
                     "ticamiba": pr["ticamiba"], "vartsargi": (st_h, st_a)}
            pick_kand += picks.kandidati(spele, picks.modela_varbutibas(pr, x), x)
        except Exception as e_:                           # noqa: BLE001
            print(f"Picks: spēle {gid} izlaista ({e_})")
        rindas.append({
            "game_id": int(gid), "ielade": ielade, "sakums_utc": x["sakums_utc"].iloc[0].strftime("%Y-%m-%dT%H:%M:%SZ"),
            "majas": home, "viesi": away, "lh": round(pr["lh"], 4), "la": round(pr["la"], 4),
            "m_1": round(pr["1x2"]["1"], 5), "m_X": round(pr["1x2"]["X"], 5), "m_2": round(pr["1x2"]["2"], 5),
            "m_ml1": round(pr["ar_ot"]["1"], 5), "m_ml2": round(pr["ar_ot"]["2"], 5),
            "tot_linija": lin, "m_over": round(over_m, 5) if over_m is not None else np.nan,
            **{f"pin_{i}": _koef(x, "pinnacle", "1x2", i) for i in ("1", "X", "2")},
            **{f"lab_{i}": _koef(x, None, "1x2", i) for i in ("1", "X", "2")},
            **{f"pin_ml{i}": _koef(x, "pinnacle", "ml", i) for i in ("1", "2")},
            **{f"lab_ml{i}": _koef(x, None, "ml", i) for i in ("1", "2")},
            "pin_over": _koef(x, "pinnacle", "tot", "over", lin) if not np.isnan(lin) else np.nan,
            "pin_under": _koef(x, "pinnacle", "tot", "under", lin) if not np.isnan(lin) else np.nan,
            "lab_over": _koef(x, None, "tot", "over", lin) if not np.isnan(lin) else np.nan,
            "lab_under": _koef(x, None, "tot", "under", lin) if not np.isnan(lin) else np.nan,
            "ticamiba": pr["ticamiba"],
            "vartsargs_h": _galvenais(vs_h), "vartsargs_a": _galvenais(vs_a),
            "vg_h": round(pr["vg_h"], 4), "vg_a": round(pr["vg_a"], 4),
            "sast_h": round(pr.get("sd_h", 0.0), 2), "sast_a": round(pr.get("sd_a", 0.0), 2), "vartsargs_h_statuss": st_h or "", "vartsargs_a_statuss": st_a or "",
        })
    if pec_vartsargiem:                                    # (v1.1.137) tikai picks ar esošajiem koeficientiem un jaunajiem vārtsargiem
        try:
            tagad_txt = tagad.strftime("%Y-%m-%dT%H:%M:%SZ")
            n, kopa = picks.atjaunot_arhivu(picks.atlasit(pick_kand), [], tagad_txt, tagad=tagad, avots="vārtsargi")
            print(f"Picks pēc vārtsargiem (koeficienti {ielade}): {len(pick_kand)} izvēles novērtētas, +{n} jauni picks (vēsturē kopā {kopa}).")
            _telegram_rinda(apskati)
        except Exception as e_:                           # noqa: BLE001
            print(f"Picks netika saglabāti: {e_}")
        return 0
    jaunas = pd.DataFrame(rindas)
    if os.path.exists(FAILS):
        vecas = pd.read_csv(FAILS)
        jaunas = pd.concat([vecas, jaunas], ignore_index=True).drop_duplicates(["game_id", "ielade"], keep="first")
    jaunas.sort_values(["sakums_utc", "game_id", "ielade"]).to_csv(FAILS, index=False)
    print(f"Prognožu arhīvs: +{len(rindas)} prognozes (kopā {len(jaunas)} rindas, {jaunas['game_id'].nunique()} spēles).")
    try:
        n, kopa = picks.atjaunot_arhivu(picks.atlasit(pick_kand), pick_kand, ielade, tagad=tagad)
        print(f"Picks: {len(pick_kand)} izvēles novērtētas, +{n} jauni picks (vēsturē kopā {kopa}).")
        _telegram_rinda(apskati)
    except Exception as e_:                               # noqa: BLE001
        print(f"Picks netika saglabāti: {e_}")
    return 0


if __name__ == "__main__":
    sys.exit(main(pec_vartsargiem="--pec-vartsargiem" in sys.argv))
