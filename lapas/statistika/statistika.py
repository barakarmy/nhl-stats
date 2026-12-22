# NHL stats – lapas/statistika.py: lapas Periods, Form & goals, Over / Under, Power play, Penalties.
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

# ============================================================================
# LAPAS: PERIODI
# ============================================================================


def forma_bumbas(df, n=5):
    """
    Pēdējo n spēļu forma (vecākā → jaunākā; kopš v1.1.60 – burti kā maketā): W zaļš = win (arī OT / SO), L sarkans = loss,
    O dzeltens = OT loss / SO loss. Uzvedot (vai pieskaroties) burtam: datums, pretinieks, rezultāts un iznākums.
    """
    e = _html.escape
    sak = dict(zip(RAW["game_id"], RAW["sakums_lv"])) if "sakums_lv" in RAW.columns else {}
    out = {}
    for kom, g in df.sort_values(["datums", "game_id"]).groupby("komanda"):
        bumbas = ""
        for r in g.tail(n).itertuples():
            ot = str(r.beigas).upper() in ("OT", "SO")
            kl = "w" if r.rez == "W" else ("o" if r.rez == "OTL" or ot else "l")
            bg = da.beigu_etikete(r.beigas)
            s_ = sak.get(r.game_id)
            dat = f"{s_:%d.%m}" if s_ is not None and pd.notna(s_) else f"{pd.Timestamp(r.datums):%d.%m}"
            iz = REZ_NOZIME.get(rez_kods(r.rez, r.beigas), "")
            tip = f"{dat} · {'vs' if r.majas == 1 else '@'} {da.pilns_nosaukums(r.pretinieks)} {int(r.g_tot)}:{int(r.z_tot)}{(' ' + bg) if bg else ''} · {iz}"
            bumbas += f'<b class="f5 {kl}" data-tip="{e(tip)}" tabindex="0">{kl.upper()}</b>'
        out[kom] = HtmlSuna(f'<span class="fb f5r">{bumbas}</span>')
    return pd.Series(out)


def burbula_html(virsraksts, ieraksti):
    """Burbuļa saturs: virsraksts + rindas. ieraksti: [{'teksts', 'saite' (rezultāts), 'url', 'piez'}]."""
    e = _html.escape
    rindas = ""
    for it in ieraksti:
        if it.get("url"):
            saite = f' – <a href="{e(it["url"])}" target="_blank" rel="noopener noreferrer">{e(it["saite"])}</a>'
        else:
            saite = f' – {e(it["saite"])}' if it.get("saite") else ""
        piez = f' <span class="bpiez">{e(it["piez"])}</span>' if it.get("piez") else ""
        rindas += f'<span class="bl">{e(it["teksts"])}{saite}{piez}</span>'
    return f'<span class="bt">{e(virsraksts)}</span>{rindas}'


def spelu_burbuli(scope, n, rez_fn, virsraksts, komandas):
    """
    Katrai komandai burbulis ar pēdējām n spēlēm (jaunākā pirmā): 'vs Pretinieks – (komandas vārti:pretinieka vārti)', rezultāts ir
    pasvītrota saite uz spēles protokolu jaunā cilnē. rez_fn(rinda) atgriež (komandas, pretinieka) skaitļus.
    """
    sub_ = da.filtret(DF, scope, n).sort_values(["komanda", "datums", "game_id"], ascending=[True, False, False])
    out = {}
    for kods, g in sub_.groupby("komanda"):
        if kods not in komandas:
            continue
        ier = []
        for r in g.itertuples():
            x, y = rez_fn(r)
            ier.append({"teksts": f"vs {da.pilns_nosaukums(r.pretinieks)}", "saite": f"({fmt(x, '{:.0f}')}:{fmt(y, '{:.0f}')})",
                        "url": speles_saite(r.game_id)})
        out[kods] = burbula_html(virsraksts, ier)
    return out


def vietas_teksts(scope):
    return {"Mājās": " · mājās", "Izbraukumā": " · viesos"}.get(scope, "")


