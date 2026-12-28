# NHL stats – lapas/statistika/xg_lapa.py: lapa xG.
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

# ============================================================================
# LAPA: xG (paredzamie vārti) – komandas un vārtsargi: tikai pamatlaiks, bez tukšajiem vārtiem; spēlētāji (v1.1.182): visi metieni
# ============================================================================
XG_BISTAMS = 0.09                 # "bīstams metiens" (high-danger) – xG ≥ 0.09: ~ceturtā daļa metienu, ≈ katrs 7. kļūst par vārtiem
                                  # (tāds pats slieksnis kā onice.py / shorts.py; proporcija atbilst Natural Stat Trick HD iespējām)
XG_SASTAVI = {"Visi": (None, None), "5v5": ("5v5", "5v5"), "Vairākums": ("PP", "SH"), "Mazākums": ("SH", "PP")}   # (savi metieni, pretinieka metieni)

XG_PASKAIDROJUMS = """
**Kas ir xG (expected goals, paredzamie vārti)?** Katram metienam, kas nav bloķēts (vārtos, garām vai vārti), modelis piešķir varbūtību
kļūt par vārtiem – pēc tā, **no kurienes un kā** metiens izdarīts: attālums un leņķis pret vārtiem, metiena veids (plaukstas, uzsitiens,
pārmetiens u.c.), vai tas ir atlēciens, ātrais uzbrukums un sastāvs (5 pret 5, vairākums, mazākums). Piemēram, metiens no zilās līnijas ≈ 0.03,
atlēciens no vārtu priekšas ≈ 0.25–0.35. Saskaitot visus komandas metienus, iegūst, **cik vārtus komanda “būtu pelnījusi” gūt** pēc savu iespēju kvalitātes.
Modelis apmācīts uz iepriekšējo 3 sezonu metieniem (~240 000 metienu). Tukšie vārti un metienu sērijas netiek skaitīti, tikai pamatlaiks.

**Kāpēc tas noder?** Vārti hokejā ir reti un ļoti nejauši (rikošets, vārtsarga kļūda, stabiņš). xG mēra to, kas ir komandas kontrolē – **cik
labas iespējas tā rada un cik daudz pieļauj**. Tāpēc xG ir stabilāks un labāk paredz nākamās spēles nekā vārti: komanda ar labu xG, bet sliktiem
rezultātiem, parasti uzlabojas, un otrādi.

| Rādītājs | Ko nozīmē | Kā lasīt |
|---|---|---|
| **xG/sp** | Radīto iespēju kvalitāte vidēji spēlē | Vairāk = bīstamāks uzbrukums. Līgā ~2.8–3.0 |
| **xG pret/sp** | Pretiniekam pieļauto iespēju kvalitāte vidēji spēlē | Mazāk = labāka aizsardzība |
| **xG %** | Komandas xG / (komandas xG + pretinieku xG) | Virs 50% – komanda kontrolē spēli; viens no labākajiem formas rādītājiem |
| **xG ±/sp** | xG/sp mīnus xG pret/sp | Cik iespēju ziņā komanda ir pārāka par pretiniekiem vidēji spēlē |
| **Vārti − xG** | Gūtie vārti mīnus xG (kopā) | + = realizē labāk nekā “vajadzētu” (labi metēji vai veiksme), − = neveiksme/slikta realizācija; lieli skaitļi parasti izlīdzinās |
| **Vārtsargi (xG − ielaisti)** | Pretinieku xG mīnus ielaistie vārti (kopā) | + = vārtsargi ielaiž mazāk nekā gaidāms (labi vārtsargi vai veiksme) |
| **xG/metiens** | Vidējā viena metiena kvalitāte | Augstāks = komanda met no labākām pozīcijām, nevis “visu pēc kārtas” |
| **Bīstami/sp** | Metieni ar xG ≥ 0.09 vidēji spēlē (un pret) – ~ceturtā daļa metienu, ≈ katrs 7. kļūst par vārtiem | Īstas vārtu iespējas – atlēcieni, metieni no vārtu priekšas ("high-danger") |
| **PDO** | Metienu realizācija % + atvairīto metienu % (vārtos) | Līgā ≈ 100. Virs ~102 – komandai “veicas” (visticamāk kritīsies), zem ~98 – “neveicas” (visticamāk uzlabosies) |

**Spēlētājiem:** *ixG* – spēlētāja paša metienu xG; *Vārti − ixG* – vai viņš realizē vairāk vai mazāk nekā vidējs spēlētājs no tām pašām pozīcijām
(ilgstoši + ir labiem snaiperiem). **Vārtsargiem:** *GSAx* (goals saved above expected) = xG pret viņu − ielaistie vārti: + = atvairījis vairāk
nekā vidējs vārtsargs tādos pašos metienos – labākais vārtsarga kvalitātes rādītājs.

Mazs spēļu skaits (sezonas sākumā) – rādītāji vēl ļoti svārstās. Sastāva filtrs: *Vairākums* – komandas metieni vairākumā un pretinieka metieni
mazākumā tajās pašās situācijās (un otrādi *Mazākumam*).
"""


