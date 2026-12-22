# NHL stats – kodols/dati.py: datu ielāde un kešošana.
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

# ============================================================================
# DATI
# ============================================================================
if hasattr(da, "sinhronizet_no_github"):             # (v1.1.152) jaunākie dati no GitHub ik minūti (neatkarīgi no Streamlit Cloud atjaunošanas)
    da.sinhronizet_no_github()
VERSIJA = da.datu_versija()


# (v1.1.162) Lielās tabulas un no spēlēm rēķināto statistiku kešatmiņā glabā pēc to pašu failu izmaiņu laika, nevis pēc kopīgās VERSIJA: datu ieraksti ir
# ap 30 dienā (vārtsargi, koeficienti, plānotie tiesneši), un katrs no tiem lika visu pārlasīt un vēlreiz glabāt atmiņā. max_entries visās kešotajās
# funkcijās – vecās datu versijas neviens vairs nelieto, bet bez limita tās palika atmiņā līdz servera pārstartēšanai (ap 50 MB pēc katra ieraksta).
_FAILU_V = {}                                        # {tabula: atslēga} šajā izpildē (+ "koef" – pati koeficientu tabula)


def _faila_v(nos):
    if nos not in _FAILU_V:
        _FAILU_V[nos] = da.tabulas_versija(nos)
    return _FAILU_V[nos]


def _kalendara_v():
    return da._mt(da.DATU_MAPE / "nhl_kalendars.csv")


def _statistikas_v():
    """(v1.1.162) Atslēga statistikai, kas atkarīga tikai no aizvadītajām spēlēm, metieniem un xG modeļa."""
    return tuple(_faila_v(n) for n in ("speles", "speletaji", "vartsargi", "varti", "metieni")) + (da._mt(da.VESTURES_MAPE / "xg_modelis.json"),)


@st.cache_resource(show_spinner=False)
def _apkopes_laiks():
    return {"t": 0.0}


def atminas_apkope(ik_s=60):
    """(v1.1.162) Lapas beigās, ne biežāk kā reizi minūtē: atdod sistēmai atmiņu, ko pēc lielu tabulu apstrādes patur C bibliotēka (dažas ms;
    citādi servera atmiņa pēc katra modeļa pārrēķina palika par simtiem MB lielāka). Uz Windows (lokāli) neko nedara."""
    m = _apkopes_laiks()
    if time.monotonic() - m["t"] < ik_s:
        return
    m["t"] = time.monotonic()
    try:
        import ctypes
        ctypes.CDLL("libc.so.6").malloc_trim(0)
    except Exception:
        pass


@st.cache_data(show_spinner=False, max_entries=2)
def _ielasit_visu_kess(versija):
    raw = da.ielasit_speles()
    return raw, da.sagatavot_vienoto_tabulu(raw), da.ielasit_kalendaru()


def ielasit_visu(versija=None):
    """(spēles, komandu rindas, kalendārs)"""
    return _ielasit_visu_kess((_faila_v("speles"), _kalendara_v()))


@st.cache_data(show_spinner=False, max_entries=2)
def ielasit_koef(versija):
    return da.ielasit_koeficientus()


BUKMEIKERU_NOS = {"pinnacle": "Pinnacle", "betfair_ex_eu": "Betfair", "betsson": "Betsson", "nordicbet": "NordicBet", "unibet_eu": "Unibet",
                  "unibet_se": "Unibet", "unibet_nl": "Unibet", "unibet_fr": "Unibet", "williamhill": "William Hill", "sport888": "888sport",
                  "coolbet": "Coolbet", "onexbet": "1xBet", "matchbook": "Matchbook", "marathonbet": "Marathonbet", "leovegas_se": "LeoVegas",
                  "winamax_fr": "Winamax", "winamax_de": "Winamax", "tipico_de": "Tipico", "pmu_fr": "PMU", "everygame": "Everygame",
                  "gtbets": "GTbets", "betonlineag": "BetOnline", "betanysports": "BetAnything"}


