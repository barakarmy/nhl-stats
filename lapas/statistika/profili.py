# NHL stats – lapas/statistika/profili.py: spēlētāja / vārtsarga / tiesneša kartītes un meklētājs.
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

# ============================================================================
# PROFILI: SPĒLĒTĀJS / VĀRTSARGS / TIESNESIS + MEKLĒTĀJS (kopš v1.1.67; teksti jau angliski – kods pamazām pāriet uz angļu valodu)
# ============================================================================
TRAUMA_EN = {"INJURY_RESERVE": "Injured reserve", "OUT": "Out", "DAY_TO_DAY": "Day-to-day", "SUSPENSION": "Suspended"}
TRAUMA_IS = {"INJURY_RESERVE": "IR", "OUT": "OUT", "DAY_TO_DAY": "DTD", "SUSPENSION": "SUSP"}     # (v1.1.99) īsā zīme tabulās (pilnais – title)


@st.cache_data(show_spinner=False, max_entries=2)
def traumu_karte(versija):
    """(v1.1.162) {NHL id: ESPN statuss} – traumētie un diskvalificētie (fantasy_espn.csv)."""
    es = da.ielasit_tabulu("fantasy_espn")
    if es is None or es.empty or "trauma" not in es.columns:
        return {}
    es = es[pd.to_numeric(es["playerId"], errors="coerce").notna() & es["trauma"].isin(list(TRAUMA_IS))]
    return {int(p): str(t) for p, t in zip(es["playerId"], es["trauma"])}



@st.cache_data(show_spinner=False, max_entries=4)
def _pf_fails_kess(cels, laiks):
    try:
        return pd.read_csv(cels) if os.path.exists(cels) else None
    except Exception:
        return None


def _pf_fails(nos, versija=None):
    """Papildu CSV no sezonas mapes (fantasy_espn.csv, fantasy_advanced.csv, onice.csv) vai None. (v1.1.162) Pārlasa tikai, kad mainās pats fails."""
    p_ = da.DATU_MAPE / nos
    return _pf_fails_kess(str(p_), os.path.getmtime(p_) if p_.exists() else 0)


def nav_saite(veids, k, teksts, cls=""):
    """Saite uz profilu / komandu. Skripts (navIet) to atver tajā pašā cilnē bez pārlādes; bez skripta – jaunā cilnē."""
    e = _html.escape
    if veids in ("p", "g"):
        href = iekseja_saite("player", id=k)
    elif veids == "r":
        href = iekseja_saite("referee", n=k)
    elif veids == "c":
        href = iekseja_saite("compare", teams=k)
    else:
        href = iekseja_saite("team", team=k)
    return (f'<a class="nav-a {cls or "nv"}" data-nav="{e(veids)}:{e(str(k))}" href="{e(href)}" target="_blank" rel="noopener">'
            f'{e(teksts)}</a>')


# ---------------------------------------------------------------- kopīgi profila elementi
def _pf_sk(v, f="{:.0f}"):
    return "–" if v is None or (isinstance(v, float) and not np.isfinite(v)) or pd.isna(v) else f.format(v)


def _pf_mmss(minutes):
    if minutes is None or pd.isna(minutes):
        return "–"
    s_ = int(round(float(minutes) * 60))
    return f"{s_ // 60}:{s_ % 60:02d}"


@st.cache_data(show_spinner=False, max_entries=3)
def _pf_metieni_kess(versija, dala):
    """(v1.1.181) Visi neblokētie metieni ar xG, arī papildlaikā un tukšos vārtos (bez metienu sērijas) – tā spēlētāja xG skaita TV un vairums citu lapu.
    None – xG modelis vēl ir vecais (bez tukšo vārtu koeficientiem); tad lapa rāda tikai pamatlaiku, kā līdz šim."""
    try:
        import xg as xgm
        m, mod = ielasit_papildu("metieni", versija), xgm.ielasit_modeli()
        tuksi = xgm.tuksu_xg(m, mod)
    except Exception:
        return None
    if tuksi is None:
        return None
    x = pd.DataFrame({"metejs": pd.to_numeric(m["metejs"], errors="coerce"), "varti": pd.to_numeric(m["varti"], errors="coerce").fillna(0),
                      "xg": xgm.xg_varbutibas(m, mod).fillna(tuksi), "tuksi": tuksi.notna(), "x": m["x"], "y": m["y"]})
    x["bistams"] = ((x["xg"] >= XG_BISTAMS) & ~x["tuksi"]).astype(int)
    return x[x["xg"].notna() & x["metejs"].notna()]


def _pf_nak(kom, n=5):
    """Komandas nākamās spēles: [(laiks, pretinieks, mājās?)]."""
    x = da.nakamas_speles(KAL, 40, komanda=kom) if KAL is not None else None
    if x is None or x.empty:
        return []
    x = x[x["sakums_lv"] > pd.Timestamp.now(tz=da.LV_TZ) - pd.Timedelta(hours=3)].head(n)
    return [(r.sakums_lv, r.viesu_komanda if r.majas_komanda == kom else r.majas_komanda, r.majas_komanda == kom) for r in x.itertuples()]


def _pf_hero(pid, vards, kom, augsa, apraksts, cipi, foto=True):
    e = _html.escape
    vv = str(vards).split(" ", 1)
    pirmais, uzv = (vv[0], vv[1]) if len(vv) > 1 else ("", vv[0])
    f_ = ""
    if foto and pid is not None:
        sod = da.sodien_lv()
        sez = sod.year if sod.month >= 9 else sod.year - 1
        f_ = f'<div class="pf-foto" style="background-image:url(\'https://assets.nhle.com/mugs/nhl/{sez}{sez + 1}/{e(kom)}/{int(pid)}.png\')"></div>'
    elif not foto:
        f_ = ('<div class="pf-foto pf-ik"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
              'stroke-linejoin="round"><path d="M8 3h8l1 4-5 3-5-3z"/><path d="M7 7v13h10V7"/><path d="M10 11h4M10 15h4"/></svg></div>')
    lg = (f'<img class="pf-bg" src="{e(da.logo_url(kom))}" alt="">' if kom else "")
    km = (f'<span class="pf-km">{nav_saite("t", kom, da.pilns_nosaukums(kom))}</span>' if kom else "")
    pv = ("<span>" + e(pirmais) + "</span>") if pirmais else ""
    img_ = ('<img src="' + e(da.logo_url(kom)) + '" alt="">') if kom else ""
    return (f'<div class="pf-hero">{lg}{f_}<div class="pf-ti"><div class="pf-u">{e(augsa)}</div>'
            f'<div class="pf-v">{pv}<b>{e(uzv)}</b></div>'
            f'<div class="pf-m">{img_}{km}<span>{e(apraksts)}</span></div>'
            f'<div class="pf-cipi">{"".join(cipi)}</div></div></div>')


