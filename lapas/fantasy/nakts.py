# NHL stats – lapas/fantasy/nakts.py: Overview "Last night" – kā pagājušajā naktī gāja katrai tavai līgai (kopš v1.1.172).
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi. Visi nosaukumi – fan_nakts… / FAN_NAKTS…
#
# KĀ TAS STRĀDĀ
#   1. KAD RĀDA (fan_nakts_diena): jaunākā spēļu diena, kad mūsu datos ir VISI tās rezultāti (NHL tablo, kalendārs, vārtsargu uzvaras). Pazūd, kad sākas
#      nākamā spēle, vai 24 stundas pēc parādīšanās – kas notiek pirmais. Tāpēc dienās bez spēlēm vecais rezultāts nepaliek.
#   2. KURŠ SPĒLĒJA TAVĀ SASTĀVĀ: platformas sastāvs tajā dienā (pieslegeji.py, "dienas_sastavi") – kurš bija sastāvā un kurš uz soliņa. To nolasa vienreiz un
#      patur atmiņā (visiem lietotājiem). Ar roku ievadītam sastāvam soliņš nav zināms – rāda visus spēlētājus, bez pretinieka.
#   3. PUNKTI: mūsu spēļu statistika × līgas punktu sistēma (pārbaudīts 23.12.2026: 25 spēlētāji un abu komandu kopsummas sakrīt ar ESPN).
#   4. "LEFT ON YOUR BENCH": tie soliņa spēlētāji, kuriem sastāvā bija brīva vieta (vieta, kurā tajā naktī neviens nespēlēja) – tātad punkti, ko varēja dabūt.
# Kur redzams: rinda līgas kartītes apakšā (fan_nakts_josla) un saraksts logā (fantasy?ln=<līgas numurs>; fan_nakts_no_adreses).

FAN_NAKTS_ILG = pd.Timedelta(hours=24)                            # cik ilgi pēc parādīšanās rāda, ja nākamā spēle nesākas ātrāk
FAN_NAKTS_LG_KOL = 8                                              # kategoriju līga: cik kategoriju kolonnu ietilpst sarakstā


# ---------------------------------------------------------------- kura nakts un vai dati ir pilni
@st.cache_resource(show_spinner=False)
def _fan_nakts_atmina():
    """Kopīga visām sesijām: ("redz", diena) – kad pirmoreiz redzēja pilnus datus; ("tablo", diena) – (kad lasīts, NHL tablo);
    (platforma, līga, diena) – {"t", "kom": {komandas id: sastāvs}}."""
    return {}


def _fan_nakts_laiks(d):
    """(kad dati pēdējoreiz atjaunoti, kad dienas d rezultāti kļuva pilni) UTC. Otrais: atjaunošana, kurā pievienotas jaunas spēles; ja pēc tam bijusi vēl
    kāda atjaunošana bez jaunām spēlēm – rīta atjaunošana (08:40 Rīgā)."""
    rits = pd.Timestamp(d + datetime.timedelta(days=1)).tz_localize(da.LV_TZ).tz_convert("UTC") + pd.Timedelta(hours=8, minutes=45)
    try:
        j = json.loads((da.DATU_MAPE / "pedeja_atjaunosana.json").read_text(encoding="utf-8"))
        utc = pd.Timestamp(j["utc"])
        return utc, (utc if int(j.get("jaunas_speles") or 0) > 0 else min(utc, rits))
    except Exception:
        return None, rits


def _fan_nakts_tablo(d):
    """NHL tablo par dienu d: {komanda: {"st": …}} (tiesraide.py) vai {} – nav pieejams. Kad visas spēles beigušās, vairs nepārlasa."""
    x = _fan_live_atmina().get(("nhl", d.isoformat())) or {}
    if x.get("sp") and all(s["st"] in ("post", "x") for s in x["sp"].values()):
        return x["sp"]
    atm, k = _fan_nakts_atmina(), ("tablo", d)
    t, tb = atm.get(k) or (0.0, {})
    if time.time() - t > (86400 if tb and all(s["st"] in ("post", "x") for s in tb.values()) else 300):
        atm[k] = (time.time(), tb)                                # citas lapas šajā brīdī to pašu vēlreiz neprasa
        tb = _fan_nhl_tablo_lasit(d) or {}
        atm[k] = (time.time(), tb)
    return tb


def _fan_nakts_pilna(d, sp, utc):
    """Vai mūsu datos ir visas dienas d spēles (sp – šīs dienas rindas no speles.csv) ar pabeigtu vārtsargu statistiku."""
    ids = set(pd.to_numeric(sp["game_id"], errors="coerce").dropna().astype(int))
    kal, ir_kal = _fan_kal_rs(), False
    if kal is not None and not kal.empty:                         # kalendārā diena vēl ir (līdz nākamajai kalendāra ielādei) – kādas spēles tajā trūkst?
        k_ = kal[pd.to_datetime(kal["datums"], errors="coerce").dt.date == d]
        ir_kal = not k_.empty
        if set(pd.to_numeric(k_["game_id"], errors="coerce").dropna().astype(int)) - ids:
            return False
    rits = utc is not None and utc.tz_convert(da.LV_TZ).tz_localize(None) >= pd.Timestamp(d + datetime.timedelta(days=1)) + pd.Timedelta(hours=8)
    if not rits:                                                  # nakts atjaunošana: spēlei, ko NHL vēl nav pabeigusi, nav uzvarētāja vārtsarga
        vg = da.ielasit_tabulu("vartsargi")
        w_ = set() if vg is None or vg.empty else set(pd.to_numeric(vg.loc[(vg["datums"].astype(str).str[:10] == d.isoformat())
                                                                           & (vg["decision"].astype(str) == "W"), "game_id"], errors="coerce").dropna().astype(int))
        if ids - w_:
            return False
    tb = _fan_nakts_tablo(d)
    if tb:
        return not any(s["st"] in ("pre", "in") for s in tb.values()) and \
            {k for k, s in tb.items() if s["st"] == "post"} <= set(sp["home_team"].astype(str)) | set(sp["away_team"].astype(str))
    return ir_kal or rits


