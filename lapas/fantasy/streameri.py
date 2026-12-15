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


# ---------------------------------------------------------------- (v1.1.122) šī vakara sākuma vārtsargi
def _fan_sakuma_rindas():
    """Spēļu diena (šodiena ET vai nākamā ar spēlēm) un tās spēles: [(sākums UTC, viesi, mājinieki)]."""
    k = KAL[["datums", "majas_komanda", "viesu_komanda", "sakuma_laiks_utc"]].copy() if KAL is not None and not KAL.empty else pd.DataFrame()
    if k.empty:
        return None, []
    k["t"] = pd.to_datetime(k["sakuma_laiks_utc"], utc=True, errors="coerce")
    k = k[k["t"] > pd.Timestamp.now(tz="UTC") - pd.Timedelta(hours=3)]
    if k.empty:
        return None, []
    k["d"] = k["t"].dt.tz_convert(FAN_ET).dt.date
    d0 = k["d"].min()
    x = k[k["d"] == d0].sort_values("t")
    return d0, [(r.t, str(r.viesu_komanda), str(r.majas_komanda)) for r in x.itertuples()]


def fan_sakuma_kopsavilkums():
    """(v1.1.123) Overview pogai: (dienas nosaukums, apstiprināti, vārtsargu skaits, pēdējās izmaiņas laiks Rīgā) vai None."""
    d0, speles = _fan_sakuma_rindas()
    if not speles:
        return None
    s = da.ielasit_tabulu("vartsargi_sakuma")
    apst, lk = 0, []
    if s is not None and not s.empty:
        s = s[pd.to_datetime(s["datums_et"], errors="coerce").dt.date == d0]
        apst = int(s.drop_duplicates("komanda", keep="last")["statuss"].astype(str).str.lower().str.startswith("confirm").sum())
        for v in s.get("statusa_laiks", pd.Series(dtype=str)).dropna():
            try:
                lk.append(pd.Timestamp(v).tz_convert(da.LV_TZ) if pd.Timestamp(v).tzinfo else pd.Timestamp(v).tz_localize("UTC").tz_convert(da.LV_TZ))
            except Exception:
                pass
    dien = "tonight" if d0 == fan_sodien() else f"{DN_EN[d0.weekday()]} {d0.day}"
    return dien, apst, 2 * len(speles), (max(lk).strftime("%H:%M") if lk else "")


