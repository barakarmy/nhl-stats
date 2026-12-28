# NHL stats – lapas/statistika/komanda.py: lapa Team stats (A izkārtojums).
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

# ============================================================================
# LAPA: KOMANDAS STATISTIKA
# ============================================================================
def _izvelet_komandu(atslega, kods):
    st.session_state[atslega] = kods


def kom_blur_css(kodi, izv):
    """
    CSS, kas katram neizvēlētajam logo uzliek blur: jo tuvāk izvēlētajam logo (attālums režģī), jo spēcīgāks blur (3.5 px pie blakus esošā,
    pakāpeniski līdz 0.8 px tālu no tā). Atsevišķi aprēķināts 8 kolonnu (dators) un 4 kolonnu (telefons) izkārtojumam.
    """
    i0 = kodi.index(izv)

    def px(i, kol):
        dr, dc = i // kol - i0 // kol, i % kol - i0 % kol
        d = (dr * dr + dc * dc) ** 0.5
        return 0.8 + 2.7 * max(0.0, 1 - (d - 1) / 6)

    def noteikumi(kol):
        return " ".join(f'[class*="st-key-kt_{k}"] .kt-logo {{ filter: blur({px(i, kol):.2f}px); }}' for i, k in enumerate(kodi) if k != izv)
    return f"<style>{noteikumi(8)} @media (max-width: 640px) {{ {noteikumi(4)} }}</style>"


def mobila_ierice():
    """True, ja lietotne atvērta telefonā/planšetē (pēc User-Agent). Tur nav peles, tāpēc 'help' burbuļi pēc pieskāriena paliek redzami un nosedz citus elementus."""
    try:
        ua = st.context.headers.get("User-Agent", "") or ""
    except Exception:
        return False
    return bool(re.search(r"Mobi|Android|iPhone|iPad|iPod", str(ua)))


def komandu_registis(atslega="kom_izv"):
    """Visu NHL komandu logo režģis (8x4): klikšķis uz logo izvēlas komandu. Atgriež izvēlētās komandas kodu."""
    kodi = sorted(da.KOMANDAS, key=lambda k: da.KOMANDAS[k])
    izv = st.session_state.setdefault(atslega, kodi[0])
    mob = mobila_ierice()
    with st.container(key="komreg_stils"):
        st.markdown(kom_blur_css(kodi, izv), unsafe_allow_html=True)
    with st.container(key="kom_registis"):
        for kods in kodi:
            with st.container(key=f"kt_{kods}" + ("_akt" if kods == izv else "")):
                st.markdown(f'<img class="kt-logo" src="{_html.escape(da.logo_url(kods))}" alt="{kods}">', unsafe_allow_html=True)
                st.button(kods, key=f"ktb_{kods}", help=None if mob else da.pilns_nosaukums(kods), on_click=_izvelet_komandu, args=(atslega, kods))
    return st.session_state[atslega]


def tabs_ar_adresi(skati, atsl, param="tab", aizstat=None):
    """st.tabs, kura izvēlētā cilne ir adresē (?tab=player-stats); atverot adresi ar ?tab=… – atveras tā cilne.
    skati: [(slug, latviskais nosaukums)]. Vecākā Streamlit (bez key / on_change) – parastās cilnes."""
    slugi = [s_ for s_, _ in skati]
    lv = [l_ for _, l_ in skati]
    en = [T(l_) for l_ in lv]
    q_ = st.query_params.get(param)
    q_ = (aizstat or {}).get(q_, q_)                                     # vecās adreses (piem. stats → overview)
    if q_ in slugi and st.session_state.get(f"_{atsl}_qp") != q_:        # adrese mainīta (saite, atpakaļ poga) → tā cilne
        st.session_state[f"_{atsl}_qp"] = q_
        st.session_state[atsl] = en[slugi.index(q_)]
    try:
        cilnes = st.tabs(lv, key=atsl, on_change="rerun")
    except TypeError:
        return st.tabs(lv)
    v_ = st.session_state.get(atsl)
    slug = next((s_ for s_, l_, e_ in zip(slugi, lv, en) if v_ in (l_, e_)), slugi[0])
    st.session_state[f"_{atsl}_qp"] = slug
    if st.query_params.get(param) != slug:
        st.query_params[param] = slug
    return cilnes


KOM_SKATI = [("overview", "Overview"), ("roster", "Roster & TOI"), ("goalies", "Goalies"), ("special-teams", "Special teams"),
             ("luck", "Luck (xG)"), ("games", "Games"), ("advanced", "Advanced"), ("about", "About")]          # kopš v1.1.70
KOM_SKATI_VECIE = {"stats": "overview", "player-stats": "roster", "past-games": "games", "upcoming": "games"}


def spel_foto_html(player_id, komanda, vards=""):
    """Spēlētāja oficiālais NHL foto (assets.nhle.com), pietuvināts sejai. Ja foto nav, paliek tukšs gaišs aplis."""
    try:
        pid = int(player_id)
    except (TypeError, ValueError):
        return ""
    sod = da.sodien_lv()
    sez = sod.year if sod.month >= 9 else sod.year - 1
    url = f"https://assets.nhle.com/mugs/nhl/{sez}{sez + 1}/{komanda}/{pid}.png"
    return (f'<div class="ld-foto" role="img" aria-label="{_html.escape(vards)}" '
            f'style="background-image:url(\'{url}\')"></div>')


KOMANDU_DIVIZIJAS = {**{k: ("Austrumu", "Atlantijas") for k in ("BOS", "BUF", "DET", "FLA", "MTL", "OTT", "TBL", "TOR")},
                     **{k: ("Austrumu", "Metropolitēna") for k in ("CAR", "CBJ", "NJD", "NYI", "NYR", "PHI", "PIT", "WSH")},
                     **{k: ("Rietumu", "Centrālā") for k in ("CHI", "COL", "DAL", "MIN", "NSH", "STL", "UTA", "WPG")},
                     **{k: ("Rietumu", "Klusā okeāna") for k in ("ANA", "CGY", "EDM", "LAK", "SJS", "SEA", "VAN", "VGK")}}
KOMANDAS_DZ_GRUPAS = [   # padziļinātā statistika pa tēmām: (nosaukums, kolonna, zīmes aiz komata, vai labāk augsts (None = bez vietas))
    ("Rezultāti", [("Spēles", "GP", 0, None), ("Win", "W", 0, True), ("Loss", "L", 0, False), ("OT loss / SO loss", "OTL", 0, None),
                   ("Punkti", "PTS", 0, True), ("Punkti %", "PTS_pct", 1, True)]),
    ("Vārti", [("Goals scored", "G", 0, True), ("Goals allowed", "Z", 0, False), ("Goal difference", "Starpiba", 0, True),
               ("Goals per game", "G_sp", 2, True), ("Allowed per game", "Z_sp", 2, False), ("Over 6.5 %", "Over65", 0, None), ("Over 5.5 %", "Over55", 0, None)]),
    ("Goals by period (average per game)", [("Scored in 1st period", "G_p1", 2, True), ("Scored in 2nd period", "G_p2", 2, True), ("Scored in 3rd period", "G_p3", 2, True),
                                           ("Allowed in 1st period", "Z_p1", 2, False), ("Allowed in 2nd period", "Z_p2", 2, False), ("Allowed in 3rd period", "Z_p3", 2, False)]),
    ("Metieni", [("Shots per game", "SOG_sp", 1, True), ("Opponent shots per game", "SA_sp", 1, False), ("Metienu daļa %", "SOG_dala", 1, True)]),
    ("xG (expected goals, average per game)", [("xG per game", "xGF_sp", 2, True), ("xG against per game", "xGA_sp", 2, False), ("xG share %", "xG_pct", 1, True)]),
    ("Power play and penalty kill", [("Power play PP %", "PP_pct", 1, True), ("Power-play goals", "PPG", 0, True), ("Power-play opportunities", "PP_opp", 0, None),
                               ("Power-play shots", "PP_sog", 0, True), ("Penalty kill PK %", "PK_pct", 1, True), ("Shorthanded goals allowed", "PPG_pret", 0, False),
                               ("Mazākuma reizes", "PP_opp_pret", 0, None)]),
    ("Noraidījumi", [("Penalties per game", "PEN_sp", 1, False), ("Penalty minutes per game", "PIM_sp", 1, False),
                     ("Penalties drawn per game", "DRAW_sp", 1, True), ("Penalty difference per game", "PEN_starpiba", 2, False)]),
    ("Playing style (average per game)", [("Hits", "hits", 1, None), ("Blocked shots", "blocked", 1, None), ("Giveaways", "giveaways", 1, False),
                                    ("Takeaways", "takeaways", 1, True), ("Faceoffs %", "fo_pct", 1, True)]),
]


