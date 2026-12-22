# NHL stats – lapas/karstie.py: lapa Hot players.
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

# ============================================================================
# LAPA: KARSTĀKIE SPĒLĒTĀJI (jaunais dizains kopš v1.1.58)
# ============================================================================
KARST_IK = {                                                 # B variants: vienkrāsainas SVG ikonas (krāsa no CSS, kā formas stabiņiem)
    "f": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M13.5 1s1 3.5-1.5 6.5S8 12 9 15c-2-1-3-3-3-5C3 13 3 22 12 23c6 0 9-4 9-9 0-6-5-8-7.5-13z"/></svg>',
    "m": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 3 2 12h3v8h5v-6h4v6h5v-8h3z"/></svg>',
    "v": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M21 16v-2l-8-5V3.5a1.5 1.5 0 0 0-3 0V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5z"/></svg>',
}
POZ_NOS = {"C": "Center", "L": "Left wing", "R": "Right wing", "D": "Defense"}
POZ_IS = {"C": "C", "L": "LW", "R": "RW", "D": "D"}            # telefonā (kopš v1.1.64) – īsi, lai zem vārda ietilptu arī ikonas


def _ik_html(veids, kl, n=""):
    """Ikona paskaidrojuma tekstam (tādā pašā izskatā kā tabulā)."""
    return f'<span class="kss"><span class="kik {kl}">{KARST_IK[veids] * (2 if kl == "f3" else 1)}{n}</span></span>'


@st.cache_data(show_spinner=False, max_entries=6)
def karsto_lideri(versija, logs=5):
    """Līgas līderi KPI kartītēm: katra spēlētāja pēdējās `logs` spēles; tikai aktīvie (spēlējuši savas komandas pēdējā spēlē).
    Atgriež {"varti": (vārds, komanda, skaits, [pa spēlēm]), "metieni": (...), "serija": (vārds, komanda, spēles)} vai None."""
    sk = ielasit_papildu("speletaji", versija)
    if sk is None or sk.empty:
        return None
    x = sk[["datums", "game_id", "team", "playerId", "vards", "goals", "points", "sog"]].copy()
    x["_d"] = pd.to_datetime(x["datums"], errors="coerce")
    x = x.sort_values(["playerId", "_d", "game_id"])
    kom_ped = x.groupby("team")["_d"].max()
    sp = x.groupby("playerId").agg(_d=("_d", "max"), team=("team", "last"), vards=("vards", "last"))
    aktivi = sp.index[sp["_d"] >= sp["team"].map(kom_ped)]
    x = x[x["playerId"].isin(aktivi)]
    if x.empty:
        return None
    w = x.groupby("playerId").tail(logs)
    s = w.groupby("playerId").agg(G=("goals", "sum"), P=("points", "sum"), SOG=("sog", "sum"))
    out = {}
    for atsl, kol, papild in (("varti", "G", "P"), ("metieni", "SOG", "G")):
        pid = s.sort_values([kol, papild], ascending=False).index[0]
        vert = w[w["playerId"] == pid]["goals" if kol == "G" else "sog"].fillna(0).tolist()
        out[atsl] = (sp.at[pid, "vards"], sp.at[pid, "team"], int(s.at[pid, kol]), vert)
    ser = x.groupby("playerId")["points"].agg(lambda v: da._trailing_serija(v.fillna(0).values))
    pts = x.groupby("playerId")["points"].sum()
    pid = pd.DataFrame({"s": ser, "p": pts}).sort_values(["s", "p"], ascending=False).index[0]
    out["serija"] = (sp.at[pid, "vards"], sp.at[pid, "team"], int(ser.at[pid]))
    return out


