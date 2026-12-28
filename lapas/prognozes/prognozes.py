# NHL stats – lapas/prognozes/prognozes.py: lapa Predictions (prognozes, picks).
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

# ============================================================================
# LAPA: PROGNOZES
# ============================================================================
@st.cache_data(show_spinner=False, max_entries=1)
def _metieni_db_dalas(versija):
    """(v1.1.162) Iepriekšējo sezonu metieni, apkopoti pa spēlēm (xG): mainās tikai, kad arhivē sezonu, tāpēc pēc katras spēļu dienas modelis
    pārlasa tikai šīs sezonas metienus."""
    import xg as xgm
    mod, out = xgm.ielasit_modeli(), []
    for sez in da.vestures_sezonas() if mod else []:
        t = da.ielasit_tabulu("metieni", da.VESTURES_MAPE / sez, xgm.MODELA_KOL)
        if t is not None and not t.empty:
            out.append(xgm.xg_dalas(t, mod))
    return out


@st.cache_data(show_spinner=False, max_entries=2)
def modela_dati(versija):
    """Modeļa spēļu tabula (DB + šī sezona), parametri un reitingi uz šodienu (kešots pēc datu versijas)."""
    raw_db, df_db = ielasit_db_visu(versija)
    raw_t, df_t, kal_ = ielasit_visu(versija)
    dalas = [x for x in (raw_db, raw_t) if x is not None and not x.empty]
    if not dalas:
        return None, None, None, None, None, None
    vg_d = [x for x in (da.ielasit_db_tabulu("vartsargi"), da.ielasit_tabulu("vartsargi")) if x is not None and not x.empty]
    p, meta = modelis.ielasit_parametrus()
    metieni, xmod, m_db = None, None, []
    if modelis.vajag_metienus(p):                          # metienus (xG) ielādē tikai, ja kalibrētais modelis tos izmanto
        import xg as xgm
        xmod = xgm.ielasit_modeli()
        m_db = _metieni_db_dalas((da.vestures_versija("metieni"), da._mt(da.VESTURES_MAPE / "xg_modelis.json")))
        metieni = da.ielasit_tabulu("metieni", kolonnas=xgm.MODELA_KOL)
    raw_all = pd.concat(dalas, ignore_index=True)
    sez = max(int(raw_all["sezona"].max()), da.gaidama_sezona(kal_))     # (v1.1.161) pirms jaunās sezonas 1. spēles pagājusī jau ir "iepriekšējā"
    sp_d = [x for x in (da.ielasit_db_tabulu("speletaji", modelis.SPELETAJU_KOL), da.ielasit_tabulu("speletaji", kolonnas=modelis.SPELETAJU_KOL))
            if x is not None and not x.empty]
    g, mod, vr, vu, p = modelis.sagatavot(raw_all, pd.concat(vg_d, ignore_index=True) if vg_d else None, metieni, p,
                                          pd.Timestamp.now(tz=da.LV_TZ).tz_localize(None).normalize(), sez, xmod,
                                          speletaji=pd.concat(sp_d, ignore_index=True) if sp_d else None,   # sastāvs (kopš 10.12.2026)
                                          traumas=da.ielasit_tabulu("fantasy_espn"), metienu_dalas=m_db)
    rindas = pd.concat([x for x in (df_db, df_t) if x is not None and not x.empty], ignore_index=True).sort_values(["datums", "game_id"])
    return g, mod, (p, meta), rindas, vr, vu


def _speles_faktori(home, away, sakums):
    """Atpūta un ceļš katrai komandai pirms šīs spēles (aizvadītās + kalendārā ieplānotās spēles)."""
    out = {}
    for puse, kods in (("h", home), ("a", away)):
        pirms = komandas_speles_pirms(kods, pd.Timestamp(sakums))
        b2b = cels = 0
        if pirms:
            iepr = pirms[-1]
            dienas = (_et_datums(sakums) - _et_datums(iepr[0])).days
            b2b = int(dienas == 1)
            if dienas <= 2 and lokacijas is not None and lokacijas.attalums_km(iepr[1], home) >= modelis.GARS_CELS_KM:
                cels = 1
        out[f"b2b_{puse}"], out[f"cels_{puse}"] = b2b, cels
    return out


GK_IK = {
    "vartsargs": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" aria-hidden="true"><rect x="3.5" y="6" width="17" height="12" rx="2"/><path d="M3.5 10h17M9 6v12M15 6v12"/></svg>',
    "ok": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>',
    "br": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linejoin="round" aria-hidden="true"><path d="M12 4l9 16H3L12 4z"/><path d="M12 10v4.2M12 17v.4" stroke-linecap="round"/></svg>',
    "sastavs": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0M15.5 4.6a3.5 3.5 0 0 1 0 6.8M18 14.3a6.5 6.5 0 0 1 3.5 5.7"/></svg>',
    "info": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="8.5"/><path d="M12 11v5M12 8v.4"/></svg>',
}


def _gk_cips(teksts, veids="", ikona=None):
    ik = GK_IK.get(ikona or veids or "info", "")
    return f'<span class="gk-ch{(" " + veids) if veids else ""}">{ik}{_html.escape(teksts)}</span>'


def _tirgus_dati(home, away, pr):
    """Tirgus (Pinnacle bez uzcenojuma vai vidējais) šai spēlei: {"1x2": {...}, "ml": {...}, "tot": (līnija, tirgus over, modelis over)} vai None."""
    x = speles_koeficienti(home, away)
    if x is None or x["majas"].iloc[0] != home:          # kalendārā mājinieki ir pirmā komanda; drošībai pārbaude
        return None
    out = {}
    k = {izn: _pinnacle_vai_vid(x, "1x2", izn)[0] for izn in ("1", "X", "2")}
    if all(k.values()):
        out["1x2"] = modelis.tirgus_varbutibas(k)
    km = {izn: _pinnacle_vai_vid(x, "ml", izn)[0] for izn in ("1", "2")}
    if all(km.values()):
        out["ml"] = modelis.tirgus_varbutibas(km)
    tot = x[(x["tirgus"] == "tot") & (x["bukmeikers"] == "pinnacle")]
    if tot.empty:
        tot = x[x["tirgus"] == "tot"]
    if not tot.empty:
        lin = float(tot["linija"].mode().iloc[0])
        ko = {i: _pinnacle_vai_vid(x, "tot", i, lin)[0] for i in ("over", "under")}
        tvo = modelis.tirgus_varbutibas(ko) if all(ko.values()) else None
        mo = modelis.pilnas_speles_over(pr, lin)
        if tvo and mo is not None:
            out["tot"] = (lin, tvo["over"], mo)
    return {k_: v_ for k_, v_ in out.items() if v_} or None


def _ar_zimi(v, proc=False):
    """(v1.1.168) Vesels skaitlis ar zīmi: "+2" / "-1"; nulle – bez zīmes ("0", nevis "-0"). proc=True – daļa kā procenti ("+2%")."""
    x = f"{v:+.0%}" if proc else f"{v:+.0f}"
    return x[1:] if x.strip("+-%") == "0" else x


def _starpiba_html(d):
    kl = " pl" if d >= 5 else (" mn" if d <= -5 else "")
    return f'<span class="d{kl}">{_ar_zimi(d)} pp</span>'