def metienu_xg_dati(versija, dala=None):
    """Katram neblokētam metienam pamatlaikā – xG (bez tukšajiem vārtiem): game_id, komanda, pretinieks, sastavs, xg, varti, uz_vartiem, bistams, metejs, vartsargs."""
    # (v1.1.162) pārrēķina tikai, kad mainās metieni, spēles vai xG modelis (nevis pēc katra vārtsargu / koeficientu ieraksta)
    return _metienu_xg_kess(_statistikas_v(), dala)


@st.cache_data(show_spinner=False, max_entries=3)
def _metienu_xg_kess(versija, dala):
    try:
        import xg as xgm
    except ImportError:
        return None
    m = ielasit_papildu("metieni", versija)
    mod = xgm.ielasit_modeli()
    if m is None or m.empty or not mod:
        return None
    m = m[pd.to_numeric(m["period"], errors="coerce") <= 3].copy()
    m["xg"] = xgm.xg_varbutibas(m, mod)
    m = m[m["xg"].notna()].copy()
    m["game_id"] = pd.to_numeric(m["game_id"], errors="coerce")
    m["varti"] = pd.to_numeric(m["varti"], errors="coerce").fillna(0)
    m["uz_vartiem"] = m["tips"].astype(str).isin(["sog", "goal"]).astype(int)
    m["bistams"] = (m["xg"] >= XG_BISTAMS).astype(int)
    m["metejs"] = pd.to_numeric(m["metejs"], errors="coerce")
    m["vartsargs"] = pd.to_numeric(m["vartsargs"], errors="coerce")
    return m[["game_id", "komanda", "pretinieks", "sastavs", "xg", "varti", "uz_vartiem", "bistams", "metejs", "vartsargs", "x", "y"]]


def metieni_visi_dati(dala=None):
    """(v1.1.182) Spēlētāja xG: visi neblokētie metieni, arī papildlaikā un tukšos vārtos (bez metienu sērijas) – tā to skaita vairums citu lapu.
    Viens un tas pats skaitlis ir spēlētāja kartītē, šajā lapā (Players) un komandas Luck cilnē. Komandām un vārtsargiem paliek metienu_xg_dati.
    Kolonnas: game_id, komanda, sastavs, metejs, varti, uz_vartiem, xg, bistams, tuksi, x, y. None – nav metienu vai modelī nav tukšo vārtu koeficientu."""
    return _metieni_visi_kess(_statistikas_v() + (da._mt(da.BASE / "xg.py"),), dala)


@st.cache_data(show_spinner=False, max_entries=3)
def _metieni_visi_kess(versija, dala):
    try:
        import xg as xgm
        m, mod = ielasit_papildu("metieni", versija), xgm.ielasit_modeli()
        tuksi = xgm.tuksu_xg(m, mod)
    except Exception:
        return None
    if tuksi is None:
        return None
    x = pd.DataFrame({"game_id": pd.to_numeric(m["game_id"], errors="coerce"), "komanda": m["komanda"], "sastavs": m["sastavs"],
                      "metejs": pd.to_numeric(m["metejs"], errors="coerce"), "varti": pd.to_numeric(m["varti"], errors="coerce").fillna(0),
                      "uz_vartiem": m["tips"].astype(str).isin(["sog", "goal"]).astype(int), "xg": xgm.xg_varbutibas(m, mod).fillna(tuksi),
                      "tuksi": tuksi.notna(), "x": m["x"], "y": m["y"]})
    x["bistams"] = ((x["xg"] >= XG_BISTAMS) & ~x["tuksi"]).astype(int)
    return x[x["xg"].notna() & x["metejs"].notna()]


