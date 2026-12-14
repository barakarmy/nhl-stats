# NHL stats – lapas/b2b.py: lapa Back to Back.
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

# ============================================================================
# LAPA: BACK TO BACK (spēles divas dienas pēc kārtas)
# B2B = komanda spēlē divās pēc kārtas esošās dienās pēc ASV austrumu laika (kā skaita NHL). "2. spēle" = spēle bez atpūtas dienas,
# "1. spēle" = spēle, pēc kuras nākamajā dienā ir vēl viena (arī kalendārā ieplānota). Statistika – pamatlaiks, bilance – oficiālā.
# ============================================================================
B2B_TZ = "America/New_York"


def _b2b_grafiks():
    """Visas šīs sezonas komandu spēles (aizvadītās + kalendārā plānotās): game_id, komanda, et (spēles datums ASV austrumu laikā)."""
    rindas = []
    dfv = globals().get("DF_VISS")
    dfv = DF if dfv is None else dfv
    if dfv is not None and not dfv.empty:
        et = pd.to_datetime(dfv["sakums"], utc=True, errors="coerce").dt.tz_convert(B2B_TZ).dt.normalize().dt.tz_localize(None)
        et = et.fillna(pd.to_datetime(dfv["datums"]) - pd.Timedelta(days=1))          # bez laika: Rīgas datums − 1 diena (spēles ASV vakarā)
        rindas.append(pd.DataFrame({"game_id": dfv["game_id"].to_numpy(), "komanda": dfv["komanda"].to_numpy(), "et": et.to_numpy()}))
    if KAL is not None and not KAL.empty:
        et = pd.to_datetime(KAL["sakums_lv"], utc=True, errors="coerce").dt.tz_convert(B2B_TZ).dt.normalize().dt.tz_localize(None)
        et = et.fillna(pd.to_datetime(KAL["datums"], errors="coerce"))
        for puse in ("majas_komanda", "viesu_komanda"):
            rindas.append(pd.DataFrame({"game_id": KAL["game_id"].to_numpy(), "komanda": KAL[puse].to_numpy(), "et": et.to_numpy()}))
    if not rindas:
        return pd.DataFrame(columns=["game_id", "komanda", "et"])
    g = pd.concat(rindas, ignore_index=True).dropna(subset=["et"]).drop_duplicates(["game_id", "komanda"], keep="first")
    return g.sort_values(["komanda", "et", "game_id"]).reset_index(drop=True)


def b2b_atputa():
    """
    Katrai komandas spēlei: atputa (dienas kopš iepriekšējās spēles − 1; 0 = B2B 2. spēle), b2b1 (nākamajā dienā vēl spēle), b2b2,
    un pretinieka atpūta tajā pašā spēlē (pret_atputa, pret_b2b2). Indekss: (game_id, komanda).
    """
    g = _b2b_grafiks()
    if g.empty:
        return g
    gr = g.groupby("komanda")["et"]
    g["atputa"] = (g["et"] - gr.shift(1)).dt.days - 1
    g["b2b1"] = (gr.shift(-1) - g["et"]).dt.days == 1
    g["b2b2"] = g["atputa"] == 0
    pret = g[["game_id", "komanda", "atputa", "b2b2"]].rename(columns={"komanda": "_pk", "atputa": "pret_atputa", "b2b2": "pret_b2b2"})
    g = g.merge(pret, on="game_id", how="left")
    g = g[g["_pk"] != g["komanda"]].drop(columns="_pk")
    return g.set_index(["game_id", "komanda"])


def _b2b_bilance(x):
    """Komandu bilance un vārti dotajām spēlēm (DF rindām)."""
    if x.empty:
        return pd.DataFrame()
    s = x.assign(w=(x["rez"] == "W").astype(int), l=(x["rez"] == "L").astype(int), otl=(x["rez"] == "OTL").astype(int))
    g = s.groupby("komanda")
    out = pd.DataFrame({"sp": g.size(), "W": g["w"].sum(), "L": g["l"].sum(), "OTL": g["otl"].sum(), "PTS": g["pts"].sum(),
                        "G_sp": g["g_reg"].mean(), "Z_sp": g["z_reg"].mean(), "SOG_sp": g["sog_reg"].mean(), "SA_sp": g["sog_pret_reg"].mean(),
                        "G": g["g_reg"].sum(), "Z": g["z_reg"].sum()})
    out["pts_pct"] = out["PTS"] / (2 * out["sp"]) * 100
    out["win_pct"] = out["W"] / out["sp"] * 100
    out["Starpiba"] = out["G"] - out["Z"]
    return out


