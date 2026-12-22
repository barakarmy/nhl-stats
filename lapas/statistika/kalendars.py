# NHL stats – lapas/kalendars.py: lapa Schedule.
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

# ============================================================================
# LAPA: KALENDĀRS
# ============================================================================
KAL_CMP_IK = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" '
              'aria-hidden="true"><path d="M7 4 3 8l4 4M3 8h14M17 20l4-4-4-4M21 16H7"/></svg>')


def _kal_laiks(t, h, v, gid):
    """
    Kalendāra laika šūna (kopš v1.1.63): saite uz komandu salīdzinājumu (mājinieki pa kreisi) ar mazu ⇄ ikonu.
    Kopš v1.1.65 pieskārienu pārtver skripts (kalCmp) un nospiež slēpto pogu kals_<spēle> – salīdzinājums atveras tajā pašā cilnē
    bez lapas pārlādes. Saite paliek kā rezerve (jaunā cilnē): target="_self" Streamlit Cloud iframe izraisīja pāradresācijas cilpu.
    """
    e = _html.escape
    tit = e(T("Compare teams: {} @ {}", da.pilns_nosaukums(v), da.pilns_nosaukums(h)))
    return HtmlSuna(f'<span class="fb kal-t"><a class="kal-cmp" href="{e(iekseja_saite("compare", teams=f"{h}-{v}"))}" target="_blank" rel="noopener" '
                    f'data-kal="{int(gid)}" title="{tit}"><span>{t:%H:%M}</span>{KAL_CMP_IK}</a></span>')


def _kal_komanda(k):
    """Kalendāra komandas šūna: datorā pilns nosaukums ar saīsinājumu, telefonā logo + saīsinājums."""
    e = _html.escape
    return HtmlSuna(f'<span class="fb kal-k"><img class="tb-logo kal-lg" src="{e(da.logo_url(k))}" alt="">'
                    f'<span class="kal-n">{e(komandas_etikete(k))}</span><span class="kal-a">{e(k)}</span></span>')


def lapa_kalendars():
    lapas_virsraksts("schedule")
    if KAL is None:
        st.warning("Schedule file 'sezonas/nhl_kalendars.csv' not found (run kalendars.py).")
        return
    try:
        _ts = _planotie_ar_statusu(VERSIJA)[1]
        _parb = _ts["parbaudits"]                                                                # pārbaudes brīdis (None – pirmā pārbaude vēl notiek)
        if _ts["gaida"] and _parb is None:
            st.caption("Checking tonight's referees right now – reopen the page in a few seconds to see them.")
        elif _parb is not None:
            st.caption(f"Tiesneši pārbaudīti {_parb:%d.%m. %H:%M}"
                       + (f" · ⚠️ {_ts['kluda']}" if _ts.get("kluda") else "")
                       + f". Nākamā pārbaude: {_parb + timedelta(minutes=3 if _ts.get('kluda') else 10):%H:%M}.")
    except Exception:
        pass
    c1, _ = st.columns([1, 2])
    dienas = c1.slider("How many days ahead", 1, 14, key=filtra_nokl("kal_dienas", 5))
    sodien = da.sodien_lv()
    d = KAL["datums_lv"].dt.date
    x = KAL[(d >= sodien) & (d <= sodien + timedelta(days=dienas))]
    x = x[x["sakums_lv"] > pd.Timestamp.now(tz=da.LV_TZ) - pd.Timedelta(hours=2, minutes=30)]      # 2 h 30 min pēc sākuma spēle pazūd
    if x.empty:
        st.info("No games in this period.")
        return
    for n_dienas, (dat, grupa) in enumerate(x.groupby(x["datums_lv"].dt.date)):
        with st.container(border=True, key=f"rmb_kal_{dat:%Y%m%d}"):
            st.markdown(f"**{da.DIENAS[dat.weekday()]}, {dat:%d.%m.%Y}** · {len(grupa)} spēles")
            plan = ielasit_planotos(VERSIJA)
            ties_txt = []
            for gid in grupa["game_id"]:
                vardi = da.planotie_vardi(plan, gid)
                ties_txt.append(", ".join(vardi) if vardi else "TBD")
            tab = pd.DataFrame({                              # kopš v1.1.63: uzspiežot uz laika – salīdzinājums (mājinieki pa kreisi), visām spēlēm
                "Laiks (Rīga)": [_kal_laiks(t, h, v, g_) for t, h, v, g_ in zip(grupa["sakums_lv"], grupa["majas_komanda"], grupa["viesu_komanda"],
                                                                                grupa["game_id"])],
                "Viesi": [_kal_komanda(k) for k in grupa["viesu_komanda"]],
                "Mājinieki": [_kal_komanda(k) for k in grupa["majas_komanda"]],
                "Galvenie tiesneši": [HtmlSuna(f'<span class="fb kal-r"><span class="kal-rl">{_html.escape(T("Tiesneši"))}:</span>'
                                               f'<span>{_html.escape(T(x))}</span></span>') for x in ties_txt]})
            rtabula_bez_kartosanas(tab, hide_index=True, width="stretch")
            salid = None
            with st.container(key=f"kal_slept_{dat:%Y%m%d}"):      # kopš v1.1.65: neredzamas pogas – pieskāriens laikam tās nospiež (kalCmp)
                for h, v, g_ in zip(grupa["majas_komanda"], grupa["viesu_komanda"], grupa["game_id"]):
                    if st.button("⇄", key=f"kals_{int(g_)}"):
                        salid = (h, v)
            if salid and _lapa_pec_nosaukuma("Salīdzināt komandas") is not None:
                _sl_salidzinat(*salid)
                st.switch_page(_lapa_pec_nosaukuma("Salīdzināt komandas"))
