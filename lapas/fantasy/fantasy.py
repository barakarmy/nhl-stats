# NHL stats – lapas/fantasy/fantasy.py: Fantasy sadaļas sākums /fantasy – Overview (kopš v1.1.78; makets A, lietotāja izvēle).
# Šonedēļ: spēles šovakar, vieglās naktis, komandas ar 4 spēlēm, labākais papildinājums; nedēļas josla;
# 4 bloki – Top pickups, Streamers, Goalie streams, Trade targets (katrs ar saiti uz savu lapu).
# Kad būs ESPN līgas imports (2. daļa) – virs šī būs bloks "Your week" (mana komanda).
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

FAN_MAX_ROST = 40          # "brīvais" spēlētājs = ESPN rostered ≤ 40 % (kamēr nav līgas importa)


def fan_rinda(r, lapa_url, vertiba, apaksa, vidus=""):
    return (f'<div class="fn-rw">{fan_speletajs_suna(r, lapa_url)}<div class="fn-mid">{vidus}</div>'
            f'<div class="fn-vl">{vertiba}<small>{_html.escape(apaksa)}</small></div></div>')


def fan_bloks(atslega, virsraksts, lapa, saites_teksts, saturs):
    with st.container(key=f"fn_bl_{atslega}"):
        with st.container(key=f"fn_kh_{atslega}"):
            st.markdown(f'<div class="fn-blv">{_html.escape(virsraksts)}</div>', unsafe_allow_html=True)
            if lapa is not None:
                with st.container(key=f"fn_saite_{atslega}"):
                    st.page_link(lapa, label=f"{saites_teksts} ›")
        st.markdown(saturs, unsafe_allow_html=True)


def fan_lapa_pec_url(url):
    return lapa_pec_url(url)                        # (v1.1.86) arī noklusējuma lapai (VPS režīmā /fantasy/)


def fan_brivie_filtrs(df, max_rost=FAN_MAX_ROST):
    """Brīvie aģenti: ja pievienota ESPN līga – tie, kas nav nevienā līgas komandā; citādi – ESPN rostered ≤ max_rost."""
    ov = st.session_state.get("_fan_ov_filtrs")
    if ov is not None:                              # (v1.1.142) Overview: visas manas līgas – bez maniem spēlētājiem, brīvs vismaz vienā līgā
        df = df[~df["player_id"].isin(ov["mani"])]
        if ov["aizn"] is not None and st.session_state.get("fan_ligas_fa", True):
            return df[~df["player_id"].isin(ov["aizn"])]
        return df[df["rostered"] <= max_rost]
    aizn = fan_ligas_aiznemtie() if "fan_ligas_aiznemtie" in globals() else None
    mani = fan_mani_ids() if "fan_mani_ids" in globals() else set()      # (v1.1.105) paša sastāvs nekad nav "brīvais aģents"
    if mani:
        df = df[~df["player_id"].isin(mani)]
    if aizn is not None and st.session_state.get("fan_ligas_fa", True):
        return df[~df["player_id"].isin(aizn)]
    return df[df["rostered"] <= max_rost]


def fan_pickups(df, n=None, max_rost=FAN_MAX_ROST, per="l14", min_gp=3):
    x = fan_brivie_filtrs(df, max_rost)
    x = x[x["vesels"] & (x[f"{per}_gp"] >= min(min_gp, fan_slieksnis(6))) & (x["s_gp"] >= fan_slieksnis(10))]      # (v1.1.117) vismaz 10 spēles sezonā
    x = x.sort_values(f"{per}_fp", ascending=False)
    return x.head(n) if n else x


def fan_streameri(df, ned_nobide=0, max_rost=FAN_MAX_ROST):
    x = fan_brivie_filtrs(df, max_rost)
    x = x[x["vesels"] & fan_pietiek(x, 10) & ((x["l30_gp"] >= min(3, fan_slieksnis(6))) | (x["kom_sp"] < FAN_SAK_SPELES))].copy()
    if ned_nobide:
        ned = fan_nedela(ned_nobide)
        # (v1.1.161) nevis .map(): tukšam sarakstam (piem. Max rostered 0 %) pandas 3 atgrieza teksta kolonnu, un lapa krita ar kļūdu
        x["wk"] = pd.Series([len(ned["kom"].get(t, {})) for t in x["team"]], index=x.index, dtype="int64")
        x["wk_viegl"] = pd.Series([sum(1 for d in ned["kom"].get(t, {}) if d in ned["vieglas"]) for t in x["team"]], index=x.index, dtype="int64")
    x["proj"] = x["fpx"] * x["wk"]                                     # (v1.1.160) tā pati prognoze, kas My team
    return x[x["wk"] > 0].sort_values(["proj", "fpx"], ascending=False)