# ============================================================================
# KOMANDAS LAPA – A IZKĀRTOJUMS (kopš v1.1.70; teksti angliski): galva virs cilnēm, Overview, Roster & TOI, Goalies,
# Special teams, Luck (xG); vecās cilnes – Games, Advanced, About
# ============================================================================
DIV_EN = {"Atlantijas": "Atlantic", "Metropolitēna": "Metropolitan", "Centrālā": "Central", "Klusā okeāna": "Pacific"}
KONF_EN = {"Austrumu": "Eastern", "Rietumu": "Western"}


def _kt_ord(n):
    n = int(n)
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def _kt_rk(v, n=32, augsts=None):
    """Vietas čips: #3 (zaļš – labākā ceturtdaļa, sarkans – sliktākā)."""
    if v is None:
        return ""
    kl = "z" if v <= n // 4 else ("s" if v > n - n // 4 else "")
    return f'<span class="kt-rk {kl}">#{int(v)} in the league</span>'


def _kt_rez(r):
    """W / L / O (zaudējums papildlaikā vai metienu sērijā)."""
    if r.g_tot > r.z_tot:
        return "W"
    return "O" if str(r.beigas) in ("OT", "SO") else "L"


def _kt_traumas(kom):
    es = _pf_fails("fantasy_espn.csv", VERSIJA)
    if es is None or es.empty:
        return pd.DataFrame()
    x = es[(es["komanda"] == kom) & es["trauma"].notna() & (es["trauma"] != "ACTIVE")].copy()
    return x.sort_values("rostered", ascending=False)


def _kt_speletaji(kom):
    """Komandas laukuma spēlētāji šosezon (tikai tie, kas spēlējuši šajā komandā): kopsavilkums ar TOI un tendenci."""
    sk = ielasit_papildu("speletaji", VERSIJA)
    if sk is None or sk.empty:
        return pd.DataFrame(), None
    s = sk[sk["team"] == kom].copy()
    if s.empty:
        return pd.DataFrame(), None
    s["tm"] = s["toi"].map(da.toi_minutes)
    s = s.sort_values(["datums", "game_id"])
    pedejas = s["game_id"].drop_duplicates().tail(5)
    g = s.groupby("playerId").agg(vards=("vards", "last"), poz=("pozicija", "last"), GP=("game_id", "nunique"), G=("goals", "sum"),
                                  A=("assists", "sum"), P=("points", "sum"), PM=("plusMinus", "sum"), SOG=("sog", "sum"),
                                  PPG=("powerPlayGoals", "sum"), HIT=("hits", "sum"), BLK=("blockedShots", "sum"), TOI=("tm", "mean"),
                                  pedeja=("game_id", "last"))
    g["TOI5"] = s[s["game_id"].isin(pedejas)].groupby("playerId")["tm"].mean()
    on = _pf_fails("onice.csv", VERSIJA)
    if on is not None and not on.empty:
        o = on[(on["team"] == kom) & on["game_id"].isin(set(s["game_id"]))]
        if not o.empty:
            p_ = o.pivot_table(index=["playerId", "game_id"], columns="sit", values="toi", aggfunc="sum").reset_index()
            if "all" in p_.columns and "5v5" in p_.columns:
                p_["cit"] = (p_["all"] - p_["5v5"]).clip(lower=0)
                gg = p_.groupby("playerId")[["5v5", "cit"]].mean()
                g = g.join(gg.rename(columns={"5v5": "TOI55", "cit": "TOIst"}), how="left")
    return g.reset_index(), s


def _kt_mmss(m):
    return _pf_mmss(m)


def _kt_galva(kom, tdf, kop, liga, vieta):
    """Galva virs cilnēm: logo, divīzija un vieta, nosaukums, bilance, čipi (sērija, traumas, nākamā spēle)."""
    e = _html.escape
    konf, div = KOMANDU_DIVIZIJAS.get(kom, ("", ""))
    div_en = DIV_EN.get(div, div)
    div_kom = [k_ for k_, (_, d_) in KOMANDU_DIVIZIJAS.items() if d_ == div and k_ in liga.index]
    div_v = int(liga.loc[div_kom, "PTS_pct"].rank(ascending=False, method="min").loc[kom]) if kom in div_kom else None
    lv = vieta("PTS_pct")
    t_ = tdf.sort_values(["datums", "game_id"])
    rez = [_kt_rez(r) for r in t_.itertuples()]
    cipi = []
    if rez:
        s0, n_ = rez[-1], 0
        for x in rez[::-1]:
            if x != s0:
                break
            n_ += 1
        pts_ser = 0
        for x in rez[::-1]:
            if x == "L":
                break
            pts_ser += 1
        if s0 == "W" and n_ >= 2:
            cipi.append(f'<span class="kt-c z">{n_}-game win streak</span>')
        elif pts_ser >= 4:
            cipi.append(f'<span class="kt-c z">{pts_ser}-game point streak</span>')
        elif s0 == "L" and n_ >= 2:
            cipi.append(f'<span class="kt-c s">{n_} losses in a row</span>')
    tr = _kt_traumas(kom)
    if not tr.empty:
        cipi.append(f'<span class="kt-c s">{len(tr)} injured</span>')
    nn = _pf_nak(kom, 1)
    if nn:
        t0, o_, maj = nn[0]
        pr_ = f"{kom}-{o_}" if maj else f"{o_}-{kom}"
        cipi.append(f'<a class="nav-a kt-c cy" data-nav="c:{e(pr_)}" href="{e(iekseja_saite("compare", teams=pr_))}" target="_blank" rel="noopener">'
                    f'Next: {"vs" if maj else "@"} {e(o_)} · {e(pd.Timestamp(t0).strftime("%a %b %d, %H:%M"))} ⇄</a>')
    augsa = " · ".join(x for x in (f"{div_en} division" + (f" · {_kt_ord(div_v)}" if div_v else ""),
                                   f"#{lv} in the league" if lv else "") if x)
    bil = f"{int(kop['W'])}–{int(kop['L'])}–{int(kop['OTL'])} · {int(kop['PTS'])} pts · {kop['PTS_pct']:.0f}% · {int(kop['GP'])} games"
    lg = e(da.logo_url(kom))
    return (f'<div class="kt-hero"><img class="kt-bg" src="{lg}" alt=""><img class="kt-hlogo" src="{lg}" alt=""><div class="kt-ti">'
            f'<div class="kt-u">{e(augsa)}</div><div class="kt-v">{e(da.pilns_nosaukums(kom))}</div><div class="kt-a">{e(bil)}</div>'
            f'<div class="kt-cipi">{"".join(cipi)}</div></div></div>')


