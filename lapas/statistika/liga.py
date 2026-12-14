# NHL stats – lapas/liga.py: lapa Standings (līgas tabula).
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

# ============================================================================
# LAPA: LĪGAS PĀRSKATS
# ============================================================================
def _liga_pts_suna(v):
    """Punkti % līgas tabulā (kopš v1.1.60, kā maketā): ciāna josla un skaitlis aiz tās."""
    if v is None or pd.isna(v):
        return HtmlSuna('<span class="fb lpb">–</span>')
    return HtmlSuna(f'<span class="fb lpb"><span class="lpb-t"><i style="width:{max(0.0, min(100.0, float(v))):.0f}%"></i></span><b>{float(v):.0f}</b></span>')


def _liga_dif_suna(v):
    """Vārtu starpība ar zīmi: pozitīva – zaļa, negatīva – sarkana."""
    if v is None or pd.isna(v):
        return HtmlSuna('<span class="fb dif z">–</span>')
    v = int(round(float(v)))
    return HtmlSuna(f'<span class="fb dif {"p" if v > 0 else ("m" if v < 0 else "z")}">{v:+d}</span>' if v else '<span class="fb dif z">0</span>')


LIGA_PASK = {
    "Komanda": "Click a team to open its stats in a new tab",
    "PTS": "Points: 2 for a win (incl. OT and SO), 1 for an OT or SO loss",
    "PTS %": "Points % – points earned out of possible (2 points per game)",
    "GF/GP": "Goals for per game (regulation)",
    "GA/GP": "Goals against per game (regulation)",
    "Starp.": "Goal differential (regulation): goals for minus goals against",
    "PP %": "Power play: power-play goals / power-play opportunities",
    "PK %": "Penalty kill: kills / opponent power-play opportunities",
    "Pēdējās 5": "Last 5 games (oldest → newest): W – win, L – loss, O – OT or SO loss. Hover for date, opponent and score",
}


def lapa_parskats():
    """Līgas tabula (kopš v1.1.60 – kā maketā): galvā spēļu un laika posma izvēle, kartītē sezona un konference."""
    e = _html.escape
    MAK, LOG, KONF = ["Visas", "Mājās", "Izbraukumā"], ["Visa sezona", "Pēdējās 5", "Pēdējās 10"], ["Līga", "Austrumu", "Rietumu"]
    with st.container(key="galva_liga"):
        lapas_virsraksts("standings")
        with st.container(key="gdala_liga"):
            scope = izvele("", MAK, key="pk_sc", etiketes={"Visas": "All games", "Izbraukumā": "Viesos"})
            logs = izvele("", LOG, key="pk_lg", etiketes={"Visa sezona": "Sezona"})
    konf = _izv_vertiba("pk_konf", KONF, "Līga")
    res = da.kopsavilkums(DF, scope, LOGI[logs])
    if res is not None and not res.empty and konf != "Līga":
        res = res[[KOMANDU_DIVIZIJAS.get(k, ("", ""))[0] == konf for k in res.index]]
    sez = f"{SEZONA // 10000}/{str(SEZONA % 10000)[2:]}" if SEZONA else ""
    dalas = [T("{} teams", 0 if res is None else len(res))]
    if LOGI[logs]:
        dalas.append(T("last {} games", LOGI[logs]))
    if scope != "Visas":
        dalas.append(T("home games only") if scope == "Mājās" else T("tikai izbraukuma spēles"))
    dalas.append(T("sorted by points"))
    with st.container(key="karte_liga"):
        with st.container(key="kgalva_liga"):
            st.markdown(f'<div class="kg-v">{e(T("{} regulārā sezona", sez))}</div><div class="kg-a">{e(" · ".join(dalas))}</div>',
                        unsafe_allow_html=True)
            kf = st.container(key="kfiltri_liga")
            with kf:
                izvele("", KONF, key="pk_konf", etiketes={"Austrumu": "Eastern", "Rietumu": "Western"})
        if res is None or res.empty:
            st.info("No data for this view.")
            return
        t = res.sort_index().sort_values(["PTS", "GP", "W", "Starpiba", "G"], ascending=[False, True, False, False, False], kind="stable")
        forma = forma_bumbas(DF, 5)
        kom = list(t.index)
        n_ = lambda c: pd.to_numeric(t[c], errors="coerce").fillna(0).astype(int).values      # noqa: E731
        vis = pd.DataFrame({
            "#": range(1, len(t) + 1),
            "Komanda": [komandas_suna(k) for k in kom],
            "Sp.": n_("GP"), "W": n_("W"), "L": n_("L"), "OTL": n_("OTL"), "PTS": n_("PTS"),
            "PTS %": [_liga_pts_suna(v) for v in t["PTS_pct"]],
            "GF/GP": t["G_sp"].values, "GA/GP": t["Z_sp"].values,
            "Starp.": [_liga_dif_suna(v) for v in t["Starpiba"]],
            "PP %": t["PP_pct"].values, "PK %": t["PK_pct"].values,
            "Pēdējās 5": [forma.get(k, HtmlSuna('<span class="fb f5r"></span>')) for k in kom],
            "_pp": t["PTS_pct"].values, "_dif": t["Starpiba"].values,
        })
        vd = t[[c for c in ("GP", "W", "Starpiba", "PTS", "G", "PPG", "PPG_pret") if c in t.columns]].reset_index(drop=True)
        vien = {"PTS": [("GP", False), ("W", True), ("Starpiba", True)], "_pp": [("PTS", True), ("W", True)], "W": [("PTS", True)],
                "L": [("PTS", False)], "Sp.": [("PTS", True)], "GF/GP": [("Starpiba", True)], "GA/GP": [("Starpiba", False)],
                "_dif": [("G", True)], "PP %": [("PPG", True)], "PK %": [("PPG_pret", False)]}
        df_html(vis, config=cfg_ar_help(list(vis.columns), {"_pp": None, "_dif": None}, LIGA_PASK),
                formati={"GF/GP": "{:.2f}", "GA/GP": "{:.2f}", "PP %": "{:.1f}", "PK %": "{:.1f}"},
                kart_papildus={"_pp": "PTS %", "_dif": "Starp."}, kart_bez=("#",), pielip_kol=2,
                vienadiem=vien, vienadiem_dati=vd, kart_vieta=kf)
    st.caption("W = win (arī OT win un SO win), L = loss, OTL = OT loss vai SO loss. "
               "Visi statistikas rādītāji (vārti, vairākums, mazākums) ir pamatlaika, bez papildlaika un pēcspēles metieniem. "
               "Win, loss un punkti ir oficiālie rezultāti. Metieni un noraidījumi – lapās Statistika → xG un Noraidījumi.")


