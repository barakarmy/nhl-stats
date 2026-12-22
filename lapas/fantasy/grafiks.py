# NHL stats – lapas/fantasy/grafiks.py: Schedule /weekly-schedule (kopš v1.1.78; kā Google Sheet lapa Schedule).
# (v1.1.166) Nedēļas kalendārs: komandas × dienas (P–Sv), dienas galvā datums, spēļu skaits un tavi spēlētāji; pieskaroties dienai, paliek tikai komandas,
# kas todien spēlē (skripts: kodols/navigacija.py, grKlik). Šūnās – pretinieki ar grūtības krāsu; šī / nākamā / pēc 2 nedēļām.
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.
FAN_GR_NED = {"This week": 0, "Next week": 1, "In 2 weeks": 2}


def lapa_fan_grafiks():
    e = _html.escape
    nob = FAN_GR_NED.get(st.session_state.get("fan_gr_ned"), 0)
    fan_galva("Weekly schedule", "Every team's games by day – light nights and easy matchups highlighted.", ligas=False, sanu=True, nobide=nob)
    fan_karte_no_adreses()
    mani_k = fan_mani_komandas()                                       # (v1.1.151) tavu spēlētāju komandas – izceltas
    with st.container(horizontal=True, gap="small", key="fn_gr_tb", vertical_alignment="center"):
        nob = FAN_GR_NED[izvele("", list(FAN_GR_NED), default="This week", key="fan_gr_ned")]
        st.markdown('<div class="kd-leg"><span class="z">easy</span><span>average</span><span class="s">tough</span></div>', unsafe_allow_html=True)
        vart = izvele("", ["For skaters", "For goalies"], default="For skaters", key="fan_gr_kr") == "For goalies"
    ned = fan_nedela(nob)
    kom = sorted(set(da.KOMANDAS) | set(ned["kom"]))
    rindas = []
    for k in kom:
        kd = ned["kom"].get(k, {})
        atl = sum(1 for d in kd if d >= ned["sodien"])
        rindas.append({"k": k, "gp": len(kd), "vg": sum(1 for d in kd if d in ned["vieglas"]), "atl": atl, "kd": kd})
    rindas.sort(key=lambda r: (-r["gp"], -r["vg"], r["k"]))
    izv = ir_funkcija("pro")                                           # free plānā redzamas tikai pirmās rindas – atlasīt nav ko

    def diena(d):
        def f(r):
            if d not in r["kd"]:
                return ""
            pret, majas = r["kd"][d]
            kl, t, sup = fan_op_papildu(r["k"], d, ned)                # (v1.1.118) B2B, modeļa sagaidāmie vārti
            return fan_op_html(f'fn-op {fan_pretinieka_klase(pret, vart)}{" vg" if d in ned["vieglas"] else ""}{kl}{" pg" if d < ned["sodien"] else ""}',
                               f'{"" if majas else "<i class=at>@</i>"}{e(pret)}{sup}', fan_op_teksts(r["k"], d, pret, majas, ned, vart) + t)
        return f
    kol = [((f'<div class="kd-g"><b class="kd-n" data-n="{len(rindas)}"></b>' + ('<small>Tap a day to filter</small><span class="kd-x" role="button" tabindex="0">Show all</span>' if izv else "")
             + '<i>games</i>' + ('<i>yours</i>' if mani_k else "") + '</div>',),
            lambda r: f'<div class="fn-pc">{fan_logo(r["k"])}<b class="fn-km">{e(r["k"])}</b>'
            + (f'<span class="fn-mk" title="Your players on this team">★ {mani_k[r["k"]]}</span>' if r["k"] in mani_k else "") + '</div>', "l")]
    for i, d in enumerate(ned["dienas"]):
        atr = f' role="button" tabindex="0" aria-pressed="false" data-gd="{i}"' if izv and ned["sk"].get(d, 0) else ""
        kol.append(((fan_dienas_html(d, ned, mani_k, atr),), diena(d), "c " + fan_dienas_klases(d, ned)))
    kol += [("GP", lambda r: f'<span class="fn-pl {"cy" if r["gp"] >= 4 else ("s" if r["gp"] <= 2 else "")}">{r["gp"]}</span>', "c kd-s"),
            ("Light", lambda r: str(r["vg"]), "c kd-s")]
    if nob == 0:
        kol.append(("Left", lambda r: str(r["atl"]), "c b kd-s"))
    with st.container(key=f"fn_gr_{ned['dienas'][0]:%m%d}"):           # katrai nedēļai sava vieta lapā – dienu atlase nepāriet uz citu nedēļu
        st.markdown(fan_tabula(rindas, kol, "fn-kal", rklase=lambda r: " ".join(f"d{i}" for i, d in enumerate(ned["dienas"]) if d in r["kd"])),
                    unsafe_allow_html=True)
    st.markdown('<div class="fn-piez">' + ("Tap a day to see only the teams that play then; tap more days to find teams that play on all of them. " if izv else "")
                + "The ring shows how many NHL games are on that night. Green ring and green underline – light night (≤ 7 games): most fantasy teams have open lineup slots. "
                + ("★ – your players in the selected league (injured ones are not counted). " if mani_k else "")
                + ("Colours show how the opponent suits your goalies: green scores few goals, red scores many. " if vart else
                   "Colours show how the opponent suits your skaters: green allows many goals, red allows few. ")
                + "@ – away game. <b>B2B</b> (on phones a yellow dot) – back-to-back: played the day before, so tired legs and often the backup goalie. "
                "Gold outline – our model expects this team to score 3.4+ goals (shown once the game's prediction is out, usually the day before). "
                "Tap or hover any game for details. Regular-season games, NHL (Eastern) dates.</div>", unsafe_allow_html=True)
