# NHL stats – lapas/fantasy/streameri.py: šī vakara sākuma vārtsargi (Daily Faceoff + mūsu prognoze) – Overview kartīte un tabula Pickups lapā.
# (v1.1.169) Agrākās lapas Streamers un Goalie streams tagad ir Pickups lapā (pickups.py).
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.


# ---------------------------------------------------------------- (v1.1.122) šī vakara sākuma vārtsargi
def _fan_sakuma_rindas():
    """Spēļu diena (šodiena ET vai nākamā ar spēlēm) un tās spēles: [(sākums UTC, viesi, mājinieki)]."""
    k = KAL[["datums", "majas_komanda", "viesu_komanda", "sakuma_laiks_utc"]].copy() if KAL is not None and not KAL.empty else pd.DataFrame()
    if k.empty:
        return None, []
    k["t"] = pd.to_datetime(k["sakuma_laiks_utc"], utc=True, errors="coerce")
    k = k[k["t"] > pd.Timestamp.now(tz="UTC") - pd.Timedelta(hours=3)]
    if k.empty:
        return None, []
    k["d"] = k["t"].dt.tz_convert(FAN_ET).dt.date
    k = k[k["d"] >= fan_sodien()]                                      # (v1.1.160) pēc pusnakts (ET) – jau jaunā diena, lai gan pēdējā spēle vēl rit
    if k.empty:
        return None, []
    d0 = k["d"].min()
    x = k[k["d"] == d0].sort_values("t")
    return d0, [(r.t, str(r.viesu_komanda), str(r.majas_komanda)) for r in x.itertuples()]