def _kt_veiksme(kom, kop):
    """Veiksme pēc xG: (vārti pret xG gūti, ielaisti), PDO, verdikts, josla 0–100. None, ja nav xG."""
    try:
        gx = komandu_xg(DF)
    except Exception:
        return None
    if gx is None or gx.empty or kom not in gx.index:
        return None
    x_ = gx.loc[kom]
    gf, ga = float(kop["G_sp"]), float(kop["Z_sp"])
    try:                                                              # tie paši metieni, kas xG: pamatlaiks, bez tukšo vārtu vārtiem
        m_ = metienu_xg_dati(VERSIJA, SEZ_DALA)
        ids_ = set(DF.loc[DF["komanda"] == kom, "game_id"]) & set(m_["game_id"])
        if ids_:
            mm_ = m_[m_["game_id"].isin(ids_)]
            gf = float(mm_.loc[mm_["komanda"] == kom, "varti"].sum()) / len(ids_)
            ga = float(mm_.loc[mm_["pretinieks"] == kom, "varti"].sum()) / len(ids_)
    except Exception:
        pass
    dg, dz = gf - float(x_["xGF_sp"]), float(x_["xGA_sp"]) - ga
    l_ = dg + dz
    sog, sa = float(kop["SOG_sp"]), float(kop["SA_sp"])
    sh = float(kop["G_sp"]) / sog * 100 if sog else None
    sv = (1 - float(kop["Z_sp"]) / sa) * 100 if sa else None
    pdo = (sh + sv) if sh is not None and sv is not None else None
    if l_ >= 0.35:
        verd, kl = "Lucky – results better than the chances", "karsts"
    elif l_ >= 0.15:
        verd, kl = "Slightly lucky", "karsts"
    elif l_ <= -0.35:
        verd, kl = "Unlucky – results worse than the chances", "auksts"
    elif l_ <= -0.15:
        verd, kl = "Slightly unlucky", "auksts"
    else:
        verd, kl = "Results match the chances", "vid"
    poz = max(3.0, min(97.0, 50 + l_ / 0.8 * 50))
    return {"l": l_, "dg": dg, "dz": dz, "pdo": pdo, "sh": sh, "sv": sv, "verd": verd, "kl": kl, "poz": poz,
            "xgf": float(x_["xGF_sp"]), "xga": float(x_["xGA_sp"]), "gf": gf, "ga": ga, "xg_pct": float(x_["xG_pct"]), "gx": gx}


def _kt_veiksme_html(v, liels=False):
    e = _html.escape
    if not v:
        return ""
    return (f'<div class="kt-luck{" liels" if liels else ""}"><div class="kt-lm"><span>Unlucky</span><div class="kt-lb"><b style="left:{v["poz"]:.0f}%"></b></div>'
            f'<span>Lucky</span></div><div class="kt-lt"><div class="pf-verd {v["kl"]}">{e(v["verd"])}</div>'
            f'<div class="kt-la">Scored {v["gf"]:.2f} vs {v["xgf"]:.2f} xG · allowed {v["ga"]:.2f} vs {v["xga"]:.2f} xG per game'
            + (f' · PDO {v["pdo"]:.1f}' if v["pdo"] is not None else "") + "</div></div></div>")


def _kt_parskats(kom, tdf, kop, liga, vieta):  # noqa: C901
    e = _html.escape
    v = _kt_veiksme(kom, kop)
    pp = _pf_sk(kop["PP_pct"], "{:.1f}") if pd.notna(kop["PP_pct"]) else "–"
    pk = _pf_sk(kop["PK_pct"], "{:.1f}") if pd.notna(kop["PK_pct"]) else "–"
    t_ = tdf.sort_values(["datums", "game_id"]).tail(10)
    rez = [_kt_rez(r) for r in t_.itertuples()]
    fm = "".join(f'<i class="kt-{x}">{x}</i>' for x in rez)
    xg_rk = (int(v["gx"]["xG_pct"].rank(ascending=False, method="min").loc[kom]) if v else None)
    xgs = f"{v['xg_pct']:.1f}%" if v else "–"
    lk_ = f"{v['l']:+.2f} goals / game vs xG (luck)" if v else "no xG data"
    kk = [
        f'<div class="kt-k"><div class="kt-ku">Goals for : against</div><div class="kt-kn">{kop["G_sp"]:.2f} : {kop["Z_sp"]:.2f}</div>'
        f'<div class="kt-ka">{int(kop["Starpiba"]):+d} goal difference</div>{_kt_rk(vieta("Starpiba"))}</div>',
        f'<div class="kt-k"><div class="kt-ku">xG share</div><div class="kt-kn">{xgs}</div>'
        f'<div class="kt-ka">{lk_}</div>{_kt_rk(xg_rk)}</div>',
        f'<div class="kt-k"><div class="kt-ku">Power play · Penalty kill</div><div class="kt-kn">{pp}% · {pk}%</div>'
        f'<div class="kt-ka">PP #{vieta("PP_pct") or "–"} · PK #{vieta("PK_pct") or "–"}</div></div>',
        f'<div class="kt-k"><div class="kt-ku">Form · last {len(rez)}</div><div class="kt-f">{fm}</div>'
        f'<div class="kt-ka">{rez.count("W")}–{rez.count("L")}–{rez.count("O")} · {t_["g_tot"].mean():.1f} goals / game</div></div>']
    st.markdown(f'<div class="kt-kk">{"".join(kk)}</div>', unsafe_allow_html=True)
    if v:
        with st.container(key="karte_kt_luck"):
            _pf_sekcija("Luck check (xG)", "are the results real? full breakdown in the Luck (xG) tab")
            st.markdown(_kt_veiksme_html(v), unsafe_allow_html=True)
    g, _s = _kt_speletaji(kom)
    tr = _kt_traumas(kom)
    kol1, kol2 = st.columns([1.3, 1], gap="small")
    with kol1:
        with st.container(key="karte_kt_toi"):
            _pf_sekcija("Who plays the most", "average ice time per game · tap a name for the player card")
            if not g.empty:
                t5 = g[g["GP"] >= max(1, int(g["GP"].max() * 0.3))].sort_values("TOI", ascending=False).head(6)
                mx = float(t5["TOI"].max() or 1)
                st.markdown('<div class="kt-toi">' + "".join(
                    f'<div class="kt-tr"><span class="kt-tn">{nav_saite("p", int(r.playerId), r.vards)}<small>{e(POZ_IS.get(str(r.poz), str(r.poz)))}</small></span>'
                    f'<span class="kt-tv">{_kt_mmss(r.TOI)}</span><span class="kt-tp">{int(r.P)} P</span>'
                    f'<span class="kt-tb"><i style="width:{r.TOI / mx * 100:.0f}%"></i></span></div>' for r in t5.itertuples()) + "</div>",
                    unsafe_allow_html=True)
    with kol2:
        with st.container(key="karte_kt_tr"):
            _pf_sekcija("Injuries", "ESPN")
            if tr.empty:
                st.markdown('<div class="kt-tuks">No injured players listed</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="kt-inj">' + "".join(
                    f'<div><span>{(nav_saite("p", int(r.playerId), r.vards) if pd.notna(r.playerId) else e(r.vards))} · {e(str(r.poz))}</span>'
                    f'<em>{e(TRAUMA_EN.get(str(r.trauma), str(r.trauma).replace("_", " ").capitalize()))}</em></div>'
                    for r in tr.head(6).itertuples()) + "</div>", unsafe_allow_html=True)
        vgs = _kt_vartsargi(kom)
        if vgs is not None and not vgs.empty:
            with st.container(key="karte_kt_vg"):
                n10 = int(vgs["S10"].sum())
                _pf_sekcija("Goalies", f"starts in the last {n10} games")
                kr = ["#22d3ee", "#a78bfa", "#34d399", "#fb923c"]
                josla = "".join(f'<i style="width:{r.S10 / max(n10, 1) * 100:.1f}%;background:{kr[i % 4]}"></i>'
                                for i, r in enumerate(vgs.itertuples()) if r.S10 > 0)
                st.markdown(f'<div class="kt-split">{josla}</div><div class="kt-vgl">' + "".join(
                    f'<span><i style="background:{kr[i % 4]}"></i>{nav_saite("g", int(r.playerId), r.vards)} <b>{int(r.S10)}</b>'
                    f'<small>SV% {_pf_sk(r.SVp, "{:.1f}")}</small></span>' for i, r in enumerate(vgs.itertuples()) if r.GP > 0 and (r.S10 > 0 or i < 2))
                    + "</div>", unsafe_allow_html=True)


