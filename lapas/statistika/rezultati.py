# NHL stats – lapas/rezultati.py: lapa Results.
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

# ============================================================================
# LAPA: REZULTĀTI
# ============================================================================
def _rz_josla(nos, a, h, fa=None, fh=None, vairak_labak=True):
    """Viena spoguļjosla spēles kartītē: viesi (ciāns, pa kreisi) pret mājiniekiem (violets, pa labi); labākā vērtība izcelta."""
    if a is None or h is None or pd.isna(a) or pd.isna(h):
        return ""
    a_, h_ = float(a), float(h)
    kopa = a_ + h_
    sa = 50.0 if kopa <= 0 else a_ / kopa * 100
    wa, wh = (a_ > h_, h_ > a_) if vairak_labak else (a_ < h_, h_ < a_)
    fa = f"{a_:.0f}" if fa is None else fa
    fh = f"{h_:.0f}" if fh is None else fh
    return (f'<div class="rzb-j"><span class="v{" w" if wa else ""}">{fa}</span><div class="rzb-m"><div class="rzb-l">{_html.escape(nos)}</div>'
            f'<div class="rzb-b"><i class="a" style="width:{sa:.1f}%"></i><i class="h" style="width:{100 - sa:.1f}%"></i></div></div>'
            f'<span class="v r{" w" if wh else ""}">{fh}</span></div>')