def prognozes_karte_html(home, away, sakums, tiesn_txt, pr, nor, mod, vartsargi=None, tirgus=None):
    """Spēles prognozes kartīte (jaunais dizains kopš v1.1.58): viesi pa kreisi, mājinieki pa labi; 1X2 josla; uzvarētājs ar OT un
    kopējie vārti pret tirgu; čipi – vārtsargi, sastāvs, atpūta, ceļš, H2H, tiesneši; "Visi tirgi" – visas līnijas un periodi."""
    e = _html.escape
    f = pr["faktori"]
    cipi = []
    if vartsargi:
        for kom, sar, stat in vartsargi:
            sar = [z for z in sar or [] if z[1]]                    # (v1.1.161) bez vēl nezināma vārtsarga
            if sar:
                pid, vards, pv, _ = max(sar, key=lambda z: z[2])
                uzv = vards.split(" ")[-1] if vards else "?"
                if stat == "Confirmed":
                    cipi.append(_gk_cips(T(f"{kom} {uzv} ✓ apstiprināts"), "ok", "vartsargs"))
                else:
                    cipi.append(_gk_cips(T(f"{kom} {uzv} (gaidāms)" if stat else f"{kom} {uzv} ~{pv * 100:.0f}% pēc rotācijas"), "", "vartsargs"))
    fv_h, fv_a = f.get("vartsargi", (1.0, 1.0))
    if abs(fv_h - 1) >= 0.02 or abs(fv_a - 1) >= 0.02:
        cipi.append(_gk_cips(T(f"vārtsargu ietekme: {home} vārti {_ar_zimi(fv_h - 1, True)}, {away} vārti {_ar_zimi(fv_a - 1, True)}"), "", "vartsargs"))
    sk_h, sk_a, sd_h, sd_a, inf_h, inf_a = f.get("sastavs") or (1.0, 1.0, 0.0, 0.0, None, None)
    if abs(sk_h - 1) >= 0.02 or abs(sk_a - 1) >= 0.02:
        cipi.append(_gk_cips(T(f"sastāvs: {home} vārti {_ar_zimi(sk_h - 1, True)}, {away} vārti {_ar_zimi(sk_a - 1, True)}"),
                             "info" if max(sk_h, sk_a) > 1.02 and min(sk_h, sk_a) >= 0.98 else "", "sastavs"))
    for kom, inf, sd in ((home, inf_h, sd_h), (away, inf_a, sd_a)):
        if inf and inf["trukst"] and sd <= -5:                  # svarīgākie trūkstošie (pēc ierastā laika laukumā)
            iss = {"INJURY_RESERVE": "IR", "SUSPENSION": "SUSP", "DAY_TO_DAY": "DTD"}          # ESPN statuss īsi
            cipi.append(_gk_cips(T(f"{kom} trūkst: " + ", ".join(v + (f" ({iss.get(st_, st_)})" if st_ else "") for v, _, st_ in inf["trukst"][:3])), "br"))
    for kom, atsl in ((home, "b2b_h"), (away, "b2b_a")):
        if f[atsl]:
            cipi.append(_gk_cips(T(f"{kom}: otrā spēle pēc kārtas"), "br"))
    for kom, atsl in ((home, "cels_h"), (away, "cels_a")):
        if f[atsl]:
            cipi.append(_gk_cips(T(f"{kom}: garš ceļš")))
    if f["po"]:
        cipi.append(_gk_cips(T("play-off")))
    kh, ka, n_h2h = f["h2h"]
    if n_h2h and (abs(kh - 1) > 0.005 or abs(ka - 1) > 0.005):
        cipi.append(_gk_cips(T(f"H2H ({n_h2h} sp.): {home} {_ar_zimi(kh - 1, True)}, {away} {_ar_zimi(ka - 1, True)}")))
    if nor and abs(nor["tiesnesu_koef"] - 1) > 0.005:
        cipi.append(_gk_cips(T(f"tiesneši: noraidījumi {_ar_zimi(nor['tiesnesu_koef'] - 1, True)}")))

    tic = {"Augsta": ("", "High confidence"), "Vidēja": ("vid", "Medium confidence"), "Zema": ("zem", "Low confidence")}[pr["ticamiba"]]
    sak = pd.Timestamp(sakums)
    galva = (f'<div class="gk-h"><span><b>{sak:%H:%M}</b> · {e(i18n.datums(sak, "%d.%m."))}</span>'
             f'<span class="gk-tic {tic[0]}" title="{e(T("Mazākais šīs sezonas spēļu skaits abām komandām: {}", pr["n_min"]))}"><i></i>{e(T(tic[1]))}</span></div>')
    kom = (f'<div class="gk-t"><div class="gk-k"><img src="{e(da.logo_url(away))}" alt=""><span><b><span class="gl">{e(da.pilns_nosaukums(away))}</span>'
           f'<span class="gs">{e(away)}</span></b>'
           f'<small>{e(T("Viesi"))}</small></span></div>'
           f'<div class="gk-x"><b>{pr["la"]:.2f}<span>:</span>{pr["lh"]:.2f}</b><small>{e(T("Gaidāmie vārti"))}</small></div>'
           f'<div class="gk-k m"><img src="{e(da.logo_url(home))}" alt=""><span><b><span class="gl">{e(da.pilns_nosaukums(home))}</span>'
           f'<span class="gs">{e(home)}</span></b>'
           f'<small>{e(T("Mājās"))}</small></span></div></div>')
    x = pr["1x2"]
    kf = modelis.koeficients
    adm = ir_funkcija("tirgus")                    # (v1.1.87) taisnīgie koeficienti un tirgus – tikai admin; publiski – tikai varbūtības
    sk_ = (lambda v: f'<small>{kf(v):.2f}</small>') if adm else (lambda v: "")      # noqa: E731
    josla = (f'<div class="gk-p"><span>{e(T("{} uzvara", away))} <b>{x["2"] * 100:.0f}%</b>{sk_(x["2"])}</span>'
             f'<span>{e(T("Neizšķirts"))} <b>{x["X"] * 100:.0f}%</b>{sk_(x["X"])}</span>'
             f'<span>{e(T("{} uzvara", home))} <b>{x["1"] * 100:.0f}%</b>{sk_(x["1"])}</span></div>'
             f'<div class="gk-j" title="{e(T("Pamatlaikā"))}"><i class="a" style="flex:{x["2"]:.4f}"></i><i class="x" style="flex:{x["X"]:.4f}"></i>'
             f'<i class="h" style="flex:{x["1"]:.4f}"></i></div>')
    tm = ""
    if tirgus and tirgus.get("1x2"):
        tv = tirgus["1x2"]
        dal = []
        for izn, nos in (("2", away), ("X", "X"), ("1", home)):
            d = (x[izn] - tv[izn]) * 100
            kl = "pl" if d >= 5 else ("mn" if d <= -5 else "")
            dal.append(f'{e(nos)} {tv[izn] * 100:.0f}% <span class="{kl}">({_ar_zimi(d)})</span>')
        tm = (f'<div class="gk-tm" title="{e(T("Tirgus varbūtības no Pinnacle koeficientiem bez uzcenojuma; iekavās – modelis mīnus tirgus, procentpunktos"))}">'
              f'{e(T("Tirgus pamatlaikā"))}: ' + " · ".join(dal) + "</div>")
    # flīzes: uzvarētājs ar OT (favorīts) un kopējie vārti
    o = pr["ar_ot"]
    fav, fk = (home, "1") if o["1"] >= o["2"] else (away, "2")
    if tirgus and tirgus.get("ml"):
        tml = tirgus["ml"][fk]
        v1 = (f'<b>{o[fk] * 100:.0f}%</b><span>{e(T("tirgus"))} {tml * 100:.0f}%</span>' + _starpiba_html((o[fk] - tml) * 100))
    elif adm:
        v1 = f'<b>{o[fk] * 100:.0f}%</b><span>{e(T("taisnīgais koef."))} {kf(o[fk]):.2f}</span>'
    else:
        v1 = f'<b>{o[fk] * 100:.0f}%</b><span>in regulation {x[fk] * 100:.0f}%</span>'
    fl1 = f'<div class="gk-fl"><div class="u">{e(T("{} uzvara ar OT", fav))}</div><div class="v">{v1}</div></div>'
    if tirgus and tirgus.get("tot"):
        lin, tvo, mo = tirgus["tot"]
        v2 = (f'<b>{mo * 100:.0f}%</b><span>over {lin:g} · {e(T("tirgus"))} {tvo * 100:.0f}%</span>' + _starpiba_html((mo - tvo) * 100))
        u2 = T("Total goals (incl. OT)")
    else:
        t55 = pr["totali"][5.5]
        v2 = f'<b>{pr["lh"] + pr["la"]:.2f}</b><span>{e(T("gaidāmie vārti"))} · over 5.5 {t55["over"] * 100:.0f}%</span>'
        u2 = T("Total goals")
    fl2 = f'<div class="gk-fl"><div class="u">{e(u2)}</div><div class="v">{v2}</div></div>'
    flizes = f'<div class="gk-f">{fl1}{fl2}</div>'
    # visi tirgi (kā līdz šim)
    rinda = lambda nos, *v: f'<tr><td>{e(nos)}</td>' + "".join(f"<td>{_pk(z)}</td>" for z in v) + "</tr>"   # noqa: E731
    tot = "".join(rinda(f"Totāls {lin}", pr["totali"][lin]["over"], pr["totali"][lin]["under"]) for lin in (4.5, 5.5, 6.5))
    pm = pr["plus_minus"]
    pml = (rinda(f"{home} −1.5 / {away} +1.5", pm["1 −1.5"], pm["2 +1.5"]) + rinda(f"{away} −1.5 / {home} +1.5", pm["2 −1.5"], pm["1 +1.5"]))
    otl = rinda("Papildlaiks (jā / nē)", pr["papildlaiks"]["ja"], pr["papildlaiks"]["ne"]) if "papildlaiks" in pr else ""
    top = " ".join(f'<span class="pk-top">{s_}<small>{pv * 100:.0f}%</small></span>' for pv, s_ in pr["top"])
    per = "".join(f'<tr><td>{nr}. periods <small>({v["gaidami"]:.2f})</small></td>'
                  + "".join(f'<td>{_pk(v[lin]["over"])}</td>' for lin in (0.5, 1.5, 2.5)) + "</tr>" for nr, v in pr["periodi"].items())
    o_ = pr["ar_ot"]
    ar_ot = (f'<table class="pk-t"><tr><th>{e(T("Uzvarētājs ar OT"))}</th><th></th><th></th></tr>'
             f'<tr><td>{e(away)} / {e(home)}</td><td>{_pk(o_["2"])}</td><td>{_pk(o_["1"])}</td></tr></table>')
    nor_html = ""
    if nor:
        nor_html = (f'<div class="pk-sek"><div class="pk-h">Noraidījumi (minor, pamatlaiks)</div>'
                    f'<div class="pk-piez">Gaidāmie: <b>{nor["kopa"]:.1f}</b> ({home} {nor["majas"]:.1f} · {away} {nor["viesi"]:.1f}; '
                    f'līgā šosezon vidēji {2 * nor.get("liga", 0):.1f} spēlē)'
                    f'{" · " + e(tiesn_txt) if tiesn_txt else ""}</div>'
                    f'<table class="pk-t"><tr><th></th><th>Over</th><th>Under</th></tr>'
                    + "".join(rinda(f"Noraidījumi {lin}", v["over"], v["under"]) for lin, v in nor["totali"].items())
                    + "</table></div>")
    sikak = (f'<details class="pk-d"><summary><span class="ld-a">' + ("Visi tirgi ▾" if adm else "More probabilities ▾") + '</span><span class="ld-z">Paslēpt ▴</span></summary>'
             f'<div class="pk-grid"><div class="pk-sek"><div class="pk-h">Vārti (pamatlaiks)</div>'
             f'<table class="pk-t"><tr><th></th><th>Over</th><th>Under</th></tr>{tot}</table>'
             f'<table class="pk-t"><tr><th>±1.5</th><th></th><th></th></tr>{pml}</table>'
             f'<table class="pk-t"><tr><th>Neizšķirts pamatlaikā</th><th></th><th></th></tr>{otl}</table>{ar_ot}'
             f'<div class="pk-piez">Ticamākie rezultāti: {top}</div></div>'
             f'<div class="pk-sek"><div class="pk-h">Periodi: over (gaidāmie vārti)</div>'
             f'<table class="pk-t"><tr><th></th><th>0.5</th><th>1.5</th><th>2.5</th></tr>{per}</table></div>{nor_html}</div></details>')
    c = f'<div class="gk-c">{"".join(cipi)}</div>' if cipi else ""
    if not ir_funkcija("pro"):                     # (v1.1.89) free: bez "kāpēc" (vārtsargi, sastāvi, atpūta) un visām varbūtībām
        c, sikak = "", ""
    return f'<div class="gk">{galva}{kom}{josla}{tm}{flizes}{c}{sikak}</div>'


@st.cache_data(show_spinner=False, ttl=900, max_entries=2)
def _mpt_dati(versija):
    """Modelis pret tirgu uz aizvadītām spēlēm (prognozes_arhivs.csv): (arhīvs, vērtējums) vai (None, None)."""
    prog = da.ielasit_prognozu_arhivu()
    if prog is None:
        return None, None
    r = RAW_VISS if globals().get("RAW_VISS") is not None else RAW
    rez = pd.DataFrame({"game_id": r["game_id"].astype("int64"),
                        "hg": r[["home_p1", "home_p2", "home_p3"]].fillna(0).sum(axis=1), "ag": r[["away_p1", "away_p2", "away_p3"]].fillna(0).sum(axis=1),
                        "h_tot": r["home_total"], "a_tot": r["away_total"]})
    return prog, modelis.vertet_pret_tirgu(prog, rez)


def modelis_pret_tirgu_bloks():
    """Pārbaude uz aizvadītām spēlēm: prognozes un koeficienti, kas saglabāti PIRMS spēles (prognozes_arhivs.csv)."""
    prog, v = _mpt_dati(VERSIJA)
    if prog is None:
        st.caption("Arhīvs vēl ir tukšs. Tas sāks krāties pēc koeficientu ielādēm (3× dienā): katrā ielādē tiek saglabātas modeļa "
                   "prognozes un tā brīža koeficienti, lai vēlāk godīgi salīdzinātu ar rezultātiem.")
        return
    n = v.get("speles", 0)
    st.caption(f"Arhīvā: {prog['game_id'].nunique()} spēles ar prognozēm, no tām aizvadītas un novērtējamas: {n}.")
    if n == 0:
        return
    if n < 200:
        st.warning(f"Tikai {n} spēles – rezultāti vēl ir ļoti nejauši. Ticamus secinājumus var izdarīt pēc ~200–300 spēlēm.")
    lg = v["logloss"]
    st.markdown(
        f"**Precizitāte 1X2 pamatlaikā** (log loss, mazāk = labāk): modelis **{lg['modelis']:.4f}** · tirgus rītā (Pinnacle vai labākie ES koef.) "
        f"**{lg['tirgus_rits']:.4f}** · tirgus pirms spēles **{lg['tirgus_nosl']:.4f}** · modelis un tirgus uz pusēm **{lg['apvienots']:.4f}**.")
    rindas = [x for x in v["likmes"] if x.get("likmes")]
    if rindas:
        rtabula(pd.DataFrame({
            "Tirgus": [x["tirgus"] for x in rindas], "Starpība ≥": [f"{x['slieksnis'] * 100:.0f}%" for x in rindas],
            "Likmes": [x["likmes"] for x in rindas], "Uzvaras %": [x["uzvaras"] / x["likmes"] * 100 for x in rindas],
            "ROI Pinnacle %": [x["roi_pin"] * 100 for x in rindas], "ROI labākais %": [x["roi_lab"] * 100 for x in rindas],
            "CLV %": [x["clv"] * 100 for x in rindas], "Pārspēj noslēgumu %": [x["parspeja_noslegumu"] * 100 for x in rindas]}),
            hide_index=True, kartot=False,
            column_config={k: st.column_config.NumberColumn(format="%.1f") for k in ("Uzvaras %", "ROI Pinnacle %", "ROI labākais %", "CLV %", "Pārspēj noslēgumu %")},
            paskaidr={"Starpība ≥": "A simulated bet is “placed” if model probability × morning odds − 1 is at least this large",
                      "ROI Pinnacle %": "Profit per bet (flat stakes) at Pinnacle morning odds (1X2 – best EU odds, as Pinnacle does not offer 1X2)",
                      "ROI labākais %": "The same at the best morning odds among EU bookmakers",
                      "CLV %": "How much better the morning odds were than the last known before the game: + means the market later moved in the model's direction",
                      "Pārspēj noslēgumu %": "Share of bets (%) where the morning odds were higher than the last before the game"})
    st.caption("Svarīgākais rādītājs ir CLV: ja tas ilgtermiņā ir pozitīvs, modelis atrod informāciju, ko tirgus vēl nav ievērtējis. "
               "ROI uz maziem paraugiem ir ļoti nejaušs. Tā ir simulācija, nevis ieteikums likt likmes.")


def precizitates_bloks(p, meta):
    """(v1.1.87) Cilne Accuracy (publiski): modeļa precizitāte šosezon (prognozes saglabātas pirms spēles) un pārbaude pret vēsturi –
    bez salīdzinājuma ar bukmeikeriem (tas – cilnē "Modelis pret tirgu", tikai admin)."""
    e = _html.escape
    st.markdown('<div class="kg-v">Model accuracy</div>', unsafe_allow_html=True)
    prog, v = _mpt_dati(VERSIJA)
    n = (v or {}).get("speles", 0)
    if n:
        lg = v["logloss"]
        st.markdown(f"**This season** – {n} games, every prediction saved before the game: log loss 1X2 (regulation) "
                    f"**{lg['modelis']:.4f}** (lower = better; always guessing 1/3 each would score 1.0986).")
        if n < 200:
            st.caption(f"Only {n} games so far – still a small sample; reliable conclusions need ~200–300 games.")
    else:
        st.caption("The season archive is still building – predictions are saved before every game and checked after it.")
    st.markdown('<div style="height:8px"></div>', unsafe_allow_html=True)
    _modela_skaidrojums(p, meta)