def _pf_cips(teksts, cls=""):
    return f'<span class="pf-c {cls}">{_html.escape(teksts)}</span>'


def _pf_nak_cips(kom):
    n_ = _pf_nak(kom, 1)
    if not n_:
        return []
    t_, o_, maj = n_[0]
    return [_pf_cips(f"Next: {'vs' if maj else '@'} {o_} · {pd.Timestamp(t_).strftime('%a %b %d, %H:%M')}", "nak")]


def _pf_sekcija(virsraksts, apraksts=""):
    e = _html.escape
    st.markdown(f'<div class="pf-h"><b>{e(virsraksts)}</b>{"<span>" + e(apraksts) + "</span>" if apraksts else ""}</div>',
                unsafe_allow_html=True)


def _pf_rezs(game_id, kom):
    """Komandas rezultāts spēlē: 'W 4–2 OT' / 'L 1–3'."""
    x = DF[(DF["game_id"] == game_id) & (DF["komanda"] == kom)]
    if x.empty:
        return ""
    r = x.iloc[0]
    g_, z_ = int(r["g_tot"]), int(r["z_tot"])
    b_ = str(r["beigas"]) if str(r["beigas"]) in ("OT", "SO") else ""
    return f"{'W' if g_ > z_ else 'L'} {g_}–{z_}{(' ' + b_) if b_ else ''}"


def _pf_josla(nos, vert, pct, txt_pct=None):
    """Rinda ar procentiles joslu (0–100) pret līgu."""
    e = _html.escape
    if pct is None or pd.isna(pct):
        return ""
    kr = "aug" if pct >= 67 else ("zem" if pct < 34 else "vid")
    return (f'<div class="pf-j"><span class="pf-jn">{e(nos)}</span><span class="pf-jv">{e(vert)}</span>'
            f'<span class="pf-jb"><i class="{kr}" style="width:{max(3, pct):.0f}%"></i></span>'
            f'<span class="pf-jp">{e(txt_pct or f"{pct:.0f}")}</span></div>')


def _pf_pct(serija, vert, augsts=True):
    s_ = pd.Series(serija).dropna()
    if s_.empty or vert is None or pd.isna(vert):
        return None
    p_ = (s_ < vert).mean() * 100 + (s_ == vert).mean() * 50
    return p_ if augsts else 100 - p_


def _pf_nak_html(kom):
    e = _html.escape
    nn = _pf_nak(kom, 5)
    if not nn:
        return ""
    def _a(t_, o_, maj):
        pr_ = f"{kom}-{o_}" if maj else f"{o_}-{kom}"                    # mājinieki pa kreisi
        return (f'<a class="nav-a pf-nk" data-nav="c:{e(pr_)}" href="{e(iekseja_saite("compare", teams=pr_))}" target="_blank" rel="noopener" '
                f'title="Compare {e(pr_.replace("-", " vs "))}"><small>{e(pd.Timestamp(t_).strftime("%a %b %d"))}</small><img src="{e(da.logo_url(o_))}" alt="">'
                f'<b>{"vs" if maj else "@"} {e(o_)}</b><small>{e(pd.Timestamp(t_).strftime("%H:%M"))}</small><i class="pf-cmp">Compare ⇄</i></a>')
    return '<div class="pf-nak">' + "".join(_a(t_, o_, maj) for t_, o_, maj in nn) + "</div>"


def _pf_ripa_svg(sh):
    """Uzbrukuma zonas karte: metieni (pelēki, izmērs = xG) un vārti (dzelteni). NHL koordinātas → viena puse (x ≥ 0)."""
    if sh is None or sh.empty or "x" not in sh.columns:
        return ""
    x = pd.to_numeric(sh["x"], errors="coerce")
    y = pd.to_numeric(sh["y"], errors="coerce")
    ok_ = x.notna() & y.notna()
    x, y, xg_, gv = x[ok_], y[ok_], sh.loc[ok_, "xg"].astype(float), sh.loc[ok_, "varti"].astype(float)
    flip = x < 0
    x = x.where(~flip, -x)
    y = y.where(~flip, -y)
    pts = []
    for xx, yy, q, gg in sorted(zip(x, y, xg_, gv), key=lambda z_: z_[3]):
        X, Y = min(99.0, max(0.0, xx)), min(84.5, max(0.5, 42.5 - yy))
        r_ = 0.9 + 3.2 * min(0.6, q)
        pts.append(f'<circle cx="{X:.1f}" cy="{Y:.1f}" r="{r_:.2f}" class="{"g" if gg > 0 else "m"}"/>')
    rink = ('<path class="rk" d="M0 0.5 H72 A28 28 0 0 1 99.5 28.5 V56.5 A28 28 0 0 1 72 84.5 H0"/>'
            '<line class="bl" x1="25" y1="0.5" x2="25" y2="84.5"/><line class="gl" x1="89" y1="3" x2="89" y2="82"/>'
            '<path class="cr" d="M89 38.5 A6 6 0 0 0 89 46.5"/><rect class="nt" x="89" y="39.5" width="3.3" height="6" rx=".8"/>'
            '<circle class="fc" cx="69" cy="20.5" r="15"/><circle class="fc" cx="69" cy="64.5" r="15"/>'
            '<circle class="fd" cx="69" cy="20.5" r=".9"/><circle class="fd" cx="69" cy="64.5" r=".9"/>')
    return f'<svg class="pf-ripa" viewBox="-1 0 101.5 85" role="img" aria-label="Shot map">{rink}{"".join(pts)}</svg>'


def _pf_tabula(df, **kw):
    rtabula(df, hide_index=True, width="stretch", kartot=False, **kw)


def _pf_karte(atsl):
    return st.container(key=f"karte_pf_{atsl}")