def rez_kartite_html(r, et, uid, detalas_html="", atverts=False, fokuss=False, info=None):
    """
    Spēles kartīte Rezultātos (kopš v1.1.60 – B variants): pa kreisi statuss, komandas, liels rezultāts un periodi; pa labi
    spoguļjoslas (metieni, vairākums, noraidījumi, sitieni, iemetieni, bloķētie metieni – pamatlaikā, viesi–mājinieki);
    apakšā spēles zvaigznes un poga "Detaļas" (vārti, labākie spēlētāji, vārtsargi, tiesneši atveras zem kartītes).
    """
    e = _html.escape
    home, away = r["home_team"], r["away_team"]
    ht, at = int(r["home_total"]), int(r["away_total"])
    ka, kh = ("w" if at > ht else "l"), ("w" if ht > at else "l")

    def sk(nos):
        v = r.get(nos)
        return None if v is None or pd.isna(v) else float(v)

    per = "".join(f'<span class="rzb-pc"><small>{p}P</small>{int(r[f"away_p{p}"])}:{int(r[f"home_p{p}"])}</span>' for p in (1, 2, 3))
    ot_rinda = ""
    if et:
        per += f'<span class="rzb-pc o"><small>{e(et)}</small>{int(r.get("away_ot", 0) or 0)}:{int(r.get("home_ot", 0) or 0)}</span>'
        ot_d = [x for x in ((f"metieni {sk('away_sog_ot'):.0f}–{sk('home_sog_ot'):.0f}" if sk("away_sog_ot") is not None and sk("home_sog_ot") is not None else None),
                            (f"noraidījumi {sk('away_pen_ot'):.0f}–{sk('home_pen_ot'):.0f}" if sk("away_pen_ot") is not None and sk("home_pen_ot") is not None else None)) if x]
        if ot_d:
            ot_rinda = f'<div class="rzb-ot">{e(T("Papildlaiks tikai informācijai"))}: {e(" · ".join(T(x) for x in ot_d))}</div>'
    pen_a, pen_h = sk("away_pen_count"), sk("home_pen_count")
    if pen_a is None or pen_h is None:
        pen_a = None if sk("away_pim_total") is None else round(sk("away_pim_total") / 2)
        pen_h = None if sk("home_pim_total") is None else round(sk("home_pim_total") / 2)
    pp = lambda p: (f"{sk(p + '_ppg'):.0f}/{sk(p + '_pp_opp'):.0f}" if sk(p + "_pp_opp") is not None else None)      # noqa: E731
    joslas = "".join((
        _rz_josla(T("Metieni"), sk("away_sog_total"), sk("home_sog_total")),
        _rz_josla(T("Vairākums"), sk("away_ppg"), sk("home_ppg"), pp("away"), pp("home")),
        _rz_josla(T("Noraidījumi"), pen_a, pen_h, vairak_labak=False),
        _rz_josla(T("Hits"), sk("away_hits"), sk("home_hits")),
        _rz_josla(T("Faceoffs %"), sk("away_faceoff_pct"), sk("home_faceoff_pct")),
        _rz_josla(T("Blocked shots"), sk("away_blocked_shots"), sk("home_blocked_shots"))))
    zv = [r.get(f"star{i}") for i in (1, 2, 3)]
    zv = " · ".join(e(z) for z in zv if isinstance(z, str) and z)
    zv_html = (f'<span class="rzb-zv" title="{e(T("Spēles zvaigznes"))}"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
               f'<path d="M12 2.8l2.8 5.8 6.3.9-4.6 4.4 1.1 6.3L12 17.2l-5.6 3 1.1-6.3L2.9 9.5l6.3-.9z"/></svg>{zv}</span>') if zv else "<span></span>"

    def komanda(kods, uzv, puse):
        href = e(iekseja_saite("team", team=kods))
        return (f'<a class="rzb-tm {uzv}" data-nav="t:{e(str(kods))}" href="{href}" target="_blank" rel="noopener" title="{e(T("Atvērt komandas statistiku"))}">'
                f'<img class="rzb-logo" src="{e(da.logo_url(kods))}" alt="{e(kods)}"><b>{e(da.pilns_nosaukums(kods))}</b><small>{e(T(puse))}</small></a>')
    statuss = T("Beigusies") + (f" · {et}" if et else "")
    return (f'<div class="rzb{" fok" if fokuss else ""}" id="spele_{uid}"><input type="checkbox" class="rzb-tg" id="det_{uid}"{" checked data-fok=1" if atverts else ""}>'
            f'<div class="rzb-g"><div class="rzb-k"><div class="rzb-aug"><span class="rzb-st{" ot" if et else ""}">{e(statuss)}</span>'
            f'<span class="rzb-info">{e(info or "")}</span></div>'
            f'<div class="rzb-c"><div class="rzb-mt">{komanda(away, ka, "Viesi")}<div class="rzb-sc"><span class="{ka}">{at}</span><em>:</em><span class="{kh}">{ht}</span></div>'
            f'{komanda(home, kh, "Mājas")}</div><div class="rzb-p">{per}</div>{ot_rinda}</div></div>'
            f'<div class="rzb-s">{joslas}<div class="rzb-ap">{zv_html}<label class="rzb-dp" for="det_{uid}">{e(T("Detaļas"))}'
            f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 9l6 6 6-6"/></svg>'
            f'</label></div></div></div><div class="rzb-det">{detalas_html}</div></div>')


def rezultatu_statuss():
    """Rinda Rezultātu lapā: kad dati atjaunināti, kuras spēles tajos ir, cik pabeigtu spēļu vēl gaida rezultātu un kad nākamā atjaunināšana."""
    f = lambda t: i18n.datums(t, "%d.%m. %H:%M")                                                 # noqa: E731
    atjaun, nak = atjaunosanas_laiki()                 # kopīgs ar joslas čipu "Atjaunots"
    sak = RAW["datums_lv"].dt.date
    teksts = (f"Pēdējā atjaunošana: {f(atjaun)} · " if atjaun else "") + f"Rezultāti līdz {sak.max():%d.%m.} ({len(RAW)} spēles)"
    return teksts + f" · Nākamā atjaunošana: {f(nak)}."


