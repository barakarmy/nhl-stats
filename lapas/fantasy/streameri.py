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
    c = st.columns([1, 1, 1.5], gap="small")
    with c[0]:
        nob = _fan_ned_izvele("fan_s_ned")
    with c[1]:
        poz = izvele("Position", ["All", "F", "D"], default="All", key="fan_s_poz")
    with c[2], st.container(horizontal=True, gap="small", key="fn_popi"):
        fan_punktu_poga()
        liga_fa = fan_ligas_aiznemtie() is not None and st.session_state.get("fan_ligas_fa", True)    # (v1.1.145)
        with fan_filtri("Free in your league" if liga_fa else f'≤ {st.session_state.get("fan_s_rost", 40)}% rostered'):
            max_rost = st.number_input("Max rostered %", 0, 100, step=5, key=filtra_nokl("fan_s_rost", 40))
            if fan_ligas_aiznemtie() is not None:
                st.toggle(f"Only free agents in my {fan_platformas_nos(fan_iest().get('avots'))} league", key=filtra_nokl("fan_ligas_fa", True))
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
           ("FP/G", lambda r: fan_sk(r["fpx"]), "fp"),
           ("FP/G 30d", lambda r: fan_sk(r["l30_fp"]), ""),
           ("FP/G 14d", lambda r: fan_sk(r["l14_fp"]), ""),
           ("TOI", lambda r: fan_sk(r["l30_toi_gp"], "{:.1f}"), ""),
           ("Proj pts", lambda r: fan_sk(r["proj"], "{:.1f}"), "b")]
    if x.empty:
        st.markdown('<div class="fn-k fn-tuks">No games left this week – switch to Next week.</div>', unsafe_allow_html=True)
    else:
        st.markdown(fan_tabula([r for _, r in x.iterrows()], kol), unsafe_allow_html=True)
    st.markdown(fan_t(f'<div class="fn-piez">{e(fan_svaigums())}. Games – {"games left this week" if nob == 0 else "games next week"}; '
                'Light – games on light nights (≤ 7 games, green underline), when most fantasy teams have open slots; '
                'opponent colour: green – allows many goals, red – allows few; B2B – second game in two days; gold outline – our model expects 3.4+ goals. FP/G – projected per game (the same estimate as on My team); Proj pts = FP/G × games.</div>'), unsafe_allow_html=True)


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
    k = k[k["d"] >= fan_sodien()]                                      # (v1.1.160) pēc pusnakts (ET) – jau jaunā diena, lai gan pēdējā spēle vēl rit
    if k.empty:
        return None, []
    d0 = k["d"].min()
    x = k[k["d"] == d0].sort_values("t")
    return d0, [(r.t, str(r.viesu_komanda), str(r.majas_komanda)) for r in x.itertuples()]