# ---------------------------------------------------------------- spēlētājs
def _profils_tukss():
    """(v1.1.99) Spēlētāja lapa bez ?id: meklēšanas poga + "Hot right now" (punkti pēdējās 10 dienās) un sezonas līderi."""
    e = _html.escape
    sk = ielasit_papildu("speletaji", VERSIJA)
    if sk is None or sk.empty:
        return
    st.markdown('<button class="pf-mekl" type="button">'
                '<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round">'
                '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg> Search players</button>', unsafe_allow_html=True)
    d_ = pd.to_datetime(sk["datums"])
    pedejas = sk[d_ >= d_.max() - pd.Timedelta(days=10)]

    def _saraksts(df, n=10):
        g = (df.groupby("playerId").agg(v=("vards", "last"), t=("team", "last"), gp=("game_id", "nunique"), g=("goals", "sum"),
                                         p=("points", "sum")).sort_values(["p", "g"], ascending=False).head(n))
        return "".join(f'<div class="pf-hr">{nav_saite("p", int(pid), r.v)}<small>{e(str(r.t))} · {int(r.gp)} GP</small>'
                       f'<b>{int(r.p)} P</b></div>' for pid, r in g.iterrows())
    st.markdown('<style>.pf-mekl{display:inline-flex;align-items:center;gap:8px;padding:9px 16px;border-radius:12px;cursor:pointer;'
                'border:1px solid var(--d-b, rgba(127,127,127,.3));background:var(--d-k, transparent);color:var(--d-t, inherit);font:700 14px Inter,sans-serif;margin:4px 0 14px}'
                '.pf-hg{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px}'
                '.pf-hk{border:1px solid var(--d-b, rgba(127,127,127,.25));border-radius:16px;padding:12px 14px}'
                '.pf-hk h4{margin:0 0 8px;font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--d-d)}'
                '.pf-hr{display:grid;grid-template-columns:minmax(0,1fr) auto auto;gap:10px;align-items:center;padding:6px 0;'
                'border-top:1px solid var(--d-b, rgba(127,127,127,.15))}.pf-hr:first-of-type{border-top:0}'
                '.pf-hr a{font-weight:700;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;justify-self:start;max-width:100%}.pf-hr small{color:var(--d-d);font-size:12px}'
                '.pf-hr b{font-variant-numeric:tabular-nums}</style>'
                f'<div class="pf-hg"><div class="pf-hk"><h4>Hot right now · last 10 days</h4>{_saraksts(pedejas)}</div>'
                f'<div class="pf-hk"><h4>Season points leaders</h4>{_saraksts(sk)}</div></div>', unsafe_allow_html=True)


def lapa_profils():
    q_ = st.query_params.get("id")
    try:
        pid = int(q_)
    except (TypeError, ValueError):
        pid = None
    if pid is None:
        st.markdown(lapas_galva("Players", "Player card", "Search any player with the magnifier at the top, or pick one below"),
                    unsafe_allow_html=True)
        _profils_tukss()
        return
    vg = ielasit_papildu("vartsargi", VERSIJA)
    if vg is not None and not vg.empty:
        gv_ = vg[vg["playerId"] == pid]
        st.session_state["_pf_vartsargs"] = ir_v = bool(not gv_.empty and (gv_["toi"].map(da.toi_minutes) > 0).any())      # (v1.1.162) cilnei Player stats
        if ir_v:
            _profils_vartsargs(pid, vg)
            return
    sk = ielasit_papildu("speletaji", VERSIJA)
    if sk is None or sk.empty or not (sk["playerId"] == pid).any():
        st.markdown(lapas_galva("Players", "Player card", ""), unsafe_allow_html=True)
        st.info("This player has no games in this season's data.")
        return
    _profils_speletajs(pid, sk)


def _pf_espn(pid):
    es = _pf_fails("fantasy_espn.csv", VERSIJA)
    if es is None or es.empty or "playerId" not in es.columns:
        return None
    r = es[es["playerId"] == pid]
    return None if r.empty else r.sort_values("datums").iloc[-1]


def _pf_espn_cipi(pid):
    r = _pf_espn(pid)
    if r is None:
        return []
    c_ = []
    tr = str(r.get("trauma") or "")
    if tr and tr != "ACTIVE":
        c_.append(_pf_cips(TRAUMA_EN.get(tr, tr.replace("_", " ").capitalize()), "trauma"))
    if pd.notna(r.get("rostered")):
        c_.append(_pf_cips(f"{float(r['rostered']):.1f}% rostered (ESPN)", "rost"))
    return c_


