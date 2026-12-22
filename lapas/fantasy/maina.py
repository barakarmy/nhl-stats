# NHL stats – lapas/fantasy/maina.py: Trade analyzer /trade-analyzer (kopš v1.1.80).
# Divas puses (atdod / saņem) → vērtība līdz sezonas beigām (ROS):
#   FP/G – tā pati prognoze, kas My team ("Best estimate", sk. _fan_likmes): sezona ar nelielu formas piedevu, mazs paraugs pievilkts
#   pozīcijas vidējam, puse no (vārti − xG) – veiksme (v1.1.160; agrāk 50/30/20 % sezona / 30 / 14 dienas – pārbaudē kļūda bija par 13–19 % lielāka),
#   × komandas atlikušās regulārās sezonas spēles (84 vai 82 − aizvadītās). Vārtsargi: FP par startu × startu daļa × atlikušās spēles.
#   Ja atdod vairāk spēlētāju nekā saņem – brīvā vieta sastāvā tiek aizpildīta ar labāko brīvo aģentu (un otrādi).
#   Ja iestatīta mana komanda – arī ietekme uz šīs un nākamās nedēļas sastāvu (Roster optimizer).
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

@st.cache_data(show_spinner=False, max_entries=2)
def _fan_kom_aizvaditas(versija):
    """Komanda → aizvadītās šīs regulārās sezonas spēles."""
    raw = RAW_VISS if "RAW_VISS" in globals() else RAW
    if raw is None or raw.empty:
        return {}
    r = raw[raw["tips"] == da.TIPS_RS] if "tips" in raw.columns else raw
    n = pd.concat([r["home_team"], r["away_team"]]).value_counts()
    return {str(k): int(v) for k, v in n.items()}


def fan_sezonas_garums():
    """(v1.1.160) Regulārās sezonas spēles komandai: kopš 2026/27 – 84 (agrāk 82)."""
    return 84 if da.gaidama_sezona(KAL) >= 20262027 else 82


def _fan_vartsarga_dala(x, n_k):
    """(v1.1.160) Vārtsarga startu daļa līdz sezonas beigām – puse no pēdējām 10 spēlēm, puse no visas sezonas.
    (v1.1.161) Kamēr komandai < 20 spēles, trūkstošo daļu aizstāj pagājušās sezonas startu daļa."""
    ped, sez = float(x["dala"] or 0), min(1.0, float(x["gs"]) / max(1, n_k))
    if n_k < 20:
        d0, n10 = min(0.8, float(x.get("gs0") or 0) / 82), min(n_k, 10)
        ped, sez = (ped * n10 + d0 * (10 - n10)) / 10, min(1.0, (float(x["gs"]) + d0 * (20 - n_k)) / 20)
    return 0.5 * ped + 0.5 * sez


def fan_ros_tabula():
    """Visi spēlētāji ar ROS vērtību: {pid: {...}} (laukuma spēlētāji un vārtsargi)."""
    out = {}
    aizv, starp = _fan_kom_aizvaditas(VERSIJA), fan_starpsezona()               # (v1.1.161) starp sezonām priekšā ir visa jaunā sezona
    df = fan_speletaji()
    p, kats = fan_punkti(), fan_kategorijas()
    ned = fan_nedela(0)
    n_sez = fan_sezonas_garums()
    lk = _fan_likmes(VERSIJA, "mix")
    adj_ = fan_vert_no_likmem(lk, p, kats).to_dict() if not lk.empty else {}
    c = df["s_g"].sum() / df["s_ixg"].sum() if not df.empty and df["s_ixg"].sum() > 0 else 1.0
    for r in (df.itertuples() if not df.empty else []):
        fs = r.s_fp if pd.notna(r.s_fp) else 0.0
        f30 = r.l30_fp if (pd.notna(r.l30_fp) and r.l30_gp >= 1) else np.nan
        f14 = r.l14_fp if (pd.notna(r.l14_fp) and r.l14_gp >= 1) else np.nan
        veiks = 0.0                                                            # jau ieskaitīts adj; te – tikai parādīšanai
        if r.s_gp and r.s_gp >= 5 and pd.notna(r.s_ixg) and not kats:
            veiks = FAN_VEIKSMES_DALA * (r.s_g - c * r.s_ixg) / r.s_gp * p["g"]
        adj = float(adj_.get(int(r.player_id), 0.0))
        atl = n_sez if starp else max(0, n_sez - aizv.get(str(r.team), 0))
        out[int(r.player_id)] = {"pid": int(r.player_id), "name": r.name, "team": r.team, "pos": FAN_POZ.get(r.pos, r.pos), "status": str(r.status),
                                 "fs": fs, "f30": f30, "f14": f14, "veiks": veiks, "adj": adj, "atl": atl, "ros": adj * atl,
                                 "wk": int(r.wk), "rost": r.rostered, "d7": r.delta7, "varts": False}
    g = _fan_vartsargi_bazi(VERSIJA)
    for x in (g.to_dict("records") if not g.empty else []):
        f_ = fan_vartsarga_fp(x)
        n_k = aizv.get(str(x["team"]), 0)
        atl = n_sez if starp else max(0, n_sez - n_k)
        st_ = atl * _fan_vartsarga_dala(x, n_k)
        out.setdefault(int(x["pid"]), {"pid": int(x["pid"]), "name": x["name"], "team": x["team"], "pos": "G", "status": x["trauma"],
                                       "fs": f_, "f30": np.nan, "f14": np.nan, "veiks": 0.0, "adj": f_, "atl": st_, "ros": f_ * st_,
                                       "wk": len([d for d in ned["atlikusas"] if d in ned["kom"].get(x["team"], {})]), "rost": x["rost"],
                                       "d7": np.nan, "varts": True})
    return out