def _fan_nakts_diena():
    raw = RAW_VISS if "RAW_VISS" in globals() else RAW
    if raw is None or raw.empty or "datums" not in raw:
        return None
    r = raw[raw["tips"] == da.TIPS_RS] if "tips" in raw.columns else raw
    dt = pd.to_datetime(r["datums"], errors="coerce").dt.date
    d = max((x for x in dt.dropna().unique()), default=None)
    tg = pd.Timestamp.now(tz="UTC")
    if d is None or (tg.tz_convert(FAN_ET).date() - d).days > 2:
        return None
    utc, par = _fan_nakts_laiks(d)
    atm = _fan_nakts_atmina()
    lidz = min(par, atm.get(("redz", d), par)) + FAN_NAKTS_ILG
    kal = _fan_kal_rs()
    if kal is not None and not kal.empty:
        sk = pd.to_datetime(kal.loc[pd.to_datetime(kal["datums"], errors="coerce").dt.date > d, "sakuma_laiks_utc"], utc=True, errors="coerce").dropna()
        lidz = min(lidz, sk.min()) if len(sk) else lidz
    if tg >= lidz or not _fan_nakts_pilna(d, r[dt == d], utc):
        return None
    if ("redz", d) not in atm:
        for k in [k for k in list(atm) if k[-1] < d]:             # vecās naktis no atmiņas
            atm.pop(k, None)
        atm[("redz", d)] = tg
    return d, lidz


def fan_nakts_diena():
    """(spēļu diena, līdz kuram brīdim rādīt) vai None – nav ko rādīt (dati vēl nav pilni, nākamā spēle jau sākusies vai pagājušas 24 h)."""
    def _rekins():
        try:
            return _fan_nakts_diena()
        except Exception:
            _fan_nakts_zurnals("diena")
            return None
    return _fan_vienreiz(("nakts_d", VERSIJA), _rekins)


def _fan_nakts_zurnals(kur):
    import sys
    import traceback
    print(f"Last night ({kur})\n{traceback.format_exc()}", file=sys.stderr, flush=True)


# ---------------------------------------------------------------- nakts statistika un sastāvi
@st.cache_data(show_spinner=False, max_entries=4)
def _fan_nakts_dati(versijas, d):
    """({NHL id: šīs nakts rādītāji}, {komanda: (pretinieks, mājās?, rezultāts "3–4 OT")}). versijas – failu versijas (atmiņas atslēga)."""
    ds, out, kom = d.isoformat(), {}, {}
    t = _fan_spelu_dati(versijas[:3])
    for r in (t[(t["d"] == ds) & (t["atoi"] > 0)].to_dict("records") if not t.empty else []):
        out[int(r["player_id"])] = {"vg": False, "kom": r["team"], **{k: float(r[k]) for k in ("g", "a", "pts", "pm", "pim", "ppp", "shp", "sog", "hit", "blk", "gwg", "fow", "atoi")}}
    vg = da.ielasit_tabulu("vartsargi")
    vg = None if vg is None or vg.empty else vg[vg["datums"].astype(str).str[:10] == ds]
    if vg is not None and not vg.empty:
        t = _fan_vartsargu_tabula(vg)
        for r in t[t["sp"]].itertuples():
            out[int(r.playerId)] = {"vg": True, "kom": str(r.team), "w": float(r.w_), "l": float(str(r.decision) == "L"), "otl": float(r.o_), "so": float(r.so_),
                                    "sv": float(r.sv_), "sa": float(r.sa_), "ga": float(r.ga_), "min": float(r.tm_), "gs": float(r.st_)}
    raw = RAW_VISS if "RAW_VISS" in globals() else RAW
    for r in raw[pd.to_datetime(raw["datums"], errors="coerce").dt.date == d].itertuples():
        h_, v_, b_ = int(r.home_total), int(r.away_total), str(getattr(r, "spele_beidzas", "") or "")
        b_ = f" {b_}" if b_ in ("OT", "SO") else ""
        kom[str(r.home_team)], kom[str(r.away_team)] = (str(r.away_team), True, f"{h_}–{v_}{b_}"), (str(r.home_team), False, f"{v_}–{h_}{b_}")
    return out, kom


def _fan_nakts_lasit(k):
    """Nolasa platformas sastāvus dienā d (var darboties atsevišķā pavedienā). k = (platforma, līga, diena, funkcija). Kļūda → mēģina arvien retāk."""
    atm, a_ = _fan_nakts_atmina(), k[:3]
    x = atm.get(a_) or {"kl": 0}
    try:
        kom = k[3]() or {}
    except Exception:
        kom = {}
    atm[a_] = {"t": time.time(), "kom": kom, "kl": 0 if kom else x["kl"] + 1}


def _fan_nakts_vajag(ie, d):
    """Kas jānolasa līgai ie: atslēga _fan_nakts_lasit vai None (jau ir, tikko neizdevās vai platforma to nedod)."""
    f, lid = (FAN_PIESLEGEJI.get(ie.get("avots")) or {}).get("dienas_sastavi"), str((ie.get("liga") or {}).get("id") or "")
    if not f or not lid:
        return None
    x = _fan_nakts_atmina().get((ie["avots"], lid, d))
    if x and (x["kom"] or time.time() - x["t"] < 60 * 2 ** min(5, x["kl"])):
        return None
    return (ie["avots"], lid, d, f(lid, d))


def fan_nakts_ielade(ligas):
    """Visu līgu vakardienas sastāvi vienlaikus (katru līgu serveris prasa vienreiz dienā)."""
    nd = fan_nakts_diena()
    vaj = {k[:3]: k for k in (_fan_nakts_vajag(sn, nd[0]) for sn in ligas) if k} if nd else {}
    if len(vaj) == 1:
        _fan_nakts_lasit(*vaj.values())
    elif vaj:
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=min(6, len(vaj))) as ex:
            list(ex.map(_fan_nakts_lasit, vaj.values()))


# ---------------------------------------------------------------- vienas līgas nakts
def _fan_nakts_vertiba(s, kats, p, gp):
    """Spēlētāja nakts punkti ar līgas punktu sistēmu. Kategoriju līgā punktu nav – tur tas ir tikai secībai (kurš nospēlēja vislabāk): ESPN standarta
    punkti par to, ko līga skaita, un nedaudz par +/- un soda minūtēm. (Value šeit neder: vienā spēlē tas reto PPP vērtē augstāk par otriem vārtiem.)"""
    if kats:
        der = set(kats) | ({"g", "a"} if "pts" in kats else set())
        p, gp = {k: v for k, v in {**FAN_PUNKTI_NOKL, "gwg": 0.5, "pm": 0.3, "pim": 0.1, "fow": 0.05}.items() if k in der}, FAN_GPUNKTI_NOKL
    if s["vg"]:
        return gp["w"] * s["w"] + gp["ga"] * s["ga"] + gp["sv"] * s["sv"] + gp["so"] * s["so"] + gp["otl"] * s["otl"] + gp.get("gs", 0) * s["gs"]
    return sum(v * s[k] for k, v in p.items() if v)