def _profils_speletajs(pid, sk):  # noqa: C901
    e = _html.escape
    g = sk[sk["playerId"] == pid].copy()
    g["tm"] = pd.to_numeric(g["toi"].map(da.toi_minutes), errors="coerce")
    g = g.sort_values(["datums", "game_id"])
    r0 = g.iloc[-1]
    vards, kom, poz = str(r0["vards"]), str(r0["team"]), str(r0["pozicija"])
    num = r0.get("numurs")
    GP = int(g["game_id"].nunique())
    G, A, P = int(g["goals"].sum()), int(g["assists"].sum()), int(g["points"].sum())
    SOG, PM, PIM = int(g["sog"].sum()), int(g["plusMinus"].sum()), int(g["pim"].sum())
    HIT, BLK, PPG = int(g["hits"].sum()), int(g["blockedShots"].sum()), int(g["powerPlayGoals"].sum())
    GV, TK = int(g["giveaways"].sum()), int(g["takeaways"].sum())
    toi = g["tm"].mean()
    sh_pct = G / SOG * 100 if SOG else None
    # sērija: spēles pēc kārtas ar punktu (no jaunākās)
    ser = 0
    for v_ in g["points"].to_numpy()[::-1]:
        if v_ <= 0:
            break
        ser += 1
    cipi = []
    if pd.notna(num):
        cipi.append(_pf_cips(f"#{int(num)}", "num"))
    cipi += _pf_espn_cipi(pid)
    if ser >= 3:
        cipi.append(_pf_cips(f"{ser}-game point streak", "ser"))
    cipi += _pf_nak_cips(kom)
    st.markdown(_pf_hero(pid, vards, kom, f"Player card · {POZ_EN.get(poz, poz)}", f"{GP} games this season", cipi), unsafe_allow_html=True)

    p10 = g.tail(10)
    kk = [kpi_kartite("Points", f'<span class="s">{P}</span>', f"{P / GP:.2f} per game · {G} G + {A} A",
                      likne=likne_svg(list(p10["points"].cumsum()))),
          kpi_kartite("Goals", f'<span class="s">{G}</span>', f"Shooting {_pf_sk(sh_pct, '{:.1f}')}% · PP goals {PPG}"),
          kpi_kartite("Shots on goal", f'<span class="s">{SOG}</span>', f"{SOG / GP:.1f} per game",
                      likne=likne_svg(list(p10["sog"]), "#a78bfa")),
          kpi_kartite("Ice time", f'<span class="s">{_pf_mmss(toi)}</span>', "average per game",
                      likne=likne_svg(list(p10["tm"]), "#34d399"))]
    st.markdown(f'<div class="kk-r">{"".join(kk)}</div>', unsafe_allow_html=True)

    # visi rādītāji
    fo = pd.to_numeric(g["faceoffWinningPctg"], errors="coerce")
    fo = fo[fo > 0].mean() * 100 if poz == "C" and (fo > 0).any() else None
    sif = [("Games", GP), ("Goals", G), ("Assists", A), ("Points", P), ("+/-", f"{PM:+d}"), ("PIM", PIM),
           ("Shots", SOG), ("Shooting %", _pf_sk(sh_pct, "{:.1f}")), ("PP goals", PPG), ("Hits", HIT), ("Blocks", BLK),
           ("Giveaways", GV), ("Takeaways", TK), ("Shifts / game", _pf_sk(g["shifts"].mean(), "{:.1f}")),
           ("Points / 60", _pf_sk(P / (g["tm"].sum() / 60) if g["tm"].sum() else None, "{:.2f}"))]
    if fo is not None:
        sif.append(("Faceoff %", f"{fo:.1f}"))
    with _pf_karte("visi"):
        _pf_sekcija("Season totals", "regular season games in the app's data")
        st.markdown('<div class="pf-grid">' + "".join(f'<div><small>{e(a_)}</small><b>{e(str(b_))}</b></div>' for a_, b_ in sif) + "</div>",
                    unsafe_allow_html=True)

    # pret līgu (procentiles tajā pašā pozīciju grupā, ≥ 10 spēles)
    L = da.speletaju_lideri(sk)
    if not L.empty:
        grupa = L[(L["GP"] >= 10) & ((L["Poz"] == "D") if poz == "D" else (L["Poz"] != "D"))].copy()
        for k_ in ("G", "A", "SOG", "HIT", "BLK"):
            grupa[k_ + "_sp"] = grupa[k_] / grupa["GP"]
        rr = [("Points / game", f"{P / GP:.2f}", _pf_pct(grupa["P_sp"], P / GP)),
              ("Goals / game", f"{G / GP:.2f}", _pf_pct(grupa["G_sp"], G / GP)),
              ("Assists / game", f"{A / GP:.2f}", _pf_pct(grupa["A_sp"], A / GP)),
              ("Shots / game", f"{SOG / GP:.1f}", _pf_pct(grupa["SOG_sp"], SOG / GP)),
              ("Ice time", _pf_mmss(toi), _pf_pct(grupa["TOI"], toi)),
              ("Hits / game", f"{HIT / GP:.1f}", _pf_pct(grupa["HIT_sp"], HIT / GP)),
              ("Blocks / game", f"{BLK / GP:.1f}", _pf_pct(grupa["BLK_sp"], BLK / GP)),
              ("Plus / minus", f"{PM:+d}", _pf_pct(grupa["PM"], PM))]
        with _pf_karte("liga"):
            _pf_sekcija("Compared with the league", f"percentile among {'defensemen' if poz == 'D' else 'forwards'} with 10+ games "
                                                    f"({len(grupa)}) · 50 = average")
            st.markdown('<div class="pf-js">' + "".join(_pf_josla(a_, b_, c_) for a_, b_, c_ in rr) + "</div>", unsafe_allow_html=True)

    # veiksme pēc xG + metienu karte
    m, mv = metienu_xg_dati(VERSIJA, SEZ_DALA), _pf_metieni_kess(_statistikas_v() + (da._mt(da.BASE / "xg.py"),), SEZ_DALA)
    shm = m[m["metejs"] == pid] if m is not None else None
    visi = mv[mv["metejs"] == pid] if mv is not None else None               # (v1.1.181) visi metieni; None – vecais xG modelis
    adv = _pf_fails("fantasy_advanced.csv", VERSIJA)
    ar = None
    if adv is not None and not adv.empty and "player_id" in adv.columns:
        a_ = adv[adv["player_id"] == pid]
        ar = None if a_.empty else a_.iloc[0]
    pamatl = ""
    if visi is not None and not visi.empty:
        pg_, px_ = (int(shm["varti"].sum()), float(shm["xg"].sum())) if shm is not None else (0, 0.0)
        if len(visi) > (len(shm) if shm is not None else 0):
            pamatl = (f'<div style="margin:12px 0 2px;font-size:13px;line-height:1.45;color:var(--d-d)">Regulation with a goalie in net (as on the xG page): '
                      f'<b style="color:var(--d-t)">{pg_}</b> goal{"" if pg_ == 1 else "s"}, <b style="color:var(--d-t)">{px_:.1f}</b> expected</div>')
        shm = visi
    if shm is not None and not shm.empty:
        ixg = float(shm["xg"].sum())
        gol = int(shm["varti"].sum())
        dl = gol - ixg
        if dl >= 2 and gol >= 1.3 * max(ixg, 0.1):
            verd, kl = "Running hot – scoring well above his chances; likely to cool off", "karsts"
        elif dl <= -2:
            verd, kl = "Unlucky – scoring below his chances; goals should come", "auksts"
        else:
            verd, kl = "Scoring about as expected", "vid"
        mx = max(gol, ixg, 1)
        with _pf_karte("xg"):
            _pf_sekcija("Luck check · goals vs expected (xG)", "every unblocked shot, with overtime and empty net (no shootout) · our xG model" if visi is not None else
                        "regulation goals on unblocked shots (no empty-net, OT or shootout) · our xG model")
            st.markdown(
                f'<div class="pf-xg"><div class="pf-xgl"><div class="pf-verd {kl}">{e(verd)}</div>'
                f'<div class="pf-bar"><span>Goals</span><i class="g" style="width:{gol / mx * 100:.0f}%"></i><b>{gol}</b></div>'
                f'<div class="pf-bar"><span>Expected</span><i class="x" style="width:{ixg / mx * 100:.0f}%"></i><b>{ixg:.1f}</b></div>{pamatl}'
                f'<div class="pf-grid mini"><div><small>Goals − xG</small><b>{S_minus(f"{dl:+.1f}")}</b></div>'
                f'<div><small>Unblocked shots</small><b>{len(shm)}</b></div>'
                f'<div><small>xG per shot</small><b>{ixg / max(len(shm), 1):.3f}</b></div>'
                f'<div><small>High-danger shots</small><b>{int(shm["bistams"].sum())}</b></div>'
                + (f'<div><small>On-ice PDO</small><b>{float(ar["s_pdo"]):.1f}</b></div>' if ar is not None and pd.notna(ar.get("s_pdo")) else "")
                + f'</div></div><div class="pf-xgr">{_pf_ripa_svg(shm[~shm["tuksi"]] if "tuksi" in shm else shm)}'
                f'<div class="pf-leg"><span><i class="g"></i>Goal</span><span><i class="m"></i>Shot · size = xG</span>{"<span>empty-net shots not shown</span>" if "tuksi" in shm and shm["tuksi"].any() else ""}</div></div></div>',
                unsafe_allow_html=True)

    # padziļinātie (sezona / 30 / 14 dienas)
    if ar is not None:
        def _a(pref, k_, f_="{:.2f}"):
            v_ = ar.get(f"{pref}_{k_}")
            return _pf_sk(float(v_) if v_ is not None and pd.notna(v_) else None, f_)
        rinda = [("Games", "gp", "{:.0f}"), ("Points", "pts", "{:.0f}"), ("Power-play points", "ppp", "{:.0f}"),
                 ("Ice time / game", "toi_gp", "{:.1f}"), ("Shots / 60", "sog60", "{:.1f}"), ("ixG / 60", "ixg60", "{:.2f}"),
                 ("High-danger chances / 60", "ihdcf60", "{:.1f}"), ("Goals − ixG", "g_ixg", "{:+.1f}"),
                 ("On-ice xGF %", "xgf_pct", "{:.1f}"), ("On-ice Corsi %", "cf_pct", "{:.1f}"), ("On-ice PDO", "pdo", "{:.1f}")]
        tab = pd.DataFrame({"Stat": [a_ for a_, _, _ in rinda], "Season": [_a("s", k_, f_) for _, k_, f_ in rinda],
                            "Last 30 days": [_a("l30", k_, f_) for _, k_, f_ in rinda],
                            "Last 14 days": [_a("l14", k_, f_) for _, k_, f_ in rinda]})
        with _pf_karte("adv"):
            _pf_sekcija("Advanced", f"all situations · data through {ar.get('stats_through', '')}")
            _pf_tabula(tab, paskaidr={"Stat": "ixG = expected goals from his own shots · xGF % / Corsi % = share of expected goals / shot "
                                              "attempts for his team while he is on the ice · PDO = on-ice shooting % + save % (100 = average; "
                                              "far above usually drops)"})

    # spēļu žurnāls
    gl = g.sort_values(["datums", "game_id"], ascending=False).head(10)
    log = pd.DataFrame({
        "Date": [pd.Timestamp(d_).strftime("%b %d") for d_ in gl["datums"]],
        "Opponent": [("vs " if ha == "home" else "@ ") + _pf_pretinieks(gid, kom) for gid, ha in zip(gl["game_id"], gl["home_away"])],
        "Result": [_pf_rezs(gid, kom) for gid in gl["game_id"]],
        "G": gl["goals"].astype(int), "A": gl["assists"].astype(int), "P": gl["points"].astype(int),
        "+/-": [f"{int(v_):+d}" for v_ in gl["plusMinus"]], "SOG": gl["sog"].astype(int), "HIT": gl["hits"].astype(int),
        "BLK": gl["blockedShots"].astype(int), "PIM": gl["pim"].astype(int), "TOI": [_pf_mmss(v_) for v_ in gl["tm"]]})
    with _pf_karte("log"):
        _pf_sekcija("Last 10 games", "newest first")
        _pf_tabula(log)

    # mājās / izbraukumā / pēdējās 10
    def _split(x, nos):
        n_ = int(x["game_id"].nunique())
        if not n_:
            return None
        return {"Split": nos, "GP": n_, "G": int(x["goals"].sum()), "A": int(x["assists"].sum()), "P": int(x["points"].sum()),
                "P/GP": f"{x['points'].sum() / n_:.2f}", "SOG/GP": f"{x['sog'].sum() / n_:.1f}", "TOI": _pf_mmss(x["tm"].mean())}
    sp_ = [s_ for s_ in (_split(g, "Season"), _split(g[g["home_away"] == "home"], "Home"), _split(g[g["home_away"] == "away"], "Away"),
                         _split(g.tail(10), "Last 10"), _split(g.tail(5), "Last 5")) if s_]
    with _pf_karte("split"):
        _pf_sekcija("Splits")
        _pf_tabula(pd.DataFrame(sp_))
    nk = _pf_nak_html(kom)
    if nk:
        with _pf_karte("nak"):
            _pf_sekcija("Upcoming games", da.pilns_nosaukums(kom))
            st.markdown(nk, unsafe_allow_html=True)