def lapa_periodi():
    lapas_virsraksts("periods")
    augsa = st.container()
    with st.container(key="frinda_per"):
        p = int(izvele("Hockey period", ["1. periods", "2. periods", "3. periods"], key="per_p")[0])
        scope = sledzis("Spēles", ["Mājās", "Izbraukumā"], "Visas", key="per_scope")
        logs = sledzis("Period", ["Pēdējās 5", "Pēdējās 10"], "Visa sezona", key="per_logs")
    kolonna = ["Starpiba", "G"]                            # noklusējuma secība (vienādai starpībai – vairāk gūto); citu – tabulas izvēlnē "Kārtot"
    kartes_p = []
    for pp in (1, 2, 3):                                   # labākās komandas katrā periodā pēc vidēji gūtajiem vārtiem
        tp_ = da.periodu_tabula(DF, pp, scope, LOGI[logs])
        kartes_p.append(kom_kartes(tp_, "G_sp", f"{pp}. periods – vidēji gūti", lambda v: _sk(v, 2), seciba=[("Starpiba", True)]))
    kp_ = da.kopsavilkums(DF, scope, LOGI[logs])
    kartes_p.append(kom_kartes(kp_, "G_sp", "Regulation total – average scored", lambda v: _sk(v, 2), seciba=[("Starpiba", True)]))
    with augsa:
        st.markdown('<p class="ld-h">Topi</p>' + top_kartes_html(kartes_p), unsafe_allow_html=True)
    res = da.periodu_tabula(DF, p, scope, LOGI[logs])
    pask = {
        "Gūti": f"{p}. periodā gūtie vārti (kopā izvēlētajās spēlēs)",
        "Ielaisti": f"{p}. periodā ielaistie vārti (kopā izvēlētajās spēlēs)",
        "Starpība": f"Gūto un ielaisto vārtu starpība {p}. periodā (kopā izvēlētajās spēlēs)",
        "Gūti/v.": f"Vidēji gūtie vārti {p}. periodā vienā spēlē",
        "Ielaisti/v.": f"Vidēji ielaistie vārti {p}. periodā vienā spēlē",
        "Metieni/v.": f"Vidēji metieni vārtos {p}. periodā vienā spēlē",
        "Metieni pret/v.": f"Pretinieka vidējie metieni vārtos pret šo komandu {p}. periodā vienā spēlē",
    }
    n_ = LOGI[logs]
    burbuli = None
    if n_ in (5, 10) and not res.empty:        # "Visa sezona": spēļu saraksta burbuļus nerāda
        burbuli = spelu_burbuli(scope, n_, lambda r: (getattr(r, f"g_p{p}"), getattr(r, f"z_p{p}")),
                                f"{p}. periods · pēdējās {n_} spēles{vietas_teksts(scope)} (komanda:pretinieks)", set(res.index))
    tabula(res, {"G": "Gūti", "Z": "Ielaisti", "Starpiba": "Starpība",
                 "G_sp": "Gūti/v.", "Z_sp": "Ielaisti/v.", "SOG_sp": "Metieni/v.", "SA_sp": "Metieni pret/v."},
           sort_col=kolonna, paskaidr=pask, burbuli=burbuli,
           vienadiem={"Starpiba": [("G", True)], "G": [("Starpiba", True)], "Z": [("Starpiba", False)], "G_sp": [("Starpiba", True)],
                      "Z_sp": [("Starpiba", False)], "SOG_sp": [("G_sp", True)], "SA_sp": [("Z_sp", True)]},
           formati={"G_sp": "{:.2f}", "Z_sp": "{:.2f}", "SOG_sp": "{:.1f}", "SA_sp": "{:.1f}"},
           config={"Gūti/v.": st.column_config.NumberColumn(format="%.2f"),
                   "Ielaisti/v.": st.column_config.NumberColumn(format="%.2f"),
                   "Metieni/v.": st.column_config.NumberColumn(format="%.1f"),
                   "Metieni pret/v.": st.column_config.NumberColumn(format="%.1f")})