def _fan_nakts_summa(rindas, kats):
    """Komandas nakts kategorijas: {kat: vērtība} (GAA, SV% un ATOI – tikai, ja kāds spēlēja) un izejas skaitļi (kā pieslegeji.py "jel")."""
    lauk, vart = [r["s"] for r in rindas if not r["s"]["vg"]], [r["s"] for r in rindas if r["s"]["vg"]]
    z = {k: sum(s[k] for s in vart) for k in ("w", "so", "sv", "sa", "ga", "min", "gs")}
    o = {k: z[k] for k in ("w", "so", "sv")}
    o.update({k: sum(s[k] for s in lauk) for k in ("g", "a", "pts", "pm", "pim", "ppp", "shp", "sog", "hit", "blk", "gwg", "fow")})
    z["toi"], z["gp"] = sum(s["atoi"] for s in lauk), len(lauk)
    _fan_nakts_likmes(o, z)
    return {k: o[k] for k in kats if k in o}, z


def _fan_nakts_likmes(o, z):
    """Vidējās kategorijas no izejas skaitļiem z."""
    if z["min"] > 0.5:
        o["gaa"] = z["ga"] * 60 / z["min"]
        if z["sa"] > 0:
            o["svp"] = (z["sa"] - z["ga"]) / z["sa"]
    if z["gp"] > 0:
        o["atoi"] = z["toi"] / z["gp"]


def _fan_nakts_pirms(m, za, zb, a, b, mn):
    """Kategoriju mača rezultāts pirms šīs nakts ("3-3-4"): platformas skaitļi mīnus nakts. None – nevar droši saskaitīt (tad rāda tikai pašreizējo)."""
    if not m.get("wlt") or not m.get("jel") or not m.get("pret_jel"):
        return None
    gs2 = m.get("pret_gs")
    if fan_kat_wlt(m["kat"], m["pret_kat"], (m.get("gs"), gs2), mn) != tuple(m["wlt"]):      # mūsu skaitīšana nesakrīt ar platformas – neriskē
        return None
    out = []
    for kat, jel, z, nk in ((m["kat"], m["jel"], za, a), (m["pret_kat"], m["pret_jel"], zb, b)):
        o = {k: round(v - nk.get(k, 0.0), 4) for k, v in kat.items() if k not in ("gaa", "svp", "atoi")}
        if any(v < -0.01 for k, v in o.items() if k != "pm"):
            return None
        y = {k: float(jel.get(k) or 0) - z[k] for k in ("sa", "ga", "min", "toi", "gp")}
        o2 = {}
        _fan_nakts_likmes(o2, {k: v if v > 0.3 else 0.0 for k, v in y.items()})
        out.append({**o, **{k: v for k, v in o2.items() if k in kat}})
    return fan_kat_wlt(out[0], out[1], ((m.get("gs") or 0) - za["gs"], (gs2 or 0) - zb["gs"]), mn)