def _modela_skaidrojums(p, meta):
    # (v1.1.160) teksts angliski tieši kodā: tulkojums bija tikai variantam ar admin teikumu beigās, tāpēc Free / Pro plānos šis bloks bija latviski
    st.markdown(
        "- **Team strength:** attack and defense from all games, adjusted for the opponent (weighted Poisson regression). This season's games "
        "weigh more, previous seasons less; early in the season the prediction relies mainly on previous seasons.\n"
        "- **Adjustments:** home advantage, second game in a row, long trip, playoffs, H2H (if the backtest shows it helps), "
        "referees – for penalties.\n"
        "- **xG (expected goals):** if calibration selects it, team strength is computed from a mix of goals and expected goals "
        "(shot location, angle, type, rebounds), and goalie quality – as goals allowed vs expected (GSAx).\n"
        "- **Starting goalie:** when a team announces its goalie (✓ confirmed, “expected” – very likely; checked every 30 min in the evening), "
        "the model uses him; until then – the likely goalie by rotation (the team's last 10 games, who dressed and who started last; on the second "
        "night in a row the other goalie usually starts; injured goalies are left out) and his even-strength save % (pulled toward the league average) compared with the team's usual goalie mix. "
        "The strength of the effect is set by calibration.\n"
        "- **Draws:** the chance of a draw in regulation is adjusted to this season's level so far (if calibration selects it); "
        "the “Overtime yes/no” probability follows from it.\n"
        "- **All probabilities** come from one regulation score matrix (with the draw adjustment; the expected goal total is cautiously pulled "
        "toward the league average if the backtest shows it); “incl. OT” – in case of a draw, based on history."
        + (" Odds = 1 / probability (fair, without the bookmaker margin)." if ir_funkcija("tirgus") else ""))
    if p.get("sastavs_savi") or p.get("sastavs_pret"):
        st.markdown(
            "- **Sastāvs:** gaidāmais sastāvs ir komandas iepriekšējās spēles sastāvs bez spēlētājiem, kurus ESPN atzīmējis kā OUT / IR "
            "(viņu vietā – aizvietotājs). Spēlētāja vērtība – viņa ierastais laiks laukumā (trenera vērtējums). Ja trūkst spēlētāju, kuri "
            "parasti spēlē daudz, komandas gaidāmie vārti samazinās un pretinieka – nedaudz palielinās; stiprumu nosaka pārbaude pret vēsturi.")
    if meta:
        mt, bz = meta.get("parbaude", {}), meta.get("baze", {})
        st.markdown(
            f"**Pārbaude pret vēsturi** ({str(meta.get('parbaudes_sezona'))[:4]}/{str(meta.get('parbaudes_sezona'))[6:]}, "
            f"{mt.get('speles', 0)} spēles, katra prognozēta tikai no datiem pirms tās): log loss 1X2 **{mt.get('logloss_1x2', float('nan')):.4f}** "
            f"(bāze no iepriekšējo sezonu biežumiem {bz.get('logloss_1x2', float('nan')):.4f}; mazāk = labāk), totāls 5.5 "
            f"**{mt.get('logloss_o55', float('nan')):.4f}** (bāze {bz.get('logloss_o55', float('nan')):.4f}); neizšķirti pamatlaikā "
            f"{mt.get('neizskirti_prog', 0):.1%} prognoze / {mt.get('neizskirti_fakt', 0):.1%} fakts; vidēji vārti "
            f"{mt.get('videji_varti_prog', 0):.2f} / {mt.get('videji_varti_fakt', 0):.2f}. "
            f"H2H korekcija: {'tiek lietota' if p.get('h2h_lietot') else 'netiek lietota (neuzlaboja prognozes)'}. Kalibrēts: {meta.get('izveidots', '')}.")
        kal = meta.get("kalibracija_1") or []
        if kal:
            rtabula(pd.DataFrame({"Mājinieku uzvara (prognoze)": [f"{k['no'] * 100:.0f}–{k['lidz'] * 100:.0f}%" for k in kal],
                                  "Spēles": [k["speles"] for k in kal], "Vidēji prognoze": [k["prognoze"] * 100 for k in kal],
                                  "Notika": [k["fakts"] * 100 for k in kal]}), hide_index=True, kartot=False,
                    column_config={"Vidēji prognoze": st.column_config.NumberColumn(format="%.0f"), "Notika": st.column_config.NumberColumn(format="%.0f")},
                    paskaidr={"Notika": "Share of these games (%) the home team actually won in regulation – the closer to the prediction, the better calibrated the model"})
    else:
        st.caption("The model has not been calibrated against history yet (python modelis.py --kalibret), default settings are used.")


def _prognozu_dienas():
    """Nākamās spēļu dienas (NHL datums, kā kalendārā) ar vēl nesāktām spēlēm: [(datums, etiķete, spēles DataFrame)], līdz 3 dienām."""
    if KAL is None or KAL.empty:
        return []
    nak = KAL[KAL["sakums_lv"] > pd.Timestamp.now(tz=da.LV_TZ)].sort_values("sakums_lv")
    nak = nak[nak["majas_komanda"].isin(modelis.NHL_KOMANDAS_SARAKSTS) & nak["viesu_komanda"].isin(modelis.NHL_KOMANDAS_SARAKSTS)]
    if nak.empty:
        return []
    d_ = pd.to_datetime(nak["datums"], errors="coerce").dt.date if "datums" in nak.columns else nak["sakums_lv"].dt.date
    sodien = pd.Timestamp.now(tz="America/New_York").date()      # (v1.1.160) NHL diena (ASV laiks): naktī pēc 00:00 Rīgā šīs nakts spēles joprojām ir "Tonight"
    out = []
    for dat in sorted(d_.dropna().unique())[:3]:
        g = nak[d_ == dat]
        if dat == sodien:
            et = T("Tonight · {}", len(g))
        elif dat == sodien + timedelta(days=1):
            et = T("Tomorrow · {}", len(g))
        else:
            et = f"{i18n.datums(pd.Timestamp(dat), '%d.%m.')} · {len(g)}"
        out.append((str(dat), et, g))
    return out


# ============================================================================
# PROGNOZES → PICKS (v1.1.138): skats "Picks" (A – šovakara spēles, katrā visi pārbaudītie tirgi) un "Pick history"
# (C – žurnāls pa dienām: gaidāmie, nenoskaidrotie, izšķirtie). Teksti – angliski tieši kodā.
# ============================================================================
BK_NOS_PICKS = {"labakais": "best (EU)"}
PK_DIENAS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
PK_MENESI = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
PK_STATUSI = {"Upcoming": "upcoming", "Pending": "pending", "Settled": "settled", "All": "all"}
PK_TICAMIBA = {"Augsta": "high", "Vidēja": "medium", "Zema": "low"}


def _bk_nos(bk):
    return BK_NOS_PICKS.get(bk) or BUKMEIKERU_NOS.get(bk, str(bk))


def _pk_diena(t):
    """'Mon, Dec 21' (Rīgas laiks)."""
    return f"{PK_DIENAS[t.weekday()]}, {PK_MENESI[t.month - 1]} {t.day}"


def _pk_logo(kom):
    e = _html.escape
    return f'<span class="psl-k"><img src="{e(da.logo_url(kom))}" alt="">{e(kom)}</span>'


def _pk_spele(viesi, majas):
    return f'<span class="psl-sp">{_pk_logo(viesi)}<span class="psl-at">@</span>{_pk_logo(majas)}</span>'


def _pk_gala(gala):
    """picks 'gala' ir "mājas:viesi [OT|SO]" → (viesi, mājas, "OT"/"SO"/"") – tādā pašā secībā kā spēle (viesi @ mājas)."""
    try:
        d = str(gala).split()
        h, a = (int(v) for v in d[0].split(":"))
        return a, h, (d[1] if len(d) > 1 else "")
    except Exception:
        return None


def _pk_spele_rez(r):
    """Spēle ar rezultātu viesi–mājas starp komandām (SEA 2–4 COL), zaudētāja komanda pelēka; bez rezultāta – SEA @ COL."""
    g = _pk_gala(r.get("gala")) if isinstance(r.get("gala"), str) and r.get("gala") else None
    if g is None:
        return _pk_spele(r["viesi"], r["majas"])
    a, h, b = g
    e = _html.escape
    kv = "" if a > h else " zd"
    km = "" if h > a else " zd"
    pap = f'<small>{e(b)}</small>' if b else ""
    return (f'<span class="psl-sp"><span class="lg-tk{kv}">{_pk_logo(r["viesi"])}</span>'
            f'<a class="lg-sc" href="{e(speles_saite(int(r["game_id"])))}" target="_blank" rel="noopener">{a}–{h}{pap}</a>'
            f'<span class="lg-tk{km}">{_pk_logo(r["majas"])}</span></span>')


def picks_iestatijumi():
    """Lietotāja iestatījumi aktuālajiem picks (vēsturē vienmēr tiek lietoti standarta iestatījumi no picks.NOKLUSETIE
    un vēsturiskās pārbaudes faila). Min. EV un modeļa svars tiek mainīti tikai, ja lietotājs tos pārvieto."""
    n = picks.NOKLUSETIE
    mev0 = n["min_ev"] if not isinstance(n["min_ev"], dict) else float(n["min_ev"].get("ml", 0.04))
    w0 = float(n["modela_svars"].get("ml", 0.5))
    ml0 = max(n["max_likme"].values()) if isinstance(n["max_likme"], dict) else float(n["max_likme"])
    with st.expander("Algorithm settings (this view only)", icon=":material/tune:"):
        st.caption("Changes only this view – the history always uses the standard settings.")
        min_ev = st.slider("Min. EV %", 1.0, 15.0, round(mev0 * 100, 1), 0.5, key="pk_min_ev",
                           help="A pick is suggested only if the expected value is at least this large (p × odds − 1). "
                                "If not moved, each market uses the threshold chosen in the historical backtest")
        min_p = st.slider("Min. probability %", 5, 50, int(n["min_p"] * 100), 1, key="pk_min_p",
                          help="Excludes “miracles”: picks with a low model probability (high variance)")
        max_nov = st.slider("Max. difference from market (pp)", 4, 25, int(n["max_novirze"] * 100), 1, key="pk_nov",
                            help="If the model strongly disagrees with the sharpest market (Pinnacle without margin), the model most likely does not know something")
        kd = st.slider("Kelly fraction", 0.1, 1.0, n["kelly_dala"], 0.05, key="pk_kelly",
                       help="Fraction of full Kelly (¼ = 0.25 – the professional standard, reduces swings and the impact of model errors)")
        max_l = st.slider("Max. stake % of bankroll", 1.0, 5.0, round(ml0 * 100, 1), 0.5, key="pk_maxl",
                          help="If not moved – each market uses the backtest limit (2 % in observation mode)")
        uz_sp = st.slider("Max. picks per game", 1, 3, int(n["max_uz_speli"]), 1, key="pk_uzsp",
                          help="1X2, incl. OT and ±1.5 on the same team are correlated bets – usually only one per game")
        w_1x2 = st.slider("Model weight (winner markets)", 0.0, 1.0, w0, 0.05, key="pk_w1x2",
                          help="1X2, winner incl. OT and ±1.5: decision probability = weight × model + (1 − weight) × market. 1.0 = model only, "
                               "0.5 = half model, half market. If not moved – the weight chosen in the historical backtest is used for each market")
        tirgi = st.multiselect("Markets", list(picks.TIRGU_NOS), default=list(n["tirgi"]), key="pk_tirgi",
                               format_func=lambda t: picks.TIRGU_NOS[t],
                               help="By default – markets that were profitable in the historical backtest")
        vg_ = st.checkbox("Only with announced starting goalies", value=bool(n.get("prasit_vartsargus", True)), key="pk_vg",
                          help="A pick is selected only when both teams' goalies are Confirmed / Expected (the history works the same way)")
    cfg = {"min_p": min_p / 100, "max_novirze": max_nov / 100, "kelly_dala": kd,
           "max_uz_speli": uz_sp, "tirgi": tuple(tirgi), "prasit_vartsargus": vg_}
    if abs(max_l / 100 - ml0) > 1e-9:
        cfg["max_likme"] = max_l / 100
    if abs(min_ev / 100 - mev0) > 1e-9:
        cfg["min_ev"] = min_ev / 100
    if abs(w_1x2 - w0) > 1e-9:
        cfg["modela_svars"] = {**n["modela_svars"], "1x2": w_1x2, "ml": w_1x2, "pm": w_1x2}
    return cfg


def _vartsarga_html(kom, vs, statuss):
    """'✓ Jeremy Swayman' – ticamākais sākuma vārtsargs ar paziņojuma statusu (✓ Confirmed, ~ Expected, ? nav paziņots)."""
    e = _html.escape
    vards = max([z for z in vs if z[1]] or [(0, "?", 0)], key=lambda z: z[2])[1]
    zime = {"Confirmed": '<i class="ok" title="Confirmed">✓</i>', "Expected": '<i class="gd" title="Expected">~</i>'}.get(
        statuss, '<i class="nz" title="Not announced yet">?</i>')
    return f'{zime}<span title="{e(kom)}">{e(vards)}</span>'


def aktualie_kandidati(md, cfg):
    """Visas izvēles nākamajām spēlēm ar koeficientiem (pašreizējais modelis + pašreizējie koeficienti)."""
    k, meta = ielasit_koef(VERSIJA)
    if k is None or k.empty:
        return [], meta, 0
    k = k[k["sakums_lv"] > pd.Timestamp.now(tz=da.LV_TZ)]
    if k.empty:
        return [], meta, 0
    po_ids = set(KAL.loc[KAL.get("speles_tips", pd.Series("RS", index=KAL.index)).astype(str) == "PO", "game_id"]) if KAL is not None else set()
    visi = []
    for gid, x in k.groupby("game_id"):
        home, away, sak = x["majas"].iloc[0], x["viesi"].iloc[0], x["sakums_lv"].iloc[0]
        if home not in modelis.NHL_KOMANDAS_SARAKSTS or away not in modelis.NHL_KOMANDAS_SARAKSTS:
            continue
        try:
            pr, vs_h, st_h, vs_a, st_a = speles_prognoze(home, away, sak, int(gid in po_ids), md)
            spele = {"game_id": int(gid), "sakums_utc": str(x["sakums_utc"].iloc[0]), "majas": home, "viesi": away, "ticamiba": pr["ticamiba"],
                     "vartsargi": (st_h, st_a)}
            vhtml = " · ".join(_vartsarga_html(kom, vs, s_) for kom, vs, s_ in ((away, vs_a, st_a), (home, vs_h, st_h)) if vs)
            visi += [dict(k_, vartsargi_html=vhtml) for k_ in picks.kandidati(spele, picks.modela_varbutibas(pr, x), x, cfg)]
        except Exception:
            continue
    return visi, meta, k["game_id"].nunique()