def _xg_vards(veids, pid, vardi):
    """(v1.1.162) Vārds ar saiti uz spēlētāja / vārtsarga lapu (kā Players tabulā); nezināmam – tikai numurs."""
    if pd.isna(pid):
        return "–"
    v_ = vardi.get(int(pid))
    return HtmlSuna(f'<span class="fb">{nav_saite(veids, int(pid), v_) if v_ is not None else int(pid)}</span>')


def _xg_atlase(m, scope, n, sastavs):
    """(savi metieni, pretinieku metieni, spēļu pāri) izvēlētajām komandu spēlēm un sastāvam."""
    sub_ = da.filtret(DF, scope, n)
    pdf = sub_[["game_id", "komanda"]].drop_duplicates()
    pdf = pdf[pdf["game_id"].isin(set(m["game_id"]))]
    savi = m.merge(pdf, on=["game_id", "komanda"])
    pret = m.merge(pdf.rename(columns={"komanda": "pretinieks"}), on=["game_id", "pretinieks"])
    a, b = XG_SASTAVI[sastavs]
    if a:
        savi = savi[savi["sastavs"] == a]
        pret = pret[pret["sastavs"] == b]
    return savi, pret, pdf


def xg_komandu_tabula(m, scope, n, sastavs):
    savi, pret, pdf = _xg_atlase(m, scope, n, sastavs)
    if pdf.empty:
        return pd.DataFrame()
    t = pd.DataFrame({"GP": pdf.groupby("komanda").size()})
    gs = savi.groupby("komanda").agg(xGF=("xg", "sum"), GF=("varti", "sum"), SF=("uz_vartiem", "sum"), MF=("xg", "size"), HDF=("bistams", "sum"))
    gp = pret.groupby("pretinieks").agg(xGA=("xg", "sum"), GA=("varti", "sum"), SA=("uz_vartiem", "sum"), MA=("xg", "size"), HDA=("bistams", "sum"))
    t = t.join(gs).join(gp).fillna(0)
    t["xGF_sp"], t["xGA_sp"] = t["xGF"] / t["GP"], t["xGA"] / t["GP"]
    t["xG_pct"] = (t["xGF"] / (t["xGF"] + t["xGA"]).where((t["xGF"] + t["xGA"]) > 0) * 100)
    t["xGd_sp"] = t["xGF_sp"] - t["xGA_sp"]
    t["G_sp"], t["GA_sp"] = t["GF"] / t["GP"], t["GA"] / t["GP"]
    t["real"] = t["GF"] - t["xGF"]
    t["gsax"] = t["xGA"] - t["GA"]
    t["kval"] = (t["xGF"] / t["MF"]).where(t["MF"] > 0)
    t["HD_sp"], t["HDA_sp"] = t["HDF"] / t["GP"], t["HDA"] / t["GP"]
    sh = (t["GF"] / t["SF"]).where(t["SF"] > 0)
    sv = (1 - t["GA"] / t["SA"]).where(t["SA"] > 0)
    t["PDO"] = (sh + sv) * 100
    sez = da.kopsavilkums(DF, "Visas", None)
    t["sez_PTS"] = sez["PTS"].reindex(t.index)
    t.index.name = "komanda"
    return t