def lapa_karstie():
    sk = ielasit_papildu("speletaji", VERSIJA)
    if sk is None:
        st.info("Player data (sezonas/speletaji.csv) is not available yet.")
        return
    e = _html.escape
    max_gp = int(sk.groupby("playerId").size().max())
    min_noklus = str(max(2, min(3, max_gp)))
    # izvēles (pogas ir zemāk – galvā un kartītē; vērtības vajag jau tagad, lai aprēķinātu tabulu un KPI)
    MET, POZ, MIN = ["Punkti", "Vārti", "Piespēles"], ["Visi", "Uzbrucēji", "Aizsargi"], ["2", "3", "4", "5"]
    metrika = _izv_vertiba("ks_m", MET, "Punkti")
    poz = _izv_vertiba("ks_poz2", POZ, "Visi")
    min_sp = int(_izv_vertiba("ks_min2", MIN, min_noklus))

    with st.container(key="galva_ks"):
        st.markdown(lapas_galva("Spēlētāji", "Karstākie spēlētāji",
                                "Who is producing above his level right now – updated every morning after the games."), unsafe_allow_html=True)
        with st.container(key="gdala_ks"):
            kart = izvele("", ["Karstākie kopā", "Virs savas normas"], key="ks_kart")

    logs = 5                                               # logs vienmēr pēdējās 5 spēles
    mkods = {"Punkti": "punkti", "Vārti": "vardi", "Piespēles": "piespeles"}[metrika]
    nos = {"punkti": "punkti", "vardi": "vārti", "piespeles": "piespēles"}[mkods]
    kol_m = {"punkti": "points", "vardi": "goals", "piespeles": "assists"}[mkods]
    norma = kart == "Virs savas normas"
    res = da.karstie_speletaji(sk, mkods, logs, min_sp, kartot="norma" if norma else "kopa")
    if not res.empty:
        res = res[(res["z"].notna()) | res["tr_serija"]] if norma else res[res["karstums"].notna() | res["tr_serija"]]
    if not res.empty and poz != "Visi":
        res = res[res["grupa"] == ("D" if poz == "Aizsargi" else "F")]
    res = res.head(50)

    # ---- KPI: karstākais (tabulas pirmais) + līgas līderi pēdējās 5 spēlēs ----
    kk = []
    if not res.empty:
        r0 = res.iloc[0]
        if norma:
            apr = T("{} {} in last {} · above norm {}σ", int(r0["m_w"]), T(nos), int(r0["n_w"]), f"{r0['z']:+.1f}") if pd.notna(r0["z"]) else ""
        else:
            apr = T("{} {} in last {} · heat {}/100", int(r0["m_w"]), T(nos), int(r0["n_w"]), f"{r0['karstums']:.0f}") if pd.notna(r0["karstums"]) else ""
        kk.append(kpi_kartite(T("Most above his norm") if norma else T("Hottest right now"),
                              f'<img src="{e(da.logo_url(r0["Komanda"]))}" alt=""><span class="n liels">{e(r0["Speletajs"])}</span>', apr, "hot-players"))
    lid = karsto_lideri(_statistikas_v(), logs)
    if lid:
        v_, k_, n_, vert = lid["varti"]
        kk.append(kpi_kartite(T("Most goals · last 5"), f'<span class="s">{n_}</span><span class="n">{e(v_)}</span>',
                              da.pilns_nosaukums(k_), "xg", likne_svg(vert, "#22d3ee")))
        v_, k_, n_ = lid["serija"]
        kk.append(kpi_kartite(T("Longest point streak"), f'<span class="s">{e(T("{} sp.", n_))}</span><span class="n">{e(v_)}</span>',
                              da.pilns_nosaukums(k_), "ot-so"))
        v_, k_, n_, vert = lid["metieni"]
        kk.append(kpi_kartite(T("Most shots · last 5"), f'<span class="s">{n_}</span><span class="n">{e(v_)}</span>',
                              da.pilns_nosaukums(k_), "predictions", likne_svg(vert, "#a78bfa")))
    if kk:
        st.markdown(f'<div class="kk-r">{"".join(kk)}</div>', unsafe_allow_html=True)

    # ---- tabulas kartīte ----
    with st.container(key="karte_ks"):
        with st.container(key="kgalva_ks"):
            st.markdown(f'<div class="kg-v">{e(T("Karstākie spēlētāji"))}</div><div class="kg-a">'
                        + e(T("Pēdējās {} spēles · kārtots pēc kopējā karstuma", logs) if not norma else
                            T("Pēdējās {} spēles · kārtots pēc tā, cik spēlētājs pārspēj savu normu", logs)) + "</div>", unsafe_allow_html=True)
            kf = st.container(key="kfiltri_ks")
            with kf:
                izvele("", MET, key="ks_m")
                izvele("", POZ, key="ks_poz2")
                with st.container(key="kmin_ks"):
                    st.markdown(f'<span class="kg-l">{e(T("Min. spēles"))}</span>', unsafe_allow_html=True)
                    izvele("", MIN, default=min_noklus, key="ks_min2")
        if res.empty:
            st.info("Nav spēlētāju, kas atbilst nosacījumiem (nepietiek spēļu vai rādītājs bijis tikai vienā spēlē). "
                    "Pamēģini samazināt minimālo spēļu skaitu vai izvēlēties garāku logu.")
        else:
            _karsto_tabula(res, sk, mkods, nos, kol_m, norma, logs, kf)
    with st.expander("How do we decide that a player is hot?"):
        _karsto_skaidrojums()


