# NHL stats – lapas/fantasy/tiesraide.py: rezultāts spēļu laikā atjaunojas pats, bez klikšķa un bez visas lapas pārlādes (kopš v1.1.165).
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi. Visi nosaukumi – fan_ / FAN_ / _fan_.
#
# KĀ TAS STRĀDĀ
#   1. Kad notiek NHL spēles, lapas skripts (kodols/navigacija.py, sturi → dzivs) nospiež slēptu pogu fragmentā – cik ilgi jāgaida, nosaka serveris
#      (fan_live_pec → data-n). Tikai redzamā pārlūka cilnē un ne tad, kad atvērts logs, izvēlne vai meklētājs.
#   2. Fragments (Overview, līgas kartīte citu lapu augšā, My team mačs un Action feed) no platformas pārlasa TIKAI mača rezultātu (pieslegeji.py,
#      "rezultats") un pārzīmē tikai sevi. Pārējā lapa paliek, kā bija.
#   3. Līgas kartītei ir dati skriptam (fan_live_atr). Ja kopš pēdējās reizes komanda ieguvusi vismaz vienas piespēles vērtību vai pārņēmusi kategoriju,
#      stūros iedegas vārtu gaisma ar "+2.3 Tkachuk" (kodols/navigacija.py, sturi → gaisma).
#
# BIEŽĀK ("live"): viens skaitlis – vides mainīgais NHL_LIVE_SEK (piem. 20; mazāk par 15 neņem) vai FAN_LIVE_SEK zemāk. Pārējais pielāgojas pats:
#   gaisma skatās uz pieaugumu, nevis uz laiku. Rezultāts glabājas _fan_live_atmina (viena visiem lietotājiem): vienu līgu prasa vienreiz, lai cik lapu ir
#   atvērtas. Uz sava servera to var pildīt atsevišķs fona darbs – lapas nemainās.
# JAUNA PLATFORMA: pieslegeji.py reģistrā jāpievieno "rezultats" (funkcija, kas atgriež {"maci", "macu_per", "sov", "sp"}); bez tā līga šeit nepiedalās.


def _fan_live_sek():
    try:
        return max(15, int(os.environ.get("NHL_LIVE_SEK") or 60))
    except ValueError:
        return 60


FAN_LIVE_SEK = _fan_live_sek()                                    # cik bieži spēļu laikā pārlasa rezultātu (sekundes)
FAN_SPELES_ILG = pd.Timedelta(minutes=210)                        # cik ilgi pēc sākuma spēli uzskata par notiekošu (ar pagarinājumu un metieniem)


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
    return any(t <= tg < t + FAN_SPELES_ILG for t in sk), (vel[0] - tg).total_seconds() if vel else None


# ---------------------------------------------------------------- jaunākais mača rezultāts
@st.cache_resource(show_spinner=False)
def _fan_live_atmina():
    """{(platforma, līgas id): {"t" – kad nolasīts (epoch), "meg" – pēdējais mēģinājums, "kl" – kļūdas pēc kārtas, "ver" – cik reižu rezultāts mainījies,
    "maci", "macu_per", "sov", "sp"}} – kopīga visām sesijām."""
    return {}


def fan_live_uzlikt(d, k):
    """Līgas dati d + atsevišķi pārlasītais rezultāts, ja tas ir jaunāks un attiecas uz to pašu maču. Sauc fan_liga_ielasit.
    Kamēr rezultātu pārlasa regulāri, tas vienmēr nāk no turienes (arī ja visa līga nolasīta brīdi vēlāk) – citādi skaitlis varētu lēkāt atpakaļ."""
    x = _fan_live_atmina().get(k) or {}
    try:
        if x.get("maci") and x["macu_per"] == d.get("macu_per") and x["t"] > pd.Timestamp(d["ielade"]).timestamp() - 2 * FAN_LIVE_SEK:
            return {**d, "maci": _fan_maci_kat(x["maci"], d.get("kat")), "sov": x["sov"], "sp": x["sp"], "dz_t": x["t"]}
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
    """Līgas rezultāta versija: mainās, kad mainījies rezultāts, un ik pēc 5 minūtēm (atlikušais spēles laiks prognozē)."""
    k = (sn.get("avots"), str((sn.get("liga") or {}).get("id")))
    return (_fan_live_atmina().get(k) or {}).get("ver", 0), int(time.time() // 300)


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
    """Aktīvās (vai fan_ar_ligu) līgas kartītes dati lapas skriptam: data-lv – līga, data-mp – mačs; punktu līgā data-pt – mani punkti, data-sl – no cik punktiem
    iedegt gaismu (vienas piespēles vērtība šajā līgā), data-sp – kas šodien punktus savācis; kategoriju līgā data-ku – kategorijas, kurās šobrīd uzvaru."""
    ie, e = fan_iest(), _html.escape
    d = fan_liga() if fan_ir_platforma(ie.get("avots")) else None
    kid = (ie.get("liga") or {}).get("komanda")
    m = ((d or {}).get("maci") or {}).get((d or {}).get("macu_per"), {}).get(kid)
    if not m:
        return ""
    h = f' data-lv="{_fan_uzd_liga(ie)}" data-mp="{d["macu_per"]}"'
    if fan_ligas_kat(d):
        uzv = m.get("uzv")
        if uzv is None:                                           # platforma pati uzvarētāju nedod – pēc vērtībām
            a_, b_ = m.get("kat") or {}, m.get("pret_kat") or {}
            uzv = [k for k in a_ if k in b_ and (b_[k] - a_[k] if k == "gaa" else a_[k] - b_[k]) > 1e-9]
        return h + f' data-ku="{e(",".join(FAN_KAT.get(k, k) for k in uzv))}"'
    p = fan_punkti()
    sl = min([v for v in (p.get("g"), p.get("a")) if v and v > 0] or [1.0])
    sp = ";".join(f"{i}:{e(re.sub('[:;]', '', str(n)))}:{v:g}" for i, (n, v) in ((d.get("sov") or {}).get(kid) or {}).items() if v > 0)
    return h + f' data-pt="{m["pts"]:.2f}" data-sl="{sl:g}" data-sd="{d.get("sp") or 0}" data-sp="{sp}"'
