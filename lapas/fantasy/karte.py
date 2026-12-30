# NHL stats – lapas/fantasy/karte.py: Fantasy card (/fantasy-card) un spēlētāja kartīte logā (kopš v1.1.164, makets A "Spotlight").
# Lapa: galva + līgas kartīte → meklētājs → lielā kartīte (atvērtais spēlētājs vai tas, kurš tavā komandā šobrīd uzlabojies visvairāk) un
# saraksts blakus (My team / Hot / Rising / Free agents). Tā pati lielā kartīte atveras logā, uzspiežot spēlētāja vārdam citās Fantasy lapās.
# Izmanto fantasy_kopigie.py un mana_komanda.py funkcijas. Visi nosaukumi sākas ar fan_ / _fan_ / _fc_; CSS klases – fc-.
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

# komandu krāsas kartītes fonam (galvenā, otrā)
FAN_KOM_KR = {
    "ANA": ("#ee6b26", "#c0a269"), "BOS": ("#d99a11", "#1b1b1b"), "BUF": ("#0a3a9b", "#ffb81c"), "CAR": ("#c4102a", "#22252a"), "CBJ": ("#0b356f", "#ce1126"),
    "CGY": ("#cc1f22", "#faaf19"), "CHI": ("#c50f2c", "#1b1b1b"), "COL": ("#7b2a3f", "#3a7bb0"), "DAL": ("#00805a", "#b9bcc0"), "DET": ("#ce1126", "#e5e7eb"),
    "EDM": ("#fc4c02", "#0b2a5b"), "FLA": ("#c8102e", "#0b2447"), "LAK": ("#3b4048", "#c7ccd1"), "MIN": ("#1c5b40", "#b0202e"), "MTL": ("#b3202f", "#1f2f86"),
    "NJD": ("#ce1126", "#1b1b1b"), "NSH": ("#e6a417", "#0b2447"), "NYI": ("#00539b", "#f47d30"), "NYR": ("#0b47b8", "#ce1126"), "OTT": ("#c9182f", "#b79257"),
    "PHI": ("#ef5a12", "#22252a"), "PIT": ("#e0a010", "#1b1b1b"), "SEA": ("#1a5e76", "#99d9d9"), "SJS": ("#00798a", "#ea7200"), "STL": ("#0a43ad", "#fcb514"),
    "TBL": ("#0a3f9e", "#e5e7eb"), "TOR": ("#0b3b87", "#e5e7eb"), "UTA": ("#4c9fd6", "#1b1b1b"), "VAN": ("#0a3f8a", "#2a9b5c"), "VGK": ("#a9853f", "#333f42"),
    "WPG": ("#12386e", "#ac162c"), "WSH": ("#c8102e", "#0b2447")}

FC_IK = {
    "deg": '<path d="M12 3c1 4 5 5.500 5 10a5 5 0 0 1-10 0c0-2 1-3 2-4 .3 1.400 1 2 1.800 2.300C10.600 8.500 10.800 5.500 12 3z"/>',
    "zv": '<path d="m12 3.500 2.600 5.400 5.900.8-4.300 4.100 1 5.900-5.200-2.800-5.200 2.800 1-5.900L3.500 9.700l5.900-.8z"/>',
    "pl": '<path d="M12 5v14M5 12h14"/>', "ar": '<path d="M5 12h14M13 6l6 6-6 6"/>', "up": '<path d="M4 16 10 10l4 4 6-7"/><path d="M15 7h5v5"/>',
    "dn": '<path d="m4 8 6 6 4-4 6 7"/><path d="M15 17h5v-5"/>', "ck": '<circle cx="12" cy="12" r="8.500"/><path d="M12 7.500V12l3 2"/>',
    "us": '<circle cx="12" cy="8" r="3.600"/><path d="M5 20c.6-3.800 3.400-6 7-6s6.400 2.200 7 6"/>', "me": '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3"/>'}


def _fc_ik(k, w=17, sw=2.2, pilna=False):
    return (f'<svg class="fc-ik" viewBox="0 0 24 24" width="{w}" height="{w}" fill="{"currentColor" if pilna else "none"}" stroke="currentColor" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{FC_IK[k]}</svg>')


