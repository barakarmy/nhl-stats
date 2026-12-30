# NHL stats – kodols/palaisana.py: sezona RS / PO, josla, lapas palaišana.
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

# ============================================================================
# SEZONA UN RS / PO: statistika vienmēr tiek skaitīta atsevišķi regulārajai sezonai un play-off.
# Pārslēdzējs "Regulārā sezona · Play-off" parādās tikai tad, kad datos ir play-off spēles.
# Rezultāti, Kalendārs, Prognozes, Karstākie spēlētāji un Tiesneši izmanto visas šīs sezonas spēles; Līgas pārskats – tikai RS.
# ============================================================================
SEZ_DALAS = {da.TIPS_RS: "Regular season", da.TIPS_PO: "Play-off"}
LAPAS_VISAS_SPELES = {"Rezultāti", "Kalendārs", "Prognozes", "Karstākie spēlētāji", "Tiesneši", "Home", "Fantasy", "Statistics"}
RAW_VISS, DF_VISS = RAW, DF
if RAW_VISS is not None and not RAW_VISS.empty:
    SEZONA = int(RAW_VISS["sezona"].max())
    RAW_VISS = RAW_VISS[RAW_VISS["sezona"] == SEZONA]
    DF_VISS = DF_VISS[DF_VISS["sezona"].fillna(SEZONA) == SEZONA] if DF_VISS is not None and not DF_VISS.empty else DF_VISS
    PO_IR = bool((RAW_VISS["tips"] == da.TIPS_PO).any())
else:
    SEZONA, PO_IR = None, False
_lapa_nos = LAPU_LV.get(getattr(lapas, "url_path", ""), getattr(lapas, "title", ""))
if _lapa_nos in LAPAS_VISAS_SPELES or LAPU_SADALA.get(getattr(lapas, "url_path", "")) in ("fantasy", "predictions"):
    SEZ_DALA = None
    LAPAS_VISAS_SPELES.add(_lapa_nos)                     # Fantasy / Predictions lapām RS / PO pārslēdzēja nav (kopš v1.1.78)
elif _lapa_nos == "Līgas pārskats" or not PO_IR:
    SEZ_DALA = da.TIPS_RS
else:
    SEZ_DALA = st.session_state.get("sez_dala", da.TIPS_RS) if st.session_state.get("sez_dala") in SEZ_DALAS else da.TIPS_RS
if RAW_VISS is not None and not RAW_VISS.empty:
    RAW = RAW_VISS if SEZ_DALA is None else RAW_VISS[RAW_VISS["tips"] == SEZ_DALA]
    DF = DF_VISS if SEZ_DALA is None else DF_VISS[DF_VISS["tips"] == SEZ_DALA]
    SPELU_ID = set(RAW["game_id"])


def _starpsezonas_piezime():
    """(v1.1.161) Statistikas lapās starp sezonām: "2026/27 season – final numbers · 2027/28 starts Sep 28" (citādi šķistu, ka dati ir novecojuši)."""
    if SEZONA is None or LAPU_SADALA.get(getattr(lapas, "url_path", "")) != "statistics" or _lapa_nos == "Kalendārs":
        return ""
    nak = da.gaidama_sezona(KAL)
    if nak <= SEZONA:
        return ""
    sez = lambda s: f"{s // 10000}/{s % 100:02d}"                                                # noqa: E731
    k = KAL[KAL["datums_lv"].dt.date >= da.sodien_lv()] if KAL is not None and not KAL.empty else None
    d = pd.to_datetime(k["datums"], errors="coerce").min() if k is not None and len(k) else None
    return f"{sez(SEZONA)} season – final numbers · {sez(nak)} starts " + (f"{d.strftime('%b')} {d.day}" if d is not None and pd.notna(d) else "in the fall")


try:
    _piez_ss = _starpsezonas_piezime()
except Exception:                                         # piem., tūlīt pēc koda augšupielādes, kamēr vēl darbojas vecais datu_apstrade.py
    _piez_ss = ""
if _piez_ss:
    st.markdown(f'<div class="sez-piez">{_piez_ss}</div>', unsafe_allow_html=True)
if PO_IR and _lapa_nos not in LAPAS_VISAS_SPELES:
    if _lapa_nos == "Līgas pārskats":
        st.markdown('<div class="sez-piez">Līgas tabula: tikai regulārā sezona</div>', unsafe_allow_html=True)
    else:
        with st.container(key="pgr_sez_dala"):
            for _k, _nos in SEZ_DALAS.items():
                st.button(_nos, key=f"sezd_{_k}", type="primary" if SEZ_DALA == _k else "secondary",
                          on_click=lambda k_=_k: st.session_state.__setitem__("sez_dala", k_))

filtrus_paturet()                                          # (v1.1.162) filtri paliek arī pēc atgriešanās no citas lapas
if callable(globals().get("NHL_UZDEVUMS")):                # (v1.1.187) kods palaists bez lapas (fantasy_zinas.py) – izpilda uzdevumu lapas vietā
    NHL_UZDEVUMS(globals())
    st.stop()
lapas.run()


