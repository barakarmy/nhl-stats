# NHL stats – lapas/statistika/speletaji.py: lapa Players.
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

# ============================================================================
# LAPA: SPĒLĒTĀJI
# ============================================================================
def lapa_speletaji():  # noqa: C901
    lapas_virsraksts("players")
    sk = ielasit_papildu("speletaji", VERSIJA)
    vg = ielasit_papildu("vartsargi", VERSIJA)
    if sk is None and vg is None:
        st.info("Player data (sezonas/speletaji.csv and sezonas/vartsargi.csv) is not available yet.")
        return
    if st.session_state.get("_lapa_iepr") != "players":                        # (v1.1.162) atgriežoties no vārtsarga lapas – cilne Goalies
        st.session_state["_sp_cilne"] = T("Vārtsargi") if st.session_state.get("_lapa_iepr") == "player" and st.session_state.get("_pf_vartsargs") else None
    t_lauk, t_vart = st.tabs(["Laukuma spēlētāji", "Vārtsargi"], default=st.session_state.get("_sp_cilne"))
    komandas = ["Visas komandas"] + sorted(da.KOMANDAS)
    with t_lauk:
        L = da.speletaju_lideri(sk)
        if L.empty:
            st.info("Nav datu.")
        else:
            c1, c2, c3 = st.columns(3)
            kom = c1.selectbox("Komanda", komandas, key="sp_kom",
                               format_func=lambda x: x if x == "Visas komandas" else komandas_etikete(x))
            kartot = c2.selectbox("Sort by", ["P", "G", "A", "SOG", "PM", "PIM", "HIT", "BLK", "PPG", "TOI", "P_sp"],
                                  key="sp_kart")
            poz = c3.selectbox("Position", ["Visas", "Uzbrucēji", "Aizsargi"], key="sp_poz")
            if kom != "Visas komandas":
                L = L[L["Komanda"] == kom]
            if poz == "Uzbrucēji":
                L = L[L["Poz"].isin(["C", "L", "R", "W"])]
            elif poz == "Aizsargi":
                L = L[L["Poz"] == "D"]
            atsl_ = list(dict.fromkeys([kartot, "P", "G", "GP"]))                   # vienādiem: vairāk punktu, vārtu; mazāk spēļu
            L = L.sort_values(atsl_, ascending=[c_ == "GP" and c_ != kartot for c_ in atsl_], kind="stable").head(60).copy()
            L["Speletajs"] = [HtmlSuna(f'<span class="fb">{nav_saite("p", int(p_), n_)}</span>')      # kopš v1.1.67 – saite uz profilu
                              for p_, n_ in zip(L["playerId"], L["Speletajs"])]
            L["Komanda"] = L["Komanda"].map(da.logo_url)                       # komandas saīsinājuma vietā logotips
            L = L[[c for c in ["playerId", "Speletajs", "Komanda", "Poz", "GP", "G", "A", "P", "P_sp", "PM", "PIM", "SOG", "HIT", "BLK", "PPG", "TOI"]
                   if c in L.columns]]
            rtabula(L, hide_index=True, width="stretch", kartot=False,
                         column_config={"playerId": None, "Komanda": st.column_config.ImageColumn("TEAM", width="small"),
                                        "Poz": st.column_config.TextColumn("POS"),
                                        "TOI": st.column_config.NumberColumn("TOI AVG", format="%.1f"),
                                        "P_sp": st.column_config.NumberColumn("P AVG", format="%.2f")})
    with t_vart:
        G = da.vartsargu_lideri(vg)
        if G.empty:
            st.info("Nav datu.")
        else:
            c1, c2 = st.columns(2)
            kom = c1.selectbox("Komanda", komandas, key="vg_kom",
                               format_func=lambda x: x if x == "Visas komandas" else komandas_etikete(x))
            kart_opc = {"SV %": ("SVpct", False), "GAA": ("GAA", True), "W": ("W", False), "SHUTOUT": ("SHUT", False), "GP": ("GP", False),
                        "SA": ("SA", False), "SV": ("SV", False), "GA": ("GA", True), "TOI": ("TOI", False)}
            kart_v = c2.selectbox("Sort by", list(kart_opc), key="vg_kart")
            if kom != "Visas komandas":
                G = G[G["Komanda"] == kom]
            G = G.copy()
            G["SHUT"] = G["playerId"].map(fakti.shutouts(vg)).fillna(0).astype(int) if fakti is not None else 0
            kol_, aug_ = kart_opc[kart_v]
            G = G.sort_values([kol_, "GP"], ascending=[aug_, False]).rename(columns={"TOI": "TOI_kopa"})
            G["Komanda"] = G["Komanda"].map(da.logo_url)
            G["Vartsargs"] = [HtmlSuna(f'<span class="fb">{nav_saite("g", int(p_), n_)}</span>') for p_, n_ in zip(G["playerId"], G["Vartsargs"])]
            G = G[[c for c in ["playerId", "Vartsargs", "Komanda", "GP", "GS", "W", "SA", "SV", "GA", "GAA", "SVpct", "SHUT", "TOI_kopa"] if c in G.columns]]
            rtabula(G, hide_index=True, width="stretch", kartot=False,
                         paskaidr={"SHUTOUT": "Shutouts: no goals allowed while playing the whole game alone (a shootout loss counts too, as in the NHL)"},
                         column_config={"playerId": None, "Komanda": st.column_config.ImageColumn("TEAM", width="small"),
                                        "SVpct": st.column_config.NumberColumn("SV %", format="%.1f"),
                                        "GAA": st.column_config.NumberColumn("GAA", format="%.2f"),
                                        "SHUT": st.column_config.NumberColumn("SHUTOUT", format="%d"),
                                        "TOI_kopa": st.column_config.NumberColumn("TOI", format="%.0f")})