def fan_tirgus(df, per="s", min_rost=40, min_gp=None):
    """G − ixG: buy low (vārtu mazāk, nekā pienākas), sell high (vairāk). Tikai uzbrucēji + aizsargi ar pietiekami daudz spēlēm."""
    min_gp = fan_slieksnis(10) if min_gp is None else min_gp
    x = df[(df["rostered"] >= min_rost) & (df[f"{per}_gp"] >= min_gp) & df[f"{per}_ixg"].notna()].copy()
    x["dif"] = x[f"{per}_g"] - x[f"{per}_ixg"]
    return x.sort_values("dif"), x.sort_values("dif", ascending=False)


def lapa_fantasy():
    e = _html.escape
    fan_galva("Fantasy overview", "What to do in your leagues tonight and this week. Updates every morning, goalie news before games.",
              ligas=False)   # (v1.1.142) Overview – neitrāls, bez līgas pārslēga
    ir_ligas = any(not fan_liga_tuksa(sn) for sn in fan_ligas()[0]) and not st.session_state.get("_fan_demo")
    fan_karte_no_adreses()
    df = fan_speletaji()
    if df.empty:
        st.info("Fantasy data is not available yet (sezonas/fantasy_advanced.csv).")
        return
    if not ir_ligas:                                # kopš v1.1.83: komanda vēl nav iestatīta → saite uz ceļvedi
        lp_gd = fan_lapa_pec_url("getting-started")
        if lp_gd is not None:
            with st.container(key="fn_saite_gd_ov"):
                st.page_link(lp_gd, label="New here? How to start ›")
    try:
        if ir_ligas and fan_visas_ligas_bloks():    # (v1.1.146) vienkāršotais Overview – tikai svarīgākais visām līgām
            st.markdown(f'<div class="fn-piez">{e(fan_svaigums())}. Projections use each league\'s scoring. Tap a name for the player card.</div>',
                        unsafe_allow_html=True)
        else:                                       # bez līgām – vispārīgais Overview ar "Make it yours"
            fan_tava_nedela_bloks()
            with fan_ar_ligu({}):
                _fan_overview_parejais(df)
    finally:
        st.session_state.pop("_fan_ov_filtrs", None)