def _fan_lv_laiks(t_):
    """(v1.1.141) Laiks Rīgā: šodien – "19:56", senāk – "19:56 · 16 h ago" (bez "yesterday"; ja tikai HH:MM, vakardienas
    apstiprinājums izskatītos kā laiks nākotnē)."""
    try:
        t = pd.Timestamp(t_)
        t = (t if t.tzinfo else t.tz_localize("UTC")).tz_convert(da.LV_TZ)
    except Exception:
        return ""
    tagad = pd.Timestamp.now(tz=da.LV_TZ)
    hm = t.strftime("%H:%M")
    if t.date() == tagad.date():
        return hm
    h = max(0, int((tagad - t).total_seconds() // 3600))
    return f"{hm} · {h} h ago" if h < 48 else f"{hm} · {h // 24} days ago"


def _fan_sakuma_dati():
    """(v1.1.125) Kopīgi dati tabulai un Overview kartītei: (diena, spēles, ieraksti pa komandām, apstiprināti, pēdējā pārbaude).
    Ieraksts: dict(kom, pret, vards, pid, kl, tx, lk, zim, gr, sakums)."""
    d0, speles = _fan_sakuma_rindas()
    if not speles:
        return None
    s = da.ielasit_tabulu("vartsargi_sakuma")
    info, parb = {}, ""
    if s is not None and not s.empty:
        s = s.copy()
        s["_d"] = pd.to_datetime(s["datums_et"], errors="coerce").dt.date
        s = s[s["_d"] == d0]
        for r in s.sort_values("ielade").itertuples():
            info[str(r.komanda)] = (_fan_vartsargu_vardi(VERSIJA).get(fan_vards_norm(r.vartsargs), str(r.vartsargs)), str(r.statuss), str(getattr(r, "statusa_laiks", "") or ""))
        if "ielade" in s and not s.empty:
            parb = _fan_lv_laiks(pd.to_datetime(s["ielade"], utc=True, errors="coerce").max())
    gb = _fan_vartsargi_bazi(VERSIJA)
    pec_v = {(str(r.name), str(r.team)): r for r in gb.itertuples()} if not gb.empty else {}
    pec_id = {int(r.pid): r for r in gb.itertuples()} if not gb.empty else {}
    plans = fan_startu_plans()                                              # (v1.1.160) mūsu prognoze: pēdējie starti, atpūta, B2B, traumas
    mani = fan_mani_ids() if "fan_mani_ids" in globals() else set()
    aizn = fan_ligas_aiznemtie() if "fan_ligas_aiznemtie" in globals() else None

    def ieraksts(kom, pret, t0):
        i_ = info.get(kom)
        if i_:
            vards, stt, sl = i_
            stl = stt.lower()
            kl, tx = ("ok", "✓ Confirmed") if stl.startswith("confirm") else (("lk", stt) if ("likely" in stl or "expected" in stl) else ("un", stt))
            lk = _fan_lv_laiks(sl) if sl and sl != "nan" else ""
        else:
            pp = {p_: q for p_, q in plans.get((kom, d0), {}).items() if p_ in pec_id}
            if not pp:
                return None
            pm = max(pp, key=pp.get)
            vards, kl, tx, lk = str(pec_id[pm].name), "pr", f"Projected · {pp[pm] * 100:.0f}%", ""
        r_ = pec_v.get((vards, kom))
        pid = int(r_.pid) if r_ is not None else None
        zim, rost = "", (float(r_.rost) if r_ is not None and pd.notna(r_.rost) else None)
        if pid and pid in mani:
            zim = "yours"
        elif pid and aizn is not None and pid not in aizn:
            zim = "FA"
        gr = {"z": "easy matchup", "s": "tough matchup"}.get(fan_pretinieka_klase(pret, True), "")
        return dict(kom=kom, pret=pret, vards=vards, pid=pid, kl=kl, tx=tx, lk=lk, zim=zim, gr=gr, rost=rost, sakums=t0, liga=aizn is not None)
    ier = {}
    for t_, v, m in speles:
        ier[v] = ieraksts(v, m, t_)
        ier[m] = ieraksts(m, v, t_)
    apst = sum(1 for k_ in ier.values() if k_ and k_["kl"] == "ok")            # (v1.1.159) tikai vēl nebeigušās spēles, kas ir tabulā
    return d0, speles, ier, apst, parb


def fan_sakuma_kopsavilkums():
    """(v1.1.123) Overview: (dienas nosaukums, apstiprināti, vārtsargu skaits, pēdējā pārbaude) vai None."""
    x = _fan_sakuma_dati()
    if not x:
        return None
    d0, speles, _, apst, parb = x
    dien = "tonight" if d0 == fan_sodien() else f"{DN_EN[d0.weekday()]} {d0.day}"
    return dien, apst, 2 * len(speles), parb


def fan_sakuma_overview_html():
    """(v1.1.125) Overview kartīte (variants C): "8 of 22 confirmed" + tikai tavi un brīvie (FA) vārtsargi, kas spēlē šovakar.
    Bez pieslēgtas līgas – apstiprinātie ar < 50% rostered. Visu spēļu tabula – Goalie streams lapā."""
    e = _html.escape
    x = _fan_sakuma_dati()
    if not x:
        return ""
    d0, speles, ier, apst, parb = x
    dien = "tonight" if d0 == fan_sodien() else f"{DN_EN[d0.weekday()]} {d0.day}"
    vis = [r for r in ier.values() if r]
    tavi = [r for r in vis if r["zim"] == "yours"]
    if vis and vis[0]["liga"]:
        citi = [r for r in vis if r["zim"] == "FA" and r["kl"] in ("ok", "lk")]
        citi_v = "Free agents"
    else:
        citi = [r for r in vis if r["kl"] == "ok" and r["zim"] != "yours" and (r["rost"] is None or r["rost"] < 50)]
        citi_v = "Confirmed, under 50% rostered"
    sv = {"ok": 0, "lk": 1}
    citi = sorted(citi, key=lambda r: (sv.get(r["kl"], 2), r["gr"] != "easy matchup", r["rost"] or 0))[:4]

    def rinda(r):
        nos = fan_vartsarga_saite(r["pid"], r["vards"], "fantasy") if r["pid"] else e(r["vards"])
        z = {"yours": '<span class="fn-sgz tavs">yours</span>', "FA": '<span class="fn-sgz fa">FA</span>'}.get(r["zim"], "")
        if not z and r["rost"] is not None:
            z = f'<span class="fn-sgz">{r["rost"]:.0f}% rost</span>'
        st_ = f'<span class="fn-sgs {r["kl"]}">{e(r["tx"] if r["kl"] != "pr" else "Projected")}</span>{" · " + e(r["lk"]) if r["lk"] and r["kl"] == "ok" else ""}'
        return (f'<div class="fn-sgo-r"><div class="n">{fan_logo(r["kom"])}<b>{nos}</b>{z}</div>'
                f'<small>vs {e(r["pret"])}{" · " + r["gr"] if r["gr"] else ""} · {st_}</small></div>')
    h = ""
    if tavi:
        h += '<div class="fn-sgo-v">Your goalies</div>' + "".join(rinda(r) for r in tavi)
    if citi:
        h += f'<div class="fn-sgo-v">{e(citi_v)}</div>' + "".join(rinda(r) for r in citi)
    if not h:
        h = '<div class="fn-tuks">None of your goalies or free agents are confirmed yet.</div>'
    href = iekseja_saite("goalie-streams")
    return (f'<div class="fn-sgo"><div class="fn-sgo-h"><div class="t"><b>Starting goalies {e(dien)}</b>'
            f'<small><b class="sk">{apst}/{2 * len(speles)}</b> confirmed{" · checked " + e(parb) if parb else ""}</small></div>'
            f'<a class="nav-a fn-sgo-a" data-nav="u:goalie-streams" href="{e(href)}" target="_blank" rel="noopener">All games ›</a></div>'
            f'{h}</div>')


def fan_sakuma_vartsargi_bloks():
    """Visu šī vakara spēļu sākuma vārtsargi: Daily Faceoff statuss (Confirmed / Likely / …) ar laiku; ja nav ziņu – mūsu prognoze pēc
    startu daļas. Atzīmes: tavs (sastāvā), FA (brīvs tavā līgā), pretinieka grūtība. Dati atjaunojas pirms spēlēm ik 30 min."""
    e = _html.escape
    x = _fan_sakuma_dati()
    if not x:
        return
    d0, speles, ier, apst, parb = x

    def laiks(t_):
        try:
            return pd.Timestamp(t_).tz_convert(da.LV_TZ).strftime("%H:%M")
        except Exception:
            return ""

    def suna(kom):
        r = ier.get(kom)
        if not r:
            return '<span class="fn-tuks">–</span>'
        nos = fan_vartsarga_saite(r["pid"], r["vards"], "goalie-streams") if r["pid"] else e(r["vards"])
        z = {"yours": '<span class="fn-sgz tavs">yours</span>', "FA": '<span class="fn-sgz fa">FA</span>'}.get(r["zim"], "")
        if not z and not r["liga"] and r["rost"] is not None:
            z = f'<span class="fn-sgz">{r["rost"]:.0f}% rost</span>'
        return (f'<div class="fn-sg"><div class="fn-sg-n"><b>{nos}</b>{z}</div>'
                f'<small><span class="fn-sgs {r["kl"]}">{e(r["tx"])}</span>{" · " + e(r["lk"]) if r["lk"] else ""}'
                f'{" · " + r["gr"] if r["gr"] else ""}</small></div>')
    vis = 2 * len(speles)
    rindas = "".join(
        f'<tr><td class="l"><b>{laiks(t_)}</b><small>{fan_logo(v)}{e(v)} @<br>{fan_logo(m)}{e(m)}</small></td>'
        f'<td class="l">{suna(v)}</td><td class="l">{suna(m)}</td></tr>' for t_, v, m in speles)
    dien = "Tonight" if d0 == fan_sodien() else f"{DN_EN[d0.weekday()]} {d0.day}"
    st.markdown(f'<div class="fn-sar-v">Starting goalies · {e(dien)} <span>· {apst} of {vis} confirmed'
                f'{" · checked " + e(parb) if parb else ""}</span></div>'
                + fan_tabulas_ietvars(f'<thead><tr>{fan_th("Game", "l")}{fan_th("Away", "l")}{fan_th("Home", "l")}</tr></thead>'
                                      f'<tbody>{rindas}</tbody>', "fn-sgt")
                + '<div class="fn-piez">From Daily Faceoff, checked every 30 minutes before games – refresh the page for the latest. '
                  '✓ Confirmed – announced by the team or beat reporters (with the time it was announced; often already the day before); '
                  'Likely – expected but not confirmed; Projected – no report yet, '
                  'our estimate from recent starts, rest, back-to-backs and injuries. <b>yours</b> – on your roster, <b>FA</b> – free agent in your '
                  'league. Times – Riga.</div>', unsafe_allow_html=True)
    st.markdown('<div style="height:16px"></div>', unsafe_allow_html=True)


def lapa_fan_vartsargi():
    e = _html.escape
    fan_galva("Goalie streams", "Tonight's starting goalies and goalies on waivers with the most projected starts – confirmed starters "
                                "update before games.")
    fan_karte_no_adreses()
    fan_sakuma_vartsargi_bloks()                                # (v1.1.122)
    c = st.columns([1, 1.5, 1], gap="small")
    aizn = fan_ligas_aiznemtie()
    gs0 = fan_slieksnis(4)
    with c[0]:
        nob = _fan_ned_izvele("fan_g_ned")
    with c[2]:
        liga_fa = aizn is not None and st.session_state.get("fan_ligas_fa", True)       # (v1.1.160) ar pieslēgtu līgu – tās brīvie vārtsargi
        with fan_filtri(("Free in your league" if liga_fa else f'≤ {st.session_state.get("fan_g_rost", 50)}%') + f' · {st.session_state.get("fan_g_gs", gs0)}+ starts'):
            max_rost = st.number_input("Max rostered %", 0, 100, step=5, key=filtra_nokl("fan_g_rost", 50), disabled=liga_fa)
            min_gs = st.number_input("Min starts (season)", 0, 60, step=1, key=filtra_nokl("fan_g_gs", gs0))
            if aizn is not None:
                st.toggle(f"Only free agents in my {fan_platformas_nos(fan_iest().get('avots'))} league", key=filtra_nokl("fan_ligas_fa", True),
                          help="Off – use ESPN rostered % instead (Max rostered %)")
    g = fan_vartsargi(nob)
    if g.empty:
        st.info("Goalie data is not available yet.")
        return
    brivs = ~g["pid"].isin(aizn) if liga_fa else (g["rost"].fillna(0) <= max_rost)
    pietiek = (g["gs"] >= min_gs) | (fan_vg_pietiek(g, 4) if min_gs <= gs0 else False)          # (v1.1.161) sezonas sākumā – arī pagājušās sezonas vārtsargi
    g = g[brivs & ~g["pid"].isin(fan_mani_ids()) & pietiek & ~g["trauma"].isin(FAN_NEVESELS) & (g["wk"] > 0)]
    g = g.sort_values(["proj", "sv"], ascending=False).head(30)
    ned = fan_nedela(nob)
    wv = fan_waivers()

    def sp(r):
        return (f'<div class="fn-pc">{fan_foto(r["pid"], r["team"])}<div class="fn-nm"><b>{fan_vartsarga_saite(r["pid"], r["name"], "goalie-streams")}</b>'
                f'<small>{fan_logo(r["team"])}{e(r["team"])} · G{_fan_waiver_birka(r["pid"], wv)}</small></div></div>')

    def proj(r):
        return f'{r["proj"]:.1f}'                                    # (v1.1.121) apstiprinātie starti – ✓ pretinieku čipos
    kol = [("Goalie", sp, "l"),
           ("Rost %", lambda r: fan_sk(r["rost"], "{:.0f}"), ""),
           ("Proj starts", proj, "b"),
           ("Team games", lambda r: str(int(r["wk"])), "c"),
           ("Start share", lambda r: f'{r["dala"] * 100:.0f}%', ""),
           ("Opponents", lambda r: fan_pretinieki_html(r["team"], ned, vartsargam=True, vartsarga_vards=r["name"]), "l"),
           ("GS", lambda r: str(int(r["gs"])), ""),
           ("W", lambda r: str(int(r["w_vis"])), ""),
           ("SV %", lambda r: fan_sk(r["sv"], "{:.3f}"), ""),
           ("GAA", lambda r: fan_sk(r["gaa"], "{:.2f}"), ""),
           ("SO", lambda r: str(int(r["so"])), "")]
    if g.empty:
        st.markdown('<div class="fn-k fn-tuks">' + ("No games left this week – switch to Next week." if not any(ned["sk"].get(d, 0) for d in ned["atlikusas"]) and nob == 0
                    else "No goalies match these filters.") + '</div>', unsafe_allow_html=True)
    else:
        st.markdown(fan_tabula([r for _, r in g.iterrows()], kol), unsafe_allow_html=True)
    st.markdown('<div class="fn-piez">Proj starts – confirmed starter (Daily Faceoff) counts as 1 start (✓ and a green frame on that game), '
                'another confirmed goalie as 0 (game crossed out); '
                'otherwise our estimate from the team\'s recent starts, rest and injuries: a goalie who started the last game starts the next one less often, and on the '
                'second night of a back-to-back the other goalie almost always starts. Start share – starts in the team\'s last 10 games. Opponent colour: green – scores few goals, red – scores many. '
                'Rostered % from ESPN, updated every morning.</div>', unsafe_allow_html=True)