def speles_koeficienti(a_kom, b_kom):
    """Tuvākās vēl nesāktās spēles koeficienti starp abām komandām (jebkurā mājas/viesu secībā): DataFrame vai None."""
    if "koef" not in _FAILU_V:                               # vienreiz izpildē (Predictions to prasa katrai spēlei)
        _FAILU_V["koef"] = ielasit_koef(VERSIJA)[0]
    k = _FAILU_V["koef"]
    if k is None:
        return None
    x = k[(((k["majas"] == a_kom) & (k["viesi"] == b_kom)) | ((k["majas"] == b_kom) & (k["viesi"] == a_kom)))
          & (k["sakums_lv"] > pd.Timestamp.now(tz=da.LV_TZ))]
    if x.empty:
        return None
    gid = x.sort_values("sakums_lv")["game_id"].iloc[0]
    return x[x["game_id"] == gid]


def _pinnacle_vai_vid(x, tirgus, izn, linija=None):
    """Pinnacle koeficients (vai vidējais, ja Pinnacle nav) un iepriekšējā vērtība: (koef, iepr, avots)."""
    y = x[(x["tirgus"] == tirgus) & (x["iznakums"] == izn)]
    if linija is not None:
        y = y[(y["linija"] - linija).abs() < 1e-9]
    if y.empty:
        return None, None, None
    p = y[y["bukmeikers"] == "pinnacle"]
    if not p.empty:
        r = p.iloc[0]
        return float(r["koef"]), (float(r["koef_iepr"]) if pd.notna(r["koef_iepr"]) and str(r["koef_iepr"]) != "" else None), "Pinnacle"
    return float(y["koef"].mean()), None, f"vidējais ({y['bukmeikers'].nunique()})"


def _labakais(x, tirgus, izn, linija=None):
    y = x[(x["tirgus"] == tirgus) & (x["iznakums"] == izn)]
    if linija is not None:
        y = y[(y["linija"] - linija).abs() < 1e-9]
    if y.empty:
        return None, None
    r = y.loc[y["koef"].idxmax()]
    return float(r["koef"]), BUKMEIKERU_NOS.get(r["bukmeikers"], str(r["bukmeikers"]))


def _bulta(k, iepr):
    if iepr is None or k is None or abs(k - iepr) < 1e-9:
        return ""
    return (f'<span class="kf-b {"aug" if k > iepr else "kr"}" title="Iepriekšējā ielādē: {iepr:.2f}">{"▲" if k > iepr else "▼"}</span>')