def lapa_rezultati():
    e = _html.escape
    datumi = RAW["datums_lv"].dt.date
    mind, maxd = datumi.min(), max(datumi.max(), da.sodien_lv())
    # (v1.1.162) izvēlētā diena ir arī adresē (?date=2026-12-21): pēc "Atpakaļ" no komandas lapas, F5 un saitē paliek tā pati diena
    noklus = min(da.sodien_lv(), datumi.max())
    if "rez_datums" not in st.session_state or st.session_state.get("_rez_qp") != st.query_params.get("date"):      # ienāca lapā vai adresi mainīja pārlūks
        try:
            q_d = datetime.date.fromisoformat(st.query_params.get("date") or "")
        except ValueError:
            q_d = None
        st.session_state["rez_datums"] = q_d if q_d and mind <= q_d <= maxd else noklus
    qp = st.query_params.get("spele")                              # saite no burbuļa: /rezultati?spele=ID
    if qp and st.session_state.get("rez_qp_apstradats") != qp:
        st.session_state["rez_qp_apstradats"] = qp
        try:
            rinda_ = RAW[RAW["game_id"] == int(qp)]
            if not rinda_.empty:
                st.session_state["rez_datums_pending"] = rinda_.iloc[0]["datums_lv"].date()
                st.session_state["rez_fokuss"] = int(qp)
        except (TypeError, ValueError):
            pass
    if "rez_datums_pending" in st.session_state:                  # pāreja no citas lapas vai saites (piem., komandas pēdējā spēle)
        st.session_state["rez_datums"] = min(max(st.session_state.pop("rez_datums_pending"), mind), maxd)

    def nobide(dienas):
        st.session_state["rez_datums"] = min(max(st.session_state["rez_datums"] + timedelta(days=dienas), mind), maxd)
        st.session_state.pop("rez_fokuss", None)

    with st.container(key="galva_rez"):                             # galva: pa kreisi virsraksts, pa labi dienu josla (kā maketā)
        lapas_virsraksts("results")
        with st.container(key="gdala_rez"):
            with st.container(key="datums_josla"):
                st.button("❮ Previous day", on_click=nobide, args=(-1,))
                # datums: redzamo izskatu zīmē CSS (::after), pats Streamlit lauks ir neredzams un aizpilda rāmīti, tāpēc kalendārs atveras uzreiz
                with st.container(key="datums_lauks"):
                    st.date_input("Datums", min_value=mind, max_value=maxd, key="rez_datums", format="DD.MM.YYYY",
                                  label_visibility="collapsed")
                st.button("Next day ❯", on_click=nobide, args=(1,))

    dat = st.session_state["rez_datums"]
    fok_ = st.session_state.get("rez_fokuss")
    adr = {k_: st.query_params.get_all(k_) for k_ in list(st.query_params) if k_ not in ("date", "spele")}
    if "spele" in st.query_params and fok_ is not None and (RAW.loc[datumi == dat, "game_id"] == fok_).any():
        adr["spele"] = str(st.query_params["spele"])
    if dat != noklus:
        adr["date"] = dat.isoformat()
    if adr.get("date") != st.query_params.get("date") or ("spele" in adr) != ("spele" in st.query_params):
        st.query_params.from_dict(adr)
    st.session_state["_rez_qp"] = adr.get("date")
    st.markdown(f"<style>.st-key-datums_lauks::after {{ content: '{dat:%d.%m.%Y}'; }}</style>", unsafe_allow_html=True)
    dienas_speles = RAW[datumi == dat].sort_values(["sakums_lv", "game_id"])
    try:
        statuss = rezultatu_statuss()
    except Exception:
        statuss = ""
    dv = f"{T(da.DIENAS[dat.weekday()])}, {i18n.datums(pd.Timestamp(dat), '%d.%m.%Y')}"
    st.markdown(f'<div class="rz-dj"><div class="rz-dv">{e(dv)}' + (f'<small>{e(T("{} spēles", len(dienas_speles)))}</small>' if len(dienas_speles) else "")
                + f'</div><div class="rz-ds">{e(T(statuss))}</div></div>', unsafe_allow_html=True)
    if dienas_speles.empty:
        st.info("No completed games on this date.")
        return
    fokuss = st.session_state.get("rez_fokuss")
    if fokuss is not None and (dienas_speles["game_id"] == fokuss).any():        # izvēlētā spēle ir pirmā, izcelta un ar atvērtām detaļām
        dienas_speles = pd.concat([dienas_speles[dienas_speles["game_id"] == fokuss], dienas_speles[dienas_speles["game_id"] != fokuss]])
    else:
        fokuss = None

    varti = ielasit_papildu("varti", VERSIJA)
    sk = ielasit_papildu("speletaji", VERSIJA)
    vg = ielasit_papildu("vartsargi", VERSIJA)
    ties = ielasit_papildu("tiesnesi", VERSIJA)

    kartites = []
    for _, r in dienas_speles.iterrows():
        home = r["home_team"]
        et = da.beigu_etikete(r["spele_beidzas"])
        gid = r["game_id"]
        ir_fokuss = fokuss is not None and gid == fokuss
        # detaļas: atveras ar pogu "Detaļas" kartītes apakšā
        det = []
        if ties is not None:
            tv = ties[(ties["game_id"] == gid) & (ties["loma"] == "referee")]["vards"].tolist()
            if tv:
                det.append("<p><b>Tiesneši:</b> " + _html.escape(", ".join(tv)) + "</p>")
        if varti is not None:
            v = varti[varti["game_id"] == gid]
            if not v.empty:
                det.append('<p class="mc-dh">Vārti</p>' + rtabula_html(pd.DataFrame({
                    "Per.": v["period"].astype(str) + v["period_type"].map(lambda x: "" if x == "REG" else f" {x}"),
                    "Laiks": v["laiks"], "Komanda": v["komanda"], "Autors": v["scorer"],
                    "Piespēles": (v["assist1"].fillna("") + ", " + v["assist2"].fillna("")).str.strip(", "),
                    "Situācija": v["strength"].str.upper(),
                    "Rez. pēc vārtiem": v["away_score"].astype("Int64").astype(str) + "–" + v["home_score"].astype("Int64").astype(str)})))
        if sk is not None:
            s = sk[sk["game_id"] == gid].sort_values(["points", "goals", "sog"], ascending=False).head(6)
            if not s.empty:
                det.append('<p class="mc-dh">Labākie spēlētāji</p>' + rtabula_html(s[["vards", "team", "goals", "assists", "points", "sog", "toi"]].rename(columns={
                    "vards": "Spēlētājs", "team": "Komanda", "goals": "G", "assists": "A",
                    "points": "P", "sog": "Metieni", "toi": "TOI spēlē"})))
        if vg is not None:
            g = vg[(vg["game_id"] == gid) & (vg["shotsAgainst"].fillna(0) > 0)].copy()
            if not g.empty:
                g["SV %"] = (g["saves"] / g["shotsAgainst"] * 100).round(1)
                det.append('<p class="mc-dh">Vārtsargi</p>' + rtabula_html(g[["vards", "team", "saves", "shotsAgainst", "SV %", "decision"]].rename(columns={
                    "vards": "Vārtsargs", "team": "Komanda", "saves": "Atvairīti",
                    "shotsAgainst": "Metieni pret", "decision": "Iznākums"})))
        info = None
        if pd.notna(r.get("sakums_lv")):
            vieta = ", ".join(x for x in (r.get("arena") if isinstance(r.get("arena"), str) else "",
                                           T(lokacijas.LOKACIJAS.get(home, {}).get("pilseta", "")) if lokacijas is not None else "") if x)
            info = f"{r['sakums_lv']:%H:%M}" + (f" · {vieta}" if vieta else "")
        kartites.append(rez_kartite_html(r, et, gid, "".join(det) or "<p>Detaļu vēl nav.</p>", atverts=ir_fokuss, fokuss=ir_fokuss, info=info))
    st.markdown('<div class="rz-r">' + "".join(kartites) + "</div>", unsafe_allow_html=True)