def _karsto_tabula(res, sk, mkods, nos, kol_m, norma, logs, kart_vieta=None):      # (v1.1.161) poga "Sort" – filtru rindā, kā Standings
    e = _html.escape
    speles_df = da.speletaju_speles(sk[sk["playerId"].isin(res.index)], RAW, logs)

    def _limenis(r):                                        # 0 parasts · 1 silts · 2 karsts · 3 ļoti karsts
        if norma:
            z_ = r.z if pd.notna(r.z) else 0
            return 3 if z_ >= 3 else (2 if z_ >= 2 else (1 if z_ >= 1 else 0))
        k_ = r.karstums if pd.notna(r.karstums) else 0
        return 3 if k_ >= 70 else (2 if k_ >= 50 else (1 if k_ >= 30 else 0))

    rad_v = {"punkti": "punktu", "vardi": "vārtiem", "piespeles": "piespēli"}[mkods]

    def _liesmas(r):                                        # statuss: liesmas + mājas / izbraukuma sērija
        lv = _limenis(r)
        d_ = []
        if lv >= 2:
            d_.append(f'<span class="kik f{lv}" title="{"ļoti karsts" if lv == 3 else "karsts"}">' + KARST_IK["f"] * (lv - 1) + "</span>")
        if r.ser_majas >= da.VIETAS_SERIJAS_SLIEKSNIS:
            d_.append(f'<span class="kik m" title="{int(r.ser_majas)} mājas spēles pēc kārtas ar {rad_v}">{KARST_IK["m"]}{int(r.ser_majas)}</span>')
        if r.ser_viesos >= da.VIETAS_SERIJAS_SLIEKSNIS:
            d_.append(f'<span class="kik v" title="{int(r.ser_viesos)} izbraukuma spēles pēc kārtas ar {rad_v}">{KARST_IK["v"]}{int(r.ser_viesos)}</span>')
        return "".join(d_)

    trm = traumu_karte(_faila_v("fantasy_espn"))                             # (v1.1.162) traumēts spēlētājs ar labu formu – to redz uzreiz, un nākamās spēles prognozes nav
    nespeles = pd.Series([trm.get(int(p_)) in ("INJURY_RESERVE", "OUT", "SUSPENSION") for p_ in res.index], index=res.index, dtype=bool)
    res = res.assign(gaidamie_nakamaja=res["gaidamie_nakamaja"].where(~nespeles))

    def _trauma(pid):
        t_ = trm.get(int(pid))
        return f'<span class="ks-tr{" d" if t_ == "DAY_TO_DAY" else ""}" title="{e(TRAUMA_EN[t_])} (ESPN)">{TRAUMA_IS[t_]}</span>' if t_ else ""

    def _speletajs(r):
        st_ = _liesmas(r)
        return (f'<span class="fb ksp"><img src="{e(da.logo_url(r.Komanda))}" alt=""><span><b>{e(r.Speletajs)}</b>'
                f'<small><span>{e(r.Komanda)} · <span class="poz-n">{e(T(POZ_NOS.get(r.Poz, r.Poz)))}</span>'
                f'<span class="poz-a">{e(POZ_IS.get(r.Poz, r.Poz))}</span></span>{_trauma(r.Index)}' + (f'<span class="kss">{st_}</span>' if st_ else "") + "</small></span></span>")

    def _karstums(r, r_):                                   # skaitlis + josla; uzvedot peli – "Kāpēc karsts" un sezona īsumā
        if norma:
            v = r.z
            txt, pl = (f"{v:+.1f}" if pd.notna(v) else "–"), (0 if pd.isna(v) else max(0, min(100, v / 4 * 100)))
        else:
            v = r.karstums
            txt, pl = (f"{v:.0f}" if pd.notna(v) else "–"), (0 if pd.isna(v) else max(0, min(100, v)))
        sez = T("{} GP · {}G {}A {}P · {} shots", int(r.GP), int(r.G_sez), int(r.A_sez), int(r.P_sez), int(r.SOG_sez))
        return (f'<span class="fb kh spw" tabindex="0"><b>{txt}</b><span class="kh-j"><span class="kh-f" style="width:{pl:.0f}%"></span></span>'
                f'<span class="bubble"><span class="bt">{e(T("Kāpēc karsts"))}</span>{e(da.karstuma_teksts(r_, mkods))}'
                f'<span class="bl">{e(T("Sezonā"))}: {e(sez)}</span></span></span>')

    def _forma(pid):                                        # 5 stabiņi (vecākā → jaunākā)
        g = speles_df[speles_df["playerId"] == pid].iloc[::-1]
        st_ = ""
        for x in g.itertuples():
            v = int(getattr(x, kol_m))
            h = 4 + min(v, 4) * 6
            kl = "m" if x.vieta == "Mājās" else "v"
            tip = f"{x.datums:%d.%m} · {'mājās' if kl == 'm' else 'izbr.'} vs {x.pretinieks} · {int(x.goals)}G {int(x.assists)}A"
            st_ += f'<b class="{kl}{" n" if v == 0 else ""}" style="height:{h}px" title="{e(tip)}"></b>'
        return f'<span class="fb kf"><span class="kst">{st_}</span></span>'

    def _serija(n):
        n = int(n)
        if n < 1:
            return '<span class="fb kser">–</span>'
        vien = T("{} sp.", n).replace(str(n), "", 1)          # " GP" / " sp." – telefonā var paslēpt
        return (f'<span class="fb kser{" k" if n >= 5 else ""}">' + (KARST_IK["f"] if n >= 5 else "")
                + f'<span class="ks-n">{n}</span><span class="ks-u">{e(vien)}</span></span>')

    def _detalas(r, r_, pid):                               # detaļu rinda (atveras, pieskaroties rindai): visi rādītāji, kāpēc karsts, spēles
        f2 = lambda v, f_="{:.2f}": "–" if v is None or pd.isna(v) else f_.format(v)      # noqa: E731
        pari = [("G", int(r.G_w)), ("A", int(r.A_w)), ("P", int(r.P_w)), ("Metieni", int(r.SOG_w)), ("Sērija", T("{} sp.", int(r.serija))),
                ("Sezonā", f2(r.vid_sez)), ("Nāk. sp.", f2(r.gaidamie_nakamaja)),
                ("Karstums kopā", f2(r.karstums, "{:.0f}")) if norma else ("Pret normu", f2(r.z, "{:+.1f}σ"))]

        def _uzr(k_):                                       # nosaukums ar paskaidrojumu (pieskaroties / uzvedot) – tie paši, kas tabulas virsrakstos
            h_ = pask.get(k_)
            return (f'<span class="tbh" tabindex="0"><small>{e(T(k_))}</small><span class="bubble">{e(T(h_))}</span></span>' if h_
                    else f'<small>{e(T(k_))}</small>')
        g = speles_df[speles_df["playerId"] == pid]
        spel = "".join(f'<span class="tbd-s"><b>{e(i18n.datums(pd.Timestamp(x.datums), "%d.%m"))}</b> {"vs" if x.vieta == "Mājās" else "@"} '
                       f'{e(str(x.pretinieks))} · {int(x.goals)}G {int(x.assists)}A</span>' for x in g.itertuples())
        sez = T("{} GP · {}G {}A {}P · {} shots", int(r.GP), int(r.G_sez), int(r.A_sez), int(r.P_sez), int(r.SOG_sez))
        return ('<div class="tbd-g">' + "".join(f'<span class="tbd-p">{_uzr(l_)}<b>{e(str(v_))}</b></span>' for l_, v_ in pari) + "</div>"
                + f'<div class="tbd-t"><small>{e(T("Kāpēc karsts"))}</small>{e(da.karstuma_teksts(r_, mkods))}</div>'
                + f'<div class="tbd-t"><small>{e(T("Sezonā"))}</small>{e(sez)}</div>'
                + (f'<div class="tbd-t"><small>{e(T("Pēdējās spēles"))}</small><span class="tbd-sl">{spel}</span></div>' if spel else "")
                + f'<div class="tbd-t tbd-l">{nav_saite("p", int(pid), "Open player card →", "pf-sai")}</div>')

    vis = pd.DataFrame({
        "#": range(1, len(res) + 1),
        "Spēlētājs": [_speletajs(r) for r in res.itertuples()],
        "Virs normas" if norma else "Karstums": [_karstums(r, r_) for r, (_, r_) in zip(res.itertuples(), res.iterrows())],
        f"Forma · {nos}": [_forma(pid) for pid in res.index],
        "G": res["G_w"].astype(int).values, "A": res["A_w"].astype(int).values, "P": res["P_w"].astype(int).values,
        "Metieni": res["SOG_w"].astype(int).values,
        "Sērija": [_serija(n) for n in res["serija"]],
        "Sezonā": res["vid_sez"].values,
        "Nāk. sp.": res["gaidamie_nakamaja"].values,
        **({"Karstums kopā": res["karstums"].values} if norma else {"Pret normu": res["z"].values}),
    })
    pask = {
        "Spēlētājs": f"Zem vārda: divas sarkanas liesmas – ļoti karsts, oranža liesma – karsts; zila māja / violeta lidmašīna ar skaitli – rādītājs tik mājas / izbraukuma spēlēs pēc kārtas (no {da.VIETAS_SERIJAS_SLIEKSNIS})",
        "Karstums": "Kopējais karstums 0–100 (forma pret līgu 40 %, virs savas normas 30 %, sērija 20 %, metieni 10 %): 30+ silts, 50+ karsts, 70+ ļoti karsts. "
                    "Uzvedot peli (telefonā – pieskaroties): kāpēc spēlētājs ir karsts un sezona īsumā",
        "Virs normas": "Index above his own norm (z): 1+ warm, 2+ hot, 3+ very hot. Hover (on a phone – tap): why the player is hot and the season at a glance",
        f"Forma · {nos}": f"Stabiņi – {nos} katrā loga spēlē (vecākā → jaunākā; ciāns = mājās, violets = izbraukumā; uzvedot peli – spēle)",
        "G": f"Vārti pēdējās {logs} spēlēs", "A": f"Piespēles pēdējās {logs} spēlēs", "P": f"Punkti pēdējās {logs} spēlēs",
        "Metieni": f"Metieni pēdējās {logs} spēlēs",
        "Sērija": f"Spēles pēc kārtas ar {'punktu' if mkods == 'punkti' else ('vārtiem' if mkods == 'vardi' else 'piespēli')}",
        "Sezonā": f"Vidēji {nos} spēlē visā sezonā",
        "Nāk. sp.": f"Gaidāmie {nos} nākamajā spēlē: 75% sezonas vidējais + 25% pēdējo spēļu vidējais (abi pievilkti pie līgas vidējā)",
        "Pret normu": "Index z: how much the player outperforms his own previous level in the window (0 = usual level, 2+ hot)",
        "Karstums kopā": "Overall heat score 0–100 (form vs league 40 %, above own norm 30 %, streak 20 %, shots 10 %): 30+ warm, 50+ hot, 70+ very hot",
    }
    vis["_kar"] = (res["z"] if norma else res["karstums"]).values           # paslēptas kolonnas – tikai kārtošanai
    vis["_ser"] = res["serija"].values
    df_html(vis, config={"_kar": None, "_ser": None},
            formati={"Sezonā": "{:.2f}", "Nāk. sp.": "{:.2f}", "Pret normu": "{:+.1f}σ", "Karstums kopā": "{:.0f}"}, paskaidr=pask,
            kart_papildus={"_kar": "Above norm (z)" if norma else "Karstums", "_ser": "Sērija"},
            kart_bez=("#",), pielip_kol=2, kart_vieta=kart_vieta,
            rindu_detalas=[_detalas(r, r_, pid) for r, (pid, r_) in zip(res.itertuples(), res.iterrows())])
    if any(int(p_) in trm for p_ in res.index):
        st.caption("IR / OUT / DTD – injury status from ESPN; players who are out have no next-game estimate.")
    st.caption(("Kārtots pēc kopējā karstuma (forma, sērija, virs savas normas, metieni). " if not norma else
                "Kārtots pēc tā, cik spēlētājs pārspēj savu līdzšinējo līmeni. ")
               + f"Logs: pēdējās 5 (ja spēlētājs nospēlējis mazāk, tiek ņemtas visas viņa spēles). "
               "Sezonas sākumā izlase ir maza, tāpēc rangs var strauji mainīties. Tā ir statistikas indikācija, nevis garantija.")