KANALA_SAITE = "https://www.youtube.com/@IceMathHockey"          # kājenē: Ice Math YouTube kanāls (atveras jaunā cilnē)
KONTAKTS = "icemathhockey@gmail.com"                             # kājenē: kanāla publiskais e-pasts (tas pats, kas YouTube); "" – nerādīt
KAJENES_STATUSS = "Early version. Fantasy beta soon, full launch for the {sezona} season."      # (v1.1.179) "" – nerādīt
YT_SVG = ('<svg class="kj-yt" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M21.6 7.2a2.5 2.5 0 0 0-1.8-1.8C18.2 5 12 5 12 5s-6.2 0-7.8.4'
          'A2.5 2.5 0 0 0 2.4 7.2 26 26 0 0 0 2 12a26 26 0 0 0 .4 4.8 2.5 2.5 0 0 0 1.8 1.8C5.8 19 12 19 12 19s6.2 0 7.8-.4a2.5 2.5 0 0 0 1.8-1.8A26 26 0 0 0 22 12'
          'a26 26 0 0 0-.4-4.8zM10 15V9l5.2 3z"/></svg>')
PASTA_SVG = ('<svg class="kj-pa" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" '
             'aria-hidden="true"><rect x="3" y="5.500" width="18" height="13" rx="2.500"/><path d="M4 7.500l8 6 8-6"/></svg>')


def kajene_html():
    """Viena "Ice Math Hockey" kājene visās lapās (kopš v1.1.179; centrēta – kopš v1.1.61): logo, versijas statuss, saites uz sadaļām,
    YouTube kanāls un e-pasts, datu avoti un atjaunošanas laiks, atruna. Aprēķinu skaidrojumi ir pašās lapās (paraksti zem tabulām)."""
    e = _html.escape
    h_, m_ = DATU_ATJAUNINASANA_LV[0]
    ripa = RIPA_SVG.replace('class="ripa"', 'class="kj-ripa"').replace('class="ripa-ena"', 'class="kj-ena"')
    sadalas_ = "".join(f'<a class="nav-a" data-nav="u:{s_}" href="{e(iekseja_saite(s_))}" target="_blank" rel="noopener">{e(v_)}</a>'
                       for s_, v_ in (("statistics", "Stats"), ("predictions", "Picks"), ("fantasy", "Fantasy")) if SADALU_LAPAS.get(s_) is not None)
    statuss = f'<div class="kj-st">{e(KAJENES_STATUSS.format(sezona=PRO_CENAS["sezona"]))}</div>' if KAJENES_STATUSS else ""
    pasts = f'<a href="mailto:{KONTAKTS}">{PASTA_SVG}{KONTAKTS}</a>' if KONTAKTS else ""
    return (f'<div class="kj"><div class="kj-zim">{ripa}<div><span class="t2">ICE MATH</span><span class="t1">Hockey</span></div></div>{statuss}'
            f'<div class="kj-sa"><span>{sadalas_}</span>'
            f'<span><a href="{KANALA_SAITE}" target="_blank" rel="noopener noreferrer">{YT_SVG}@IceMathHockey</a>{pasts}</span></div>'
            f'<div class="kj-l1">Data: NHL, ESPN, Daily Faceoff &amp; Scouting The Refs · full update every morning at {h_:02d}:{m_:02d}</div>'
            f'{_kajenes_laiks()}'
            '<div class="kj-l3">For information only – statistical models, not a guarantee or betting advice. '
            'Independent project, not affiliated with the NHL, its teams or any fantasy platform.</div>'
            f'<div class="kj-l2"><span>© {pd.Timestamp.now(tz=da.LV_TZ).year} Ice Math Hockey</span>'
            f'<span><a class="kj-skats" role="button" tabindex="0">Desktop site</a></span>'      # (v1.1.83) tikai skārienekrāniem; skripts
            f'<span class="kj-v">{e(APP_VERSIJA)}</span></div></div>')


def _kajenes_laiks():
    """(v1.1.84) Kājenē: visi laiki lietotnē ir Rīgas laikā + pulkstenis; ja ierīcei cita laika josla – arī tās laiks (skripts)."""
    tagad_ = pd.Timestamp.now(tz=da.LV_TZ)
    off = int(tagad_.utcoffset().total_seconds() // 60)
    return (f'<div class="kj-l3"><span class="kj-tz" data-off="{off}">All times are Riga time (UTC{off // 60:+d}) · now '
            f'<b class="kj-tagad">{tagad_:%H:%M}</b><span class="kj-jusu" hidden></span></span></div>')


st.markdown(kajene_html(), unsafe_allow_html=True)
if st.query_params.get("i18n") == "1" and i18n.en():       # tulkojumu pārbaude: teksti, kam vēl nav angļu tulkojuma
    _tr_tr = i18n.trukstosie()
    with st.expander(f"i18n: {len(_tr_tr)} untranslated", expanded=True):
        st.code("\n".join(_tr_tr) or "–", language=None)
atminas_apkope()
if "fan_gist_velais" in globals():                         # (v1.1.164) lapa jau ir uzzīmēta – tagad drīkst gaidīt GitHub atbildi
    fan_gist_velais()

# ===== app.py beigas (ja šī rinda redzama GitHub failā, fails ir augšupielādēts pilnīgi) =====