def koef_bloks_html(x, meta):
    """Salīdzinājumā: 1 · X · 2 (pamatlaiks) ar izmaiņu bultiņām un varbūtībām; izvēršot – vairāk līniju un labākie koeficienti."""
    e = _html.escape
    h, v = x["majas"].iloc[0], x["viesi"].iloc[0]
    k1, i1, avots = _pinnacle_vai_vid(x, "1x2", "1")
    kx, ix, _ = _pinnacle_vai_vid(x, "1x2", "X")
    k2, i2, _ = _pinnacle_vai_vid(x, "1x2", "2")
    laiks = ""
    if meta and meta.get("ielade"):
        laiks = i18n.datums(pd.Timestamp(meta["ielade"]).tz_convert(da.LV_TZ), "%d.%m. %H:%M")
    av_ = T(avots) if avots else "–"                                   # kopš v1.1.65 tulko kodā – agrāk "atjaunoti" palika latviski
    galva_t = (T("Odds · {} · regulation · updated {}", av_, laiks) if laiks else T("Odds · {} · regulation{}", av_, ""))
    galva = f'<div class="kf-g">{e(galva_t)}</div>'
    if k1 and kx and k2:
        tv = modelis.tirgus_varbutibas({"1": k1, "X": kx, "2": k2}) or {}
        sk = lambda nos, k, i, izn: (f'<div class="kf-s"><span class="kf-n">{e(nos)}</span><b>{k:.2f}</b>{_bulta(k, i)}'   # noqa: E731
                                     f'<span class="kf-p">{tv.get(izn, 0) * 100:.0f}%</span></div>')
        rinda = f'<div class="kf-r">{sk(h, k1, i1, "1")}{sk("X", kx, ix, "X")}{sk(v, k2, i2, "2")}</div>'
    else:
        rinda = '<div class="kf-r kf-nav">Pamatlaika 1X2 koeficientu vēl nav</div>'
    # vairāk līniju
    rind = []

    def r_(nos, tirgus, izn, lin=None):
        kp, ip, av = _pinnacle_vai_vid(x, tirgus, izn, lin)
        kb, bn = _labakais(x, tirgus, izn, lin)
        if kp is None:
            return
        avz = "" if av == "Pinnacle" else ' <small title="Pinnacle šai līnijai nav – vidējais no bukmeikeriem">vid.</small>'
        rind.append(f'<tr><td>{e(nos)}</td><td><b>{kp:.2f}</b>{_bulta(kp, ip)}{avz}</td>'
                    f'<td>{f"{kb:.2f} <small>{e(bn)}</small>" if kb else "–"}</td></tr>')
    for izn, nos in (("1", f"{h} pamatlaikā"), ("X", "Neizšķirts"), ("2", f"{v} pamatlaikā")):
        r_(nos, "1x2", izn)
    for izn, nos in (("1", f"{h} ar OT"), ("2", f"{v} ar OT")):
        r_(nos, "ml", izn)
    for lin_h in sorted(x[(x["tirgus"] == "pm") & (x["iznakums"] == "1")]["linija"].dropna().unique()):
        r_(f"{h} {lin_h:+.1f}", "pm", "1", lin_h)
        r_(f"{v} {-lin_h:+.1f}", "pm", "2", -lin_h)
    for lin in sorted(x[x["tirgus"] == "tot"]["linija"].dropna().unique()):
        r_(f"Over {lin:g}", "tot", "over", lin)
        r_(f"Under {lin:g}", "tot", "under", lin)
    sikak = ""
    if rind:
        sikak = (f'<details class="kf-d"><summary><span class="ld-a">Vairāk līniju ▾</span><span class="ld-z">Paslēpt ▴</span></summary>'
                 f'<table class="pk-t"><tr><th></th><th>Pinnacle</th><th>Labākais</th></tr>{"".join(rind)}</table>'
                 f'<div class="pk-piez">±1.5 un totāli parasti ietver papildlaiku. Taisnīgās varbūtības – bez bukmeikera uzcenojuma.</div></details>')
    return f'<div class="kf">{galva}{rinda}{sikak}</div>'


@st.cache_data(show_spinner=False, max_entries=2)
def _ielasit_db_visu(versija):
    return da.ielasit_db()


def ielasit_db_visu(versija=None):
    """DB: iepriekšējās sezonas (sezonas/vesture) – spēles un komandu rindas. Lapās netiek rādīts; izmanto modelis un H2H."""
    return _ielasit_db_visu(da.vestures_versija())


@st.cache_data(show_spinner=False, max_entries=6)
def _ielasit_papildu_kess(nos, versija):
    return da.ielasit_tabulu(nos)


def _ielasit_papildu_visu(nos, versija=None):
    return _ielasit_papildu_kess(nos, _faila_v(nos))


def ielasit_papildu(nos, versija):
    """Spēlētāji / vārtsargi / vārti / tiesneši: tikai spēles, kas ietilpst pašreizējā atlasē (šī sezona un RS vai PO)."""
    t = _ielasit_papildu_visu(nos, versija)
    if t is None or t.empty or SPELU_ID is None or "game_id" not in t.columns:
        return t
    return t[t["game_id"].isin(SPELU_ID)]


@st.cache_data(show_spinner=False, max_entries=2)
def _ielasit_tiesnesus_kess(versija):
    cur = da.ielasit_tabulu("tiesnesi")
    prev, info = da.ielasit_pagajuso_tiesnesus()
    return cur, prev, info


def ielasit_tiesnesus(versija=None):
    return _ielasit_tiesnesus_kess((_faila_v("tiesnesi"), da.vestures_versija("tiesnesi")))


