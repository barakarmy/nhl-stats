# NHL stats – lapas/fantasy/streameri.py: Streamers /streamers un Goalie streams /goalie-streams (kopš v1.1.78; tā pati loģika kā Shorts video).
# Streamers: brīvie spēlētāji ar visvairāk spēlēm (atlikušajās dienās) un vieglām naktīm; prognoze = FP/G (30 d) × spēles.
# Goalie streams: prognozētie starti – apstiprināts sākuma vārtsargs (Daily Faceoff) = 1, citādi startu daļa komandas pēdējās 10 spēlēs.
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.


def _fan_ned_izvele(key):
    v = izvele("Week", ["This week", "Next week"], default="This week", key=key)
    return 0 if v == "This week" else 1


def lapa_fan_streamers():
    e = _html.escape
    fan_galva("Streamers", "Free agents with the most games and the softest opponents – pick up for a few days, then drop.")
    fan_karte_no_adreses()
    df = fan_speletaji()
    if df.empty:
        st.info("Fantasy data is not available yet.")
        return
    c = st.columns([1, 1.5, 1], gap="small")
    with c[0]:
        nob = _fan_ned_izvele("fan_s_ned")
    with c[1]:
        poz = izvele("Position", ["All", "F", "D"], default="All", key="fan_s_poz")
    with c[2], st.container(horizontal=True, gap="small", key="fn_popi"):
        fan_punktu_poga()
        with fan_filtri(f'≤ {st.session_state.get("fan_s_rost", 40)}% rostered'):
            max_rost = st.number_input("Max rostered %", 0, 100, 40, 5, key="fan_s_rost")
            if fan_ligas_aiznemtie() is not None:
                st.toggle("Only free agents in my ESPN league", True, key="fan_ligas_fa")
    x = fan_streameri(df, nob, max_rost)
    if poz == "F":
        x = x[x["pos"].isin(["C", "L", "R"])]
    elif poz == "D":
        x = x[x["pos"] == "D"]
    x = x.head(40)
    ned = fan_nedela(nob)
    st.markdown(fan_nedelas_kartites(None, ned), unsafe_allow_html=True)
    st.markdown('<div style="height:10px"></div>', unsafe_allow_html=True)

    def gp(r):
        v = int(r["wk"])
        return f'<span class="fn-pl {"cy" if v >= 4 else ""}">{v}</span>'
    kol = [("Player", lambda r: fan_speletajs_suna(r, "streamers", ar_rost=False), "l"),
           ("Rost %", lambda r: fan_sk(r["rostered"], "{:.0f}"), ""),
           ("Games", gp, "c"),
           ("Light", lambda r: str(int(r.get("wk_viegl") or 0)), "c"),
           ("Opponents", lambda r: fan_pretinieki_html(r["team"], ned), "l"),
           ("FP/G 30d", lambda r: fan_sk(r["l30_fp"]), "fp"),
           ("FP/G 14d", lambda r: fan_sk(r["l14_fp"]), ""),
           ("TOI", lambda r: fan_sk(r["l30_toi_gp"], "{:.1f}"), ""),
           ("Proj pts", lambda r: fan_sk(r["proj"], "{:.1f}"), "b")]
    if x.empty:
        st.markdown('<div class="fn-k fn-tuks">No games left this week – switch to Next week.</div>', unsafe_allow_html=True)
    else:
        st.markdown(fan_tabula([r for _, r in x.iterrows()], kol), unsafe_allow_html=True)
    st.markdown(f'<div class="fn-piez">{e(fan_svaigums())}. Games – {"games left this week" if nob == 0 else "games next week"}; '
                'Light – games on light nights (≤ 7 games, green underline), when most fantasy teams have open slots; '
                'opponent colour: green – allows many goals, red – allows few. Proj pts = FP/G (30 days) × games.</div>', unsafe_allow_html=True)


def lapa_fan_vartsargi():
    e = _html.escape
    fan_galva("Goalie streams", "Goalies on waivers with the most projected starts – confirmed starters update before games.")
    fan_karte_no_adreses()
    c = st.columns([1, 1.5, 1], gap="small")
    with c[0]:
        nob = _fan_ned_izvele("fan_g_ned")
    with c[2]:
        with fan_filtri(f'≤ {st.session_state.get("fan_g_rost", 50)}% · {st.session_state.get("fan_g_gs", 4)}+ starts'):
            max_rost = st.number_input("Max rostered %", 0, 100, 50, 5, key="fan_g_rost")
            min_gs = st.number_input("Min starts (season)", 0, 60, 4, 1, key="fan_g_gs")
    g = fan_vartsargi(nob)
    if g.empty:
        st.info("Goalie data is not available yet.")
        return
    g = g[(g["rost"].fillna(0) <= max_rost) & (g["gs"] >= min_gs) & (g["trauma"] == "ACTIVE") & (g["wk"] > 0)]
    g = g.sort_values(["proj", "sv"], ascending=False).head(30)
    ned = fan_nedela(nob)

    def sp(r):
        return (f'<div class="fn-pc">{fan_foto(r["pid"], r["team"])}<div class="fn-nm"><b>{fan_vartsarga_saite(r["pid"], r["name"], "goalie-streams")}</b>'
                f'<small>{fan_logo(r["team"])}{e(r["team"])} · G</small></div></div>')

    def proj(r):
        a = int(r["apst"])
        return f'{r["proj"]:.1f}'                                    # (v1.1.121) apstiprinātie starti – ✓ pretinieku čipos
    kol = [("Goalie", sp, "l"),
           ("Rost %", lambda r: fan_sk(r["rost"], "{:.0f}"), ""),
           ("Proj starts", proj, "b"),
           ("Team games", lambda r: str(int(r["wk"])), "c"),
           ("Start share", lambda r: f'{r["dala"] * 100:.0f}%', ""),
           ("Opponents", lambda r: fan_pretinieki_html(r["team"], ned, vartsargam=True, vartsarga_vards=r["name"]), "l"),
           ("GS", lambda r: str(int(r["gs"])), ""),
           ("W", lambda r: str(int(r["w"])), ""),
           ("SV %", lambda r: fan_sk(r["sv"], "{:.3f}"), ""),
           ("GAA", lambda r: fan_sk(r["gaa"], "{:.2f}"), ""),
           ("SO", lambda r: str(int(r["so"])), "")]
    if g.empty:
        st.markdown('<div class="fn-k fn-tuks">No goalies match these filters.</div>', unsafe_allow_html=True)
    else:
        st.markdown(fan_tabula([r for _, r in g.iterrows()], kol), unsafe_allow_html=True)
    st.markdown('<div class="fn-piez">Proj starts – confirmed starter (Daily Faceoff) counts as 1 start (✓ and a green frame on that game), '
                'another confirmed goalie as 0 (game crossed out); '
                'otherwise the goalie\'s share of his team\'s last 10 starts. Opponent colour: green – scores few goals, red – scores many. '
                'Rostered % from ESPN, updated every morning.</div>', unsafe_allow_html=True)