# ============================================================================
# LAPA: FORMA UN VĀRTI
# ============================================================================
def lapa_forma():
    lapas_virsraksts("form")
    with st.container(key="frinda_fm"):
        n = int(izvele("Pēdējās spēles", ["5", "10"], key="fm_n"))

    res = da.kopsavilkums(DF, "Visas", n)
    res["Forma"] = forma_bumbas(DF, n)
    kol, asc = ["PTS", "W", "Starpiba", "G"], False       # noklusējums: punkti (vienādiem – uzvaras, starpība, gūtie); citu – izvēlnē "Kārtot"
    burbuli = spelu_burbuli("Visas", n, lambda r: (r.g_reg, r.z_reg), f"Pēdējās {n} spēles · pamatlaika vārti (komanda:pretinieks)", set(res.index))
    tabula(res, {"W": "W", "L": "L", "OTL": "OTL", "PTS": "Punkti",
                 "G": "Gūti vārti", "Z": "Ielaisti vārti", "Starpiba": "Starpība", "Forma": "Forma"},
           sort_col=kol, ascending=asc, burbuli=burbuli,
           vienadiem={"PTS": [("W", True), ("Starpiba", True), ("G", True)], "W": [("PTS", True), ("Starpiba", True)],
                      "L": [("PTS", False)], "OTL": [("PTS", False)], "G": [("Starpiba", True)], "Z": [("Starpiba", False)],
                      "Starpiba": [("G", True)]})


# ============================================================================
# LAPA: OVER / UNDER
# ============================================================================
def lapa_over_under():
    lapas_virsraksts("over-under")
    with st.container(key="frinda_ou"):
        linija = float(izvele("Line", ["5.5", "6.5", "7.5"], default="6.5", key="ou_l"))
        scope = sledzis("Spēles", ["Mājās", "Izbraukumā"], "Visas", key="ou_s")
        logs = sledzis("Period", ["Pēdējās 5", "Pēdējās 10"], "Visa sezona", default="Pēdējās 10", key="ou_n")
    res = da.over_under(DF, linija, scope, LOGI[logs])
    kol = ["Over_pct", "Over", "Vid_kopa"]                 # noklusējums: Over % (vienādiem – vairāk vidēji vārtu spēlē augstāk); citu – izvēlnē "Kārtot"
    n_ = LOGI[logs]
    burbuli = None
    if n_ in (5, 10) and not res.empty:
        burbuli = spelu_burbuli(scope, n_, lambda r: (r.g_reg, r.z_reg),
                                f"Pēdējās {n_} spēles{vietas_teksts(scope)} · pamatlaika vārti (komanda:pretinieks)", set(res.index))
    tabula(res, {"Over": f"Over {linija}", "Over_pct": "Over %",
                 "Under": f"Under {linija}", "Under_pct": "Under %", "Vid_kopa": "Vid. vārti spēlē"},
           sort_col=kol, burbuli=burbuli, formati={"Vid_kopa": "{:.2f}"}, prog={"Over_pct": (0, 100), "Under_pct": (0, 100)},
           vienadiem={"Over": [("Over_pct", True), ("Vid_kopa", True)], "Over_pct": [("Over", True), ("Vid_kopa", True)],
                      "Under": [("Under_pct", True), ("Vid_kopa", False)], "Under_pct": [("Under", True), ("Vid_kopa", False)],
                      "Vid_kopa": [("Over_pct", True)]},
           config={"Over %": st.column_config.ProgressColumn("Over %", min_value=0, max_value=100, format="%.0f"),
                   "Under %": st.column_config.ProgressColumn("Under %", min_value=0, max_value=100, format="%.0f"),
                   "Vid. vārti spēlē": st.column_config.NumberColumn(format="%.2f")})


