# NHL stats – lapas/fantasy/tirgus.py: Buy low · Sell high /trade-targets (kopš v1.1.78; jaunais izskats – v1.1.169; tā pati loģika kā pirkt / pārdot Shorts).
# Vārti pret sagaidāmajiem vārtiem (ixG): sell high – tavi spēlētāji, kas guvuši vairāk, nekā pienākas; buy low – citu komandu spēlētāji, kuriem vārtu
# ir mazāk (un tādi paši brīvie aģenti – tos var vienkārši paņemt). "Find offers" atver Trade analyzer ar šo spēlētāju, "Add" – Pickups.
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

FAN_BS_RINDAS = 8            # cik rindu katrā sarakstā
FAN_BS_ROST = 40             # bez līgas un brīvajiem aģentiem: tikai tie, kas ir vismaz tik % ESPN līgu


def _fan_bs_rinda(r, per, ipasn, poga):
    """Viena rinda: spēlētājs, josla (gūtie pret sagaidāmajiem vārtiem), starpība, poga."""
    e = _html.escape
    g, xg, dif = float(r[f"{per}_g"]), float(r[f"{per}_ixg"]), float(r["dif"])
    kl, mx = ("s", max(g, xg)) if dif > 0 else ("b", max(g, xg))
    pl = lambda v: f"{max(0.0, v) / max(mx, 0.1) * 100:.1f}%"                     # noqa: E731
    k = FAN_KOM_KR.get(str(r["team"]), ("#334155",))[0]
    return (f'<div class="bs-r"><div class="bs-sp">{fan_foto(r["player_id"], r["team"])}<div class="bs-n"><span class="bs-n1"><b>{fan_karte_saite(r["player_id"], r["name"], "trade-targets")}</b>'
            f'{fan_statuss_html(r.get("status"))}</span><small>{e(FAN_POZ.get(str(r["pos"]), str(r["pos"])))} · {e(str(r["team"]))}{f' · <span class="bs-ip">{e(ipasn)}</span>' if ipasn else ""}</small></div></div>'
            f'<div class="bs-vj" style="--k:{k}" title="Expected: how many goals his shots are usually worth"><div><i style="width:{pl(min(g, xg))}"></i><i class="{kl}" style="width:{pl(abs(dif))}"></i></div>'
            f'<small><b>{g:.0f}</b> goal{"" if g == 1 else "s"} · <b>{xg:.1f}</b> expected</small></div>'
            f'<div class="bs-d {kl}" title="{"More goals than his chances are worth. It will probably slow down" if dif > 0 else "Fewer goals than his chances are worth. They should still come"}"><b>{"+" if dif > 0 else "−"}{abs(dif):.1f}</b><small>goals</small></div>{poga}</div>')


def _fan_bs_karte(kl, virs, apr, rindas, tuks):
    return (f'<section class="bs-k"><div class="bs-v {kl}"><small>{virs}</small><b>{apr}</b></div>'
            + ("".join(rindas) or f'<div class="bs-t">{tuks}</div>'))


