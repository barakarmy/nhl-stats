# NHL stats – lapas/fantasy/tiesraide.py: rezultāts spēļu laikā atjaunojas pats, bez klikšķa un bez visas lapas pārlādes (kopš v1.1.165).
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi. Visi nosaukumi – fan_ / FAN_ / _fan_.
#
# KĀ TAS STRĀDĀ
#   1. Kad notiek NHL spēles, lapas skripts (kodols/navigacija.py, sturi → dzivs) nospiež slēptu pogu fragmentā – cik ilgi jāgaida, nosaka serveris
#      (fan_live_pec → data-n). Tikai redzamā pārlūka cilnē un ne tad, kad atvērts logs, izvēlne vai meklētājs.
#   2. Fragments (Overview, līgas kartīte citu lapu augšā, My team mačs un Action feed) no platformas pārlasa TIKAI mača rezultātu (pieslegeji.py,
#      "rezultats") un pārzīmē tikai sevi. Pārējā lapa paliek, kā bija.
#   3. Līgas kartītei ir dati skriptam (fan_live_atr). Ja kopš pēdējās reizes kāds no tavējiem guvis vārtus / piespēli vai uzvarējis tavs vārtsargs
#      (v1.1.168), stūros iedegas vārtu gaisma ar "+2.3 Tkachuk" (punktu līgā) vai "+1 G Kaprizov" (kategoriju līgā) – kodols/navigacija.py, sturi → gaisma.
#      Ja platforma spēlētāju vārtus nedod un pēc nakts spēlēm no rīta: punktu līgā – kad komanda ieguvusi vismaz vienas piespēles vērtību, kategoriju
#      līgā – kad sāk vadīt kategorijā.
#
#   4. (v1.1.168) NHL tablo (fan_nhl_tablo) – vai ripa jau iemesta, cik minūtes atlikušas, rezultāts un vai spēle beigusies. No tā: "6 live · 3 final"
#      Overview, atlikusī spēles daļa un vārtsarga uzvaras iespēja prognozē. Nav pieejams → viss pēc pulksteņa un grafika, kā līdz v1.1.167.
#
# BIEŽĀK ("live"): viens skaitlis – vides mainīgais NHL_LIVE_SEK (piem. 20; mazāk par 15 neņem) vai FAN_LIVE_SEK zemāk. Pārējais pielāgojas pats:
#   gaisma skatās uz pieaugumu, nevis uz laiku. Rezultāts glabājas _fan_live_atmina (viena visiem lietotājiem): vienu līgu prasa vienreiz, lai cik lapu ir
#   atvērtas. Uz sava servera to var pildīt atsevišķs fona darbs – lapas nemainās.
# JAUNA PLATFORMA: pieslegeji.py reģistrā jāpievieno "rezultats" (funkcija, kas atgriež {"maci", "macu_per", "sov", "vgs", "sp"}); bez tā līga šeit nepiedalās.


def _fan_live_sek():
    try:
        return max(15, int(os.environ.get("NHL_LIVE_SEK") or 60))
    except ValueError:
        return 60


FAN_LIVE_SEK = _fan_live_sek()                                    # cik bieži spēļu laikā pārlasa rezultātu (sekundes)
FAN_SPELES_ILG = pd.Timedelta(minutes=210)                        # cik ilgi pēc sākuma spēli uzskata par notiekošu (ar pagarinājumu un metieniem)


# ---------------------------------------------------------------- (v1.1.168) NHL tablo: kas notiek katrā šīs dienas spēlē
FAN_TABLO_URL = "https://site.web.api.espn.com/apis/site/v2/sports/hockey/nhl/scoreboard"      # tas pats, ko rāda espn.com (bez atslēgas)
FAN_ESPN_KOM_NR = {1: "BOS", 2: "BUF", 3: "CGY", 4: "CHI", 5: "DET", 6: "EDM", 7: "CAR", 8: "LAK", 9: "DAL", 10: "MTL", 11: "NJD", 12: "NYI", 13: "NYR",
                   14: "OTT", 15: "PHI", 16: "PIT", 17: "COL", 18: "SJS", 19: "STL", 20: "TBL", 21: "TOR", 22: "VAN", 23: "WSH", 25: "ANA", 26: "FLA",
                   27: "NSH", 28: "WPG", 29: "CBJ", 30: "MIN", 37: "VGK", 124292: "SEA", 129764: "UTA"}      # ESPN komandas numurs → NHL (kā fantasy_espn.py)