# ============================================================================
# LAPA: POWERPLAY
# ============================================================================
def lapa_powerplay():
    lapas_virsraksts("powerplay")
    augsa = st.container()
    with st.container(key="frinda_pp"):
        scope = sledzis("Spēles", ["Mājās", "Izbraukumā"], "Visas", key="pp_s")
        logs = sledzis("Period", ["Pēdējās 5", "Pēdējās 10"], "Visa sezona", key="pp_n")
    kol = ["PP_pct", "PPG"]                                # noklusējums: PP % (vienādiem – vairāk vārtu); citu secību – izvēlnē "Kārtot"
    n_ = LOGI[logs]
    res = da.kopsavilkums(DF, scope, n_)
    if res.empty:
        st.info("No data for this view.")
        return
    pari, _ = _apakskopa_pari(scope, n_)
    tp = spelētaju_situacijas_topi("pp", pari)
    kartes = [spel_kartes(tp, "P", "Power-play points", lambda r: f" · {int(r.G)} G + {int(r.A)} A"),
              spel_kartes(tp, "G", "Power-play goals"), spel_kartes(tp, "A", "Power-play assists"),
              kom_kartes(res, "PP_pct", "PP % (teams)", lambda v: f"{v:.1f}%", lambda k: f" · {int(res.loc[k, 'PPG'])}/{int(res.loc[k, 'PP_opp'])}",
                         filtrs=lambda x: x["PP_opp"] > 0, seciba=[("PPG", True)],
                         tip_f=lambda k: f"{int(res.loc[k, 'PPG'])} vārti no {int(res.loc[k, 'PP_opp'])} vairākumiem"),
              kom_kartes(res, "PPG", "PP goals (teams)", lambda v: f"{int(v)}", seciba=[("PP_pct", True)])]
    with augsa:
        st.markdown('<p class="ld-h">Topi</p>' + top_kartes_html(kartes), unsafe_allow_html=True)
    burbuli = None
    if n_ in (5, 10):
        burbuli = spelu_burbuli(scope, n_, lambda r: (r.ppg, r.ppg_allowed),
                                f"Pēdējās {n_} spēles{vietas_teksts(scope)} · vairākuma vārti (par:pret)", set(res.index))
    tabula(res, {"PPG": "PP vārti", "PP_opp": "PP iespējas", "PP_pct": "PP %",
                 "PP_sog": "PP metieni", "PPG_pret": "Ielaisti PP"},
           sort_col=kol, burbuli=burbuli, formati={"PP_pct": "{:.1f}"},
           vienadiem={"PP_pct": [("PPG", True)], "PPG": [("PP_pct", True)], "PP_opp": [("PPG", True)], "PP_sog": [("PPG", True)],
                      "PPG_pret": [("PPG", False)]},
           config={"PP %": st.column_config.NumberColumn(format="%.1f")})


# ============================================================================
# LAPA: NORAIDĪJUMI
# ============================================================================
def noraidijumu_topi_html(scope, n):
    """Noraidījumu topi: komandas (vidēji spēlē un pa periodiem) un spēlētāji (vidēji spēlē, kopā, sodu minūtes)."""
    t = da.noraidijumu_tabula(DF, scope, n, "skaits", True)
    kartes = []
    if t is not None and not t.empty:
        f2 = lambda v: _sk(v, 2)                                                                  # noqa: E731
        kartes += [kom_kartes(t, "s_kopa", "Penalties per game (teams)", f2),
                   kom_kartes(t, "s_1", "1st period (teams, average)", f2),
                   kom_kartes(t, "s_2", "2nd period (teams, average)", f2),
                   kom_kartes(t, "s_3", "3rd period (teams, average)", f2)]
    sk_ = ielasit_papildu("speletaji", VERSIJA)
    if sk_ is not None and not sk_.empty:
        pari, _ = _apakskopa_pari(scope, n)
        x = sk_[pd.Series([(gi, kk) in pari for gi, kk in zip(sk_["game_id"], sk_["team"])], index=sk_.index)]
        if not x.empty:
            agg = {"vards": ("vards", "last"), "GP": ("game_id", "nunique"), "PIM": ("pim", "sum")}
            if "noraid" in x.columns and x["noraid"].notna().any():
                agg["N"] = ("noraid", "sum")
            g = x.groupby(["playerId", "team"]).agg(**agg).reset_index()
            def spl(kol, nos, fmt, filtrs=None, tip=None):
                y = g if filtrs is None else g[filtrs(g)]
                y = y[y[kol] > 0].sort_values([kol, "GP"], ascending=[False, True]).head(10)
                return (nos, [(f"{r.vards} ({r.team})", fmt(getattr(r, kol)), f" · {int(r.GP)} sp.", spel_foto_html(r.playerId, r.team, r.vards) if i_ == 0 else "",
                               tip(r) if tip else "") for i_, r in enumerate(y.itertuples())])
            if "N" in g.columns:
                g["N_sp"] = g["N"] / g["GP"]
                mg_ = int(g["GP"].max())
                min_gp = max(3 if mg_ >= 5 else 1, int(np.ceil(mg_ / 4)))        # (v1.1.162) vismaz ceturtdaļa spēļu – citādi topā nonāk 4 spēļu spēlētāji
                kartes += [spl("N_sp", "Penalties per game (player)", lambda v: _sk(v, 2), filtrs=lambda y: y["GP"] >= min_gp,
                               tip=lambda r: f"{int(r.N)} noraidījumi {int(r.GP)} spēlēs"),
                           spl("N", "Most penalties (player)", lambda v: f"{int(v)}")]
            kartes.append(spl("PIM", "Most penalty minutes (player)", lambda v: f"{int(v)}"))
    return top_kartes_html(kartes)