def _kt_vartsargi(kom):
    vg = ielasit_papildu("vartsargi", VERSIJA)
    if vg is None or vg.empty:
        return None
    v = vg[vg["team"] == kom].copy()
    v["tm"] = pd.to_numeric(v["toi"].map(da.toi_minutes), errors="coerce")
    v = v[v["tm"] > 0].sort_values(["datums", "game_id"])
    if v.empty:
        return None
    v["sak"] = v["starter"].astype(str).str.lower().eq("true")
    ped = v["game_id"].drop_duplicates().tail(10)
    g = v.groupby("playerId").agg(vards=("vards", "last"), GP=("game_id", "nunique"), GS=("sak", "sum"), SA=("shotsAgainst", "sum"),
                                  SV=("saves", "sum"), GA=("goalsAgainst", "sum"), TOI=("tm", "sum"),
                                  W=("decision", lambda x: int((x.astype(str) == "W").sum())),
                                  L=("decision", lambda x: int((x.astype(str) == "L").sum())),
                                  O=("decision", lambda x: int((x.astype(str) == "O").sum())))
    g["S10"] = v[v["game_id"].isin(ped) & v["sak"]].groupby("playerId").size()
    g["S10"] = g["S10"].fillna(0).astype(int)
    g["SVp"] = g["SV"] / g["SA"].where(g["SA"] > 0) * 100
    g["GAA"] = g["GA"] * 60 / g["TOI"].where(g["TOI"] > 0)
    m = metienu_xg_dati(VERSIJA, SEZ_DALA)
    if m is not None and not m.empty:
        mm = m[m["vartsargs"].isin(set(g.index.astype(float))) & (m["pretinieks"] == kom)].groupby("vartsargs").agg(xga=("xg", "sum"), ga=("varti", "sum"))
        g["GSAx"] = [(mm.loc[float(p_), "xga"] - mm.loc[float(p_), "ga"]) if float(p_) in mm.index else np.nan for p_ in g.index]
    return g.sort_values(["S10", "GS"], ascending=False).reset_index()


def _kt_sastavs(kom):
    e = _html.escape
    g, _s = _kt_speletaji(kom)
    tr = _kt_traumas(kom)
    if g.empty:
        st.info("No player data for this team yet.")
        return
    tr_map = {int(p_): t_ for p_, t_ in zip(tr["playerId"], tr["trauma"]) if pd.notna(p_)} if not tr.empty else {}
    g = g.sort_values("TOI", ascending=False)

    def _vards(r):
        z_ = tr_map.get(int(r.playerId))
        return HtmlSuna(f'<span class="fb">{nav_saite("p", int(r.playerId), r.vards)}'
                        + (f' <span class="kt-c s mini" title="{e(TRAUMA_EN.get(str(z_), str(z_)))}">{e(TRAUMA_IS.get(str(z_), str(z_)[:4]))}</span>' if z_ else "") + "</span>")

    def _tend(r):
        if pd.isna(r.TOI5) or pd.isna(r.TOI):
            return "–"
        d_ = r.TOI5 - r.TOI
        return "▲ " + _kt_mmss(d_) if d_ >= 0.5 else ("▼ " + _kt_mmss(-d_) if d_ <= -0.5 else "=")
    tab = pd.DataFrame({
        "Player": [_vards(r) for r in g.itertuples()], "Pos": [POZ_IS.get(str(p_), str(p_)) for p_ in g["poz"]],
        "GP": g["GP"].astype(int), "G": g["G"].astype(int), "A": g["A"].astype(int), "P": g["P"].astype(int),
        "+/-": [f"{int(x_):+d}" for x_ in g["PM"]], "TOI": [_kt_mmss(x_) for x_ in g["TOI"]],
        "Last 5": [_kt_mmss(x_) for x_ in g["TOI5"]], "Trend": [_tend(r) for r in g.itertuples()]})
    if "TOI55" in g.columns:
        tab["5v5"] = [_kt_mmss(x_) for x_ in g["TOI55"]]
        tab["PP / PK"] = [_kt_mmss(x_) for x_ in g["TOIst"]]
    tab["PPG"] = g["PPG"].astype(int).values
    tab["SOG"] = g["SOG"].astype(int).values
    tab["HIT"] = g["HIT"].astype(int).values
    tab["BLK"] = g["BLK"].astype(int).values
    with st.container(key="karte_kt_sast"):
        _pf_sekcija("Roster & ice time", f"{len(g)} skaters this season · sorted by average TOI")
        _pf_tabula(tab, paskaidr={"TOI": "Average ice time per game this season", "Last 5": "Average ice time in the team's last 5 games",
                                  "Trend": "Last 5 games vs season average (▲ more ice time, ▼ less)",
                                  "5v5": "Average 5-on-5 ice time per game",
                                  "PP / PK": "Average ice time per game outside 5-on-5 (power play, penalty kill, 4-on-4, 3-on-3)",
                                  "PPG": "Power-play goals"})
    if not tr.empty:
        with st.container(key="karte_kt_trs"):
            _pf_sekcija("Injuries", "ESPN status")
            st.markdown('<div class="kt-inj">' + "".join(
                f'<div><span>{(nav_saite("p", int(r.playerId), r.vards) if pd.notna(r.playerId) else e(r.vards))} · {e(str(r.poz))}</span>'
                f'<em>{e(TRAUMA_EN.get(str(r.trauma), str(r.trauma).replace("_", " ").capitalize()))}</em></div>'
                for r in tr.itertuples()) + "</div>", unsafe_allow_html=True)


def _kt_vartsargi_cilne(kom):
    e = _html.escape
    g = _kt_vartsargi(kom)
    if g is None or g.empty:
        st.info("No goalie data for this team yet.")
        return
    tab = pd.DataFrame({
        "Goalie": [HtmlSuna(f'<span class="fb">{nav_saite("g", int(r.playerId), r.vards)}</span>') for r in g.itertuples()],
        "GP": g["GP"].astype(int), "Starts": g["GS"].astype(int), "Last 10": g["S10"].astype(int),
        "Record": [f"{int(r.W)}-{int(r.L)}-{int(r.O)}" for r in g.itertuples()],
        "SV %": [_pf_sk(x_, "{:.1f}") for x_ in g["SVp"]], "GAA": [_pf_sk(x_, "{:.2f}") for x_ in g["GAA"]],
        "GSAx": [S_minus(_pf_sk(x_, "{:+.1f}")) for x_ in (g["GSAx"] if "GSAx" in g.columns else [np.nan] * len(g))]})
    with st.container(key="karte_kt_vgt"):
        _pf_sekcija("Goalies", "tap a name for the goalie card · GSAx = goals saved above expected")
        _pf_tabula(tab, paskaidr={"Last 10": "Starts in the team's last 10 games"})
    vg = ielasit_papildu("vartsargi", VERSIJA)
    v = vg[vg["team"] == kom].copy()
    v["tm"] = pd.to_numeric(v["toi"].map(da.toi_minutes), errors="coerce")
    v = v[(v["tm"] > 0) & v["starter"].astype(str).str.lower().eq("true")].sort_values(["datums", "game_id"], ascending=False).head(10)
    if not v.empty:
        log = pd.DataFrame({
            "Date": [pd.Timestamp(d_).strftime("%b %d") for d_ in v["datums"]],
            "Opponent": [("vs " if ha == "home" else "@ ") + _pf_pretinieks(gid, kom) for gid, ha in zip(v["game_id"], v["home_away"])],
            "Result": [_pf_rezs(gid, kom) for gid in v["game_id"]], "Starter": v["vards"].values,
            "SA": v["shotsAgainst"].astype(int).values, "GA": v["goalsAgainst"].astype(int).values,
            "SV %": [f"{s_ / a_ * 100:.1f}" if a_ else "–" for s_, a_ in zip(v["saves"], v["shotsAgainst"])]})
        with st.container(key="karte_kt_vgl"):
            _pf_sekcija("Last 10 games · who started", "newest first")
            _pf_tabula(log)