def S_minus(s_):
    return str(s_).replace("-", "−")


@st.cache_data(show_spinner=False, max_entries=2)
def _pf_pretinieki(versija):
    df_ = globals().get("DF_VISS")                          # (v1.1.160) visas sezonas spēles (RS un PO): kešs nav atkarīgs no RS / PO pārslēdzēja
    df_ = DF if df_ is None else df_
    return {(int(r.game_id), str(r.komanda)): str(r.pretinieks) for r in df_[["game_id", "komanda", "pretinieks"]].itertuples()}


def _pf_pretinieks(gid, kom):
    return _pf_pretinieki(_statistikas_v()).get((int(gid), str(kom)), "?")


# ---------------------------------------------------------------- vārtsargs
def _sv_dala(serija):
    """'13/14' kolonna → (atvairīti, metieni) kopā."""
    a_ = b_ = 0
    for v_ in serija.astype(str):
        if "/" in v_:
            x_, y_ = v_.split("/", 1)
            try:
                a_ += int(x_)
                b_ += int(y_)
            except ValueError:
                pass
    return a_, b_


def _profils_vartsargs(pid, vg):  # noqa: C901
    e = _html.escape
    v = vg.copy()
    v["tm"] = pd.to_numeric(v["toi"].map(da.toi_minutes), errors="coerce")
    v = v[v["tm"] > 0]
    g = v[v["playerId"] == pid].sort_values(["datums", "game_id"])
    r0 = g.iloc[-1]
    vards, kom = str(r0["vards"]), str(r0["team"])
    GP = int(g["game_id"].nunique())
    GS = int(g["starter"].astype(str).str.lower().eq("true").sum())
    dec = g["decision"].astype(str)
    W, L, OT = int((dec == "W").sum()), int((dec == "L").sum()), int((dec == "O").sum())
    SA, SV, GA = int(g["shotsAgainst"].sum()), int(g["saves"].sum()), int(g["goalsAgainst"].sum())
    svp = SV / SA * 100 if SA else None
    gaa = GA * 60 / g["tm"].sum() if g["tm"].sum() else None
    so = int(((g["goalsAgainst"] == 0) & (g["tm"] >= 59) & dec.isin(["W", "O"])).sum())      # (v1.1.160) arī 0–1 metienu sērijā (kā NHL)
    lg = da.vartsargu_lideri(v)
    lg_sv = float(lg["SV"].sum() / lg["SA"].sum() * 100) if not lg.empty and lg["SA"].sum() else None
    m = metienu_xg_dati(VERSIJA, SEZ_DALA)
    shp = m[m["vartsargs"] == pid] if m is not None else None
    gsax = float(shp["xg"].sum() - shp["varti"].sum()) if shp is not None and not shp.empty else None
    # starta daļa: komandas pēdējās 10 spēles
    kom_sp = v[v["team"] == kom].sort_values(["datums", "game_id"])
    ped = kom_sp["game_id"].drop_duplicates().tail(10)
    sak = kom_sp[kom_sp["game_id"].isin(ped) & kom_sp["starter"].astype(str).str.lower().eq("true")]
    sak_n = int((sak["playerId"] == pid).sum())
    cipi = []
    if pd.notna(r0.get("numurs")):
        cipi.append(_pf_cips(f"#{int(r0['numurs'])}", "num"))
    cipi += _pf_espn_cipi(pid)
    cipi.append(_pf_cips(f"Started {sak_n} of team's last {len(ped)}", "ser" if sak_n >= 6 else ""))
    cipi += _pf_nak_cips(kom)
    st.markdown(_pf_hero(pid, vards, kom, "Goalie card", f"{GP} games · {W}-{L}-{OT}", cipi), unsafe_allow_html=True)

    g10 = g.tail(10)
    sv10 = [(s_ / a_ * 100) if a_ else None for s_, a_ in zip(g10["saves"], g10["shotsAgainst"])]
    kk = [kpi_kartite("Save %", f'<span class="s">{_pf_sk(svp, "{:.1f}")}</span>', f"league {_pf_sk(lg_sv, '{:.1f}')}",
                      likne=likne_svg([x_ for x_ in sv10 if x_ is not None], "#22d3ee")),
          kpi_kartite("Goals against avg", f'<span class="s">{_pf_sk(gaa, "{:.2f}")}</span>', f"{GA} goals against in {GP} games"),
          kpi_kartite("Record", f'<span class="s">{W}-{L}-{OT}</span>', f"{GS} starts · {so} shutouts"),
          kpi_kartite("Saved above expected", f'<span class="s">{S_minus(_pf_sk(gsax, "{:+.1f}"))}</span>',
                      "GSAx: expected goals against − goals allowed")]
    st.markdown(f'<div class="kk-r">{"".join(kk)}</div>', unsafe_allow_html=True)

    es_a, es_b = _sv_dala(g["evenStrengthShotsAgainst"])
    pp_a, pp_b = _sv_dala(g["powerPlayShotsAgainst"])
    sh_a, sh_b = _sv_dala(g["shorthandedShotsAgainst"])
    lg_sp = lg.copy()
    if not lg_sp.empty:
        lg_sp = lg_sp[lg_sp["GP"] >= 5]
    qs = int(((g["saves"] / g["shotsAgainst"].where(g["shotsAgainst"] > 0) * 100) >= (lg_sv or 90)).sum())
    sif = [("Games", GP), ("Starts", GS), ("Wins", W), ("Losses", L), ("OT / SO losses", OT), ("Shutouts", so),
           ("Shots against", SA), ("Saves", SV), ("Goals against", GA),
           ("Even-strength SV %", _pf_sk(es_a / es_b * 100 if es_b else None, "{:.1f}")),
           ("Power-play SV %", _pf_sk(pp_a / pp_b * 100 if pp_b else None, "{:.1f}")),
           ("Shorthanded SV %", _pf_sk(sh_a / sh_b * 100 if sh_b else None, "{:.1f}")),
           ("Shots against / game", f"{SA / GP:.1f}"), ("Quality starts", f"{qs} of {GP}"),
           ("Minutes", f"{g['tm'].sum():.0f}")]
    with _pf_karte("visi"):
        _pf_sekcija("Season totals", "quality start = save % at or above league average")
        st.markdown('<div class="pf-grid">' + "".join(f'<div><small>{e(a_)}</small><b>{e(str(b_))}</b></div>' for a_, b_ in sif) + "</div>",
                    unsafe_allow_html=True)

    if not lg_sp.empty:
        gs_map = {}
        if m is not None:
            mm_ = m[m["vartsargs"].notna()].groupby("vartsargs").agg(xga=("xg", "sum"), ga=("varti", "sum"))
            gs_map = ((mm_["xga"] - mm_["ga"])).to_dict()
        lg_sp["GSAx_sp"] = [gs_map.get(float(p_), np.nan) / gp_ for p_, gp_ in zip(lg_sp["playerId"], lg_sp["GP"])]
        lg_sp["SA_sp"] = lg_sp["SA"] / lg_sp["GP"]
        rr = [("Save %", _pf_sk(svp, "{:.1f}"), _pf_pct(lg_sp["SVpct"], svp)),
              ("Goals against avg", _pf_sk(gaa, "{:.2f}"), _pf_pct(lg_sp["GAA"], gaa, augsts=False)),
              ("GSAx / game", _pf_sk(gsax / GP if gsax is not None else None, "{:+.2f}"),
               _pf_pct(lg_sp["GSAx_sp"], gsax / GP if gsax is not None else None)),
              ("Win share", f"{W / max(GP, 1) * 100:.0f}%", _pf_pct(lg_sp["W"] / lg_sp["GP"], W / max(GP, 1))),
              ("Workload (shots / game)", f"{SA / GP:.1f}", _pf_pct(lg_sp["SA_sp"], SA / GP))]
        with _pf_karte("liga"):
            _pf_sekcija("Compared with the league", f"percentile among goalies with 5+ games ({len(lg_sp)}) · 50 = average")
            st.markdown('<div class="pf-js">' + "".join(_pf_josla(a_, b_, c_) for a_, b_, c_ in rr) + "</div>", unsafe_allow_html=True)

    gl = g.sort_values(["datums", "game_id"], ascending=False).head(10)
    gsx_sp = {}
    if shp is not None and not shp.empty:
        gsx_sp = (shp.groupby("game_id")["xg"].sum() - shp.groupby("game_id")["varti"].sum()).to_dict()
    log = pd.DataFrame({
        "Date": [pd.Timestamp(d_).strftime("%b %d") for d_ in gl["datums"]],
        "Opponent": [("vs " if ha == "home" else "@ ") + _pf_pretinieks(gid, kom) for gid, ha in zip(gl["game_id"], gl["home_away"])],
        "Result": [_pf_rezs(gid, kom) for gid in gl["game_id"]],
        "Dec": [{"W": "W", "L": "L", "O": "OTL"}.get(str(x_), "–") for x_ in gl["decision"]],
        "SA": gl["shotsAgainst"].astype(int), "SV": gl["saves"].astype(int), "GA": gl["goalsAgainst"].astype(int),
        "SV %": [f"{s_ / a_ * 100:.1f}" if a_ else "–" for s_, a_ in zip(gl["saves"], gl["shotsAgainst"])],
        "GSAx": [S_minus(f"{gsx_sp[float(gid)]:+.2f}") if float(gid) in gsx_sp else "–" for gid in gl["game_id"]],
        "TOI": [_pf_mmss(v_) for v_ in gl["tm"]]})
    with _pf_karte("log"):
        _pf_sekcija("Last 10 games", "newest first · GSAx from regulation shots")
        _pf_tabula(log)

    def _split(x, nos):
        n_ = int(x["game_id"].nunique())
        if not n_:
            return None
        sa_, sv_ = x["shotsAgainst"].sum(), x["saves"].sum()
        d_ = x["decision"].astype(str)
        return {"Split": nos, "GP": n_, "Record": f"{int((d_ == 'W').sum())}-{int((d_ == 'L').sum())}-{int((d_ == 'O').sum())}",
                "SV %": f"{sv_ / sa_ * 100:.1f}" if sa_ else "–", "GAA": f"{x['goalsAgainst'].sum() * 60 / x['tm'].sum():.2f}" if x["tm"].sum() else "–",
                "SA/GP": f"{sa_ / n_:.1f}"}
    sp_ = [s_ for s_ in (_split(g, "Season"), _split(g[g["home_away"] == "home"], "Home"), _split(g[g["home_away"] == "away"], "Away"),
                         _split(g.tail(10), "Last 10"), _split(g.tail(5), "Last 5")) if s_]
    with _pf_karte("split"):
        _pf_sekcija("Splits")
        _pf_tabula(pd.DataFrame(sp_))
    nk = _pf_nak_html(kom)
    if nk:
        with _pf_karte("nak"):
            _pf_sekcija("Upcoming games", da.pilns_nosaukums(kom))
            st.markdown(nk, unsafe_allow_html=True)


