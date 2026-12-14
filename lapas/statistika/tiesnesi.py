# NHL stats – lapas/tiesnesi.py: lapa Referees.
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

# ============================================================================
# LAPA: TIESNEŠI
# ============================================================================
def lapa_tiesnesi():
    lapas_virsraksts("referees")
    cur, prev, info = ielasit_tiesnesus(VERSIJA)
    if info:
        st.warning(info)
    if cur is None and prev is None:
        st.info("Tiesnešu dati vēl nav pieejami. Tie parādīsies pēc nākamās datu atjaunināšanas "
                "(sezonas/tiesnesi.csv); iepriekšējo sezonu dati – sezonas/vesture/<sezona>/tiesnesi.csv.")
        return
    db_sez = da.vestures_sezonas()
    db_txt = ", ".join(f"{s_[:4]}/{s_[6:]}" for s_ in db_sez) if db_sez else "nav"

    with st.expander("Calculation settings", expanded=False):
        c1, c2 = st.columns(2)
        w_prev = c1.slider("DB svars (%)", 0, 100, 60, 5, key="ti_w",
                           help=f"DB = iepriekšējās sezonas kopā ({db_txt})") / 100
        k = c2.slider("League average adjustment K (games)", 0, 30, 10, key="ti_k")
        st.caption(f"Kombinētais rādītājs = {w_prev:.0%} × DB ({db_txt}) + {1 - w_prev:.0%} × šī sezona. "
                   f"Katra sezonas komponente tiek pievilkta pie līgas vidējā, kas vienāds ar {k} spēlēm: "
                   "jaunam tiesnesim vai ar maz spēlēm rādītājs ir tuvu līgas vidējam.")

    tab, liga = da.tiesnesu_apkopojums(cur, prev, w_prev=w_prev, k=k)
    if tab.empty:
        st.info("No referee data.")
        return
    if prev is None:
        st.caption("Iepriekšējo sezonu dati (sezonas/vesture/<sezona>/tiesnesi.csv) nav atrasti, tāpēc tiek lietota tikai šī sezona.")

    m = st.columns(4)
    m[0].metric("League average this season", fmt(liga["t"]["kopa"]), border=True)
    m[1].metric("League average DB", f"{liga['p']['kopa']:.2f}" if pd.notna(liga["p"]["kopa"]) else "–", border=True,
                help=f"Iepriekšējās sezonas kopā: {db_txt}")
    m[2].metric("Referees in the database", len(tab), border=True)
    m[3].metric("Games with referees this season",
                0 if cur is None else int(cur.loc[cur["loma"] == "referee", "game_id"].nunique()), border=True)

    t_tab, t_rez, t_spele = st.tabs(["Tiesnešu tabula", "Gaidāmie noraidījumi spēlei", "Tiesneša spēles"])
    with t_tab:
        min_sp = st.slider("Show referees with at least this many games (this season + DB combined)", 0, 150, 0, key="ti_min")
        t = tab[(tab["GP_t"] + tab["GP_p"]) >= min_sp].sort_values("kopa", ascending=False).reset_index(drop=True)
        vis = pd.DataFrame({
            "Tiesnesis": [HtmlSuna(f'<span class="fb">{nav_saite("r", v_, v_)}</span>') for v_ in t["vards"]], "Spēles šosezon": t["GP_t"], "Spēles DB": t["GP_p"],
            "Noraid. vid. šosezon": t["kopa_t"], "Noraid. vid. DB": t["kopa_p"],
            "Kombinētais": t["kopa"], "Pret līgu": t["kopa_vs_liga"],
            "Mājas komanda": t["majas"], "Viesu komanda": t["viesi"], "Dati": t["dati"]})
        fm = st.column_config.NumberColumn(format="%.2f")
        rtabula(vis, hide_index=True, width="stretch",
                     height=min(900, 35 * (len(vis) + 1) + 3),
                     column_config={"Noraid. vid. šosezon": fm, "Noraid. vid. DB": fm, "Kombinētais": fm,
                                    "Mājas komanda": fm, "Viesu komanda": fm,
                                    "Pret līgu": st.column_config.NumberColumn(format="%+.2f")},
                     paskaidr={"Spēles DB": f"Spēles iepriekšējās sezonās kopā ({db_txt})",
                               "Noraid. vid. šosezon": "Average penalties per game this season (both teams combined)",
                               "Noraid. vid. DB": f"Vidēji noraidījumi spēlē iepriekšējās sezonās kopā ({db_txt})",
                               "Kombinētais": "Average of this season and DB, pulled toward the league average (see Calculation settings)",
                               "Pret līgu": "Combined minus league average: + = more penalties than average",
                               "Mājas komanda": "Combined penalties per game for the home team",
                               "Viesu komanda": "Combined penalties per game for the away team",
                               "Dati": "Number of games (this season + DB): Low < 8 games, Medium 8–19, OK 20+"})
        st.caption("Noraidījumi = abu komandu minor sodu skaits spēles pamatlaikā (dubultais minor = 2; bez major, 10 min disciplinārajiem un kautiņiem), "
                   f"ko pieskaita katram spēles tiesnesim. DB = iepriekšējās sezonas kopā ({db_txt}).")

    with t_rez:
        vardi = tab["vards"].dropna().sort_values().tolist()
        izv = st.multiselect("Game referees (usually two)", vardi, max_selections=3, key="ti_izv")
        pr = da.tiesnesu_prognoze(tab, liga, izv)
        if not izv:
            st.caption("No referee selected, so the league combined average is shown.")
        c = st.columns(3)
        c[0].metric("Total penalties per game", f"{pr['kopa']:.2f}", f"{pr['kopa'] - liga['blend']['kopa']:+.2f} pret līgu",
                    border=True)
        c[1].metric("Home team", f"{pr['majas']:.2f}", border=True)
        c[2].metric("Away team", f"{pr['viesi']:.2f}", border=True)
        c = st.columns(3)
        for i, per in enumerate(("p1", "p2", "p3")):
            c[i].metric(f"{i + 1}. periodā", f"{pr[per]:.2f}", f"{pr[per] - liga['blend'][per]:+.2f} pret līgu", border=True)
        st.caption("This value can later be fed to the model (da.tiesnesu_prognoze) to adjust the penalty prediction.")

    with t_spele:
        if cur is None:
            st.info("No referee games this season yet.")
        else:
            vards = st.selectbox("Tiesnesis", sorted(cur.loc[cur["loma"] == "referee", "vards"].unique()), key="ti_sel")
            sp = da.tiesnesu_speles(cur, vards)
            rtabula(pd.DataFrame({
                "Datums": [i18n.datums(x_, "%d.%m.%Y") for x_ in pd.to_datetime(sp["datums"])],
                "Spēle": sp["away_team"] + " @ " + sp["home_team"],
                "Noraid. mājas": sp["pen_home"], "Noraid. viesi": sp["pen_away"], "Kopā": sp["pen_total"],
                "PIM min": sp["pim_home"] + sp["pim_away"]}), hide_index=True, width="stretch")