def _kt_specialas(kom, tdf, kop, vieta):
    e = _html.escape
    t_ = tdf.sort_values(["datums", "game_id"])
    gp = max(len(t_), 1)

    def _pp(x):
        o_ = x["pp_opp"].sum()
        return (x["ppg"].sum() / o_ * 100) if o_ else None

    def _pk(x):
        o_ = x["pp_opp_pret"].sum()
        return (100 - x["ppg_allowed"].sum() / o_ * 100) if o_ else None
    kk = [("Power play", f'{_pf_sk(kop["PP_pct"], "{:.1f}")}%', f'{int(kop["PPG"])} goals on {int(kop["PP_opp"])} chances', vieta("PP_pct")),
          ("Penalty kill", f'{_pf_sk(kop["PK_pct"], "{:.1f}")}%', f'{int(kop["PPG_pret"])} allowed on {int(kop["PP_opp_pret"])}', vieta("PK_pct")),
          ("Special-teams index", _pf_sk((kop["PP_pct"] or 0) + (kop["PK_pct"] or 0), "{:.1f}"), "PP % + PK % · 100 = average", None),
          ("Penalties / game", _pf_sk(kop["PEN_sp"], "{:.1f}"), f'drawn {_pf_sk(kop["DRAW_sp"], "{:.1f}")} per game', vieta("PEN_sp", False))]
    st.markdown('<div class="kt-kk">' + "".join(
        f'<div class="kt-k"><div class="kt-ku">{e(a_)}</div><div class="kt-kn">{e(b_)}</div><div class="kt-ka">{e(c_)}</div>{_kt_rk(r_)}</div>'
        for a_, b_, c_, r_ in kk) + "</div>", unsafe_allow_html=True)
    rows = []
    for nos, x in (("Season", t_), ("Home", t_[t_["majas"] == 1]), ("Away", t_[t_["majas"] == 0]), ("Last 10", t_.tail(10)), ("Last 5", t_.tail(5))):
        if x.empty:
            continue
        rows.append({"Split": nos, "GP": len(x), "PP %": _pf_sk(_pp(x), "{:.1f}"), "PP goals": int(x["ppg"].sum()),
                     "PP chances / GP": f'{x["pp_opp"].sum() / len(x):.2f}', "PK %": _pf_sk(_pk(x), "{:.1f}"),
                     "Times shorthanded / GP": f'{x["pp_opp_pret"].sum() / len(x):.2f}', "Penalties / GP": f'{x["pim_count"].mean():.2f}',
                     "Drawn / GP": f'{x["pen_draw"].mean():.2f}'})
    with st.container(key="karte_kt_st"):
        _pf_sekcija("Power play & penalty kill by split")
        _pf_tabula(pd.DataFrame(rows))
    per = pd.DataFrame({"Period": ["1st", "2nd", "3rd"],
                        "Taken / GP": [f'{t_[f"pen_p{i}"].mean():.2f}' for i in (1, 2, 3)],
                        "Drawn / GP": [f'{t_[f"draw_p{i}"].mean():.2f}' if f"draw_p{i}" in t_.columns else "–" for i in (1, 2, 3)]})
    g, _s = _kt_speletaji(kom)
    with st.container(key="karte_kt_stp"):
        _pf_sekcija("Penalties by period")
        _pf_tabula(per)
    if not g.empty and g["PPG"].sum() > 0:
        t5 = g[g["PPG"] > 0].sort_values(["PPG", "G"], ascending=False).head(6)
        with st.container(key="karte_kt_ppg"):
            _pf_sekcija("Power-play goal scorers")
            st.markdown('<div class="kt-toi">' + "".join(
                f'<div class="kt-tr"><span class="kt-tn">{nav_saite("p", int(r.playerId), r.vards)}<small>{e(POZ_IS.get(str(r.poz), str(r.poz)))}</small></span>'
                f'<span class="kt-tv">{int(r.PPG)} PPG</span><span class="kt-tp">{int(r.G)} G</span>'
                f'<span class="kt-tb"><i style="width:{r.PPG / t5["PPG"].max() * 100:.0f}%"></i></span></div>' for r in t5.itertuples()) + "</div>",
                unsafe_allow_html=True)


def _kt_veiksme_cilne(kom, tdf, kop):
    e = _html.escape
    v = _kt_veiksme(kom, kop)
    if not v:
        st.info("No xG data available.")
        return
    with st.container(key="karte_kt_lk"):
        _pf_sekcija("Luck check (xG)", "goals vs expected goals (xG) from shot quality · *regulation, no empty-net goals – same shots as xG")
        sif = [("Goals for / game*", f'{v["gf"]:.2f}'), ("xG for / game", f'{v["xgf"]:.2f}'), ("Finishing vs xG", S_minus(f'{v["dg"]:+.2f}')),
               ("Goals against / game*", f'{v["ga"]:.2f}'), ("xG against / game", f'{v["xga"]:.2f}'), ("Goaltending vs xG", S_minus(f'{v["dz"]:+.2f}')),
               ("Shooting %", _pf_sk(v["sh"], "{:.1f}")), ("Save %", _pf_sk(v["sv"], "{:.1f}")), ("PDO", _pf_sk(v["pdo"], "{:.1f}")),
               ("xG share", f'{v["xg_pct"]:.1f}%')]
        st.markdown(_kt_veiksme_html(v, True) + '<div class="pf-grid">' + "".join(f'<div><small>{e(a_)}</small><b>{e(b_)}</b></div>' for a_, b_ in sif)
                    + "</div>", unsafe_allow_html=True)
    # pa spēlēm: vārti pret xG (pēdējās 15)
    x = spelu_xg_dati(_statistikas_v(), SEZ_DALA)
    if x is not None and not x.empty:
        j = tdf[["game_id", "datums", "pretinieks", "majas", "g_reg", "z_reg"]].merge(x[x["komanda"] == kom], on="game_id", how="inner")
        j = j.sort_values("datums").tail(15)
        if not j.empty:
            mx = float(max(j["xgf"].max(), j["xga"].max(), j["g_reg"].max(), j["z_reg"].max(), 1))
            sv_ = ""
            for i, r in enumerate(j.itertuples()):
                cx = 30 + i * 46
                h1, h2 = r.xgf / mx * 90, r.xga / mx * 90
                sv_ += (f'<rect x="{cx}" y="{100 - h1:.1f}" width="14" height="{h1:.1f}" rx="3" class="xf"/>'
                        f'<rect x="{cx + 16}" y="{100 - h2:.1f}" width="14" height="{h2:.1f}" rx="3" class="xa"/>'
                        f'<circle cx="{cx + 7}" cy="{100 - r.g_reg / mx * 90:.1f}" r="3.4" class="gf"/>'
                        f'<circle cx="{cx + 23}" cy="{100 - r.z_reg / mx * 90:.1f}" r="3.4" class="ga"/>'
                        f'<text x="{cx + 15}" y="116" class="tl">{"" if r.majas == 1 else "@"}{e(str(r.pretinieks))}</text>')
            with st.container(key="karte_kt_lkg"):
                _pf_sekcija("Game by game · last 15", "bars = xG (cyan – for, purple – against) · dots = actual goals (regulation)")
                st.markdown(f'<div class="kt-gr"><svg viewBox="0 0 {40 + len(j) * 46} 122" preserveAspectRatio="xMinYMid meet">'
                            f'<line x1="20" y1="100" x2="{30 + len(j) * 46}" y2="100" class="ax"/>{sv_}</svg></div>', unsafe_allow_html=True)
    # spēlētāji: G pret ixG – (v1.1.182) visi metieni, tāpat kā spēlētāja kartītē un xG lapā
    visi = metieni_visi_dati(SEZ_DALA) if "metieni_visi_dati" in globals() else None
    m = visi if visi is not None else metienu_xg_dati(VERSIJA, SEZ_DALA)
    if m is not None and not m.empty:
        mm = m[m["komanda"] == kom].groupby("metejs").agg(G=("varti", "sum"), ixG=("xg", "sum"), Shots=("xg", "size"))
        g, _s = _kt_speletaji(kom)
        if not g.empty:
            vv = dict(zip(g["playerId"].astype(float), g["vards"]))
            mm = mm[mm.index.isin(vv.keys()) & (mm["Shots"] >= 10)].copy()
            mm["d"] = mm["G"] - mm["ixG"]
            mm = mm.sort_values("d", ascending=False)
            tab = pd.DataFrame({
                "Player": [HtmlSuna(f'<span class="fb">{nav_saite("p", int(p_), vv[p_])}</span>') for p_ in mm.index],
                "Shots": mm["Shots"].astype(int).values, "Goals": mm["G"].astype(int).values, "ixG": [f"{x_:.1f}" for x_ in mm["ixG"]],
                "Goals − ixG": [S_minus(f"{x_:+.1f}") for x_ in mm["d"]],
                "Verdict": ["Running hot" if d_ >= 2 else ("Due for goals" if d_ <= -2 else "As expected") for d_ in mm["d"]]})
            with st.container(key="karte_kt_lkp"):
                _pf_sekcija("Players · goals vs expected", ("every unblocked shot, with overtime and empty net" if visi is not None else "regulation") +
                            " · 10+ shots · top = scoring above chances")
                _pf_tabula(tab)