def lapa_b2b():
    lapas_virsraksts("back-to-back")
    augsa = st.container()
    with st.container(key="frinda_b2b"):
        spele = izvele("Spēle", ["2. spēle (bez atpūtas)", "1. spēle"], key="b2b_sp")
        scope = sledzis("Spēles", ["Mājās", "Izbraukumā"], "Visas", key="b2b_s")
        pret_f = sledzis("Opponent", ["Atpūties", "Arī B2B"], "Jebkurš", key="b2b_p")
    atp = b2b_atputa()
    if atp.empty or DF.empty:
        st.info("No data for this view.")
        return
    x = da.filtret(DF, scope, None)
    x = x.join(atp[["atputa", "b2b1", "b2b2", "pret_atputa", "pret_b2b2"]], on=["game_id", "komanda"])
    kolonna = "b2b2" if spele.startswith("2.") else "b2b1"
    b2b = x[x[kolonna].fillna(False).astype(bool)]
    if pret_f == "Atpūties":
        b2b = b2b[b2b["pret_atputa"].fillna(-1) >= 1]
    elif pret_f == "Arī B2B":
        b2b = b2b[b2b["pret_b2b2"].fillna(False).astype(bool)]
    citas = x[~x[kolonna].fillna(False).astype(bool)]
    t = _b2b_bilance(b2b)
    c = _b2b_bilance(citas)
    sp_txt = "in the 2nd game (no day of rest)" if kolonna == "b2b2" else "in the 1st game (another game the next day)"
    with augsa:
        if not t.empty:
            vid_b = (2 * t["W"].sum() + t["OTL"].sum()) / (2 * t["sp"].sum()) * 100
            vid_c = (2 * c["W"].sum() + c["OTL"].sum()) / (2 * c["sp"].sum()) * 100 if not c.empty and c["sp"].sum() else float("nan")
            st.markdown(f'<div class="fk-liga">B2B {sp_txt}: kopā {int(t["sp"].sum())} spēles · līgā <b>{vid_b:.0f}%</b> punktu '
                        f'(citās spēlēs {vid_c:.0f}%) · win {t["W"].sum() / t["sp"].sum() * 100:.0f}%</div>', unsafe_allow_html=True)
    if t.empty:
        st.info("No such games yet.")
    else:
        t["pts_citas"] = c["pts_pct"].reindex(t.index)
        t["pts_starp"] = t["pts_pct"] - t["pts_citas"]
        sez = da.kopsavilkums(DF, "Visas", None)                  # visas sezonas bilance – vienādu B2B rādītāju secībai
        t["sez_PTS"] = sez["PTS"].reindex(t.index)
        t["sez_W"] = sez["W"].reindex(t.index)
        kartes = [kom_kartes(t, "pts_pct", "Points % in B2B games", lambda v: f"{v:.0f}%", lambda k: f" · {int(t.loc[k, 'W'])}-{int(t.loc[k, 'L'])}-{int(t.loc[k, 'OTL'])}",
                             seciba=[("W", True), ("Starpiba", True), ("sez_PTS", True), ("sez_W", True)],
                             tip_f=lambda k: f"{int(t.loc[k, 'W'])} win, {int(t.loc[k, 'L'])} loss, {int(t.loc[k, 'OTL'])} OT/SO loss {int(t.loc[k, 'sp'])} B2B spēlēs"),
                  kom_kartes(t, "sp", "Most B2B games", lambda v: f"{int(v)}", lambda k: f" · {t.loc[k, 'pts_pct']:.0f}% punktu",
                             seciba=[("pts_pct", True), ("sez_PTS", True)]),
                  kom_kartes(t, "pts_starp", "Handles it best (vs other games)", lambda v: f"{v:+.0f}", lambda k: f" · {t.loc[k, 'pts_pct']:.0f}% pret {t.loc[k, 'pts_citas']:.0f}%",
                             seciba=[("sp", True), ("sez_PTS", True)], filtrs=lambda y: y["pts_starp"].notna(),
                             tip_f=lambda k: f"Punkti % B2B spēlēs mīnus punkti % citās spēlēs (procentpunkti)"),
                  kom_kartes(t, "pts_starp", "Biggest drop (vs other games)", lambda v: f"{v:+.0f}", lambda k: f" · {t.loc[k, 'pts_pct']:.0f}% pret {t.loc[k, 'pts_citas']:.0f}%",
                             aug=False, seciba=[("sp", True), ("sez_PTS", True)], filtrs=lambda y: y["pts_starp"].notna(),
                             tip_f=lambda k: f"Punkti % B2B spēlēs mīnus punkti % citās spēlēs (procentpunkti)")]
        with augsa:
            st.markdown('<p class="ld-h">Topi</p>' + top_kartes_html(kartes), unsafe_allow_html=True)
        # burbulis uz "Sp.": šīs B2B spēles (jaunākā pirmā)
        burbuli = {}
        for kods, g_ in b2b.sort_values(["datums", "game_id"], ascending=False).groupby("komanda"):
            burbuli[kods] = burbula_html(f"B2B {sp_txt}{vietas_teksts(scope)}", [
                {"teksts": f"{pd.Timestamp(r.datums):%d.%m} {'vs' if r.majas == 1 else '@'} {da.pilns_nosaukums(r.pretinieks)}",
                 "saite": f"({int(r.g_tot)}:{int(r.z_tot)})", "url": speles_saite(r.game_id),
                 "piez": REZ_NOZIME.get(rez_kods(r.rez, r.beigas), "")} for r in g_.itertuples()])
        tabula(t, {"sp": "Sp.", "W": "W", "L": "L", "OTL": "OTL", "pts_pct": "Punkti %", "pts_citas": "Punkti % citās", "pts_starp": "B2B pret citām",
                   "G_sp": "Gūti/sp", "Z_sp": "Ielaisti/sp", "Starpiba": "Vārtu ±", "SOG_sp": "Metieni/sp", "SA_sp": "Pret. metieni/sp"},
               # secība: punkti % B2B spēlēs; vienādiem – vairāk uzvaru, labāka vārtu starpība, tad visas sezonas punkti un uzvaras (nevis alfabēts)
               sort_col=["pts_pct", "W", "Starpiba", "sez_PTS", "sez_W"], ascending=False, burbuli=burbuli,
               prog={"pts_pct": (0, 100)}, formati={"pts_pct": "{:.0f}", "pts_citas": "{:.0f}", "pts_starp": "{:+.0f}", "G_sp": "{:.2f}", "Z_sp": "{:.2f}",
                                                    "Starpiba": "{:+.0f}", "SOG_sp": "{:.1f}", "SA_sp": "{:.1f}"},
               vienadiem={"pts_pct": [("W", True), ("Starpiba", True), ("sez_PTS", True)], "W": [("pts_pct", True), ("sez_PTS", True)],
                          "L": [("pts_pct", False)], "OTL": [("pts_pct", False)], "sp": [("pts_pct", True), ("sez_PTS", True)],
                          "pts_citas": [("sez_PTS", True)], "pts_starp": [("sp", True), ("sez_PTS", True)],
                          "G_sp": [("Starpiba", True)], "Z_sp": [("Starpiba", False)], "Starpiba": [("G_sp", True), ("sez_PTS", True)],
                          "SOG_sp": [("G_sp", True)], "SA_sp": [("Z_sp", True)]},
               paskaidr={"Sp.": f"Cik B2B spēles komanda aizvadījusi ({sp_txt}); uzved, lai redzētu spēles",
                         "W": "Wins in these B2B games (incl. OT win and SO win)", "L": "Regulation losses in these B2B games",
                         "OTL": "Losses in overtime or a shootout (worth 1 point)",
                         "Punkti %": "Share of possible points (%) the team earned in B2B games (win = 2, OT/SO loss = 1). E.g. 1-1-0 = 50%",
                         "Punkti % citās": "The same stat in all other games this season (not B2B) – for comparison",
                         "B2B pret citām": "Punkti % B2B spēlēs mīnus Punkti % citās (procentpunkti). +20 = B2B spēlēs komanda spēlē labāk nekā parasti; "
                                           "−30 = B2B spēlēs ievērojami sliktāk (nogurums)",
                         "Gūti/sp": "Average goals scored per B2B game (regulation)", "Ielaisti/sp": "Average goals allowed per B2B game (regulation)",
                         "Vārtu ±": "Goal difference in all these B2B games combined (regulation)",
                         "Metieni/sp": "Average shots on goal per B2B game (regulation)", "Pret. metieni/sp": "Average opponent shots on goal per B2B game"})
        st.caption("Secība: Punkti % B2B spēlēs; ja vienāds – vairāk uzvaru, labāka vārtu starpība, tad komandas punkti un uzvaras visā sezonā. "
                   "Mazs spēļu skaits (1–2) ir nejaušs – skaties uz “Sp.” un “B2B pret citām”.")

    # --- nākamās B2B (kalendārs, 7 dienas uz priekšu) ---
    st.markdown('<p class="ld-h">Nākamās B2B (7 dienas)</p>', unsafe_allow_html=True)
    nak = []
    if KAL is not None and not KAL.empty:
        tagad = pd.Timestamp.now(tz=da.LV_TZ)
        k_ = KAL[(KAL["sakums_lv"] > tagad - pd.Timedelta(hours=3)) & (KAL["sakums_lv"] <= tagad + pd.Timedelta(days=7))]
        kal_idx = KAL.set_index("game_id")
        for r in k_.itertuples():
            for kods, majas in ((r.majas_komanda, True), (r.viesu_komanda, False)):
                if (r.game_id, kods) not in atp.index:
                    continue
                a_ = atp.loc[(r.game_id, kods)]
                if not bool(a_["b2b2"]):
                    continue
                # iepriekšējā (1.) spēle: tās pašas komandas spēle dienu iepriekš
                g1 = atp.xs(kods, level="komanda")
                g1 = g1[g1["et"] == a_["et"] - pd.Timedelta(days=1)]
                if g1.empty:
                    continue
                gid1 = g1.index[0]
                if gid1 in kal_idx.index:
                    k1 = kal_idx.loc[gid1]
                    k1 = k1.iloc[0] if isinstance(k1, pd.DataFrame) else k1
                    maj1, pret1, sak1 = k1["majas_komanda"] == kods, (k1["viesu_komanda"] if k1["majas_komanda"] == kods else k1["majas_komanda"]), k1["sakums_lv"]
                else:
                    r1 = RAW_VISS[RAW_VISS["game_id"] == gid1] if "RAW_VISS" in globals() else RAW[RAW["game_id"] == gid1]
                    if r1.empty:
                        continue
                    r1 = r1.iloc[0]
                    maj1, pret1, sak1 = r1["home_team"] == kods, (r1["away_team"] if r1["home_team"] == kods else r1["home_team"]), r1["sakums_lv"]
                pret2 = r.viesu_komanda if majas else r.majas_komanda
                pa = a_["pret_atputa"]
                pret_txt = "also B2B" if pd.notna(pa) and pa == 0 else (f"atpūties {int(pa)} d." if pd.notna(pa) else "–")
                nak.append({"_s": r.sakums_lv, "Logo": da.logo_url(kods), "Komanda": da.pilns_nosaukums(kods),
                            "1. spēle": f"{i18n.datums(pd.Timestamp(sak1), '%d.%m %H:%M')} {'vs' if maj1 else '@'} {da.pilns_nosaukums(pret1)}",
                            "2. spēle": f"{i18n.datums(pd.Timestamp(r.sakums_lv), '%d.%m %H:%M')} {'vs' if majas else '@'} {da.pilns_nosaukums(pret2)}",
                            "Pretinieks 2. spēlē": pret_txt})
    if nak:
        nd = pd.DataFrame(nak).sort_values(["_s", "Komanda"]).drop(columns="_s").reset_index(drop=True)
        df_html(nd, config={"Logo": st.column_config.ImageColumn("", width="small")}, kartot=False,
                paskaidr={"1. spēle": "First game (Riga time)", "2. spēle": "Second game the next day (US time) – no rest",
                          "Pretinieks 2. spēlē": "Whether the opponent is rested before this game (days without a game) or also playing a B2B"})
    else:
        st.markdown('<div class="fk-liga">Tuvāko 7 dienu kalendārā B2B spēļu nav.</div>', unsafe_allow_html=True)
    st.caption("B2B (back to back) – komanda spēlē divās dienās pēc kārtas (pēc ASV austrumu laika, kā to skaita NHL). "
               "Vārti un metieni ir pamatlaika; win, loss un punkti – oficiālie rezultāti.")