def _fan_nakts(d):
    """Aktīvās (vai fan_ar_ligu) līgas nakts: skat. atslēgas zemāk; None – sastāva nav vai platforma vakardienas sastāvu neiedeva."""
    ie = fan_iest()
    plat, kid = fan_ir_platforma(ie.get("avots")), (ie.get("liga") or {}).get("komanda")
    dati, kom = _fan_nakts_dati(tuple(_faila_v(n) for n in ("speletaji", "varti", "iemetieni", "vartsargi", "speles")), d)
    kats, p, gp = fan_kategorijas(), fan_punkti(), fan_gpunkti()
    nos = _fan_mekl_dati(VERSIJA)[1]

    def _rinda(pid, vards="", slots="", elig=()):
        s, n_ = dati.get(pid), nos.get(pid) or (vards, "", "")
        return {"pid": pid, "v": n_[0] or vards, "kom": s["kom"] if s else n_[1], "s": s, "slots": slots, "elig": set(elig), "p": _fan_nakts_vertiba(s, kats, p, gp) if s else 0.0}
    seciba = lambda R: sorted((r for r in R if r["s"]), key=lambda r: -r["p"])                    # noqa: E731
    o = {"d": d, "kats": kats, "rok": not plat, "sol": [], "varet": set(), "pret": [], "pret_nos": "", "pts": None, "kk": [], "wl": None, "pirms": "", "pec": "", "gala": False,
         "nezin": 0, "nav": [], "nesp": [], "pilns": False}
    if not plat:                                              # ar roku ievadīts sastāvs: soliņš un pretinieks nav zināmi
        R = [_rinda(int(x)) for x in ie.get("manual") or []]
        o["mani"] = seciba(R)
        o["nav"] = [r for r in R if not r["s"] and r["v"] and r["kom"] not in kom]
        o["pts"] = (sum(r["p"] for r in o["mani"]), None)
        o["sum"] = _fan_nakts_summa(o["mani"], kats)[0] if kats else {}
        return o if R else None
    liga = fan_liga()
    k_ = _fan_nakts_vajag(ie, d)
    if k_:
        _fan_nakts_lasit(k_)
    sast = (_fan_nakts_atmina().get((ie["avots"], str(ie["liga"]["id"]), d)) or {}).get("kom") or {}
    if not liga or not sast.get(kid):
        return None
    m_id = fan_uz_nhl(liga.get("platforma"))

    def _komanda(i):
        R = [_rinda(m_id.get(x["ext_id"]) or 0, x["vards"], x["slots"], x["elig"]) for x in sast.get(i) or []]
        return [r for r in R if r["slots"] not in ("BE", "IR")], [r for r in R if r["slots"] in ("BE", "IR")]
    sakums, sols = _komanda(kid)
    o["mani"], o["sol"] = seciba(sakums), seciba(sols)
    o["nav"], o["nesp"] = [r for r in sakums if not r["s"] and r["pid"] and r["kom"] not in kom], [r for r in sakums if not r["s"] and r["kom"] in kom]
    # soliņš: kuram sastāvā bija brīva vieta (vieta, kurā neviens nespēlēja)
    vietas = {k: int((liga.get("vietas") or {}).get(k, 0)) for k in set(FAN_VIETAS_NOKL) | set(liga.get("vietas") or {})} if liga.get("vietas") else dict(FAN_VIETAS_NOKL)
    lab = lambda r: r["slots"] == "BE" and r["p"] > 0             # noqa: E731
    ielikti = _fan_sadale([r for r in o["mani"] if not r["s"]["vg"]] + [r for r in o["sol"] if lab(r) and not r["s"]["vg"]], {k: int(vietas.get(k, 0)) for k in FAN_SLOTU_SECIBA})
    o["varet"] = {r["pid"] for r in o["sol"] if r["pid"] in ielikti} | \
        {r["pid"] for r in [r for r in o["sol"] if lab(r) and r["s"]["vg"]][:max(0, int(vietas.get("G", 0)) - sum(1 for r in o["mani"] if r["s"]["vg"]))]}
    o["pilns"] = bool([r for r in o["sol"] if lab(r)]) and not o["varet"]
    # pretinieks un mačs, kurā šī diena bija (pirmdienas rītā – iepriekšējās nedēļas mačs)
    ds = d.isoformat()
    per = next((k for k, (a, b) in (liga.get("periodi") or {}).items() if a <= ds <= b), liga.get("macu_per"))
    maci = (liga.get("maci") or {}).get(per) or {}
    m = maci.get(kid) or {}
    o["gala"], o["nezin"] = bool(m) and per != liga.get("macu_per"), int((liga.get("nezin_k") if kats else liga.get("nezin")) or 0)
    a_kat, a_z = _fan_nakts_summa(o["mani"], kats or ())
    o["sum"] = a_kat
    pts_a = sum(r["p"] for r in o["mani"])
    o["pts"] = (pts_a, None)
    if m and sast.get(m["pret"]):
        o["pret"] = seciba(_komanda(m["pret"])[0])
        o["pret_nos"] = next((t["nos"] for t in liga["komandas"] if t["id"] == m["pret"]), "Opponent")
        pirma = ds == ((liga.get("periodi") or {}).get(per) or ("",))[0]                      # mača pirmā diena – "pirms" nav
        nr = (FAN_PIESLEGEJI[ie["avots"]].get("dienas_nr") or (lambda _d: None))(d)            # vai platformas rezultātā šī nakts jau ir pieskaitīta
        if nr and liga.get("sp") and not (liga["sp"] > nr or (liga["sp"] == nr and m.get("dzivs"))):
            m = {**m, "wlt": None, "pts": 0.0, "pret_pts": 0.0}
        if kats:
            b_kat, b_z = _fan_nakts_summa(o["pret"], kats)
            for k in kats:
                x, y = a_kat.get(k), b_kat.get(k)
                rz = None if x is None or y is None else (0 if abs(x - y) < 1e-9 else 1 if (x < y if k == "gaa" else x > y) else -1)
                o["kk"].append((k, x, y, rz))
            o["wl"] = (sum(1 for x in o["kk"] if x[3] == 1), sum(1 for x in o["kk"] if x[3] == -1))
            if m.get("wlt"):
                o["pec"] = "-".join(map(str, m["wlt"]))
                w_ = None if pirma else _fan_nakts_pirms({**m, "pret_gs": (maci.get(m["pret"]) or {}).get("gs")}, a_z, b_z, a_kat, b_kat, int(liga.get("gs_min") or 0))
                o["pirms"] = "-".join(map(str, w_)) if w_ else ""
        else:
            pts_b = sum(r["p"] for r in o["pret"])
            o["pts"] = (pts_a, pts_b)
            x, y = m["pts"] - pts_a, m["pret_pts"] - pts_b
            if m["pts"] or m["pret_pts"]:
                o["pec"] = f'{fan_nakts_sk(m["pts"])} – {fan_nakts_sk(m["pret_pts"])}'
                if not pirma and not o["nezin"] and (abs(x) >= 0.05 or abs(y) >= 0.05):
                    o["pirms"] = f"{fan_nakts_sk(x)} – {fan_nakts_sk(y)}"
    return o


def fan_nakts():
    """Aktīvās (vai fan_ar_ligu) līgas nakts kopsavilkums vai None."""
    nd = fan_nakts_diena()
    if nd is None:
        return None
    return _fan_vienreiz(("nakts", _fan_uzd_liga(fan_iest()), VERSIJA), lambda: _fan_nakts(nd[0]))


# ---------------------------------------------------------------- teksti
FAN_NAKTS_ST = (("g", "G"), ("a", "A"), ("ppp", "PPP"), ("shp", "SHP"), ("gwg", "GWG"), ("sog", "SOG"), ("hit", "HIT"), ("blk", "BLK"), ("fow", "FOW"), ("pim", "PIM"), ("pm", "+/-"))


def fan_nakts_sk(x):
    """Punkti ar vienu ciparu aiz komata un īsto mīnusa zīmi."""
    return f"{round(float(x), 1) + 0.0:.1f}".replace("-", "−")


def _fan_nakts_kat_f(k, x):
    """Kategorijas vērtība: 21:50, 2.01, .920, +4, 32."""
    if x is None:
        return "–"
    if k == "atoi":
        s = int(x * 60 + 1e-6)                                    # kā ESPN – pilnas sekundes, bez noapaļošanas uz augšu
        return f"{s // 60}:{s % 60:02d}"
    if k in ("gaa", "svp"):
        return f"{x:.2f}" if k == "gaa" else f"{x:.3f}".lstrip("0")
    return (f"{x:+.0f}" if k == "pm" and x else f"{x:.0f}").replace("-", "−")


def _fan_nakts_tx(s, kats, p, n=3):
    """Spēlētāja nakts vārdos: "1 G · 1 A · 4 SOG" (tikai tas, ko līga skaita; punktu līgā – kas deva visvairāk) vai "W · 2 GA · 23 SV"."""
    if s["vg"]:
        return " · ".join((["SO" if s["so"] else "W" if s["w"] else "OTL" if s["otl"] else "L" if s["l"] else "relief"] + ([] if s["so"] else [f'{s["ga"]:.0f} GA']) + [f'{s["sv"]:.0f} SV'])[:n])
    der = set(kats) | ({"g", "a"} if "pts" in kats else set()) if kats else {k for k, v_ in p.items() if v_}
    L = [k for k, _t in FAN_NAKTS_ST if k in der and s[k]]
    if not kats:
        L = sorted(sorted(L, key=lambda k: -abs(p[k] * s[k]))[:n], key=[k for k, _t in FAN_NAKTS_ST].index)
    return " · ".join(f'{_fan_nakts_kat_f(k, s[k])} {dict(FAN_NAKTS_ST)[k]}' for k in L[:n]) or "no stats"