@st.cache_data(show_spinner=False, max_entries=2)
def picks_vesture_dati(versija):
    arh = picks.ielasit_arhivu(str(da.DATU_MAPE / "picks_arhivs.csv"))
    raw_ = globals().get("RAW_VISS")
    raw_ = RAW if raw_ is None else raw_
    a = picks.rezultati(arh, raw_)
    if a is not None and not a.empty:                      # (v1.1.137) izvēles teksts angliski arī vecajiem ierakstiem
        a["izvele"] = [picks.izveles_nosaukums(t_, str(i_), None if pd.isna(l_) else float(l_), m_, v_)
                       for t_, i_, l_, m_, v_ in zip(a["tirgus"], a["iznakums"], a["linija"], a["majas"], a["viesi"])]
    return a


def _pk_statuss(a, tagad=None):
    """Katram vēstures pick: 'upcoming' (spēle vēl nav sākusies), 'pending' (sākusies, rezultāta vēl nav), 'settled'."""
    tagad = tagad or pd.Timestamp.now(tz="UTC")
    sak = pd.to_datetime(a["sakums_utc"], utc=True, errors="coerce")
    return np.where(a["rezultats"].isin(["W", "L", "P"]), "settled", np.where(sak > tagad, "upcoming", "pending"))


def _pk_kpi(a, pirma=None):
    """KPI josla abiem skatiem: pirmā kartīte (šovakars / gaidāmie) + sezonas rekords, ROI, bankrols, CLV."""
    e = _html.escape
    kartes = [pirma] if pirma else []
    k = picks.kopsavilkums(a) if a is not None and not a.empty else {"likmes": 0}
    if k.get("likmes", 0):
        bank = picks.BANKROLLS + k["pelna_bank"]
        kl = lambda v: "pos" if v > 0 else ("neg" if v < 0 else "")                                 # noqa: E731
        kartes += [
            ("Season record", f"{k['uzvaras']}-{k['zaud']}-{k['atgriezti']}", f"{k['likmes']} settled · {k['gaida']} not settled", ""),
            ("ROI (flat stakes)", f"{k['roi_vien'] * 100:+.1f}%", f"{k['pelna_vien']:+.2f} u. · avg EV {k['vid_ev'] * 100:+.1f}%", kl(k["roi_vien"])),
            ("Bankroll (Kelly)", f"{bank:.0f}", f"from {picks.BANKROLLS:.0f} · {k['roi_bank'] * 100:+.1f}% of stakes", kl(k["pelna_bank"])),
            ("CLV", "–" if pd.isna(k["clv"]) else f"{k['clv'] * 100:+.1f}%",
             "–" if pd.isna(k["clv_poz"]) else f"beat the closing line in {k['clv_poz'] * 100:.0f}%", "" if pd.isna(k["clv"]) else kl(k["clv"])),
        ]
    else:
        kartes += [("Season record", "–", "no settled picks yet", "")]
    st.markdown('<div class="kpi-grid pk-kpi">' + "".join(
        f'<div class="kpi"><div class="kpi-l">{e(l)}</div><div class="kpi-v {c}">{e(v)}</div><div class="kpi-s">{e(s_)}</div></div>'
        for l, v, s_, c in kartes) + "</div>", unsafe_allow_html=True)


def _pk_pill(teksts, veids):
    return f'<span class="pl pl-{veids}">{_html.escape(teksts)}</span>'


def _pk_saglabatie():
    """(v1.1.158) Jau saglabātie (Telegram nosūtītie) picks spēlēm, kas vēl nav sākušās: {game_id: rinda}. Tie vairs nemainās, lai kā kustas koeficienti."""
    a = picks_vesture_dati(VERSIJA)
    if a is None or a.empty:
        return {}
    x = a[_pk_statuss(a) == "upcoming"].sort_values("ielade")
    return {int(r["game_id"]): r for _, r in x.drop_duplicates("game_id").iterrows()}


def _pk_speles_html(kk, pk_rinda, saglabats):
    """Viena spēle skatā Picks: kopsavilkuma rinda (laiks, komandas, vārtsargi, statuss) + atverama tabula ar visiem tirgiem."""
    e = _html.escape
    r0 = kk[0]
    sak = pd.Timestamp(r0["sakums_utc"]).tz_convert(da.LV_TZ)
    atsl_pk = None if pk_rinda is None else (pk_rinda["tirgus"], str(pk_rinda["iznakums"]), picks._lin(pk_rinda["linija"]))
    tagad = next((x for x in kk if (x["tirgus"], str(x["iznakums"]), picks._lin(x["linija"])) == atsl_pk), None) if saglabats else None
    mainits = tagad is not None and abs(tagad["ev"] - float(pk_rinda["ev"])) >= 0.001       # (v1.1.158) kopš saglabāšanas EV mainījies
    if pk_rinda is not None:
        r = pk_rinda
        st_html = (_pk_pill("PICK", "pick") + f' <b>{e(r["izvele"])}</b> @ {r["koef"]:.2f} <span class="pos">EV {r["ev"] * 100:+.1f}%</span>'
                   f' · {r["likme_pct"] * 100:.1f}% '
                   + (_pk_pill("✓ saved", "saved") if saglabats else _pk_pill("not saved yet", "wait"))
                   + (f' <span class="dim">now EV {tagad["ev"] * 100:+.1f}%</span>' if mainits else ""))
    elif any(x.get("iemesls") == picks.GAIDA_VARTSARGUS for x in kk):
        b = max((x for x in kk if x.get("iemesls") == picks.GAIDA_VARTSARGUS), key=lambda x: x["ev"])
        st_html = _pk_pill("Waiting for goalies", "wait") + f' <span class="dim">value now: {e(b["izvele"])} EV {b["ev"] * 100:+.1f}%</span>'
    else:
        b = max(kk, key=lambda x: x["ev"])
        st_html = _pk_pill("No value", "no") + f' <span class="dim">best: {e(b["izvele"])} EV {b["ev"] * 100:+.1f}%</span>'
    rindas = sorted(kk, key=lambda x: (0 if (x["tirgus"], str(x["iznakums"]), picks._lin(x["linija"])) == atsl_pk else 1, -x["ev"]))
    tr = []
    for x in rindas:
        ir_pk = (x["tirgus"], str(x["iznakums"]), picks._lin(x["linija"])) == atsl_pk
        kapec = ((f'saved pick (EV {float(pk_rinda["ev"]) * 100:+.1f}% when saved)' + ("" if x["der"] else f' · now {x.get("iemesls") or ""}') if saglabats
                  else "pick – highest EV in this game") if ir_pk else
                 ("qualifies, but this game already has a saved pick" if saglabats else "qualifies, but another pick in this game has a higher EV") if x["der"] else (x.get("iemesls") or ""))
        evk = "pos" if x["ev"] > 0 else "neg"
        pt = "–" if pd.isna(x["p_tirgus"]) else f'{x["p_tirgus"] * 100:.0f}%'
        tr.append(f'<tr class="{"pk-on" if ir_pk else ""}"><td>{e(picks.TIRGU_NOS.get(x["tirgus"], x["tirgus"]))}</td>'
                  f'<td><b>{e(x["izvele"])}</b>{" ★" if ir_pk else ""}</td>'
                  f'<td class="n">{x["koef"]:.2f} <small class="dim">{e(_bk_nos(x["bukmeikers"]))}</small></td>'
                  f'<td class="n">{x["p_modelis"] * 100:.0f}%</td><td class="n">{x["p_lemums"] * 100:.0f}%</td><td class="n">{pt}</td>'
                  f'<td class="n {evk}">{x["ev"] * 100:+.1f}%</td><td class="dim">{e(kapec)}</td></tr>')
    tabula = ('<div class="psl-x"><table class="psl-t"><thead><tr><th>Market</th><th>Selection</th><th class="n">Odds</th>'
              '<th class="n" title="Poisson model probability">Model</th>'
              '<th class="n" title="Probability used for EV and stake (winner markets: model pulled toward the market)">Decision</th>'
              '<th class="n" title="Fair probability from Pinnacle (or average) odds without the margin">Market</th>'
              '<th class="n" title="Expected value at the best available odds">EV</th><th>Why</th></tr></thead><tbody>' + "".join(tr) + "</tbody></table>")
    if pk_rinda is not None:
        r = pk_rinda
        pin = "" if pd.isna(r["koef_pin"]) else f" · Pinnacle {r['koef_pin']:.2f}"
        tabula += (f'<div class="psl-pd">Pick: <b>{e(r["izvele"])}</b> @ {r["koef"]:.2f} ({e(_bk_nos(r["bukmeikers"]))}){pin} · '
                   f'stake {r["likme_pct"] * 100:.1f}% = {r["likme_pct"] * picks.BANKROLLS:.0f} of {picks.BANKROLLS:.0f} u. · '
                   f'Kelly (full) {r["kelly"] * 100:.1f}% · confidence {e(PK_TICAMIBA.get(str(r["ticamiba"]), str(r["ticamiba"])))}'
                   + (f' · saved {pd.to_datetime(r["ielade"], utc=True).tz_convert(da.LV_TZ):%d.%m %H:%M} – the pick stays as saved even if odds move later'
                      if saglabats and pd.notna(r.get("ielade")) else "") + '</div>')
    tabula += "</div>"
    return (f'<details class="psl-g"><summary class="psl-s"><div class="psl-tm"><b>{sak:%H:%M}</b><small>{PK_DIENAS[sak.weekday()]}</small></div>'
            f'<div class="psl-m"><div>{_pk_spele(r0["viesi"], r0["majas"])}</div><div class="psl-v">{r0.get("vartsargi_html", "")}</div></div>'
            f'<div class="psl-st">{st_html}</div><div class="psl-ar" aria-hidden="true"></div></summary>{tabula}</details>')


def picks_aktualie(md):
    """Skats Picks (A): šovakara (un nākamo dienu) spēles ar koeficientiem; katrā – statuss un visi pārbaudītie tirgi."""
    a = picks_vesture_dati(VERSIJA)
    if picks.PARBAUDE and not picks.NOKLUSETIE["tirgi"]:
        st.warning("No market was profitable in the historical backtest – the algorithm does not suggest picks right now (see Pick history → Historical backtest).")
    augsa = st.container()                                 # KPI un spēles – virs iestatījumiem (iestatījumi jānolasa pirms aprēķina)
    with st.container(key="pk_rinda_iest"):
        cfg = picks_iestatijumi()
    visi, meta, n_sp = aktualie_kandidati(md, cfg)
    pk = picks.atlasit(visi, cfg) if visi else pd.DataFrame()
    sagl = _pk_saglabatie()                                # (v1.1.158) saglabātais pick paliek redzams, arī ja EV vairs nesasniedz slieksni
    if not pk.empty and sagl:                              # spēlei ar saglabātu pick jauns vairs netiek pievienots (kā arhīvā)
        pk = pk[~pk["game_id"].astype(int).isin(list(sagl))]
    kopa = (float(pk["likme_pct"].sum()) if not pk.empty else 0.0) + sum(float(r["likme_pct"]) for r in sagl.values())
    with augsa:
        _pk_kpi(a, ("Upcoming picks", f"{len(pk) + len(sagl)}", f"total stake {kopa * 100:.1f}% · {kopa * picks.BANKROLLS:.0f} u.", ""))
        _pk_saraksts(visi, meta, n_sp, pk, sagl)
    # nenoskaidrotie: spēle sākusies, rezultāta vēl nav
    if a is not None and not a.empty:
        x = a[_pk_statuss(a) == "pending"].sort_values("sakums_utc")
        if not x.empty:
            st.markdown(f'<div class="psl-d"><b>Pending</b><span>saved picks waiting for the final score · {len(x)}</span></div>'
                        + _pk_zurnals_html(x, grupet=False), unsafe_allow_html=True)
    with st.expander("How picks are selected"):
        _pk_kaa_izvelas()
    st.caption("Picks are a mathematical estimate, not a guarantee or a recommendation to bet. Reliable conclusions about the algorithm "
               "can only be drawn after several hundred bets (see Pick history – especially CLV).")