def _fan_lv_laiks(t_):
    """(v1.1.141) Laiks Rīgā: šodien – "19:56", senāk – "19:56 · 16 h ago" (bez "yesterday"; ja tikai HH:MM, vakardienas
    apstiprinājums izskatītos kā laiks nākotnē)."""
    try:
        t = pd.Timestamp(t_)
        t = (t if t.tzinfo else t.tz_localize("UTC")).tz_convert(da.LV_TZ)
    except Exception:
        return ""
    tagad = pd.Timestamp.now(tz=da.LV_TZ)
    hm = t.strftime("%H:%M")
    if t.date() == tagad.date():
        return hm
    h = max(0, int((tagad - t).total_seconds() // 3600))
    return f"{hm} · {h} h ago" if h < 48 else f"{hm} · {h // 24} days ago"


def _fan_sakuma_dati():
    """(v1.1.125) Kopīgi dati tabulai un Overview kartītei: (diena, spēles, ieraksti pa komandām, apstiprināti, pēdējā pārbaude).
    Ieraksts: dict(kom, pret, vards, pid, kl, tx, lk, zim, gr, sakums)."""
    d0, speles = _fan_sakuma_rindas()
    if not speles:
        return None
    s = da.ielasit_tabulu("vartsargi_sakuma")
    info, parb = {}, ""
    if s is not None and not s.empty:
        s = s.copy()
        s["_d"] = pd.to_datetime(s["datums_et"], errors="coerce").dt.date
        s = s[s["_d"] == d0]
        for r in s.sort_values("ielade").itertuples():
            info[str(r.komanda)] = (_fan_vartsargu_vardi(VERSIJA).get(fan_vards_norm(r.vartsargs), str(r.vartsargs)), str(r.statuss), str(getattr(r, "statusa_laiks", "") or ""))
        if "ielade" in s and not s.empty:
            parb = _fan_lv_laiks(pd.to_datetime(s["ielade"], utc=True, errors="coerce").max())
    gb = _fan_vartsargi_bazi(VERSIJA)
    pec_v = {(str(r.name), str(r.team)): r for r in gb.itertuples()} if not gb.empty else {}
    pec_id = {int(r.pid): r for r in gb.itertuples()} if not gb.empty else {}
    plans = fan_startu_plans()                                              # (v1.1.160) mūsu prognoze: pēdējie starti, atpūta, B2B, traumas
    mani = fan_mani_ids() if "fan_mani_ids" in globals() else set()
    aizn = fan_ligas_aiznemtie() if "fan_ligas_aiznemtie" in globals() else None

    def ieraksts(kom, pret, t0):
        i_ = info.get(kom)
        if i_:
            vards, stt, sl = i_
            stl = stt.lower()
            kl, tx = ("ok", "✓ Confirmed") if stl.startswith("confirm") else (("lk", stt) if ("likely" in stl or "expected" in stl) else ("un", stt))
            lk = _fan_lv_laiks(sl) if sl and sl != "nan" else ""
        else:
            pp = {p_: q for p_, q in plans.get((kom, d0), {}).items() if p_ in pec_id}
            if not pp:
                return None
            pm = max(pp, key=pp.get)
            vards, kl, tx, lk = str(pec_id[pm].name), "pr", f"Projected · {pp[pm] * 100:.0f}%", ""
        r_ = pec_v.get((vards, kom))
        pid = int(r_.pid) if r_ is not None else None
        zim, rost = "", (float(r_.rost) if r_ is not None and pd.notna(r_.rost) else None)
        if pid and pid in mani:
            zim = "yours"
        elif pid and aizn is not None and pid not in aizn:
            zim = "FA"
        gr = {"z": "easy matchup", "s": "tough matchup"}.get(fan_pretinieka_klase(pret, True), "")
        return dict(kom=kom, pret=pret, vards=vards, pid=pid, kl=kl, tx=tx, lk=lk, zim=zim, gr=gr, rost=rost, sakums=t0, liga=aizn is not None)
    ier = {}
    for t_, v, m in speles:
        ier[v] = ieraksts(v, m, t_)
        ier[m] = ieraksts(m, v, t_)
    apst = sum(1 for k_ in ier.values() if k_ and k_["kl"] == "ok")            # (v1.1.159) tikai vēl nebeigušās spēles, kas ir tabulā
    return d0, speles, ier, apst, parb


def fan_sakuma_kopsavilkums():
    """(v1.1.123) Overview: (dienas nosaukums, apstiprināti, vārtsargu skaits, pēdējā pārbaude) vai None."""
    x = _fan_sakuma_dati()
    if not x:
        return None
    d0, speles, _, apst, parb = x
    dien = "tonight" if d0 == fan_sodien() else f"{DN_EN[d0.weekday()]} {d0.day}"
    return dien, apst, 2 * len(speles), parb


def fan_sakuma_overview_html():
    """(v1.1.125) Overview kartīte (variants C): "8 of 22 confirmed" + tikai tavi un brīvie (FA) vārtsargi, kas spēlē šovakar.
    Bez pieslēgtas līgas – apstiprinātie ar < 50% rostered. Visu spēļu tabula – Pickups lapā (Goalies)."""
    e = _html.escape
    x = _fan_sakuma_dati()
    if not x:
        return ""
    d0, speles, ier, apst, parb = x
    dien = "tonight" if d0 == fan_sodien() else f"{DN_EN[d0.weekday()]} {d0.day}"
    vis = [r for r in ier.values() if r]
    tavi = [r for r in vis if r["zim"] == "yours"]
    if vis and vis[0]["liga"]:
        citi = [r for r in vis if r["zim"] == "FA" and r["kl"] in ("ok", "lk")]
        citi_v = "Free agents"
    else:
        citi = [r for r in vis if r["kl"] == "ok" and r["zim"] != "yours" and (r["rost"] is None or r["rost"] < 50)]
        citi_v = "Confirmed, under 50% rostered"
    sv = {"ok": 0, "lk": 1}
    citi = sorted(citi, key=lambda r: (sv.get(r["kl"], 2), r["gr"] != "easy matchup", r["rost"] or 0))[:4]

    def rinda(r):
        nos = fan_vartsarga_saite(r["pid"], r["vards"], "fantasy") if r["pid"] else e(r["vards"])
        z = {"yours": '<span class="fn-sgz tavs">yours</span>', "FA": '<span class="fn-sgz fa">FA</span>'}.get(r["zim"], "")
        if not z and r["rost"] is not None:
            z = f'<span class="fn-sgz">{r["rost"]:.0f}% rost</span>'
        st_ = f'<span class="fn-sgs {r["kl"]}">{e(r["tx"] if r["kl"] != "pr" else "Projected")}</span>{" · " + e(r["lk"]) if r["lk"] and r["kl"] == "ok" else ""}'
        return (f'<div class="fn-sgo-r"><div class="n">{fan_logo(r["kom"])}<b>{nos}</b>{z}</div>'
                f'<small>vs {e(r["pret"])}{" · " + r["gr"] if r["gr"] else ""} · {st_}</small></div>')
    h = ""
    if tavi:
        h += '<div class="fn-sgo-v">Your goalies</div>' + "".join(rinda(r) for r in tavi)
    if citi:
        h += f'<div class="fn-sgo-v">{e(citi_v)}</div>' + "".join(rinda(r) for r in citi)
    if not h:
        h = '<div class="fn-tuks">None of your goalies or free agents are confirmed yet.</div>'
    href = iekseja_saite("pickups", pk="G")
    return (f'<div class="fn-sgo"><div class="fn-sgo-h"><div class="t"><b>Starting goalies {e(dien)}</b>'
            f'<small><b class="sk">{apst}/{2 * len(speles)}</b> confirmed{" · checked " + e(parb) if parb else ""}</small></div>'
            f'<a class="nav-a fn-sgo-a" data-nav="u:pickups?pk=G" href="{e(href)}" target="_blank" rel="noopener">All games ›</a></div>'
            f'{h}</div>')


def fan_sakuma_tabula_html(lapa):
    """Visu šī vakara spēļu sākuma vārtsargi (HTML): Daily Faceoff statuss (Confirmed / Likely / …) ar laiku; ja nav ziņu – mūsu prognoze pēc
    startu daļas. Atzīmes: tavs (sastāvā), FA (brīvs tavā līgā), pretinieka grūtība. Dati atjaunojas pirms spēlēm ik 30 min. lapa – kur atvērt kartīti."""
    e = _html.escape
    x = _fan_sakuma_dati()
    if not x:
        return ""
    _d0, speles, ier, _apst, _parb = x

    def laiks(t_):
        try:
            return pd.Timestamp(t_).tz_convert(da.LV_TZ).strftime("%H:%M")
        except Exception:
            return ""

    def suna(kom):
        r = ier.get(kom)
        if not r:
            return '<span class="fn-tuks">–</span>'
        nos = fan_vartsarga_saite(r["pid"], r["vards"], lapa) if r["pid"] else e(r["vards"])
        z = {"yours": '<span class="fn-sgz tavs">yours</span>', "FA": '<span class="fn-sgz fa">FA</span>'}.get(r["zim"], "")
        if not z and not r["liga"] and r["rost"] is not None:
            z = f'<span class="fn-sgz">{r["rost"]:.0f}% rost</span>'
        return (f'<div class="fn-sg"><div class="fn-sg-n"><b>{nos}</b>{z}</div>'
                f'<small><span class="fn-sgs {r["kl"]}">{e(r["tx"])}</span>{" · " + e(r["lk"]) if r["lk"] else ""}'
                f'{" · " + r["gr"] if r["gr"] else ""}</small></div>')
    rindas = "".join(
        f'<tr><td class="l"><b>{laiks(t_)}</b><small>{fan_logo(v)}{e(v)} @<br>{fan_logo(m)}{e(m)}</small></td>'
        f'<td class="l">{suna(v)}</td><td class="l">{suna(m)}</td></tr>' for t_, v, m in speles)
    return (fan_tabulas_ietvars(f'<thead><tr>{fan_th("Game", "l")}{fan_th("Away", "l")}{fan_th("Home", "l")}</tr></thead><tbody>{rindas}</tbody>', "fn-sgt")
            + '<div class="fn-piez">From Daily Faceoff, checked every 30 minutes before games – refresh the page for the latest. '
              '✓ Confirmed – announced by the team or beat reporters (with the time it was announced; often already the day before); '
              'Likely – expected but not confirmed; Projected – no report yet, our estimate from recent starts, rest, back-to-backs and injuries. '
              '<b>yours</b> – on your roster, <b>FA</b> – free agent in your league. Times – Riga.</div>')