def lapa_fan_tirgus():
    e = _html.escape
    fan_galva("Buy low · sell high", "Who to trade away and who to get.", ligas=False, sanu=True)
    fan_karte_no_adreses()
    df = fan_speletaji()
    if df.empty:
        st.info("Fantasy data is not available yet.")
        return
    with st.container(horizontal=True, gap="small", key="fn_bs_tb", vertical_alignment="center"):
        st.markdown(FAN_BS_CSS + fan_tr_cilnes("trade-targets"), unsafe_allow_html=True)
        per = FAN_PERIODI[izvele("", ["Season", "30 days"], default="Season", key="fan_t_per", etiketes={"30 days": "Last 30 days"})]
    min_gp = {"s": fan_slieksnis(10), "l30": fan_slieksnis(6)}[per]
    pro, ms, d = ir_funkcija("pro"), fan_mans_sastavs(), fan_liga()
    mani = {r["pid"] for r in ms[0]} if ms else set()
    ipasn = {}                                                                  # {spēlētājs: fantasy komanda} – citas līgas komandas
    if d and mani:
        m = fan_uz_nhl(d.get("platforma"))
        ipasn = {m[p["ext_id"]]: t["nos"] for t in d["komandas"] for p in t["sastavs"] if p["ext_id"] in m and m[p["ext_id"]] not in mani}
    buy, sell = fan_tirgus(df, per, 0, min_gp)
    buy, sell = buy[buy["dif"] <= -0.5], sell[sell["dif"] >= 0.5]
    plasi = lambda x: x[x["rostered"] >= FAN_BS_ROST]                            # noqa: E731
    n = FAN_BS_RINDAS if pro else FAN_FREE_RINDAS

    def poga(pid, teksts, cels, **prm):
        return _fan_nav_saite(cels, teksts, cls="bs-p", **prm) if pro and mani else ""

    def rindas(x, teksts="", cels="trade-analyzer", skaits=n, **prm):
        ats = "mn" if cels == "trade-analyzer" else "tadd"
        return [_fan_bs_rinda(r, per, ("yours" if int(r["player_id"]) in mani else ipasn.get(int(r["player_id"]), "free agent" if ipasn else "")) if mani else f'{r["rostered"]:.0f}% rostered',
                              poga(r["player_id"], teksts, cels, **{ats: int(r["player_id"])}, **prm)) for _, r in x.head(skaits).iterrows()]
    if fan_slieksnis(10) < 5 and per == "s" and not fan_starpsezona():          # (v1.1.161) dažās spēlēs G − xG ir tikai nejaušība
        st.markdown('<div class="fn-pop" style="margin:0 0 12px">Early season: after a handful of games goals minus expected goals is mostly noise – these lists become '
                    'useful after about 10 games.</div>', unsafe_allow_html=True)
    if pro and not mani:                                                        # (v1.1.174) bez komandas – ko darīt tālāk (tāpat kā Trade analyzer)
        st.markdown('<div class="fn-k fn-tuks" style="margin:0 0 14px">' + ("Your league has not drafted yet. Until then you see the players of the whole NHL." if fan_pirms_drafta() else
                    "Add your team on " + _fan_nav_saite("my-team", "My team", "fn-li") + " to see your own players here, who has the others, and ready offers.") + '</div>', unsafe_allow_html=True)
    find = "Find offers" if ipasn else "Compare"
    if mani:
        sk = sell[sell["player_id"].isin(mani)]
        citi = buy[buy["player_id"].isin(ipasn)] if ipasn else plasi(buy[~buy["player_id"].isin(mani)])
        brivi = plasi(buy[~buy["player_id"].isin(mani | set(ipasn)) & buy["vesels"]]) if ipasn else buy.head(0)
        h1 = _fan_bs_karte("s", "Sell high", "Your players who score more than their chances", rindas(sk, find), "None of your players is far above his chances right now.")
        h2 = _fan_bs_karte("b", "Buy low", "Unlucky players on other teams" if ipasn else "Unlucky players to trade for", rindas(citi, find, skaits=min(n, 6) if len(brivi) else n),
                           "Nobody is far below his chances right now.")
        if len(brivi):
            h2 += '<div class="bs-v maz"><b>Free in your league – just add them</b></div>' + "".join(rindas(brivi, "Add", "pickups", skaits=min(n, 4)))
    else:
        h1 = _fan_bs_karte("s", "Sell high", "Players who score more than their chances", rindas(plasi(sell)), "Nobody is far above his chances right now.")
        h2 = _fan_bs_karte("b", "Buy low", "Unlucky players – the goals should come", rindas(plasi(buy)), "Nobody is far below his chances right now.")
    st.markdown(f'<div class="bs-g">{h1}</section>{h2}</section></div>', unsafe_allow_html=True)
    if not pro:
        st.markdown(pro_bloks(f"see the full lists and offers for your own team – the free plan shows the top {FAN_FREE_RINDAS}."), unsafe_allow_html=True)