def fan_sakuma_vartsargi_bloks():
    """Visu šī vakara spēļu sākuma vārtsargi: Daily Faceoff statuss (Confirmed / Likely / …) ar laiku; ja nav ziņu – mūsu prognoze pēc
    startu daļas. Atzīmes: tavs (sastāvā), FA (brīvs tavā līgā), pretinieka grūtība. Dati atjaunojas pirms spēlēm ik 30 min."""
    e = _html.escape
    d0, speles = _fan_sakuma_rindas()
    if not speles:
        return
    s = da.ielasit_tabulu("vartsargi_sakuma")
    info = {}
    if s is not None and not s.empty:
        s = s.copy()
        s["_d"] = pd.to_datetime(s["datums_et"], errors="coerce").dt.date
        for r in s[s["_d"] == d0].sort_values("ielade").itertuples():
            info[str(r.komanda)] = (str(r.vartsargs), str(r.statuss), str(getattr(r, "statusa_laiks", "") or ""))
    gb = _fan_vartsargi_bazi(VERSIJA)
    pec_v = {(str(r.name), str(r.team)): r for r in gb.itertuples()} if not gb.empty else {}
    prog = {}
    if not gb.empty:
        for t, g in gb.groupby("team"):
            r = g.sort_values("dala", ascending=False).iloc[0]
            prog[str(t)] = r
    mani = fan_mani_ids() if "fan_mani_ids" in globals() else set()
    aizn = fan_ligas_aiznemtie() if "fan_ligas_aiznemtie" in globals() else None

    def laiks(t_):
        try:
            return pd.Timestamp(t_).tz_convert(da.LV_TZ).strftime("%H:%M") if pd.Timestamp(t_).tzinfo else \
                pd.Timestamp(t_).tz_localize("UTC").tz_convert(da.LV_TZ).strftime("%H:%M")
        except Exception:
            return ""

    def suna(kom, pret):
        i_ = info.get(kom)
        if i_:
            vards, stt, sl = i_
            stl = stt.lower()
            kl, tx = ("ok", "✓ Confirmed") if stl.startswith("confirm") else (("lk", stt) if ("likely" in stl or "expected" in stl) else ("un", stt))
            lk = laiks(sl) if sl and sl != "nan" else ""
        else:
            r_ = prog.get(kom)
            if r_ is None:
                return '<span class="fn-tuks">–</span>'
            vards, kl, tx, lk = str(r_["name"]), "pr", f"Projected · {float(r_['dala']) * 100:.0f}% of starts", ""
        r_ = pec_v.get((vards, kom))
        pid = int(r_.pid) if r_ is not None else None
        nos = fan_vartsarga_saite(pid, vards, "goalie-streams") if pid else e(vards)
        zim = ""
        if pid and pid in mani:
            zim = '<span class="fn-sgz tavs">yours</span>'
        elif pid and aizn is not None and pid not in aizn:
            zim = '<span class="fn-sgz fa">FA</span>'
        elif pid and aizn is None and r_ is not None and pd.notna(r_.rost):
            zim = f'<span class="fn-sgz">{r_.rost:.0f}% rost</span>'
        gr = {"z": "easy matchup", "s": "tough matchup"}.get(fan_pretinieka_klase(pret, True), "")
        return (f'<div class="fn-sg"><div class="fn-sg-n"><b>{nos}</b>{zim}</div>'
                f'<small><span class="fn-sgs {kl}">{e(tx)}</span>{" · " + e(lk) if lk else ""}{" · " + gr if gr else ""}</small></div>')
    apst = sum(1 for k_ in info.values() if k_[1].lower().startswith("confirm"))
    vis = 2 * len(speles)
    lk_ = [laiks(v[2]) for v in info.values() if v[2] and v[2] != "nan"]
    rindas = "".join(
        f'<tr><td class="l"><b>{laiks(t_)}</b><small>{fan_logo(v)}{e(v)} @<br>{fan_logo(m)}{e(m)}</small></td>'
        f'<td class="l">{suna(v, m)}</td><td class="l">{suna(m, v)}</td></tr>' for t_, v, m in speles)
    dien = "Tonight" if d0 == fan_sodien() else f"{DN_EN[d0.weekday()]} {d0.day}"
    st.markdown(f'<div class="fn-sar-v">Starting goalies · {e(dien)} <span>· {apst} of {vis} confirmed'
                f'{" · updated " + max(lk_) if lk_ else ""}</span></div>'
                + fan_tabulas_ietvars(f'<thead><tr>{fan_th("Game", "l")}{fan_th("Away", "l")}{fan_th("Home", "l")}</tr></thead>'
                                      f'<tbody>{rindas}</tbody>', "fn-sgt")
                + '<div class="fn-piez">From Daily Faceoff, checked every 30 minutes before games – refresh the page for the latest. '
                  '✓ Confirmed – announced by the team or beat reporters; Likely – expected but not confirmed; Projected – no report yet, '
                  'our guess from his share of the team\'s last 10 starts. <b>yours</b> – on your roster, <b>FA</b> – free agent in your '
                  'league. Times – Riga.</div>', unsafe_allow_html=True)
    st.markdown('<div style="height:16px"></div>', unsafe_allow_html=True)


def lapa_fan_vartsargi():
    e = _html.escape
    fan_galva("Goalie streams", "Tonight's starting goalies and goalies on waivers with the most projected starts – confirmed starters "
                                "update before games.")
    fan_karte_no_adreses()
    fan_sakuma_vartsargi_bloks()                                # (v1.1.122)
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