def _pk_saraksts(visi, meta, n_sp, pk, saglabatie):
    """Spēļu saraksts pa vakariem (skats Picks)."""
    if not n_sp:
        st.info("There are no upcoming games with odds right now. Odds are loaded 3× a day for 3 days ahead.")
    else:
        pk_map = {int(r["game_id"]): r for _, r in pk.iterrows()} if not pk.empty else {}
        pk_map.update(saglabatie)
        speles = {}
        for x in visi:
            speles.setdefault(int(x["game_id"]), []).append(x)
        ielade = ""
        if meta and meta.get("ielade"):
            try:
                ielade = f" · odds {pd.Timestamp(meta['ielade']).tz_convert(da.LV_TZ):%d.%m %H:%M}"
            except Exception:
                pass
        svs = da.ielasit_sakuma_vartsargus()
        vg_t = ""
        if svs is not None and "ielade" in svs and svs["ielade"].notna().any():
            try:
                vg_t = f" · goalies checked {pd.to_datetime(svs['ielade'], utc=True, errors='coerce').max().tz_convert(da.LV_TZ):%d.%m %H:%M}"
            except Exception:
                pass
        kartiba = sorted(speles, key=lambda g_: (speles[g_][0]["sakums_utc"], g_))
        pa_dienam = {}
        for g_ in kartiba:
            d_ = pd.Timestamp(speles[g_][0]["sakums_utc"]).tz_convert(da.LV_TZ) - pd.Timedelta(hours=9)    # nakts spēles (00:00–08:59) – iepriekšējā vakara bloks
            pa_dienam.setdefault(d_.date(), []).append(g_)
        html_ = []
        sovakar = (pd.Timestamp.now(tz=da.LV_TZ) - pd.Timedelta(hours=9)).date()      # (v1.1.160) "Tonight" tikai šovakara blokam (ne pēc brīvdienu pauzes)
        for i, (d_, gg) in enumerate(pa_dienam.items()):
            t0 = pd.Timestamp(d_)
            n_pk = sum(1 for g_ in gg if g_ in pk_map)
            virs = ("Tonight · " if d_ == sovakar else "") + _pk_diena(t0) + " evening"
            html_.append(f'<div class="psl-d"><b>{_html.escape(virs)}</b><span>{len(gg)} game{"s" if len(gg) != 1 else ""} · {n_pk} pick{"s" if n_pk != 1 else ""}{ielade if i == 0 else ""}{vg_t if i == 0 else ""}</span></div>')
            for g_ in gg:
                html_.append(_pk_speles_html(speles[g_], pk_map.get(g_), g_ in saglabatie))
        st.markdown('<div class="psl">' + "".join(html_) + "</div>", unsafe_allow_html=True)
        st.caption("Tap a game to see every market the model checked and why it was or was not picked. "
                   "“✓ saved” – the pick is in the history and no longer changes; “now EV” – its value at the current odds; “not saved yet” – the next goalie or odds update saves it (before the game starts).")


def _pk_kaa_izvelas():
    n = picks.NOKLUSETIE
    ml_txt = f"{(max(n['max_likme'].values()) if isinstance(n['max_likme'], dict) else n['max_likme']) * 100:.0f}"
    ev_txt = (" / ".join(f"{picks.TIRGU_NOS.get(t_, t_)} {v_ * 100:.0f}%" for t_, v_ in n["min_ev"].items())
              if isinstance(n["min_ev"], dict) else f"{n['min_ev'] * 100:.0f}%")
    st.markdown(
        "1. **Implied probability** = 1 / odds – what the bookmaker predicts (with margin). **Market fair probability** – Pinnacle "
        "(the sharpest market) odds without the margin; if Pinnacle is missing – the average.\n"
        "2. **Odds for the bet** – the best EU bookmaker odds, but no more than +10 % above Pinnacle (a bigger gap is usually stale odds).\n"
        "3. **Decision probability** p = weight × model + (1 − weight) × market: for winner markets (1X2, incl. OT, ±1.5) the weight is "
        f"{n['modela_svars']['1x2']:g} (the model rates underdogs higher than the market; all three come from the same goal distribution), "
        "for totals – the model only. **EV** = p × (odds − 1) − (1 − p).\n"
        f"4. **Filters:** EV ≥ {ev_txt}, probability ≥ {n['min_p'] * 100:.0f}%, odds ≤ {n['max_koef']:g}, "
        f"the model must not differ from the market by more than {n['max_novirze'] * 100:.0f} pp (then the model most likely does not know something – "
        "injuries, lineup) and it must be more optimistic than the fair market.\n"
        "5. **Goalies:** a pick is selected only when both teams' starting goalies are announced (Confirmed / Expected). "
        "As soon as a goalie status changes, the workflow saves the picks to the history with the latest odds.\n"
        "6. **Correlation:** only one pick per game (the one with the highest EV).\n"
        f"7. **Stake:** Kelly f* = (p × odds − 1) / (odds − 1); the stake is ¼ Kelly × confidence (High 1 / Medium 0.75 / Low 0.5), "
        f"within {n['min_likme'] * 100:.0f}–{ml_txt}% of the bankroll (max {picks.NOVEROSANAS_MAX_LIKME * 100:.0f}% for a market in observation mode); "
        f"no more than {n['max_dienas_risks'] * 100:.0f}% in total per day.\n\n"
        "The history is saved automatically with the standard settings; the settings above only change this view.")


def _bankrola_svg(a):
    """Virtuālā bankrola līkne (Kelly likmes) pa izšķirtajām likmēm laika secībā.
    Uzejot ar peli (telefonā – pieskaroties) uz jebkuru vietu līknē, redzama attiecīgā likme un bankrols pēc tās."""
    x = a[a["rezultats"].isin(["W", "L", "P"])].sort_values(["sakums_utc", "game_id"])
    if len(x) < 2:
        return ""
    e = _html.escape
    B = picks.BANKROLLS
    y = np.concatenate([[B], B + x["pelna_bank"].cumsum().to_numpy()])
    n = len(y)
    lo, hi = min(y.min(), B), max(y.max(), B)
    pad = (hi - lo) * 0.08 or 1.0
    lo, hi = lo - pad, hi + pad
    w, h = 600, 130
    ypc = lambda v: (hi - v) / (hi - lo) * 100                                              # noqa: E731
    xs = [i / (n - 1) * w for i in range(n)]
    pts = " ".join(f"{xs[i]:.1f},{ypc(v) * h / 100:.1f}" for i, v in enumerate(y))
    y0 = ypc(B) * h / 100
    kr = "#16a34a" if y[-1] >= B else "#dc2626"
    svg = (f'<svg viewBox="0 0 {w} {h}" preserveAspectRatio="none" role="img" aria-label="Bankroll curve">'
           f'<polygon points="0,{y0:.1f} {pts} {w},{y0:.1f}" fill="{kr}" fill-opacity=".08"/>'
           f'<line x1="0" y1="{y0:.1f}" x2="{w}" y2="{y0:.1f}" stroke="currentColor" stroke-opacity=".3" stroke-dasharray="4 4" vector-effect="non-scaling-stroke"/>'
           f'<polyline points="{pts}" fill="none" stroke="{kr}" stroke-width="2" stroke-linejoin="round" vector-effect="non-scaling-stroke"/></svg>')
    ass = [(y.max(), f"{y.max():.0f}"), (B, f"{B:.0f}"), (y.min(), f"{y.min():.0f}")]
    ylab, bij = "", []
    for v, t in ass:
        if all(abs(ypc(v) - p_) > 12 for p_ in bij):
            bij.append(ypc(v))
            ylab += f'<span class="bk-y" style="top:{ypc(v):.1f}%">{t}</span>'
    sak = pd.to_datetime(x["sakums_utc"], utc=True).dt.tz_convert(da.LV_TZ).to_list()
    rk = {"W": ("#16a34a", "Win"), "L": ("#dc2626", "Loss"), "P": ("#64748b", "Push")}
    solis = 100 / (n - 1)
    joslas = []
    for i in range(n):
        if i == 0:
            saturs = f'<div class="bk-h">START</div><div class="bk-b">Bankroll {B:.0f}</div>'
        else:
            r = x.iloc[i - 1]
            k_, rt = rk.get(r["rezultats"], ("#64748b", ""))
            g_ = _pk_gala(r["gala"]) if isinstance(r.get("gala"), str) and r["gala"] else None
            gala = ""
            spele_t = f'{e(str(r["viesi"]))} @ {e(str(r["majas"]))}'
            if g_:
                spele_t = f'{e(str(r["viesi"]))} {g_[0]}–{g_[1]}{" " + e(g_[2]) if g_[2] else ""} {e(str(r["majas"]))}'
            saturs = (f'<div class="bk-h">#{i} · {sak[i - 1]:%d.%m %H:%M}</div>'
                      f'<div>{spele_t}</div>'
                      f'<div><b>{e(str(r["izvele"]))}</b> @ {float(r["koef"]):.2f} · stake {float(r["likme_pct"]) * 100:.1f}%</div>'
                      f'<div><b style="color:{k_}">{rt}</b>{gala} · {float(r["pelna_bank"]):+.1f} u.</div>'
                      f'<div class="bk-b">Bankroll {y[i]:.0f} <small style="opacity:.6;font-weight:600">({_ar_zimi(y[i] - B)})</small></div>')
        poz = "pa-k" if i < n * 0.2 else "pa-l" if i > n * 0.8 else ""
        kr_i = rk.get(x.iloc[i - 1]["rezultats"], (kr,))[0] if i else kr
        joslas.append(f'<div class="bk-s" tabindex="0" style="left:{i * solis - solis / 2:.3f}%;width:{solis:.3f}%;--bk-k:{kr_i}">'
                      f'<i></i><b style="top:{ypc(y[i]):.1f}%"></b><div class="bk-t {poz}">{saturs}</div></div>')
    return f'<div class="bk">{ylab}<div class="bk-g">{svg}{"".join(joslas)}</div></div>'


def _pk_zurnals_html(y, grupet=True):
    """Pick history (C): tabula pa dienām (jaunākā augšā), dienas virsrakstā – rezultāts un peļņa."""
    e = _html.escape
    stat = _pk_statuss(y)
    y = y.assign(_st=stat, _sak=pd.to_datetime(y["sakums_utc"], utc=True).dt.tz_convert(da.LV_TZ))
    y = y.assign(_d=(y["_sak"] - pd.Timedelta(hours=9)).dt.date)
    y = y.sort_values(["_sak", "game_id"], ascending=not grupet)
    galva = ('<thead><tr><th>Time</th><th>Game</th><th>Pick</th><th class="n">Odds</th><th class="n" title="Decision probability / market fair probability">Model / mkt</th>'
             '<th class="n" title="Expected value when the pick was saved">EV</th><th class="n" title="Share of bankroll (¼ Kelly × confidence)">Stake</th>'
             '<th>Result</th><th class="n" title="Profit in units with the Kelly stake (bankroll 1000)">P/L u.</th>'
             '<th class="n" title="Our odds vs the market fair odds at the last load before the game: + = we beat the closing line">CLV</th></tr></thead>')
    tr = []
    for d_, x in (y.groupby("_d", sort=False) if grupet else [(None, y)]):
        if grupet:
            iz = x[x["_st"] == "settled"]
            if len(iz):
                pl = float(iz["pelna_bank"].sum())
                rez = (f'<span class="{"pos" if pl > 0 else "neg" if pl < 0 else ""}">{(iz["rezultats"] == "W").sum()}-{(iz["rezultats"] == "L").sum()}'
                       f'{"-" + str((iz["rezultats"] == "P").sum()) if (iz["rezultats"] == "P").any() else ""} · {pl:+.1f} u.</span>')
            else:
                rez = f'{len(x)} pick{"s" if len(x) != 1 else ""} · stake {x["likme_pct"].sum() * 100:.1f}%'
            tr.append(f'<tr class="lg-day"><td colspan="10"><b>{_pk_diena(pd.Timestamp(d_))}</b> · {rez}</td></tr>')
        for _, r in x.iterrows():
            s_ = r["_st"]
            if s_ == "settled":
                rz = {"W": ("W", "w"), "L": ("L", "l"), "P": ("Push", "p")}[r["rezultats"]]
                rez_html = _pk_pill(rz[0], rz[1])
            elif s_ == "pending":
                rez_html = _pk_pill("pending", "pend")
            else:
                rez_html = _pk_pill("upcoming · saved", "saved")
            pl_txt = "–" if pd.isna(r["pelna_bank"]) else f'{r["pelna_bank"]:+.1f}'
            pl_k = "" if pd.isna(r["pelna_bank"]) else ("pos" if r["pelna_bank"] > 0 else "neg" if r["pelna_bank"] < 0 else "")
            clv = "–" if pd.isna(r["clv"]) or s_ == "upcoming" else f'{r["clv"] * 100:+.1f}%'      # gaidāmajiem CLV vēl nav galīgs
            pl_ = pd.to_numeric(r.get("p_lemums"), errors="coerce")
            pl_ = r["p_modelis"] if pd.isna(pl_) else pl_
            pt_ = "–" if pd.isna(r["p_tirgus"]) else f'{r["p_tirgus"] * 100:.0f}%'
            tr.append(f'<tr><td>{r["_sak"]:%H:%M}' + ("" if grupet else f' <small class="dim">{r["_sak"]:%d.%m}</small>') + '</td>'
                      f'<td class="nw">{_pk_spele_rez(r)}</td><td><b>{e(str(r["izvele"]))}</b>'
                      f'<div class="dim sm">{e(picks.TIRGU_NOS.get(r["tirgus"], r["tirgus"]))}</div></td>'
                      f'<td class="n">{float(r["koef"]):.2f}<div class="dim sm">{e(_bk_nos(r["bukmeikers"]))}</div></td>'
                      f'<td class="n">{pl_ * 100:.0f} / {pt_}</td><td class="n pos">{r["ev"] * 100:+.1f}%</td>'
                      f'<td class="n">{r["likme_pct"] * 100:.1f}%</td><td class="nw">{rez_html}</td><td class="n {pl_k}">{pl_txt}</td><td class="n">{clv}</td></tr>')
    return f'<div class="lg-w"><table class="lg-t">{galva}<tbody>{"".join(tr)}</tbody></table></div>'