FAN_BS_CSS = """<style>
.st-key-fn_bs_tb { justify-content: space-between !important; flex-wrap: wrap !important; gap: 10px 14px !important; margin: 0; } .st-key-fn_bs_tb .fn-ci { margin: 0; } .st-key-fn_bs_tb [data-testid="stMarkdownContainer"] { margin-bottom: 0 !important; } .st-key-fn_bs_tb > div { width: auto !important; flex: none !important; } .st-key-fn_bs_tb .pg-lab { display: none; }
.bs-g { margin: 4px 0 12px; display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; align-items: start; font: 500 14px/1.4 Inter, sans-serif; color: var(--d-t); } .bs-k { min-width: 0; overflow: hidden; border: 1px solid var(--d-b); border-radius: 20px; background: var(--d-galva); box-shadow: var(--d-kart-ena); } .bs-g :is(b, small, i) { font-style: normal; }
.bs-v { padding: 16px 16px 14px; } .bs-v small { display: block; font: 800 11px/1.2 Inter, sans-serif; letter-spacing: .12em; text-transform: uppercase; } .bs-v.s small { color: #fdba74; } .bs-v.b small { color: var(--d-zals); } html.gaiss .bs-v.s small { color: var(--d-or); } .bs-v b { display: block; margin-top: 5px; font-size: 15px; font-weight: 700; } .bs-v.maz { padding: 13px 16px 11px; border-top: 1px solid var(--d-b2); } .bs-v.maz b { margin: 0; font-size: 13px; color: var(--d-m); }
.bs-r { display: grid; grid-template-columns: minmax(0, 1fr) 172px 58px 104px; align-items: center; gap: 14px; min-height: 64px; padding: 8px 16px; border-top: 1px solid var(--d-b2); } .bs-r:not(:has(.bs-p)) { grid-template-columns: minmax(0, 1fr) 172px 58px; } .bs-t { padding: 16px; border-top: 1px solid var(--d-b2); color: var(--d-d); font-size: 13.5px; }
.bs-sp { display: flex; align-items: center; gap: 12px; min-width: 0; } .bs-n { min-width: 0; } .bs-n1 { display: flex; align-items: center; gap: 6px; min-width: 0; } .bs-n1 > b { min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font-size: 14.5px; font-weight: 700; line-height: 1.3; } .bs-n small { display: block; font-size: 12px; line-height: 1.35; color: var(--d-d); } .bs-ip { display: inline-block; max-width: 100%; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; vertical-align: bottom; }
.bs-vj > div { display: flex; height: 9px; border-radius: 99px; overflow: hidden; background: rgba(148,163,184,.13); } .bs-vj i { background: rgba(148,163,184,.55); } .bs-vj i.b { background: repeating-linear-gradient(135deg, var(--d-zals) 0 3px, color-mix(in srgb, var(--d-zf) 25%, transparent) 3px 6px); } .bs-vj i.s { background: #fdba74; } html.gaiss .bs-vj i.s { background: #f97316; } .bs-vj small { display: block; margin-top: 6px; font-size: 11.5px; line-height: 1.2; color: var(--d-d); white-space: nowrap; } .bs-vj small b { font-weight: 700; color: var(--d-t); }
.bs-d { text-align: right; } .bs-d b { display: block; font: 800 17px/1.1 'Plus Jakarta Sans', Inter, sans-serif; } .bs-d small { font-size: 11px; color: var(--d-d); } .bs-d.s b { color: #fdba74; } html.gaiss .bs-d.s b { color: var(--d-or); } .bs-d.b b { color: var(--d-zals); }
a.nav-a.bs-p, a.nav-a.bs-p:is(:hover, :visited) { justify-self: end; display: grid; place-items: center; height: 38px; padding: 0 14px; border: 1px solid var(--d-seg-loks) !important; border-radius: 12px; background: color-mix(in srgb, var(--d-cf) 9%, transparent); color: var(--d-c) !important; font: 700 13px/1 Inter, sans-serif !important; text-decoration: none !important; white-space: nowrap; } @media (hover: hover) { a.nav-a.bs-p:hover { background: rgba(148,163,184,.18); } .bs-r:hover { background: rgba(148,163,184,.07); } }
@media (max-width: 1400px) { .bs-r { grid-template-columns: minmax(0, 1fr) 132px 54px 100px; gap: 11px; } .bs-r:not(:has(.bs-p)) { grid-template-columns: minmax(0, 1fr) 132px 54px; } }
@media (max-width: 1200px) { .bs-g { grid-template-columns: minmax(0, 1fr); } .bs-r { grid-template-columns: minmax(0, 1fr) 190px 60px 108px; } .bs-r:not(:has(.bs-p)) { grid-template-columns: minmax(0, 1fr) 190px 60px; } }
@media (max-width: 640px) { .st-key-fn_bs_tb > div { width: 100% !important; } .st-key-fn_bs_tb [class*="st-key-pgr_"] > div { flex: 1 1 0 !important; } .st-key-fn_bs_tb [class*="st-key-pgr_"] button { width: 100%; } .bs-g { gap: 14px; } .bs-r { grid-template-columns: minmax(0, 1fr) auto; row-gap: 10px; padding: 12px 13px; } .bs-v, .bs-v.maz, .bs-t { padding-left: 13px; padding-right: 13px; } .bs-r:not(:has(.bs-p)) { grid-template-columns: minmax(0, 1fr) auto; } .bs-vj { grid-row: 2; grid-column: 1; } .bs-d { grid-row: 1; grid-column: 2; } a.nav-a.bs-p, a.nav-a.bs-p:is(:hover, :visited) { grid-row: 2; grid-column: 2; padding: 0 12px; } }
</style>"""
