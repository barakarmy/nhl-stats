# NHL stats – lapas/fantasy/pickups.py: Pickups /pickups (kopš v1.1.169) – agrāk trīs lapas: Waiver wire, Streamers un Goalie streams.
# Makets A: kreisajā pusē labākie brīvie aģenti ar nedēļas dienām, labajā – ko izvēlētais dod tavam sastāvam un kurš tā dēļ iet prom.
#   fan_pk_dati() sagatavo datu paku, pārlūkā skripts FAN_PK_JS visu rāda un pārrēķina uzreiz – bez lapas pārlādes. Skaitļi ir tie paši, kas
#   Action feed (mana_komanda.py fan_gajieni): sastāvs katrai dienai kā fan_optimizet, uzvaras iespēja kā fan_kat_prognoze / fan_punktu_prognoze.
#   Dienas, kurās pievienotais vairs nevar spēlēt (šovakar spēles jau sākušās), pārlūks nerēķina – to daļa nāk no šejienes.
#   "Try in my lineup" → My team ar šo maiņu (session_state["fan_try"]). Saite ar ?tadd=&tdrop= (Action feed "Open ›") atver maiņu panelī.
#   Izvēlētais laiks un filtrs paliek pārlūkā (sessionStorage). Bez sastāva – brīvie aģenti pēc prognozes; free plānā – trīs labākie.
# Vecās adreses /waivers, /streamers, /goalie-streams pāradresē uz šejieni (lapa_fan_uz_pickups).
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

FAN_PK_LAUK, FAN_PK_VG = 170, 34      # cik brīvo laukuma spēlētāju un vārtsargu saņem pārlūks (pēc FP/G un gaidāmajiem startiem)
FAN_PK_SAITES = {"waivers": "", "streamers": "0", "goalie-streams": "G"}      # vecā adrese → sākuma skats (?pk=)


def _fan_pk_sk(x, n=2):
    """Skaitlis datu pakai vai None."""
    try:
        x = float(x)
        return None if x != x else round(x, n)
    except Exception:
        return None


def _fan_pk_macs(rindas, vietas, nob, rez, kats, no, slegti):
    """Mača izejas skaitļi vienai nedēļai: punktu līgā pr = [starpība, mana dispersija, pretinieka dispersija]; kategoriju līgā kb = {v, d – mani sagaidāmie un
    dispersija pa kategorijām, s – [starti, metieni, ielaistie, atvairītie, ielaisto dispersija, spēles, minūtes], i – katras kategorijas izejas skaitļi un pretinieks,
    gs – [startu minimums, jau, pretinieka iespēja to sasniegt], g0 – šovakara starti, ko pārlūks nerēķina}. Mača nav – {}. slegti – kuru spēle jau sākusies."""
    md = fan_maca_dati(nob, kategorijas=bool(kats))
    if md.get("kluda"):
        return {}
    if not kats:
        pg = fan_punktu_prognoze(md, vietas, rez, nob)
        return {"pr": [round(pg["py"] - pg["po"], 4), round(rez["disp"], 4), round(pg["r2"]["disp"], 4)], "pn": md["pret_nos"]}
    k0 = fan_kat_prognoze(md, rindas, vietas, rez, nob)
    y, r5 = k0["y"], lambda x: None if x is None else round(float(x), 6)
    return {"pn": md["pret_nos"], "kb": {"v": [r5(y["v"].get(k)) for k in kats], "d": [r5(y["var"].get(k)) for k in kats],
            "s": [r5(y[k]) for k in ("eg", "sa", "ga", "sv", "v_ga", "n", "toi")], "i": [[r5(x) for x in k0["iek"][k]] for k in kats],
            "gs": [k0["gs"][0], int(k0["gs"][1] or 0), r5(k0["gs"][2])],
            "g0": [r5(p_) for i, x_ in rez["g_st"].items() for d_, p_ in x_.items() if (d_ - rez["ned"]["sodien"]).days < (1 if i in slegti else no)]}}


def _fan_pk_zinas(nedelas, no_, ad):
    """Ko lietotājam zināt par papildinājumiem: {"b": kāpēc šonedēļ vairs nevar | "", "r": no kuras dienas pievienotais spēlē | "", "n": cik papildinājumu
    nākamajā mačā | None, "x": 1 – sezonas limits iztērēts}."""
    atj, sez = _fan_adds_atjaunojas(), _fan_adds_sez_nav() or bool(ad and ad.get("sez") and ad.get("atl") == 0)
    rit = ""
    if no_ and any(x[0] >= (no_ - fan_sodien()).days and x[3] for x in nedelas[0]["d"]):
        sp_ = _fan_spelu_diena_no(no_) or no_
        rit = f"Today's games have started – a player you add now can play from {DN_EN[sp_.weekday()]} {sp_.day}."
    return {"b": _fan_adds_nav(), "r": rit, "n": atj[1] if atj else None, "x": 1 if sez else 0}


def fan_pk_dati():
    """Datu paka pārlūka daļai (FAN_PK_JS) vai None. P – spēlētāji {id: n vārds, t komanda, p pozīcija, g FP/G (vārtsargam – startā), v vērtība līdz sezonas beigām,
    gl atlikušās spēles, e derīgās vietas, r rostered %, d7 – tā izmaiņa nedēļā, s / l – FP/G sezonā / 14 dienās, dt – spēles laika izmaiņa, k likmes pa kategorijām,
    q dispersija, st {diena: starta varbūtība}, cf – apstiprinātie starti, nd / ld – no / līdz kurai dienai ir komandā, wv – waivers diena; manējiem: o, out, is (IR vietā), nc (neizmetams),
    sg (≥ 80 % paņemts), jn (izmēģina)}; R – mans sastāvs; F – brīvie; W – nedēļas {n, d [[diena, nosaukums, datums, spēles, vieglā, atlikusi]], p prognoze pa dienām,
    b / bv – brīvās vietas laukuma spēlētājiem / vārtsargiem, ps – spēlētāju prognoze, pr / kb – mačs}; S – {komanda: {diena: [pretinieks, klase, klase vārtsargam]}}.
    Dienas – numuri no šodienas."""
    df = fan_speletaji()
    if df.empty:
        return None
    ie, d, sod, demo = fan_iest(), fan_liga(), fan_sodien(), bool(st.session_state.get("_fan_demo"))
    ms = fan_mans_sastavs()
    if ms and not ms[0]:                                                       # līga vēl nav draftējusi vai sastāvs tukšs
        ms = None
    if not demo and not ir_funkcija("pro"):                                    # (v1.1.174) free plāns: saraksts bez sastāva arī tad, ja pārlūkā līga ir saglabāta (agrāk skripts meklēja
        ms = None                                                              # sastāva spēlētājus, kuru free datos nav, un lapa palika uz "Looking for…")
    kats = fan_kategorijas() or []
    lk, ros, wv, no_ = fan_kat_likmes() if kats else {}, fan_ros_tabula(), fan_waivers(), fan_pievieno_no()
    vietas = ms[1] if ms else dict(FAN_VIETAS_NOKL)
    pari = _fan_try_pari(ms[0]) if ms else []
    rindas = (_fan_try_sastavs(ms[0], pari) if pari else ms[0]) if ms else []
    mani = {r["pid"] for r in rindas} | {x for p in pari for x in p if x}
    nr = lambda x: (x - sod).days                                              # noqa: E731
    no, saku = nr(no_) if no_ else 0, fan_sakusas()[0]
    slegti = {r["pid"]: r["slots"] for r in rindas if r.get("slots") and r["team"] in saku} if no == 0 else {}      # platformā jau spēlē – vieta slēgta
    sk_k, P, W, S = [k for k in kats if k not in FAN_KAT_VARTS], {}, [], {}
    logs = [fan_maca_logs(i)[1] if ms and d else None for i in (0, 1)]
    for nob in (0, 1):
        if nob and logs[0] and logs[0] == logs[1]:                             # divu nedēļu mačs – viena nedēļa sarakstā
            continue
        rez = fan_maca_rez(rindas, vietas, nob, fan_optimizet(rindas, vietas, nob)) if ms else None
        ned = rez["ned"] if rez else fan_nedela(nob)
        atl = set(rez["dienas"] if rez else ned["atlikusas"] if nob == 0 else ned["dienas"])
        x = {"n": (("This" if nob == 0 else "Next") + (" matchup" if logs[nob] else " week")),
             "d": [[nr(q), DN_EN[q.weekday()], q.day, int(ned["sk"].get(q, 0)), 1 if q in ned["vieglas"] else 0, 1 if q in atl else 0] for q in ned["dienas"]]}
        for kom, kd in ned["kom"].items():
            for q, (pret, maj) in kd.items():
                S.setdefault(kom, {})[nr(q)] = [("" if maj else "@") + pret, fan_pretinieka_klase(pret), fan_pretinieka_klase(pret, True)]
        if rez:
            x["p"] = {nr(q): round(v, 3) for q, v in rez["proj_d"].items()}
            x["b"] = {nr(q): sum(v for k, v in b_.items() if k != "G") for q, b_ in rez["brivas_poz"].items()}
            x["bv"] = {nr(q): b_.get("G", 0) for q, b_ in rez["brivas_poz"].items()}
            x["ps"] = {pid: round(v, 4) for pid, v in rez["proj_sp"].items() if v}
            x.update(_fan_pk_macs(rindas, vietas, nob, rez, kats, no, slegti if nob == 0 or logs[0] else {}))
        W.append(x)
    beidz = sod + datetime.timedelta(days=max(q[0] for x in W for q in x["d"]))
    plans = _fan_startu_plans(VERSIJA, sod, beidz)
    info = _fan_vienreiz(("sk", id(df)), lambda: {int(r.player_id): r for r in df.itertuples()})
    tp = _fan_toi_pedejas(_faila_v("speletaji"))

    def liek(r, mans):
        pid = int(r["pid"])
        v = ros.get(pid) or {}
        x = {"n": str(r["name"]), "t": str(r["team"]), "p": "G" if r["varts"] else str(r["pos"]), "g": round(float(r["fp"]), 4), "v": round(v.get("ros", 0.0), 1),
             "gl": round(v.get("atl", 0)), "e": [i for i, k in enumerate(FAN_SLOTU_SECIBA) if k in r["elig"]]}
        i_ = info.get(pid)
        if i_ is not None:
            x.update(d7=_fan_pk_sk(i_.delta7, 1), s=_fan_pk_sk(i_.s_fp), l=_fan_pk_sk(i_.l14_fp) if (i_.l14_gp or 0) >= 2 else None)
            if pid in tp and tp[pid][2] >= 8:                                  # pēdējās 5 spēles pret sezonu
                x["dt"] = round(tp[pid][0] - tp[pid][1], 2)
        if r.get("rost") is not None:
            x["r"] = int(f'{r["rost"]:.0f}')
        if not r["varts"] and not kats:
            x["q"] = round(_fan_rindas_disp(r), 3)
        s_ = FAN_STATUSS.get(str(r["statuss"]))
        if s_:
            x["z"] = s_[0]
        if r["out"]:
            x["out"] = 1
        if r.get("no_d"):
            x["nd"] = nr(r["no_d"])
        if r.get("lidz_d"):
            x["ld"] = nr(r["lidz_d"])
        if r["varts"]:
            x["st"] = {q: p_ for q in S.get(x["t"], {}) if q >= 0 and (p_ := plans.get((x["t"], sod + datetime.timedelta(days=q)), {}).get(pid, 0)) > 0}
        l_ = lk.get(pid)
        if kats and l_:
            x["k"] = [round(float(l_.get(k) or 0), 5) for k in (("w", "so", "sv", "sa", "ga") if r["varts"] else sk_k)]
        if mans:
            ir_ = r.get("slots") == "IR" or bool(r.get("ir_v"))
            for k, ir in (("o", True), ("is", ir_), ("nc", ir_ or r.get("jauns") or r.get("drop_ok") is False), ("sg", (r.get("rost") or 0) >= FAN_SARGATS), ("jn", r.get("jauns"))):
                if ir:
                    x[k] = 1
        else:
            if pid in wv:
                x["wv"] = DN_EN[wv[pid].weekday()]
            n_ = fan_no_dienas(pid, wv)
            if n_:
                x["nd"] = nr(n_)
        P[pid] = x

    for r in rindas:
        liek(r, True)
    aizn = fan_ligas_aiznemtie()
    br = df[~df["player_id"].isin(mani)]
    br = br[~br["player_id"].isin(aizn)] if aizn is not None else br[br["rostered"] <= FAN_MAX_ROST]
    der = br[br["vesels"] & fan_pietiek(br, 10)]
    fa = [int(x) for x in der.sort_values("fpx", ascending=False)["player_id"].head(FAN_PK_LAUK)]
    fa += [int(x) for x in der[der["delta7"] >= 2].sort_values("delta7", ascending=False)["player_id"].head(15)]      # kurus citi šobrīd steidz paņemt
    fa += [int(x) for x in br[~br["vesels"] & fan_pietiek(br, 10)].sort_values("s_fp", ascending=False)["player_id"].head(25)]      # traumētie – tikai meklētājā
    g = _fan_vartsargi_bazi(VERSIJA)
    if not g.empty:
        gs_ = lambda t, p_: sum(plans.get((t, sod + datetime.timedelta(days=q)), {}).get(int(p_), 0) for q in S.get(t, {}) if q >= no)      # noqa: E731
        g = g[~g["pid"].isin(mani) & ~g["trauma"].isin(FAN_NEVESELS) & (fan_vg_pietiek(g, 4))]
        g = g[~g["pid"].isin(aizn)] if aizn is not None else g[g["rost"].fillna(0) <= 50]
        g = g.assign(_s=[gs_(t, p_) for t, p_ in zip(g["team"], g["pid"])]).sort_values(["_s", "sv"], ascending=False).head(FAN_PK_VG)
        fa += [int(x) for x in g["pid"]]
    fa = list(dict.fromkeys(x for x in fa if x not in P))
    for r in fan_sastava_rindas(fa):
        liek(r, False)
    sak = _fan_sakuma_vartsargi(VERSIJA)
    for x in g.itertuples() if not g.empty else []:
        cf = [nr(q) for (q, k), v in sak.items() if k == x.team and v[0] == x.name and v[1].lower().startswith("confirm") and q >= sod]      # apstiprināts (Daily Faceoff)
        if cf and int(x.pid) in P:
            P[int(x.pid)]["cf"] = cf
        P.get(int(x.pid), {}).update(sva=_fan_pk_sk(x.sv, 3), ga=_fan_pk_sk(x.gaa), gs=int(x.gs))
    ad = (fan_adds_atlikums() if ms else None) or {}
    lim = sum(int(v) for k, v in vietas.items() if k != "IR") if ms else 0
    akt = sum(1 for r in rindas if r.get("slots") != "IR" and not r.get("ir_v") and _fan_paliek(r)) + (_fan_nesasaistito_skaits(rindas) if ms else 0)
    kom = {x["t"] for x in P.values()}
    sez = int(str(SEZONA)[:4]) if SEZONA else sod.year
    out = {"l": f'{ie.get("avots")}:{(ie.get("liga") or {}).get("id")}:{(ie.get("liga") or {}).get("komanda")}' if ms and d else f"m{fan_ligas()[1]}" if ms else "nav", "m": 1 if ms else 0,
           "lg": 1 if d else 0, "no": no, "W": W, "P": P, "R": [int(r["pid"]) for r in rindas], "F": [x for x in fa if x in P], "S": {k: v for k, v in S.items() if k in kom},
           "V": [int(vietas.get(k, 0)) for k in FAN_SLOTU_SECIBA], "G": int(vietas.get("G", 0)), "gl": int(((d or {}).get("poz_lim") or {}).get("G") or 0) if ms else 0,
           "br": lim - akt if lim else 99, "ui": [int(r["pid"]) for r in _fan_uz_ir(rindas, vietas)] if ms else [], "tr": pari, "sk": sk_k,
           "kl": [[k, FAN_KAT[k].replace("-", "−"), FAN_KAT_NOS[k]] for k in kats], "ad": {k: ad[k] for k in ("atl", "lim") if k in ad} | ({"sez": 1} if ad.get("sez") else {}),
           "zi": _fan_pk_zinas(W, no_, ad) if ms else {"b": "", "r": "", "n": None, "x": 0}, "KR": {k: list(FAN_KOM_KR[k]) for k in kom if k in FAN_KOM_KR}, "fs": f"{sez}{sez + 1}",
           "vd": round(fan_vartsarga_disp(), 4), "K": FAN_DISP_K, "pro": 1 if ir_funkcija("pro") else 0, "pf": fan_platformas_nos(ie.get("avots")) if d else ""}
    if no == 0 and saku:
        out["sa"] = sorted(saku)                                               # šovakar jau spēlē – pievienotais no šīm komandām vairs nepaspēj
    if slegti:                                                                 # … un manējie, kuru vieta ir slēgta: lk – kuri, V0 / G0 – cik vietu šovakar atlicis
        v0 = {k: max(0, int(vietas.get(k, 0)) - sum(1 for v in slegti.values() if v == k)) for k in FAN_SLOTU_SECIBA + ["G"]}
        out.update(lk=sorted(slegti), V0=[v0[k] for k in FAN_SLOTU_SECIBA], G0=v0["G"])
    if kats:
        out["kc"] = {"phi": FAN_PHI, "pm": FAN_PM_DISP, "toi": FAN_TOI_DISP, "gd": FAN_G_DISP, "ves": list(FAN_VESELIE), "sak": _fan_kat_sakne(tuple(kats)).tolist()}
    sg = _fan_sakuma_dati()
    if sg:
        d0, speles, ier, apst, parb = sg
        brv = sorted([r for r in ier.values() if r and r["pid"] in P and not P[r["pid"]].get("o")], key=lambda r: -P[r["pid"]].get("st", {}).get(nr(d0), 0))
        out["st"] = {"i": nr(d0), "n": len(speles), "t": f"{apst} of {2 * len(speles)} confirmed" + (f" · checked {parb}" if parb else ""),
                     "x": [r["pid"] for r in brv if P[r["pid"]].get("st", {}).get(nr(d0), 0) >= 0.5][:5], "h": fan_sakuma_tabula_html("pickups")}
    if not ir_funkcija("pro") and not demo:                                    # free plāns: katrā skatā trīs labākie; pārējo dati lapā nenonāk
        out["L"] = _fan_pk_free(out)
        der_ = {x for v in out["L"].values() for x in v}
        out["P"], out["F"] = {k: v for k, v in P.items() if k in der_}, [x for x in out["F"] if x in der_]
        out.get("st", {})["x"] = [x for x in out.get("st", {}).get("x", []) if x in der_]
    if not demo and not st.session_state.get("_fan_kr_ok"):                    # pārlūkā saglabātie iestatījumi vēl nav nolasīti – skripts mirkli pagaida
        out["gd"] = 1
    if st.session_state.get("_fan_pk_iz"):
        out["iz"] = st.session_state["_fan_pk_iz"]
    return out


