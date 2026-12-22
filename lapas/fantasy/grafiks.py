# NHL stats – lapas/fantasy/grafiks.py: Schedule /weekly-schedule (kopš v1.1.78; kā Google Sheet lapa Schedule).
# Komandas × dienas (P–Sv): pretinieki ar grūtības krāsu, spēles nedēļā, spēles vieglajās naktīs; šī / nākamā / pēc 2 nedēļām.
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.


def lapa_fan_grafiks():
    e = _html.escape
    fan_galva("Weekly schedule", "Games per team this week and the next two – light nights and easy matchups highlighted.", ligas=False)
    fan_karte_no_adreses()
    mani_k = {}                                                        # (v1.1.151) tavu spēlētāju komandas – izceltas
    try:
        _ms = fan_mans_sastavs()
        for _r in (_ms[0] if _ms else []):
            mani_k[_r["team"]] = mani_k.get(_r["team"], 0) + 1
    except Exception:
        mani_k = {}
    if mani_k:
        fan_liga_mazs("Teams with your players are marked for")
    c = st.columns([1.6, 1.4], gap="small")
    with c[0]:
        v = izvele("Week", ["This week", "Next week", "In 2 weeks"], default="This week", key="fan_gr_ned")
    with c[1]:
        skats = izvele("Colour", ["For skaters", "For goalies"], default="For skaters", key="fan_gr_kr")
    nob = {"This week": 0, "Next week": 1, "In 2 weeks": 2}[v]
    vart = skats == "For goalies"
    ned = fan_nedela(nob)
    st.markdown(fan_nedelas_kartites(None, ned), unsafe_allow_html=True)
    st.markdown('<div style="height:10px"></div>', unsafe_allow_html=True)
    kom = sorted(set(da.KOMANDAS) | set(ned["kom"]))
    rindas = []
    for k in kom:
        kd = ned["kom"].get(k, {})
        atl = sum(1 for d in kd if d >= ned["sodien"])
        rindas.append({"k": k, "gp": len(kd), "vg": sum(1 for d in kd if d in ned["vieglas"]), "atl": atl, "kd": kd})
    rindas.sort(key=lambda r: (-r["gp"], -r["vg"], r["k"]))

    def diena(d):
        def f(r):
            if d not in r["kd"]:
                return '<span class="fn-tuks">·</span>'
            pret, majas = r["kd"][d]
            kl, t, sup = fan_op_papildu(r["k"], d, ned)                # (v1.1.118) B2B, modeļa sagaidāmie vārti
            return fan_op_html(f'fn-op {fan_pretinieka_klase(pret, vart)}{" vg" if d in ned["vieglas"] else ""}{kl}{" pg" if d < ned["sodien"] else ""}',
                               f'{"" if majas else "@"}{e(pret)}{sup}', fan_op_teksts(r["k"], d, pret, majas, ned, vart) + t)
        return f
    kol = [("Team", lambda r: f'<div class="fn-pc">{fan_logo(r["k"])}<b class="fn-km">{e(r["k"])}</b>'
            + (f'<span class="fn-mk" title="Your players on this team">★ {mani_k[r["k"]]}</span>' if r["k"] in mani_k else "") + '</div>', "l")]
    for d in ned["dienas"]:
        kol.append((f"{DN_EN[d.weekday()]} {d.day}" + (" ●" if d in ned["vieglas"] else ""), diena(d), "c" + (" sd" if d == ned["sodien"] else "")))      # (v1.1.163) šodiena izcelta kā Roster tabulā
    kol += [("GP", lambda r: f'<span class="fn-pl {"cy" if r["gp"] >= 4 else ("s" if r["gp"] <= 2 else "")}">{r["gp"]}</span>', "c"),
            ("Light", lambda r: str(r["vg"]), "c")]
    if nob == 0:
        kol.append(("Left", lambda r: str(r["atl"]), "c b"))
    st.markdown(fan_tabula(rindas, kol), unsafe_allow_html=True)
    st.markdown('<div class="fn-piez">Tap or hover any game for details. ● / green underline – light night (≤ 7 games): most fantasy teams have open lineup slots. '
                + ("Colour – opponent for goalies: green scores few goals, red scores many. " if vart else
                   "Colour – opponent for skaters: green allows many goals, red allows few. ")
                + "@ – away game. <b>B2B</b> – back-to-back (played the day before: tired legs, often the backup goalie). "
                "Gold outline – our model expects this team to score 3.4+ goals (shown once the game's prediction is out, usually the day before). "
                "Regular-season games, NHL (Eastern) dates.</div>", unsafe_allow_html=True)