def lapa_xg():
    lapas_virsraksts("xg")
    m = metienu_xg_dati(VERSIJA, SEZ_DALA)
    if m is None or m.empty:
        st.info("xG needs shot data (sezonas/metieni.csv) and the xG model (sezonas/vesture/xg_modelis.json).")
        return
    augsa = st.container()
    with st.expander("What is xG and how to read this section", expanded=False):
        st.markdown(XG_PASKAIDROJUMS)
        st.markdown("**Players view:** a player's ixG counts every unblocked shot he took, also in overtime and into an empty net (no shootout) – the same "
                    "number as on his player card. Teams and goalies: regulation with a goalie in net.")
    with st.container(key="frinda_xg"):
        skats = izvele("View", ["Komandas", "Spēlētāji", "Vārtsargi"], key="xg_skats")
        sastavs = izvele("Sastāvs", list(XG_SASTAVI), key="xg_sast")
        scope = sledzis("Spēles", ["Mājās", "Izbraukumā"], "Visas", key="xg_s")
        logs = sledzis("Period", ["Pēdējās 5", "Pēdējās 10"], "Visa sezona", key="xg_n")
    n = LOGI[logs]
    t = xg_komandu_tabula(m, scope, n, sastavs)
    if t.empty:
        st.info("No data for this view.")
        return
    f2 = lambda v: _sk(v, 2)                                                                       # noqa: E731
    kartes = [kom_kartes(t, "xG_pct", "Best xG %", lambda v: f"{v:.1f}%", lambda k: f" · {t.loc[k, 'xGF']:.1f} : {t.loc[k, 'xGA']:.1f}",
                         seciba=[("xGd_sp", True), ("sez_PTS", True)],
                         tip_f=lambda k: f"xG {t.loc[k, 'xGF']:.1f} radīti, {t.loc[k, 'xGA']:.1f} pieļauti {int(t.loc[k, 'GP'])} spēlēs"),
              kom_kartes(t, "xGF_sp", "Most dangerous attack (xG/gm)", f2, lambda k: f" · gūti {_sk(t.loc[k, 'G_sp'], 2)}/sp", seciba=[("xG_pct", True)]),
              kom_kartes(t, "xGA_sp", "Best defense (xGA/gm)", f2, lambda k: f" · ielaisti {_sk(t.loc[k, 'GA_sp'], 2)}/sp", aug=False,
                         seciba=[("xG_pct", True)]),
              kom_kartes(t, "real", "Finishing above xG", lambda v: f"{v:+.1f}", lambda k: f" · {int(t.loc[k, 'GF'])} vārti no {t.loc[k, 'xGF']:.1f} xG",
                         seciba=[("xG_pct", True)], tip_f=lambda k: "Gūti vairāk nekā paredzēts – labi metēji vai veiksme (bieži izlīdzinās)"),
              kom_kartes(t, "real", "Finishing below xG (may improve)", lambda v: f"{v:+.1f}", lambda k: f" · {int(t.loc[k, 'GF'])} vārti no {t.loc[k, 'xGF']:.1f} xG",
                         aug=False, seciba=[("xG_pct", True)], tip_f=lambda k: "Gūti mazāk nekā paredzēts – nākotnē parasti tuvojas xG"),
              kom_kartes(t, "PDO", "Luckiest (PDO)", lambda v: f"{v:.1f}", lambda k: f" · {int(t.loc[k, 'GP'])} sp.", seciba=[("xG_pct", False)],
                         tip_f=lambda k: "Realizācija % + atvairīto metienu %. Virs ~102 – rezultāti labāki par spēli, visticamāk kritīsies")]
    if sastavs == "Vairākums":                 # speciālās situācijas: xG % un PDO nav jēgpilni – tikai uzbrukums vairākumā
        kartes = [kartes[1], kartes[3], kartes[4]]
        kartes[0] = (kartes[0][0].replace("Most dangerous attack", "Most dangerous power play"), kartes[0][1])
    elif sastavs == "Mazākums":                # tikai aizsardzība mazākumā
        kartes = [kartes[2]]
        kartes[0] = (kartes[0][0].replace("Best defense", "Best penalty kill"), kartes[0][1])
    with augsa:
        st.markdown('<p class="ld-h">Topi</p>' + top_kartes_html(kartes), unsafe_allow_html=True)

    if skats == "Komandas":
        tabula(t, {"GP": "Sp.", "xGF_sp": "xG/sp", "xGA_sp": "xG pret/sp", "xG_pct": "xG %", "xGd_sp": "xG ±/sp", "G_sp": "Vārti/sp",
                   "real": "Vārti − xG", "gsax": "Vārtsargi (xG − ielaisti)", "kval": "xG/metiens", "HD_sp": "Bīstami/sp", "HDA_sp": "Bīstami pret/sp",
                   "PDO": "PDO"},
               sort_col=({"Vairākums": ["xGF_sp", "xG_pct", "sez_PTS"], "Mazākums": ["xGA_sp", "xG_pct", "sez_PTS"]}.get(sastavs, ["xG_pct", "xGd_sp", "sez_PTS"])),
               ascending=([True, False, False] if sastavs == "Mazākums" else False),
               prog={"xG_pct": (30, 70)},
               formati={"xGF_sp": "{:.2f}", "xGA_sp": "{:.2f}", "xG_pct": "{:.1f}", "xGd_sp": "{:+.2f}", "G_sp": "{:.2f}", "real": "{:+.1f}",
                        "gsax": "{:+.1f}", "kval": "{:.3f}", "HD_sp": "{:.1f}", "HDA_sp": "{:.1f}", "PDO": "{:.1f}"},
               vienadiem={"xG_pct": [("xGd_sp", True), ("sez_PTS", True)], "xGF_sp": [("xG_pct", True)], "xGA_sp": [("xG_pct", False)],
                          "xGd_sp": [("xG_pct", True)], "real": [("xG_pct", True)], "gsax": [("xG_pct", True)], "PDO": [("xG_pct", False)],
                          "HD_sp": [("xGF_sp", True)], "HDA_sp": [("xGA_sp", True)], "kval": [("xGF_sp", True)], "GP": [("sez_PTS", True)]},
               paskaidr={"Sp.": "Games with shot data in the selected filter",
                         "xG/sp": "Expected goals per game – how dangerous the chances the team creates are (more = better)",
                         "xG pret/sp": "Opponents' expected goals per game – how dangerous the chances the team allows are (less = better)",
                         "xG %": "Team's share of all xG in its games. Above 50% – the team controls the game",
                         "xG ±/sp": "xG/gm minus xGA/gm",
                         "Vārti/sp": "Actual goals scored per game (from shots, excluding empty-net goals)",
                         "Vārti − xG": "Scored minus expected (total): + finishing above expectation (good shooters or luck), − below expectation",
                         "Vārtsargi (xG − ielaisti)": "Opponent xG minus goals allowed (total): + the goalies allow fewer than expected",
                         "xG/metiens": "Average shot quality (xG per unblocked shot)",
                         "Bīstami/sp": f"Metieni ar xG ≥ {XG_BISTAMS:.2f} vidēji spēlē – īstas vārtu iespējas",
                         "Bīstami pret/sp": f"Pretinieka metieni ar xG ≥ {XG_BISTAMS:.2f} vidēji spēlē",
                         "PDO": "Shooting % + save % (on goal). League ≈ 100; above ~102 – lucky, below ~98 – unlucky"})
        st.caption({"Vairākums": "Secība: xG/sp vairākumā (bīstamākais vairākums augšā). xG % un PDO speciālajās situācijās nav jēgpilni.",
                    "Mazākums": "Secība: xG pret/sp mazākumā (mazāk = labāk). xG % un PDO speciālajās situācijās nav jēgpilni."}.get(
            sastavs, "Secība: xG %; vienādiem – xG ±/sp, tad komandas punkti sezonā.") + " Vairāk paskaidrojumu – “Kas ir xG un kā lasīt šo sadaļu”.")
        return

    savi, pret, pdf = _xg_atlase(m, scope, n, sastavs)
    komandas = ["Visas komandas"] + sorted(da.KOMANDAS)
    kom = st.selectbox("Komanda", komandas, key="xg_kom", format_func=lambda x: x if x == "Visas komandas" else komandas_etikete(x))
    if skats == "Spēlētāji":
        visi = metieni_visi_dati(SEZ_DALA)
        if visi is not None:                                                # (v1.1.182) tie paši metieni, kas spēlētāja kartītē; 5v5 / PP / PK – bez tukšajiem vārtiem
            savi, sast = visi.merge(pdf, on=["game_id", "komanda"]), XG_SASTAVI[sastavs][0]
            if sast:
                savi = savi[(savi["sastavs"] == sast) & ~savi["tuksi"]]
        x = savi if kom == "Visas komandas" else savi[savi["komanda"] == kom]
        if x.empty:
            st.info("No data for this view.")
            return
        g = x.groupby("metejs").agg(Komanda=("komanda", "last"), Metieni=("xg", "size"), Vartos=("uz_vartiem", "sum"), G=("varti", "sum"),
                                    ixG=("xg", "sum"), Bistami=("bistams", "sum"), GP=("game_id", "nunique"))
        sk_ = ielasit_papildu("speletaji", VERSIJA)
        vardi = sk_.drop_duplicates("playerId", keep="last").set_index("playerId")["vards"] if sk_ is not None and not sk_.empty else pd.Series(dtype=str)
        g["Spēlētājs"] = [_xg_vards("p", p, vardi) for p in g.index]
        g["G_ixG"] = g["G"] - g["ixG"]
        g["ixG_sp"] = g["ixG"] / g["GP"]
        g["kval"] = g["ixG"] / g["Metieni"]
        g = g.sort_values(["ixG", "G", "Metieni"], ascending=False).head(60).reset_index(drop=True)
        g.insert(0, "#", range(1, len(g) + 1))
        g["Komanda"] = g["Komanda"].map(da.logo_url)
        rtabula(g[["#", "Spēlētājs", "Komanda", "GP", "Metieni", "Vartos", "G", "ixG", "G_ixG", "ixG_sp", "kval", "Bistami"]], hide_index=True,
                column_config={"Komanda": st.column_config.ImageColumn("", width="small"), "GP": st.column_config.NumberColumn("Sp."),
                               "Vartos": st.column_config.NumberColumn("Vārtos"), "G": st.column_config.NumberColumn("Vārti"),
                               "ixG": st.column_config.NumberColumn("ixG", format="%.2f"), "G_ixG": st.column_config.NumberColumn("Vārti − ixG", format="%+.2f"),
                               "ixG_sp": st.column_config.NumberColumn("ixG/sp", format="%.2f"), "kval": st.column_config.NumberColumn("xG/metiens", format="%.3f"),
                               "Bistami": st.column_config.NumberColumn("Bīstami")},
                paskaidr={"Sp.": "Games in which the player took at least one shot (in the selected filter)",
                          "Metieni": "Unblocked shots (on goal, missed and goals)" + (", with overtime and empty net" if visi is not None else ", regulation"),
                          "Vārtos": "Shots on goal (including goals)",
                          "ixG": "Expected goals from the player's own shots – how many goals he “deserved” to score",
                          "Vārti − ixG": "+ finishes better than an average player from the same positions (sniper or luck), − worse",
                          "ixG/sp": "ixG per game", "xG/metiens": "Average shot quality – higher = shoots from more dangerous areas",
                          "Bīstami": f"Metieni ar xG ≥ {XG_BISTAMS:.2f}"})
        st.caption("Top 60 by ixG" + (" · every unblocked shot, with overtime and empty net (no shootout), same as on the player card" if visi is not None else "")
                   + ". Sort with the “Sort” button.")
        return

    # vārtsargi: GSAx
    x = pret[pret["vartsargs"].notna()]
    if kom != "Visas komandas":
        x = x[x["pretinieks"] == kom]
    if x.empty:
        st.info("No data for this view.")
        return
    g = x.groupby("vartsargs").agg(Komanda=("pretinieks", "last"), Metieni=("xg", "size"), SA=("uz_vartiem", "sum"), GA=("varti", "sum"),
                                   xGA=("xg", "sum"), Bistami=("bistams", "sum"), GP=("game_id", "nunique"))
    vg_ = ielasit_papildu("vartsargi", VERSIJA)
    vardi = vg_.drop_duplicates("playerId", keep="last").set_index("playerId")["vards"] if vg_ is not None and not vg_.empty else pd.Series(dtype=str)
    g["Vārtsargs"] = [_xg_vards("g", p, vardi) for p in g.index]
    g["GSAx"] = g["xGA"] - g["GA"]
    g["GSAx_sp"] = g["GSAx"] / g["GP"]
    g["sv"] = (1 - g["GA"] / g["SA"]).where(g["SA"] > 0) * 100
    g = g.sort_values(["GSAx", "GP"], ascending=[False, True]).reset_index(drop=True)
    g.insert(0, "#", range(1, len(g) + 1))
    g["Komanda"] = g["Komanda"].map(da.logo_url)
    rtabula(g[["#", "Vārtsargs", "Komanda", "GP", "SA", "GA", "xGA", "GSAx", "GSAx_sp", "sv", "Bistami"]], hide_index=True,
            column_config={"Komanda": st.column_config.ImageColumn("", width="small"), "GP": st.column_config.NumberColumn("Sp."),
                           "SA": st.column_config.NumberColumn("Metieni vārtos"), "GA": st.column_config.NumberColumn("Ielaisti"),
                           "xGA": st.column_config.NumberColumn("xG pret", format="%.2f"), "GSAx": st.column_config.NumberColumn("GSAx", format="%+.2f"),
                           "GSAx_sp": st.column_config.NumberColumn("GSAx/sp", format="%+.2f"), "sv": st.column_config.NumberColumn("Atvairīti %", format="%.1f"),
                           "Bistami": st.column_config.NumberColumn("Bīstami pret")},
            paskaidr={"xG pret": "Expected goals from all shots against this goalie",
                      "GSAx": "Goals saved above expected = xG against − goals allowed. + saved more than an average goalie on the same shots",
                      "GSAx/sp": "GSAx per game", "Atvairīti %": "Actual save % (shots on goal)",
                      "Bīstami pret": f"Metieni pret vārtsargu ar xG ≥ {XG_BISTAMS:.2f}"})
    st.caption("Order: GSAx (the goalie who saved the most above expectation on top).")