def _fan_nakts_isi(rindas):
    """{NHL id: uzvārds}; ja tāds uzvārds ir vairākiem – ar iniciāli ("Q. Hughes")."""
    uzv = lambda v: str(v).split(" ", 1)[-1]                      # noqa: E731
    sk = {}
    for r in {r["pid"]: r for r in rindas}.values():
        sk[uzv(r["v"])] = sk.get(uzv(r["v"]), 0) + 1
    return {r["pid"]: uzv(r["v"]) if sk[uzv(r["v"])] == 1 else f'{str(r["v"])[:1]}. {uzv(r["v"])}' for r in rindas}


def _fan_nakts_uz_solina(o):
    """Cik palika uz soliņa tiem, kuriem bija brīva vieta: "10.7 pts", "2 G · 3 A" vai ""."""
    R = [r for r in o["sol"] if r["pid"] in o["varet"]]
    if not R:
        return ""
    if not o["kats"]:
        return f'{fan_nakts_sk(sum(r["p"] for r in R))} pts'
    a = _fan_nakts_summa(R, list(FAN_KAT))[0]
    der = set(o["kats"]) | ({"g", "a"} if "pts" in o["kats"] else set())
    L = [f'{a[k]:.0f} {t}' for k, t in FAN_NAKTS_ST if k in der and k not in ("pm", "pim") and a.get(k)] + [f'{a[k]:.0f} {FAN_KAT[k]}' for k in ("w", "so", "sv") if k in der and a.get(k)]
    return " · ".join(L[:2])


def _fan_nakts_rez(o):
    """Nakts rezultāts: (HTML, sīkais teksts blakus). Zaļš – šonakt labāk nekā pretiniekam, sarkans – sliktāk."""
    kr = lambda a, b: "ln-z" if a > b + 1e-9 else "ln-s" if a < b - 1e-9 else ""      # noqa: E731
    if o["kats"]:
        if o["wl"]:
            a, b = o["wl"]
            return f'<b class="{kr(a, b)}">{a}</b> – {b}', "categories"
        L = [f'{o["sum"][k]:.0f} {FAN_KAT[k]}' for k in ("g", "a", "pts", "sog", "w") if o["sum"].get(k) is not None and k in o["kats"]]
        return f'<b>{" · ".join(L[:2]) or "–"}</b>', ""
    a, b = o["pts"]
    a_, b_ = round(a, 1), None if b is None else round(b, 1)
    return (f'<b class="{kr(a_, b_)}">{fan_nakts_sk(a_)}</b> – {fan_nakts_sk(b_)}', "") if b is not None else (f"<b>{fan_nakts_sk(a_)}</b>", "points")


def _fan_nakts_foto(r):
    pid, kom = r["pid"], r["kom"]
    sez = int(str(SEZONA)[:4]) if SEZONA else datetime.date.today().year
    return (f'<i class="ln-av" style="--t:{(FAN_KOM_KR.get(kom) or ("#334155",))[0]};background-image:url(\'https://assets.nhle.com/mugs/nhl/{sez}{sez + 1}/{_html.escape(str(kom))}/{int(pid)}.png\')"></i>')


