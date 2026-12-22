# NHL stats – lapas/mazakums_otso.py: lapas Penalty kill un OT / SO.
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

# ============================================================================
# LAPAS: MAZĀKUMS UN OT / SO
# ============================================================================
def _apakskopa_pari(scope, n):
    """(game_id, komanda) pāri, kas ietilpst izvēlētajā atlasē (mājās/viesos, pēdējās N)."""
    sub_ = da.filtret(DF, scope, n)
    return set(zip(sub_["game_id"], sub_["komanda"])), sub_


def _varti_df():
    v = ielasit_papildu("varti", VERSIJA)
    return v if v is not None and not v.empty else None


def top_kartes_html(kartes, top=10):
    """
    Topu kartītes (kā Spēlētāju statistikā): līderis ar foto/logo, 2.–3. vieta un “Rādīt top 10”.
    kartes: [(nosaukums, [(vārds, vērtība_teksts, piezīme, foto_html)])] – foto_html līderim (var būt "").
    """
    e = _html.escape
    out = ""
    for nos, saraksts in kartes:
        if not saraksts:
            continue
        v0 = saraksts[0]
        def tip_(r):                                     # papildinformācija, uzvedot uz vērtības (piem., 12/13 izturēti)
            return f' class="ld-tip" data-tip="{e(r[4])}" title="{e(r[4])}" tabindex="0"' if len(r) > 4 and r[4] else ""
        rinda_ = lambda n, r: f'<div class="ld-c"><span>{n}. {e(r[0])}</span><b{tip_(r)}>{e(r[1])}</b></div>'   # noqa: E731
        citi = "".join(rinda_(i + 2, r) for i, r in enumerate(saraksts[1:3]))
        vel = "".join(rinda_(i + 4, r) for i, r in enumerate(saraksts[3:top]))
        izv = (f'<details class="ld-x"><summary><span class="ld-a">Rādīt top {top} ▾</span><span class="ld-z">Paslēpt ▴</span></summary>{vel}</details>'
               if vel else "")
        foto = v0[3] if len(v0) > 3 else ""
        out += (f'<div class="kpi ld-k"><div class="ld-top">{foto}<div class="kpi-l">{e(nos)}</div><div class="kpi-v">{e(v0[1])}</div>'
                f'<div class="ld-v">{e(v0[0])}<span>{e(T(str(v0[2] or "")).lstrip(" ·"))}</span></div></div>{citi}{izv}</div>')
    return f'<div class="kpi-grid">{out}</div>' if out else ""


def komandas_logo_foto(kods):
    """Komandas logo apaļajā līdera vietā (komandu topiem)."""
    return (f'<div class="ld-foto ld-logo" role="img" aria-label="{_html.escape(kods)}">'
            f'<img class="ld-logo-img" src="{_html.escape(da.logo_url(kods))}" alt=""></div>')


def spelētaju_situacijas_topi(stiprums, pari, perioda_tips="REG", top=10):
    """
    Spēlētāju topi no vārtu datiem (vārti, piespēles, punkti) noteiktā situācijā: "pp" vairākums, "sh" mazākums, None = jebkura.
    perioda_tips "REG" (pamatlaiks) vai "OT". Atgriež DataFrame: playerId, vards, komanda, G, A, P.
    """
    v = _varti_df()
    if v is None:
        return pd.DataFrame()
    m = (v["period_type"].astype(str).str.upper() == perioda_tips)
    if stiprums:
        m &= v["strength"].astype(str).str.lower() == stiprums
    m &= pd.Series([(gi, kk) in pari for gi, kk in zip(v["game_id"], v["komanda"])], index=v.index)
    x = v[m]
    if x.empty:
        return pd.DataFrame()
    ier = pd.concat([x[["scorer_id", "scorer", "komanda"]].set_axis(["pid", "vards", "komanda"], axis=1).assign(G=1, A=0),
                     x[["assist1_id", "assist1", "komanda"]].set_axis(["pid", "vards", "komanda"], axis=1).assign(G=0, A=1),
                     x[["assist2_id", "assist2", "komanda"]].set_axis(["pid", "vards", "komanda"], axis=1).assign(G=0, A=1)])
    ier = ier[ier["pid"].notna() & (ier["vards"].astype(str) != "")]
    if ier.empty:
        return pd.DataFrame()
    t = ier.groupby(["pid", "komanda"]).agg(vards=("vards", "last"), G=("G", "sum"), A=("A", "sum")).reset_index()
    t["P"] = t["G"] + t["A"]
    sk_ = ielasit_papildu("speletaji", VERSIJA)              # pilni vārdi no spēlētāju datiem
    if sk_ is not None and not sk_.empty:
        pilni = sk_.drop_duplicates("playerId", keep="last").set_index("playerId")["vards"]
        t["vards"] = [pilni.get(int(pid), v_) if pd.notna(pid) else v_ for pid, v_ in zip(t["pid"], t["vards"])]
    return t