def _fan_pk_free(o):
    """Free plāns: {"<laiks>|<pozīcija>": [trīs labāko spēlētāju id]} – tā pati kārtība, ko pārlūks rēķina bez sastāva (prognoze × spēles)."""
    no, out = o["no"], {}
    dn = [[q[0] for q in w["d"] if q[5] and q[3] and q[0] >= no] for w in o["W"]]
    pirma = next(([x[0]] for x in dn if x), [])
    laiki = {"t": pirma, **{str(i): x for i, x in enumerate(dn)}}

    def vert(x, dd):
        s_ = o["S"].get(x["t"], {})
        return sum(x["g"] * (x.get("st", {}).get(q, 0) if x["p"] == "G" else 1) for q in dd if q in s_ and q >= x.get("nd", 0))
    def der(x, kas):                                                           # (v1.1.174) tas pats, kas pārlūkā derKas(): arī C, LW un RW (agrāk tur bija "No free agents play…")
        return kas == "all" or (x["p"] == kas if kas in ("D", "G") else x["p"] not in ("D", "G") and (kas == "F" or FAN_SLOTU_SECIBA.index(kas) in x["e"]))
    for kas in ("all", "F", "C", "LW", "RW", "D", "G"):
        X = [i for i in o["F"] if not o["P"][i].get("out") and der(o["P"][i], kas)]
        for k, dd in laiki.items():
            out[f"{k}|{kas}"] = [i for i in sorted(X, key=lambda i: -vert(o["P"][i], dd)) if vert(o["P"][i], dd) > 0][:FAN_FREE_RINDAS]
        out[f"s|{kas}"] = sorted(X, key=lambda i: -o["P"][i]["v"])[:FAN_FREE_RINDAS]
    return out


def _fan_pk_komponents(dati):
    """Datus un skriptu ieliek lietotnes lapā (tāpat kā maina.py): skripts paliek arī tad, ja Streamlit šo kadru pārbūvē."""
    import hashlib
    import streamlit.components.v1 as components
    v = hashlib.md5(FAN_PK_JS.encode()).hexdigest()[:8]
    js = json.dumps(dati, ensure_ascii=False, separators=(",", ":"), default=str).replace("<", "\\u003c")
    components.html(f'<script type="application/json" id="dt">{js}</script><script>(function () {{ var w = window.parent, d = w.document;\n' + FAN_PK_JS.replace("__V__", v)
                    + f"\nif (!w.__nhlPk || w.__nhlPk.v !== '{v}') {{ try {{ var s = d.createElement('script'); s.textContent = '(' + pk.toString() + ')(window, document)'; "
                    "(d.head || d.body).appendChild(s); s.remove(); } catch (e) {} if (!w.__nhlPk) pk(w, d); }\nw.__nhlPk.dati(document.getElementById('dt').textContent); })();</script>", height=0)


def lapa_fan_uz_pickups():
    """Vecās lapas (/waivers, /streamers, /goalie-streams) → Pickups ar to pašu skatu."""
    v = FAN_PK_SAITES.get(getattr(globals().get("lapas"), "url_path", ""), "")
    if v:
        st.session_state["_nav_mirkla"] = {**(st.session_state.get("_nav_mirkla") or {}), "pk": v}
    st.switch_page(lapa_pec_url("pickups"))


def lapa_fan_pickups():
    e = _html.escape
    fan_galva("Best pickups", "Who to add and who to drop.", ligas=False, sanu=True)
    fan_karte_no_adreses()
    if fan_sezona_beigusies():
        return
    # vienreizējie parametri: maiņa no Action feed vai Overview un sākuma skats; paliek, līdz aiziet no lapas (pirmajā ielādē lapa izpildās divreiz)
    prm = nav_mirkla("tadd", "tdrop", "tned", "pk") if st.session_state.get("_fan_kr_ok") or st.session_state.get("_fan_demo") else {}
    pari = _fan_try_lasit(prm)
    if prm:
        a, d = pari[-1] if pari else (0, 0)
        st.session_state["_fan_pk_iz"] = {"n": str(time.time_ns()), "a": a, "d": d, "w": 1 if prm.get("tned") == "1" else 0, "pk": str(prm.get("pk") or "")[:3]}
    elif st.session_state.get("_lapa_iepr") != "pickups":
        st.session_state.pop("_fan_pk_iz", None)
    _fan_try_ienakot()
    _fan_try_pielikt(pari[:-1])                                             # "Best move after that": iepriekšējie gājieni – jau izmēģināti, pēdējais – atvērts
    ms, ie = fan_mans_sastavs(), fan_iest()
    dati = fan_pk_dati()
    if not dati:
        st.info("Fantasy data is not available yet.")
        return
    st.markdown(FAN_PK_CSS, unsafe_allow_html=True)
    if ms is None and _fan_iest_pabeigts(ie) and fan_ir_platforma(ie.get("avots")) and not dati.get("gd"):      # līga ir iestatīta, bet platforma neatbild
        _fan_kludas_kartite()
    elif fan_pirms_drafta():
        st.markdown('<div class="fn-k fn-tuks" style="margin:0 0 14px">Your league has not drafted yet, so everybody is still free. The list shows the best players with your scoring.</div>',
                    unsafe_allow_html=True)
    elif ms is None and dati.get("pro"):                                    # (v1.1.174) šaurā ekrānā panelis ar "Add my team" ir aizvērts – ceļš uz My team arī lapas augšā
        st.markdown('<div class="fn-k fn-tuks bp-bk" style="margin:0 0 14px">Add your team on ' + _fan_nav_saite("my-team", "My team", "fn-li") +
                    " to see who fits your lineup and who to drop.</div>", unsafe_allow_html=True)
    if dati["tr"]:
        nob = 0 if any(x[0] >= dati["no"] and x[3] and x[5] for x in dati["W"][0]["d"]) else 1
        rr = _fan_try_sastavs(ms[0], dati["tr"])
        _fan_try_josla(ms[0], rr, ms[1], nob, fan_optimizet(rr, ms[1], nob), "pickups")
    st.markdown(f'<div class="bp-vieta" data-l="{e(dati["l"])}"><div class="bp-ield">Looking for the best free agents…</div></div>', unsafe_allow_html=True)
    _fan_pk_komponents(dati)
    if dati.get("L"):
        st.markdown(pro_bloks(f"see every free agent and what each one does for your own lineup – the free plan shows the top {FAN_FREE_RINDAS}."), unsafe_allow_html=True)
    with st.container(horizontal=True, gap="small", key="fn_popi"):
        fan_punktu_poga()