TIESSAISTES_GAIDA_S = 1.5         # (v1.1.162) tik ilgi lapa gaida tiešsaistes pārbaudi (agrāk līdz 8 s); ja vietne atbild lēnāk, tiesneši parādās nākamajā atvēršanā
TIESSAISTES_TTL_S = 600           # nākamā pārbaude pēc 10 minūtēm (pēc kļūdas – pēc 3), lai neslogotu portālu
_PLANOTIE_SAR = {}                # šīs izpildes rezultāts (viena lapa to prasa katrai spēlei)


@st.cache_resource(show_spinner=False)
def _ties_tiessaiste():
    """(v1.1.162) Pēdējā tiešsaistes pārbaude, kopīga visām sesijām: spēles, kurām tiesneši meklēti, laiks, atrastās rindas, kļūda, pavediens (sakts – kad palaists)."""
    import threading
    return {"speles": frozenset(), "t": None, "laiks": None, "rindas": [], "kluda": None, "pav": None, "sakts": 0.0, "slegs": threading.Lock()}


def _ties_pavediens(m, speles, tagad):
    """Fona pavediens: Scouting The Refs dienas ieraksts spēlēm bez tiesnešiem → kopīgā atmiņa m."""
    kludas, rindas, kluda = [], [], None

    def lej(url, meginajumi=2):
        """404 (dienas ieraksts vēl nav publicēts) nav kļūda; kļūda ir tikai, ja vietne neatbild vai atsaka."""
        import requests
        for _ in range(meginajumi):
            try:
                r = requests.get(url, headers={"User-Agent": getattr(tp, "STR_UA", "Mozilla/5.0"), "Accept-Language": "en"}, timeout=(3, 5))
                if r.status_code == 200:
                    return r.text
                if r.status_code == 404:
                    return None
            except requests.RequestException:
                pass
        kludas.append(url)
        return None
    try:
        import tiesnesi_planotie as tp
        # dzivie_tiesnesi pārbauda [tagad − 1 h, tagad + stundas]; pārbīdot "tagad" 3 h atpakaļ, logs ir [−4 h, +30 h]
        rindas = tp.dzivie_tiesnesi(speles, (), stundas=33, tagad=tagad - timedelta(hours=3), lejupieladet=lej) or []
        if kludas:
            kluda = f"Scouting The Refs nav sasniedzams ({len(kludas)} pieprasījumi neizdevās)"
    except Exception as ex:
        kluda = f"{type(ex).__name__}: {str(ex)[:80]}"
    with m["slegs"]:
        m.update({"speles": frozenset(int(s["game_id"]) for s in speles), "t": time.monotonic(), "laiks": tagad, "rindas": rindas, "kluda": kluda})


def ielasit_planotos(versija=None):
    return _planotie_ar_statusu(versija)[0]


def _planotie_ar_statusu(versija=None):
    """
    Paziņotie tiesneši: fails sezonas/tiesnesi_planotie.csv (to papildina GitHub Actions) + spēlēm, kurām tur tiesnešu vēl nav, tiešā ielāde no Scouting The Refs.
    GitHub plānotie darbi bieži kavējas vai tiek izlaisti, tāpēc lietotne tiesnešus meklē arī pati (rezultāts tiek turēts 10 minūtes, lai neslogotu portālu).
    (v1.1.162) Pārbaude notiek fonā un nav atkarīga no datu ierakstiem: agrāk pēc katra ieraksta un ik 10 minūtes pirmais apmeklētājs gaidīja portāla
    atbildi, arī tad, kad trūka tikai rītdienas tiesnešu (tos publicē spēļu dienā).
    """
    if "r" not in _PLANOTIE_SAR:
        _PLANOTIE_SAR["r"] = _planotie_sagatavot()
    return _PLANOTIE_SAR["r"]


