# NHL stats – lapas/fantasy/tirgus.py: Buy low · Sell high /trade-targets (kopš v1.1.78; tā pati loģika kā pirkt / pārdot Shorts).
# Vārti pret sagaidāmajiem vārtiem (ixG): buy low – vārtu mazāk, nekā pienākas; sell high – vairāk. Arī precizitāte pret līgas vidējo un PDO.
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.


def lapa_fan_tirgus():
    e = _html.escape
    fan_galva("Buy low · Sell high", "Rostered players scoring far below (buy) or above (sell) what their chances are worth.")
    fan_karte_no_adreses()
    df = fan_speletaji()
    if df.empty:
        st.info("Fantasy data is not available yet.")
        return
    c = st.columns([1.15, 1.5, 1], gap="small")
    with c[0]:
        per_n = izvele("Period", list(FAN_PERIODI), default="Season", key="fan_t_per")
    with c[1]:
        poz = izvele("Position", ["All", "F", "D"], default="F", key="fan_t_poz")
    per = FAN_PERIODI[per_n]
    gp_k = f"fan_t_gp_{per}"
    with c[2]:
        gp0 = {"s": fan_slieksnis(10), "l30": fan_slieksnis(6), "l14": min(4, fan_slieksnis(6))}[per]
        with fan_filtri(f'≥ {st.session_state.get("fan_t_rost", 40)}% · {st.session_state.get(gp_k, gp0)}+ GP'):
            min_rost = st.number_input("Min rostered %", 0, 100, step=5, key=filtra_nokl("fan_t_rost", 40))
            min_gp = st.number_input("Min games", 0, 84, step=1, key=filtra_nokl(gp_k, gp0))
    x = df.copy()
    if poz == "F":
        x = x[x["pos"].isin(["C", "L", "R"])]
    elif poz == "D":
        x = x[x["pos"] == "D"]
    buy, sell = fan_tirgus(x, per, min_rost, min_gp)
    vid = df[df[f"{per}_gp"] >= 1]
    liga_sh = vid[f"{per}_g"].sum() / max(1, vid[f"{per}_sog"].sum()) * 100

    def sh(r):
        s_ = r[f"{per}_sog"]
        return fan_sk(r[f"{per}_g"] / s_ * 100 if s_ else np.nan, "{:.1f}%")

    def dif(r, krasa):
        return f'<span class="fn-pl {krasa}" style="font-size:13px">{r["dif"]:+.1f}</span>'

    mani, aizn = fan_mani_ids(), fan_ligas_aiznemtie()                 # (v1.1.159) kurš ir tavs, kurš – brīvs tavā līgā

    def vards(r):
        h = fan_speletajs_suna(r, "trade-targets", ar_rost=False)
        p_ = int(r["player_id"])
        z = '<span class="fn-sgz tavs">yours</span>' if p_ in mani else ('<span class="fn-sgz fa">FA</span>' if aizn is not None and p_ not in aizn else "")
        return h.replace("</small>", f" {z}</small>", 1) if z else h

    def kol(krasa):
        return [("Player", vards, "l"),
                ("Rost %", lambda r: fan_sk(r["rostered"], "{:.0f}"), ""),
                ("G − xG", lambda r: dif(r, krasa), ""),
                ("Goals", lambda r: fan_sk(r[f"{per}_g"], "{:.0f}"), "b"),
                ("xG", lambda r: fan_sk(r[f"{per}_ixg"], "{:.1f}"), ""),
                ("Shots", lambda r: fan_sk(r[f"{per}_sog"], "{:.0f}"), ""),
                ("Sh %", sh, ""),
                ("PDO", lambda r: fan_sk(r[f"{per}_pdo"], "{:.1f}"), ""),
                ("GP", lambda r: fan_sk(r[f"{per}_gp"], "{:.0f}"), ""),
                ("FP/G", lambda r: fan_sk(r[f"{per}_fp"]), "fp"),
                ("7d", lambda r: "" if pd.isna(r["delta7"]) or abs(r["delta7"]) < 0.1 else
                 f'<span class="fn-pl {"z" if r["delta7"] > 0 else "s"}">{r["delta7"]:+.1f}</span>', "")]
    if fan_slieksnis(10) < 5 and per == "s" and not fan_starpsezona():          # (v1.1.161) dažās spēlēs G − xG ir tikai nejaušība
        st.markdown('<div class="fn-pop" style="margin:0 0 10px">Early season: after a handful of games G − xG is mostly noise – these lists become useful '
                    'after about 10 games.</div>', unsafe_allow_html=True)
    st.markdown('<div class="fn-sar-v">Buy low – goals should come</div>', unsafe_allow_html=True)
    st.markdown(fan_tabula([r for _, r in buy[buy["dif"] < 0].head(15).iterrows()], kol("z")), unsafe_allow_html=True)
    st.markdown('<div class="fn-sar-v" style="color:#fb923c">Sell high – likely to cool off</div>', unsafe_allow_html=True)
    st.markdown(fan_tabula([r for _, r in sell[sell["dif"] > 0].head(15).iterrows()], kol("o")), unsafe_allow_html=True)
    st.markdown(f'<div class="fn-piez">{e(fan_svaigums())}. {e(per_n)}, all situations. xG – expected goals from the player\'s own shots '
                f'(ixG); G − xG below zero = fewer goals than his chances deserve. Sh % – goals / shots on goal (league {liga_sh:.1f}%). '
                'PDO – 5v5 on-ice shooting % + save % (average ≈ 100; far above = lucky, far below = unlucky). Only players rostered in at least '
                f'{min_rost}% of ESPN leagues – the ones you can actually trade for. '
                + ("<b>yours</b> – on your roster, <b>FA</b> – free in your league: pick him up instead of trading. " if aizn is not None else "") + '</div>', unsafe_allow_html=True)
