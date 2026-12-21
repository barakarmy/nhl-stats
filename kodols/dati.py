# NHL stats – kodols/dati.py: datu ielāde un kešošana.
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

# ============================================================================
# DATI
# ============================================================================
if hasattr(da, "sinhronizet_no_github"):             # (v1.1.152) jaunākie dati no GitHub ik minūti (neatkarīgi no Streamlit Cloud atjaunošanas)
    da.sinhronizet_no_github()
VERSIJA = da.datu_versija()


@st.cache_data(show_spinner=False)
def ielasit_visu(versija):
    raw = da.ielasit_speles()
    return raw, da.sagatavot_vienoto_tabulu(raw), da.ielasit_kalendaru()


@st.cache_data(show_spinner=False)
def ielasit_koef(versija):
    return da.ielasit_koeficientus()


BUKMEIKERU_NOS = {"pinnacle": "Pinnacle", "betfair_ex_eu": "Betfair", "betsson": "Betsson", "nordicbet": "NordicBet", "unibet_eu": "Unibet",
                  "unibet_se": "Unibet", "unibet_nl": "Unibet", "unibet_fr": "Unibet", "williamhill": "William Hill", "sport888": "888sport",
                  "coolbet": "Coolbet", "onexbet": "1xBet", "matchbook": "Matchbook", "marathonbet": "Marathonbet", "leovegas_se": "LeoVegas",
                  "winamax_fr": "Winamax", "winamax_de": "Winamax", "tipico_de": "Tipico", "pmu_fr": "PMU", "everygame": "Everygame",
                  "gtbets": "GTbets", "betonlineag": "BetOnline", "betanysports": "BetAnything"}


def speles_koeficienti(a_kom, b_kom):
    """Tuvākās vēl nesāktās spēles koeficienti starp abām komandām (jebkurā mājas/viesu secībā): DataFrame vai None."""
    k, _ = ielasit_koef(VERSIJA)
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


@st.cache_data(show_spinner=False)
def ielasit_db_visu(versija):
    """DB: iepriekšējās sezonas (sezonas/vesture) – spēles un komandu rindas. Lapās netiek rādīts; izmanto modelis un H2H."""
    return da.ielasit_db()


@st.cache_data(show_spinner=False)
def _ielasit_papildu_visu(nos, versija):
    return da.ielasit_tabulu(nos)


def ielasit_papildu(nos, versija):
    """Spēlētāji / vārtsargi / vārti / tiesneši: tikai spēles, kas ietilpst pašreizējā atlasē (šī sezona un RS vai PO)."""
    t = _ielasit_papildu_visu(nos, versija)
    if t is None or t.empty or SPELU_ID is None or "game_id" not in t.columns:
        return t
    return t[t["game_id"].isin(SPELU_ID)]


@st.cache_data(show_spinner=False)
def ielasit_tiesnesus(versija):
    cur = da.ielasit_tabulu("tiesnesi")
    prev, info = da.ielasit_pagajuso_tiesnesus()
    return cur, prev, info


TIESSAISTES_LIMITS_S = 8          # tiešsaistes tiesnešu pārbaude nekad nebloķē lapu ilgāk


def ielasit_planotos(versija):
    return _planotie_ar_statusu(versija)[0]


@st.cache_data(show_spinner=False, ttl=600)
def _planotie_ar_statusu(versija):
    """
    Paziņotie tiesneši: fails sezonas/tiesnesi_planotie.csv (to papildina GitHub Actions) + spēlēm, kurām tur tiesnešu vēl nav, tiešā ielāde no Scouting The Refs.
    GitHub plānotie darbi bieži kavējas vai tiek izlaisti, tāpēc lietotne tiesnešus meklē arī pati (rezultāts tiek turēts 10 minūtes, lai neslogotu portālu).
    """
    plan = da.ielasit_planotos_tiesnesus()
    kal = ielasit_visu(versija)[2]
    n_fails = int(plan.loc[plan["loma"] == "referee", "game_id"].nunique()) if plan is not None and not plan.empty else 0
    tagad = datetime.datetime.now(datetime.timezone.utc)
    lv = lambda t: t.astimezone(da.LV_TZ)                                                        # noqa: E731
    # pārbaudītais logs: spēles, kas sākušās pēdējo 4 h laikā (vēl notiek), un nākamās 30 h
    statuss = {"fails": n_fails, "tiessaiste": 0, "kluda": None, "laiks": lv(tagad).strftime("%H:%M"),
               "no": lv(tagad - timedelta(hours=4)), "lidz": lv(tagad + timedelta(hours=30)), "nakama": lv(tagad + timedelta(minutes=10)).strftime("%H:%M")}
    if kal is None or kal.empty:
        return plan, statuss
    kludas = []
    try:
        import tiesnesi_planotie as tp
        if not hasattr(tp, "dzivie_tiesnesi") or not hasattr(tp, "_lejupieladet"):
            statuss["kluda"] = "repozitorijā ir vecs tiesnesi_planotie.py (augšupielādē jauno), tiešsaistes pārbaude nedarbojas"
            return plan, statuss

        def lej(url, meginajumi=2):
            """Lejupielāde statusam: 404 (dienas ieraksts vēl nav publicēts) nav kļūda; kļūda ir tikai, ja vietne neatbild vai atsaka."""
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
        esosie = set(plan.loc[plan["loma"] == "referee", "game_id"].astype(int)) if plan is not None and not plan.empty else set()
        # dzivie_tiesnesi pārbauda [tagad − 1 h, tagad + stundas]; pārbīdot "tagad" 3 h atpakaļ, logs ir [−4 h, +30 h].
        # Darbojas atsevišķā pavedienā ar laika limitu: ja vietne atbild lēni, lapa neiestrēgst (izmanto failā esošos tiesnešus).
        import threading
        rez_ = {}

        def darbs():
            try:
                rez_["j"] = tp.dzivie_tiesnesi(kal, esosie, stundas=33, tagad=tagad - timedelta(hours=3), lejupieladet=lej)
            except Exception as ex_:
                rez_["ex"] = ex_
        pav = threading.Thread(target=darbs, daemon=True)
        pav.start()
        pav.join(TIESSAISTES_LIMITS_S)
        if pav.is_alive():
            statuss["kluda"] = "Scouting The Refs neatbildēja laikā, rādīti tiesneši no datu faila"
            return plan, statuss
        if "ex" in rez_:
            raise rez_["ex"]
        jaunas = rez_.get("j") or []
    except Exception as ex:               # bez interneta vai ja portāls nav pieejams: paliek tikai tas, kas ir failā
        statuss["kluda"] = f"{type(ex).__name__}: {str(ex)[:80]}"
        return plan, statuss
    if kludas:
        statuss["kluda"] = f"Scouting The Refs nav sasniedzams ({len(kludas)} pieprasījumi neizdevās)"
    if not jaunas:
        return plan, statuss
    jauns = pd.DataFrame(jaunas)
    statuss["tiessaiste"] = int(jauns.loc[jauns["loma"] == "referee", "game_id"].nunique())
    return (jauns if plan is None or plan.empty else pd.concat([plan, jauns], ignore_index=True)), statuss


@st.cache_data(show_spinner=False)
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