def _planotie_sagatavot():
    plan = da.ielasit_planotos_tiesnesus()
    ir = set(plan.loc[plan["loma"] == "referee", "game_id"].astype(int)) if plan is not None and not plan.empty else set()
    tagad = datetime.datetime.now(datetime.timezone.utc)
    statuss = {"fails": len(ir), "tiessaiste": 0, "kluda": None, "gaida": False, "parbaudits": tagad.astimezone(da.LV_TZ)}
    vajag = pd.DataFrame()
    if KAL is not None and not KAL.empty:                    # spēles, kas sākušās pēdējo 4 h laikā (vēl notiek), un nākamās 30 h – tikai līdz šodienas ASV datumam
        t_ = pd.Timestamp(tagad)
        vajag = KAL[(KAL["sakums_lv"] >= t_ - pd.Timedelta(hours=4)) & (KAL["sakums_lv"] <= t_ + pd.Timedelta(hours=30)) & ~KAL["game_id"].isin(ir)
                    & (KAL["datums"].astype(str).str[:10] <= t_.tz_convert("America/New_York").strftime("%Y-%m-%d"))]
    if not vajag.empty:
        import threading
        ids, m = {int(g) for g in vajag["game_id"]}, _ties_tiessaiste()
        with m["slegs"]:
            ilgums = TIESSAISTES_TTL_S if not m["kluda"] else min(180, TIESSAISTES_TTL_S)
            svaigs = m["t"] is not None and time.monotonic() - m["t"] < ilgums and ids <= m["speles"]
            if not svaigs and not (m["pav"] is not None and m["pav"].is_alive()):
                m["pav"] = threading.Thread(target=_ties_pavediens, args=(m, vajag.to_dict("records"), tagad), daemon=True)
                m["sakts"] = time.monotonic()
                m["pav"].start()
            pav = None if svaigs else m["pav"]
        if pav is not None:
            pav.join(max(0.05, TIESSAISTES_GAIDA_S - (time.monotonic() - m["sakts"])))
        with m["slegs"]:
            statuss["gaida"] = pav is not None and pav.is_alive()
            statuss["kluda"] = m["kluda"]
            statuss["parbaudits"] = m["laiks"].astimezone(da.LV_TZ) if m["laiks"] is not None else None
            jaunas = [r for r in m["rindas"] if int(r["game_id"]) in ids]
        if jaunas:
            jauns = pd.DataFrame(jaunas)
            statuss["tiessaiste"] = int(jauns.loc[jauns["loma"] == "referee", "game_id"].nunique())
            plan = jauns if plan is None or plan.empty else pd.concat([plan, jauns], ignore_index=True)
    return plan, statuss


@st.cache_data(show_spinner=False, max_entries=2)
def tiesnesu_tabula(versija):
    cur, prev, _ = ielasit_tiesnesus(versija)
    return da.tiesnesu_apkopojums(cur, prev) if (cur is not None or prev is not None) else (None, None)


def speles_tiesnesi(game_id):
    """(tiesnešu vārdi, gaidāmie noraidījumi pēc tiesnešiem vai None, līgas vidējais vai None)."""
    vardi = da.planotie_vardi(ielasit_planotos(VERSIJA), game_id)
    if not vardi:
        return [], None, None
    tab, liga = tiesnesu_tabula(VERSIJA)
    if tab is None:
        return vardi, None, None
    return vardi, da.tiesnesu_prognoze(tab, liga, vardi), liga["blend"]["kopa"]


with st.spinner(T("Loading data…")):
    RAW, DF, KAL = ielasit_visu(VERSIJA)
SPELU_ID = None            # spēļu atlase (sezona + RS/PO); tiek iestatīta pirms lapas palaišanas (sk. "SEZONA UN RS / PO")
SEZ_DALA = da.TIPS_RS
if RAW is None or DF.empty:
    st.error("Nav atrasts datu fails 'sezonas/speles.csv' (vai vecais 'nhl_sezona.csv'). "
             "Palaid nhl_dati.py un ieliec CSV failus repozitorijā.")
    st.stop()

LOGI = {"Visa sezona": None, "Pēdējās 5": 5, "Pēdējās 10": 10}