# ---------------------------------------------------------------- izskats
FAN_NAKTS_CSS = """<style>
.ln-av { flex: none; display: inline-block; width: 30px; height: 30px; border-radius: 50%; background: var(--t, #334155) center / cover no-repeat; box-shadow: inset 0 0 0 1.5px rgba(255,255,255,.18); }
.ln-l { display: block; font: 700 10.5px/1 Inter, sans-serif; letter-spacing: .12em; text-transform: uppercase; color: var(--d-d); white-space: nowrap; }
.ln-z { color: var(--d-zals) !important; } .ln-s { color: var(--d-sark) !important; } .ln-d { color: var(--d-dzelt) !important; } html.gaiss .ln-d { color: var(--d-dzelt-t) !important; }
/* rinda līgas kartītes apakšā (izkārtojums – pēc kartītes platuma: 1–2 līgas, 3–4 vai telefons, 5–6 vai šauras telefona kartītes) */
.fn-gb:has(> .ln-a) { display: flex !important; flex-direction: column; } .fn-gb:has(> .ln-a) > .ft { margin-bottom: 13px; } .fn-gb:has(> .ln-a) > .w { align-self: flex-start; }
.ln-a { display: block; container: lna / inline-size; margin: auto -14px -13px; border-top: 1px solid color-mix(in srgb, var(--k) 24%, rgba(255,255,255,.06)); background: rgba(2,4,46,.36); border-radius: 0 0 16px 16px; cursor: pointer; transition: background .12s; -webkit-tap-highlight-color: transparent; }
.ln-a.tk { cursor: inherit; } html.gaiss .ln-a { background: rgba(255,255,255,.42); border-top-color: color-mix(in srgb, var(--k) 40%, rgba(11,31,74,.08)); } @media (hover: hover) { .ln-a:not(.tk):hover { background: rgba(2,4,46,.12); } html.gaiss .ln-a:not(.tk):hover { background: rgba(255,255,255,.75); } .ln-a:not(.tk):hover .ln-b i { color: var(--d-t); transform: translateX(2px); } }
.ln-a:focus-visible { outline: 2px solid var(--d-c); outline-offset: -3px; }
.ln-i { display: grid; grid-template-columns: auto minmax(0, 1fr) auto; align-items: center; gap: 8px 26px; min-height: 63px; box-sizing: border-box; padding: 11px 14px 13px; }
.ln-r { display: block; margin-top: 7px; font: 800 17px/1 Inter, sans-serif; letter-spacing: -.01em; white-space: nowrap; color: var(--d-m); } .ln-r b { color: var(--d-t); font-weight: 800; } .fn-gb .ln-r small { display: inline; font: 500 11px/1 Inter, sans-serif; letter-spacing: 0; color: var(--d-d); } .ln-n { display: block; margin-top: 7px; font: 500 13px/1.2 Inter, sans-serif; color: var(--d-m); }
.ln-ps { display: flex; gap: 6px 20px; min-width: 0; overflow: hidden; } .ln-p { display: flex; align-items: center; gap: 8px; min-width: 0; } .ln-p > span { min-width: 0; } .ln-p b { display: block; font: 700 12.5px/1.3 Inter, sans-serif; color: var(--d-t); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; } .ln-p em { display: block; font: 600 11.5px/1.3 Inter, sans-serif; font-style: normal; color: var(--d-m); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.ln-b { display: flex; align-items: center; gap: 12px; font: 600 11.5px/1.35 Inter, sans-serif; color: var(--d-m); text-align: right; white-space: nowrap; } .ln-b b { font: 700 12.5px/1.3 Inter, sans-serif; } .ln-b i { font: 700 17px/1 Inter, sans-serif; font-style: normal; color: var(--d-m); transition: transform .12s; }
@container lna (max-width: 559px) { .ln-i { grid-template-columns: minmax(0, 1fr) auto; gap: 11px 10px; } .ln-ps { grid-column: 1 / 3; grid-row: 2; display: grid; grid-template-columns: repeat(3, minmax(0, auto)); justify-content: space-between; gap: 6px; } }
@container lna (max-width: 379px) { .ln-p { gap: 6px; } .ln-p .ln-av { width: 25px; height: 25px; } .ln-p b { font-size: 11px; } .ln-p em { font-size: 10.5px; } }
@container lna (max-width: 284px) { .ln-ps { display: none; } }
@container lna (max-width: 239px) { .ln-b > span { display: none; } .ln-i { min-height: 0; padding: 9px 14px 11px; } .ln-r { font-size: 15.5px; margin-top: 6px; } .ln-l { font-size: 9.5px; letter-spacing: .1em; } }
@container lna (max-width: 179px) { .ln-r small { display: none !important; } .ln-r { font-size: 14.5px; } .ln-b i { display: none; } }
.fn-gr.compact .ln-ps, .fn-gr.mini .ln-ps, .fn-gr.mini .ln-b > span { display: none; } .fn-gr.mini .ln-i { min-height: 0; } .fn-gr.mini .ln-a { margin: auto -11px -10px; } .fn-gr.mini .ln-i { padding-left: 11px; padding-right: 11px; } .fn-gr.mini .fn-gb:has(> .ln-a) > .ft { margin-bottom: 10px; }
/* saraksts logā */
[data-testid="stDialog"]:has(.ln-g) > div { max-width: min(940px, 100% - 32px) !important; } [data-testid="stDialog"]:has(.ln-g) button[aria-label="Close"] { z-index: 5 !important; }
.ln-g { margin-top: -20px; color: var(--d-t); font-family: Inter, sans-serif; } .ln-g small i { font-style: normal; } .ln-u { font: 700 11px/1 Inter, sans-serif; letter-spacing: .14em; text-transform: uppercase; color: var(--d-c); } .ln-kr { flex: none; width: 4px; height: 26px; border-radius: 3px; background: linear-gradient(180deg, var(--k), var(--k2, var(--k))); }
.ln-h { display: flex; align-items: center; gap: 10px; margin-top: 10px; font: 800 19px/1.2 Inter, sans-serif; } .ln-gr { display: flex; align-items: flex-end; justify-content: space-between; gap: 20px; margin-top: 16px; padding-bottom: 16px; border-bottom: 1px solid var(--d-b); }
.ln-g .ln-r { margin: 0; font-size: 38px; letter-spacing: -.03em; } .ln-g .ln-r small { display: block; margin-top: 10px; font: 500 12.5px/1.25 Inter, sans-serif; letter-spacing: 0; color: var(--d-d); white-space: normal; } .ln-mu { text-align: right; font: 500 12.5px/1.2 Inter, sans-serif; color: var(--d-d); white-space: nowrap; } .ln-mu b { display: block; margin-bottom: 8px; font: 700 16px/1 Inter, sans-serif; color: var(--d-m); } .ln-mu u { text-decoration: none; color: var(--d-t); }
.ln-2 { display: grid; grid-template-columns: 1.32fr 1fr; gap: 26px; margin-top: 18px; } .ln-2 > div { min-width: 0; } .ln-t { display: flex; justify-content: space-between; align-items: baseline; margin: 0 0 6px; font: 700 13px/1.2 Inter, sans-serif; color: var(--d-t); } .ln-t span { font-weight: 800; font-size: 15px; } .ln-t.ot { margin-top: 20px; }
.ln-rw { display: grid; grid-template-columns: 30px minmax(0, 1fr) auto 42px; align-items: center; gap: 10px; min-height: 45px; border-top: 1px solid var(--d-b2); } .ln-rw.tris { grid-template-columns: 30px minmax(0, 1fr) auto; } .ln-g :is(.ln-rw, .ln-kt) > span:nth-child(2) { min-width: 0; text-align: left; } .ln-g :is(.ln-rw, .ln-kt) b { display: block; font: 600 13px/1.25 Inter, sans-serif; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; } .ln-g :is(.ln-rw, .ln-kt) small { display: block; font: 500 11px/1.3 Inter, sans-serif; color: var(--d-d); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.ln-rw em { font: 500 12px/1.2 Inter, sans-serif; font-style: normal; color: var(--d-m); white-space: nowrap; } .ln-rw strong { text-align: right; font: 800 14.5px/1 Inter, sans-serif; font-variant-numeric: tabular-nums; color: var(--d-t); } .ln-rw.sol .ln-av { filter: grayscale(1); opacity: .65; } .ln-rw.sol strong { color: var(--d-d); } .ln-rw.sol.v strong { color: var(--d-dzelt); } html.gaiss .ln-rw.sol.v strong { color: var(--d-dzelt-t); }
.ln-pz { margin: 12px 0 0; padding: 10px 12px; border-radius: 12px; background: color-mix(in srgb, var(--d-dzelt) 11%, transparent); font: 500 12.5px/1.45 Inter, sans-serif; color: var(--d-t); } .ln-ng { margin-top: 14px; font: 500 12px/1.5 Inter, sans-serif; color: var(--d-d); } .ln-ng b { color: var(--d-m); font-weight: 600; }
.ln-ks { display: grid; grid-template-columns: repeat(auto-fit, minmax(66px, 1fr)); gap: 6px; margin-top: 16px; } .ln-ks span { padding: 8px 2px 7px; border-radius: 10px; text-align: center; background: var(--d-flise); } .ln-ks .z { background: color-mix(in srgb, var(--d-sark) 11%, transparent); } .ln-ks .u { background: color-mix(in srgb, var(--d-zals) 13%, transparent); } .ln-ks small { display: block; font: 600 10px/1 Inter, sans-serif; color: var(--d-d); } .ln-ks b { display: block; margin-top: 6px; font: 800 14px/1 Inter, sans-serif; color: var(--d-m); } .ln-ks .u b { color: var(--d-zals); } .ln-ks .z b { color: var(--d-sark); } .ln-ks em { display: block; margin-top: 4px; font: 500 11px/1 Inter, sans-serif; font-style: normal; color: var(--d-d); }
.ln-kt { display: grid; grid-template-columns: 30px minmax(0, 1fr) repeat(var(--n), minmax(22px, 32px)); align-items: center; gap: 0 4px; min-height: 41px; border-top: 1px solid var(--d-b2); font: 600 12.5px/1 Inter, sans-serif; font-variant-numeric: tabular-nums; } .ln-kt > span { text-align: center; color: var(--d-m); } .ln-kt > span:nth-child(2) { padding-left: 6px; color: var(--d-t); } .ln-kt > span.nl { color: var(--d-x); } .ln-kt > span.st { color: var(--d-t); font-weight: 800; } .ln-kt.gl { min-height: 22px; border: 0; } .ln-kt.gl > span { padding: 0; text-align: center; font: 600 10px/1 Inter, sans-serif; color: var(--d-d); }
@media (max-width: 760px) { [data-testid="stDialog"]:has(.ln-g) > div { max-width: calc(100% - 14px) !important; } [data-testid="stDialog"]:has(.ln-g) [role="dialog"] > div { padding-left: 14px !important; padding-right: 14px !important; } .ln-g .ln-r { font-size: 32px; } .ln-h { font-size: 18px; } .ln-gr { flex-direction: column; align-items: flex-start; gap: 13px; padding-bottom: 14px; } .ln-mu { display: flex; align-items: baseline; gap: 9px; text-align: left; } .ln-mu b { order: 2; margin: 0; font-size: 14.5px; } .ln-2 { grid-template-columns: minmax(0, 1fr); gap: 20px; } .ln-rw em { font-size: 11.5px; } .ln-ks { grid-template-columns: repeat(5, minmax(0, 1fr)); } .ln-kt .ln-v1, .ln-kt small i { display: none; } }
@media (max-width: 480px) { .ln-kt { grid-template-columns: 26px minmax(76px, 1fr) repeat(var(--n), minmax(0, 25px)); gap: 0 3px; } .ln-rw.tris { grid-template-columns: 26px minmax(0, 1fr) auto; gap: 8px; } :is(.ln-kt, .ln-rw.tris) .ln-av { width: 26px; height: 26px; } .ln-kt > span:nth-child(2) { padding-left: 5px; } }
</style>"""