# ---------------------------------------------------------------- katras spēles vērtība (stabiņi un līknes)
@st.cache_data(show_spinner=False, max_entries=2)
def _fan_spelu_dati(versijas):
    """Katra laukuma spēlētāja katra šīs regulārās sezonas spēle ar tiem pašiem rādītājiem, ko fantasy_adv.py saskaita pa periodiem: player_id, gid, d (datums),
    team, pret, maj, num, g, a, pts, pm, pim, ppp, shp, sog, hit, blk, gwg, fow, atoi; no vecākās uz jaunāko. versijas – failu versijas (atmiņas atslēga)."""
    sp = da.ielasit_tabulu("speletaji")
    if sp is None or sp.empty:
        return pd.DataFrame()
    rs = lambda t: t[(pd.to_numeric(t["game_id"], errors="coerce") // 10000) % 100 == 2]                             # noqa: E731
    sp = rs(sp)
    sp = sp[sp["pozicija"] != "G"].drop_duplicates(["game_id", "playerId"])
    sk = lambda k: pd.to_numeric(sp[k], errors="coerce").fillna(0).astype(float) if k in sp else 0.0                 # noqa: E731
    x = pd.DataFrame({"player_id": pd.to_numeric(sp["playerId"], errors="coerce").fillna(0).astype(int), "gid": sp["game_id"].astype(int), "d": sp["datums"].astype(str).str[:10],
                      "team": sp["team"].astype(str), "maj": sp["home_away"].eq("home"), "num": sk("numurs"), "g": sk("goals"), "a": sk("assists"), "pts": sk("points"),
                      "pm": sk("plusMinus"), "pim": sk("pim"), "sog": sk("sog"), "hit": sk("hits"), "blk": sk("blockedShots"),
                      "atoi": sp["toi"].map(da.toi_minutes).fillna(0).astype(float)}).reset_index(drop=True)
    tm = x[["gid", "team"]].drop_duplicates()
    pr = tm.merge(tm, on="gid")
    pr = pr[pr["team_x"] != pr["team_y"]].drop_duplicates(["gid", "team_x"]).set_index(["gid", "team_x"])["team_y"]
    x["pret"] = pr.reindex(pd.MultiIndex.from_arrays([x["gid"], x["team"]])).fillna("").to_numpy()
    atsl = pd.MultiIndex.from_arrays([x["gid"], x["player_id"]])

    def skaits(t, kol):                                                  # cik reižu spēlētājs šajā spēlē ir dotajās kolonnās
        n = pd.concat([pd.DataFrame({"g": t["game_id"], "p": pd.to_numeric(t[c], errors="coerce")}) for c in kol]).dropna().astype(int)
        return n.groupby(["g", "p"]).size().reindex(atsl).fillna(0).to_numpy(dtype=float)
    va = da.ielasit_tabulu("varti")
    va = rs(va) if va is not None and not va.empty else None
    for k in ("ppp", "shp", "gwg"):
        x[k] = 0.0
    if va is not None and not va.empty:
        for k, sit in (("ppp", "pp"), ("shp", "sh")):
            v = va[va["strength"].astype(str).str.lower() == sit]
            if len(v):
                x[k] = skaits(v, ("scorer_id", "assist1_id", "assist2_id"))
        v = va[va["period_type"].astype(str) != "SO"].copy()               # uzvaras vārti: uzvarētājas (zaudētājas vārti + 1). vārti
        v["_o"] = pd.to_numeric(v["period"], errors="coerce").fillna(0) * 10000 + v["laiks"].map(da.toi_minutes).fillna(0) * 60
        v = v.sort_values(["game_id", "_o"])
        v["h"], v["v"] = pd.to_numeric(v["home_score"], errors="coerce"), pd.to_numeric(v["away_score"], errors="coerce")
        b = v.groupby("game_id")[["h", "v"]].transform("last")
        v["s"] = np.where(b["h"] > b["v"], v["h"], v["v"])
        ir = (b["h"] != b["v"]) & (v["s"] == b.min(axis=1) + 1) & (v["s"] != v.groupby("game_id")["s"].shift().fillna(0))
        if ir.any():
            x["gwg"] = skaits(v[ir], ("scorer_id",))
    fo = da.ielasit_tabulu("iemetieni")
    x["fow"] = 0.0
    if fo is not None and {"game_id", "playerId", "fow"} <= set(fo.columns):
        f = pd.DataFrame({"g": pd.to_numeric(fo["game_id"], errors="coerce"), "p": pd.to_numeric(fo["playerId"], errors="coerce"),
                          "f": pd.to_numeric(fo["fow"], errors="coerce")}).dropna().astype(int)
        x["fow"] = f.groupby(["g", "p"])["f"].sum().reindex(atsl).fillna(0).to_numpy(dtype=float)
    return x.sort_values(["d", "gid"], kind="stable").reset_index(drop=True)


def _fan_sp_vertibas(pids, pilni=(), n=10):
    """{id: {"l": pēdējo n spēļu vērtības (vecākā pirmā), "vid": vidējā vērtība vienā spēlē šosezon, "num": numurs, "sp": šīs spēles ar visiem rādītājiem –
    tikai spēlētājiem no `pilni`}} ar aktīvās līgas punktiem. Kategoriju līgā katra kategorija katrā spēlē ir 0–3, tāpēc vidējais nav gluži tas pats, kas
    sezonas Value/G – stabiņus salīdzina ar šo vidējo."""
    t = _fan_spelu_dati((_faila_v("speletaji"), _faila_v("varti"), _faila_v("iemetieni")))
    x = t[t["player_id"].isin([int(p) for p in pids])] if not t.empty else t
    if x.empty:
        return {}
    x = x.assign(v=fan_vert_no_likmem(x, fan_punkti(), fan_kategorijas()))
    return _fc_vertibas(x, "player_id", pilni, n)


def _fc_vertibas(x, kol, pilni, n):
    """Spēles (sakārtotas, kolonna v – vērtība) → vārdnīca pa spēlētājiem (sk. _fan_sp_vertibas)."""
    v, num, out = x["v"].to_numpy(dtype=float), x["num"].to_numpy(dtype=float), {}
    for pid, ix in x.groupby(kol, sort=False).indices.items():
        out[int(pid)] = {"l": v[ix[-n:]].tolist(), "vid": float(v[ix].mean()), "num": str(int(num[ix[-1]])) if num[ix[-1]] > 0 else "",
                         "sp": x.iloc[ix[-n:]].to_dict("records") if int(pid) in pilni else []}
    return out


# ---------------------------------------------------------------- mazie elementi
def _fc_f(v):
    """Vērtība: kategoriju līgā – 1 cipars aiz komata, punktu līgā – 2."""
    return fan_sk(v, "{:.1f}" if fan_kategorijas() else "{:.2f}")


def _fc_delta(jauns, vecs, slieksnis=3):
    """Izmaiņa procentos: ▲ 69% / ▼ 12% / = 1%."""
    if jauns is None or vecs is None or pd.isna(jauns) or pd.isna(vecs) or vecs <= 0:
        return ""
    x = (jauns - vecs) / vecs * 100
    k, z = ("g", "▲") if x >= slieksnis else (("r", "▼") if x <= -slieksnis else ("n", "="))
    return f'<span class="fc-dl {k}">{z} {min(999, abs(x)):.0f}%</span>'


def _fc_statuss(pid, ar_ligu=False):
    """Birka: On your team / Free agent / On another team aktīvajā līgā ("" – līgas nav vai par citiem spēlētājiem nekas nav zināms)."""
    try:
        L, i = fan_ligas()
        if not L or fan_liga_tuksa(L[i]):
            return ""
        if int(pid) in fan_mani_ids():
            t, k, ik = "On your team", "m", _fc_ik("zv", 11, 2.4, True)
        else:
            az = fan_ligas_aiznemtie()
            if az is None:
                return ""
            t, k, ik = ("On another team", "o", "") if int(pid) in az else ("Free agent", "f", _fc_ik("pl", 11, 3.2))
        nos = f' <small>{_html.escape(fan_ligas_nos(L[i])[0])}</small>' if ar_ligu and sum(1 for x in L if not fan_liga_tuksa(x)) > 1 else ""
        return f'<span class="fc-st {k}">{ik}{t}{nos}</span>'
    except Exception:
        return ""


def _fc_poz(pid, poz):
    """Pozīcijas kā ESPN (piem. C/LW)."""
    v = _fan_vienreiz("pozicijas", lambda: _fan_pozicijas(VERSIJA)).get(int(pid))
    return "/".join(v) if v else FAN_POZ.get(str(poz), str(poz))


def _fc_stabini(x, apr=None):
    """Pēdējo 10 spēļu vērtības; pārtrauktā līnija – sezonas vidējais. Uzbraucot / uzspiežot – kas bija šajā spēlē. Negatīvās (vārtsargam slikta spēle,
    laukuma spēlētājam – sodi vai +/-) – uz leju no nulles, sarkanas. apr – spēles apraksts (noklusējums – laukuma spēlētāja)."""
    sp, vid = (x or {}).get("sp") or [], (x or {}).get("vid") or 0.0
    if not sp:
        return '<div class="fc-tk">No games yet this season.</div>'
    apr = apr or (lambda s: f'{s["g"]:.0f} G, {s["a"]:.0f} A, {s["sog"]:.0f} SOG, {s["hit"]:.0f} HIT, {s["blk"]:.0f} BLK')
    mx, mn = max([s["v"] for s in sp] + [vid * 1.15, .1]), min([s["v"] for s in sp] + [0.0])
    z, h = -mn / (mx - mn), ""                                               # z – kur ir nulle (0 = apakšā)
    for s in sp:
        d, v = datetime.date.fromisoformat(s["d"]), s["v"]
        tip = f'{d:%b} {d.day} {"vs" if s["maj"] else "@"} {s["pret"]} · {apr(s)} · {_fc_f(v)} {"value" if fan_kategorijas() else "FP"}'
        g_ = max(.03, abs(v) / (mx - mn))
        h += (f'<div class="fc-b{" n" if v < 0 else (" v" if v >= vid else "")}" tabindex="0" data-tip="{_html.escape(tip)}">'
              f'<i><u style="--h:{g_:.3f};--z:{max(0.0, z - g_ if v < 0 else z):.3f}"></u></i><small>{d.day}</small></div>')
    return f'<div class="fc-bs" style="--v:{z + vid / (mx - mn):.3f}">{h}</div>'


def _fc_likne(x, w=62, h=26):
    """Maza pēdējo 10 spēļu līkne sarakstā."""
    v = (x or {}).get("l") or []
    if len(v) < 2:
        return "<i></i>"
    mn, mx = min(v), max(v)
    p = [(round(2 + i * (w - 6) / (len(v) - 1), 1), round(h - 4 - (a - mn) / ((mx - mn) or 1) * (h - 9), 1)) for i, a in enumerate(v)]
    d = f"M{p[0][0]} {p[0][1]}"
    for (x0, y0), (x1, y1) in zip(p, p[1:]):
        c = round((x1 - x0) / 2, 1)
        d += f"C{x0 + c:.1f} {y0} {x1 - c:.1f} {y1} {x1} {y1}"
    return (f'<svg class="fc-l" viewBox="0 0 {w} {h}" width="{w}" height="{h}" aria-hidden="true"><path d="{d}L{p[-1][0]} {h}L{p[0][0]} {h}Z" fill="currentColor" opacity=".14"/>'
            f'<path d="{d}" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><circle cx="{p[-1][0]}" cy="{p[-1][1]}" r="2.6" fill="currentColor"/></svg>')


def _fc_nedela(kom, ned, vartsargam=False):
    """Nedēļas 7 dienas: pretinieks (zaļš – viegls, sarkans – grūts), šodiena izcelta, zaļa svītra – vieglā nakts."""
    e, kd, h = _html.escape, ned["kom"].get(kom, {}), ""
    for d in ned["dienas"]:
        kl = "fc-d" + (" pg" if d < ned["sodien"] else "") + (" sd" if d == ned["sodien"] else "")
        if d in kd:
            pret, maj = kd[d]
            kl += f" sp {fan_pretinieka_klase(pret, vartsargam)}" + (" vg" if d in ned["vieglas"] else "")
            b2b = "<em>B2B</em>" if (kom, d) in ned["b2b"] else ""
            tip = _html.escape(fan_op_teksts(kom, d, pret, maj, ned, vartsargam) + (" · back-to-back" if b2b else ""))
            h += f'<div class="{kl}" title="{tip}"><small>{DN_EN[d.weekday()]}</small><b>{"" if maj else "@"}{e(pret)}</b>{b2b}</div>'
        else:
            h += f'<div class="{kl}"><small>{DN_EN[d.weekday()]}</small><b>–</b></div>'
    return f'<div class="fc-ned">{h}</div>'


def _fc_augsa(pid, vards, kom, num, kick, meta, sk_html, ikona=""):
    """Lielās kartītes augša: foto komandas krāsās, vārds, dati un lielais skaitlis."""
    e = _html.escape
    v1, _, v2 = str(vards).partition(" ")
    nos = f"<span>{e(v1)}</span> <b>{e(v2)}</b>" if v2 else f"<b>{e(v1)}</b>"
    return (f'<div class="fc-t"><div class="fc-f"><em>{e(num)}</em>{fan_foto(pid, kom, True)}</div><div class="fc-x"><div class="fc-k">{ikona}<span>{kick}</span></div>'
            f'<div class="fc-v" role="heading" aria-level="2">{nos}</div><div class="fc-m">{meta}</div></div>{sk_html}</div>')


def _fc_ietvars(kom, saturs, cls=""):
    a, b = FAN_KOM_KR.get(str(kom), ("#334155", "#94a3b8"))
    return f'<section class="fc-h{cls}" style="--a:{a};--b:{b}"><div class="fc-hi">{saturs}</div></section>'


# ---------------------------------------------------------------- lielā kartīte (laukuma spēlētājs)
def _fc_galvenais_skaitlis(r):
    """(vērtība, paraksts, izmaiņa HTML, periods "l14" / "s" / ""): 14 dienas; ja tajās nav spēlējis – sezona; ja šosezon nav spēļu – prognoze."""
    v14, vs, vien = r.get("l14_fp"), r.get("s_fp"), fan_t("FP/G")
    g14, gs = (pd.to_numeric(r.get(k), errors="coerce") for k in ("l14_gp", "s_gp"))
    if not fan_starpsezona() and pd.notna(v14) and g14 >= 1:
        d_ = _fc_delta(v14, vs) if gs > g14 else ""
        return v14, f"{vien} · last 14 days", (f'<div class="fc-dv" title="The last 14 days against his season average">{d_}<small>season {_fc_f(vs)}</small></div>' if d_ else ""), "l14"
    if not fan_starpsezona() and pd.notna(vs) and gs >= 1:
        return vs, f"{vien} · season", '<div class="fc-dv"><small>no games in the<br>last 14 days</small></div>', "s"
    return r.get("fpx"), f"{vien} · projected", "", ""


def _fc_hero(r, sp, kick, poga=False, ikona="", ar_ligu=False):
    """Spēlētāja lielā kartīte (HTML): augša + pēdējās 10 spēles un šī nedēļa. Free plānā – tikai augša ar sezonas vērtību."""
    e, pid, kom = _html.escape, int(r["player_id"]), str(r["team"])
    x, pro = sp.get(pid) or {}, ir_funkcija("pro")
    d7 = r.get("delta7")
    d7_h = f' <i class="{"g" if d7 > 0 else "r"}" title="change in 7 days">{d7:+.1f}</i>' if pd.notna(d7) and abs(d7) >= .5 else ""
    meta = (f'<span>{fan_logo(kom)}{e(kom)} · {e(_fc_poz(pid, r["pos"]))}{" · #" + x["num"] if x.get("num") else ""}</span>'
            + (f'<span title="On how many of 100 ESPN teams he is">{r["rostered"]:.0f}% rostered{d7_h}</span>' if pd.notna(r.get("rostered")) else "") + _fc_statuss(pid, ar_ligu) + fan_statuss_html(r.get("status")))
    v, par, dl, per = _fc_galvenais_skaitlis(r)
    if not pro:
        v, par, dl, per = r.get("s_fp"), f'{fan_t("FP/G")} · season · {_fan_dsk(int(r["s_gp"]) if pd.notna(r.get("s_gp")) else 0, "game")}', "", ""
    q = "".join(f'<div><b>{fan_sk(r.get(f"{per}_{k}"), "{:.0f}")}</b><small>{n}</small></div>' for k, n in (("g", "G"), ("a", "A"), ("ppp", "PPP"), ("sog", "SOG"))) if per else ""
    augsa = _fc_augsa(pid, r["name"], kom, x.get("num", ""), kick, meta,
                      f'<div class="fc-n"><div class="fc-nv" title="{fan_t("FP/G: fantasy points per game")}"><b>{_fc_f(v)}</b><small>{par}</small></div>{dl}'
                      + (f'<div class="fc-q" title="His totals {"in the last 14 days" if per == "l14" else "this season"}">{q}</div>' if q else "") + "</div>", ikona)
    if not pro:
        return _fc_ietvars(kom, augsa)
    ned, k_, k2 = fan_nedela(0), int(r.get("wk") or 0), len(fan_nedela(1)["kom"].get(kom, {}))
    go = (f'<a class="nav-a fc-go" data-nav="u:fantasy-card?p={pid}" href="{e(iekseja_saite("fantasy-card", p=pid))}" target="_blank" rel="noopener">Open full card {_fc_ik("ar", 16, 2.6)}</a>'
          if poga else "")
    apak = (f'<div class="fc-ap"><div><div class="fc-u">Last 10 games{" of last season" if fan_starpsezona() else ""}<i>dashed = season average</i></div>{_fc_stabini(x)}</div>'
            f'<div><div class="fc-u">This week<i>{_fan_dsk(k_, "game")} left · {k2} next week</i></div>{_fc_nedela(kom, ned)}{go}</div></div>')
    return _fc_ietvars(kom, augsa + apak, " ar-go" if poga else "")


def _fc_flizes(r):
    """8 rādītāji spēlē: pēdējās 14 dienas pret sezonu."""
    if fan_starpsezona() or not (pd.to_numeric(r.get("s_gp"), errors="coerce") or 0) >= 1:
        return ""
    g14, gs = (float(pd.to_numeric(r.get(k), errors="coerce") or 0) for k in ("l14_gp", "s_gp"))
    g14 = 0.0 if g14 != g14 else g14
    mmss = lambda m: "–" if pd.isna(m) else f"{int(round(m * 60)) // 60}:{int(round(m * 60)) % 60:02d}"                 # noqa: E731
    h = ""
    for nos, k, fm in (("Goals / game", "g", "{:.2f}"), ("Assists / game", "a", "{:.2f}"), ("PP pts / game", "ppp", "{:.2f}"), ("Shots / game", "sog", "{:.1f}"),
                       ("Hits / game", "hit", "{:.1f}"), ("Blocks / game", "blk", "{:.1f}"), ("Ice time", "toi_gp", None), ("ixG / 60", "ixg60", "{:.2f}")):
        sk_, j_ = (pd.to_numeric(r.get(f"{p}_{k}"), errors="coerce") for p in ("s", "l14"))
        d_ = ""
        if k in ("toi_gp", "ixg60"):
            s, j = sk_, j_ if g14 else np.nan
            d_ = _fc_delta(j, s, 5) if gs > g14 else ""
        else:
            s, j = sk_ / gs, (j_ / g14 if g14 else np.nan)
            if g14 and gs > g14 and (s * g14 >= 1 or (j_ or 0) >= 2):       # reti notikumi: 0 vai 1 dažās spēlēs vēl neko nenozīmē
                d_ = _fc_delta(j, s, 5)
        f_ = mmss if fm is None else (lambda v, fm_=fm: fan_sk(v, fm_))
        h += (f'<div class="fc-fl"><small><span>{nos}</span>{d_}</small><b>{f_(j if pd.notna(j) else s)}</b><i>{f"season {f_(s)}" if pd.notna(j) else "season · no games in 14 days"}</i></div>')
    return f'<div class="fc-fs">{h}</div>'


def _fan_iepr_kolonna(r):
    """(v1.1.161) Sezonas pirmajās 10 spēlēs – arī pagājusī sezona (no tās nāk prognoze): {rādītājs: vērtība} vai None."""
    pid, ie_ = int(r["player_id"]), fan_iepr_sezona()[0]
    if ie_.empty or pid not in ie_.index or not (pd.to_numeric(r.get("s_gp"), errors="coerce") or 0) < 10 or not ie_.at[pid, "gp"] > 0:
        return None
    z = ie_.loc[[pid]]
    lk0 = z.drop(columns=["gp", "aizs"], errors="ignore").div(z["gp"], axis=0)
    return {"Games": z["gp"].iloc[0], "fp": float(fan_vert_no_likmem(lk0, fan_punkti(), fan_kategorijas()).iloc[0]), **{k: lk0[k].iloc[0] for k in lk0.columns}}


def _fan_signali(r, iepr=None):
    """Kāpēc vērts pievērst uzmanību: [(ikona, HTML)]."""
    vien, o = fan_t("FP/G"), []
    fs, f14, d7 = r.get("s_fp"), r.get("l14_fp"), r.get("delta7")
    if iepr and not (pd.to_numeric(r.get("s_gp"), errors="coerce") or 0):
        o.append(("ck", f"<b>No games yet this season:</b> the projection ({_fc_f(r['fpx'])} {vien}) comes from last season."))
    if not fan_starpsezona() and pd.notna(fs) and pd.notna(f14) and fs > 0:
        if (f14 - fs) / fs >= 0.15:
            o.append(("up", f"<b>Trending up:</b> {_fc_f(f14)} {vien} over the last 14 days vs {_fc_f(fs)} for the season."))
        elif (f14 - fs) / fs <= -0.15:
            o.append(("dn", f"<b>Cooling off:</b> {_fc_f(f14)} {vien} over the last 14 days vs {_fc_f(fs)} for the season."))
    if not fan_starpsezona():
        o += fan_loma_signali(r["player_id"])                              # (v1.1.187) PP1 un maiņa
    if pd.notna(d7) and d7 >= 3:
        o.append(("us", f"<b>Being picked up:</b> rostered % up {d7:.1f} points in 7 days."))
    elif pd.notna(d7) and d7 <= -3:
        o.append(("us", f"<b>Being dropped:</b> rostered % down {abs(d7):.1f} points in 7 days."))
    g_, x_ = r.get("s_g"), r.get("s_ixg")
    if pd.notna(g_) and pd.notna(x_) and (pd.to_numeric(r.get("s_gp"), errors="coerce") or 0) >= 10:
        if g_ - x_ <= -3:
            o.append(("me", f"<b>Due for goals:</b> {int(g_)} goals on {x_:.1f} expected – shooting luck should turn."))
        elif g_ - x_ >= 4:
            o.append(("me", f"<b>Running hot:</b> {int(g_)} goals on {x_:.1f} expected – likely to cool off."))
    ned, kom = fan_nedela(0), str(r["team"])
    k_, vg = int(r.get("wk") or 0), int(r.get("wk_viegl") or 0)
    saku = fan_sakusas()[0]
    nak = next((d for d in ned["atlikusas"] if d in ned["kom"].get(kom, {}) and not (d == ned["sodien"] and kom in saku)), None)
    if nak:
        pret, maj = ned["kom"][kom][nak]
        gr = {"z": " (easy opponent)", "s": " (tough opponent)"}.get(fan_pretinieka_klase(pret), "")
        o.append(("ck", f'<b>{"Busy week" if k_ >= 4 else "This week"}:</b> {_fan_dsk(k_, "game")} left{f", {vg} on light nights" if vg else ""} – next {"" if maj else "@"}{pret}{gr} '
                        f'{"tonight" if nak == ned["sodien"] else "on " + ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")[nak.weekday()]}.'))
    return o


def _fc_signali_html(sig):
    return ('<div class="fc-sg"><b class="fc-u">Signals</b>' + ("".join(f"<div>{_fc_ik(ik)}<span>{t}</span></div>" for ik, t in sig) or '<div><span>No strong signals right now.</span></div>') + "</div>")


def _fc_visi_skaitli(r, iepr=None):
    """Izvēršama tabula (sezona, 30 un 14 dienas, tendence; sezonas sākumā – arī pagājusī sezona) un saite uz pilno statistikas kartīti."""
    e = _html.escape

    def sp(per, k):
        gp, v = r.get(f"{per}_gp"), r.get(f"{per}_{k}")
        return v / gp if pd.notna(gp) and pd.notna(v) and gp > 0 else np.nan
    rindas = [(fan_t("FP/G").replace("/G", " / game"), "fp", lambda p: r.get(f"{p}_fp"), "{:.2f}"), ("Games", "Games", lambda p: r.get(f"{p}_gp"), "{:.0f}"),
              ("Goals / game", "g", lambda p: sp(p, "g"), "{:.2f}"), ("Points / game", "pts", lambda p: sp(p, "pts"), "{:.2f}"),
              ("PP points / game", "ppp", lambda p: sp(p, "ppp"), "{:.2f}"), ("Shots / game", "sog", lambda p: sp(p, "sog"), "{:.1f}"),
              ("Hits / game", "hit", lambda p: sp(p, "hit"), "{:.1f}"), ("Blocks / game", "blk", lambda p: sp(p, "blk"), "{:.1f}"),
              ("TOI / game", "atoi", lambda p: r.get(f"{p}_toi_gp"), "{:.1f}"), ("ixG / 60", "", lambda p: r.get(f"{p}_ixg60"), "{:.2f}"),
              ("xGF % (5v5 on ice)", "", lambda p: r.get(f"{p}_xgf_pct"), "{:.1f}"), ("PDO (5v5 on ice)", "", lambda p: r.get(f"{p}_pdo"), "{:.1f}")]
    h = "".join(f"<tr><td>{e(n)}</td>" + (f'<td>{fan_sk(iepr.get(k, np.nan), fm)}</td>' if iepr else "") + "".join(f"<td>{fan_sk(f_(p), fm)}</td>" for p in ("s", "l30", "l14"))
                + f'<td>{_fan_trends(f_("l14"), f_("s")) if n not in ("Games", "PDO (5v5 on ice)") else ""}</td></tr>' for n, k, f_, fm in rindas)
    return (f'<div class="fc-ra"><details class="fc-de"><summary>All numbers <span>season, 30 and 14 days</span></summary><div class="fn-tw"><table class="fn-tb fn-kt"><thead><tr><th></th>'
            f'{"<th>Last season</th>" if iepr else ""}<th>Season</th><th>30 days</th><th>14 days</th><th>Trend</th></tr></thead><tbody>{h}</tbody></table></div></details>'
            f'{_fc_pilna_saite(r["player_id"])}</div>')


def _fc_pilna_saite(pid, veids="p"):
    """Poga "Full stats card" – spēlētāja / vārtsarga profils statistikas sadaļā."""
    if not (STATS_IR and PROFILS_SP is not None):
        return ""
    return (f'<a class="nav-a fc-pl" data-nav="{veids}:{int(pid)}" href="{_html.escape(iekseja_saite("player", id=int(pid)))}" target="_blank" rel="noopener">Full stats card {_fc_ik("ar", 15, 2.4)}</a>')


def fan_speletaja_karte(pid):
    """Spēlētāja kartīte logā (uzspiežot vārdam citās Fantasy lapās) un Pro priekšskatījumā: tas pats, kas Fantasy card lapā, tikai vienā kolonnā."""
    df = fan_speletaji()
    r = df[df["player_id"] == int(pid)] if not df.empty else df
    if r.empty:
        st.markdown('<div class="fn-tuks">Player not found in the fantasy data.</div>', unsafe_allow_html=True)
        return
    r = r.iloc[0]
    st.markdown(FAN_CSS, unsafe_allow_html=True)
    h = FC_CSS + _fc_hero(r, _fan_sp_vertibas([pid], [int(pid)]), _html.escape(da.pilns_nosaukums(r["team"])), ar_ligu=True)
    if not ir_funkcija("pro"):                     # (v1.1.92) free: tikai kartītes augša + sezonas FP/G; pārējais – Pro
        st.markdown(h, unsafe_allow_html=True)
        st.markdown(pro_bloks("the full player card – last 30 / 14 days, trend, per-game stats, this week's games and signals."), unsafe_allow_html=True)
        return
    iepr = _fan_iepr_kolonna(r)
    st.markdown(h + _fc_flizes(r) + _fc_signali_html(_fan_signali(r, iepr)) + _fc_visi_skaitli(r, iepr), unsafe_allow_html=True)


# ---------------------------------------------------------------- vārtsarga kartīte (kopš v1.1.93; v1.1.164 – tāds pats izskats)
@st.cache_data(show_spinner=False, max_entries=2)
def _fan_vartsargu_speles(versija):
    """Vārtsargu aizvadītās spēles šajā regulārajā sezonā (sk. _fan_vartsargu_tabula) ar pretinieku un numuru, no vecākās uz jaunāko."""
    vg = da.ielasit_tabulu("vartsargi")
    if vg is None or vg.empty:
        return pd.DataFrame()
    t = _fan_vartsargu_tabula(vg)
    tm = t[["game_id", "team"]].drop_duplicates()
    pr = tm.merge(tm, on="game_id")
    pr = pr[pr["team_x"] != pr["team_y"]].drop_duplicates(["game_id", "team_x"]).set_index(["game_id", "team_x"])["team_y"]
    t["pret"] = pr.reindex(pd.MultiIndex.from_arrays([t["game_id"], t["team"]])).fillna("").to_numpy()
    t = t[t["sp"]]
    return pd.DataFrame({"pid": t["playerId"].astype(int), "d": t["datums"].astype(str).str[:10], "pret": t["pret"], "maj": t["home_away"].eq("home"), "st": t["st_"],
                         "num": pd.to_numeric(t["numurs"], errors="coerce").fillna(0), "sv": t["sv_"], "sa": t["sa_"], "ga": t["ga_"], "w": t["w_"].astype(float),
                         "otl": t["o_"].astype(float), "so": t["so_"].astype(float), "dec": t["decision"].astype(str)})


def _fan_vg_vertibas(pids, pilni=(), n=10):
    """Kā _fan_sp_vertibas, bet vārtsargu startiem; "visas" – visas viņa spēles šosezon (arī maiņas)."""
    t, kats, p = _fan_vartsargu_speles(_faila_v("vartsargi")), fan_kategorijas(), fan_gpunkti()
    x = t[t["pid"].isin([int(q) for q in pids])] if not t.empty else t
    if x.empty:
        return {}
    s = x[x["st"]]
    if kats:
        b, rd = _fan_kat_baze(VERSIJA), {"w": s["w"], "so": s["so"], "sv": s["sv"], "gaa": s["ga"], "svp": s["sv"] / (s["sv"] + s["ga"]).clip(lower=1)}
        v = sum((pd.Series(_fan_kat_devums(k, rd[k], b), index=s.index) for k in kats if k in FAN_KAT_VARTS), pd.Series(0.0, index=s.index))
    else:
        v = p["w"] * s["w"] + p["ga"] * s["ga"] + p["sv"] * s["sv"] + p["so"] * s["so"] + p["otl"] * s["otl"] + p.get("gs", 0)
    out = _fc_vertibas(s.assign(v=v), "pid", pilni, n)
    for pid, g in x.groupby("pid", sort=False):
        num = g["num"].iloc[-1]
        out.setdefault(int(pid), {"l": [], "vid": 0.0, "sp": []}).update(visas=g, num=str(int(num)) if num > 0 else "")
    return out


def _fan_vg_starta_vertiba(r):
    """Vārtsarga vidējā vērtība vienā startā šosezon ar aktīvās līgas punktiem (kategoriju līgā – Value / start)."""
    kats, p = fan_kategorijas(), fan_gpunkti()
    if kats:
        return fan_kat_vartsarga(dict(r), kats)
    return (p["w"] * r["w"] + p["ga"] * r["gan"] + p["sv"] * r["svn"] + p["so"] * r["so"] + p["otl"] * r["otl"]) / r["gs"] + p.get("gs", 0) if r["gs"] else np.nan


def fan_vartsarga_karte(pid, lapa=False):
    """Vārtsarga kartīte (logā un Fantasy card lapā): sezona ar tavu punktu sistēmu, pēdējie starti, šīs nedēļas prognozētie starti, pēdējās spēles.
    lapa=True – Fantasy card lapa: atgriež signālus (HTML), ko datorā rāda zem saraksta blakus."""
    e, gv = _html.escape, fan_vartsargi(0)
    r = gv[gv["pid"] == int(pid)] if not gv.empty else gv
    if r.empty:
        st.markdown('<div class="fn-tuks">Goalie not found in the fantasy data.</div>', unsafe_allow_html=True)
        return ""
    r = r.iloc[0]
    kom, gs, pro = str(r["team"]), int(r["gs"]), ir_funkcija("pro")
    st.markdown(FAN_CSS, unsafe_allow_html=True)
    x = _fan_vg_vertibas([pid], [int(pid)]).get(int(pid)) or {}
    meta = (f'<span>{fan_logo(kom)}{e(kom)} · G{" · #" + x["num"] if x.get("num") else ""}</span>' + (f'<span>{r["rost"]:.0f}% rostered</span>' if pd.notna(r["rost"]) else "")
            + _fc_statuss(pid, not lapa) + fan_statuss_html(str(r["trauma"])))
    q = "".join(f"<div><b>{a}</b><small>{b}</small></div>" for a, b in ((int(r["w_vis"]), "W"), (fan_sk(r["sv"], "{:.3f}").lstrip("0"), "SV%"), (fan_sk(r["gaa"]), "GAA"), (int(r["so"]), "SO"))) if pro else ""
    augsa = _fc_augsa(pid, r["name"], kom, x.get("num", ""), e(da.pilns_nosaukums(kom)), meta,
                      f'<div class="fc-n"><div class="fc-nv"><b>{_fc_f(_fan_vg_starta_vertiba(r))}</b><small>{"Value" if fan_kategorijas() else "FP"} per start · season · {_fan_dsk(gs, "start")}</small></div>{f"<div class=fc-q>{q}</div>" if q else ""}</div>')
    if not pro:                                                               # free: augša + sezonas vērtība; pārējais – Pro (kā laukuma spēlētājiem)
        st.markdown(FC_CSS + _fc_ietvars(kom, augsa), unsafe_allow_html=True)
        st.markdown(pro_bloks("the full goalie card – season stats, this week's projected starts and opponents, last games."), unsafe_allow_html=True)
        return ""
    ned, a_ = fan_nedela(0), int(r["apst"])
    stab = _fc_stabini(x, lambda s: f'{ {"W": "win", "L": "loss", "O": "OT loss"}.get(s["dec"], "no decision")}, {s["sv"]:.0f} saves, {s["ga"]:.0f} GA{", shutout" if s["so"] else ""}')
    h = _fc_ietvars(kom, augsa + f'<div class="fc-ap"><div><div class="fc-u">Last 10 starts<i>dashed = season average</i></div>{stab}</div>'
                    f'<div><div class="fc-u">This week<i>{r["proj"]:.1f} projected starts · {_fan_dsk(int(r["wk"]), "game")}</i></div>{_fc_nedela(kom, ned, True)}</div></div>')
    n_k, ie_ = _fan_kom_aizvaditas(VERSIJA).get(kom, 0), fan_iepr_sezona()[1]
    h += '<div class="fc-fs">' + "".join(f'<div class="fc-fl"><small><span>{n}</span></small><b>{v}</b><i>{s}</i></div>' for n, v, s in (
        ("Starts", gs, f'{int(r["w_vis"])} W · {int(r["otl"])} OTL'), ("Save %", fan_sk(r["sv"], "{:.3f}"), f'{_fan_dsk(int(r["gp"]), "game")} played'), ("GAA", fan_sk(r["gaa"]), "goals against per 60 min"),
        ("Shutouts", int(r["so"]), "this season"))) + "</div>"
    sig = []
    if a_:
        sig.append(("zv", f"<b>Confirmed starter</b> in {_fan_dsk(a_, 'game')} this week."))
    if n_k >= 10:
        sig.append(("us", f"<b>Role:</b> started {r['dala'] * 100:.0f}% of the team's last 10 games."))
    else:                                                                     # (v1.1.161) sezonas sākums
        n_t = "no team games yet" if not n_k else (f'{_fan_dsk(gs, "start")} so far' if gs > n_k else (           # vairāk startu nekā komandai spēļu – atnācis no citas komandas
            f'started {gs} of the first {n_k} games' if n_k > 1 else ("started" if gs else "did not start") + " the only team game so far"))
        sig.append(("us", f"<b>Role:</b> {n_t}, {int(r['gs0'])} starts last season."))
    if gs < 5 and not ie_.empty and int(pid) in ie_.index and ie_.at[int(pid), "gs"] > 0:
        z = ie_.loc[int(pid)]
        sig.append(("ck", f'<b>Last season as a starter:</b> {int(z["gs"])} starts, {int(z["w"])} W, SV {fan_sk(z["sv"] / max(1.0, z["sv"] + z["ga"]), "{:.3f}")}, {int(z["so"])} SO – the projection leans on it until he has more starts.'))
    sig = _fc_signali_html(sig)
    h += f'<div class="fc-tel">{sig}</div>' if lapa else sig
    ps, rr = x.get("visas"), ""
    for s in (ps.tail(8).iloc[::-1].itertuples() if ps is not None else []):
        dec = {"W": '<span class="fn-pl z">W</span>', "L": '<span class="fn-pl s">L</span>', "O": '<span class="fn-pl o">OTL</span>'}.get(s.dec, "–")
        rr += (f'<tr><td>{e(s.d[5:10])}</td><td class="l">{"" if s.maj else "@"}{e(s.pret)}</td><td class="c">{"start" if s.st else "relief"}</td><td>{s.sa:.0f}</td><td>{s.sv:.0f}</td>'
               f'<td>{s.ga:.0f}</td><td>{fan_sk(s.sv / s.sa if s.sa else np.nan, "{:.3f}")}</td><td class="c">{dec}</td></tr>')
    det = ('<details class="fc-de"><summary>Last games <span>shots, saves, result</span></summary><div class="fn-tw"><table class="fn-tb fn-kt"><thead><tr><th>Date</th><th class="l">Opp</th><th class="c"></th>'
           f'<th>Shots</th><th>Saves</th><th>GA</th><th>SV %</th><th class="c">Result</th></tr></thead><tbody>{rr}</tbody></table></div></details>') if rr else '<span class="fc-tk">No games yet this season.</span>'
    st.markdown(FC_CSS + h + f'<div class="fc-ra">{det}{_fc_pilna_saite(pid, "g") if int(r.get("gp") or 0) > 0 else ""}</div>', unsafe_allow_html=True)
    return sig


# ---------------------------------------------------------------- saraksts blakus
def _fc_min_gp():
    """Cik spēļu 14 dienās vajag, lai spēlētāju salīdzinātu (sezonas pirmajās nedēļās – mazāk)."""
    return 4 if _fan_sezonas_speles(VERSIJA) >= 8 else max(1, int(_fan_sezonas_speles(VERSIJA) // 2))


FC_RINDAS_KOL = ["player_id", "name", "team", "pos", "status", "rostered", "delta7", "l14_gp", "l14_fp", "s_gp", "s_fp", "fpx"]


def _fc_rinda(r, sp, akt, veids="f"):
    """Saraksta rinda – visa ir saite. veids: "f" – forma (14 dienas), "r" – rostered %, "p" – prognoze."""
    e, pid = _html.escape, int(r["player_id"])
    st_ = FAN_STATUSS.get(str(r.get("status")))
    d7, g14 = r.get("delta7"), pd.to_numeric(r.get("l14_gp"), errors="coerce")
    if veids == "r":
        lab = f'<b>{fan_sk(r.get("rostered"), "{:.0f}")}%</b><span class="fc-dl g">▲ {d7:.1f}</span>'
    elif veids == "p" or not (g14 >= 1):
        lab = f'<b>{_fc_f(r.get("fpx"))}</b><span class="fc-dl n">projected</span>'
    else:                                                                    # visas sezonas spēles ir pēdējās 14 dienās – nav ar ko salīdzināt
        d_ = _fc_delta(r.get("l14_fp"), r.get("s_fp")) if pd.to_numeric(r.get("s_gp"), errors="coerce") > g14 else f'<span class="fc-dl n">{_fan_dsk(int(g14), "game")}</span>'
        lab = f'<b>{_fc_f(r.get("l14_fp"))}</b>{d_ or "<span class=fc-dl></span>"}'
    return (f'<a class="nav-a fc-r{" on" if pid == akt else ""}" data-nav="u:fantasy-card?p={pid}" href="{e(iekseja_saite("fantasy-card", p=pid))}" target="_blank" rel="noopener">'
            f'{fan_foto(pid, r["team"])}<div class="fc-rn"><b>{e(str(r["name"]))}</b><small>{e(str(r["team"]))} · {e(_fc_poz(pid, r["pos"]))}'
            f'{f" · <em>{st_[0]}</em>" if st_ else ""}</small></div>{_fc_likne(sp.get(pid))}<div class="fc-rv">{lab}</div></a>')


def _fc_vg_rinda(r, vsp, akt):
    """Mana komanda: vārtsarga rinda (vērtība vienā startā šosezon)."""
    e, pid = _html.escape, int(r["pid"])
    st_ = FAN_STATUSS.get(str(r.get("trauma")))
    return (f'<a class="nav-a fc-r{" on" if pid == akt else ""}" data-nav="u:fantasy-card?p={pid}" href="{e(iekseja_saite("fantasy-card", p=pid))}" target="_blank" rel="noopener">'
            f'{fan_foto(pid, r["team"])}<div class="fc-rn"><b>{e(str(r["name"]))}</b><small>{e(str(r["team"]))} · G{f" · <em>{st_[0]}</em>" if st_ else ""}</small></div>'
            f'{_fc_likne(vsp.get(pid))}<div class="fc-rv"><b>{_fc_f(_fan_vg_starta_vertiba(r))}</b><span class="fc-dl n">per start</span></div></a>')


def _fc_saraksti(df, mani):
    """[(nosaukums, tabula, rindas veids, ja tukšs)] – pirmais ir atvērts."""
    mgp, form = _fc_min_gp(), not fan_starpsezona()
    d = df.assign(_g=pd.to_numeric(df["l14_gp"], errors="coerce").fillna(0))
    d["_ir"] = (d["_g"] >= mgp) & (d["s_fp"] > 0) & form
    d["_ch"] = ((d["l14_fp"] - d["s_fp"]) / d["s_fp"].where(d["s_fp"] > 0)).where(d["_ir"] & (pd.to_numeric(d["s_gp"], errors="coerce") > d["_g"]))
    k_, v_ = ("l14_fp", "f") if d["_ir"].any() else ("fpx", "p")
    c = d[d["_ir"]] if v_ == "f" else d
    mans = d[d["player_id"].isin(mani)].sort_values(["_ch", "l14_fp" if v_ == "f" else "fpx", "fpx"], ascending=False, na_position="last")
    aizn = fan_ligas_aiznemtie()
    br = c[c["vesels"] & ~c["player_id"].isin(mani)]
    br = br[~br["player_id"].isin(aizn)] if aizn is not None else br[br["rostered"] <= 40]
    aug = d[d["delta7"] >= .5].sort_values("delta7", ascending=False).head(12)
    L = [("My team", mans, v_, "Set up your team in <b>My team</b> to see your players here."),
         ("Hot" if v_ == "f" else "Top", c.sort_values(k_, ascending=False).head(12), v_, "No games in the last 14 days."),
         ("Rising", aug, "r", "Nobody is being picked up more than usual this week."),
         ("Free agents", br.sort_values(k_, ascending=False).head(12), v_, "No free agents with enough games.")]
    return L if len(mans) else L[1:] + L[:1]


def _fc_saraksts_html(L, sp, akt, vg_rindas=()):
    """Cilnes strādā pārlūkā (radio pogas un CSS), bez lapas pārrēķina; redzamas 6 rindas, pārējās – "Show all". vg_rindas – mani vārtsargi (My team beigās)."""
    ctl = "".join(f'<input type="radio" class="fc-ti" name="fc-cilne" id="fc-c{i}">' for i in range(len(L)))
    cil = "".join(f'<label for="fc-c{i}">{_html.escape(L[i][0])}</label>' for i in range(len(L)))
    st_ = ""
    for i, (_nos, t, veids, tuks) in enumerate(L):      # noqa: B007
        rr = [_fc_rinda(r, sp, akt, veids) for r in t[FC_RINDAS_KOL].to_dict("records")] + (list(vg_rindas) if _nos == "My team" else [])
        sal = bool((pd.to_numeric(t["s_gp"], errors="coerce") > pd.to_numeric(t["l14_gp"], errors="coerce")).any())
        par = {"f": f'{fan_t("FP/G")} in the last 14 days{" · change vs season" if sal else ""}', "r": "ESPN rostered % · change in 7 days", "p": f'{fan_t("FP/G")} – projection'}[veids]
        st_ += (f'<div class="fc-ls l{i}">' + (f'<div class="fc-lp">{par}</div>' if rr else "") + ("".join(rr[:6]) or f'<div class="fc-tk">{tuks}</div>')
                + (f'<details class="fc-vl"><summary><span class="ld-a">Show all {len(rr)} ▾</span><span class="ld-z">Show less ▴</span></summary>{"".join(rr[6:])}</details>' if len(rr) > 6 else "") + "</div>")
    return f'<div class="fc-sr">{ctl}<div class="fc-ci">{cil}</div>{st_}</div>'


def _fc_izcelums(df, mani):
    """(rinda, uzraksts, ikona) lapas sākumam: mans spēlētājs, kurš uzlabojies visvairāk (vesels, pietiek spēļu, ne sliktāks par komandas vidu); ja neviens
    manāmi nav uzlabojies – labākais pēdējās 14 dienās; bez sastāva – karstākais līgā; pirms sezonas – labākais pēc prognozes."""
    der = df[df["vesels"] & (pd.to_numeric(df["l14_gp"], errors="coerce").fillna(0) >= _fc_min_gp()) & (df["s_fp"] > 0) & df["l14_fp"].notna()]
    deg = _fc_ik("deg", 15, 2.2, True)
    m = der[der["player_id"].isin(mani)]
    if fan_starpsezona() or der.empty or (mani and m.empty):
        x = df[df["player_id"].isin(mani)] if mani else df
        x = x if len(x) else df
        return x.sort_values("fpx", ascending=False).iloc[0], "Top projection<em> on your team</em>" if mani and len(df[df["player_id"].isin(mani)]) else "Top projection", _fc_ik("zv", 14, 2.2, True)
    if m.empty:
        return der.sort_values("l14_fp", ascending=False).iloc[0], "Hottest in the NHL", deg
    x = m[m["l14_fp"] >= m["l14_fp"].median()]
    x = x.assign(_c=(x["l14_fp"] - x["s_fp"]) / x["s_fp"]).sort_values("_c", ascending=False)
    if x["_c"].iloc[0] >= .10:
        return x.iloc[0], "Heating up<em> on your team</em>", deg
    return m.sort_values("l14_fp", ascending=False).iloc[0], "Best form<em> on your team</em>", _fc_ik("zv", 14, 2.2, True)


def lapa_fan_karte():
    """Fantasy card (/fantasy-card; ?p=<id> – atvērts spēlētājs, arī vārtsargs)."""
    fan_galva("Fantasy card", "Any player at a glance.", ligas=False, sanu=True)
    df = fan_speletaji()
    if df.empty:
        st.info("Fantasy data is not available yet.")
        return
    p = str(st.query_params.get("p") or st.query_params.get("g") or "")
    pid = int(p) if p.isdigit() else None
    vartsargs = pid is not None and "G" in (_fan_vienreiz("pozicijas", lambda: _fan_pozicijas(VERSIJA)).get(pid) or ())
    r = df[df["player_id"] == pid] if pid is not None and not vartsargs else df.iloc[0:0]
    st.markdown(FC_CSS + _fan_mekl_html("u:fantasy-card?p=", "Search any player…", veidi="pgt", cls=" fc-mk"), unsafe_allow_html=True)
    mani = fan_mani_ids()
    L = _fc_saraksti(df, mani)
    if vartsargs or len(r):
        r0, kick, ik = (r.iloc[0] if len(r) else None), "", ""
    else:
        r0, kick, ik = _fc_izcelums(df, mani)
        if pid is not None:
            st.markdown('<div class="fn-tuks" style="margin:-4px 2px 10px">This player is not in the fantasy data yet – showing your spotlight instead.</div>', unsafe_allow_html=True)
    akt = pid if vartsargs else int(r0["player_id"])
    sp = _fan_sp_vertibas({akt} | {int(x) for _n, t, _v, _t in L for x in t["player_id"]}, [akt])
    gb = _fan_vartsargi_bazi(VERSIJA)
    vg = gb[gb["pid"].isin(mani)].sort_values("gs", ascending=False).to_dict("records") if mani and not gb.empty else []
    vsp = _fan_vg_vertibas([x["pid"] for x in vg]) if vg else {}
    atv = vartsargs or bool(len(r))                                          # atvērts konkrēts spēlētājs (citādi – lapas sākums)
    iepr = _fan_iepr_kolonna(r0) if atv and not vartsargs else None
    sig = _fc_signali_html(_fan_signali(r0, iepr)) if atv and not vartsargs else ""                        # vārtsargam – no viņa kartītes
    k1, k2 = st.columns([2.32, 1], gap="medium")
    with k1, st.container(key="fc_kr"):
        if vartsargs:
            sig = fan_vartsarga_karte(pid, lapa=True)
        else:
            st.markdown(_fc_hero(r0, sp, kick or _html.escape(da.pilns_nosaukums(r0["team"])), poga=not atv, ikona=ik)
                        + (_fc_flizes(r0) + f'<div class="fc-tel">{sig}</div>' + _fc_visi_skaitli(r0, iepr) if atv else ""), unsafe_allow_html=True)
    with k2, st.container(key="fc_la"):
        st.markdown(_fc_saraksts_html(L, sp, akt, [_fc_vg_rinda(x, vsp, akt) for x in vg]) + (f'<div class="fc-dat">{sig}</div>' if sig else ""), unsafe_allow_html=True)
    _fan_mekl_dati_lapa()                                                    # meklētāja dati – beigās (tukšais kadrs augšā aizņēma vietu)


FC_CSS = """<style>
/* ===== Fantasy card (v1.1.164, makets A "Spotlight") ===== */
.fc-ik { flex: none; display: inline-block; vertical-align: -3px; }
.fc-h { container: fch / inline-size; position: relative; overflow: hidden; border-radius: 24px; border: 1px solid var(--d-b); box-shadow: var(--d-kart-ena); color: var(--d-t); box-sizing: border-box;
  background: radial-gradient(120% 130% at 0% 0%, color-mix(in srgb, var(--a) 46%, transparent), transparent 58%), radial-gradient(90% 120% at 100% 100%, color-mix(in srgb, var(--b) 27%, transparent), transparent 60%), var(--d-galva); }
html.gaiss .fc-h { background: radial-gradient(120% 130% at 0% 0%, color-mix(in srgb, var(--a) 24%, transparent), transparent 58%), radial-gradient(90% 120% at 100% 100%, color-mix(in srgb, var(--b) 18%, transparent), transparent 60%), #fff; }
.fc-h::before { content: ""; position: absolute; inset: 0; background: repeating-linear-gradient(115deg, rgba(255,255,255,.028) 0 2px, transparent 2px 22px); pointer-events: none; }
html.gaiss .fc-h::before { background: repeating-linear-gradient(115deg, rgba(11,31,74,.022) 0 2px, transparent 2px 22px); }
.fc-hi { position: relative; padding: 24px 26px 22px; }
.fc-t { display: grid; grid-template-columns: 190px minmax(0, 1fr); grid-template-rows: 1fr auto auto 1fr; grid-template-areas: "f ." "f x" "f n" "f ."; column-gap: 26px; align-items: center; }
.fc-f { grid-area: f; position: relative; width: 100%; aspect-ratio: 1; border-radius: 24px; overflow: hidden; background: linear-gradient(160deg, color-mix(in srgb, var(--a) 80%, #fff), var(--a) 48%, color-mix(in srgb, var(--a) 58%, #000));
  box-shadow: inset 0 0 0 2px color-mix(in srgb, var(--b) 70%, transparent), 0 14px 26px rgba(0,0,20,.32); }
.fc-f em { position: absolute; right: 12px; top: 8px; font: 900 62px/1 'Plus Jakarta Sans', 'Inter', sans-serif; font-style: normal; letter-spacing: -.02em; color: rgba(255,255,255,.26); }
.fc-f .fn-ft { position: absolute; inset: 0; width: 100%; height: 100%; border-radius: 0; background-color: transparent; background-size: cover; background-position: center bottom; }
.fc-x { grid-area: x; min-width: 0; } .fc-k em { font-style: normal; }
.fc-k { display: flex; align-items: center; gap: 7px; font: 800 11px/1.2 Inter, sans-serif; letter-spacing: .14em; text-transform: uppercase; color: var(--d-c); }
.fc-v { font: 300 40px/1.06 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif; letter-spacing: -.025em; margin: 9px 0 9px; color: var(--d-t); overflow-wrap: anywhere; } .fc-v b { font-weight: 800; }
.fc-m { display: flex; flex-wrap: wrap; align-items: center; gap: 7px 10px; font-size: 13.5px; color: var(--d-m); } .fc-m i { font-style: normal; font-weight: 700; } .fc-m i.g { color: var(--d-zals); } .fc-m i.r { color: var(--d-sark); }
.fc-m > span + span:not(.fc-st, .fn-st)::before { content: "·"; margin-right: 10px; color: var(--d-d); }
.fc-st { display: inline-flex; align-items: center; gap: 4px; font: 800 11px/1 Inter, sans-serif; padding: 5px 9px; border-radius: 99px; white-space: nowrap; max-width: 100%; box-sizing: border-box; }
.fc-st small { font-weight: 600; font-size: 11px; opacity: .8; overflow: hidden; text-overflow: ellipsis; } .fc-st small::before { content: "· "; }
.fc-st.m { background: color-mix(in srgb, var(--d-cf) 18%, transparent); color: var(--d-c); } .fc-st.f { background: color-mix(in srgb, var(--d-zf) 16%, transparent); color: var(--d-zals); } .fc-st.o { background: rgba(148,163,184,.16); color: var(--d-d); }
html.gaiss .fc-st.m { color: var(--d-c2); }
.fc-n { grid-area: n; display: flex; align-items: flex-end; gap: 20px; margin-top: 18px; min-width: 0; }
/* (v1.1.166) lielajos skaitļos parastie cipari, nevis tabulas (tabular-nums): tabulas "1" šim fontam ir ar pēdu, un blakus divi vieninieki saplūda */
.fc-nv b { display: block; font: 800 58px/.9 'Plus Jakarta Sans', 'Inter', sans-serif; letter-spacing: -.02em; } .fc-nv small { display: block; margin-top: 10px; font-size: 12px; font-weight: 600; color: var(--d-d); }
.fc-dl { font: 800 12px/1 Inter, sans-serif; white-space: nowrap; color: var(--d-d); } .fc-dl.g { color: var(--d-zals); } .fc-dl.r { color: var(--d-sark); }
.fc-dv { padding-bottom: 2px; } .fc-dv .fc-dl { font-size: 13px; } .fc-dv small { display: block; margin-top: 7px; font-size: 12px; line-height: 1.3; color: var(--d-d); }
.fc-q { display: flex; margin-left: auto; } .fc-q > div { padding: 2px 16px; border-left: 1px solid var(--d-b); } .fc-q > div:last-child { padding-right: 0; }
.fc-q b { display: block; font: 800 21px/1 Inter, sans-serif; } .fc-q small { display: block; margin-top: 7px; font: 700 10.5px/1 Inter, sans-serif; letter-spacing: .08em; color: var(--d-d); }
.fc-ap { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.05fr); gap: 26px; margin-top: 22px; padding-top: 18px; border-top: 1px solid var(--d-b); }
.fc-u { display: flex; justify-content: space-between; gap: 10px; margin: 0 0 11px; font: 700 12px/1.2 Inter, sans-serif; color: var(--d-m); } .fc-u i { font-style: normal; font-weight: 600; color: var(--d-d); }
.fc-bs { position: relative; display: grid; grid-template-columns: repeat(10, minmax(0, 1fr)); gap: 6px; height: 122px; }
.fc-bs::after { content: ""; position: absolute; left: 0; right: 0; bottom: calc(17px + (100% - 17px) * var(--v)); border-top: 1.5px dashed var(--d-m); opacity: .7; pointer-events: none; }
.fc-b { display: flex; flex-direction: column; height: 100%; min-width: 0; outline: none; cursor: help; } .fc-b i { position: relative; flex: 1; }
.fc-b u { position: absolute; left: 0; right: 0; bottom: calc(100% * var(--z)); height: calc(100% * var(--h)); border-radius: 5px 5px 2px 2px; background: var(--d-cf); opacity: .32; transition: opacity .12s; }
.fc-b.v u { opacity: 1; } .fc-b.n u { background: var(--d-sf); border-radius: 2px 2px 5px 5px; opacity: .75; }
.fc-b small { flex: none; height: 17px; font: 600 10px/21px Inter, sans-serif; text-align: center; color: var(--d-d); }
.fc-b:is(:hover, :focus) u { opacity: .75; } .fc-b:is(:hover, :focus)::after { content: attr(data-tip); position: absolute; left: 0; bottom: calc(100% + 4px); z-index: 20; box-sizing: border-box; width: max-content; max-width: min(100%, 260px); padding: 7px 10px;
  border-radius: 10px; font: 600 12px/1.4 Inter, sans-serif; color: var(--d-t); background: #0d1459; border: 1px solid var(--d-b); box-shadow: 0 10px 24px rgba(0,0,20,.45); pointer-events: none; }
.fc-b:nth-child(n+6):is(:hover, :focus)::after { left: auto; right: 0; } html.gaiss .fc-b:is(:hover, :focus)::after { background: #fff; box-shadow: 0 10px 24px rgba(11,31,74,.18); }
.fc-ned { display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); gap: 6px; }
.fc-d { position: relative; text-align: center; border-radius: 10px; padding: 8px 2px 8px; background: var(--d-flise); border: 1px solid var(--d-b2); min-width: 0; }
.fc-d small { display: block; font: 700 10.5px/1 Inter, sans-serif; color: var(--d-m); margin-bottom: 7px; } .fc-d b { display: block; font: 800 12.5px/1 Inter, sans-serif; color: var(--d-d); white-space: nowrap; }
.fc-d.sp { background: color-mix(in srgb, var(--d-cf) 12%, transparent); border-color: color-mix(in srgb, var(--d-cf) 32%, transparent); } .fc-d.sp b { color: var(--d-t); } .fc-d.z b { color: var(--d-zals); } .fc-d.s b { color: var(--d-sark); } html:not(.gaiss) .fc-d.s b { color: #fda4a4; }
.fc-d.vg::after { content: ""; position: absolute; left: 22%; right: 22%; bottom: 0; height: 2px; border-radius: 2px; background: #34d399; } .fc-d.sd { outline: 2px solid var(--d-c); outline-offset: -1px; } .fc-d.pg { opacity: var(--d-pag); }
.fc-d em { display: block; margin-top: 5px; font: 800 9px/1 Inter, sans-serif; letter-spacing: .02em; color: var(--d-dz); }
a.nav-a.fc-go { display: flex; width: max-content; align-items: center; gap: 8px; height: 40px; margin: 16px 0 0 auto; padding: 0 16px; box-sizing: border-box; border-radius: 12px; background: var(--d-c); color: #04122b !important; font: 800 13.5px/1 Inter, sans-serif; transition: filter .12s; }
html.gaiss a.nav-a.fc-go { color: #fff !important; } a.nav-a.fc-go:hover { filter: brightness(1.12); }
@media (min-width: 1101px) { .stApp .fc-h.ar-go > .fc-hi { display: flex; flex-direction: column; box-sizing: border-box; min-height: 505px; } .fc-h.ar-go .fc-ap { flex: 1; } .fc-h.ar-go .fc-ap > div { display: flex; flex-direction: column; } .fc-h.ar-go .fc-bs { flex: 1; height: auto; min-height: 122px; }
  .fc-h.ar-go .fc-go { margin-top: auto; } }      /* sākumā – tikpat augsta kā saraksts blakus */
/* rādītāju flīzes, signāli, visi skaitļi */
.fc-fs { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px; margin-top: 16px; } @media (min-width: 641px) { .fc-fs { grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); } } @media (min-width: 1100px) { .fc-fs { grid-template-columns: repeat(4, minmax(0, 1fr)); } }
.fc-fl, .fc-sg, .fc-sr { background: var(--d-galva); border: 1px solid var(--d-b); border-radius: 18px; box-shadow: var(--d-kart-ena); box-sizing: border-box; min-width: 0; color: var(--d-t); }
.fc-fl { padding: 14px 16px 13px; } .fc-fl > small { display: flex; justify-content: space-between; align-items: center; gap: 6px; font-size: 12px; font-weight: 600; line-height: 1.2; color: var(--d-d); white-space: nowrap; } .fc-fl > small > span:first-child { min-width: 0; overflow: hidden; text-overflow: ellipsis; }
.fc-fl > b { display: block; margin: 9px 0 7px; font: 800 25px/1 'Plus Jakarta Sans', 'Inter', sans-serif; letter-spacing: -.01em; } .fc-fl > i { display: block; font-style: normal; font-size: 11.5px; line-height: 1.2; color: var(--d-d); }
.fc-sg { padding: 16px 18px 8px; margin-top: 16px; } .fc-sg > .fc-u { font-size: 14px; font-weight: 800; color: var(--d-t); margin-bottom: 9px; }
.fc-sg > div { display: flex; gap: 10px; padding: 9px 0; border-top: 1px solid var(--d-b2); font-size: 13.5px; line-height: 1.45; color: var(--d-m); } .fc-sg > div b { color: var(--d-t); } .fc-sg .fc-ik { color: var(--d-c); margin-top: 2px; }
.fc-ra { container: fcr / inline-size; position: relative; margin-top: 16px; } a.nav-a.fc-pl { position: absolute; top: 0; right: 0; } @container fcr (max-width: 420px) { a.nav-a.fc-pl { position: static; margin-top: 10px; } }
.fc-de > summary, a.nav-a.fc-pl { display: flex; align-items: center; gap: 8px; width: max-content; max-width: 100%; box-sizing: border-box; padding: 10px 14px; border-radius: 12px; border: 1px solid var(--d-b); background: var(--d-flise); cursor: pointer; list-style: none;
  font: 700 13.5px/1.2 Inter, sans-serif; color: var(--d-t); transition: background .12s; } .fc-de > summary::-webkit-details-marker { display: none; } .fc-de > summary::after { content: "▾"; color: var(--d-c); } .fc-de[open] > summary::after { content: "▴"; }
.fc-de > summary span { font-weight: 500; color: var(--d-d); } a.nav-a.fc-pl { color: var(--d-t) !important; } a.nav-a.fc-pl .fc-ik { color: var(--d-c); } .fc-de > summary:hover, a.nav-a.fc-pl:hover { background: rgba(148,163,184,.17); } .fc-de .fn-tw { margin: 12px 0 0; }
.fc-tk { padding: 14px 10px; font-size: 13.5px; line-height: 1.45; color: var(--d-d); } .fc-tk b { color: var(--d-t); }
/* saraksts blakus: cilnes ar radio pogām (bez pārrēķina); ja neviena nav nospiesta – pirmā */
.fc-sr { padding: 14px 10px 10px; border-radius: 24px; } .fc-ti { position: absolute; opacity: 0; width: 0; height: 0; pointer-events: none; }
.fc-ci { display: flex; gap: 2px; padding: 3px; margin: 0 4px 8px; border-radius: 12px; background: var(--d-seg); border: 1px solid var(--d-b); }
.fc-ci label { flex: 1 1 auto; margin: 0; padding: 9px 4px; border-radius: 9px; text-align: center; font: 700 12px/1 Inter, sans-serif; color: var(--d-m); white-space: nowrap; cursor: pointer; transition: background .12s; }
.fc-ci label:hover { background: var(--d-seg-h); color: var(--d-t); } .fc-ls { display: none; }
.fc-sr:not(:has(.fc-ti:checked)) .fc-ls.l0, .fc-sr:has(#fc-c0:checked) .fc-ls.l0, .fc-sr:has(#fc-c1:checked) .fc-ls.l1, .fc-sr:has(#fc-c2:checked) .fc-ls.l2, .fc-sr:has(#fc-c3:checked) .fc-ls.l3 { display: block; }
.fc-sr:not(:has(.fc-ti:checked)) label[for="fc-c0"], .fc-sr:has(#fc-c0:checked) label[for="fc-c0"], .fc-sr:has(#fc-c1:checked) label[for="fc-c1"], .fc-sr:has(#fc-c2:checked) label[for="fc-c2"], .fc-sr:has(#fc-c3:checked) label[for="fc-c3"] {
  background: var(--d-seg-akt); color: var(--d-t); box-shadow: inset 0 0 0 1px var(--d-seg-loks); }
.fc-lp { margin: 0 10px 4px; font-size: 11.5px; line-height: 1.3; color: var(--d-d); }
.fc-ti:focus-visible ~ .fc-ci { outline: 2px solid var(--d-c); outline-offset: 2px; }
a.nav-a.fc-r { display: grid; grid-template-columns: 38px minmax(0, 1fr) auto minmax(52px, auto); gap: 11px; align-items: center; padding: 8px 10px; border-radius: 13px; color: var(--d-t) !important; transition: background .12s; }
@media (hover: hover) { a.nav-a.fc-r:hover { background: rgba(148,163,184,.13); } } a.nav-a.fc-r:active { background: rgba(148,163,184,.24); } a.nav-a.fc-r:focus-visible { outline: 2px solid var(--d-c); outline-offset: -2px; }
@media (max-width: 374px) { a.nav-a.fc-r { grid-template-columns: 34px minmax(0, 1fr) auto auto; gap: 8px; padding: 8px 7px; } .fc-r .fn-ft { width: 34px; height: 34px; } .fc-r svg { width: 42px; } }
a.nav-a.fc-r.on { background: color-mix(in srgb, var(--d-cf) 12%, transparent); box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--d-cf) 36%, transparent); }
.fc-r .fn-ft { width: 38px; height: 38px; } .fc-rn { min-width: 0; } .fc-rn b { display: block; font-size: 14px; font-weight: 700; line-height: 1.3; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.fc-rn small { display: block; font-size: 11.5px; line-height: 1.25; color: var(--d-d); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; } .fc-rn em { font-style: normal; font-weight: 700; color: var(--d-sark); }
.fc-l { color: var(--d-c); display: block; } .fc-rv { text-align: right; } .fc-rv b { display: block; font: 800 15px/1.15 Inter, sans-serif; font-variant-numeric: tabular-nums; margin-bottom: 4px; } .fc-rv .fc-dl { font-size: 11.5px; } .fc-rv .fc-dl.n { font-weight: 600; font-size: 11px; }
.fc-vl > summary { list-style: none; cursor: pointer; margin: 4px 4px 2px; padding: 9px; border-radius: 10px; text-align: center; font: 700 12.5px/1 Inter, sans-serif; color: var(--d-c); } .fc-vl > summary::-webkit-details-marker { display: none; } .fc-vl > summary:hover { background: var(--d-seg-h); }
.fc-vl .ld-z, .fc-vl[open] .ld-a { display: none; } .fc-vl[open] .ld-z { display: inline; } .fc-vl[open] { display: flex; flex-direction: column; } .fc-vl[open] > summary { order: 9; }
/* galva: pa kreisi virsraksts, pa labi līgas kartīte; meklētājs visā platumā */
.mekl-inl.fc-mk { max-width: none; margin: 0 0 16px; min-height: 54px; } .mekl-inl.fc-mk .mekl-lauks { height: 54px; border-radius: 16px; padding: 0 14px 0 18px; } .mekl-inl.fc-mk .mekl-sar { top: 60px; } .mekl-inl.fc-mk .mekl-in { font-size: 16px; }
@media (hover: hover) and (min-width: 761px) { .mekl-inl.fc-mk .mekl-lauks::after { content: "/"; flex: none; padding: 5px 9px; border-radius: 7px; border: 1px solid var(--d-b); background: var(--d-flise); font: 700 12px/1 Inter, sans-serif; color: var(--d-d); }
  .mekl-inl.fc-mk .mekl-lauks:focus-within::after { display: none; } .mekl-inl.fc-mk:not(:focus-within, .atv) .mekl-x { display: none; } }
.st-key-fc_kr, .st-key-fc_la { gap: 12px !important; } :is(.st-key-fc_kr, .st-key-fc_la) [data-testid="stMarkdownContainer"] { margin-bottom: 0 !important; }
.fc-tel { display: none; }
@container fch (max-width: 640px) {
  .fc-hi { padding: 18px 16px 16px; } .fc-t { grid-template-columns: 112px minmax(0, 1fr); grid-template-rows: auto auto; grid-template-areas: "f x" "n n"; column-gap: 14px; align-items: start; } .fc-k em { display: none; } .fc-f { border-radius: 18px; } .fc-f em { font-size: 38px; right: 8px; top: 6px; }
  .fc-v { font-size: 27px; margin: 7px 0; } .fc-m > span + span:not(.fc-st, .fn-st)::before { display: none; } .fc-m { gap: 6px 9px; }
  .fc-n { flex-wrap: wrap; gap: 14px 18px; margin-top: 16px; } .fc-nv b { font-size: 46px; } .fc-q { margin: 0; width: 100%; } .fc-q > div { flex: 1; padding: 2px 6px 2px 14px; } .fc-q > div:first-child { border: 0; padding-left: 0; }
  .fc-ap { grid-template-columns: minmax(0, 1fr); gap: 18px; margin-top: 16px; padding-top: 16px; } .fc-ned { gap: 4px; } .fc-d b { font-size: 11px; } .fc-bs { height: 104px; gap: 4px; }
}
@container fch (max-width: 350px) { .fc-d b { font-size: 10.3px; letter-spacing: -.02em; } .fc-ned { gap: 3px; } }
@container fch (min-width: 641px) and (max-width: 760px) { .fc-t { grid-template-columns: 150px minmax(0, 1fr); column-gap: 20px; } .fc-v { font-size: 33px; } .fc-n { gap: 14px; } .fc-nv b { font-size: 48px; } .fc-q > div { padding: 2px 10px; } .fc-ap { gap: 20px; } .fc-ned { gap: 4px; } .fc-d b { font-size: 11px; } }
@media (max-width: 1100px) { [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] .fc-sr) { flex-wrap: wrap; } [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] .fc-sr) > [data-testid="stColumn"] { flex: 1 1 100% !important; min-width: 100% !important; }
  .fc-tel { display: block; } .fc-dat { display: none; } }
@media (max-width: 640px) { .fc-fs { grid-template-columns: 1fr 1fr; gap: 10px; } .fc-fl { padding: 12px 11px 12px 12px; } .fc-fl > small { font-size: 11px; gap: 4px; } .fc-fl .fc-dl { font-size: 11px; } .fc-fl > b { font-size: 23px; } .mekl-inl.fc-mk { margin-bottom: 12px; min-height: 50px; } .mekl-inl.fc-mk:not(.atv) .mekl-lauks { height: 50px; } }
</style>"""