def picks_vesture():
    """Skats Pick history (C): KPI, filtri (statuss, tirgus), bankrola līkne, žurnāls pa dienām."""
    a = picks_vesture_dati(VERSIJA)
    if a is None or a.empty:
        st.info("The history is still empty. Picks are saved automatically when odds are loaded and when goalies are announced; "
                "results are added as soon as the game is over.")
        return
    stat = _pk_statuss(a)
    n_up = int((stat == "upcoming").sum())
    _pk_kpi(a, ("Upcoming (saved)", f"{n_up}", f"stake {a.loc[stat == 'upcoming', 'likme_pct'].sum() * 100:.1f}% · pending {int((stat == 'pending').sum())}", ""))
    izv_adrese("pkv_st", "status", PK_STATUSI)
    izv_adrese("pkv_t", "market", {None: "all", **{t_: t_ for t_ in picks.TIRGU_NOS}})
    with st.container(key="frinda_pkv"):
        stat_f = izvele("", list(PK_STATUSI), default="All", key="pkv_st")
        tirgus_f = sledzis("", list(picks.TIRGU_NOS), "All markets", key="pkv_t")
    x = a if tirgus_f == "All markets" else a[a["tirgus"] == tirgus_f]
    if len(x) and x["rezultats"].isin(["W", "L", "P"]).sum() >= 2:
        st.markdown(_bankrola_svg(x), unsafe_allow_html=True)
        n_iz = int(x["rezultats"].isin(["W", "L", "P"]).sum())
        if n_iz < 200:
            st.caption(f"Only {n_iz} settled bets – ROI is still very random (swings ±{100 / max(1, n_iz) ** 0.5:.0f}%). "
                       "The most reliable early indicator is CLV: whether our odds were better than the market's fair odds right before the game.")
    y = x if stat_f == "All" else x[_pk_statuss(x) == PK_STATUSI[stat_f]]
    if y.empty:
        st.info("No picks in this selection.")
    else:
        st.markdown(_pk_zurnals_html(y), unsafe_allow_html=True)
    iz = a[a["rezultats"].isin(["W", "L", "P"])]
    if not iz.empty and iz["tirgus"].nunique() > 1:
        with st.expander("By market"):
            t = iz.groupby("tirgus").agg(n=("rezultats", "size"), w=("rezultats", lambda s_: (s_ == "W").sum()), roi=("pelna_vien", "mean"),
                                         ev=("ev", "mean"), clv=("clv", "mean"))
            rtabula(pd.DataFrame({"Market": [picks.TIRGU_NOS.get(i, i) for i in t.index], "Picks": t["n"].to_numpy(),
                                  "Hit %": (t["w"] / t["n"] * 100).to_numpy(), "ROI %": (t["roi"] * 100).to_numpy(),
                                  "Avg EV %": (t["ev"] * 100).to_numpy(), "CLV %": (t["clv"] * 100).to_numpy()}),
                    hide_index=True, kartot=False,
                    column_config={k_: st.column_config.NumberColumn(format="%.1f") for k_ in ("Hit %", "ROI %", "Avg EV %", "CLV %")})
    with st.expander("Historical backtest (previous seasons)"):
        picks_parbaudes_bloks()
    st.download_button("Download history (CSV)", data=a.to_csv(index=False).encode("utf-8"), file_name="nhl_picks_history.csv",
                       mime="text/csv", key="picks_csv")


def picks_parbaudes_bloks():
    """Vēsturiskās pārbaudes rezultāts (picks.py --parbaude → sezonas/vesture/picks_parametri.json)."""
    d = picks.PARBAUDE
    if not d:
        st.caption("No historical backtest yet. Locally: `python vesturiskie_koef.py` (previous seasons' odds), then "
                   "`python picks.py --parbaude` → `sezonas/vesture/picks_parametri.json` (upload to GitHub). Until then the "
                   "default settings are used, which are not checked against history.")
        return
    sez = lambda x: f"{str(x)[:4]}/{str(x)[6:]}"                                                    # noqa: E731
    st.markdown(f"Parameters chosen on **{', '.join(sez(x) for x in d.get('apmacibas_sezonas', []))}**, honestly tested on "
                f"**{sez(d.get('parbaudes_sezona'))}** (each game predicted only from data before it). Odds: US closing odds (SportsbookReview). "
                f"Created: {d.get('izveidots', '')}.")
    if d.get("bez_nopludes"):
        st.caption("No leakage: the test season was used neither for the parameter choice nor for the model calibration.")
    elif d.get("modela_parametri"):
        st.caption("⚠ The test season may have been partly used in the model calibration.")
    rindas = []
    for t, x in (d.get("tirgi") or {}).items():
        a_, b_ = x.get("apmaciba") or {}, x.get("parbaude") or {}
        lim = x.get("limenis") or ("pilns" if x.get("iesl") else "izslēgts")
        statuss = {"pilns": "✓ on", "novērošana": "◐ observation (max 2 % stake)"}.get(lim, "off")
        k_ = x.get("kopa") or {}
        rindas.append({"Market": picks.TIRGU_NOS.get(t, t), "Status": statuss,
                       "Model weight": x.get("svars"), "Min. EV %": (x["min_ev"] * 100) if x.get("min_ev") is not None else None,
                       "Training: bets": a_.get("likmes"), "Training: ROI %": a_["roi"] * 100 if a_.get("likmes") else None,
                       "Test: bets": b_.get("likmes"), "Test: ROI %": b_["roi"] * 100 if b_.get("likmes") else None,
                       "± (1 SE) %": b_["se"] * 100 if b_.get("likmes") else None,
                       "All: ROI %": k_["roi"] * 100 if k_.get("likmes") else None})
    if rindas:
        rtabula(pd.DataFrame(rindas), hide_index=True, kartot=False,
                column_config={k_: st.column_config.NumberColumn(format="%.1f") for k_ in ("Min. EV %", "Training: ROI %", "Test: ROI %", "± (1 SE) %", "All: ROI %")},
                paskaidr={"Model weight": "Decision probability = weight × model + (1 − weight) × market",
                          "Training: ROI %": "Flat stakes at closing odds in the seasons used to choose the parameters",
                          "Test: ROI %": "The same in the latest season, which was not used for parameter selection (the honest result)",
                          "± (1 SE) %": "Standard error: the ROI randomness margin – if ROI is smaller than this, the result may be random",
                          "All: ROI %": "All seasons together (for information; optimistic, because the settings were chosen as the best on the training part)",
                          "Status": "✓ on – profitable in both stages and test-season ROI > 1 standard error; ◐ observation – profitable in both stages but not yet reliable, stakes max 2 %"})
    b = d.get("bankrols_parbaudes_sezona") or {}
    tirgi = (d.get("parametri") or {}).get("tirgi") or []
    if tirgi:
        st.caption(f"Full algorithm in the test season (1 pick per game, ¼ Kelly): bankroll {picks.BANKROLLS:.0f} → {b.get('bankrols', 0):.0f}, "
                   f"{b.get('likmes', 0)} bets, max drawdown {b.get('max_kritums', 0) * 100:.0f}%. Regulation 1X2 has no historical odds – "
                   "it follows the “Winner (incl. OT)” market.")
    else:
        st.warning("No market was profitable against closing odds in the historical backtest – picks are not collected in the history.")


def lapa_picks(md):
    if picks is None:
        st.info("This section needs the file picks.py.")
        return
    picks_aktualie(md)


# ============================================================================
# PROGNOZES → PLAYER PICKS (v1.1.183): kuri spēlētāji šovakar visticamāk tiks pie punkta vai gūs vārtus (speletaju_picks.py – tā pati formula, ko
# lieto Shorts picks video). Bez koeficientiem, tāpēc redzams visiem; free – 1. izvēle un ieskaite, pārējais – Pro. Teksti – angliski tieši kodā.
# ============================================================================
SPP_CSS = """<style>
.spp { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; margin: 4px 0 14px; }
.spp-k { position: relative; min-width: 0; background: var(--d-kart); border: 1px solid var(--d-b); border-radius: 20px; box-shadow: var(--d-kart-ena); padding: 16px 18px 13px; color: var(--d-t); }
.spp-a { display: flex; align-items: center; gap: 12px; min-width: 0; }
.spp-f { flex: none; width: 62px; height: 62px; border-radius: 50%; background-color: #e8eef6; background-size: 150% auto; background-position: 50% 12%; background-repeat: no-repeat; }
html:not(.gaiss) .spp-f { background-color: #141c66; }
.spp-n { min-width: 0; flex: 1; } .spp-n b { display: block; font-size: 17px; font-weight: 800; line-height: 1.2; overflow-wrap: anywhere; }
.spp-n b a { color: inherit !important; text-decoration: none; } .spp-n b a:hover { text-decoration: underline; }
.spp-n span { display: flex; align-items: center; gap: 5px; margin-top: 4px; font-size: 12.5px; color: var(--d-d); white-space: nowrap; }
.spp-n img { width: 18px; height: 18px; object-fit: contain; }
.spp-p { flex: none; text-align: right; } .spp-p b { display: block; font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif; font-size: 30px; font-weight: 800; letter-spacing: -.02em; line-height: 1; color: var(--d-c); }
.spp-p small { font-size: 11px; color: var(--d-d); }
.spp-j { height: 6px; border-radius: 6px; background: var(--d-sliede); overflow: hidden; margin: 13px 0 11px; }
.spp-j i { display: block; height: 100%; border-radius: 6px; background: linear-gradient(90deg, var(--d-c), var(--d-v), var(--d-p)); }
.spp-r { display: flex; flex-wrap: wrap; gap: 6px; } .spp-r span { font-size: 12px; font-weight: 600; padding: 3px 9px; border-radius: 99px; background: var(--d-flise); border: 1px solid var(--d-b2); color: var(--d-t); }
.spp-s { display: flex; justify-content: space-between; gap: 8px; margin-top: 11px; font-size: 11.5px; color: var(--d-d); }
.spp-s .w { color: var(--d-zals); font-weight: 800; } .spp-s .l { color: var(--d-sark); font-weight: 800; }
.spp-t { min-width: 640px !important; } .spp-t td b a { color: inherit !important; text-decoration: none; } .spp-t td b a:hover { text-decoration: underline; }
.spp-t img { width: 1.25rem; height: 1.25rem; object-fit: contain; vertical-align: -4px; margin-right: 5px; }
.spp-t td.hi { font-weight: 800; color: var(--d-c); } .spp-t td.vd { white-space: nowrap; }
.spp-v { font-size: 1.05rem; font-weight: 800; color: var(--d-t); margin: 1.1rem 0 .45rem; }
@media (max-width: 1100px) { .spp { grid-template-columns: minmax(0, 1fr); gap: 10px; } }
@media (max-width: 560px) { .spp-k { padding: 14px 14px 11px; } .spp-n b { font-size: 16px; } .spp-p b { font-size: 27px; } .spp-f { width: 54px; height: 54px; }
  .spp-t .lk { display: none; } .spp-t th, .spp-t td { padding-left: 6px !important; padding-right: 6px !important; } .spp-t img { width: 1.1rem; height: 1.1rem; margin-right: 4px; }
  .spp-t.spp-pl { min-width: 600px !important; } .spp-t td.vd { min-width: 136px; } .spp-t.spp-z { min-width: 420px !important; } .spp-t.spp-z th:last-child { width: 99%; } }
</style>"""
SPP_VEIDI = {"Points": "POINT", "Goals": "GOAL"}
SPP_KO = {"POINT": "to get a point", "GOAL": "to score"}


def _spp_modulis():
    """speletaju_picks.py (None – fails nav augšupielādēts; tad cilnes nav). Ja fails mainījies, pārlādē."""
    try:
        import importlib
        import speletaju_picks as m
        mt = os.path.getmtime(m.__file__)
        if getattr(m, "_nhl_mtime", mt) != mt:
            m = importlib.reload(m)
        m._nhl_mtime = mt
        return m
    except Exception:
        return None


@st.cache_resource(show_spinner=False, max_entries=1)
def _spp_baze(versija):
    """Uzkrātās summas visai sezonai (speletaju_picks.Baze) vai None, ja nav metienu vai xG modeļa."""
    import xg as xgm
    sp, m, mod = _ielasit_papildu_visu("speletaji"), _ielasit_papildu_visu("metieni"), xgm.ielasit_modeli()
    if sp is None or m is None or sp.empty or m.empty or not mod:
        return None
    return _spp_modulis().Baze(sp, m[["datums", "game_id", "pretinieks", "metejs"]].assign(xg=xgm.xg_varbutibas(m, mod)))


@st.cache_data(show_spinner=False, max_entries=2)
def _spp_vesture(versija, _B):
    """Visas šīs sezonas izvēles ar rezultātiem: saglabātās (speletaju_picks.csv) un pirms tām – pārrēķinātās tikai no iepriekšējo dienu datiem."""
    m = _spp_modulis()
    return m.visa_vesture(_B, _ielasit_papildu_visu("speletaji"), ielasit_visu(VERSIJA)[0], m.ielasit_arhivu())