def _fan_overview_parejais(df):
    e = _html.escape
    ned = fan_nedela(0)
    sod = ned["sodien"]
    sk_sod = ned["sk"].get(sod, 0)
    vieglas = [d for d in ned["dienas"] if d in ned["vieglas"]]
    vieglas_atl = [d for d in vieglas if d >= sod]
    kom4 = sorted(k for k, kd in ned["kom"].items() if len(kd) >= 4)
    pk = fan_pickups(df, 6)
    lid = pk.iloc[0] if not pk.empty else None
    kp = [("Games tonight", str(sk_sod), "light night – start your bench" if 0 < sk_sod <= FAN_VIEGLA_NAKTS else
           ("no games today" if not sk_sod else "busy night")),
          ("Light nights", " · ".join(DN_EN[d.weekday()] for d in vieglas_atl) or "–",
           f"≤ {FAN_VIEGLA_NAKTS} games – most open lineup slots" if vieglas_atl else "none left this week"),
          ("4-game teams", str(len(kom4)), " · ".join(kom4[:6]) + (" …" if len(kom4) > 6 else "") if kom4 else "no team plays 4"),
          ("Top add", e(lid["name"]) if lid is not None else "–",
           f'{lid["l14_fp"]:.2f} {fan_t("FP/G")} last 14 days · {lid["rostered"]:.0f}% rostered' if lid is not None else "")]
    kart = "".join(
        f'<div class="fn-k fn-kp"><div class="l">{e(l_)}</div><div class="n"{" style=font-size:21px" if i == 3 else ""}>{n_}</div>'
        f'<div class="a">{e(a_)}</div></div>' for i, (l_, n_, a_) in enumerate(kp))
    sgo = fan_sakuma_overview_html() if "fan_sakuma_overview_html" in globals() else ""     # (v1.1.125) variants C
    if sgo:      # (v1.1.127) 4 kartītes 2×2 kreisajā pusē, Starting goalies – labajā
        st.markdown(f'<div class="fn-ov-sg"><div class="fn-g4 fn-g22">{kart}</div>{sgo}</div>', unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="fn-g4">{kart}</div>', unsafe_allow_html=True)
    fan_bloks("ned", "This week", fan_lapa_pec_url("weekly-schedule"), "Full schedule", fan_nedelas_kartites(None, ned))
    st.markdown('<div style="height:14px"></div>', unsafe_allow_html=True)

    pro = ir_funkcija("pro")
    n_ = 5 if pro else FAN_FREE_RINDAS                  # (v1.1.91) free: sarakstos tikpat rindu, cik sadaļu lapās (nevis vairāk)
    c1, c2 = st.columns(2, gap="medium")
    with c1:
        h = "".join(fan_rinda(r, "fantasy", f'{r["l14_fp"]:.2f}', fan_t("FP/G · 14d"), fan_nedelas_punkti(r["team"], ned)) for _, r in pk.head(n_).iterrows())
        fan_bloks("pick", "Top pickups", fan_lapa_pec_url("waivers"), "Waiver wire", h or '<div class="fn-tuks">No players.</div>')
        gv = fan_vartsargi(0)
        if not gv.empty:
            gv = gv[(gv["rost"] <= 50) & fan_vg_pietiek(gv, 4) & ~gv["trauma"].isin(FAN_NEVESELS) & (gv["wk"] > 0)].sort_values(["proj", "sv"], ascending=False).head(n_)
        h = "".join(f'<div class="fn-rw"><div class="fn-pc">{fan_foto(g.pid, g.team)}<div class="fn-nm"><b>{fan_vartsarga_saite(g.pid, g.name, "fantasy")}</b><small>{fan_logo(g.team)}'
                    f'{e(g.team)} · {g.rost:.0f}% rost · SV {fan_sk(g.sv, "{:.3f}")}</small></div></div><div class="fn-mid">{fan_nedelas_punkti(g.team, ned)}</div>'
                    f'<div class="fn-vl">{g.proj:.1f}<small>{"confirmed " + str(g.apst) if g.apst else "proj. starts"}</small></div></div>'
                    for g in (gv.itertuples() if not gv.empty else []))
        fan_bloks("vs", "Goalie streams", fan_lapa_pec_url("goalie-streams"), "Goalie streams", h or '<div class="fn-tuks">No goalies.</div>')
    with c2:
        sr = fan_streameri(df).head(n_)
        h = "".join(fan_rinda(r, "fantasy", f'{r["proj"]:.1f}', "proj. pts", f'<span class="fn-pl cy">{int(r["wk"])} GP</span>')
                    for _, r in sr.iterrows())
        fan_bloks("str", "Streamers this week", fan_lapa_pec_url("streamers"), "Streamers", h or '<div class="fn-tuks">No games left this week.</div>')
        buy, sell = fan_tirgus(df)
        h = "".join(fan_rinda(r, "fantasy", f'{r["dif"]:+.1f}', "G − xG", '<span class="fn-pl z">BUY LOW</span>')
                    for _, r in buy.head(3 if pro else 2).iterrows())
        h += "".join(fan_rinda(r, "fantasy", f'{r["dif"]:+.1f}', "G − xG", '<span class="fn-pl o">SELL HIGH</span>')
                     for _, r in sell.head(2 if pro else 1).iterrows())
        fan_bloks("tr", "Trade targets", fan_lapa_pec_url("trade-targets"), "Buy low · Sell high", h)
    if not pro:
        st.markdown(pro_bloks("full lists, your own team (My team), player cards and the trade analyzer."), unsafe_allow_html=True)
    st.markdown(f'<div class="fn-piez">{e(fan_svaigums())}. "Free agent" = rostered in ≤ {FAN_MAX_ROST}% of ESPN leagues. '
                + fan_t('FP/G uses your scoring (Scoring button on Waiver wire / Streamers / My team). Tap a name for the player card.</div>'),
                unsafe_allow_html=True)