def _fan_maina_partneris():
    st.session_state["fan_tr_b"] = []


def lapa_fan_maina():
    e = _html.escape
    fan_galva("Trade analyzer", "Compare both sides of a trade by rest-of-season value – form, luck and games left – and see what it does to your lineup.")
    fan_karte_no_adreses()
    ros = fan_ros_tabula()
    if not ros:
        st.info("Fantasy data is not available yet.")
        return
    nosauk = {k: f'{v["name"]} ({v["team"]} · {v["pos"]})' for k, v in sorted(ros.items(), key=lambda kv: kv[1]["name"])}
    ms = fan_mans_sastavs()
    d = fan_liga()
    mani = [r["pid"] for r in ms[0]] if ms else []
    _fan_mekl_dati_lapa()                                   # (v1.1.121) meklētāja dati pirms kolonnām – abi lauki vienā līnijā
    c = st.columns([1, 1], gap="medium")
    with c[0]:
        st.markdown('<div class="fn-sar-v fn-sar-dod">You give</div>', unsafe_allow_html=True)
        opc_a = [k for k in mani if k in nosauk] or list(nosauk)
        if "fan_tr_a" in st.session_state:
            st.session_state["fan_tr_a"] = [k for k in st.session_state["fan_tr_a"] if k in opc_a]
        a_ids = [k for k in fan_mekl_lauks("fan_tr_a", "Search your roster" if mani else "Search for a player…",
                                            tikai=opc_a if mani else None) if k in opc_a]      # (v1.1.111) meklētājs kā lupai
    with c[1]:
        st.markdown('<div class="fn-sar-v fn-sar-gut">You get</div>', unsafe_allow_html=True)
        opc_b = list(nosauk)
        part_ = None
        vieta_b = st.container()                                  # (v1.1.121) meklētājs augšā – vienā līnijā ar "You give"; partneris zem tā
        if d:
            m_ = fan_uz_nhl(d.get("platforma"))
            li = fan_iest().get("liga") or {}
            kom = {t["id"]: t["nos"] for t in d["komandas"] if t["id"] != li.get("komanda")}
            part = st.selectbox("Trade partner", list(kom), format_func=lambda k: kom.get(k, str(k)), index=None, placeholder="Any team in your league",
                                key="fan_tr_partn", on_change=_fan_maina_partneris)
            part_ = part
            if part is not None:
                t = next(t for t in d["komandas"] if t["id"] == part)
                opc_b = [m_[p_["ext_id"]] for p_ in t["sastavs"] if p_["ext_id"] in m_ and m_[p_["ext_id"]] in nosauk]
        if "fan_tr_b" in st.session_state:
            st.session_state["fan_tr_b"] = [k for k in st.session_state["fan_tr_b"] if k in opc_b]
        with vieta_b:
            b_ids = [k for k in fan_mekl_lauks("fan_tr_b", "Search players you get",
                                                tikai=opc_b if part_ is not None else None, izsl=mani) if k in opc_b]
    with st.container(horizontal=True, gap="small", key="fn_popi"):
        fan_punktu_poga()
    if not a_ids or not b_ids:
        st.markdown('<div class="fn-k" style="margin-top:10px"><b>Pick players on both sides.</b><div class="fn-ka">'
                    + ("Search your roster under “You give”; pick a trade partner to see their players under “You get”."
                       if d else "Set up your team on My team to see your roster here and the effect on your weekly lineup.")
                    + '</div></div>', unsafe_allow_html=True)
        return

    # brīvā vieta sastāvā → labākais brīvais aģents (ROS)
    aizn = fan_ligas_aiznemtie()
    kand = fan_brivie_kandidati(aizn, 30)
    fa = None
    for r in kand.itertuples():
        v = ros.get(int(r.player_id))
        if v and int(r.player_id) not in a_ids + b_ids:
            if fa is None or v["ros"] > fa["ros"]:
                fa = v
    starpiba_n = len(a_ids) - len(b_ids)
    a_ros = sum(ros[k]["ros"] for k in a_ids)
    b_ros = sum(ros[k]["ros"] for k in b_ids)
    izmet = []                                # saņem vairāk, nekā atdod – jāizmet vājākie (pēc ROS) no mana sastāva
    if starpiba_n < 0 and mani:
        ir_ = {r["pid"] for r in ms[0] if r.get("slots") == "IR" or r.get("ir_v") or r.get("statuss") == "INJURY_RESERVE" or r.get("drop_ok") is False}    # IR vietā vai "Can't drop" – nav jāizmet
        izmet = sorted([k for k in mani if k not in a_ids and k not in ir_ and k in ros and not ros[k]["varts"]], key=lambda k: ros[k]["ros"])[:-starpiba_n]
    fa_ros = sum(ros[k]["ros"] for k in izmet) if izmet else (fa["ros"] if fa else 0.0) * abs(starpiba_n)
    if starpiba_n > 0:
        b_ros += fa_ros                       # atdod vairāk – brīvā vieta → labākais brīvais aģents
    elif starpiba_n < 0:
        a_ros += fa_ros                       # saņem vairāk – zaudē izmetamo spēlētāju (vai brīvā aģenta līmeņa) vērtību
    dif = b_ros - a_ros
    pc = dif / max(abs(a_ros), abs(b_ros), 1.0) * 100              # (v1.1.160) no lielākās puses – strādā arī, ja kāda puse ir 0 vai mīnusos
    if abs(pc) < 5:
        verd, kr = "Fair trade", "cy"
    elif dif > 0:
        verd, kr = "You win this trade", "z"
    else:
        verd, kr = "You lose this trade", "s"

    def puse(ids, kl):
        rr = ""
        for k in ids:
            v = ros[k]
            rr += (f'<tr><td class="c0"><div class="fn-pc">{fan_foto(v["pid"], v["team"])}<div class="fn-nm"><div class="fn-nr"><b>'
                   + (fan_vartsarga_saite if v["varts"] else fan_karte_saite)(v["pid"], v["name"], "trade-analyzer") + '</b>' + fan_statuss_html(v["status"])
                   + f'</div><small>{fan_logo(v["team"])}{e(v["team"])} · {e(v["pos"])}</small></div></div></td>'
                   f'<td>{fan_sk(v["fs"])}</td><td>{fan_sk(v["f30"])}</td><td>{fan_sk(v["f14"])}</td>'
                   f'<td>{("<span class=fn-pl " + ("o" if v["veiks"] > 0 else "z") + ">" + format(-v["veiks"], "+.2f") + "</span>") if abs(v["veiks"]) >= 0.05 else "–"}</td>'
                   f'<td class="fp">{fan_sk(v["adj"])}</td><td>{fan_sk(v["atl"], "{:.0f}")}</td><td class="b">{fan_sk(v["ros"], "{:.0f}")}</td></tr>')
        return rr
    gal = ('<thead><tr>' + fan_th("Player", "c0") + "".join(fan_th(v) for v in ("FP/G season", "30 d", "14 d", "Luck adj.", "ROS FP/G", "Games left", "ROS pts"))
           + '</tr></thead>')
    fa_rinda = ""
    if starpiba_n > 0 and fa:
        fa_rinda = (f'<tr class="fn-br"><td><b>+ {starpiba_n} open roster spot{"s" if starpiba_n > 1 else ""}</b>'
                    f'<small style="display:block;color:var(--d-d)">filled with the best free agent: {e(fa["name"])} ({e(fa["team"])})</small></td>'
                    f'<td></td><td></td><td></td><td></td><td class="fp">{fan_sk(fa["adj"])}</td><td>{fan_sk(fa["atl"], "{:.0f}")}</td>'
                    f'<td class="b">{fan_sk(fa_ros, "{:.0f}")}</td></tr>')
    elif starpiba_n < 0:
        kas = ", ".join(e(ros[k]["name"]) for k in izmet) if izmet else (f'a free-agent-level player ({e(fa["name"])})' if fa else "a player")
        fa_rinda = (f'<tr class="fn-br"><td><b>− {-starpiba_n} roster spot{"s" if starpiba_n < -1 else ""}</b>'
                    f'<small style="display:block;color:var(--d-d)">you drop your lowest-value player: {kas}</small></td>'
                    f'<td></td><td></td><td></td><td></td><td></td><td></td><td class="b">{fan_sk(fa_ros, "{:.0f}")}</td></tr>')
    maxv = max(a_ros, b_ros, 1)
    st.markdown(
        f'<div class="fn-k" style="margin:12px 0 14px"><div class="fn-kh2"><b>{e(verd)}</b><span class="fn-pl {kr}" style="font-size:14px">'
        f'{dif:+.0f} {fan_t("ROS pts")} · {pc:+.0f}%</span></div>'
        f'<div class="fn-bar"><span>You give</span><div><i style="width:{a_ros / maxv * 100:.1f}%;background:#f87171"></i></div><b>{a_ros:.0f}</b></div>'
        f'<div class="fn-bar"><span>You get</span><div><i style="width:{b_ros / maxv * 100:.1f}%;background:#34d399"></i></div><b>{b_ros:.0f}</b></div>'
        '</div>', unsafe_allow_html=True)
    st.markdown('<div class="fn-sar-v fn-sar-dod">You give</div>'
                + fan_tabulas_ietvars(f'{gal}<tbody>{puse(a_ids, "s")}{fa_rinda if starpiba_n < 0 else ""}</tbody>')
                + '<div class="fn-sar-v fn-sar-gut">You get</div>'
                + fan_tabulas_ietvars(f'{gal}<tbody>{puse(b_ids, "z")}{fa_rinda if starpiba_n > 0 else ""}</tbody>'),
                unsafe_allow_html=True)

    # ietekme uz manu sastāvu (šī un nākamā nedēļa)
    if ms:
        rindas, vietas, avots = ms
        jaunas = [r for r in rindas if r["pid"] not in a_ids and r["pid"] not in izmet] + fan_sastava_rindas([k for k in b_ids if k not in mani])
        h = ""
        for nob, nos in ((0, "This week (rest)"), (1, "Next week")):
            r0 = fan_optimizet(rindas, vietas, nob)
            r1 = fan_optimizet(jaunas, vietas, nob)
            dd = r1["proj"] - r0["proj"]
            h += (f'<div class="fn-k fn-kp"><div class="l">{e(nos)}</div><div class="n" style="color:{"#34d399" if dd > 0.05 else ("#f87171" if dd < -0.05 else "var(--d-t)")}">'
                  f'{dd:+.1f}</div><div class="a">{r0["proj"]:.1f} → {r1["proj"]:.1f} projected · starts {r0["starti"]} → {r1["starti"]}</div></div>')
        if izmet:
            h += ('<div class="fn-k fn-kp"><div class="l">You also drop</div><div class="n" style="font-size:19px;color:#fb923c">'
                  + ", ".join(e(ros[k]["name"]) for k in izmet) + '</div><div class="a">lowest rest-of-season value on your roster</div></div>')
        st.markdown(f'<div class="fn-sar-v">Your lineup · {e(avots)}</div><div class="fn-g4 fn-g3">{h}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="fn-piez">{e(fan_svaigums())}. ROS FP/G = season average with a little recent form (players with few games are pulled toward the position average), minus half of the '
                'goals above expected (lucky shooters drift down, unlucky ones up). ROS pts = ROS FP/G × team games left '
                '(goalies: FP per start × share of starts × games left). Uneven trades: an open roster spot is filled with the best free agent'
                + (" in your league" if aizn is not None else " (≤ 40% rostered)") + '; getting more players than you give means dropping your '
                'lowest-value player. Injured players are valued as if healthy – check the status.</div>',
                unsafe_allow_html=True)