def _spp_dati():
    """(modulis, bāze, vēsture) vai None."""
    m = _spp_modulis()
    if m is None:
        return None
    v = _statistikas_v() + (m._nhl_mtime,)
    try:
        B = _spp_baze(v)
        return (m, B, _spp_vesture(v + (da._mt(da.DATU_MAPE / "speletaju_picks.csv"),), B)) if B is not None else None
    except Exception as ex:
        print(f"Player picks: {type(ex).__name__}: {ex}")               # redzams tikai servera žurnālā
        return None


def _spp_vards(pid, vards):
    e = _html.escape
    if "statistics" not in AKTIVAS_SADALAS:
        return e(str(vards))
    return f'<a class="nav-a" data-nav="p:{int(pid)}" href="{e(iekseja_saite("player", id=int(pid)))}" target="_blank" rel="noopener">{e(str(vards))}</a>'


def _spp_sen(n):
    """1 → '1st', 2 → '2nd' …"""
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def _spp_laiks(sak):
    s = pd.Timestamp(sak)
    s = (s.tz_localize("UTC") if s.tzinfo is None else s).tz_convert(da.LV_TZ)
    return f"{PK_DIENAS[s.weekday()]} {s:%H:%M}"


def _spp_iemesli(B, r, veids):
    """Līdz 3 īsi iemesli: sērija, pēdējās 10, vidējais, pretinieka aizsardzība, mājas ledus – spēcīgākie pirmie."""
    dn = int(speletaju_dn(r["diena"]))
    g = B.d[(B.d["playerId"] == int(r["playerId"])) & (B.d["dn"] < dn)]
    if g.empty:
        return []
    kol, n = ("points", "point") if veids == "POINT" else ("goals", "goal"), len(g)
    v = (g[kol[0]].to_numpy() > 0)
    ser = int(np.argmax(~v[::-1])) if (~v).any() else n
    p10, out = int(v[-10:].sum()), []
    if ser >= (4 if veids == "POINT" else 2):
        out.append((60 + ser * 3, f"{ser}-game {kol[1]} streak"))
    elif p10 >= (7 if veids == "POINT" else 4):
        out.append((40 + p10 * 3, f"{kol[1].capitalize()} in {p10} of last 10"))
    if veids == "POINT":
        out.append((52, f"{g['points'].mean():.2f} points a game"))
    else:
        out.append((52, f"{g['xg'].mean():.2f} expected goals a game"))
        if g["sog"].mean() >= 2.8:
            out.append((44, f"{g['sog'].mean():.1f} shots a game"))
    az, _ = B.aizsardziba(dn)
    if str(r["pret"]) in az:
        vieta = sorted(az, key=lambda k: -az[k]).index(str(r["pret"])) + 1
        if vieta <= 10:
            out.append((62 - vieta * 2, f"{r['pret']} allows the most chances" if vieta == 1 else f"{r['pret']} allows the {_spp_sen(vieta)}-most chances"))
    if int(r["majas"]):
        out.append((30, "At home"))
    return [x for _, x in sorted(out, reverse=True)[:3]]


def speletaju_dn(diena):
    return (pd.Timestamp(str(diena)[:10]) - pd.Timestamp("2000-01-01")).days


def _spp_karte(B, r, veids, saglabats):
    e = _html.escape
    sez = int(str(SEZONA)[:4]) if SEZONA else datetime.date.today().year
    foto = f"https://assets.nhle.com/mugs/nhl/{sez}{sez + 1}/{e(str(r['komanda']))}/{int(r['playerId'])}.png"
    p = float(r["p"])
    if saglabats:
        kad_ = pd.to_datetime(saglabats, utc=True, errors="coerce")
        st_ = f"<span>✓ saved{'' if pd.isna(kad_) else f' {kad_.tz_convert(da.LV_TZ):%d.%m %H:%M}'}</span>"
    else:
        st_ = "<span>preliminary</span>"
    dtd = " · day-to-day" if str(r.get("statuss") or "") == "DAY_TO_DAY" else ""
    poz = {"L": "LW", "R": "RW"}.get(str(r["pozicija"]), str(r["pozicija"]))
    return (f'<div class="spp-k"><div class="spp-a"><span class="spp-f" role="img" aria-label="{e(str(r["vards"]))}" style="background-image:url(\'{foto}\')"></span>'
            f'<div class="spp-n"><b>{_spp_vards(r["playerId"], r["vards"])}</b><span><img src="{e(da.logo_url(str(r["komanda"])))}" alt="">{e(str(r["komanda"]))} · {e(poz)} · '
            f'{"vs" if int(r["majas"]) else "@"} {e(str(r["pret"]))}</span></div><div class="spp-p"><b>{p * 100:.0f}%</b><small>{SPP_KO[veids]}</small></div></div>'
            f'<div class="spp-j"><i style="width:{p * 100:.0f}%"></i></div><div class="spp-r">{"".join(f"<span>{e(x)}</span>" for x in _spp_iemesli(B, r, veids))}</div>'
            f'<div class="spp-s"><span>{_spp_laiks(r["sakums_utc"])}{dtd}</span>{st_}</div></div>')


def _spp_tabula(B, k, veids, izv):
    """Pārējie kandidāti: līdz 20, sakārtoti pēc izvēlētā veida."""
    x = k[~k["playerId"].isin(izv)].sort_values(veids, ascending=False).head(20)
    if x.empty:
        return ""
    dn = speletaju_dn(x["diena"].iloc[0])
    az, _ = B.aizsardziba(dn)
    vietas = {q: j for j, q in enumerate(sorted(az, key=lambda q: -az[q]), 1)}
    g10 = B.d[(B.d["dn"] < dn) & B.d["playerId"].isin(x["playerId"])].groupby("playerId").tail(10).groupby("playerId")
    p10, v10 = g10["points"].agg(lambda s: int((s > 0).sum())), g10["goals"].agg(lambda s: int((s > 0).sum()))
    tr = []
    for j, r in enumerate(x.to_dict("records"), 1):
        pid = int(r["playerId"])
        tr.append(f'<tr><td class="n dim">{j}</td><td class="vd"><img src="{_html.escape(da.logo_url(str(r["komanda"])))}" alt=""><b>{_spp_vards(pid, r["vards"])}</b></td>'
                  f'<td class="nw">{"vs" if r["majas"] else "@"} {_html.escape(str(r["pret"]))}</td><td class="nw dim lk">{_spp_laiks(r["sakums_utc"])}</td>'
                  f'<td class="n{" hi" if veids == "POINT" else ""}">{r["POINT"] * 100:.0f}%</td><td class="n{" hi" if veids == "GOAL" else ""}">{r["GOAL"] * 100:.0f}%</td>'
                  f'<td class="n">{r["vid_p"]:.2f}</td><td class="n">{r["vid_xg"]:.2f}</td><td class="n">{p10.get(pid, 0)} / {v10.get(pid, 0)}</td><td class="n">{_spp_sen(vietas[str(r["pret"])]) if str(r["pret"]) in vietas else "–"}</td></tr>')
    galva = ('<thead><tr><th class="n">#</th><th>Player</th><th>Opp</th><th class="lk">Time</th><th class="n" title="Chance of at least one point">Point</th><th class="n" title="Chance of at least one goal">Goal</th>'
             '<th class="n" title="Points per game this season">P/GP</th><th class="n" title="Expected goals per game this season">xG/GP</th>'
             '<th class="n" title="Games with a point / with a goal in the last 10">Last 10 P / G</th>'
             '<th class="n" title="Opponent rank in chances allowed (expected goals against per game, last 30 days): 1st = allows the most">Opp chances allowed</th></tr></thead>')
    return f'<div class="lg-w"><table class="lg-t spp-t spp-pl">{galva}<tbody>{"".join(tr)}</tbody></table></div>'


def _spp_zurnals(x):
    """Rezultāti pa dienām (jaunākā augšā)."""
    e, tr = _html.escape, []
    for d_, y in x.groupby("diena", sort=False):
        w, l_ = int((y["rezultats"] == "W").sum()), int((y["rezultats"] == "L").sum())
        pap = "" if y["saglabats"].astype(str).str.len().gt(3).any() else ' · <span class="dim">recalculated</span>'
        rez = f'<span class="{"pos" if w > l_ else "neg" if w < l_ else ""}">{w}-{l_}</span>' if w + l_ else "waiting for results"
        tr.append(f'<tr class="lg-day"><td colspan="5"><b>{_pk_diena(pd.Timestamp(d_))}</b> · {rez}{pap}</td></tr>')
        for r in y.to_dict("records"):
            pl = {"W": ("✓", "w"), "L": ("✗", "l"), "N": ("DNP", "p")}.get(r["rezultats"], ("pending", "pend"))
            tr.append(f'<tr><td class="vd"><img src="{e(da.logo_url(str(r["komanda"])))}" alt=""><b>{_spp_vards(r["playerId"], r["vards"])}</b></td><td class="nw">{"vs" if int(r["majas"]) else "@"} {e(str(r["pret"]))}</td>'
                      f'<td class="n">{float(r["p"]) * 100:.0f}%</td><td>{_pk_pill(*pl)}</td><td class="nw dim">{e(str(r["teksts"]))}</td></tr>')
    return ('<div class="lg-w"><table class="lg-t spp-t spp-z"><thead><tr><th>Player</th><th>Opp</th><th class="n">Chance</th><th>Result</th><th>Line</th></tr></thead>'
            f'<tbody>{"".join(tr)}</tbody></table></div>')


def lapa_speletaju_picks(diena, speles, pro):
    """Cilne Player picks: ieskaite, dienas izvēles, pārējie kandidāti (Pro), rezultāti pa dienām (Pro)."""
    dati = _spp_dati()
    if dati is None:
        st.info("Player picks need this season's player and shot data – they will appear after the first games.")
        return
    m, B, vest = dati
    st.markdown(SPP_CSS, unsafe_allow_html=True)
    e = _html.escape
    t1, n1, p1 = m.ieskaite(vest, "POINT")
    t2, n2, p2 = m.ieskaite(vest, "GOAL")
    beig = vest[(vest["veids"] == "POINT") & vest["rezultats"].isin(["W", "L"])]
    d10 = beig[beig["diena"].isin(sorted(beig["diena"].unique())[-10:])] if len(beig) else beig
    t3, n3, _ = m.ieskaite(d10, "POINT")
    lk = [int(((y["rezultats"] == "W").sum())) for _, y in d10.groupby("diena")] if len(d10) else []
    t4, n4, _ = m.ieskaite(beig[beig["vieta"] == 1], "POINT")
    kk = [kpi_kartite("Point picks · season", f'<span class="s">{t1}–{n1 - t1}</span>', f"{100 * t1 / n1:.0f}% got a point · model said {100 * p1:.0f}%" if n1 else "no results yet"),
          kpi_kartite("Last 10 game days", f'<span class="s">{t3}–{n3 - t3}</span>', f"{100 * t3 / n3:.0f}% got a point" if n3 else "no results yet", likne=likne_svg(lk)),
          kpi_kartite("Goal picks · season", f'<span class="s">{t2}–{n2 - t2}</span>', f"{100 * t2 / n2:.0f}% scored · model said {100 * p2:.0f}%" if n2 else "no results yet"),
          ]
    kk.insert(1, kpi_kartite("No. 1 pick of the day", f'<span class="s">{t4}–{n4 - t4}</span>', f"{100 * t4 / n4:.0f}% got a point" if n4 else "no results yet"))
    st.markdown(f'<div class="kk-r">{"".join(kk)}</div>', unsafe_allow_html=True)
    if not diena:
        st.info("There are no upcoming games in the schedule right now.")
    else:
        with st.container(key="frinda_spp"):
            veids = SPP_VEIDI[izvele("", list(SPP_VEIDI), key="spp_veids")]
        stat = m.traumu_statusi(da.ielasit_tabulu("fantasy_espn"))
        sl = [(int(r["game_id"]), r["majas_komanda"], r["viesu_komanda"], r["sakuma_laiks_utc"]) for _, r in speles.iterrows()]
        k = m.kandidati(B, sl, diena, stat)
        arh = m.ielasit_arhivu()
        sg = arh[(arh["diena"].astype(str) == str(diena)) & (arh["veids"] == veids)] if len(arh) else arh
        sg = sg[[stat.get(int(p), "") not in m.NESPELE for p in sg["playerId"]]] if len(sg) else sg
        kartes = [(r, r["saglabats"]) for r in sg.to_dict("records")]
        truk = m.N_PICK - len(kartes)
        if truk > 0 and len(k):
            jauni = m.atlasit(k, veids, truk, [int(r["playerId"]) for r, _ in kartes])
            kartes += [(dict(r, p=r[veids]), "") for r in jauni.to_dict("records")]
        kartes.sort(key=lambda z: -float(z[0]["p"]))
        if not kartes:
            st.info("Nobody stands out for this day.")
        redz = kartes if pro else kartes[:1]
        st.markdown('<div class="spp">' + "".join(_spp_karte(B, r, veids, s_) for r, s_ in redz) + "</div>", unsafe_allow_html=True)
        if not pro:
            st.markdown(pro_bloks("all picks of the day, the next days, the next 20 best players and every result this season."), unsafe_allow_html=True)
        else:
            if any(not s_ for _, s_ in kartes):
                st.caption("Preliminary – the picks of the day are saved in the morning before the games and no longer change; a player ruled out before his game is replaced by the next one.")
            tab = _spp_tabula(B, k, veids, [int(r["playerId"]) for r, _ in kartes]) if len(k) else ""
            if tab:
                st.markdown(f'<div class="spp-v">Next best</div>{tab}', unsafe_allow_html=True)
    if pro and len(vest):
        x = vest[vest["veids"] == SPP_VEIDI.get(st.session_state.get("spp_veids"), "POINT")]
        dd = list(dict.fromkeys(x["diena"]))
        st.markdown('<div class="spp-v">Results</div>' + _spp_zurnals(x[x["diena"].isin(dd[:5])]), unsafe_allow_html=True)
        if len(dd) > 5:
            with st.expander(f"All {len(dd)} game days this season"):
                st.markdown(_spp_zurnals(x[~x["diena"].isin(dd[:5])]), unsafe_allow_html=True)
    with st.expander("How player picks work"):
        st.markdown(
            "- **Player:** his own average this season and in the last 21 days, pulled toward the league average (the fewer games, the more). For goals – 35% actual goals and "
            "65% expected goals (shot quality).\n"
            "- **Opponent:** how many expected goals the opponent allowed per game in the last 30 days compared with the league.\n"
            "- **Home ice** adds a little.\n"
            f"- **Pick of the day:** the {m.N_PICK} players with the highest chance – at least {m.MIN_P['POINT'] * 100:.0f}% for a point, {m.MIN_P['GOAL'] * 100:.0f}% for a goal – among those who played in one of "
            "their team's last two games and are not ruled out. Points come first: a goal in one single game is much harder to predict.\n"
            "- **Record:** picks are saved before the games. Days before the archive started are marked “recalculated” – the same formula, using only the games played before that day. "
            "Players who did not play are not counted.")
    st.caption("A mathematical estimate from the available data, not a guarantee.")


