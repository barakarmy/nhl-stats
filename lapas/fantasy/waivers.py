# NHL stats – lapas/fantasy/waivers.py: Waiver wire /waivers (kopš v1.1.78; makets A – tabula, vārds atver kartīti kā maketā B).
# Filtri: periods (Season / 30 days / 14 days), pozīcija, max rostered %, min spēles, kārtošana, bez traumētajiem, cik rādīt.
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

FAN_KARTOT = {"FP/G": "fp", "Proj. this week": "proj", "Rostered trend (7d)": "delta7", "Goals": "g", "Assists": "a", "Points": "pts",
              "PP points": "ppp", "Shots": "sog", "Hits": "hit", "Blocks": "blk", "TOI / game": "toi_gp", "ixG / 60": "ixg60",
              "Ice time rising (last 5 games)": "toi_lec"}          # (v1.1.118; v1.1.119 – pēdējās 5 spēles)
FAN_TOI_LEC = 1.5            # min/spēlē: pēdējās 5 spēlēs vairāk nekā sezonā – "ice time rising"


def lapa_fan_waivers():
    e = _html.escape
    fan_galva("Waiver wire", "The best free agents with your scoring. Tap a name for the player card.")
    fan_karte_no_adreses()
    df = fan_speletaji()
    if df.empty:
        st.info("Fantasy data is not available yet.")
        return
    c = st.columns([.9, 1.05, 2.05], gap="small")                      # (v1.1.163) Scoring un filtru poga vienā rindā arī 1280 px logā
    with c[0]:
        per_n = izvele("Period", list(FAN_PERIODI), default="Season" if fan_starpsezona() else "14 days", key="fan_w_per")      # (v1.1.161) pirms sezonas – visa pagājusī
    with c[1]:
        poz = izvele("Position", ["All", "F", "C", "LW", "RW", "D"], default="All", key="fan_w_poz")
    per = FAN_PERIODI[per_n]
    gp_k = f"fan_w_gp_{per}"
    with c[2], st.container(horizontal=True, gap="small", key="fn_popi"):
        fan_punktu_poga()
        liga_fa = fan_ligas_aiznemtie() is not None and st.session_state.get("fan_ligas_fa", True)    # (v1.1.145) līgas brīvie aģenti
        gp0 = {"s": fan_slieksnis(10), "l30": fan_slieksnis(5), "l14": min(3, fan_slieksnis(5))}[per]
        apr = (("Free in your league" if liga_fa else f'≤ {st.session_state.get("fan_w_rost", 40)}%')
               + f' · {st.session_state.get(gp_k, gp0)}+ GP · by {fan_t(st.session_state.get("fan_w_sort", "FP/G"))}')
        with fan_filtri(apr):
            max_rost = st.number_input("Max rostered %", 0, 100, step=5, key=filtra_nokl("fan_w_rost", 40))
            min_gp = st.number_input("Min games", 0, 84, step=1, key=filtra_nokl(gp_k, gp0))
            kart = st.selectbox("Sort by", list(FAN_KARTOT), key="fan_w_sort")
            top = st.selectbox("Show", [25, 50, 100, 200], key="fan_w_top")
            bez_tr = st.toggle("Hide injured", key=filtra_nokl("fan_w_tr", True))
            tikai_lec = st.toggle(f"Only rising ice time (+{FAN_TOI_LEC:g} min)", False, key="fan_w_toi",
                                  help="Last 5 games vs season – often after a teammate's injury or a line change, before the points show up")
            if fan_ligas_aiznemtie() is not None:
                st.toggle(f"Only free agents in my {fan_platformas_nos(fan_iest().get('avots'))} league", key=filtra_nokl("fan_ligas_fa", True),
                          help="Off – use ESPN rostered % instead (Max rostered %)")
    x = fan_brivie_filtrs(df, max_rost)
    agri = (x["kom_sp"] < FAN_SAK_SPELES) & (x["iepr_gp"] >= 20) & (FAN_KARTOT[kart] in ("proj", "delta7") and min_gp <= gp0)      # (v1.1.161) vēl nav spēlējuši
    x = x[(x[f"{per}_gp"] >= min_gp) | agri].copy()
    tp = _fan_toi_pedejas(_faila_v("speletaji"))                                         # (v1.1.119) TOI lēciens: pēdējās 5 spēles pret sezonu
    x["toi_lec"] = x["player_id"].map(lambda p_: (tp[int(p_)][0] - tp[int(p_)][1]) if int(p_) in tp and tp[int(p_)][2] >= 8 else np.nan)
    if tikai_lec:
        x = x[x["toi_lec"] >= FAN_TOI_LEC]
    if bez_tr:
        x = x[x["vesels"]]
    if poz == "F":
        x = x[x["pos"].isin(["C", "L", "R"])]
    elif poz != "All":
        x = x[x["pos"] == {"C": "C", "LW": "L", "RW": "R", "D": "D"}[poz]]
    x["proj"] = x["fpx"] * x["wk"]                                     # (v1.1.160) tā pati prognoze, kas My team
    k_ = FAN_KARTOT[kart]
    sk = x[k_] if k_ in ("proj", "delta7", "toi_lec") else x[f"{per}_{k_}"]
    if k_ in ("g", "a", "pts", "ppp", "sog", "hit", "blk"):
        sk = sk / x[f"{per}_gp"].replace(0, np.nan)            # skaitītajiem rādītājiem – par spēli (citādi uzvar tie, kas spēlējuši vairāk)
    x = x.assign(_k=sk).sort_values(["_k", f"{per}_fp"], ascending=False).head(int(top))
    ned = fan_nedela(0)
    fpm = max(1e-9, float(x[f"{per}_fp"].max() or 1)) if not x.empty else 1

    def fp_suna(r):
        v = r[f"{per}_fp"]
        a = 0 if pd.isna(v) else max(0.0, min(0.5, v / fpm * 0.5))
        return f'<span class="fn-pl" style="background:rgba(52,211,153,{a:.2f});color:var(--d-t);font-size:13px;font-weight:800">{fan_sk(v)}</span>'

    def d7(r):
        v = r["delta7"]
        return "" if pd.isna(v) or abs(v) < 0.1 else f'<span class="fn-pl {"z" if v > 0 else "s"}">{v:+.1f}</span>'
    kol = [("Player", lambda r: fan_speletajs_suna(r, "waivers", ar_rost=False), "l"),
           ("Rost %", lambda r: fan_sk(r["rostered"], "{:.1f}"), ""),
           ("7d", d7, ""),
           ("FP/G", fp_suna, ""),
           ("GP", lambda r: fan_sk(r[f"{per}_gp"], "{:.0f}"), ""),
           ("G", lambda r: fan_sk(r[f"{per}_g"], "{:.0f}"), ""),
           ("A", lambda r: fan_sk(r[f"{per}_a"], "{:.0f}"), ""),
           ("PPP", lambda r: fan_sk(r[f"{per}_ppp"], "{:.0f}"), ""),
           ("SOG", lambda r: fan_sk(r[f"{per}_sog"], "{:.0f}"), ""),
           ("HIT", lambda r: fan_sk(r[f"{per}_hit"], "{:.0f}"), ""),
           ("BLK", lambda r: fan_sk(r[f"{per}_blk"], "{:.0f}"), ""),
           ("TOI", lambda r: fan_sk(r[f"{per}_toi_gp"], "{:.1f}"), ""),
           ("ΔTOI", lambda r: "" if pd.isna(r["toi_lec"]) or abs(r["toi_lec"]) < 0.5 else
            f'<span class="fn-pl {"z" if r["toi_lec"] >= FAN_TOI_LEC else ("s" if r["toi_lec"] <= -FAN_TOI_LEC else "")}">{r["toi_lec"]:+.1f}</span>', ""),
           ("ixG/60", lambda r: fan_sk(r[f"{per}_ixg60"]), ""),
           ("This week", lambda r: f'{fan_nedelas_punkti(r["team"], ned)} <b style="margin-left:4px">{int(r["wk"])}</b>', ""),
           ("Proj", lambda r: fan_sk(r["proj"], "{:.1f}"), "b")]
    if x.empty:
        st.markdown('<div class="fn-k fn-tuks">No players match these filters – raise Max rostered % or lower Min games.</div>', unsafe_allow_html=True)
    else:
        st.markdown(fan_tabula([r for _, r in x.iterrows()], kol), unsafe_allow_html=True)
    st.markdown(fan_t(f'<div class="fn-piez">{e(fan_svaigums())}. {e(per_n)} stats. FP/G – fantasy points per game with your scoring; '
                '7d – change in ESPN rostered % over 7 days; This week – games left (green = light night, ≤ 7 games); '
                'Proj – projected FP/G (the same estimate as on My team) × games left this week. ΔTOI – ice time per game, last 5 games vs season (green +1.5 min or more: '
                'a bigger role, often before the points show up). Sorting by counting stats uses per-game values.</div>'), unsafe_allow_html=True)