FAN_PK_CSS = """<style>
.bp-ield { padding: 26px 20px; border: 1px solid var(--d-b); border-radius: 20px; background: var(--d-galva); color: var(--d-d); font: 600 14px/1.4 Inter, sans-serif; } .bp-vieta.gat > .bp-ield, .bp-vieta:not(.gat) > .bp { display: none; }
.bp { --pz: var(--d-zals); --ps: #fb8585; --pt: #fbbf24; --po: #fdba74; --pf: rgba(148,163,184,.1); position: relative; color: var(--d-t); font: 500 14px/1.4 Inter, sans-serif; } html.gaiss .bp { --ps: var(--d-sark); --pt: var(--d-dz); --po: var(--d-or); }
.bp, .bp *, .bp *::before, .bp *::after { box-sizing: border-box; } .bp button { font: inherit; color: inherit; margin: 0; padding: 0; border: 0; background: none; cursor: pointer; text-align: left; -webkit-tap-highlight-color: transparent; } .bp svg { display: block; flex: none; width: 14px; height: 14px; }
.bp :is(button, input, a):focus-visible { outline: 2px solid var(--d-c); outline-offset: 2px; } .bp :is(b, small, i, em) { font-style: normal; } .bp u { text-decoration: none; } .bp .zl { color: var(--pz); } .bp .sk { color: var(--ps); } .bp .tk { color: var(--d-d); }
.bp-lb { display: block; font: 800 11px/1.2 Inter, sans-serif; letter-spacing: .12em; text-transform: uppercase; color: var(--d-d); } .bp-lb i { font-weight: 600; letter-spacing: .04em; text-transform: none; } .bp-nt { margin-top: 12px; font-size: 12.5px; line-height: 1.45; color: var(--d-d); } .bp-nt.br { color: var(--po); } .bp-tk { padding: 20px 18px; color: var(--d-d); font-size: 13.5px; } .bp-pz { margin: 12px 2px 0 !important; font-size: 12.5px !important; line-height: 1.9 !important; color: var(--d-d); }
/* laiks, pozīcija, meklētājs, kārtošana, papildinājumi */
.bp-v { position: relative; z-index: 6; display: flex; align-items: center; flex-wrap: wrap; gap: 10px; margin: 0 0 14px; } .bp-seg { display: inline-flex; padding: 4px; border-radius: 14px; border: 1px solid var(--d-b); background: var(--d-seg); } .bp .bp-seg button { min-width: 44px; height: 38px; padding: 0 14px; border-radius: 10px; font-weight: 600; font-size: 13.5px; color: var(--d-m); text-align: center; white-space: nowrap; } .bp-seg button u { display: none; }
.bp .bp-seg button[aria-pressed="true"] { background: var(--d-seg-akt); box-shadow: inset 0 0 0 1px var(--d-seg-loks); color: var(--d-t); } .bp-ri { display: flex; gap: 8px; } .bp .bp-ib { display: flex; align-items: center; justify-content: center; gap: 8px; width: 46px; height: 46px; border-radius: 14px; border: 1px solid var(--d-b); background: var(--d-seg); color: var(--d-m); } .bp .bp-ib.g { width: auto; padding: 0 15px; font-weight: 600; font-size: 13.5px; } .bp-ib svg { width: 16px; height: 16px; } .bp .bp-ib:is([aria-pressed="true"], [aria-expanded="true"]) { border-color: var(--d-seg-loks); background: var(--d-seg-akt); color: var(--d-t); }
.bp-kw { position: relative; } .bp-km { position: absolute; z-index: 9; top: 52px; right: 0; min-width: 214px; max-height: min(420px, 60vh); overflow-y: auto; padding: 6px; border: 1px solid var(--d-b); border-radius: 16px; background: var(--d-galva); box-shadow: 0 18px 44px rgba(0,0,25,.45); } html.gaiss .bp-km { box-shadow: 0 16px 40px rgba(11,31,74,.2); } .bp .bp-km button { display: flex; align-items: center; justify-content: space-between; gap: 12px; width: 100%; min-height: 40px; padding: 0 12px; border-radius: 10px; font-weight: 600; font-size: 13.5px; color: var(--d-m); } .bp .bp-km button[aria-checked="true"] { color: var(--d-c); }
.bp-ad { margin-left: auto; display: flex; align-items: center; gap: 5px; font-size: 13.5px; color: var(--d-m); white-space: nowrap; } .bp-ad b { color: var(--d-t); } .bp-ad.nav b { color: var(--ps); } .bp-ad span { display: inline-flex; gap: 5px; margin-left: 5px; } .bp-ad i { width: 9px; height: 9px; border-radius: 50%; background: rgba(148,163,184,.3); } .bp-ad i.ir { background: var(--d-cf); } .bp-ad i.iz { background: none; box-shadow: inset 0 0 0 2px var(--d-c); }
.bp-mk { display: flex; align-items: center; gap: 10px; max-width: 520px; height: 46px; margin: 0 0 14px; padding: 0 15px; border-radius: 14px; border: 1px solid var(--d-b); background: var(--d-seg); color: var(--d-d); } .bp-mk:focus-within { border-color: var(--d-c); } .bp .bp-mk input { flex: 1; min-width: 0; height: 100%; border: 0; outline: 0; background: none; color: var(--d-t); font: 600 14px/1 Inter, sans-serif; -webkit-appearance: none; appearance: none; } .bp-mk input::placeholder { color: var(--d-d); opacity: 1; }
/* josla virs saraksta: vairākas maiņas kopā, starta vārtsargi, brīdinājums */
.bp-j { display: flex; align-items: center; gap: 16px; min-height: 66px; margin: 0 0 14px; padding: 10px 12px 10px 18px; border: 1px solid var(--d-b); border-radius: 16px; background: linear-gradient(90deg, color-mix(in srgb, var(--d-cf) 13%, transparent), color-mix(in srgb, var(--d-cf) 3%, transparent)); } .bp-j.pl { border-color: color-mix(in srgb, var(--d-zf) 30%, transparent); background: linear-gradient(90deg, color-mix(in srgb, var(--d-zf) 14%, transparent), color-mix(in srgb, var(--d-zf) 3%, transparent)); } .bp-j.br { border-color: color-mix(in srgb, var(--pt) 34%, transparent); background: color-mix(in srgb, var(--pt) 9%, transparent); } .bp-j.gd { opacity: .6; }
.bp-jt { flex: 1 0 auto; max-width: 100%; } .bp-j.br .bp-jt { flex: 1 1 0; min-width: 0; } .bp-jt b { display: block; font-size: 14px; font-weight: 700; } .bp-jt em { margin-left: 6px; font: 800 17px/1 'Plus Jakarta Sans', Inter, sans-serif; color: var(--pz); } .bp-jt small { display: block; margin-top: 1px; font-size: 12.5px; line-height: 1.4; color: var(--d-d); } .bp-jl { display: flex; gap: 7px; justify-content: flex-end; flex-wrap: wrap; min-width: 0; }
.bp .bp-mv { display: flex; align-items: center; gap: 8px; padding: 4px 14px 4px 5px; border-radius: 99px; background: rgba(148,163,184,.13); } .bp-mv .bp-av { width: 30px; height: 30px; font-size: 10.5px; } .bp-mv b { display: block; font-size: 12.5px; line-height: 1.2; font-weight: 700; } .bp-mv small { display: block; font-size: 11px; line-height: 1.25; color: var(--d-d); white-space: nowrap; }
.bp-st { margin: 0 0 14px; }
/* saraksts */
.bp-g { display: grid; grid-template-columns: minmax(0, 1fr) 400px; gap: 16px; align-items: start; } .bp-l, .bp-p { min-width: 0; border: 1px solid var(--d-b); border-radius: 20px; background: var(--d-galva); box-shadow: var(--d-kart-ena); } .bp-l { overflow: hidden; }
.bp-rh, .bp .bp-r { display: grid; grid-template-columns: minmax(0, 1fr) repeat(var(--n), 46px) 66px 84px 32px; align-items: center; gap: 4px; width: 100%; padding: 0 14px 0 16px; } .bp .bp-r.r1, .bp-rh.r1 { grid-template-columns: minmax(0, 1fr) 124px 72px 92px 32px; } .bp .bp-r.ros, .bp-rh.ros { grid-template-columns: minmax(0, 1fr) 108px 92px 66px 100px 32px; }
.bp-rh { height: 58px; font: 700 11px/1.2 Inter, sans-serif; color: var(--d-d); text-align: center; } .bp-rh > :first-child { text-align: left; } .bp-rh .lab { text-align: right; } .bp-dh { display: grid; justify-items: center; gap: 5px; white-space: nowrap; } .bp-dh b { font-size: 12px; font-weight: 700; color: var(--d-m); } .bp-dh em { font: 700 10px/1 Inter, sans-serif; padding: 3px 5px; border-radius: 6px; background: color-mix(in srgb, var(--pt) 17%, transparent); color: var(--pt); } .bp-dh i { font-size: 10.5px; } .bp-dh.sd b { color: var(--d-c); } .bp-dh.tk { opacity: var(--d-pag); }
.bp .bp-r { min-height: 58px; border-top: 1px solid var(--d-b2); } .bp .bp-r[aria-pressed="true"] { background: color-mix(in srgb, var(--d-cf) 13%, transparent); box-shadow: inset 3px 0 0 var(--d-c); } .bp .bp-r.bl { filter: blur(4px); opacity: .6; pointer-events: none; user-select: none; } .bp-sp { display: flex; align-items: center; gap: 12px; min-width: 0; } .bp .bp-ve { width: 100%; height: 48px; border-top: 1px solid var(--d-b2); text-align: center; font-weight: 700; font-size: 13px; color: var(--d-c); } .bp-l .bp-tk { border-top: 1px solid var(--d-b2); }
.bp-av { position: relative; flex: none; display: grid; place-items: center; width: 38px; height: 38px; border-radius: 50%; overflow: hidden; background: var(--k); box-shadow: inset 0 0 0 1.5px rgba(255,255,255,.2); font: 800 12.5px/1 Inter, sans-serif; color: #fff; } .bp-av i { text-shadow: 0 1px 2px rgba(0,0,0,.45); } .bp-av img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; margin: 0; } .bp-av.ok i { visibility: hidden; } .bp-av.l { width: 56px; height: 56px; font-size: 17px; } .bp-av.ne { background: color-mix(in srgb, var(--d-zf) 20%, transparent); color: var(--pz); box-shadow: none; }
.bp-n { flex: 1; min-width: 0; } .bp-n b { display: block; font-size: 14.5px; font-weight: 700; line-height: 1.25; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; } .bp-n small { display: block; font-size: 12px; line-height: 1.4; color: var(--d-d); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; } .bp-n1 { display: flex; align-items: center; gap: 7px; min-width: 0; }
.bp-bi { flex: none; font: 700 10.5px/1 Inter, sans-serif; padding: 4px 6px; border-radius: 7px; white-space: nowrap; background: var(--pf); color: var(--d-m); } .bp-bi.o { background: rgba(251,146,60,.16); color: var(--po); } .bp-bi.y { background: color-mix(in srgb, var(--pt) 16%, transparent); color: var(--pt); } .bp-bi.z { background: color-mix(in srgb, var(--d-zf) 15%, transparent); color: var(--pz); }
.bp-dc { justify-self: center; display: grid; place-items: center; width: 42px; height: 30px; border-radius: 9px; font: 700 11.5px/1 Inter, sans-serif; color: var(--d-d); white-space: nowrap; } .bp-dc.tk { opacity: .55; } .bp-dc.pg { opacity: var(--d-pag); } .bp-dc.zv { background: color-mix(in srgb, var(--d-zf) 19%, transparent); box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--d-zf) 42%, transparent); color: color-mix(in srgb, var(--d-zf) 55%, #fff); } .bp-dc.cv { background: color-mix(in srgb, var(--d-cf) 13%, transparent); color: color-mix(in srgb, var(--d-cf) 60%, #fff); }
.bp-dc.dv { background: color-mix(in srgb, var(--pt) 15%, transparent); color: var(--pt); } .bp-dc.so { background: var(--pf); text-decoration: line-through; } .bp-dc.ng { background: var(--pf); } html.gaiss .bp-dc.zv { color: #065f46; } html.gaiss .bp-dc.cv { color: #0e5a70; } .bp .bp-dc.gar { width: auto; padding: 0 10px; font: 700 11.5px/1 Inter, sans-serif; } .bp button.bp-dc { text-align: center; } .bp-pz .bp-dc { display: inline-grid; width: auto; height: 22px; padding: 0 8px; margin-right: 3px; vertical-align: middle; font-size: 10.5px; }
.bp-tr { text-align: right; font-size: 12.5px; font-weight: 700; color: var(--d-d); } .bp-tr.iz { color: var(--d-t); } .bp-nr { text-align: right; } .bp-nr b { display: block; font-size: 14px; font-weight: 700; } .bp-nr small { font-size: 11px; color: var(--d-d); } .bp-ie { text-align: right; } .bp-ie b { display: block; font: 800 17px/1.1 'Plus Jakarta Sans', Inter, sans-serif; } .bp-ie small { font-size: 11px; line-height: 1.2; color: var(--d-d); white-space: nowrap; }
.bp-go { justify-self: end; display: grid; place-items: center; width: 26px; height: 26px; border-radius: 50%; border: 1.5px solid var(--d-x); color: var(--d-m); } .bp-go svg { width: 12px; height: 12px; } .bp-r[aria-pressed="true"] .bp-go { background: var(--d-c); border-color: var(--d-c); color: #04122b; } html.gaiss .bp-r[aria-pressed="true"] .bp-go { color: #fff; }
/* panelis */
.bp-p { position: sticky; top: min(calc(var(--tb-top, 0px) + 10px), calc(100vh - var(--ph, 600px) - 14px)); } .bp .bp-h, .bp-f { display: none; } .bp-d { padding: 20px; } .bp-pg { display: flex; align-items: center; gap: 13px; } .bp .bp-pg h2 { margin: 0; padding: 0; font: 800 21px/1.15 'Plus Jakarta Sans', Inter, sans-serif; letter-spacing: -.02em; color: var(--d-t); } .bp-pg small { font-size: 12.5px; }
.bp-li { display: flex; align-items: baseline; flex-wrap: wrap; gap: 4px 9px; margin: 18px 0 2px; } .bp-li b { font: 800 40px/1 'Plus Jakarta Sans', Inter, sans-serif; letter-spacing: -.03em; } .bp-li span { color: var(--d-m); font-size: 14px; } .bp .bp-kp { margin: 5px 0 0; padding: 0; color: var(--d-m); font-size: 13.5px; line-height: 1.45; }
.bp-nd { display: grid; grid-template-columns: repeat(var(--n), 1fr); gap: 6px; height: 104px; margin: 16px 0 0; } .bp-nd > div { display: flex; flex-direction: column; justify-content: flex-end; min-width: 0; text-align: center; } .bp-nd small { margin-top: 7px; font-size: 11px; line-height: 1; color: var(--d-d); } .bp-nd em { margin-bottom: 4px; font: 700 10.5px/1 Inter, sans-serif; color: var(--pz); white-space: nowrap; } .bp-nd .b0 { border-radius: 4px 4px 0 0; background: rgba(148,163,184,.32); } .bp-nd .b1 { margin-bottom: 2px; border-radius: 5px 5px 0 0; background: var(--d-zf); } .bp-nd .b2 { margin-bottom: 2px; border-radius: 5px 5px 0 0; background: repeating-linear-gradient(135deg, var(--ps) 0 3px, transparent 3px 6px); }
.bp-kt { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 14px; } .bp-kt span { font: 700 11px/1 Inter, sans-serif; padding: 5px 7px; border-radius: 7px; background: color-mix(in srgb, var(--d-zf) 15%, transparent); } .bp-kt .sk { background: color-mix(in srgb, var(--ps) 14%, transparent); }
.bp-ks { margin-top: 18px; } .bp-ks > .bp-lb { margin-bottom: 9px; } .bp .bp-iz { display: flex; align-items: center; gap: 10px; width: 100%; min-height: 46px; margin-top: 6px; padding: 5px 13px 5px 6px; border-radius: 13px; border: 1px solid var(--d-b); background: var(--d-seg); } .bp-iz .bp-av { width: 34px; height: 34px; font-size: 11px; } .bp-iz .bp-n b { font-size: 13.5px; } .bp-iz > b { font: 800 14px/1 Inter, sans-serif; } .bp .bp-iz[aria-pressed="true"] { border-color: color-mix(in srgb, var(--ps) 50%, transparent); background: color-mix(in srgb, var(--ps) 12%, transparent); } .bp .bp-iz:disabled { opacity: .5; cursor: default; } .bp .nav .bp-iz[aria-pressed="true"] { border-color: color-mix(in srgb, var(--d-zf) 45%, transparent); background: color-mix(in srgb, var(--d-zf) 10%, transparent); }
.bp .bp-ci { display: flex; align-items: center; justify-content: center; gap: 7px; width: 100%; height: 38px; margin-top: 4px; font-weight: 700; font-size: 13px; color: var(--d-c); } .bp-ci svg { transform: rotate(180deg); } .bp-ci[aria-expanded="true"] svg { transform: none; } .bp-cs { max-height: 262px; overflow-y: auto; overscroll-behavior: contain; margin-right: -8px; padding-right: 8px; }
.bp-fk { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; margin-top: 14px; } .bp-fk > div { padding: 11px 12px 10px; border-radius: 13px; border: 1px solid var(--d-b2); background: var(--d-flise); } .bp-fk small { display: block; font-size: 11.5px; line-height: 1.2; color: var(--d-d); white-space: nowrap; } .bp-fk b { display: block; margin-top: 6px; font: 800 17px/1 'Plus Jakarta Sans', Inter, sans-serif; }
.bp-ac { display: flex; gap: 8px; margin-top: 16px; } .bp .bp-cta, .bp a.nav-a.bp-cta, .bp a.nav-a.bp-cta:is(:hover, :visited) { flex: 1; display: grid; place-items: center; height: 46px; padding: 0 18px; border: 0; border-radius: 13px; background: var(--d-c); color: #04122b !important; font: 800 14px/1 Inter, sans-serif !important; text-align: center; text-decoration: none !important; white-space: nowrap; } html.gaiss .bp .bp-cta, html.gaiss .bp a.nav-a.bp-cta, html.gaiss .bp a.nav-a.bp-cta:is(:hover, :visited) { color: #fff !important; } .bp .bp-cta:disabled { opacity: .5; cursor: default; }
.bp .bp-bt, .bp a.nav-a.bp-bt, .bp a.nav-a.bp-bt:is(:hover, :visited) { display: grid; place-items: center; height: 46px; padding: 0 16px; border: 1px solid var(--d-b); border-radius: 13px; background: var(--d-seg); color: var(--d-t) !important; font: 700 13.5px/1 Inter, sans-serif !important; text-decoration: none !important; white-space: nowrap; } .bp .bp-bt.m, .bp a.nav-a.bp-bt.m, .bp a.nav-a.bp-bt.m:is(:hover, :visited) { flex: none; height: 38px; padding: 0 15px; border-radius: 12px; border-color: var(--d-seg-loks); background: color-mix(in srgb, var(--d-cf) 9%, transparent); color: var(--d-c) !important; font-size: 13px !important; }
@media (hover: hover) { .bp .bp-r:not([aria-pressed="true"]):hover { background: rgba(148,163,184,.09); } .bp :is(.bp-ib, .bp-bt, .bp-mv, .bp-iz:not(:disabled), .bp-km button):hover { background: rgba(148,163,184,.18); } .bp .bp-ve:hover { background: rgba(148,163,184,.09); } .bp .bp-seg button:hover { color: var(--d-t); } .bp .bp-cta:hover { filter: brightness(1.08); } .bp .bp-iz[aria-pressed="true"]:hover { background: color-mix(in srgb, var(--ps) 16%, transparent); } .bp .nav .bp-iz[aria-pressed="true"]:hover { background: color-mix(in srgb, var(--d-zf) 14%, transparent); } }
@media (max-width: 1360px) { .bp-g { grid-template-columns: minmax(0, 1fr) 372px; } .bp-rh, .bp .bp-r { grid-template-columns: minmax(0, 1fr) repeat(var(--n), 43px) 58px 80px; } .bp .bp-r.r1, .bp-rh.r1 { grid-template-columns: minmax(0, 1fr) 120px 66px 88px; } .bp .bp-r.ros, .bp-rh.ros { grid-template-columns: minmax(0, 1fr) 100px 84px 60px 96px; } .bp-go, .bp-rh > :last-child { display: none; } .bp-dc { width: 40px; font-size: 11px; } .bp-bi.t2 { display: none; } }
@media (min-width: 1241px) { [data-testid="stElementContainer"]:has(.bp-bk) { display: none; } }
@media (max-width: 1240px) {
  .bp-g { display: block; } .bp-p { position: fixed; z-index: 990; top: auto; right: 16px; bottom: 16px; width: min(460px, calc(100vw - 32px)); display: flex; flex-direction: column; max-height: calc(100dvh - 110px); overflow: hidden; background: color-mix(in srgb, var(--d-cf) 5%, var(--d-galva)); border-color: var(--d-seg-loks); box-shadow: 0 -6px 34px rgba(0,0,25,.5); } html.gaiss .bp-p { box-shadow: 0 -6px 30px rgba(11,31,74,.22); } .bp-p.tuks { display: none; }
  .bp .bp-h { display: flex; align-items: center; gap: 11px; flex: none; width: 100%; min-height: 64px; padding: 10px 15px 10px 13px; } .bp-h > b { font: 800 20px/1 'Plus Jakarta Sans', Inter, sans-serif; } .bp-h > svg { width: 19px; height: 19px; color: var(--d-m); transition: transform .2s; } .bp-p.atv .bp-h > svg { transform: rotate(180deg); } .bp-d { display: none; } .bp-p.atv .bp-d { display: block; overflow-y: auto; overscroll-behavior: contain; padding: 4px 16px 16px; border-top: 1px solid var(--d-b2); } .bp-p.atv .bp-pg { display: none; } .bp-li { margin-top: 14px; }
  .bp-f { display: block; position: fixed; inset: 0; z-index: 989; background: rgba(2,4,30,.62); } html.gaiss .bp-f { background: rgba(11,31,74,.34); } .stApp [data-testid="stMainBlockContainer"]:has(.bp-vieta) { padding-bottom: calc(5rem + 84px) !important; }
}
@media (max-width: 768px) {
  .bp-v { gap: 9px; margin-bottom: 12px; } .bp-seg { display: flex; width: 100%; } .bp .bp-seg button { flex: 1; min-width: 0; padding: 0 4px; font-size: 13px; } .bp .bp-seg button:has(u) { font-size: 0; } .bp-seg button u { display: inline; font-size: 13px; } .bp .bp-ib { width: 44px; height: 44px; } .bp-ad { order: 3; margin: 0 2px 0 auto; font-size: 13px; } .bp-ri { order: 2; } .bp-km { left: -52px; right: auto; } .bp-mk { max-width: none; } .bp .bp-mk input { font-size: 16px; }
  .bp-j { flex-wrap: wrap; gap: 10px 12px; padding: 12px 13px; } .bp-jt { flex: 1 1 0; min-width: 0; } .bp-jl { order: 3; flex: 1 1 100%; justify-content: flex-start; } .bp-jl:empty { display: none; } .bp .bp-mv { flex: 1 1 calc(50% - 7px); min-width: 0; } .bp-mv > span:last-child { min-width: 0; } .bp-mv :is(b, small) { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .bp-rh, .bp .bp-r { grid-template-columns: repeat(var(--n), minmax(0, 1fr)) 74px; gap: 5px; padding: 0 13px; } .bp-rh { height: 48px; } .bp-rh > :first-child, .bp-rh > :nth-last-child(-n+3) { display: none; } .bp-dh { gap: 4px; } .bp-dh b { font-size: 11px; } .bp-dh u { display: none; } .bp-dh em { font-size: 9px; padding: 3px; letter-spacing: -.02em; } .bp-dh em u { display: inline; } .bp-dh em.dd u { display: none; } .bp-dh i { font-size: 9.5px; }
  .bp .bp-r { padding: 11px 13px; row-gap: 9px; } .bp-r .bp-sp { grid-column: 1 / calc(var(--n) + 1); grid-row: 1; } .bp-r .bp-ie { grid-column: -2; grid-row: 1 / 3; align-self: center; } .bp-r .bp-dc { grid-row: 2; width: 100%; height: 26px; border-radius: 8px; font-size: 10px; letter-spacing: -.03em; } .bp-r .bp-tr { display: none; }
  .bp-rh.r1, .bp-rh.ros { display: none; } .bp .bp-r.r1, .bp .bp-r.ros { grid-template-columns: minmax(0, 1fr) auto 72px; border-top: 1px solid var(--d-b2); } .bp .bp-r:is(.r1, .ros) .bp-sp { grid-column: 1; } .bp .bp-r:is(.r1, .ros) .bp-ie { grid-column: 3; grid-row: 1; } .bp .bp-r.r1 .bp-dc { grid-row: 1; width: auto; height: 30px; padding: 0 8px; } .bp .bp-r.ros .bp-nr:not(.v2) { display: none; } .bp-l .bp-r:first-of-type:is(.r1, .ros) { border-top: 0; }
  .bp-p { left: 10px; right: 10px; width: auto; bottom: calc(82px + env(safe-area-inset-bottom, 0px)); max-height: calc(100dvh - 156px - env(safe-area-inset-bottom, 0px)); } .stApp [data-testid="stMainBlockContainer"]:has(.bp-vieta) { padding-bottom: calc(6.5rem + 84px + env(safe-area-inset-bottom, 0px)) !important; }
}
@media (max-width: 380px) { .bp .bp-seg button { font-size: 12.5px; } .bp-seg button u { font-size: 12.5px; } .bp-fk { gap: 6px; } .bp-fk > div { padding: 11px 9px 10px; } .bp-fk small { font-size: 11px; letter-spacing: -.01em; } }
@media (max-width: 374px) { .bp .bp-r:is(.r1, .ros) .bp-sp { gap: 8px; } .bp .bp-r:is(.r1, .ros) .bp-av { width: 32px; height: 32px; } .bp .bp-r:is(.r1, .ros) { grid-template-columns: minmax(0, 1fr) auto 56px; } }
@media (prefers-reduced-motion: reduce) { .bp * { transition: none !important; } }
</style>"""