def lapa_mazakums():
    lapas_virsraksts("penalty-kill")
    augsa = st.container()
    with st.container(key="frinda_mz"):
        scope = sledzis("Spēles", ["Mājās", "Izbraukumā"], "Visas", key="mz_s")
        logs = sledzis("Period", ["Pēdējās 5", "Pēdējās 10"], "Visa sezona", key="mz_n")
    n = LOGI[logs]
    res = da.kopsavilkums(DF, scope, n)
    if res.empty:
        st.info("No data for this view.")
        return
    pari, _ = _apakskopa_pari(scope, n)
    v = _varti_df()
    sh = pd.DataFrame()
    if v is not None:
        sh = v[(v["strength"].astype(str).str.lower() == "sh") & (v["period_type"].astype(str).str.upper() == "REG")
               & pd.Series([(gi, kk) in pari for gi, kk in zip(v["game_id"], v["komanda"])], index=v.index)]
    res["SHG"] = sh.groupby("komanda").size() if not sh.empty else 0
    res["SHG"] = res["SHG"].fillna(0)
    res["PK_nosargati"] = res["PP_opp_pret"] - res["PPG_pret"]
    kol = {"PP_opp_pret": "Mazākuma reizes", "PK_nosargati": "Nosargāti", "PPG_pret": "Ielaisti",
           "SHG": "Gūti mazākumā", "PEN_sp": "Noraid/v.", "PK_pct": "PK %"}
    cfg = {"PK %": st.column_config.NumberColumn(format="%.1f"), "Noraid/v.": st.column_config.NumberColumn(format="%.1f")}
    pask = {"PK %": "Share of penalties killed (regulation)", "Mazākuma reizes": "Times the team played shorthanded (regulation)",
            "Nosargāti": "Penalty kills without a goal allowed", "Ielaisti": "Goals allowed while shorthanded", "Gūti mazākumā": "Goals scored while shorthanded (regulation)",
            "Noraid/v.": "Average penalties taken per game (regulation)"}
    tsh = spelētaju_situacijas_topi("sh", pari)
    kartes = [kom_kartes(res, "PK_pct", "PK % (teams)", lambda v: f"{v:.1f}%", lambda k: f" · {int(res.loc[k, 'PK_nosargati'])}/{int(res.loc[k, 'PP_opp_pret'])}",
                         filtrs=lambda x: x["PP_opp_pret"] > 0, seciba=[("PK_nosargati", True)],
                         tip_f=lambda k: f"{int(res.loc[k, 'PK_nosargati'])} no {int(res.loc[k, 'PP_opp_pret'])} mazākumiem izturēti"),
              kom_kartes(res, "SHG", "Shorthanded goals (teams)", lambda v: f"{int(v)}", filtrs=lambda x: x["SHG"] > 0, seciba=[("PK_pct", True)]),
              spel_kartes(tsh, "P", "Shorthanded points", lambda r: f" · {int(r.G)} v. + {int(r.A)} p."),
              spel_kartes(tsh, "G", "Shorthanded goals")]
    with augsa:
        st.markdown('<p class="ld-h">Topi</p>' + top_kartes_html(kartes), unsafe_allow_html=True)
    tabula(res, kol, sort_col=["PK_pct", "PK_nosargati"], config=cfg, paskaidr=pask,
           vienadiem={"PK_pct": [("PK_nosargati", True)], "PK_nosargati": [("PK_pct", True)], "PPG_pret": [("PP_opp_pret", False)],
                      "PP_opp_pret": [("PPG_pret", False)], "SHG": [("PK_pct", True)], "PEN_sp": [("PK_pct", False)]})