# ---------------------------------------------------------------- rinda līgas kartītē
def fan_nakts_josla(k):
    """Overview līgas kartītes apakša: (HTML, līdz kuram brīdim rādīt) vai ("", None). Sauc līgas kontekstā (fan_ar_ligu); k – līgas numurs."""
    try:
        nd, o = fan_nakts_diena(), fan_nakts()
        if o is None:
            return "", None
        e = _html.escape
        if not o["mani"] and not o["sol"]:
            return '<span class="ln-a tk"><span class="ln-i"><span><span class="ln-l">Last night</span><span class="ln-n">No games for your team</span></span></span></span>', nd[1]
        rz, maz = _fan_nakts_rez(o)
        isi, p = _fan_nakts_isi(o["mani"] + o["sol"] + o["pret"]), fan_punkti()
        L = o["mani"][:3]                                          # trīs labākie; punktu līgā trešā vietā – kurš atņēma punktus
        if not o["kats"] and len(o["mani"]) > 3 and o["mani"][-1]["p"] <= -0.5:
            L = L[:2] + o["mani"][-1:]
        sp = "".join(f'<span class="ln-p">{_fan_nakts_foto(r)}<span><b>{e(isi[r["pid"]])}</b><em{" class=ln-s" if not o["kats"] and r["p"] < 0 else ""}>'
                     f'{_fan_nakts_tx(r["s"], o["kats"], p, 2) if o["kats"] else fan_nakts_sk(r["p"])}</em></span></span>' for r in L)
        so = _fan_nakts_uz_solina(o)
        so_h = f'<span title="They had a game, and your lineup had a free spot for them"><b class="ln-d">{e(so)}</b><br>left on your bench</span>' if so else ("<span>all your<br>players</span>" if o["rok"] else "")
        return (f'<span class="ln-a" role="button" tabindex="0" data-nav="u:fantasy?ln={int(k)}" aria-label="Last night – show every player"><span class="ln-i">'
                f'<span><span class="ln-l">Last night</span><span class="ln-r">{rz}{f" <small>{maz}</small>" if maz else ""}</span></span>'
                f'<span class="ln-ps">{sp}</span><span class="ln-b">{so_h}<i>›</i></span></span></span>'), nd[1]
    except Exception:
        _fan_nakts_zurnals(f"līga {k}")
        return "", None