def _karsto_skaidrojums():
    st.markdown(
        "**Logs.** Vienmēr tiek skatītas spēlētāja pēdējās 5 spēles (ja nospēlēts mazāk – visas). Rādītājs – punkti, vārti vai piespēles "
        "(punkti = vārti + piespēles). Pozīcijas filtrs atdala uzbrucējus un aizsargus, jo aizsargiem līgas vidējais ir daudz zemāks.\n\n"
        "**Kārtot: Karstākie kopā** (noklusējums) – kopējais **karstums 0–100** no četrām daļām:\n"
        "1. **Forma pret līgu – 40 %.** Cik logā iegūts vairāk par līgas vidējo savā pozīcijā (ņemot vērā spēļu skaitu). "
        "Šī daļa atbild uz jautājumu “vai viņš tagad spēlē augstā līmenī”, tāpēc augšā ir arī zvaigznes (piem., McDavid), kas spēlē labi visu laiku.\n"
        "2. **Virs savas normas – 30 %.** Indekss z (sk. zemāk): cik spēlētājs pārspēj pats sevi. Ja viņš spēlē zem savas normas, šī daļa nedaudz atņem.\n"
        "3. **Sērija – 20 %.** Spēles pēc kārtas ar rādītāju; pilnu svaru dod ~10 spēļu sērija (līdz 15 – vēl nedaudz vairāk).\n"
        "4. **Pamatotība – 10 %.** Vai metienu skaits logā audzis pret sezonas vidējo (līdz ±50 %). Vairāk metienu nozīmē, ka forma nav tikai veiksme. "
        "Piespēlēm metieni neko nepasaka, tāpēc tur šī daļa visiem ir vienāda.\n\n"
        f"Līmeņi: **70+** ļoti karsts {_ik_html('f', 'f3')}, **50–69** karsts {_ik_html('f', 'f2')}, **30–49** silts, zem 30 – parasti.\n\n"
        "**Kārtot: Virs savas normas** – tikai indekss **z** = (faktiskais − gaidāmais) / √gaidāmais. Gaidāmais = spēlētāja iepriekšējo spēļu vidējais "
        "(pirms loga), pievilkts pie līgas vidējā ar 10 spēlēm, lai jaunam vai maz spēlējušam spēlētājam tas būtu tuvu līgas vidējam; reizināts ar spēlēm logā. "
        f"0 = parasts līmenis, **1+** silts, **2+** karsts {_ik_html('f', 'f2')}, **3+** ļoti karsts {_ik_html('f', 'f3')}. Šajā režīmā augšā ir tie, kas pēkšņi spēlē daudz labāk nekā parasti "
        "(arī vidējie spēlētāji), bet zvaigzne, kas spēlē savā ierastajā augstajā līmenī, ir zemāk.\n\n"
        "**Kas tiek sarakstā.** Vismaz izvēlētais spēļu skaits logā (izvēle “Min. spēles”) un rādītājs vismaz **2 dažādās** spēlēs – viena “uzspridzināta” spēle nepadara karstu. "
        f"Papildus tiek iekļauti spēlētāji ar rādītāju **{da.VIETAS_SERIJAS_SLIEKSNIS}+ mājas** {_ik_html('m', 'm')} vai **izbraukuma** {_ik_html('v', 'v')} spēlēs pēc kārtas "
        "(skaitot tikai attiecīgās vietas spēles), pat ja kopējā forma nav izcila. Rāda līdz 50 spēlētājiem.\n\n"
        "**Simboli un kolonnas**\n"
        f"- Zem vārda: komanda un pozīcija; {_ik_html('f', 'f3')} ļoti karsts, {_ik_html('f', 'f2')} karsts; {_ik_html('m', 'm', '4')} / {_ik_html('v', 'v', '5')} – "
        "rādītājs tik mājas / izbraukuma spēlēs pēc kārtas (krāsas kā formas stabiņiem). Uzvedot peli uz ikonas – paskaidrojums.\n"
        "- **Karstums:** skaitlis 0–100 un josla (režīmā “Virs savas normas” – indekss z). Uzvedot peli (telefonā – pieskaroties) – **“Kāpēc karsts”**: "
        "cik iegūts logā, sērijas, vai auguši metieni (pamatots) vai ļoti augsts šaušanas % (var būt veiksme), vai audzis laiks laukumā (+1 min un vairāk), "
        "un sezona īsumā.\n"
        "- **Forma:** 5 stabiņi – katra loga spēle no vecākās (pa kreisi) uz jaunāko; augstums = rādītājs spēlē, ciāns – mājās, violets – izbraukumā, "
        "zems pelēks – 0. Uzvedot peli uz stabiņa – datums, pretinieks, G un A.\n"
        "- **G, A, P, Metieni:** vārti, piespēles, punkti un metieni logā.\n"
        "- **Sērija:** spēles pēc kārtas ar rādītāju (no jaunākās); ar liesmu – 5 un vairāk. **Sezonā:** vidēji spēlē visā sezonā.\n"
        "- **Nāk. sp.:** gaidāmais nākamajā spēlē = 75 % sezonas vidējais + 25 % loga vidējais (abi pievilkti pie līgas vidējā). "
        "Hokejā forma saglabājas tikai nedaudz – liela daļa uzliesmojumu ir veiksme, tāpēc prognoze ir piesardzīga.\n"
        "- **Pret normu:** indekss z – cik spēlētājs logā pārspēj savu līdzšinējo līmeni.\n"
        "- **Augšā kartītes:** karstākais spēlētājs tabulā un līgas līderi (visi spēlētāji, kas spēlēja savas komandas pēdējā spēlē): visvairāk vārtu "
        "un metienu pēdējās 5 spēlēs (līkne – pa spēlēm) un garākā pašreizējā punktu sērija.\n\n"
        "**Ņem vērā.** Sezonas sākumā izlase ir maza, tāpēc vietas var strauji mainīties. Pretinieku stiprums netiek ņemts vērā. "
        "Tā ir statistikas indikācija, nevis garantija.", unsafe_allow_html=True)