FAN_PK_JS = r"""
function pk(w, d) {
  var V = '__V__';
  if (w.__nhlPk) w.__nhlPk.beigt();
  var D = null, P = {}, S = null, B0 = null, BM = {}, VT = [], VT0 = [], IZL = null, KI = {}, PLN = {}, LST = {}, FOTO = {}, gaidu = 0, rekins = 0;
  var SEC = ['C', 'LW', 'RW', 'D', 'F', 'UTIL'];
  var IK = { bu: '<path d="M5 3l4 4-4 4"/>', me: '<circle cx="6" cy="6" r="3.700"/><path d="m9 9 3 3"/>', up: '<path d="M3 9l4-4 4 4"/>', x: '<path d="M3.500 3.500l7 7M10.500 3.500l-7 7"/>',
    so: '<path d="M4 2.500v9M1.800 9.300L4 11.500l2.200-2.200M10 11.500v-9M7.800 4.700L10 2.500l2.200 2.200"/>', ok: '<path d="M2.500 7.500l3 3 6-7"/>', ir: '<path d="M7 2.500v9M2.500 7h9"/>' };
  function ik(k) { return '<svg viewBox="0 0 14 14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + IK[k] + '</svg>'; }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function norm(s) { return String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase(); }
  function zm(v, n) { var r = Math.abs(v).toFixed(n); return (+r === 0 ? '' : (v > 0 ? '+' : '\u2212')) + r; }                       // skaitlis ar zīmi
  function kr(v, m) { return v > (m || .049) ? ' zl' : (v < -(m || .049) ? ' sk' : ''); }                                           // zaļš / sarkans
  function dsk(n, v) { return n + ' ' + v + (n === 1 ? '' : 's'); }
  function ir(L, i) { return L.indexOf(i) >= 0; }
  function sv(x) { return x.toFixed(3).replace(/^0/, ''); }
  function glab(k, v) { try { if (v === undefined) return JSON.parse(w.sessionStorage.getItem(k) || 'null'); w.sessionStorage.setItem(k, JSON.stringify(v)); } catch (e) {} return null; }

  // ---------------- dati no Python (fan_pk_dati) ----------------
  function dati(js) {
    var N = JSON.parse(js), q, z; w.clearTimeout(gaidu);
    if (N.gd) { N.gd = 0; gaidu = w.setTimeout(function () { dati(JSON.stringify(N)); }, 1500); return; }                             // iestatījumi no pārlūka vēl tiek lasīti – tūlīt būs īstie dati
    var jauna = !S || !D || D.l !== N.l;
    D = N; P = D.P; VT = []; VT0 = []; BM = {}; IZL = null; KI = {}; PLN = {}; LST = {};
    SEC.forEach(function (k, j) { for (var n = 0; n < D.V[j]; n++) VT.push(j); for (n = 0; n < (D.V0 || [])[j]; n++) VT0.push(j); });
    D.kl.forEach(function (x, i) { KI[x[0]] = i; });
    q = {};
    Object.keys(P).forEach(function (k) {
      var x = P[k], a = x.n.split(' '); x.id = +k; x.f = x.p === 'G' ? 'G' : (x.p === 'D' ? 'D' : 'F'); x.nm = norm(x.n + ' ' + x.t); x.ini = (a[0].charAt(0) + (a[1] || '').charAt(0)).toUpperCase();
      x.uz = a.slice(1).join(' ') || x.n; q[x.uz] = (q[x.uz] || 0) + 1; x.vd = a[0].charAt(0) + '. ' + x.uz;
      if (x.q === undefined) x.q = x.f === 'G' ? D.vd : 0;
    });
    Object.keys(P).forEach(function (k) { P[k].sv = q[P[k].uz] > 1 ? P[k].vd : P[k].uz; });                                          // divi Hughes – ar vārda pirmo burtu
    // dienas, kurās pievienotais vēl var spēlēt; pirmā no tām – skats „Tonight”
    D.W.forEach(function (x, i) { x.dn = x.d.filter(function (y) { return y[5] && y[3] && y[0] >= D.no; }).map(function (y) { return y[0]; }); });
    D.t = null; D.W.forEach(function (x, i) { if (!D.t && x.dn.length) { z = x.d.filter(function (y) { return y[0] === x.dn[0]; })[0]; D.t = { i: z[0], w: i, n: z[0] === 0 ? 'Tonight' : (z[0] === 1 ? 'Tomorrow' : z[1] + ' ' + z[2]), v: z[0] === 0 ? 'tonight' : (z[0] === 1 ? 'tomorrow' : 'on ' + z[1]) }; } });
    B0 = baze(D.R, 0, []);
    if (jauna) {
      z = glab('nhl_pk|' + D.l) || {};
      S = { kad: z.kad || '', kas: z.kas || 'all', so: z.so || 'fy', izv: 0, met: null, q: '', me: 0, ko: 0, n: 0, op: 0, ci: 0, sta: 0, rok: z.kad ? 1 : 0 };
    }
    S.met = S.izv && P[S.izv] && (S.met === null || S.met === 0 || P[S.met]) ? S.met : null;
    if (!ir(laiki().map(function (x) { return x[0]; }), S.kad) || (!S.rok && S.kad === '0' && !D.W[0].dn.length)) S.kad = sakumaLaiks();
    if (!ir(vietas().map(function (x) { return x[0]; }), S.kas)) S.kas = 'all';
    if (D.iz && w.__nhlPkIz !== D.iz.n + D.l) { w.__nhlPkIz = D.iz.n + D.l; atver(D.iz); }
    zimet();
  }
  function laiki() {
    var o = []; if (D.t) o.push(['t', D.t.n]); D.W.forEach(function (x, i) { o.push([String(i), x.n]); }); o.push(['s', 'Rest of season']); return o;
  }
  function sakumaLaiks() { var i; if (!(D.zi.b && !D.zi.x)) for (i = 0; i < D.W.length; i++) if (D.W[i].dn.length) return String(i); return D.W[1] && D.W[1].dn.length ? '1' : (D.W[0].dn.length ? '0' : 's'); }
  function vietas() { var c = D.V[0] + D.V[1] + D.V[2] > 0; return [['all', 'All']].concat(c ? [['C', 'C'], ['LW', 'LW'], ['RW', 'RW']] : [['F', 'F']], [['D', 'D'], ['G', 'Goalies']]); }
  function atver(z) {                                    // maiņa no Action feed vai sākuma skats (?pk=)
    var a = P[z.a], p = z.pk || ''; S.q = ''; S.me = 0; S.so = 'fy'; S.n = 0; S.ci = 0; S.rok = 1;
    if (a) { S.kad = D.W[z.w] ? String(z.w) : '0'; S.kas = a.f === 'G' ? 'G' : 'all'; S.izv = z.a; S.met = z.d && P[z.d] && P[z.d].o ? z.d : (z.d ? null : 0); if (S.met === 0 && B0.vt < 1) S.met = null; S.op = tel(1240) ? 1 : 0; }
    else if (p) { if (p.charAt(0) === 'G') { S.kas = 'G'; if (D.t) S.kad = 't'; } else { S.kas = 'all'; S.kad = D.W[+p.charAt(0)] ? p.charAt(0) : S.kad; } S.izv = 0; S.met = null; }
  }

  // ---------------- aprēķins: labākais sastāvs katrai dienai (tas pats, kas fan_optimizet) ----------------
  function spele(x, i) { var s = D.S[x.t]; return !!(s && s[i]) && !(x.nd > i) && !(x.ld < i) && !(i === 0 && D.sa && (!x.o || x.jn) && ir(D.sa, x.t)); }
  function sadale(L, VT) {                               // L – laukuma spēlētāji, labākie pirmie, VT – vietas; atgriež ieliktos
    var ip = [], i, n = 0;
    function likt(i, red) {
      for (var j = 0; j < VT.length; j++) if (!red[j] && ir(L[i].e, VT[j])) { red[j] = 1; if (ip[j] === undefined || likt(ip[j], red)) { ip[j] = i; return true; } }
      return false;
    }
    for (i = 0; i < L.length && n < VT.length; i++) if (likt(i, {})) n++;
    return ip.filter(function (x) { return x !== undefined; }).map(function (x) { return L[x]; });
  }
  // kategoriju summas: [sagaidāmais × nk, dispersija × nk, vārtsargu starti, metieni, ielaistie, atvairītie, ielaisto dispersija, spēles, minūtes]
  function pieliek(c, x, p) {
    if (!x.k) return; var n = D.kl.length, G = D.kc.gd, e;
    if (x.f !== 'G') { x.k.forEach(function (r, j) { var k = D.sk[j], i = KI[k]; if (k === 'atoi') c[2 * n + 6] += r; else { c[i] += r; c[n + i] += k === 'pm' ? D.kc.pm : Math.max(r, .01) * (D.kc.phi[k] || 1); } }); c[2 * n + 5]++; return; }
    e = p < 1 ? p * (1 - p) : 0; c[2 * n] += p; c[2 * n + 1] += p * x.k[3]; c[2 * n + 2] += p * x.k[4]; c[2 * n + 3] += p * x.k[2]; c[2 * n + 4] += p * G.ga;
    ['w', 'so', 'sv'].forEach(function (k, j) { var i = KI[k], r = x.k[j]; if (i === undefined) return; c[i] += p * r; c[n + i] += p * (k === 'sv' ? G.sv : r * (1 - Math.min(r, 1))) + e * r * r; });
  }
  function diena(sk, va, i) {                            // {v punkti, l {id: devums}, n laukuma spēlētāji, p vārtsargu startu varbūtības, q dispersija, c kategorijas}
    var o = { v: 0, l: {}, n: 0, p: [], q: 0, c: D.kl.length ? new Array(2 * D.kl.length + 7).fill(0) : null }, vi = D.G, vt = VT, sl = i === 0 && D.lk;
    if (sl) { vi = D.G0; vt = VT0; }                       // šovakar jau spēlējošo vietas ir slēgtas – pārlūks sadala tikai atlikušās
    function var_(x) { return spele(x, i) && !(sl && ir(sl, x.id)); }
    sadale(sk.filter(var_), vt).forEach(function (x) { o.v += x.g; o.l[x.id] = x.g; o.n++; o.q += x.q; if (o.c) pieliek(o.c, x); });
    va.filter(var_).map(function (x) { return [x, (x.st || {})[i] || 0]; }).sort(function (a, b) { return b[0].g * b[1] - a[0].g * a[1]; }).forEach(function (z) {
      var x = z[0], p = z[1]; if (vi < 1 || p <= 0) return;
      o.v += p * x.g; o.l[x.id] = p * x.g; o.p.push(p); o.q += p * D.vd + p * (1 - p) * x.g * x.g; if (o.c) pieliek(o.c, x, p); if (p >= .5) vi--;
    });
    return o;
  }
  function pecG(a, b) { return b.g - a.g; }
  function baze(L, lt, ad) {                             // sastāvs: L – id, lt – cik papildinājumu jau izmantojuši brīvu vietu, ad – pievienotie (plānam)
    var X = L.map(function (i) { return P[i]; });
    return { L: L, lt: lt, ad: ad, vt: D.br + D.ui.length - lt, sk: X.filter(function (x) { return x.f !== 'G' && !x.out; }).sort(pecG), va: X.filter(function (x) { return x.f === 'G' && !x.out; }), d: {}, m: {} };
  }
  function dn(b, i) { return b.d[i] || (b.d[i] = diena(b.sk, b.va, i)); }
  function maina(b, a, m, nd) {                          // ko dod: pievieno a (0 – nevienu), izmet m (0 – nevienu) nedēļā nd
    var A = P[a], M = P[m], o = { a: a, m: m, w: nd, v: 0, q: 0, d: {}, s: {}, c: D.kl.length ? new Array(2 * D.kl.length + 7).fill(0) : null, y: {} }, sk = b.sk, va = b.va;
    if (M) { if (M.f === 'G') va = va.filter(function (x) { return x !== M; }); else sk = sk.filter(function (x) { return x !== M; }); }
    if (A && !A.out) { if (A.f === 'G') va = va.concat(A); else sk = sk.concat(A).sort(pecG); }
    D.W[nd].dn.forEach(function (i) {
      var pa = A && !A.out && spele(A, i), pm = M && !M.out && spele(M, i), x, y; if (!pa && !pm) return;
      x = dn(b, i); y = o.y[i] = diena(sk, va, i); o.v += o.d[i] = y.v - x.v; o.q += y.q - x.q; if (o.c) y.c.forEach(function (z, j) { o.c[j] += z - x.c[j]; });
      if (pa) o.s[i] = y.l[a] === undefined ? 0 : 1;
    });
    return o;
  }

  // ---------------- uzvaras iespēja (tas pats, kas fan_punktu_prognoze un fan_kat_prognoze) ----------------
  function Phi(x) {
    var z = Math.abs(x) / Math.SQRT2, t = 1 / (1 + .3275911 * z), e = 1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - .284496736) * t + .254829592) * t * Math.exp(-z * z);
    return x >= 0 ? .5 * (1 + e) : .5 * (1 - e);
  }
  function invN(p) {                                     // apgrieztais normālsadalījums (Acklam)
    var a = [-39.69683028665376, 220.9460984245205, -275.9285104469687, 138.3577518672690, -30.66479806614716, 2.506628277459239], b = [-54.47609879822406, 161.5858368580409, -155.6989798598866, 66.80131188771972, -13.28068155288572],
      c = [-.007784894002430293, -.3223964580411365, -2.400758277161838, -2.549732539343734, 4.374664141464968, 2.938163982698783], e = [.007784695709041462, .3224671290700398, 2.445134137142996, 3.754408661907416], q, r;
    if (p < .02425) { q = Math.sqrt(-2 * Math.log(p)); return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / ((((e[0] * q + e[1]) * q + e[2]) * q + e[3]) * q + 1); }
    if (p > .97575) return -invN(1 - p);
    q = p - .5; r = q * q; return (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1);
  }
  function izloze() {                                    // tie paši gadījuma skaitļi, kas _fan_normali un _fan_kat_izloze
    var n = D.kl.length, k = 2048 * n, z = new Float64Array(k + 1), a = 20262027 | 0, i, j, r, u1, u2, t, X = [], s;
    function u() { a = (a + 0x6D2B79F5) | 0; t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return (((t ^ (t >>> 14)) >>> 0) + .5) / 4294967296; }
    for (i = 0; i < k; i += 2) { u1 = u(); u2 = u(); r = Math.sqrt(-2 * Math.log(u1)); z[i] = r * Math.cos(2 * Math.PI * u2); z[i + 1] = r * Math.sin(2 * Math.PI * u2); }
    for (j = 0; j < n; j++) { X.push(new Float64Array(4096)); for (i = 0; i < 2048; i++) { s = 0; for (r = 0; r < n; r++) s += z[i * n + r] * D.kc.sak[j][r]; X[j][i] = s; X[j][2048 + i] = -s; } }
    return X;
  }
  function uzvara(R) {                                   // R – [mana, pretinieka, iespēja, izkliede] pa kategorijām → iespēja uzvarēt vairāk kategoriju (neizšķirts – puse)
    IZL = IZL || izloze(); var r = new Int8Array(4096), i, k = 0;
    R.forEach(function (x, j) {
      var z = invN(Math.min(.999, Math.max(.001, x[2]))), ro = ir(D.kc.ves, D.kl[j][0]) ? .5 / Math.max(x[3], .5) : 0, a = ro - z, b = -ro - z, X = IZL[j], y;
      for (var i = 0; i < 4096; i++) { y = X[i]; if (y > a) r[i]++; else if (y < b) r[i]--; }
    });
    for (i = 0; i < 4096; i++) k += r[i] > 0 ? 1 : (r[i] === 0 ? .5 : 0);
    return k / 4096;
  }
  function izdosies(L, jau, mn) {                        // iespēja sasniegt vārtsargu startu minimumu
    var v = mn - jau, s = [1]; if (v <= 0) return 1;
    L.forEach(function (p) { var n = [], i; for (i = 0; i <= s.length; i++) n.push((i < s.length ? s[i] : 0) * (1 - p) + (i ? s[i - 1] * p : 0)); s = n; });
    return Math.min(1, s.slice(v).reduce(function (a, x) { return a + x; }, 0));
  }
  function katRinda(kb, c, gs) {
    var n = D.kl.length, eg = c[2 * n], sa = c[2 * n + 1], ga = c[2 * n + 2], vga = c[2 * n + 4], sp = c[2 * n + 5], toi = c[2 * n + 6], mn = kb.gs[0], iy = mn ? izdosies(gs, kb.gs[1], mn) : 1, io = kb.gs[2];
    return D.kl.map(function (K, i) {
      var k = K[0], z = kb.i[i], py, po, v1, m, p, sd = 1;
      if (k !== 'gaa' && k !== 'svp' && k !== 'atoi') { py = c[i] + z[0]; po = z[1]; sd = Math.sqrt(D.K * (c[n + i] + z[2]) + .02); p = Phi((py - po) / sd); }
      else {
        po = z[2]; py = null; v1 = 0;
        if (k === 'gaa') { m = z[1] + eg * 60; if (m > 15) { py = (z[0] + ga) * 60 / m; v1 = vga * Math.pow(60 / m, 2) + Math.pow(.15 * eg * 60 / m, 2); } }
        else if (k === 'svp') { m = z[1] + sa; if (m > 5) { py = 1 - (z[0] + ga) / m; v1 = .09 * sa / (m * m) + Math.pow(.005 * sa / m, 2); } }
        else { m = z[1] + sp; if (m > .5) { py = (z[0] + toi) / m; v1 = sp * D.kc.toi / (m * m) + .3 * Math.pow(sp / m, 2); } }
        p = py === null ? (po === null ? .5 : .1) : (po === null ? .9 : Phi((k === 'gaa' ? po - py : py - po) / Math.max(Math.sqrt(v1 + z[3]), 1e-4)));
        if (mn && k !== 'atoi') p = iy * io * p + iy * (1 - io) + .5 * (1 - iy) * (1 - io);
      }
      return [py, po, Math.min(.99, Math.max(.01, p)), sd];
    });
  }
  function summas(b, nd) {                               // sastāva izejas skaitļi mačam: Python dotie + starpība pret sākuma sastāvu
    if (b.m[nd]) return b.m[nd]; var x = D.W[nd], o = { q: 0, v: 0, c: null }, n;
    if (x.kb) { o.c = x.kb.v.map(function (y) { return y || 0; }).concat(x.kb.d.map(function (y) { return y || 0; }), x.kb.s); }
    if (b !== B0) x.dn.forEach(function (i) { var a = dn(b, i), z = dn(B0, i); o.v += a.v - z.v; o.q += a.q - z.q; if (o.c) for (n = 0; n < o.c.length; n++) o.c[n] += a.c[n] - z.c[n]; });
    b.m[nd] = o; o.r = iespR(b, nd, null, null); o.p = o.r ? (o.r.p !== undefined ? o.r.p : uzvara(o.r)) : null; return o;
  }
  function iespR(b, nd, r, tikai) {                      // mača rindas pēc maiņas r (tikai – skaita vienu dienu)
    var x = D.W[nd], o = b.m[nd], gs, c, p, sd, df, dq; if (!x.kb && !x.pr) return null;
    function dd(i) { return r && r.y[i] && (tikai === null || tikai === i) ? r.y[i] : dn(b, i); }
    if (x.kb) {
      c = o.c.slice(); if (r) x.dn.forEach(function (i) { var y = dd(i), z = dn(b, i); if (y !== z) y.c.forEach(function (q, j) { c[j] += q - z.c[j]; }); });
      gs = x.kb.g0.slice(); x.dn.forEach(function (i) { gs = gs.concat(dd(i).p); }); return katRinda(x.kb, c, gs);
    }
    df = x.pr[0] + o.v; dq = x.pr[1] + o.q; if (r) x.dn.forEach(function (i) { var y = dd(i), z = dn(b, i); df += y.v - z.v; dq += y.q - z.q; });
    sd = Math.sqrt(Math.max(D.K * (dq + x.pr[2]), .01)); p = Phi(df / sd);
    return { p: p > .99 && sd < .2 ? 1 : (p < .01 && sd < .2 ? 0 : Math.min(.99, Math.max(.01, p))) };
  }
  function uzv(b, r, tikai) {                            // uzvaras iespējas izmaiņa procentpunktos (null – mača nav)
    var o = summas(b, r.w), x; if (o.p === null) return null; x = iespR(b, r.w, r, tikai === undefined ? null : tikai); return ((x.p !== undefined ? x.p : uzvara(x)) - o.p) * 100;
  }
  function kat(nd) { return !!(D.W[nd] && D.W[nd].kb); }  // kategoriju līga ar maču – galvenais skaitlis ir uzvaras iespēja
  function mer(b, r) { return kat(r.w) ? (r.dp === undefined ? (r.dp = uzv(b, r)) : r.dp) : r.v; }

  // ---------------- kurš iet prom ----------------
  function ps(b, nd, i) {                                // spēlētāja prognoze nedēļā
    var x = D.W[nd], s = (x.ps || {})[i] || 0; if (b !== B0) x.dn.forEach(function (q) { s += (dn(b, q).l[i] || 0) - (dn(B0, q).l[i] || 0); }); return s;
  }
  function metami(b, nd, visi) {                         // kurus drīkst izmest, mazākā prognoze pirmā (visi – arī plaši paņemtie)
    return b.L.filter(function (i) { var x = P[i]; return x.f !== 'G' && !x.nc && !ir(b.ad, i) && !ir(D.ui, i) && (visi || !x.sg); }).map(function (i) { return [ps(b, nd, i), P[i].g, i]; })
      .sort(function (a, c) { return a[0] - c[0] || a[1] - c[1]; }).map(function (x) { return x[2]; });
  }
  function starti(x, nd) { return D.W[nd].dn.reduce(function (s, i) { return s + (spele(x, i) ? (x.st || {})[i] || 0 : 0); }, 0); }
  function vgMetami(b, a, nd) {                          // vārtsargi ar mazāk startiem nekā pievienojamajam
    var s = starti(P[a], nd); return b.L.filter(function (i) { var x = P[i]; return x.f === 'G' && !x.nc && !x.sg && !ir(b.ad, i) && (x.out ? 0 : starti(x, nd)) < s - .25; })
      .sort(function (x, y) { return starti(P[x], nd) - starti(P[y], nd) || P[x].g - P[y].g; });
  }
  function vgPilns(b) { return D.gl && b.L.filter(function (i) { return P[i].f === 'G' && !(P[i].ld !== undefined); }).length >= D.gl; }
  function varianti(b, a, nd) {                          // izmetamo varianti, ko salīdzina (0 – nevienu); tukšs – nav ko ieteikt
    var A = P[a]; if (!D.m) return [0];
    if (A.f === 'G' && vgPilns(b)) return vgMetami(b, a, nd).slice(0, 3);
    if (b.vt > 0) return [0];
    if (A.f === 'G') return vgMetami(b, a, nd).slice(0, 2).concat(metami(b, nd).sort(function (x, y) { return P[x].g - P[y].g; }).slice(0, 3));      // kā _fan_vg_izmetamie
    return metami(b, nd).filter(function (i) { return P[i].g < A.g; }).slice(0, 3);
  }
  function mainas(b, a, nd) {                            // visi salīdzinātie varianti, labākais pirmais
    var k = (b === B0 ? '' : 'x') + a + '/' + nd, X; if (b === B0 && LST[k]) return LST[k];
    X = varianti(b, a, nd).map(function (m) { return maina(b, a, m, nd); }); X.sort(function (x, y) { return mer(b, y) - mer(b, x); }); if (b === B0) LST[k] = X; return X;
  }
  function uzIR(b) { var i = b.lt - Math.max(0, D.br); return b.vt > 0 && i >= 0 && D.ui[i] ? P[D.ui[i]] : null; }      // kurš pāriet uz brīvo IR vietu

  // ---------------- saraksts ----------------
  function dienas(kad) { return kad === 't' ? (D.t ? [D.t.i] : []) : (kad === 's' ? [] : D.W[+kad].dn); }
  function ned(kad) { return kad === 't' ? D.t.w : (kad === 's' ? 0 : +kad); }
  function speles(x, dd) { return dd.reduce(function (s, i) { return s + (spele(x, i) ? (x.f === 'G' ? (x.st || {})[i] || 0 : 1) : 0); }, 0); }
  function derKas(x) { var k = S.kas; return k === 'all' || (k === 'G' || k === 'D' || k === 'F' ? x.f === k : (x.f === 'F' && ir(x.e, SEC.indexOf(k)))); }
  function sliktakais(x) {                               // atlikusī sezona: mazākās vērtības spēlētāji, kurus drīkst izmest
    var g = x.f === 'G', L = B0.L.filter(function (i) { var y = P[i]; return !y.nc && !y.sg && !ir(D.ui, i) && (g && vgPilns(B0) ? y.f === 'G' : g || y.f !== 'G'); }).sort(function (a, b) { return P[a].v - P[b].v; });
    return L.slice(0, 3);
  }
  function rez(i, kad) {                                 // {r maiņa, v galvenais skaitlis, k nedēļas skaitlis} izvēlētajam laikam
    var x = P[i], k = 'r' + kad + i, o, X, nd; if (LST[k]) return LST[k];
    if (kad === 's') { X = !D.m || (B0.vt > 0 && !(x.f === 'G' && vgPilns(B0))) ? [0] : sliktakais(x); o = { r: null, L: X, v: X.length ? x.v - (X[0] ? P[X[0]].v : 0) : null }; }
    else {
      nd = ned(kad); X = mainas(B0, i, nd); o = { r: X[0] || null, L: X.map(function (r) { return r.m; }), v: X[0] ? mer(B0, X[0]) : null };
      if (kad === 't') { o.k = o.v; o.v = X[0] ? diena1(X[0]) : null; }
    }
    return (LST[k] = o);
  }
  function diena1(r) { return kat(r.w) ? uzv(B0, r, D.t.i) : (r.d[D.t.i] || 0); }      // tikai pirmā diena, kad viņš var spēlēt
  function kartot() { var o = [['fy', D.m ? 'Best for you' : 'Best projection'], ['tr', 'Most added'], ['l', 'Last 14 days'], ['dt', 'More ice time']]; if (S.kas === 'G') return o.slice(0, 2); D.sk.forEach(function (k, j) { o.push(['k' + j, D.kl[KI[k]][2]]); }); return o; }
  function karto(x) { var s = S.so; return s === 'tr' ? x.d7 : (s === 'l' ? x.l : (s === 'dt' ? x.dt : (s.charAt(0) === 'k' && x.k && x.f !== 'G' ? x.k[+s.slice(1)] : null))); }
  function rindas() {
    var q = norm(S.q).trim(), dd = dienas(S.kad), X, lim = S.n || 12, kk, L;
    if (D.L) return (D.L[S.kad + '|' + S.kas] || []).map(function (i) { return { i: i, z: rez(i, S.kad) }; });
    if (q) {
      kk = q.split(/\s+/); L = D.F.filter(function (i) { return kk.every(function (t) { return P[i].nm.indexOf(t) >= 0; }); });
      X = L.slice(0, 40).map(function (i) { return { i: i, z: rez(i, S.kad) }; }); X.visi = X.length; return X;
    }
    L = D.F.filter(function (i) { var x = P[i]; return !x.out && derKas(x) && (S.kad === 's' || speles(x, dd) > (x.f === 'G' ? .05 : 0)); });
    if (S.so !== 'fy') {
      L = L.filter(function (i) { return karto(P[i]) !== null && karto(P[i]) !== undefined; }).sort(function (a, b) { return karto(P[b]) - karto(P[a]) || P[b].g - P[a].g; });
      X = L.slice(0, lim).map(function (i) { return { i: i, z: rez(i, S.kad) }; }); X.visi = L.length; return X;
    }
    if (S.kad !== 's') L = L.map(function (i) { return [speles(P[i], dd) * P[i].g, i]; }).sort(function (a, b) { return b[0] - a[0]; }).map(function (x) { return x[1]; });
    kk = S.kad === 's' ? L.length : Math.max(60, lim + 30);
    X = L.filter(function (i) { return P[i].f !== 'G'; }).slice(0, kk).concat(L.filter(function (i) { return P[i].f === 'G'; }).slice(0, S.kas === 'G' ? 40 : 12)).map(function (i) { return { i: i, z: rez(i, S.kad) }; }).sort(function (a, b) { var x = a.z.v === null ? -1e9 : a.z.v, y = b.z.v === null ? -1e9 : b.z.v; return y - x || P[b.i].g - P[a.i].g; });
    kk = L.length; X = X.slice(0, lim); X.visi = kk; return X;
  }

  // ---------------- vairākas maiņas kopā ----------------
  function izm() { return (D.tr || []).filter(function (x) { return x[0]; }).length; }                  // izmēģinātie papildinājumi – it kā jau izdarīti
  function atlic(nd) {                                   // cik papildinājumu paliek (undefined – limita nav vai nav zināms)
    var a = D.ad.atl, n = nd ? D.zi.n : a, k = izm(); if (n === undefined || n === null) return undefined;
    return Math.max(0, n - (nd ? (a === undefined ? 0 : Math.max(0, k - a)) : k));
  }
  function plans(nd) {                                   // soli pa solim labākais papildinājums (līdz atlikušo papildinājumu skaitam)
    var n = atlic(nd), b = B0, o = [], K, i, s; if (n === undefined) n = 3; n = Math.min(4, n);
    K = D.F.filter(function (i) { return !P[i].out && speles(P[i], D.W[nd].dn) > .05; }).map(function (i) { return [speles(P[i], D.W[nd].dn) * P[i].g, i]; }).sort(function (a, b) { return b[0] - a[0]; });
    K = K.filter(function (x) { return P[x[1]].f !== 'G'; }).slice(0, 45).concat(K.filter(function (x) { return P[x[1]].f === 'G'; }).slice(0, 8)).map(function (x) { return x[1]; });
    for (s = 0; s < n; s++) {
      var lab = null, R = []; K.forEach(function (a) { if (ir(b.L, a)) return; var r = mainas(b, a, nd)[0]; if (!r) return; R.push([mer(b, r), a]); if (!lab || mer(b, r) > mer(b, lab)) lab = r; });
      K = R.sort(function (x, y) { return y[0] - x[0]; }).slice(0, 20).map(function (x) { return x[1]; });      // nākamajos soļos – tikai labākie
      if (!lab || mer(b, lab) < .5) break;
      i = lab.m ? null : uzIR(b); o.push({ a: lab.a, m: lab.m, ir: i ? i.sv : '', v: mer(b, lab) });
      b = baze(b.L.filter(function (x) { return x !== lab.m; }).concat(lab.a), b.lt + (lab.m ? 0 : 1), b.ad.concat(lab.a));
    }
    return o;
  }
  function planaDati(nd) {                               // rēķina pēc uzzīmēšanas, lai lapa parādās uzreiz (null – vēl top)
    if (PLN[nd]) return PLN[nd]; if (!rekins) rekins = w.setTimeout(function () { rekins = 0; if (!D) return; PLN[nd] = plans(nd); zimet(); }, 60); return null;
  }

  // ---------------- izskats ----------------
  function tel(p) { return w.matchMedia('(max-width: ' + (p || 768) + 'px)').matches; }
  function av(i, kl) {
    var x = P[i], u = 'https://assets.nhle.com/mugs/nhl/' + D.fs + '/' + x.t + '/' + i + '.png', s = FOTO[u];
    return '<span class="bp-av' + (s === 1 ? ' ok' : '') + (kl ? ' ' + kl : '') + '" style="--k:' + ((D.KR[x.t] || ['#334155'])[0]) + '"><i>' + esc(x.ini) + '</i>' + (s === 0 ? '' : '<img src="' + u + '" alt="" decoding="async">') + '</span>';
  }
  function seg(a, L, v, nos) { return '<div class="bp-seg" role="group" aria-label="' + nos + '" data-k="s' + a + '">' + L.map(function (x) { return '<button type="button" data-a="' + a + ':' + x[0] + '" aria-pressed="' + (x[0] === v) + '">' + (x[0] === 's' ? 'Rest of season<u>Season</u>' : x[1]) + '</button>'; }).join('') + '</div>'; }
  function vien() { return S.kad === 's' ? 'value' : (kat(ned(S.kad)) ? 'win chance' : (D.kl.length ? 'value' : 'points')); }
  function skT(v, kad) { return v === null || v === undefined ? '\u2013' : !D.m ? v.toFixed(kad === 's' ? 0 : 1) : (kad === 's' ? zm(v, 0) : (kat(ned(kad)) ? zm(v, 1) + '%' : zm(v, 1))); }
  function sl(v, kad) { return v === null || v === undefined ? ' tk' : kr(v, kad === 's' ? .5 : .049); }
  function op(x, i) { var s = (D.S[x.t] || {})[i]; return s ? s[0] : ''; }
  function suna(x, r, i) {                               // nedēļas diena: zaļa – aizpilda brīvu vietu, ciāna – spēlē vājāka vietā, pelēka – paliek uz soliņa
    var s = (D.S[x.t] || {})[i], o, t; if (!s) return '<span class="bp-dc tk">\u00b7</span>'; o = esc(s[0]);
    if (!spele(x, i) || i < D.no) return '<span class="bp-dc pg">' + o + '</span>';
    t = (s[0].charAt(0) === '@' ? 'at ' + s[0].slice(1) : 'vs ' + s[0]) + (s[x.f === 'G' ? 2 : 1] === 'z' ? ' \u00b7 easy matchup' : (s[x.f === 'G' ? 2 : 1] === 's' ? ' \u00b7 tough matchup' : ''));
    if (x.f === 'G') return '<span class="bp-dc ' + stK(x, i) + '" title="' + esc(t + (apst(x, i) ? ' \u00b7 confirmed starter' : ' \u00b7 chance to start')) + '">' + stT(x, i) + '</span>';
    if (!r || !D.m) return '<span class="bp-dc ' + (s[1] === 'z' ? 'zv' : 'cv') + '" title="' + esc(t) + '">' + o + '</span>';
    return '<span class="bp-dc ' + (!r.s[i] ? 'so' : (r.d[i] >= x.g * .9 ? 'zv' : 'cv')) + '" title="' + esc(t + (!r.s[i] ? ' \u00b7 would sit on your bench' : (r.d[i] >= x.g * .9 ? ' \u00b7 fills an open spot' : ' \u00b7 plays instead of someone weaker'))) + '">' + o + '</span>';
  }
  function apst(x, i) { return !!x.cf && ir(x.cf, i); }                                                                             // Daily Faceoff apstiprināts starts
  function stT(x, i) { return apst(x, i) ? '\u2713' : Math.min(99, Math.round(((x.st || {})[i] || 0) * 100)) + '%'; }
  function stK(x, i) { return apst(x, i) ? 'zv' : (((x.st || {})[i] || 0) >= .5 ? 'dv' : 'ng'); }
  function birkas(x) { return (x.z ? '<span class="bp-bi o">' + esc(x.z) + '</span>' : '') + (x.wv ? '<span class="bp-bi y" title="On waivers \u2013 put in a claim">waivers \u00b7 ' + esc(x.wv) + '</span>' : ''); }
  function meta(x) { return x.p + ' \u00b7 ' + x.t + (x.f === 'G' ? (x.sva ? ' \u00b7 ' + sv(x.sva) + ' SV%' : '') : ' \u00b7 ' + x.g.toFixed(2) + (D.kl.length ? ' value/G' : ' FP/G')); }
  function forma(x) { return x.l && x.s ? (x.l > x.s * 1.15 ? ' zl' : (x.l < x.s * .85 ? ' sk' : '')) : ''; }                          // pēdējās 14 dienas pret sezonu
  function vards(x, iss) { return '<span class="bp-n"><span class="bp-n1"><b>' + esc(x.n) + '</b>' + birkas(x) + '</span><small>' + (iss ? x.p + ' \u00b7 ' + x.t : meta(x)) + '</small></span>'; }
  function trends(x) { return '<span class="bp-tr' + (x.d7 >= 1 ? ' zl' : '') + '">' + (x.d7 === undefined || x.d7 === null ? '\u2013' : zm(x.d7, 1) + '%') + '</span>'; }
  function kolona(x) {                                   // kolonna pirms pēdējās: Trend vai rādītājs, pēc kura kārto
    var s = S.so, v = karto(x); if (S.kas === 'G' && s === 'fy' && S.kad !== 's') return '<span class="bp-tr iz">' + speles(x, dienas(S.kad)).toFixed(1) + '</span>'; if (s === 'fy' || s === 'tr') return trends(x);
    return '<span class="bp-tr iz">' + (v === null || v === undefined ? '\u2013' : (s === 'dt' ? zm(v, 1) + ' min' : v.toFixed(2).replace(/^-0\.00$/, '0.00').replace('-', '\u2212'))) + '</span>';
  }
  function kolN() { var s = S.so; return S.kas === 'G' && s === 'fy' && S.kad !== 's' ? 'Starts' : s === 'fy' || s === 'tr' ? 'Trend' : (s === 'l' ? '14 days' : (s === 'dt' ? 'Ice time' : D.kl[KI[D.sk[+s.slice(1)]]][1] + '/G')); }
  var IZ = 0;                                                                                                                       // redzamajā panelī izvēlētais
  function poga(q, sat, kl) { return '<button type="button" class="bp-r ' + kl + '" data-k="r' + q.i + '" data-a="izv:' + q.i + '" aria-pressed="' + (q.i === IZ) + '">' + sat + '<span class="bp-ie"><b class="' + sl(q.z.v, S.kad) + '">' + skT(q.z.v, S.kad) + '</b><small>' + vien() + '</small></span><span class="bp-go">' + ik('bu') + '</span></button>'; }
  function saraksts(X) {
    var G = S.kas === 'G', kad = S.kad, W = D.W[ned(kad)], h, D1, n, nov = D.m ? 'For you' : 'Projected', kl;
    if (kad === 's') {
      kl = 'ros'; h = '<div class="bp-rh ros"><span>Free agent</span><span class="lab">' + (G ? 'Starts left' : 'Last 14 days') + '</span><span class="lab" title="Projected ' + (D.kl.length ? 'category value' : 'points') + ' per game \u00d7 games left">Value left</span><span class="lab" title="Change in ESPN rostered % over 7 days">' + kolN() + '</span><span class="lab">' + (D.m && B0.vt < 1 ? 'vs your worst' : nov) + '</span><span></span></div>'
        + X.map(function (q) {
          var x = P[q.i], g = x.f === 'G', l = x.l === null || x.l === undefined;
          return poga(q, '<span class="bp-sp">' + av(q.i) + vards(x) + '</span>' + (g ? '<span class="bp-nr">' + (G ? '<b>' + x.gl + '</b><small>starts left</small>' : '<b class="tk">\u2013</b>') + '</span>' : '<span class="bp-nr"><b class="' + forma(x) + '">' + (l ? '\u2013' : x.l.toFixed(2)) + '</b><small>season ' + (x.s ? x.s.toFixed(2) : '\u2013') + '</small></span>')
            + '<span class="bp-nr v2"><b>' + Math.round(x.v) + '</b><small>' + (g && G ? 'value' : x.gl + (g ? ' starts' : ' games')) + '</small></span>' + kolona(x), 'ros');
        }).join('');
    } else if (kad === 't') {
      kl = 'r1'; h = '<div class="bp-rh r1"><span>Free agent \u00b7 plays ' + D.t.v + '</span><span class="vd">Game</span><span class="lab">' + (S.so === 'fy' ? (G ? 'SV%' : (D.kl.length ? 'Value/G' : 'FP/G')) : kolN()) + '</span><span class="lab">' + D.t.n + '</span><span></span></div>'
        + X.map(function (q) {
          var x = P[q.i], g = x.f === 'G', s = op(x, D.t.i), r = q.z.r, on = r && r.s[D.t.i], k = g ? stK(x, D.t.i) : (!s ? 'tk' : (!D.m || !r ? 'cv' : (!on ? 'so' : (r.d[D.t.i] >= x.g * .9 ? 'zv' : 'cv'))));
          return poga(q, '<span class="bp-sp">' + av(q.i) + vards(x, 1) + (x.d7 >= 2 ? '<span class="bp-bi o t2">\u25b2 ' + x.d7.toFixed(1) + '% rostered</span>' : (x.dt >= 1.5 ? '<span class="bp-bi z t2">+' + x.dt.toFixed(1) + ' min ice</span>' : '')) + '</span><span class="bp-dc gar ' + k + '">' + (s ? (s.charAt(0) === '@' ? '@ ' + esc(s.slice(1)) : 'vs ' + esc(s)) + (g ? ' ' + stT(x, D.t.i) : '') : 'no game') + '</span>' + (S.so === 'fy' ? '<span class="bp-tr iz">' + (g ? (x.sva ? sv(x.sva) : '\u2013') : x.g.toFixed(2)) + '</span>' : kolona(x)), 'r1');
        }).join('');
    } else {
      D1 = redzamas(W); n = D1.length; kl = '';
      h = '<div class="bp-rh"><span>Free agent</span>' + D1.map(function (y) {
        var b = ((G ? W.bv : W.b) || {})[y[0]], v = y[0] >= D.no && y[5], sod = y[0] === 0;
        return '<span class="bp-dh' + (sod ? ' sd' : '') + (y[3] && v ? '' : ' tk') + '"><b>' + y[1] + '<u> ' + y[2] + '</u></b>' + (y[3] && v && D.m && b ? '<em class="' + (b > 9 ? 'dd' : '') + '" title="Open spots in your lineup">' + b + '<u> open</u></em>' : '<i>' + (!y[3] ? '\u2013' : (!y[5] ? 'played' : (!v ? 'started' : (D.m ? 'full' : dsk(y[3], 'game').replace(' game', '<u> game').replace(/(s?)$/, '$1</u>'))))) + '</i>') + '</span>';
      }).join('') + '<span class="lab" title="Change in ESPN rostered % over 7 days">' + kolN() + '</span><span class="lab">' + nov + '</span><span></span></div>'
        + X.map(function (q) { var x = P[q.i], r = q.z.r; return poga(q, '<span class="bp-sp">' + av(q.i) + vards(x) + '</span>' + D1.map(function (y) { return suna(x, r, y[0]); }).join('') + kolona(x), ''); }).join('');
    }
    if (D.L && X.length) h += h.slice(h.indexOf('<button')).replace(/ data-(k|a)="[^"]*"/g, '').replace(/aria-pressed="true"/g, 'aria-pressed="false"').replace(/<button type="button" class="bp-r/g, '<button type="button" tabindex="-1" aria-hidden="true" disabled class="bl bp-r');
    if (!X.length) h += '<div class="bp-tk">' + (S.q ? 'No free agent with that name.' : (G ? 'No free goalie is expected to start ' : 'No free agents play ') + (kad === 't' ? D.t.v : kad === 's' ? 'any more' : (kad === '0' ? 'this week' : 'next week')) + '.') + '</div>';
    if (!S.q && !D.L && X.visi > X.length) h += '<button type="button" class="bp-ve" data-a="vel">Show more</button>';
    return '<section class="bp-l" data-k="l" style="--n:' + (n || 7) + '">' + h + '</section>';
  }
  function redzamas(W) { var D1 = W.d; if (D1.length > 7) { D1 = D1.filter(function (y) { return y[5] && y[0] >= D.no; }); if (D1.length > 7) D1 = D1.slice(0, 7); } return D1; }
  function saite(uz, prm, tx, kl) { return '<a class="nav-a ' + kl + '" data-nav="u:' + uz + (prm ? '?' + prm : '') + '" href="#">' + tx + '</a>'; }
  function skaitli(x) {
    var L = x.f === 'G' ? [['Save %', x.sva ? sv(x.sva) : '\u2013', ''], ['GAA', x.ga ? x.ga.toFixed(2) : '\u2013', ''], ['Season starts', x.gs || 0, '']]
      : [['Season', x.s ? x.s.toFixed(2) : '\u2013', ''], ['Last 14 days', x.l === null || x.l === undefined ? '\u2013' : x.l.toFixed(2), forma(x)], ['Ice time, last 5', x.dt === undefined ? '\u2013' : (Math.abs(x.dt) < .25 ? 'same' : zm(x.dt, 1) + ' min'), x.dt >= 1 ? 'zl' : (x.dt <= -1 ? 'sk' : '')]];
    return '<div class="bp-fk">' + L.map(function (z) { return '<div><small>' + z[0] + '</small><b class="' + z[2] + '">' + z[1] + '</b></div>'; }).join('') + '</div>';
  }
  function kasIet(i, kad, izv) {                         // „Who goes”: ieteiktie (vai „Nobody”, ja ir brīva vieta), citi – pēc izvēles
    var x = P[i], L = rez(i, kad).L.slice(), nd = ned(kad), h, ko;
    function r(m) {
      var y = P[m], v = kad === 's' ? x.v - (m ? y.v : 0) : mer(B0, mainaM(i, m, nd)), ira = m ? null : uzIR(B0), nc = m && y.nc;
      return '<button type="button" class="bp-iz" data-k="w' + m + '" data-a="met:' + m + '" aria-pressed="' + (m === izv) + '"' + (nc ? ' disabled' : '') + '>' + (m ? av(m) : (ira ? av(ira.id) : '<span class="bp-av ne">' + ik('ok') + '</span>')) + '<span class="bp-n"><b>' + (m ? esc(y.n) : 'Nobody') + '</b><small>'
        + (m ? y.p + ' \u00b7 ' + y.t + (nc ? ' \u00b7 can\u2019t be dropped' : (y.r !== undefined ? ' \u00b7 ' + y.r + '% rostered' : '')) : (ira ? 'Move ' + esc(ira.n) + ' to IR first' : 'You have an open roster spot')) + '</small></span>' + (nc ? '' : '<b class="' + sl(v, kad) + '">' + skT(v, kad) + '</b>') + '</button>';
    }
    if (izv !== null && !ir(L, izv)) L.push(izv);
    ko = B0.L.filter(function (m) { return !ir(L, m) && !P[m].jn && P[m].ld === undefined && !P[m].is; }).sort(function (a, b) { return P[a].v - P[b].v; });
    h = '<div class="bp-ks' + (izv === 0 ? ' nav' : '') + '"><span class="bp-lb">Who goes' + (kad === 't' && L.length ? '<i> \u00b7 whole week</i>' : '') + '</span>' + (L.length ? '' : '<div class="bp-nt">Everybody you could drop is better than ' + esc(x.sv) + ' or rostered in 80%+ of leagues.</div>') + L.map(r).join('');
    if (ko.length) h += '<button type="button" class="bp-ci" data-a="ci" aria-expanded="' + !!S.ci + '">' + (S.ci ? 'Show less' : 'Choose another') + ik('up') + '</button>' + (S.ci ? '<div class="bp-cs" data-sc="ci">' + ko.map(r).join('') + '</div>' : '');
    return h + '</div>';
  }
  var MM = {};
  function mainaM(i, m, nd) { var z = mainas(B0, i, nd).filter(function (r) { return r.m === m; })[0], k; if (z) return z; if (MM.d !== D) MM = { d: D }; k = i + '/' + m + '/' + nd; return MM[k] || (MM[k] = maina(B0, i, m, nd)); }
  function joslas(i, r, nd) {                            // dienu stabiņi: pelēks – tavs sastāvs tagad, zaļš / sarkans – izmaiņa
    var W = D.W[nd], D1 = redzamas(W), mx = 1; D1.forEach(function (y) { mx = Math.max(mx, ((W.p || {})[y[0]] || 0) + Math.max(0, r.d[y[0]] || 0)); });
    return '<div class="bp-nd" style="--n:' + D1.length + '" role="img" aria-label="Projected points of your lineup by day">' + D1.map(function (y) {
      var a = y[5] ? (W.p || {})[y[0]] || 0 : 0, q = r.d[y[0]] || 0, ir_ = Math.abs(q) >= .05, b = Math.min(a, a + q);
      return '<div>' + (ir_ ? '<em class="' + (q < 0 ? 'sk' : '') + '">' + zm(q, 1) + '</em><i class="' + (q > 0 ? 'b1' : 'b2') + '" style="height:' + Math.max(4, Math.abs(q) / mx * 66).toFixed(1) + 'px"></i>' : '') + '<i class="b0" style="height:' + Math.max(y[5] && y[3] ? 3 : 1, b / mx * 58).toFixed(1) + 'px"></i><small>' + y[1] + '</small></div>';
    }).join('') + '</div>';
  }
  function izveletais(X) {                               // izvēlētais spēlētājs un kurš iet prom
    var i = P[S.izv] && !P[S.izv].o && (D.L ? X.some(function (q) { return q.i === S.izv; }) : true) ? S.izv : (X[0] ? X[0].i : 0), z, m; if (!i) return null;
    z = rez(i, S.kad); m = S.izv === i && S.met !== null ? S.met : (z.r ? z.r.m : (S.kad === 's' && z.L.length ? z.L[0] : null)); return { i: i, z: z, m: m };
  }
  function panelis(X) {
    var y = izveletais(X), x, r, h, nd, v, v2, sp, pil, kad = S.kad, me, dr, js, pr; if (!y) return '<section class="bp-p tuks" data-k="p"><div class="bp-tk">Pick a player to see what he does for your team.</div></section>';
    x = P[y.i]; nd = ned(kad); me = vien(); r = y.m === null || kad === 's' ? null : mainaM(y.i, y.m, nd); v = kad === 's' ? (y.m === null ? null : x.v - (y.m ? P[y.m].v : 0)) : (r ? (kad === 't' ? diena1(r) : mer(B0, r)) : null); dr = y.m ? P[y.m] : null;
    h = '<div class="bp-pg">' + av(y.i, 'l') + '<div class="bp-n"><h2>' + esc(x.n) + '</h2><small>' + x.p + ' \u00b7 ' + x.t + (x.r !== undefined ? ' \u00b7 ' + Math.round(x.r) + '% rostered' : '') + '</small></div>' + birkas(x) + '</div>';
    if (kad === 's') {
      h += '<div class="bp-li"><b class="' + sl(v, kad) + '">' + (v === null ? Math.round(x.v) : skT(v, kad)) + '</b><span>value for the rest of the season</span></div><p class="bp-kp">' + (dr ? 'Compared with ' + esc(dr.n) + ', the player you would drop.' : (D.m ? 'Projected ' + (D.kl.length ? 'value' : 'points') + ' per game \u00d7 ' + x.gl + (x.f === 'G' ? ' starts left.' : ' games left.') : 'Projected ' + (D.kl.length ? 'value' : 'points') + ' per game \u00d7 games left.')) + '</p>';
    } else {
      h += '<div class="bp-li"><b class="' + sl(v, kad) + '">' + skT(v, kad) + '</b><span>' + (D.m ? me : 'projected ' + me) + ' ' + (kad === 't' ? D.t.v : (kad === '0' ? D.W[0].n : D.W[1].n).toLowerCase()) + '</span></div>';
      if (r) {
        sp = D.W[nd].dn.filter(function (i) { return r.s[i]; }).length; pil = x.f === 'G' ? [] : D.W[nd].dn.filter(function (i) { return r.s[i] && r.d[i] >= x.g * .9; }); pr = [];
        if (kad === 't') { v2 = mer(B0, r); pr.push(skT(v2, String(nd)) + (kat(nd) ? ' win chance' : '') + ' over the whole week'); }
        else if (!kat(nd) && D.W[nd].pr) { v2 = uzv(B0, r); pr.push('win chance ' + Math.round(summas(B0, nd).p * 100) + '% \u2192 ' + Math.round(summas(B0, nd).p * 100 + v2) + '%'); }
        else if (kat(nd) && Math.abs(r.v) >= .05) pr.push(zm(r.v, 1) + ' projected value');
        pr.push(x.f === 'G' ? 'about ' + starti(x, nd).toFixed(1) + ' starts' : (sp ? dsk(sp, 'game') + ' in your lineup' : 'he would sit on your bench every day'));
        if (pil.length && D.m) pr.push('fills your open ' + pil.map(function (i) { return D.W[nd].d.filter(function (q) { return q[0] === i; })[0][1]; }).join(', '));
        js = D.m ? pr.join(' \u00b7 ') : dsk(speles(x, D.W[nd].dn).toFixed(x.f === 'G' ? 1 : 0) * 1, x.f === 'G' ? 'start' : 'game') + ' ' + (nd ? 'next week' : 'left this week');
        h += '<p class="bp-kp">' + js.charAt(0).toUpperCase() + js.slice(1) + '</p>' + joslas(y.i, r, nd);
        if (kat(nd)) h += katCipi(r);
      } else h += '<p class="bp-kp">Choose who goes to see what he does for your team.</p>';
      if (D.zi.r && nd === 0 && D.t && !x.wv) h += '<div class="bp-nt">Today\u2019s games have started. If you add him now, he can play from ' + D.t.n + '.</div>';
      if (x.wv) h += '<div class="bp-nt">He is on waivers. Put in a claim now; if you get him, he joins you on ' + esc(x.wv) + '.</div>';
    }
    if (D.m) h += kasIet(y.i, kad, y.m);
    if (dr && kad !== 's' && dr.v > x.v * 1.1 + 5) h += '<div class="bp-nt br">' + esc(dr.sv) + ' is worth more for the rest of the season (' + Math.round(dr.v) + ' vs ' + Math.round(x.v) + ').</div>';
    h += skaitli(x);
    if (D.zi.b && (kad === '0' || kad === 't' && nd === 0) && D.m) h += '<div class="bp-nt br">' + esc(D.zi.b) + '</div>';
    h += '<div class="bp-ac">' + (D.m ? (y.m === null ? '<button type="button" class="bp-cta" data-a="ci" ' + (S.ci ? 'disabled' : '') + '>Choose who goes</button>' : saite('my-team', 'tadd=' + y.i + '&amp;tdrop=' + (y.m || 0) + '&amp;tned=' + (nd ? 1 : 0), 'Try in my lineup', 'bp-cta')) : saite(D.pro ? 'my-team' : 'pricing', '', D.pro ? 'Add my team' : 'See Free vs Pro', 'bp-cta')) + saite('pickups', (x.f === 'G' ? 'g' : 'p') + '=' + y.i, 'Player card', 'bp-bt') + '</div>';
    return '<section class="bp-p' + (S.op ? ' atv' : '') + '" data-k="p"><button type="button" class="bp-h" data-a="op" aria-expanded="' + !!S.op + '">' + av(y.i) + '<span class="bp-n"><b>' + esc(x.n) + '</b><small>' + (dr ? 'for ' + esc(dr.n) : (D.m ? (y.m === 0 ? 'nobody has to go' : 'choose who goes') : meta(x))) + '</small></span><b class="' + sl(v, kad) + '">' + (v === null ? '\u2013' : skT(v, kad)) + '</b>' + ik('up') + '</button><div class="bp-d" data-sc="d">' + h + '</div></section>';
  }
  function katCipi(r) {                                  // kuras kategorijas maiņa kustina visvairāk (procentpunkti)
    var a = summas(B0, r.w).r, b = iespR(B0, r.w, r, null), L = D.kl.map(function (k, i) { return [k[1], (b[i][2] - a[i][2]) * 100, k[2]]; }).filter(function (x) { return Math.abs(x[1]) >= 1; }).sort(function (x, y) { return Math.abs(y[1]) - Math.abs(x[1]); }).slice(0, 7);
    return L.length ? '<div class="bp-kt" title="How your chance to win each category changes">' + L.map(function (x) { return '<span class="' + (x[1] > 0 ? 'zl' : 'sk') + '" title="' + esc(x[2]) + '">' + esc(x[0]) + ' ' + zm(x[1], 0) + '%</span>'; }).join('') + '</div>' : '';
  }
  function papild() {                                    // atlikušie papildinājumi
    var a = D.ad, n = atlic(0), l = a.lim, k = a.atl, i, h = ''; if (!D.m || !l) return ''; if (n === undefined) return '<div class="bp-ad">max <b>' + l + '</b> adds a week</div>';
    if (l <= 8) for (i = 0; i < l; i++) h += '<i class="' + (i < n ? 'ir' : (i < k ? 'iz' : '')) + '"></i>';
    return '<div class="bp-ad' + (n ? '' : ' nav') + '"' + (n < k ? ' title="Counting the moves you are trying"' : '') + '><b>' + n + '</b> of ' + l + ' adds left' + (a.sez ? ' this season' : '') + (h ? '<span>' + h + '</span>' : '') + '</div>';
  }
  function vadibas() {
    var K = kartot(), ak = K.filter(function (x) { return x[0] === S.so; })[0] || K[0];
    return '<div class="bp-v" data-k="v">' + seg('kad', laiki(), S.kad, 'When') + seg('kas', vietas(), S.kas, 'Position')
      + (D.L ? '' : '<div class="bp-ri"><button type="button" class="bp-ib" data-a="me" aria-label="Find a free agent" title="Find a free agent" aria-pressed="' + !!S.me + '">' + ik('me') + '</button>'
        + '<div class="bp-kw"><button type="button" class="bp-ib g" data-a="ko" aria-haspopup="true" aria-expanded="' + !!S.ko + '" title="Sort">' + ik('so') + '<span>' + esc(ak[1]) + '</span></button>' + (S.ko ? '<div class="bp-km" data-k="km" role="menu">' + K.map(function (x) { return '<button type="button" role="menuitemradio" aria-checked="' + (x[0] === S.so) + '" data-a="so:' + x[0] + '">' + esc(x[1]) + (x[0] === S.so ? ik('ok') : '') + '</button>'; }).join('') + '</div>' : '') + '</div></div>') + papild() + '</div>'
      + (S.me ? '<label class="bp-mk" data-k="mk">' + ik('me') + '<input type="search" data-q="1" placeholder="Find a free agent \u2013 name or team" autocomplete="off" autocapitalize="off" spellcheck="false" enterkeyhint="search" aria-label="Find a free agent"></label>' : '');
  }
  function josla(kl, a, b, vid, pog) { return '<div class="bp-j ' + kl + '" data-k="j"><div class="bp-jt"><b>' + a + '</b><small>' + b + '</small></div><div class="bp-jl">' + vid + '</div>' + pog + '</div>'; }
  function virsjosla() {                                 // starta vārtsargi / vairākas maiņas kopā / kāpēc šonedēļ vairs nevar
    var kad = S.kad, nd = ned(kad), X, n, s, z = D.zi, t; if (S.q) return '';
    if (S.kas === 'G' && D.st && (kad === 't' || kad === '0') && D.t && D.t.i === D.st.i) {
      t = D.t.i === 0 ? 'Tonight\u2019s starters' : (D.t.i === 1 ? 'Tomorrow\u2019s starters' : 'Starters on ' + D.t.n);
      return josla('', t, esc(D.st.t), D.st.x.map(function (i) { return '<button type="button" class="bp-dc gar ' + stK(P[i], D.st.i) + '" data-a="izv:' + i + '">' + esc(P[i].sv) + ' ' + stT(P[i], D.st.i) + '</button>'; }).join(''),
        '<button type="button" class="bp-bt m" data-a="sta" aria-expanded="' + !!S.sta + '">' + (S.sta ? 'Hide games' : 'All ' + dsk(D.st.n, 'game')) + '</button>') + (S.sta ? '<div class="bp-st" data-k="st">' + D.st.h + '</div>' : '');
    }
    if (!D.m || kad === 't' || kad === 's' || S.kas === 'G') return '';
    if (nd === 0 && z.b) return josla('br', z.x ? 'No adds left this season' : (/closed/.test(z.b) ? 'This week is closed' : 'No adds left this week'), esc(z.x ? 'You can still set your lineup and use your IR slot.' : z.b), '', D.W[1] && !z.x ? '<button type="button" class="bp-bt m" data-a="kad:1">Plan next week</button>' : '');
    if (z.x) return '';
    if (nd === 0 && izm() && atlic(0) === 0) return josla('br', 'No more adds this week', 'The moves you are trying use every add you have left.', '', D.W[1] ? '<button type="button" class="bp-bt m" data-a="kad:1">Plan next week</button>' : '');
    X = planaDati(nd); if (!X) return josla('gd', 'Best moves together', 'working it out\u2026', '', '');
    n = atlic(nd); if (X.length < 2) return nd === 0 && z.r ? josla('', 'Today is locked', esc(z.r), '', '') : '';
    s = X.reduce(function (a, x) { return a + x.v; }, 0);
    return josla('pl', 'Best ' + X.length + ' moves together <em>' + zm(s, 1) + (kat(nd) ? '%' : '') + '</em>', (kat(nd) ? 'win chance ' : (D.kl.length ? 'value ' : 'points ')) + D.W[nd].n.toLowerCase() + (n && n <= X.length && !nd ? ' \u00b7 uses your ' + dsk(n, 'add') : ''),
      X.map(function (x) { return '<button type="button" class="bp-mv" data-a="mv:' + x.a + ':' + x.m + '">' + av(x.a) + '<span><b>' + esc(P[x.a].sv) + '</b><small>' + (x.m ? 'for ' + esc(P[x.m].sv) : (x.ir ? esc(x.ir) + ' to IR' : 'open spot')) + '</small></span></button>'; }).join(''),
      saite('my-team', 'tadd=' + X.map(function (x) { return x.a; }).join(',') + '&amp;tdrop=' + X.map(function (x) { return x.m; }).join(',') + '&amp;tned=' + (nd ? 1 : 0), 'Try all', 'bp-bt m'));
  }
  function paskaidro() {
    var z = '<span class="bp-dc ', G = S.kas === 'G';
    if (S.kad === 's') return '';
    if (G) return z + 'zv">\u2713</span> confirmed starter \u00b7 ' + z + 'dv">85%</span> chance he starts.';
    if (!D.m) return z + 'zv">NYI</span> opponent that allows many goals.';
    return z + 'zv">NYI</span> fills an open spot \u00b7 ' + z + 'cv">NYI</span> plays instead of someone weaker \u00b7 ' + z + 'so">NYI</span> would sit on your bench.';
  }
  function html() {
    var X = rindas(), y = izveletais(X); IZ = y ? y.i : 0; return vadibas() + virsjosla() + '<div class="bp-g" data-k="g">' + saraksts(X) + panelis(X) + '</div><p class="bp-pz" data-k="pz">' + paskaidro() + '</p>' + (S.op ? '<div class="bp-f" data-k="f" data-a="op"></div>' : '');
  }
  // DOM atjauno pa daļām (kā maina.py): foto nemirgo, ritinājums un kursors paliek
  function atsl(n) { return n.nodeType === 1 ? n.getAttribute('data-k') : null; }
  function berni(a, b) {
    var x = a.firstChild, y = b.firstChild, ny, z, k;
    while (y) {
      ny = y.nextSibling; k = atsl(y);
      if (x && (x.nodeType !== y.nodeType || x.nodeName !== y.nodeName || atsl(x) !== k)) {
        for (z = k ? x.nextSibling : null; z && atsl(z) !== k; z = z.nextSibling);
        if (z) { a.insertBefore(z, x); viens(z, y); } else a.insertBefore(y, x);
      } else if (!x) a.appendChild(y);
      else { if (x.nodeType === 3) { if (x.nodeValue !== y.nodeValue) x.nodeValue = y.nodeValue; } else viens(x, y); x = x.nextSibling; }
      y = ny;
    }
    while (x) { z = x.nextSibling; a.removeChild(x); x = z; }
  }
  function viens(a, b) {
    var i, A = a.attributes, B = b.attributes;
    for (i = A.length - 1; i >= 0; i--) if (!b.hasAttribute(A[i].name)) a.removeAttribute(A[i].name);
    for (i = 0; i < B.length; i++) if (a.getAttribute(B[i].name) !== B[i].value) a.setAttribute(B[i].name, B[i].value);
    berni(a, b);
  }
  function zimet() {
    var v = d.querySelector('.bp-vieta'), r, t; if (!v || !D || v.getAttribute('data-l') !== D.l) return;
    r = v.querySelector(':scope > .bp');
    if (!r) {
      r = d.createElement('div'); r.className = 'bp'; v.appendChild(r);
      r.addEventListener('click', klik); r.addEventListener('input', ievade); r.addEventListener('keydown', taust); r.addEventListener('load', foto, true); r.addEventListener('error', foto, true);
    }
    t = d.createElement('template'); t.innerHTML = html(); berni(r, t.content); v.classList.add('gat');
    var p = r.querySelector('.bp-p'); if (p) p.style.setProperty('--ph', p.offsetHeight + 'px');
    p = r.querySelector('.bp-mk input'); if (p && p.value !== S.q && d.activeElement !== p) p.value = S.q;
    glab('nhl_pk|' + D.l, { kad: S.rok ? S.kad : '', kas: S.kas, so: S.so });
  }
  function foto(e) { var t = e.target; if (!t || t.tagName !== 'IMG' || !t.closest('.bp-av')) return; var ok = e.type === 'load' ? 1 : 0; FOTO[t.getAttribute('src')] = ok; if (ok) t.parentNode.classList.add('ok'); else t.remove(); }

  // ---------------- darbības ----------------
  function uz(sel) {                                     // ja bloka sākums ir virs ekrāna – paritina līdz tam
    var b = d.querySelector(sel), m = d.querySelector('[data-testid="stMain"]'), t = b && b.offsetHeight ? b.getBoundingClientRect().top - (parseFloat(w.getComputedStyle(d.documentElement).getPropertyValue('--tb-top')) || 70) - 10 : 0;
    if (t < 0 && m) m.scrollBy({ top: t, behavior: w.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  }
  function klik(e) {
    var b = e.target.closest && e.target.closest('[data-a]'), a, k, x, q;
    if (S.ko && !(e.target.closest && e.target.closest('.bp-kw'))) { S.ko = 0; if (!b) zimet(); }
    if (!b || b.disabled) return; a = b.getAttribute('data-a').split(':'); k = a[0]; x = a[1];
    if (k === 'kad') { S.kad = x; S.n = 0; S.rok = 1; S.met = null; S.ci = 0; S.sta = 0; if (S.izv && !S.op) S.izv = 0; }
    else if (k === 'kas') { S.kas = x; S.n = 0; S.met = null; S.ci = 0; S.izv = 0; S.sta = 0; if (x === 'G' && !/^(fy|tr)$/.test(S.so)) S.so = 'fy'; }
    else if (k === 'izv') { if (S.izv !== +x) { S.met = null; S.ci = 0; } S.izv = +x; if (tel(1240)) S.op = 1; }
    else if (k === 'met') { S.izv = (izveletais(rindas()) || {}).i || 0; S.met = +x; S.ci = 0; }
    else if (k === 'mv') { S.izv = +x; S.met = +a[2]; S.ci = 0; if (tel(1240)) S.op = 1; }
    else if (k === 'vel') S.n = (S.n || 12) + 20;
    else if (k === 'me') { S.me = S.me ? 0 : 1; S.q = ''; S.ko = 0; } else if (k === 'ko') S.ko = S.ko ? 0 : 1;
    else if (k === 'so') { S.so = x; S.ko = 0; S.n = 0; S.izv = 0; S.met = null; }
    else if (k === 'op') S.op = S.op ? 0 : 1; else if (k === 'ci') { S.ci = S.ci ? 0 : 1; if (S.izv === 0) S.izv = (izveletais(rindas()) || {}).i || 0; } else if (k === 'sta') S.sta = S.sta ? 0 : 1;
    zimet();
    if (k === 'me' && S.me) { q = d.querySelector('.bp-mk input'); if (q) { q.value = ''; q.focus(); } }
    if (/^(izv|mv|op)$/.test(k)) { q = d.querySelector('.bp-d'); if (q) q.scrollTop = 0; }
    if (/^(kad|kas|so)$/.test(k)) uz('.bp-v');
  }
  function ievade(e) { if (!e.target.getAttribute || !e.target.getAttribute('data-q')) return; S.q = e.target.value; S.izv = 0; S.met = null; S.ci = 0; zimet(); }
  function taust(e) {
    if (e.key !== 'Escape' && e.key !== 'Enter') return; var q = e.target.getAttribute && e.target.getAttribute('data-q'), r;
    if (e.key === 'Escape') { if (S.ko) S.ko = 0; else if (q) { S.q = ''; S.me = 0; } else if (S.op) S.op = 0; else return; zimet(); }
    else if (q) { r = d.querySelector('.bp-l .bp-r'); if (r && e.target.value.trim()) r.click(); }
  }
  function arpus(e) { if (S && S.ko && !(e.target.closest && e.target.closest('.bp'))) { S.ko = 0; zimet(); } }
  d.addEventListener('click', arpus);
  var iv = w.setInterval(function () {                   // lapa atvērta no jauna vai Streamlit pārbūvējis vietu → uzzīmē; cita līga → gaida tās datus
    var v = d.querySelector('.bp-vieta'); if (!v || !D) return;
    if (v.getAttribute('data-l') !== D.l) v.classList.remove('gat'); else if (!v.querySelector(':scope > .bp') || !v.classList.contains('gat')) zimet();
  }, 400);
  w.__nhlPk = { v: V, dati: dati, beigt: function () { w.clearInterval(iv); w.clearTimeout(gaidu); w.clearTimeout(rekins); d.removeEventListener('click', arpus); w.__nhlPk = null; },
    t: { rez: function (i, k) { return rez(i, k); }, maina: function (a, m, nd) { var r = maina(B0, a, m, nd); r.dp = uzv(B0, r); return r; }, mainas: function (i, nd) { return mainas(B0, i, nd); }, mer: function (r) { return mer(B0, r); }, st: function () { return { S: S, D: D, P: P, B0: B0 }; }, plans: function (nd) { return plans(nd); }, summas: function (nd) { return summas(B0, nd); }, izloze: function () { return IZL || izloze(); }, rindas: function () { return rindas(); } } };
}
"""