def speles_prognoze(home, away, sak, po, md):
    """Modeļa prognoze vienai nākamajai spēlei (ar atpūtu, ceļu un ticamajiem / paziņotajiem vārtsargiem): (pr, vs_h, st_h, vs_a, st_a).
    (v1.1.162) Kešota: dienas vai skata maiņa Predictions lapā jau aprēķinātās spēles vairs nerēķina no jauna."""
    return _speles_prognoze_kess((da.modela_versija(), VERSIJA), home, away, pd.Timestamp(sak).isoformat(), po, md)


@st.cache_data(show_spinner=False, max_entries=200)
def _speles_prognoze_kess(versija, home, away, sak, po, _md):
    g, mod, (p, _), _, vr, vu = _md
    sak = pd.Timestamp(sak)
    fk = _speles_faktori(home, away, sak)
    sts = modelis.vartsargu_statusi(da.ielasit_tabulu("fantasy_espn"))             # (v1.1.161) traumētos vārtsargus vairs neparedz

    def tic(kom, b2b):
        dn = [_et_datums(x_[0]) for x_ in komandas_speles_pirms(kom, pd.Timestamp(sak))] + [_et_datums(sak)]
        ped = vr.loc[vr["team"] == kom, "datums"].max()                             # komandas vēl neaizvadītās spēles līdz šai ieskaitot
        return modelis.ticamie_vartsargi(vr, kom, b2b, vu, sts, [d_ for d_ in dn if pd.notna(ped) and pd.Timestamp(d_) > ped])
    vs_h = tic(home, fk["b2b_h"]) if vr is not None else []
    vs_a = tic(away, fk["b2b_a"]) if vr is not None else []
    svs = da.ielasit_sakuma_vartsargus()                           # paziņotie sākuma vārtsargi aizstāj rotāciju
    vs_h, st_h = modelis.apstiprinatie_vartsargi(vs_h, vr, home, *da.sakuma_vartsargs(svs, home, away, home, sak), vu)
    vs_a, st_a = modelis.apstiprinatie_vartsargi(vs_a, vr, away, *da.sakuma_vartsargs(svs, home, away, away, sak), vu)
    pr = modelis.prognoze(mod, g, home, away, p, po=po, vg_h=modelis.sagaidama_attieciba(vs_h),
                          vg_a=modelis.sagaidama_attieciba(vs_a), **fk)
    return pr, vs_h, st_h, vs_a, st_a


def lapa_prognozes():
    adm = ir_funkcija("tirgus")                          # (v1.1.87) publiski – statistikas modelis; koeficienti, picks, modelis pret tirgu – admin
    SADALAS = (["Spēles"] + (["Player picks"] if _spp_modulis() else []) + (["Picks", "Pick history"] if adm else []) + ["Accuracy"]     # (v1.1.138); Player picks – v1.1.183
               + (["Modelis pret tirgu"] if adm else []))
    dienas = _prognozu_dienas()
    pro = ir_funkcija("pro")
    if not pro:
        dienas = dienas[:1]                              # (v1.1.89) free: tikai tuvākā spēļu diena
    if st.query_params.get("picks") == "history":         # (v1.1.138) v1.1.137 saites ?view=picks&picks=history
        st.query_params["view"] = "history"
        adrese_nonemt("picks")
    izv_adrese("prog_sad2", "view", {"Spēles": "games", "Player picks": "players", "Accuracy": "accuracy", "Picks": "picks",     # (v1.1.137) F5 saglabā skatu
                                     "Pick history": "history", "Modelis pret tirgu": "model-vs-market"})
    spel = _izv_vertiba("prog_sad2", SADALAS, "Spēles") == "Player picks"       # (v1.1.183) šai cilnei – savs virsraksts
    with st.container(key="galva_prog"):
        st.markdown(lapas_galva("Statistical model", "Player picks", "The players most likely to get a point or score – from their own numbers, the opponent's defense and home ice")
                    if spel else lapas_galva("Modelis", "Prognozes", "Puasona modelis ar vārtsargiem, atpūtu, ceļu un sastāviem · "
                                "taisnīgais koeficients = 1 / varbūtība · pamatlaiks") if adm else
                    lapas_galva("Statistical model", "Game predictions", "Win probabilities and expected goals from team strength, xG, "
                                "goalies, rest, travel and lineups · regulation time"), unsafe_allow_html=True)
        with st.container(key="gdala_prog"):
            sadala = _izv_vertiba("prog_sad2", SADALAS, "Spēles")
            if sadala != "Pick history":
                adrese_nonemt("market", "status")
            if sadala in ("Spēles", "Player picks") and dienas:
                etik = {d: et for d, et, _ in dienas}     # pogu redzamie nosaukumi (vērtība – datums)
                diena = izvele("", list(etik), key="prog_diena", etiketes=etik)
            else:
                diena = None
            izvele("", SADALAS, key="prog_sad2")
    if sadala == "Player picks":                         # (v1.1.183) spēlētāju punkti un vārti – nav atkarīgi no komandu modeļa
        lapa_speletaju_picks(diena, next((gg for d, _, gg in dienas if d == diena), None), pro)
        return
    md = modela_dati(da.modela_versija())                # pārrēķina tikai, kad mainās spēles / vārtsargi / metieni / iestatījumi
    if md[1] is None:
        st.info("The model has no data yet (neither this season nor DB).")
        return
    g, mod, (p, meta), rindas, vr, vu = md
    if sadala == "Accuracy":
        with st.container(key="karte_prec"):
            precizitates_bloks(p, meta)
        return
    if sadala == "Picks" and adm:
        lapa_picks(md)
        return
    if sadala == "Pick history" and adm:
        if picks is None:
            st.info("This section needs the file picks.py.")
        else:
            picks_vesture()
        return
    if sadala == "Modelis pret tirgu" and adm:
        with st.container(key="karte_mpt"):
            st.markdown(f'<div class="kg-v">{_html.escape(T("Modelis pret tirgu (reālās spēles)"))}</div>', unsafe_allow_html=True)
            modelis_pret_tirgu_bloks()
        return
    if KAL is None or KAL.empty:
        st.warning("Schedule not found (sezonas/nhl_kalendars.csv).")
        return
    if not dienas:
        st.info("There are no upcoming games in the schedule right now.")
        return
    speles = next((gg for d, _, gg in dienas if d == diena), dienas[0][2])

    # ---- prognozes izvēlētajai dienai (vajag jau KPI kartītēm) ----
    kartites, brid_kom, vg_apst, vg_kopa, starpibas, favoriti = [], 0, 0, 0, [], []
    nor_b = {}                                           # (v1.1.162) noraidījumu kopīgā daļa – vienreiz visām dienas spēlēm
    for _, r in speles.iterrows():
        home, away, sak = r["majas_komanda"], r["viesu_komanda"], r["sakums_lv"]
        po = int(str(r.get("speles_tips", "RS")) == "PO")
        pr, vs_h, st_h, vs_a, st_a = speles_prognoze(home, away, sak, po, md)
        vardi, ref_pr, liga_kopa = speles_tiesnesi(r["game_id"])
        tk = (ref_pr["kopa"] / liga_kopa) if (vardi and ref_pr is not None and liga_kopa and pd.notna(ref_pr["kopa"])) else 1.0
        if po not in nor_b:
            nor_b[po] = modelis.noraidijumu_baze(rindas, tips="PO" if po else "RS")
        nor = modelis.noraidijumi(rindas, home, away, p=p, tiesnesu_koef=tk, tips="PO" if po else "RS", baze=nor_b[po])
        tiesn_txt = ("Referees: " + ", ".join(vardi)) if vardi else "Referees: TBD"
        tirg = _tirgus_dati(home, away, pr) if adm else None
        o1_, o2_ = pr["ar_ot"]["1"], pr["ar_ot"]["2"]
        favoriti.append((o1_, home, away, True) if o1_ >= o2_ else (o2_, away, home, False))      # (v1.1.100) 4. – favorīts mājās?
        kartites.append(prognozes_karte_html(home, away, sak, tiesn_txt, pr, nor, mod, [(away, vs_a, st_a), (home, vs_h, st_h)], tirg))
        sast = pr["faktori"].get("sastavs") or (1.0, 1.0, 0.0, 0.0, None, None)
        brid_kom += sum(1 for inf, sd in ((sast[4], sast[2]), (sast[5], sast[3])) if inf and inf.get("trukst") and sd <= -5)
        for vs, st_ in ((vs_h, st_h), (vs_a, st_a)):
            if vs:
                vg_kopa += 1
                vg_apst += int(st_ == "Confirmed")
        if tirg and tirg.get("ml"):
            for izn, kom_, pret in (("1", home, away), ("2", away, home)):
                starpibas.append(((pr["ar_ot"][izn] - tirg["ml"][izn]) * 100, kom_, pret, pr["ar_ot"][izn], tirg["ml"][izn]))

    # ---- KPI ----
    e = _html.escape
    prog_a, v_mpt = _mpt_dati(VERSIJA)
    kk = []
    if v_mpt and v_mpt.get("speles"):
        lg = v_mpt["logloss"]
        kk.append(kpi_kartite(T("Season accuracy"), f'<span class="s">{lg["modelis"]:.3f}</span>',
                              T("log loss 1X2 · market {} · {} games", f'{lg["tirgus_rits"]:.3f}', v_mpt["speles"]) if adm else
                              f'log loss 1X2 · {v_mpt["speles"]} games · lower = better'))
    else:
        kk.append(kpi_kartite(T("Season accuracy"), '<span class="s">–</span>', T("archive still building")))
    if not adm:                                         # (v1.1.87) publiski: lielākais favorīts pēc modeļa (bez tirgus)
        fav_ = max(favoriti, default=None)
        if fav_:
            kk.append(kpi_kartite("Strongest favourite", f'<span class="s">{e(fav_[1])}</span><span class="n">{e(("vs " if fav_[3] else "@ ") + fav_[2])}</span>',
                                  f"win incl. OT {fav_[0] * 100:.0f}%"))
        else:
            kk.append(kpi_kartite("Strongest favourite", '<span class="s">–</span>', "no games"))
    elif starpibas:
        d, kom_, pret, pm_, pt_ = max(starpibas, key=lambda z: abs(z[0]))
        kk.append(kpi_kartite(T("Biggest gap vs market"), f'<span class="s">{e(kom_)}</span><span class="n">{e(T("pret {}", pret))}</span>',
                              f"model {pm_ * 100:.0f}% · market {pt_ * 100:.0f}% · {_ar_zimi(d)} pp"))      # (v1.1.162) īsāk – 1300 px ekrānā beigas nogriezās
    else:
        kk.append(kpi_kartite(T("Biggest gap vs market"), '<span class="s">–</span>', T("no odds for these games yet")))
    kk.append(kpi_kartite(T("Lineup alerts"), f'<span class="s">{brid_kom}</span>',
                          T("teams missing key players") if brid_kom else T("no key players missing")))
    kk.append(kpi_kartite(T("Goalies confirmed"), f'<span class="s">{vg_apst} / {vg_kopa}</span>', T("checked before games")))
    st.markdown(f'<div class="kk-r">{"".join(kk)}</div>', unsafe_allow_html=True)
    if not pro:
        st.markdown(pro_bloks("the next days' games, why the model thinks so (goalies, lineups, rest, travel) and all probabilities "
                              "(totals, ±1.5, periods, exact scores)."), unsafe_allow_html=True)
    st.markdown(f'<div class="gk-r">{"".join(kartites)}</div>', unsafe_allow_html=True)
    st.caption("Predictions are a mathematical estimate from the available data (regulation), not a guarantee.")
    with st.expander("How the model works and how accurate it is", expanded=False):
        _modela_skaidrojums(p, meta)