FAN_SPELE_BEIG = pd.Timedelta(minutes=195)                        # bez tablo: tik ilgi pēc sākuma spēli uzskata par nebeigušos


def _fan_nhl_tablo_lasit(diena):
    """Dienas spēles no ESPN tablo: {komanda: {"st": "pre" | "in" | "post" | "x" (pārcelta), "atl": atlikusī pamatlaika daļa 0–1, "par": periods,
    "v": savi vārti, "z": pretinieka vārti, "t": paredzētais sākums (epoch) | None}}; kļūda → None."""
    import requests
    try:
        parauga = os.environ.get("NHL_ESPN_PARAUGS")
        if parauga:                                               # testi: tablo_<diena>.json
            f_ = os.path.join(parauga, f"tablo_{diena:%Y%m%d}.json")
            if not os.path.isdir(parauga) or not os.path.exists(f_):
                return None
            with open(f_, encoding="utf-8") as f:
                d = json.load(f)
        else:
            r = requests.get(FAN_TABLO_URL, params={"dates": f"{diena:%Y%m%d}"}, timeout=(3, 5), headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
            r.raise_for_status()
            d = r.json()
        out = {}
        for ev in d.get("events") or []:
            s = ev.get("status") or {}
            tips, per, sek = s.get("type") or {}, _fan_skaitlis(s.get("period")) or 0, float(s.get("clock") or 0)
            st_ = tips.get("state") if tips.get("state") in ("pre", "in", "post") else "pre"
            if st_ == "post" and not tips.get("completed"):       # STATUS_POSTPONED / STATUS_CANCELED – šovakar nespēlē
                st_ = "x"
            if "END_PERIOD" in str(tips.get("name")):
                sek = 0.0
            atl = 1.0 if st_ == "pre" else 0.0 if st_ in ("post", "x") else min(1.0, max(0.02, ((3 - per) * 1200 + sek) / 3600)) if per <= 3 else 0.02
            pusi = [(FAN_ESPN_KOM_NR.get(_fan_skaitlis((c.get("team") or {}).get("id"))), _fan_skaitlis(c.get("score")) or 0)
                    for c in ((ev.get("competitions") or [{}])[0].get("competitors") or [])]
            t_ = _fan_laiks_utc(ev.get("date")) if ev.get("date") else None      # (v1.1.184) ESPN paredzētais sākums (sk. fan_sakumi_sovakar)
            if len(pusi) == 2 and all(k for k, _v in pusi):
                for (k, v), (_p, z) in (pusi, pusi[::-1]):
                    out[k] = {"st": st_, "atl": atl, "par": per, "v": v, "z": z, "t": t_.timestamp() if t_ is not None else None}
        return out or None
    except Exception:
        return None


def fan_nhl_tablo(diena):
    """Dienas spēļu stāvoklis (sk. _fan_nhl_tablo_lasit) vai {} – pirms pirmās spēles sākuma un ja tablo nav pieejams (tad viss pēc pulksteņa).
    Pārlasa reizi FAN_LIVE_SEK visiem lietotājiem kopā; kad visas spēles beigušās – vairs nepārlasa. "beig" – kad (epoch) spēli pirmoreiz redzēja beigušos."""
    def _rekins():
        try:
            sk = _fan_sodien_sakumi(VERSIJA, diena)
        except Exception:
            sk = {}
        tg = time.time()
        if not sk or min(sk.values()).timestamp() > tg:
            return {}
        atm, k = _fan_live_atmina(), ("nhl", diena.isoformat())
        x = atm.get(k) or {}
        gatavs = x.get("sp") and all(s["st"] in ("post", "x") for s in x["sp"].values())
        if not gatavs and tg - x.get("meg", 0) >= FAN_LIVE_SEK * min(8, 2 ** x.get("kl", 0)) - 3 and tg - max(sk.values()).timestamp() < 86400:
            atm[k] = {**x, "meg": tg, "kl": x.get("kl", 0) + 1}       # citas lapas šajā brīdī to pašu vēlreiz neprasa
            n = _fan_nhl_tablo_lasit(diena)
            if n:
                vec = x.get("sp") or {}
                for kom, s in n.items():
                    if s["st"] == "post":
                        s["beig"] = (vec.get(kom) or {}).get("beig") or tg
                for z in [z for z in list(atm) if z[0] == "nhl" and z[1] < (diena - datetime.timedelta(days=3)).isoformat()]:
                    atm.pop(z, None)
                atm[k] = {"sp": n, "t": time.time(), "meg": tg, "kl": 0}
        x = atm.get(k) or {}
        return x["sp"] if x.get("sp") and (gatavs or tg - x["t"] < 300 or all(s["st"] in ("post", "x") for s in x["sp"].values())) else {}
    return _fan_vienreiz(("nhl_tablo", VERSIJA, diena), _rekins)


def fan_uzvaras_iespeja(savi, pret, atl, w0, ga0):
    """Vārtsarga komandas izredzes spēles laikā: (uzvara, zaudējums papildlaikā / metienos, "sausā" spēle) no rezultāta un atlikušās spēles daļas.
    w0 – uzvaru daļa vienā startā, ga0 – ielaistie vārti startā (viņa prognoze pirms spēles). Atlikušie vārti – Puasona sadalījums."""
    from statistics import NormalDist
    la = min(4.5, max(1.8, float(ga0 or 2.9)))
    lf = min(5.0, max(1.5, la + NormalDist().inv_cdf(min(0.85, max(0.15, float(w0 or 0.5)))) * (2 * la) ** 0.5))
    pf, pa = [2.718281828459045 ** (-lf * atl)], [2.718281828459045 ** (-la * atl)]
    for i in range(1, 11):
        pf.append(pf[-1] * lf * atl / i)
        pa.append(pa[-1] * la * atl / i)
    uz = sum(a * b for i, a in enumerate(pf) for j, b in enumerate(pa) if savi + i > pret + j)
    nz = sum(a * b for i, a in enumerate(pf) for j, b in enumerate(pa) if savi + i == pret + j)
    return min(1.0, uz + nz / 2), nz / 2, 0.0 if pret else pa[0]


# ---------------------------------------------------------------- vai šobrīd notiek spēles
def fan_speles_tagad():
    """(vai šobrīd notiek NHL spēles, sekundes līdz nākamajam spēles sākumam | None). Skatās arī vakardienas (ET) spēles – pēc pusnakts tās vēl turpinās."""
    def _rekins():
        sk = []
        for k in (-1, 0, 1):
            try:
                sk += _fan_sodien_sakumi(VERSIJA, fan_sodien() + datetime.timedelta(days=k)).values()
            except Exception:
                continue
        return sorted(set(sk))
    sk, tg = _fan_vienreiz(("sakumi3", VERSIJA, fan_sodien()), _rekins), pd.Timestamp.now(tz="UTC")
    vel = [t for t in sk if t > tg]
    ir = any(t <= tg < t + FAN_SPELES_ILG for t in sk) or any(s["st"] == "in" for s in fan_nhl_tablo(fan_sodien()).values())      # tablo – gari papildlaiki
    return ir, (vel[0] - tg).total_seconds() if vel else None


# ---------------------------------------------------------------- jaunākais mača rezultāts
@st.cache_resource(show_spinner=False)
def _fan_live_atmina():
    """{(platforma, līgas id): {"t" – kad nolasīts (epoch), "meg" – pēdējais mēģinājums, "kl" – kļūdas pēc kārtas, "ver" – cik reižu rezultāts mainījies,
    "maci", "macu_per", "sov", "vgs", "sp"}} – kopīga visām sesijām. ("nhl", diena) – NHL tablo (fan_nhl_tablo)."""
    return {}


def fan_live_uzlikt(d, k):
    """Līgas dati d + atsevišķi pārlasītais rezultāts, ja tas ir jaunāks un attiecas uz to pašu maču. Sauc fan_liga_ielasit.
    Kamēr rezultātu pārlasa regulāri, tas vienmēr nāk no turienes (arī ja visa līga nolasīta brīdi vēlāk) – citādi skaitlis varētu lēkāt atpakaļ."""
    x = _fan_live_atmina().get(k) or {}
    try:
        if x.get("maci") and x["macu_per"] == d.get("macu_per") and x["t"] > pd.Timestamp(d["ielade"]).timestamp() - 2 * FAN_LIVE_SEK:
            return {**d, "maci": _fan_maci_kat(x["maci"], d.get("kat")), "sov": x["sov"], "vgs": x.get("vgs"), "sp": x["sp"], "dz_t": x["t"]}
    except Exception:
        pass
    return d


def _fan_live_ligas(ligas):
    """[(platforma, līgas id)], kuru rezultātu var pārlasīt: pieslēgtas platformai un ar mačiem (roto un sezonas punktu līgās to nav)."""
    out = []
    for sn in ligas:
        k = (sn.get("avots"), str((sn.get("liga") or {}).get("id") or ""))
        if k[1] and k not in out and (FAN_PIESLEGEJI.get(k[0]) or {}).get("rezultats"):
            d = fan_liga_ielasit(*k)
            if d.get("maci") and d.get("macu_per"):
                out.append(k)
    return out


def fan_live_lasit(ligas):
    """Pārlasa mača rezultātu līgām, kurām pēdējais (jebkura lietotāja lapā) ir vecāks par FAN_LIVE_SEK. Neizdodas → paliek iepriekšējais, un nākamie
    mēģinājumi ir arvien retāk (līdz 8× FAN_LIVE_SEK), kamēr platforma atkal atbild."""
    atm = _fan_live_atmina()
    for k in _fan_live_ligas(ligas):
        x, tg = atm.get(k) or {}, time.time()
        if tg - x.get("meg", 0) < FAN_LIVE_SEK * min(8, 2 ** x.get("kl", 0)) - 3:
            continue
        atm[k] = {**x, "meg": tg, "kl": x.get("kl", 0) + 1}       # citas lapas šajā brīdī to pašu vēlreiz neprasa
        n = FAN_PIESLEGEJI[k[0]]["rezultats"](k[1])
        if n:
            if len(atm) > 300:
                atm.clear()
            atm[k] = {**n, "t": time.time(), "meg": tg, "kl": 0, "ver": x.get("ver", 0) + any(x.get(a) != b for a, b in n.items())}


def fan_live_ver(sn):
    """Līgas rezultāta versija: mainās, kad mainījies rezultāts, kad kāda NHL spēle sākusies / beigusies (v1.1.168) un ik pēc 5 minūtēm (atlikušais
    spēles laiks prognozē)."""
    k = (sn.get("avots"), str((sn.get("liga") or {}).get("id")))
    return (_fan_live_atmina().get(k) or {}).get("ver", 0), int(time.time() // 300), "".join(s["st"][0] for _k, s in sorted(fan_nhl_tablo(fan_sodien()).items()))


def fan_live_pec(ligas):
    """Pēc cik sekundēm lapai pašai jāpārlasa rezultāts; None – nav vajadzīgs (tuvāko dienu laikā spēļu nav vai nav līgu, kuru rezultātu var pārlasīt)."""
    kk = [] if st.session_state.get("_fan_demo") else _fan_live_ligas(ligas)
    ir, nak = fan_speles_tagad()
    if not kk or not ir:
        return None if not kk or nak is None else nak + 90        # pirmo reizi – pusotru minūti pēc nākamās spēles sākuma
    tg, vec = time.time(), 0.0
    for k in kk:                                                  # vecākais no līgu rezultātiem
        t = (_fan_live_atmina().get(k) or {}).get("meg", 0)
        try:
            t = max(t, pd.Timestamp(fan_liga_ielasit(*k)["ielade"]).timestamp())
        except Exception:
            pass
        vec = max(vec, tg - t)
    return max(3.0, FAN_LIVE_SEK + 1 - vec)


# ---------------------------------------------------------------- fragmentu palīgi
def fan_live_nospiests(vieta, ligas):
    """Fragmenta sākumā: vai to izsauca lapas skripts (slēptā poga)? Ja jā – pārlasa rezultātu un aizmirst šīs izpildes aprēķinus."""
    if not st.session_state.get(f"fan_live_{vieta}_b"):
        return False
    fan_live_lasit(ligas)
    _FAN_ATM.clear()
    return True


def fan_live_zime(vieta, ligas):
    """Fragmenta beigās: slēptā poga un laiks (ms), pēc kura lapas skriptam to nospiest."""
    s = fan_live_pec(ligas)
    if s is None:
        return
    with st.container(key=f"fn_live_{vieta}"):
        st.markdown(f'<i class="fn-live" data-n="{int(s * 1000)}" data-id="{time.time_ns()}"></i>', unsafe_allow_html=True)
        st.button("Refresh score", key=f"fan_live_{vieta}_b")


def fan_live_biezi():
    """Cik bieži rezultāts atjaunojas – tekstiem."""
    return "every minute" if FAN_LIVE_SEK == 60 else f"every {FAN_LIVE_SEK} seconds" if FAN_LIVE_SEK < 100 else f"every {round(FAN_LIVE_SEK / 60)} minutes"


def fan_live_punkts():
    """Sarkans punkts pie rezultāta, kamēr notiek spēles un rezultāts atjaunojas pats."""
    ie = fan_iest()
    if not _fan_live_ligas([ie]) or not fan_speles_tagad()[0]:
        return ""
    return f'<i class="fn-lv" title="Live – the score updates by itself {fan_live_biezi()} while games are on"></i>'


def fan_live_atr():
    """Aktīvās (vai fan_ar_ligu) līgas kartītes dati lapas skriptam: data-lv – līga, data-mp – mačs, data-sd – platformas diena; punktu līgā data-pt – mani punkti,
    data-sl – no cik punktiem iedegt gaismu (vienas piespēles vērtība šajā līgā), data-sp – kas šodien punktus savācis (id:uzvārds:punkti); kategoriju līgā
    data-ku – kategorijas, kurās šobrīd uzvaru; data-sg – (v1.1.168) kas šodien guvis vārtus / piespēles vai kurš vārtsargs uzvarējis
    (id:uzvārds:vārti:piespēles:uzvaras) – nav, ja platforma to nedod."""
    ie, e = fan_iest(), _html.escape
    d = fan_liga() if fan_ir_platforma(ie.get("avots")) else None
    kid = (ie.get("liga") or {}).get("komanda")
    m = ((d or {}).get("maci") or {}).get((d or {}).get("macu_per"), {}).get(kid)
    if not m:
        return ""
    h = f' data-lv="{_fan_uzd_liga(ie)}" data-mp="{d["macu_per"]}" data-sd="{d.get("sp") or 0}"'
    sov = [(i, e(re.sub("[:;]", "", str(x[0]))), *x[1:]) for i, x in ((d.get("sov") or {}).get(kid) or {}).items()]
    kat_ = set(d.get("kat") or []) if fan_ligas_kat(d) else {"g", "a", "w"}      # kategoriju līgā – tikai tas, ko līga skaita
    kat_ |= {"g", "a"} if "pts" in kat_ else set()
    if d.get("vgs") is not None:
        h += ' data-sg="' + ";".join(f"{x[0]}:{x[1]}:{g_}:{a_}:{w_}" for x in sov if len(x) > 5
                                     for g_, a_, w_ in [[v if k in kat_ else 0 for k, v in zip("gaw", x[3:6])]] if g_ or a_ or w_) + '"'
    if fan_ligas_kat(d):
        uzv = m.get("uzv")
        if uzv is None:                                           # platforma pati uzvarētāju nedod – pēc vērtībām
            a_, b_ = m.get("kat") or {}, m.get("pret_kat") or {}
            uzv = [k for k in a_ if k in b_ and (b_[k] - a_[k] if k == "gaa" else a_[k] - b_[k]) > 1e-9]
        return h + f' data-ku="{e(",".join(FAN_KAT.get(k, k) for k in uzv))}"'
    p = fan_punkti()
    sl = min([v for v in (p.get("g"), p.get("a")) if v and v > 0] or [1.0])
    return h + f' data-pt="{m["pts"]:.2f}" data-sl="{sl:g}" data-sp="{";".join(f"{x[0]}:{x[1]}:{x[2]:g}" for x in sov if x[2] > 0)}"'