def spel_kartes(t, kol, nos, piez_f=lambda r: "", top=10):
    """Viena topa kartīte no spēlētāju tabulas: [(vārds (komanda), vērtība, piezīme, foto)]."""
    if t is None or t.empty or kol not in t.columns:
        return (nos, [])
    t = t[t[kol] > 0].sort_values([kol, "P", "G"], ascending=False, kind="stable").head(top)
    rindas = []
    for n, r in enumerate(t.itertuples()):
        rindas.append((f"{r.vards} ({r.komanda})", f"{int(getattr(r, kol))}", piez_f(r), spel_foto_html(r.pid, r.komanda, r.vards) if n == 0 else ""))
    return (nos, rindas)


def kom_kartes(g, kol, nos, fmt, piez_f=lambda k: "", aug=True, top=10, filtrs=None, tip_f=None, seciba=()):
    """
    Viena topa kartīte no komandu tabulas (līderim logo). tip_f(k): paskaidrojums uz vērtības visām vietām (piem., procentiem).
    seciba: papildu kārtošanas atslēgas vienādām vērtībām [(kolonna, augstāks_labāk)], piem., win % vienādiem – vairāk uzvaru augstāk
    (4 no 4 pirms 1 no 1). Pēc tām – komandas nosaukums (stabili).
    """
    if g is None or g.empty or kol not in g.columns:
        return (nos, [])
    x = g if filtrs is None else g[filtrs(g)]
    x = x[x[kol].notna()]
    atsl = [(kol, aug)] + [(k_, a_) for k_, a_ in seciba if k_ in x.columns]
    x = x.sort_index().sort_values([k_ for k_, _ in atsl], ascending=[not a_ for _, a_ in atsl], kind="stable").head(top)
    return (nos, [(da.pilns_nosaukums(k), fmt(v), piez_f(k), komandas_logo_foto(k) if n == 0 else "", tip_f(k) if tip_f else "")
                  for n, (k, v) in enumerate(x[kol].items())])


def otso_kopsavilkums(scope="Visas", n=None):
    """Papildlaika (OT) un pēcspēles metienu (SO) statistika katrai komandai izvēlētajā atlasē."""
    pari, sub_ = _apakskopa_pari(scope, n)
    if sub_.empty:
        return pd.DataFrame()
    r = RAW.set_index("game_id")
    def no_raw(row, kol):
        if row.game_id not in r.index:
            return np.nan
        g = r.loc[row.game_id]
        if isinstance(g, pd.DataFrame):
            g = g.iloc[0]
        puse, pret = ("home", "away") if row.majas == 1 else ("away", "home")
        return g.get(f"{puse}_{kol}"), g.get(f"{pret}_{kol}")
    x = sub_.copy()
    vals = [no_raw(row, "ot") for row in x.itertuples()]
    x["g_ot"] = [v[0] if isinstance(v, tuple) else np.nan for v in vals]
    x["z_ot"] = [v[1] if isinstance(v, tuple) else np.nan for v in vals]
    vals = [no_raw(row, "sog_ot") for row in x.itertuples()]
    x["s_ot"] = [v[0] if isinstance(v, tuple) else np.nan for v in vals]
    x["sa_ot"] = [v[1] if isinstance(v, tuple) else np.nan for v in vals]
    b = x["beigas"].astype(str).str.upper()
    x = x.assign(otg=b.isin(["OT", "SO"]).astype(int), ot_w=((x["rez"] == "W") & (b == "OT")).astype(int),
                 ot_l=((x["rez"] != "W") & (b == "OT")).astype(int), so_w=((x["rez"] == "W") & (b == "SO")).astype(int),
                 so_l=((x["rez"] != "W") & (b == "SO")).astype(int))
    ot = x[b.isin(["OT", "SO"])]
    g = x.groupby("komanda").agg(GP=("game_id", "count"), OTG=("otg", "sum"), OT_W=("ot_w", "sum"), OT_L=("ot_l", "sum"),
                                 SO_W=("so_w", "sum"), SO_L=("so_l", "sum"))
    g2 = ot.groupby("komanda").agg(G_OT=("g_ot", "sum"), Z_OT=("z_ot", "sum"), S_OT=("s_ot", "sum"), SA_OT=("sa_ot", "sum"))
    g = g.join(g2, how="left").fillna({"G_OT": 0, "Z_OT": 0, "S_OT": 0, "SA_OT": 0})
    g["W_kopa"] = g["OT_W"] + g["SO_W"]
    g["L_kopa"] = g["OT_L"] + g["SO_L"]
    g["OT_pct"] = g["OTG"] / g["GP"] * 100
    g["W_pct"] = (g["W_kopa"] / g["OTG"] * 100).where(g["OTG"] > 0)
    g["OT_bil"] = g["OT_W"].astype(int).astype(str) + "-" + g["OT_L"].astype(int).astype(str)
    g["SO_bil"] = g["SO_W"].astype(int).astype(str) + "-" + g["SO_L"].astype(int).astype(str)
    g["Kopa_bil"] = g["W_kopa"].astype(int).astype(str) + "-" + g["L_kopa"].astype(int).astype(str)
    return g