def lapa_noraidijumi():
    lapas_virsraksts("penalties")
    augsa = st.container()
    with st.container(key="frinda_nr"):
        scope = sledzis("Spēles", ["Mājās", "Izbraukumā"], "Visas", key="nr_s")
        logs = sledzis("Period", ["Pēdējās 5", "Pēdējās 10"], "Visa sezona", key="nr_n")
        perioda = sledzis("Hockey period", ["1. periods", "2. periods", "3. periods"], "Visi periodi", key="nr_p")
        metrika = izvele("Stat", ["Noraidījumu skaits", "Sodu minūtes"], key="nr_m")
        vertiba = sledzis("Value", ["Vidēji spēlē"], "Kopā", default="Vidēji spēlē", key="nr_v")
        veids = izvele("Type", ["Saņemtie", "Izcīnītie"], key="nr_k")

    mkods = "skaits" if metrika == "Noraidījumu skaits" else "minutes"
    videji = vertiba == "Vidēji spēlē"
    vkods = "s" if veids == "Saņemtie" else "i"
    fm = "%.2f" if videji else "%.0f"
    res = da.noraidijumu_tabula(DF, scope, LOGI[logs], mkods, videji)

    mtxt = "noraidījumu skaits" if mkods == "skaits" else "sodu minūtes"
    vtxt = "average per game" if videji else "total in the selected games"
    ptxt = {"kopa": "in regulation (periods 1–3 combined, excluding overtime)", 1: "in the 1st period", 2: "in the 2nd period", 3: "in the 3rd period"}
    pkarte = {"Kopā": "kopa", "1. periods": 1, "2. periods": 2, "3. periods": 3}

    def apraksts(k, p):
        v = "taken by the team (own penalties)" if k == "s" else "drawn by the team (opponent penalties against this team)"
        return f"{T(mtxt[0].upper() + mtxt[1:])} {T(ptxt[p])}: {T(v)}, {T(vtxt)}"

    if perioda == "Visi periodi":
        kolonnas, pask = {}, {}
        for nos, p in [("1. periods", 1), ("2. periods", 2), ("3. periods", 3), ("Kopā", "kopa")]:      # Kopā – pēdējā kolonna
            kolonnas[f"{vkods}_{p}"] = nos
            pask[nos] = apraksts(vkods, p)
        tabula(res, kolonnas, sort_col=f"{vkods}_kopa", paskaidr=pask,
               vienadiem={f"{vkods}_{p}": [(f"{vkods}_kopa", True)] for p in (1, 2, 3)},
               config={nos: st.column_config.NumberColumn(format=fm) for nos in pkarte})
    else:
        p = pkarte[perioda]
        kolonnas = {f"s_{p}": "Saņemtie", f"i_{p}": "Izcīnītie", f"r_{p}": "Izcīnīti − saņemti"}
        pask = {"Saņemtie": apraksts("s", p), "Izcīnītie": apraksts("i", p),
                "Izcīnīti − saņemti": f"Izcīnīto un saņemto starpība ({ptxt[p]}, {mtxt}, {vtxt}); "
                                      "pozitīvs skaitlis = komanda izcīna vairāk, nekā saņem"}
        tabula(res, kolonnas, sort_col=[f"{vkods}_{p}", f"r_{p}"], ascending=[False, vkods == "s"], paskaidr=pask,
               vienadiem={f"s_{p}": [(f"i_{p}", False)], f"i_{p}": [(f"s_{p}", False)], f"r_{p}": [(f"i_{p}", True)]},
               config={"Saņemtie": st.column_config.NumberColumn(format=fm),
                       "Izcīnītie": st.column_config.NumberColumn(format=fm),
                       "Izcīnīti − saņemti": st.column_config.NumberColumn(format=fm.replace("%", "%+"))})
    with augsa:
        st.markdown('<p class="ld-h">Topi</p>' + noraidijumu_topi_html(scope, LOGI[logs]), unsafe_allow_html=True)