# ---------------------------------------------------------------- saraksts logā
def _fan_nakts_saraksts(k):
    """Loga saturs: rezultāts, (kategorijas,) tavs sastāvs, soliņš un pretinieka labākie."""
    e, o = _html.escape, fan_nakts()
    L_, _i = fan_ligas()
    sn = L_[k]
    nos = sn.get("lnos") or sn.get("orig_l") or ((fan_liga() or {}).get("nos") if fan_ir_platforma(sn.get("avots")) else "") or fan_ligas_nos(sn)[0]
    if o is None:
        st.markdown(FAN_NAKTS_CSS + f'<i class="fn-dz" hidden></i><div class="ln-g"><div class="ln-u">Last night</div><div class="ln-h">{e(nos)}</div>'
                    '<div class="ln-ng">Nothing to show right now. Last night comes when all results are in and goes away when the next game starts.</div></div>', unsafe_allow_html=True)
        return
    d, kats, p = o["d"], o["kats"], fan_punkti()
    kom = _fan_nakts_dati(tuple(_faila_v(n) for n in ("speletaji", "varti", "iemetieni", "vartsargi", "speles")), d)[1]
    isi = _fan_nakts_isi(o["mani"] + o["sol"] + o["pret"] + o["nav"] + o["nesp"])

    def _vards(r):
        pr = kom.get(r["kom"])
        h = _fan_ov_saites((fan_vartsarga_saite if r["s"]["vg"] else fan_karte_saite)(r["pid"], r["v"], "my-team"), k)
        v1, _s, v2 = str(r["v"]).partition(" ")                    # telefonā kategoriju tabulā – tikai uzvārds (.ln-v1 paslēpts)
        h = h.replace(f'>{e(r["v"])}<', f'><span class="ln-v1">{e(v1)} </span>{e(v2)}<') if v2 else h
        return (f'{_fan_nakts_foto(r)}<span><b>{h}</b><small>{e(r["kom"])}{(" vs " if pr[1] else " @ ") + e(pr[0]) if pr else ""}'
                f'{f"<i> · {e(pr[2])}</i>" if pr else ""}{" · IR" if r["slots"] == "IR" else ""}</small></span>')

    def _rinda(r, kl="", ar_p=True):
        return (f'<div class="ln-rw{" tris" if not ar_p else ""}{" " + kl if kl else ""}">{_vards(r)}<em>{e(_fan_nakts_tx(r["s"], kats, p))}</em>'
                + (f'<strong{" class=ln-s" if r["p"] < 0 else ""}>{fan_nakts_sk(r["p"])}</strong>' if ar_p else "") + "</div>")
    rz, maz = _fan_nakts_rez(o)
    pr_t = f' · you vs {o["pret_nos"]}' if o["pret_nos"] else (" · all your players" if o["rok"] else "")
    h = (f'<i class="fn-dz" hidden></i><div class="ln-g"><div class="ln-u">Last night · {DN_EN[d.weekday()]} {d:%b} {d.day}</div>'
         f'<div class="ln-h" style="--k:{fan_ligas_krasa(sn, k)}"><i class="ln-kr"></i>{e(nos)}</div><div class="ln-gr"><div class="ln-r">{rz}<small>{maz or ("categories" if kats else "points")}{e(pr_t)}</small></div>'
         + (f'<div class="ln-mu"><b>{o["pirms"] + " → " if o["pirms"] else ""}<u>{o["pec"]}</u></b>{"final result of the matchup" if o["gala"] else "this week’s matchup"}</div>' if o["pec"] else "") + "</div>")
    if not ir_funkcija("pro"):
        st.markdown(FAN_NAKTS_CSS + h + "</div>", unsafe_allow_html=True)
        st.markdown(pro_bloks("every player of last night, your bench and their best."), unsafe_allow_html=True)
        return
    if o["kk"]:
        h += '<div class="ln-ks">' + "".join(f'<span class="{ {1: "u", -1: "z"}.get(rz_, "") }" title="{e(FAN_KAT_NOS[a])}"><small>{e(FAN_KAT[a])}</small><b>{_fan_nakts_kat_f(a, x)}</b><em>{_fan_nakts_kat_f(a, y)}</em></span>'
                                             for a, x, y, rz_ in o["kk"]) + "</div>"
    kopa = "" if kats else f'<span class="{"ln-s" if "ln-s" in rz else ""}">{fan_nakts_sk(o["pts"][0])}</span>'
    h += f'<div class="ln-2"><div><div class="ln-t">{"Your players" if o["rok"] else "Your lineup"} {kopa}</div>'
    lauk = [r for r in o["mani"] if not r["s"]["vg"]] if kats else []
    if lauk:                                                      # kategoriju līga – tabula pa kategorijām
        kol = [a for a in FAN_KAT if a in kats and a not in FAN_KAT_VARTS and a != "atoi"][:FAN_NAKTS_LG_KOL]
        h += f'<div class="ln-tb" style="--n:{len(kol)}"><div class="ln-kt gl"><i></i><div></div>' + "".join(f'<span title="{e(FAN_KAT_NOS[a])}">{e(FAN_KAT[a])}</span>' for a in kol) + "</div>"
        for r in lauk:
            h += (f'<div class="ln-kt">{_vards(r)}' + "".join(f'<span class="{"nl" if not r["s"][a] else "st" if a in ("g", "a", "pts", "ppp") else ""}">{_fan_nakts_kat_f(a, r["s"][a])}</span>' for a in kol) + "</div>")
        h += "</div>"
    h += "".join(_rinda(r, ar_p=not kats) for r in o["mani"] if r not in lauk) or ("" if lauk else '<div class="ln-ng">Nobody in your lineup played.</div>')
    nav = "".join(f'{" · " if i and v_ else ""}<b>{t}:</b> {e(", ".join(isi[r["pid"]] for r in v_))}' for i, (t, v_) in enumerate(((("No game", o["nav"]), ("Did not play", o["nesp"])) if o["nav"] else (("Did not play", o["nesp"]),))) if v_)
    h += (f'<div class="ln-ng">{nav}</div>' if nav else "") + "</div><div>"
    if o["sol"]:
        V = [r for r in o["sol"] if r["pid"] in o["varet"]]
        so = _fan_nakts_uz_solina(o)
        h += f'<div class="ln-t">On your bench {f"<span class=ln-d>{e(so)}</span>" if so else ""}</div>' + "".join(_rinda(r, "sol" + (" v" if r["pid"] in o["varet"] else ""), not kats) for r in o["sol"])
        if V:
            vv = [isi[r["pid"]] for r in V]
            visi = len(V) == len(o["sol"]) and len(V) > 1
            kam = {2: "both", 3: "all three", 4: "all four", 5: "all five"}.get(len(V), "all of them") if visi else ", ".join(vv[:-1]) + " and " + vv[-1] if len(vv) > 1 else vv[0]
            h += f'<div class="ln-pz">Your lineup had room for {e(kam)}.</div>'
        elif o["pilns"]:
            h += '<div class="ln-ng">Your lineup was full – nothing was lost.</div>'
    if o["pret"]:
        h += f'<div class="ln-t{" ot" if o["sol"] else ""}">Their best</div>' + "".join(_rinda(r, ar_p=not kats) for r in o["pret"][:3])
    piez = "You entered this team by hand, so we do not know who was on your bench." if o["rok"] else \
        "Your league also counts stats we do not have, so ESPN can show a different number." if o["nezin"] else ""
    st.markdown(FAN_NAKTS_CSS + h + "</div></div>" + (f'<div class="ln-ng">{piez}</div>' if piez else "") + "</div>", unsafe_allow_html=True)


def _fan_nakts_aizvert():
    try:
        adrese_nonemt("ln")
    except Exception:
        pass


@st.dialog(" ", width="large", on_dismiss=_fan_nakts_aizvert)
def _fan_nakts_dialogs(k):
    with _fan_kartes_vide(str(k)):
        _fan_nakts_saraksts(k)


def fan_nakts_no_adreses():
    """Overview: ?ln=<līgas numurs> – atver nakts sarakstu (ja vienlaikus netiek atvērta spēlētāja kartīte: vienā reizē var būt tikai viens logs)."""
    v = str(st.query_params.get("ln") or "")
    if not v or any(str(st.query_params.get(a) or "").isdigit() for a in ("p", "g")):
        return
    L, akt = fan_ligas()
    if v.isdigit() and int(v) < len(L) and not fan_liga_tuksa(L[int(v)]) and (fan_vairakas_ligas() or int(v) == akt) and not st.session_state.get("_fan_demo"):
        _fan_nakts_dialogs(int(v))
    elif st.session_state.get("_fan_kr_ok"):                      # tādas līgas (vairs) nav
        adrese_nonemt("ln")