def lapa_otso():
    lapas_virsraksts("ot-so")
    augsa = st.container()                                 # topi (aizpildās pēc filtru nolasīšanas, bet tiek rādīti virs tiem)
    with st.container(key="frinda_otso"):
        scope = sledzis("Spēles", ["Mājās", "Izbraukumā"], "Visas", key="otso_s")
        logs = sledzis("Period", ["Pēdējās 5", "Pēdējās 10"], "Visa sezona", key="otso_n")
    n = LOGI[logs]
    g = otso_kopsavilkums(scope, n)
    if g.empty:
        st.info("No data for this view.")
        return
    # topi (komandas ar logo, spēlētāji ar foto)
    kartes = [kom_kartes(g, "W_kopa", "OT win + SO win", lambda v: f"{int(v)}", lambda k: f" · bilance {g.loc[k, 'Kopa_bil']}",
                         seciba=[("L_kopa", False), ("OT_W", True)]),
              kom_kartes(g, "OTG", "Most often to overtime", lambda v: f"{int(v)}", lambda k: f" · {g.loc[k, 'OT_pct']:.0f}% spēļu",
                         seciba=[("OT_pct", True)]),
              kom_kartes(g, "W_pct", "Win % OT/SO", lambda v: f"{v:.0f}%", lambda k: f" · {int(g.loc[k, 'OTG'])} sp.", filtrs=lambda x: x["OTG"] > 0,
                         seciba=[("W_kopa", True), ("OT_W", True)],
                         tip_f=lambda k: f"{int(g.loc[k, 'W_kopa'])} win no {int(g.loc[k, 'OTG'])} spēlēm līdz papildlaikam")]
    pari, _ = _apakskopa_pari(scope, n)
    to = spelētaju_situacijas_topi(None, pari, "OT")
    kartes += [spel_kartes(to, "G", "Overtime goals"), spel_kartes(to, "P", "Overtime points")]
    with augsa:
        st.markdown('<p class="ld-h">Topi</p>' + top_kartes_html(kartes), unsafe_allow_html=True)
    tabula(g, {"GP": "Sp.", "OTG": "Līdz papildl.", "OT_pct": "Papildl. %", "OT_bil": "OT W-L", "SO_bil": "SO W-L", "Kopa_bil": "Kopā W-L",
               "W_pct": "Win %", "G_OT": "Gūti OT", "Z_OT": "Ielaisti OT", "S_OT": "Metieni OT", "SA_OT": "Pret. metieni OT"},
           sort_col=["W_kopa", "L_kopa", "OT_W"], ascending=[False, True, False],
           vienadiem={"OT_bil": [("OT_W", True), ("OT_L", False)], "SO_bil": [("SO_W", True), ("SO_L", False)],
                      "Kopa_bil": [("W_kopa", True), ("L_kopa", False)], "W_pct": [("W_kopa", True), ("L_kopa", False)],
                      "OTG": [("W_kopa", True)], "OT_pct": [("OTG", True)], "GP": [("W_kopa", True)],
                      "G_OT": [("Z_OT", False)], "Z_OT": [("G_OT", False)], "S_OT": [("G_OT", True)], "SA_OT": [("Z_OT", True)]},
           config={"Papildl. %": st.column_config.NumberColumn(format="%.0f"), "Win %": st.column_config.NumberColumn(format="%.0f")},
           paskaidr={"Līdz papildl.": "Games tied after regulation (overtime and/or shootout)",
                     "Papildl. %": "Share of games (%) that went to overtime", "OT W-L": "OT win – OT loss (games decided in overtime)",
                     "SO W-L": "SO win – SO loss (shootouts)", "Kopā W-L": "(OT win + SO win) – (OT loss + SO loss)",
                     "Win %": "Share of OT wins and SO wins in games that went to overtime", "Gūti OT": "Goals scored in overtime",
                     "Ielaisti OT": "Goals allowed in overtime", "Metieni OT": "Shots on goal in overtime", "Pret. metieni OT": "Opponent shots in overtime"})