def lapa_komanda():
    lapas_virsraksts("team")
    qk = st.query_params.get("team") or st.query_params.get("kom")     # adrese: /team?team=BUF&tab=stats (vecās saites – ?kom=BUF)
    if qk in da.KOMANDAS and st.session_state.get("kom_qp_apstradats") != qk:
        st.session_state["kom_qp_apstradats"] = qk
        st.session_state["kom_izv"] = qk
    kom = komandu_registis()
    st.session_state["kom_qp_apstradats"] = kom                    # kopš v1.1.69 adrese seko izvēlētajai komandai
    if "kom" in st.query_params:
        del st.query_params["kom"]
    if st.query_params.get("team") != kom:
        st.query_params["team"] = kom
    tdf = DF[DF["komanda"] == kom]
    if tdf.empty:
        st.warning("No data for this team yet.")
        return
    e = _html.escape
    liga = da.kopsavilkums(DF, "Visas", None)
    kop = liga.loc[kom] if kom in liga.index else da.kopsavilkums(tdf).iloc[0]

    def vieta(k, augsts=True, tab=liga):
        """Komandas vieta līgā pēc rādītāja (1 = labākā)."""
        if tab is None or k not in tab.columns or kom not in tab.index or pd.isna(tab.loc[kom, k]):
            return None
        return int(tab[k].rank(ascending=not augsts, method="min").loc[kom])

    # kopš v1.1.70: galva virs cilnēm; cilnes pa tēmām (vecās saturs – Games / Advanced / Roster / About)
    st.markdown(_kt_galva(kom, tdf, kop, liga, vieta), unsafe_allow_html=True)
    t_ov, t_ros, t_vgc, t_spec, t_luck, t_games, t_dz, t_par = tabs_ar_adresi(KOM_SKATI, "kom_cilne", aizstat=KOM_SKATI_VECIE)
    t_gal, t_lid, t_sp, t_nak = t_dz, t_ros, t_games, t_games
    with t_ov:
        _kt_parskats(kom, tdf, kop, liga, vieta)
    with t_ros:
        _kt_sastavs(kom)
        st.markdown('<div class="kt-h2">Team leaders</div>', unsafe_allow_html=True)
    with t_vgc:
        _kt_vartsargi_cilne(kom)
    with t_spec:
        _kt_specialas(kom, tdf, kop, vieta)
    with t_luck:
        _kt_veiksme_cilne(kom, tdf, kop)
    with t_games:
        st.markdown('<div class="kt-h2">Past games</div>', unsafe_allow_html=True)

    def vieta_html(v, n=None):
        if v is None:
            return ""
        n = n or len(liga)
        kl = "ok" if v <= n // 4 else ("slikti" if v > n - n // 4 else "")
        return f'<span class="kpi-r {kl}">{v}. vieta līgā</span>'

    with t_gal:                                           # svarīgākie rādītāji
        kartes = [
            ("Record (W-L-OTL)", f"{int(kop['W'])}-{int(kop['L'])}-{int(kop['OTL'])}", f"{int(kop['PTS'])} punkti · {kop['PTS_pct']:.0f}%", vieta("PTS_pct")),
            ("Goals per game", _sk(kop["G_sp"], 2), f"kopā {int(kop['G'])}", vieta("G_sp")),
            ("Allowed per game", _sk(kop["Z_sp"], 2), f"kopā {int(kop['Z'])}", vieta("Z_sp", False)),
            ("Goal difference", f"{int(kop['Starpiba']):+d}", f"{int(kop['GP'])} spēlēs", vieta("Starpiba")),
            ("Shots per game", _sk(kop["SOG_sp"], 1), f"pretinieki {_sk(kop['SA_sp'], 1)}", vieta("SOG_sp")),
        ]
        try:                                              # xG (paredzamie vārti) no metienu datiem; bez metieniem / modeļa – kartītes netiek rādītas
            gx = komandu_xg(DF)
            if kom in gx.index:
                x_ = gx.loc[kom]
                vx = lambda kol, aug=True: int(gx[kol].rank(ascending=not aug, method="min").loc[kom])     # noqa: E731
                d_g, d_z = kop["G_sp"] - x_["xGF_sp"], kop["Z_sp"] - x_["xGA_sp"]
                kartes += [("xG per game", _sk(x_["xGF_sp"], 2), f"gūti {_sk(kop['G_sp'], 2)} ({d_g:+.2f} pret xG)", vx("xGF_sp"),
                            "Paredzamie vārti (expected goals) vidēji spēlē: cik vārtus komanda “būtu pelnījusi” gūt pēc savu metienu kvalitātes "
                            "(attālums, leņķis, metiena veids, atlēciens). Gūti vairāk nekā xG = laba realizācija vai veiksme"),
                           ("xG against per game", _sk(x_["xGA_sp"], 2), f"ielaisti {_sk(kop['Z_sp'], 2)} ({d_z:+.2f} pret xG)", vx("xGA_sp", False),
                            "Expected goals the team allows the opponent per game (lower = better defense). Allowing fewer than xG = a good goalie or luck"),
                           ("xG share %", _sk(x_["xG_pct"], 1), f"xG {x_['xGF']:.1f} : {x_['xGA']:.1f} kopā", vx("xG_pct"),
                            "Team xG / (team xG + opponent xG). Above 50% = the team creates more dangerous chances than it allows – a good long-term indicator of form")]
        except Exception:
            pass
        kartes += [
            ("Power play PP %", _sk(kop["PP_pct"], 1) if pd.notna(kop["PP_pct"]) else "–", f"{int(kop['PPG'])}/{int(kop['PP_opp'])} vārti", vieta("PP_pct")),
            ("Penalty kill PK %", _sk(kop["PK_pct"], 1) if pd.notna(kop["PK_pct"]) else "–", f"ielaisti {int(kop['PPG_pret'])}", vieta("PK_pct")),
            ("Penalties per game", _sk(kop["PEN_sp"], 1), f"izcīnīti {_sk(kop['DRAW_sp'], 1)}", vieta("PEN_sp", False)),
        ]
        try:                                              # papildlaika un metienu sēriju bilances (no sadaļas OT / SO)
            go = otso_kopsavilkums("Visas", None)
            if kom in go.index:
                o = go.loc[kom]
                rot = lambda kol, aug=True: int(go[kol].rank(ascending=not aug, method="min").loc[kom])     # noqa: E731
                kartes += [("OT win – OT loss", o["OT_bil"], f"papildlaikā izšķirtas: {int(o['OT_W'] + o['OT_L'])}", rot("OT_W")),
                           ("SO win – SO loss", o["SO_bil"], f"metienu sērijas: {int(o['SO_W'] + o['SO_L'])}", rot("SO_W"))]
        except Exception:
            pass
        def kpi_html(l, v, s, r, h=""):
            lbl = (f'<span class="tip" tabindex="0">{e(l)} ⓘ<span class="bubble">{e(h)}</span></span>' if h else e(l))
            return f'<div class="kpi"><div class="kpi-l">{lbl}</div><div class="kpi-v">{e(v)}</div><div class="kpi-s">{e(s)}</div>{vieta_html(r)}</div>'
        st.markdown('<div class="kpi-grid">' + "".join(kpi_html(*k_) for k_ in kartes) + "</div>", unsafe_allow_html=True)
        # forma: pēdējās 5 spēles
        l5 = tdf.sort_values(["datums", "game_id"]).tail(5)
        forma = "".join(f'<a class="fm-b {REZ_KRASA.get(rez_kods(r.rez, r.beigas), "")}" href="{e(speles_saite(r.game_id))}" target="_blank" rel="noopener" '
                        f'data-tip="{e(REZ_NOZIME.get(rez_kods(r.rez, r.beigas), ""))} {int(r.g_tot)}:{int(r.z_tot)} · {"vs" if r.majas == 1 else "@"} {e(da.pilns_nosaukums(r.pretinieks))}" '
                        f'title="{e(REZ_NOZIME.get(rez_kods(r.rez, r.beigas), ""))} {int(r.g_tot)}:{int(r.z_tot)} · {e(da.pilns_nosaukums(r.pretinieks))}">{REZ_BURTS.get(rez_kods(r.rez, r.beigas), "")}</a>'
                        for r in l5.itertuples())
        nak = da.nakamas_speles(KAL, 1, komanda=kom) if KAL is not None else None
        nak_html = ""
        if nak is not None and not nak.empty:
            n0 = nak.iloc[0]
            pret = n0["viesu_komanda"] if n0["majas_komanda"] == kom else n0["majas_komanda"]
            href_ = e(iekseja_saite("compare", teams=f'{n0["majas_komanda"]}-{n0["viesu_komanda"]}'))
            nak_html = (f'<div class="kn"><div class="kpi-l">Nākamā spēle</div><div class="kn-r">'
                        f'<a class="kn-a" href="{href_}" target="_blank" rel="noopener" data-tip="Salīdzināt komandas" title="Salīdzināt komandas">'
                        f'<img src="{e(da.logo_url(pret))}" alt=""></a>'
                        f'<div><b>{"vs" if n0["majas_komanda"] == kom else "@"} <a class="kn-a" href="{href_}" target="_blank" rel="noopener" '
                        f'title="Salīdzināt komandas">{e(da.pilns_nosaukums(pret))}</a></b>'
                        f'<div class="kpi-s">{n0["sakums_lv"]:%d.%m(%H:%M)} · {"mājās" if n0["majas_komanda"] == kom else "viesos"} · uzspied, lai salīdzinātu</div></div></div></div>')
        st.markdown(f'<div class="kpi-row"><div class="kn"><div class="kpi-l">Forma (pēdējās 5)</div><div class="fm">{forma}</div>'
                    f'<div class="fm-dir"><span>← vecākā</span><span>jaunākā →</span></div></div>{nak_html}</div>',
                    unsafe_allow_html=True)

    with t_lid:                                           # komandas līderi (kā kartītes cilnē Statistika)
        sk_k = ielasit_papildu("speletaji", VERSIJA)
        vg_k = ielasit_papildu("vartsargi", VERSIJA)
        sk_k = sk_k[sk_k["team"] == kom] if sk_k is not None and not sk_k.empty else None
        vg_k = vg_k[vg_k["team"] == kom] if vg_k is not None and not vg_k.empty else None
        Lp = da.speletaju_lideri(sk_k) if sk_k is not None and not sk_k.empty else pd.DataFrame()
        Lg = da.vartsargu_lideri(vg_k) if vg_k is not None and not vg_k.empty else pd.DataFrame()
        if Lp.empty and Lg.empty:
            st.info("No player data for this team yet.")
        else:
            def toi_t(m):
                return f"{int(m)}:{int(round((m - int(m)) * 60)):02d}" if pd.notna(m) else "–"

            def lideru_karte(nos, tab, kol, vards_kol, fmt_f, augsts=True, min_gp=1, piez=""):
                if tab.empty or kol not in tab.columns:
                    return ""
                t_ = tab[(tab["GP"] >= min_gp) & tab[kol].notna()]
                if t_.empty:
                    return ""
                t_ = t_.sort_values([kol, "GP"], ascending=[not augsts, False]).head(7)
                r0 = t_.iloc[0]
                rinda_ = lambda n, r: f'<div class="ld-c"><span>{n}. {e(str(r[vards_kol]))}</span><b>{e(fmt_f(r[kol]))}</b></div>'   # noqa: E731
                citi = "".join(rinda_(n + 2, r) for n, (_, r) in enumerate(t_.iloc[1:3].iterrows()))
                vel = "".join(rinda_(n + 4, r) for n, (_, r) in enumerate(t_.iloc[3:7].iterrows()))
                izvers = (f'<details class="ld-x"><summary><span class="ld-a">Rādīt top 7 ▾</span><span class="ld-z">Paslēpt ▴</span></summary>{vel}</details>'
                          if vel else "")
                foto = spel_foto_html(r0.get("playerId"), kom, str(r0[vards_kol]))
                return (f'<div class="kpi ld-k"><div class="ld-top">{foto}<div class="kpi-l">{e(nos)}</div><div class="kpi-v">{e(fmt_f(r0[kol]))}</div>'
                        f'<div class="ld-v">{e(str(r0[vards_kol]))}<span>{T(f' · {int(r0["GP"])} sp.{piez}').lstrip(" ·")}</span></div></div>{citi}{izvers}</div>')
            vesels = lambda v: f"{int(v)}"                                                    # noqa: E731
            ar_zimi = lambda v: f"{int(v):+d}"                                                # noqa: E731
            kartes_p = [lideru_karte("Punkti", Lp, "P", "Speletajs", vesels), lideru_karte("Vārti", Lp, "G", "Speletajs", vesels),
                        lideru_karte("Piespēles", Lp, "A", "Speletajs", vesels), lideru_karte("+/-", Lp, "PM", "Speletajs", ar_zimi),
                        lideru_karte("Metieni vārtos", Lp, "SOG", "Speletajs", vesels), lideru_karte("Power-play goals", Lp, "PPG", "Speletajs", vesels),
                        lideru_karte("Hits", Lp, "HIT", "Speletajs", vesels), lideru_karte("Blocked shots", Lp, "BLK", "Speletajs", vesels),
                        lideru_karte("Time on ice (average)", Lp, "TOI", "Speletajs", toi_t), lideru_karte("Sodu minūtes", Lp, "PIM", "Speletajs", vesels)]
            st.markdown('<p class="ld-h">Laukuma spēlētāji</p><div class="kpi-grid">' + "".join(x for x in kartes_p if x) + "</div>", unsafe_allow_html=True)
            if not Lg.empty:
                min_v = 1 if Lg["GP"].max() < 3 else 2                         # atvairīto % un GAA: vārtsargi ar vismaz 2 spēlēm (sezonas sākumā 1)
                kartes_g = [lideru_karte("Save %", Lg, "SVpct", "Vartsargs", lambda v: f"{v:.1f}%", True, min_v),
                            lideru_karte("Goals against average (GAA)", Lg, "GAA", "Vartsargs", lambda v: f"{v:.2f}", False, min_v),
                            lideru_karte("Win", Lg, "W", "Vartsargs", vesels),
                            lideru_karte("Shots saved", Lg, "SV", "Vartsargs", vesels)]
                st.markdown('<p class="ld-h">Vārtsargi</p><div class="kpi-grid">' + "".join(x for x in kartes_g if x) + "</div>", unsafe_allow_html=True)

    with t_par:                                           # komandas informācija
        lok = (lokacijas.LOKACIJAS.get(kom, {}) if lokacijas is not None else {})
        konf, div = KOMANDU_DIVIZIJAS.get(kom, ("", ""))
        tz_t = ""
        if lok.get("tz"):
            try:
                from zoneinfo import ZoneInfo
                tagad_ = datetime.datetime.now(datetime.timezone.utc)
                st_ = (tagad_.astimezone(ZoneInfo(lok["tz"])).utcoffset() - tagad_.astimezone(da.LV_TZ).utcoffset()).total_seconds() / 3600
                tz_t = f"{st_:+g} h pret Rīgu"
            except Exception:
                pass
        km = da.kopsavilkums(tdf, "Mājās").iloc[0] if not tdf[tdf["majas"] == 1].empty else None
        kv = da.kopsavilkums(tdf, "Izbraukumā").iloc[0] if not tdf[tdf["majas"] == 0].empty else None
        bil = lambda k: f"{int(k['W'])}-{int(k['L'])}-{int(k['OTL'])}" if k is not None else "–"     # noqa: E731
        info = [("Nosaukums", da.pilns_nosaukums(kom)), ("Abbreviation", kom), ("Conference", konf), ("Division", div),
                ("City", ", ".join(T(x) for x in (lok.get("pilseta"), lok.get("valsts")) if x)), ("Arena", lok.get("arena", "")),
                ("Time zone", tz_t), ("Games played this season", f"{int(kop['GP'])} spēles"),
                ("Home record", bil(km)), ("Away record", bil(kv))]
        st.markdown('<div class="ki">' + "".join(f'<div class="ki-r"><span>{e(l)}</span><b>{e(str(v))}</b></div>' for l, v in info if v) + "</div>",
                    unsafe_allow_html=True)


    with t_sp:                                            # aizvadītās spēles: 5 → "Ielādēt vēl" (+5) → "Visas"
        with st.container(key="frinda_kom_sp"):
            vieta_sp = sledzis("Spēles", ["Mājās", "Izbraukumā"], "Visas", key="kom_sp_vieta")
        sk_key = f"kom_sp_n_{kom}_{vieta_sp}"
        n_rad = st.session_state.get(sk_key, 10)
        visas = tdf.sort_values(["datums", "game_id"]).iloc[::-1]
        if vieta_sp == "Mājās":
            visas = visas[visas["majas"] == 1]
        elif vieta_sp == "Izbraukumā":
            visas = visas[visas["majas"] == 0]
        sak = dict(zip(RAW["game_id"], RAW["sakums_lv"])) if "sakums_lv" in RAW.columns else {}
        rindas = ""
        for r in visas.head(n_rad).itertuples():
            bg = da.beigu_etikete(r.beigas)
            u = rez_kods(r.rez, r.beigas)
            s_ = sak.get(r.game_id)
            dat = dt_html(s_, r.datums)
            rindas += (f'<div class="ks-r"><span class="ks-d">{dat}</span>'
                       f'<span class="ks-o"><span class="ks-v">{"vs" if r.majas == 1 else "@"}</span><img src="{e(da.logo_url(r.pretinieks))}" alt="">{e(da.pilns_nosaukums(r.pretinieks))}</span>'
                       f'<a class="ks-s" href="{e(speles_saite(r.game_id))}" target="_blank" rel="noopener" title="Atvērt spēles protokolu">{int(r.g_tot)}:{int(r.z_tot)}{(" " + bg) if bg else ""}</a>'
                       f'<span class="ks-z">{rez_zime(u)}</span>'
                       f'<span class="ks-m">metieni {int(r.sog_tot) if pd.notna(r.sog_tot) else "–"}:{int(r.sog_pret) if pd.notna(r.sog_pret) else "–"}</span></div>')
        st.markdown(f'<div class="ks">{rindas}</div><div class="ks-c">Parādītas {min(n_rad, len(visas))} no {len(visas)} spēlēm</div>', unsafe_allow_html=True)
        if n_rad < len(visas):
            with st.container(key="pgr_kom_sp"):
                st.button("Load more", key=f"kom_sp_vel_{kom}", on_click=lambda: st.session_state.__setitem__(sk_key, n_rad + 10))
                if n_rad > 10:
                    st.button("Visas", key=f"kom_sp_visas_{kom}", on_click=lambda: st.session_state.__setitem__(sk_key, len(visas)))

    with t_nak:                                           # nākamās spēles: tīrs saraksts (pretinieks = saite uz salīdzinājumu)
        st.markdown('<div class="kt-h2">Upcoming games</div>', unsafe_allow_html=True)
        nak = da.nakamas_speles(KAL, 10, komanda=kom) if KAL is not None else None
        if nak is not None and not nak.empty:
            rn = ""
            for s_ in nak.itertuples():
                maj = s_.majas_komanda == kom
                pret = s_.viesu_komanda if maj else s_.majas_komanda
                href_ = e(iekseja_saite("compare", teams=f"{s_.majas_komanda}-{s_.viesu_komanda}"))
                lok_ = lokacijas.LOKACIJAS.get(s_.majas_komanda, {}) if lokacijas is not None else {}      # spēles vieta = mājinieku arēna
                rn += (f'<div class="ks-r"><span class="ks-d">{dt_html(s_.sakums_lv, s_.datums_lv)}</span>'
                       f'<a class="ks-o kn-a" href="{href_}" target="_blank" rel="noopener" title="Salīdzināt komandas"><span class="ks-v">{"vs" if maj else "@"}</span>'
                       f'<img src="{e(da.logo_url(pret))}" alt="">{e(da.pilns_nosaukums(pret))}</a>'
                       f'<span class="ks-vieta">{e(", ".join(T(x) for x in (lok_.get("arena"), lok_.get("pilseta")) if x))}</span></div>')
            st.markdown(f'<div class="ks">{rn}</div>', unsafe_allow_html=True)
        else:
            st.info("No upcoming games found in the schedule.")

    with t_dz:                                            # padziļinātā statistika: visa pieejamā informācija tabulā ar atlasēm
        with st.container(key="frinda_kdz"):
            scope = sledzis("Spēles", ["Mājās", "Izbraukumā"], "Visas", key="kdz_s")
            logs = sledzis("Period", ["Pēdējās 5", "Pēdējās 10"], "Visa sezona", key="kdz_n")
        n = LOGI[logs]
        L = da.kopsavilkums(DF, scope, n)
        sub_ = da.filtret(DF, scope, n)
        extra = sub_.groupby("komanda")[["hits", "blocked", "giveaways", "takeaways", "fo_pct"]].mean() if not sub_.empty else pd.DataFrame()
        L = L.join(extra, how="left") if not L.empty else L
        try:
            gx_ = komandu_xg(sub_)
            if not L.empty and not gx_.empty:
                L = L.join(gx_[["xGF_sp", "xGA_sp", "xG_pct"]], how="left")
        except Exception:
            pass
        if L.empty or kom not in L.index:
            st.info("No data for this view.")
        else:
            nL = len(L)
            st.markdown(f'<div class="dz-leg">Komandas vērtība · līgas vidējais · vieta starp {nL} komandām '
                        f'(<span class="kpi-r ok">zaļa</span> = labākā ceturtdaļa, <span class="kpi-r slikti">sarkana</span> = sliktākā)</div>',
                        unsafe_allow_html=True)
            kartes_dz = ""
            for grupa, metr in KOMANDAS_DZ_GRUPAS:
                rr = ""
                for lbl, k, dec, augsts in metr:
                    if k not in L.columns:
                        continue
                    v = L.loc[kom, k]
                    vid = L[k].mean()
                    r_ = vieta(k, augsts, L) if augsts is not None else None
                    kl = "" if r_ is None else ("ok" if r_ <= nL // 4 else ("slikti" if r_ > nL - nL // 4 else ""))
                    rr += (f'<div class="dz-r"><span class="dz-l">{e(lbl)}</span><b class="dz-v">{"–" if pd.isna(v) else _sk(v, dec)}</b>'
                           f'<span class="dz-a">{"" if pd.isna(vid) else "līgā " + _sk(vid, max(dec, 1))}</span>'
                           f'<span class="dz-p">{("<span class=" + chr(34) + "kpi-r " + kl + chr(34) + ">" + str(r_) + ".</span>") if r_ else ""}</span></div>')
                if rr:
                    kartes_dz += f'<div class="dz-k"><div class="dz-h">{e(grupa)}</div>{rr}</div>'
            st.markdown(f'<div class="dz-g">{kartes_dz}</div>', unsafe_allow_html=True)
