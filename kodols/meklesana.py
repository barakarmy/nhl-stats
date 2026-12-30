# NHL stats – kodols/meklesana.py: meklētājs joslā (lupa) – spēlētāji, vārtsargi, tiesneši, komandas (kopš v1.1.67; v1.1.75 – iznests no lapas/profili.py).
# Meklētājs ved uz statistikas sadaļas lapām, tāpēc josla to rāda tikai tad, ja sadaļa "statistics" ir ieslēgta.
# Kopš v1.1.76/77 lupa redzama tikai sadaļās MEKLESANAS_SADALAS – tagad tikai Statistics (visas statistikas lapas un kartītes).
# Pamatlapā (/), Predictions un Fantasy lupas nav. Fantasy vēlāk saņems savu meklētāju, kas meklē tikai Fantasy lapās un apakšlapās
# (tad: "fantasy" šeit + savs indekss / pārejas pēc sadaļas mekl_indekss / _mekl_iet).
MEKLESANAS_SADALAS = {"statistics"}

# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.


# ---- no lapas/profili.py ----

POZ_EN = {"C": "Center", "L": "Left wing", "R": "Right wing", "D": "Defenseman", "G": "Goalie"}


@st.cache_data(show_spinner=False, max_entries=2)
def mekl_indekss(versija):
    """Meklētāja saraksts (JSON): [veids, atslēga, vārds, apraksts, komanda, svars] – spēlētāji, vārtsargi, tiesneši, komandas."""
    it, g_ids = [], set()
    vg = _ielasit_papildu_visu("vartsargi", versija)
    if vg is not None and not vg.empty:
        v = vg[vg["toi"].map(da.toi_minutes) > 0].sort_values(["datums", "game_id"])
        for pid, g in v.groupby("playerId"):
            r = g.iloc[-1]
            g_ids.add(int(pid))
            it.append(["g", str(int(pid)), str(r["vards"]), f"Goalie · {r['team']}", str(r["team"]), 50 + int(g["game_id"].nunique()) * 3])
    sk = _ielasit_papildu_visu("speletaji", versija)
    if sk is not None and not sk.empty:
        for pid, g in sk.sort_values(["datums", "game_id"]).groupby("playerId"):
            if int(pid) in g_ids:
                continue
            r = g.iloc[-1]
            it.append(["p", str(int(pid)), str(r["vards"]), f"{POZ_EN.get(str(r['pozicija']), str(r['pozicija']))} · {r['team']}",
                       str(r["team"]), int(g["points"].sum()) * 2 + int(g["game_id"].nunique())])
    try:
        cur = ielasit_tiesnesus(versija)[0]
    except Exception:
        cur = None
    if cur is not None and not cur.empty:
        rr = cur[cur["loma"] == "referee"]
        for vards, g in rr.groupby("vards"):
            n_ = int(g["game_id"].nunique())
            it.append(["r", str(vards), str(vards), f"Referee · {n_} games this season", "", 20 + n_])
    for k in sorted(da.KOMANDAS):
        it.append(["t", k, da.pilns_nosaukums(k), f"Team · {k}", k, 1000])
    logo = {k: da.logo_url(k) for k in da.KOMANDAS}
    return json.dumps({"i": it, "l": logo}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def _mekl_cb():
    """Slēptais lauks: skripts ieraksta "p:8478402|laiks" → pēc šīs izpildes – pāreja uz profilu."""
    v = str(st.session_state.get("mekl_cel") or "")
    st.session_state["mekl_cel"] = ""
    v = v.split("|", 1)[0].strip()
    if v:
        st.session_state["_mekl_uz"] = v


# (v1.1.111) lapas meklētāji ar vairākiem spēlētājiem: session_state atslēga → izsaucamā funkcija pēc izmaiņas (vai None)
MEKL_SARAKSTI = {"fan_man_sar": "_fan_manual_maina", "fan_tr_a": None, "fan_tr_b": None,
                 "fan_pret_sar": "_fan_pret_maina"}


def _mekl_iet(v):
    t_, _, k = v.partition(":")
    if t_ == "h":                                             # (v1.1.164) Action feed: paslēpt uzdevumu ("+…"), atsaukt ("-…"), rādīt / aizvērt paslēptos ("*1" / "*0")
        st.session_state["_fan_slept_req"] = k                # izpilda Fantasy lapa, kad iestatījumi ir nolasīti (fan_slept_izpildit)
        return
    if t_ == "n":                                             # (v1.1.187) ziņas telefonā: "n:+<telefons>", "n:-<zīme>", "n:t<zīme>"
        st.session_state["_fan_zin_req"] = k                  # izpilda Fantasy lapa (fan_zin_izpildit)
        return
    if t_ == "s":                                             # "s:<atslēga>:+<id>" / "s:<atslēga>:-<id>"
        atsl, _, r_ = k.partition(":")
        if atsl in MEKL_SARAKSTI and r_[:1] in "+-" and r_[1:].isdigit():
            baze = st.session_state.get(atsl)
            if not baze and atsl == "fan_man_sar" and "fan_iest" in globals():       # saglabātais sastāvs (ja lauks vēl nav ielasīts)
                baze = fan_iest().get("manual") or []
            if not baze and atsl == "fan_pret_sar" and "fan_iest" in globals():      # (v1.1.131) pretinieka sastāvs
                baze = fan_iest().get("pret") or []
            sar, v_ = [int(x) for x in (baze or [])], int(r_[1:])
            sar = (sar + [v_]) if r_[0] == "+" and v_ not in sar else [x for x in sar if x != v_] if r_[0] == "-" else sar
            st.session_state[atsl] = sar
            f_ = MEKL_SARAKSTI[atsl]
            if f_ and f_ in globals():
                globals()[f_]()
        return
    if t_ in ("p", "g") and k.isdigit():
        st.switch_page(PROFILS_SP, query_params={"id": k})
    elif t_ == "r" and k:
        st.switch_page(PROFILS_TS, query_params={"n": k})
    elif t_ == "t" and k in da.KOMANDAS:
        st.session_state.pop("kom_qp_apstradats", None)
        lp_ = _lapa_pec_nosaukuma("Komandas statistika")
        if lp_ is not None:
            st.switch_page(lp_, query_params={"team": k})
    elif t_ == "u" and k:                                     # kopš v1.1.78: jebkura lapa pēc adreses, piem. "u:waivers?p=8478402"
        from urllib.parse import parse_qsl
        url, _, qs = k.partition("?")
        lp_ = lapa_pec_url(url)
        if lp_ is not None:
            q_ = dict(parse_qsl(qs))
            # (v1.1.161) vienreizējie parametri (TRY, līga) – bez adreses: katra adreses maiņa pārlūka vēsturē bija savs ieraksts, un
            # "Atpakaļ" vajadzēja spiest 3–4 reizes
            st.session_state["_nav_mirkla"] = {a: q_.pop(a) for a in NAV_MIRKLA if a in q_}
            if not q_ and not len(st.query_params) and getattr(globals().get("lapas"), "url_path", None) == lp_.url_path:
                return                                        # tā pati lapa – parametrus apstrādā tā pati izpilde
            st.switch_page(lp_, query_params=q_)
    elif t_ == "c" and k.count("-") == 1:
        st.session_state.pop("sl_qp_apstradats", None)
        lp_ = _lapa_pec_nosaukuma("Salīdzināt komandas")
        if lp_ is not None:
            st.switch_page(lp_, query_params={"teams": k})


def meklesana_josla(ar_datiem=True):
    """Augšējā joslā: slēptais lauks pārejām (navIet; kopš v1.1.78 – visās lapās) un meklētāja dati (window.__nhlMekl – tikai ar lupu)."""
    import streamlit.components.v1 as components
    with st.container(key="mekl_slept"):
        st.text_input("search", key="mekl_cel", on_change=_mekl_cb, label_visibility="collapsed")
        if ar_datiem:
            try:
                components.html(f"<script>window.parent.__nhlMekl = {mekl_indekss((_statistikas_v(), _faila_v("tiesnesi")))};</script>", height=0)
            except Exception:
                pass
    uz = st.session_state.pop("_mekl_uz", None)
    if uz:
        filtrus_paturet()                                     # (v1.1.162) pāreja pārtrauc šo izpildi, pirms lapa uzzīmē savus filtrus – citādi tie pazustu
        _mekl_iet(uz)


MEKL_POGA_HTML = ('<span class="mekl"><span class="mekl-poga" role="button" tabindex="0" aria-label="Search">'
                  '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/>'
                  '<path d="m20 20-3.5-3.5"/></svg></span><span class="mekl-lauks"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
                  'stroke-width="2.2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>'
                  '<input class="mekl-in" type="search" placeholder="Search players, goalies, referees, teams" autocomplete="off" '
                  'autocorrect="off" autocapitalize="off" spellcheck="false" enterkeyhint="go" aria-label="Search">'
                  '<span class="mekl-x" role="button" tabindex="0" aria-label="Close">×</span></span>'
                  '<span class="mekl-sar" role="listbox"></span></span>')