# ---------------------------------------------------------------- tiesnesis
def lapa_tiesnesis_profils():  # noqa: C901
    e = _html.escape
    vards = str(st.query_params.get("n") or "").strip()
    cur, prev, _info = ielasit_tiesnesus(VERSIJA)
    if not vards:
        st.markdown(lapas_galva("Referees", "Referee card", "Open a referee from the search (magnifier at the top) or the Referees table"),
                    unsafe_allow_html=True)
        return
    tab, liga = da.tiesnesu_apkopojums(cur, prev)
    key = da.atslega(vards)
    sp = da.tiesnesu_speles(cur, vards) if cur is not None else pd.DataFrame()
    if key not in tab.index and sp.empty:
        st.markdown(lapas_galva("Referees", "Referee card", ""), unsafe_allow_html=True)
        st.info("No games found for this referee.")
        return
    r = tab.loc[key] if key in tab.index else None
    vards = str(r["vards"]) if r is not None and pd.notna(r["vards"]) else vards
    gp_t = int(r["GP_t"]) if r is not None else len(sp)
    gp_p = int(r["GP_p"]) if r is not None else 0
    cipi = [_pf_cips(f"{gp_t} games this season", "num")]
    if gp_p:
        cipi.append(_pf_cips(f"{gp_p} games in previous seasons", ""))
    plan = ielasit_planotos(VERSIJA)
    nak = pd.DataFrame()
    if plan is not None and not plan.empty:
        pl = plan[(plan["loma"] == "referee") & (plan["vards"].map(da.atslega) == key)]
        if not pl.empty:
            nak = pl.drop_duplicates("game_id").copy()
            nak["t"] = pd.to_datetime(nak["sakums_utc"], utc=True).dt.tz_convert(da.LV_TZ)
            nak = nak[nak["t"] > pd.Timestamp.now(tz=da.LV_TZ) - pd.Timedelta(hours=3)].sort_values("t")
    if not nak.empty:
        n0 = nak.iloc[0]
        cipi.append(_pf_cips(f"Next: {n0['away_team']} @ {n0['home_team']} · {n0['t'].strftime('%a %b %d, %H:%M')}", "nak"))
    st.markdown(_pf_hero(None, vards, "", "Referee card", "NHL referee · penalties = minor penalties called in regulation", cipi, foto=False),
                unsafe_allow_html=True)

    if r is not None:
        lb = liga["blend"]
        rank_t = tab[(tab["GP_t"] + tab["GP_p"]) >= 10]["kopa"].rank(ascending=False, method="min")
        rk = int(rank_t.get(key)) if key in rank_t.index and pd.notna(rank_t.get(key)) else None
        dlt_ = S_minus(_pf_sk(r["kopa"] - lb["kopa"] if pd.notna(r["kopa"]) else None, "{:+.2f}"))
        kk = [kpi_kartite("Penalties / game", f'<span class="s">{_pf_sk(r["kopa"], "{:.2f}")}</span>',
                          f"league {lb['kopa']:.2f} · {dlt_}"),
              kpi_kartite("On home team", f'<span class="s">{_pf_sk(r["majas"], "{:.2f}")}</span>', f"league {lb['majas']:.2f}"),
              kpi_kartite("On road team", f'<span class="s">{_pf_sk(r["viesi"], "{:.2f}")}</span>', f"league {lb['viesi']:.2f}"),
              kpi_kartite("Rank", f'<span class="s">{rk if rk else "–"}</span>',
                          f"of {len(rank_t)} refs with 10+ games (1 = most penalties)")]
        st.markdown(f'<div class="kk-r">{"".join(kk)}</div>', unsafe_allow_html=True)
        rinda = [("Penalties / game", "kopa"), ("On home team", "majas"), ("On road team", "viesi"),
                 ("1st period", "p1"), ("2nd period", "p2"), ("3rd period", "p3")]
        tb = pd.DataFrame({"Stat": [a_ for a_, _ in rinda],
                           "This season": [_pf_sk(r.get(f"{k_}_t"), "{:.2f}") for _, k_ in rinda],
                           "Previous seasons": [_pf_sk(r.get(f"{k_}_p"), "{:.2f}") for _, k_ in rinda],
                           "Combined": [_pf_sk(r.get(k_), "{:.2f}") for _, k_ in rinda],
                           "League": [_pf_sk(lb.get(k_), "{:.2f}") for _, k_ in rinda],
                           "vs league": [S_minus(_pf_sk(r.get(k_) - lb.get(k_) if pd.notna(r.get(k_)) else None, "{:+.2f}")) for _, k_ in rinda]})
        with _pf_karte("ref"):
            _pf_sekcija("Penalty profile", "combined = this season and previous seasons, pulled toward the league average for small samples")
            mx = max([float(r.get(k_) or 0) for k_ in ("p1", "p2", "p3")] + [float(lb.get(k_) or 0) for k_ in ("p1", "p2", "p3")] + [0.1])
            st.markdown('<div class="pf-per">' + "".join(
                f'<div><small>{e(n_)}</small><span class="pf-pb"><i class="t" style="height:{float(r.get(k_) or 0) / mx * 100:.0f}%"></i>'
                f'<i class="l" style="height:{float(lb.get(k_) or 0) / mx * 100:.0f}%"></i></span><b>{_pf_sk(r.get(k_), "{:.2f}")}</b></div>'
                for n_, k_ in (("P1", "p1"), ("P2", "p2"), ("P3", "p3")))
                + '<p><span><i class="t"></i>This referee</span><span><i class="l"></i>League</span></p></div>', unsafe_allow_html=True)
            _pf_tabula(tb)

    if not sp.empty:
        rows = []
        for kom_ in sorted(set(sp["home_team"]) | set(sp["away_team"])):
            h_ = sp[sp["home_team"] == kom_]
            a_ = sp[sp["away_team"] == kom_]
            n_ = len(h_) + len(a_)
            pen = int(h_["pen_home"].sum() + a_["pen_away"].sum())
            opp = int(h_["pen_away"].sum() + a_["pen_home"].sum())
            rows.append({"Team": kom_, "Games": n_, "Penalties on team": pen, "On opponents": opp, "Per game": f"{pen / n_:.2f}"})
        tt = pd.DataFrame(rows).sort_values(["Games", "Penalties on team"], ascending=False)
        tt["Team"] = [HtmlSuna(f'<span class="fb pf-tk"><img class="tb-logo" src="{_html.escape(da.logo_url(k_))}" alt="">'
                               f'{nav_saite("t", k_, k_)}</span>') for k_ in tt["Team"]]
        with _pf_karte("kom"):
            _pf_sekcija("Teams this season", "penalties called on each team in his games")
            _pf_tabula(tt)
        lg_avg = float(liga["t"]["kopa"]) if pd.notna(liga["t"]["kopa"]) else None
        log = pd.DataFrame({
            "Date": [pd.Timestamp(d_).strftime("%b %d") for d_ in sp["datums"]],
            "Game": sp["away_team"] + " @ " + sp["home_team"],
            "Home pen.": sp["pen_home"].astype(int), "Road pen.": sp["pen_away"].astype(int), "Total": sp["pen_total"].astype(int),
            "P1-P2-P3": [f"{int(a_)}-{int(b_)}-{int(c_)}" for a_, b_, c_ in zip(sp["pen_p1"], sp["pen_p2"], sp["pen_p3"])],
            "PIM": (sp["pim_home"] + sp["pim_away"]).astype(int),
            "vs league": [S_minus(f"{t_ - lg_avg:+.1f}") if lg_avg is not None else "–" for t_ in sp["pen_total"]]})
        with _pf_karte("log"):
            _pf_sekcija("Games this season", "newest first")
            _pf_tabula(log)
    if not nak.empty:
        with _pf_karte("nak"):
            _pf_sekcija("Upcoming assignments", "announced referees")
            st.markdown('<div class="pf-nak">' + "".join(
                f'<a class="nav-a pf-nk" data-nav="c:{e(x_.home_team)}-{e(x_.away_team)}" '
                f'href="{e(iekseja_saite("compare", teams=f"{x_.home_team}-{x_.away_team}"))}" target="_blank" rel="noopener">'
                f'<small>{e(x_.t.strftime("%a %b %d"))}</small><span class="pf-2l"><img src="{e(da.logo_url(x_.away_team))}" alt="">'
                f'<img src="{e(da.logo_url(x_.home_team))}" alt=""></span><b>{e(x_.away_team)} @ {e(x_.home_team)}</b>'
                f'<small>{e(x_.t.strftime("%H:%M"))}</small><i class="pf-cmp">Compare ⇄</i></a>' for x_ in nak.head(6).itertuples()) + "</div>",
                unsafe_allow_html=True)
