# NHL stats – lapas/fantasy/maina.py: Trade analyzer /trade-analyzer (kopš v1.1.80; jaunais izskats – v1.1.167).
# Maketi: A "Divi sastāvi" + C gatavie piedāvājumi + D kategoriju tabula. Kreisajā pusē tavs sastāvs, labajā – citu komandu spēlētāji, vidū darījums.
#   fan_tr_dati() sagatavo vienu datu paku (visu komandu sastāvi ar vērtību, spēļu dienas 5 nedēļām, vārtsargu startu varbūtības, kategoriju likmes,
#   labākie brīvie aģenti), pārlūkā skripts FAN_TR_JS visu rāda un pārrēķina uzreiz – bez lapas pārlādes. Sastāvs katrai dienai tiek salikts tāpat kā
#   fan_optimizet (salīdzināts ar to). Izvēle paliek pārlūkā (sessionStorage), "Players you keep" – localStorage. ?mn=<id> (no Buy low · Sell high,
#   "Find offers") atver lapu ar šo spēlētāju jau izvēlētu.
# Spēlētāja vērtība līdz sezonas beigām (ROS):
#   FP/G – tā pati prognoze, kas My team ("Best estimate", sk. _fan_likmes): sezona ar nelielu formas piedevu, mazs paraugs pievilkts
#   pozīcijas vidējam, puse no (vārti − xG) – veiksme (v1.1.160; agrāk 50/30/20 % sezona / 30 / 14 dienas – pārbaudē kļūda bija par 13–19 % lielāka),
#   × komandas atlikušās regulārās sezonas spēles (84 vai 82 − aizvadītās). Vārtsargi: FP par startu × startu daļa × atlikušās spēles.
#   Atdod vairāk spēlētāju nekā saņem → brīvajā vietā nāk labākais brīvais aģents; saņem vairāk → jāizmet mazākās vērtības spēlētājs (ja vietu nav).
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

FAN_TR_NED = 5            # šīs nedēļas atlikušās dienas un četras nākamās nedēļas
FAN_TR_CITI = 240         # bez līgas sastāviem: cik spēlētāju (pēc vērtības) piedāvāt otrā pusē
FAN_TR_FA = 12            # cik labāko brīvo aģentu (ātrajam aprēķinam)
FAN_TR_FV = (160, 30)     # (v1.1.176) cik brīvo laukuma spēlētāju un vārtsargu var izvēlēties pats ("Who fills the free spot?")


@st.cache_data(show_spinner=False, max_entries=2)
def _fan_kom_aizvaditas(versija):
    """Komanda → aizvadītās šīs regulārās sezonas spēles."""
    raw = RAW_VISS if "RAW_VISS" in globals() else RAW
    if raw is None or raw.empty:
        return {}
    r = raw[raw["tips"] == da.TIPS_RS] if "tips" in raw.columns else raw
    n = pd.concat([r["home_team"], r["away_team"]]).value_counts()
    return {str(k): int(v) for k, v in n.items()}


def fan_sezonas_garums():
    """(v1.1.160) Regulārās sezonas spēles komandai: kopš 2026/27 – 84 (agrāk 82)."""
    return 84 if da.gaidama_sezona(KAL) >= 20262027 else 82


def _fan_vartsarga_dala(x, n_k):
    """(v1.1.160) Vārtsarga startu daļa līdz sezonas beigām – puse no pēdējām 10 spēlēm, puse no visas sezonas.
    (v1.1.161) Kamēr komandai < 20 spēles, trūkstošo daļu aizstāj pagājušās sezonas startu daļa."""
    ped, sez = float(x["dala"] or 0), min(1.0, float(x["gs"]) / max(1, n_k))
    if n_k < 20:
        d0, n10 = min(0.8, float(x.get("gs0") or 0) / 82), min(n_k, 10)
        ped, sez = (ped * n10 + d0 * (10 - n10)) / 10, min(1.0, (float(x["gs"]) + d0 * (20 - n_k)) / 20)
    return 0.5 * ped + 0.5 * sez


def fan_ros_tabula():
    """Visi spēlētāji ar vērtību līdz sezonas beigām: {pid: {"name", "team", "pos", "adj" – FP/G vai par startu, "atl" – spēles / starti, "ros", "varts"}}."""
    out = {}
    aizv, starp, n_sez = _fan_kom_aizvaditas(VERSIJA), fan_starpsezona(), fan_sezonas_garums()      # (v1.1.161) starp sezonām priekšā ir visa jaunā sezona
    df, p, kats = fan_speletaji(), fan_punkti(), fan_kategorijas()
    lk = _fan_likmes(VERSIJA, "mix")
    adj_ = fan_vert_no_likmem(lk, p, kats).to_dict() if not lk.empty else {}
    for pid, vards, kom, poz in (zip(df["player_id"], df["name"], df["team"], df["pos"]) if not df.empty else []):
        adj, atl = float(adj_.get(int(pid), 0.0)), n_sez if starp else max(0, n_sez - aizv.get(str(kom), 0))
        out[int(pid)] = {"pid": int(pid), "name": vards, "team": kom, "pos": FAN_POZ.get(poz, poz), "adj": adj, "atl": atl, "ros": adj * atl, "varts": False}
    g = _fan_vartsargi_bazi(VERSIJA)
    for x in (g.to_dict("records") if not g.empty else []):
        f_, n_k = fan_vartsarga_fp(x), aizv.get(str(x["team"]), 0)
        st_ = (n_sez if starp else max(0, n_sez - n_k)) * _fan_vartsarga_dala(x, n_k)
        out.setdefault(int(x["pid"]), {"pid": int(x["pid"]), "name": x["name"], "team": x["team"], "pos": "G", "adj": f_, "atl": st_, "ros": f_ * st_, "varts": True})
    return out


def fan_tr_cilnes(akt):
    """(v1.1.169) Trade sadaļas cilnes abās lapās (saites)."""
    return ('<div class="fn-ci" role="tablist">' + "".join(
        f'<a class="nav-a{" akt" if u == akt else ""}" role="tab" aria-selected="{"true" if u == akt else "false"}" data-nav="u:{u}" href="{_html.escape(iekseja_saite(u))}" '
        f'target="_blank" rel="noopener">{n}</a>' for u, n in (("trade-analyzer", "Trade analyzer"), ("trade-targets", "Buy low · Sell high"))) + '</div>')


def _fan_tr_nedelas():
    """[(virsraksts, [dienas ar NHL spēlēm])] šai un nākamajām nedēļām, {komanda: {dienas}}. Šovakar jau sākušās spēles neskaita – tās darījums vairs nemaina."""
    out, kom, saku = [], {}, fan_sakusas()[0]
    for i in range(FAN_TR_NED):
        n = fan_nedela(i)
        dn = [d for d in (n["atlikusas"] if i == 0 else n["dienas"]) if n["sk"].get(d, 0)]
        if i and not dn:                                                       # nedēļa bez spēlēm (pauze vai sezonas beigas)
            continue
        out.append(("This week" if n["sodien"] in n["dienas"] else f"{n['dienas'][0]:%b} {n['dienas'][0].day}", dn))
        for k, kd in n["kom"].items():
            kom.setdefault(k, set()).update(d for d in kd if d in dn and not (d == n["sodien"] and k in saku))
    return out, kom


def _fan_tr_noteikumi(d, ie, vietas):
    """(v1.1.176) Līgas noteikumi maiņai: {"lim" spēlētāju skaits bez IR, "gl" vārtsargu limits | 0, "gs" startu minimums nedēļā | 0, "h" cik stundu maiņu izskata |
    None, "v" pretbalsis, "mx" maiņu limits sezonā, "dl" termiņš ("Feb 26"), "bg" 1 – termiņš pagājis, "no" / "nt" no kuras dienas saņemtais spēlē, ja otrs
    piekrīt tagad (numurs no šodienas; "Sat 26")}."""
    m, sod = (d or {}).get("mainas") or {}, fan_sodien()
    tg = pd.Timestamp.now(tz="UTC")
    out = {"pf": fan_platformas_nos(ie.get("avots")) if d else "", "lim": sum(int(v) for k, v in vietas.items() if k != "IR"), "gl": int(((d or {}).get("poz_lim") or {}).get("G") or 0),
           "gs": int(((d or {}).get("gs_min") if d and d.get("gs_min") is not None else ie.get("gs_min")) or 0), "h": m.get("izsk_h"), "v": int(m.get("veto") or 0), "mx": int(m.get("max") or -1),
           "dl": "", "bg": 0, "no": 0, "nt": ""}
    if m.get("beigas"):
        b_ = pd.Timestamp(m["beigas"])
        lv = b_.tz_convert(da.LV_TZ)
        out["dl"], out["bg"] = f"{lv:%b} {lv.day}", 1 if tg >= b_ else 0
    if d and d.get("mainas"):
        gat = tg + pd.Timedelta(hours=float(m.get("izsk_h") or 0))              # kad līga maiņu izpilda
        dn = max(sod, gat.tz_convert(FAN_ET).date())
        try:
            sak = _fan_sodien_sakumi(VERSIJA, dn)
        except Exception:
            sak = {}
        if sak and min(sak.values()) <= gat:                                    # šīs dienas spēles jau sākušās – tikai no nākamās
            dn += datetime.timedelta(days=1)
        sp = _fan_spelu_diena_no(dn)
        out.update(no=(dn - sod).days, nt=f"{DN_EN[sp.weekday()]} {sp.day}" if sp else "")
    return out


def _fan_tr_brivie(ros, P):
    """(v1.1.176) Brīvie aģenti, kurus var izvēlēties atbrīvotajai vietai: laukuma spēlētāji (traumētie – meklētājam) un vārtsargi, vērtīgākie pirmie."""
    aizn, df, out = fan_ligas_aiznemtie(), fan_speletaji(), []
    kand = fan_brivie_kandidati(aizn, FAN_TR_FV[0])
    out += [int(x) for x in (kand["player_id"] if not kand.empty else [])]
    if not df.empty:
        t = df[~df["vesels"] & fan_pietiek(df, 10)]
        t = t[~t["player_id"].isin(aizn)] if aizn is not None else t[t["rostered"] <= 40]
        out += [int(x) for x in t.sort_values("s_fp", ascending=False)["player_id"].head(20)]
    g = _fan_vartsargi_bazi(VERSIJA)
    if not g.empty:
        g = g[~g["trauma"].isin(FAN_NEVESELS) & fan_vg_pietiek(g, 4)]
        g = g[~g["pid"].isin(aizn)] if aizn is not None else g[g["rost"].fillna(0) <= 50]
        out += sorted([int(x) for x in g["pid"] if int(x) in ros], key=lambda k: -ros[k]["ros"])[:FAN_TR_FV[1]]
    return sorted([x for x in dict.fromkeys(out) if x in ros and P.get(x, {}).get("o", 0) == 0], key=lambda k: -ros[k]["ros"])


def fan_tr_dati():
    """(v1.1.167) Datu paka pārlūka daļai (FAN_TR_JS) vai None. P – spēlētāji {id: n vārds, t komanda, p pozīcija, o fantasy komanda (0 – neviena), v vērtība līdz
    sezonas beigām, g FP/G (vārtsargam – startā), gl atlikušās spēles / starti, e derīgās vietas, s traumas birka, out / is (IR vietā) / nc (neizmetams),
    nd / ld (no / līdz kurai dienai ir komandā), k likmes pa kategorijām, st {diena: starta varbūtība}}; T – fantasy komandas; W – nedēļas; S – {komanda: [dienas]};
    V, G – vietu skaits sastāvā; F – labākie brīvie aģenti (laukuma), FV – visi, kurus var izvēlēties pats; no – līgas noteikumi (_fan_tr_noteikumi); sk – laukuma spēlētāju kategorijas; kl – līgas kategorijas. Dienas – numuri no šodienas."""
    ros = fan_ros_tabula()
    if not ros:
        return None
    ie, demo = fan_iest(), bool(st.session_state.get("_fan_demo"))
    ms, d = fan_mans_sastavs(), fan_liga()
    mans = (ie.get("liga") or {}).get("komanda") if d else 1
    if ms and not ms[0]:                                                       # līga vēl nav draftējusi vai sastāvs tukšs
        ms = None
    d = d if ms else None
    kats, lk, sod = fan_kategorijas() or [], fan_kat_likmes() if fan_kategorijas() else {}, fan_sodien()
    vietas = ms[1] if ms else dict(FAN_VIETAS_NOKL)
    ned, kom_d = _fan_tr_nedelas()
    plans = _fan_startu_plans(VERSIJA, sod, max([x for _n, dn in ned for x in dn] or [sod]))
    sk_k, P, T = [k for k in kats if k not in FAN_KAT_VARTS], {}, []

    def liek(r, ow):
        v = ros.get(r["pid"]) or {}
        x = {"n": str(r["name"]), "t": str(r["team"]), "p": "G" if r["varts"] else str(r["pos"]), "o": ow, "v": round(v.get("ros", 0.0), 1), "g": round(float(r["fp"]), 4),
             "gl": round(v.get("atl", 0)), "e": [i for i, k in enumerate(FAN_SLOTU_SECIBA) if k in r["elig"]]}
        s_ = FAN_STATUSS.get(str(r["statuss"]))
        ir_ = (r.get("slots") == "IR" and not _fan_ir_vesels(r)) or bool(r.get("ir_v"))      # (v1.1.176) vesels IR vietā aizņem vietu sastāvā
        for k, ir in (("out", r["out"]), ("is", ir_), ("nc", ir_ or r["statuss"] == "INJURY_RESERVE" or r.get("drop_ok") is False)):
            if ir:
                x[k] = 1
        if s_:
            x["s"] = s_[0]
        if r.get("no_d"):
            x["nd"] = (r["no_d"] - sod).days
        if r.get("lidz_d"):
            x["ld"] = (r["lidz_d"] - sod).days
        if r["varts"]:
            x["st"] = {(dd - sod).days: q for dd in sorted(kom_d.get(x["t"], ())) if (q := plans.get((x["t"], dd), {}).get(int(r["pid"]), 0)) > 0}
        l_ = lk.get(r["pid"])
        if kats and l_:
            x["k"] = [round(float(l_.get(k) or 0), 4) for k in (("w", "so", "sv", "sa", "ga") if r["varts"] else sk_k)]
        P[int(r["pid"])] = x

    if d:                                                                      # visa līga
        lim = sum(int(v) for k, v in vietas.items() if k != "IR")
        for t in sorted(d["komandas"], key=lambda t: (t["id"] != mans, t.get("vieta") or 99)):
            rr = fan_espn_kom_rindas(t, d.get("platforma"))
            for r in rr:
                liek(r, t["id"])
            ves = [str(r["name"]).split(" ", 1)[-1] for r in rr if _fan_ir_vesels(r)]
            akt = sum(1 for p in t["sastavs"] if p.get("slots") != "IR" and not p.get("aiziet") and not p.get("ir_rit")) + len(ves)
            T.append({"id": t["id"], "n": str((fan_knos(ie) if t["id"] == mans else "") or t["nos"]), "ab": str(t.get("abbr") or "").strip()[:4], "br": max(0, lim - akt) if lim else 0,
                      "ak": akt, "ms": t.get("mainas_sk")} | ({"iv": ves} if ves and t["id"] == mans else {}))
    elif ms:                                                                   # sastāvs ar roku: mans, šīs nedēļas pretinieks, visi pārējie
        for r in ms[0]:
            liek(r, 1)
        lim, akt = sum(int(v) for k, v in vietas.items() if k != "IR"), sum(1 for r in ms[0] if not r.get("ir_v"))
        T.append({"id": 1, "n": str(fan_knos(ie) or "Your roster"), "ab": "", "br": max(0, lim - akt), "ak": akt})
        pret = [int(x) for x in ie.get("pret") or [] if int(x) not in P]
        if pret:
            for r in fan_sastava_rindas(pret):
                liek(r, 2)
            T.append({"id": 2, "n": str(ie.get("pret_nos") or "Opponent"), "ab": "", "br": 0})
    if not d:
        for r in fan_sastava_rindas([k for k, _v in sorted(ros.items(), key=lambda kv: -kv[1]["ros"]) if k not in P][:FAN_TR_CITI]):
            liek(r, 0)
    fv = _fan_tr_brivie(ros, P)
    for r in fan_sastava_rindas([k for k in fv if k not in P]):
        liek(r, 0)
    fv = [k for k in fv if k in P]
    fa = [k for k in fv if P[k]["p"] != "G" and not P[k].get("out")][:FAN_TR_FA]
    kom = {x["t"] for x in P.values()}
    sez = int(str(SEZONA)[:4]) if SEZONA else sod.year
    out = {"l": "demo" if demo else f'{ie.get("avots")}:{(ie.get("liga") or {}).get("id")}:{mans}' if d else f"m{fan_ligas()[1]}", "m": mans if ms else None, "lg": 1 if d else 0,
           "vs": "All teams" if d else "Other players" if ms else "All players", "T": T, "P": P, "F": fa, "FV": fv, "no": _fan_tr_noteikumi(d, ie, vietas), "W": [[n, [(x - sod).days for x in dn]] for n, dn in ned],
           "S": {k: sorted((x - sod).days for x in kom_d.get(k, ())) for k in kom}, "V": [int(vietas.get(k, 0)) for k in FAN_SLOTU_SECIBA], "G": int(vietas.get("G", 0)),
           "sk": sk_k, "kl": [[k, v.replace("-", "−"), FAN_KAT_NOS[k]] for k, v in FAN_KAT.items() if k in kats], "KR": {k: list(FAN_KOM_KR[k]) for k in kom if k in FAN_KOM_KR}, "fs": f"{sez}{sez + 1}"}
    if not demo and not st.session_state.get("_fan_kr_ok"):                   # pārlūkā saglabātie iestatījumi vēl nav nolasīti – skripts mirkli pagaida, lai nerādītu lapu bez sastāva
        out["gd"] = 1
    if st.session_state.get("_fan_tr_iz"):
        out["iz"] = st.session_state["_fan_tr_iz"]
    if demo:
        out.update(demo=1, lg=1 if len(T) > 1 else 0, vs="All teams" if len(T) > 1 else out["vs"])      # Pro priekšskatījums: demo komanda pret demo pretinieku, uzreiz ar labāko darījumu
    return out


def _fan_tr_komponents(dati):
    """Datus un skriptu ieliek lietotnes lapā: skripts (vienreiz, līdz mainās tā saturs) paliek arī tad, ja Streamlit šo kadru pārbūvē."""
    import hashlib
    import streamlit.components.v1 as components
    v = hashlib.md5(FAN_TR_JS.encode()).hexdigest()[:8]
    js = json.dumps(dati, ensure_ascii=False, separators=(",", ":")).replace("<", chr(92) + "u003c")   # "<" datos → atsoļa svītra + u003c, lai JSON nesabeidz <script>; ar chr(92), jo kopējot kodu "u003c" ar atsoļa svītru mēdz pārvērsties par "<" un JSON vairs nav lasāms
    components.html(f'<script type="application/json" id="dt">{js}</script><script>(function () {{ var w = window.parent, d = w.document;\n' + FAN_TR_JS.replace("__V__", v)
                    + f"\nif (!w.__nhlMn || w.__nhlMn.v !== '{v}') {{ try {{ var s = d.createElement('script'); s.textContent = '(' + mn.toString() + ')(window, document)'; "
                    "(d.head || d.body).appendChild(s); s.remove(); } catch (e) {} if (!w.__nhlMn) mn(w, d); }\nw.__nhlMn.dati(document.getElementById('dt').textContent, " + str(fan_dati_nr("mn", js)) + "); })();</script>", height=0)


def lapa_fan_maina():
    e = _html.escape
    fan_galva("Trade analyzer", "Tap players on both sides to see who wins the trade.", ligas=False, sanu=True)
    fan_karte_no_adreses()
    if fan_sezona_beigusies():
        return
    if (mn_ := nav_mirkla("mn").get("mn", "")).isdigit():                      # paliek, līdz aiziet no lapas (pirmajā ielādē lapa izpildās divreiz)
        st.session_state["_fan_tr_iz"] = {"n": str(time.time_ns()), "i": int(mn_)}
    elif st.session_state.get("_lapa_iepr") != "trade-analyzer":
        st.session_state.pop("_fan_tr_iz", None)
    dati = fan_tr_dati()
    if not dati:
        st.info("Fantasy data is not available yet.")
        return
    st.markdown(FAN_TR_CSS + fan_tr_cilnes("trade-analyzer"), unsafe_allow_html=True)
    if not dati["m"] and not dati.get("gd"):
        st.markdown('<div class="fn-k fn-tuks" style="margin:0 0 14px">' + ("Your league has not drafted yet, so there are no rosters to load. You can still compare any two players."
                    if fan_pirms_drafta() else "Add your team on " + _fan_nav_saite("my-team", "My team", "mn-li") + " to see your roster and offers from your league.")
                    + '</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="mn-vieta" data-l="{e(dati["l"])}"><div class="mn-ield">Loading the rosters…</div></div>', unsafe_allow_html=True)
    _fan_tr_komponents(dati)
    with st.container(horizontal=True, gap="small", key="fn_popi"):
        fan_punktu_poga()


FAN_TR_CSS = """<style>
a.nav-a.mn-li, a.nav-a.mn-li:is(:hover, :visited) { color: var(--d-c) !important; font-weight: 700; text-decoration: none !important; border-bottom: 0; } a.nav-a.mn-li:hover { text-decoration: underline !important; text-underline-offset: 3px; }
.mn-ield { padding: 26px 20px; border: 1px solid var(--d-b); border-radius: 20px; background: var(--d-galva); color: var(--d-d); font: 600 14px/1.4 Inter, sans-serif; } .mn-vieta.gat > .mn-ield, .mn-vieta:not(.gat) > .mn { display: none; }
.mn { --mz: var(--d-zals); --ms: #fb8585; --mt: #fbbf24; --mo: #fdba74; --mf: rgba(148,163,184,.1); position: relative; color: var(--d-t); font: 500 14px/1.4 Inter, sans-serif; } html.gaiss .mn { --ms: var(--d-sark); --mt: var(--d-dz); --mo: var(--d-or); }
.mn, .mn *, .mn *::before, .mn *::after { box-sizing: border-box; } .mn button { font: inherit; color: inherit; margin: 0; padding: 0; border: 0; background: none; cursor: pointer; text-align: left; -webkit-tap-highlight-color: transparent; } .mn svg { display: block; flex: none; width: 14px; height: 14px; }
.mn :is(button, input, a):focus-visible { outline: 2px solid var(--d-c); outline-offset: 2px; } .mn :is(b, small, i, em) { font-style: normal; } .mn .zl { color: var(--mz); } .mn .sk { color: var(--ms); }
.mn-lb { font: 800 11px/1.2 Inter, sans-serif; letter-spacing: .12em; text-transform: uppercase; color: var(--d-d); } .at .mn-lb { color: var(--ms) !important; } .sa .mn-lb { color: var(--mz) !important; } .mn-nt { font-size: 12.5px; line-height: 1.45; color: var(--d-d); } .mn-tk { padding: 18px 16px; color: var(--d-d); font-size: 13.5px; }
/* pretinieks */
.mn-pr { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin: 0 0 16px; } .mn-pr > .mn-lb { margin-right: 6px; } .mn .mn-pl { display: inline-flex; align-items: center; gap: 9px; max-width: 290px; height: 42px; padding: 0 16px; border-radius: 99px; border: 1px solid var(--d-b); background: var(--d-seg); font-weight: 600; font-size: 13.5px; color: var(--d-m); }
.mn-pl:has(i) { padding-left: 6px !important; } .mn-pl i { flex: none; display: grid; place-items: center; min-width: 30px; height: 30px; padding: 0 5px; border-radius: 99px; background: rgba(148,163,184,.18); font: 800 10.5px/1 Inter, sans-serif; } .mn-pl span { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.mn .mn-pl[aria-pressed="true"] { border-color: color-mix(in srgb, var(--d-cf) 60%, transparent); background: var(--d-seg-akt); color: var(--d-t); } .mn-pl[aria-pressed="true"] i { background: var(--d-c); color: #04122b; } html.gaiss .mn-pl[aria-pressed="true"] i { color: #fff; }
/* izkārtojums: mans sastāvs · darījums · viņu sastāvs */
.mn-g { display: grid; grid-template-columns: minmax(0, 1fr) 408px minmax(0, 1fr); gap: 16px; align-items: start; } .mn-tb, .mn-h, .mn-f { display: none; }
.mn-l, .mn-p { min-width: 0; border: 1px solid var(--d-b); border-radius: 20px; background: var(--d-galva); box-shadow: var(--d-kart-ena); } .mn-l { overflow: hidden; } .mn-p { padding: 20px; position: sticky; top: min(calc(var(--tb-top, 0px) + 10px), calc(100vh - var(--ph, 600px) - 14px)); }
.mn-lh { display: flex; align-items: center; gap: 8px; min-height: 74px; padding: 13px 12px 12px 15px; } .mn-n { flex: 1; min-width: 0; } .mn-n b { display: block; font-size: 14px; font-weight: 700; line-height: 1.25; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; } .mn-n small { display: block; font-size: 12px; line-height: 1.3; color: var(--d-d); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; } .mn-lh .mn-n small { font-size: 11px; } .mn-lh .mn-n b { margin-top: 5px; font-size: 15px; } .mn-lh .mn-n > b { white-space: normal; overflow-wrap: anywhere; display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 2; }
.mn-seg { flex: none; display: inline-flex; padding: 3px; border-radius: 12px; border: 1px solid var(--d-b); background: var(--d-seg); } .mn .mn-seg button { min-width: 33px; height: 32px; padding: 0 9px; border-radius: 9px; font-weight: 600; font-size: 12.5px; color: var(--d-m); text-align: center; white-space: nowrap; } .mn .mn-seg button[aria-pressed="true"] { background: var(--d-seg-akt); box-shadow: inset 0 0 0 1px var(--d-seg-loks); color: var(--d-t); }
.mn .mn-ib { flex: none; display: grid; place-items: center; width: 40px; height: 40px; border-radius: 12px; border: 1px solid var(--d-b); background: var(--d-seg); color: var(--d-m); } .mn-ib svg { width: 16px; height: 16px; } .mn .mn-ib[aria-pressed="true"] { border-color: var(--d-seg-loks); background: var(--d-seg-akt); color: var(--d-c); }
.mn-mk { display: flex; align-items: center; gap: 9px; margin: 0 12px 12px; padding: 0 12px; height: 42px; border-radius: 12px; border: 1px solid var(--d-b); background: var(--d-seg); color: var(--d-d); } .mn-mk:focus-within { border-color: var(--d-c); } .mn .mn-mk input { flex: 1; min-width: 0; height: 100%; border: 0; outline: 0; background: none; color: var(--d-t); font: 600 14px/1 Inter, sans-serif; -webkit-appearance: none; appearance: none; } .mn-mk input::placeholder { color: var(--d-d); opacity: 1; }
.mn-hr { display: flex; align-items: center; justify-content: space-between; height: 32px; padding: 0 49px 0 15px; border-top: 1px solid var(--d-b2); font: 700 11px/1 Inter, sans-serif; color: var(--d-d); } .mn-vh { display: inline-flex; align-items: center; gap: 6px; color: var(--d-m); cursor: help; } .mn-vh i { display: grid; place-items: center; width: 16px; height: 16px; border-radius: 50%; border: 1px solid var(--d-seg-loks); color: var(--d-c); font: 700 10px/1 Inter, sans-serif; } .mn-vl { cursor: help; }
.mn .mn-r { display: flex; align-items: center; gap: 11px; width: 100%; min-height: 52px; padding: 7px 12px 7px 14px; border-top: 1px solid var(--d-b2); } .mn .mn-ve { width: 100%; height: 48px; border-top: 1px solid var(--d-b2); text-align: center; font-weight: 700; font-size: 13px; color: var(--d-c); } .mn-l .mn-tk { border-top: 1px solid var(--d-b2); }
.mn-av { position: relative; flex: none; display: grid; place-items: center; width: 36px; height: 36px; border-radius: 50%; overflow: hidden; background: var(--k); box-shadow: inset 0 0 0 1.5px rgba(255,255,255,.2); font: 800 12px/1 Inter, sans-serif; color: #fff; } .mn-av i { text-shadow: 0 1px 2px rgba(0,0,0,.45); } .mn-av img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; margin: 0; } .mn-av.ok i { visibility: hidden; }
.mn-vl { flex: none; min-width: 34px; text-align: right; font: 800 14.5px/1 Inter, sans-serif; } .mn-ck { flex: none; display: grid; place-items: center; width: 26px; height: 26px; border-radius: 50%; border: 1.5px solid var(--d-x); color: var(--d-m); }
.mn-st { flex: none; font: 800 10px/1 Inter, sans-serif; padding: 4px 6px; border-radius: 6px; background: rgba(251,146,60,.17); color: var(--mo); } .mn-tg { flex: none; font: 700 11px/1 Inter, sans-serif; padding: 5px 8px; border-radius: 99px; background: color-mix(in srgb, var(--d-zf) 17%, transparent); color: var(--mz); } .mn-hp { display: flex; gap: 4px; flex: none; } .mn-hp i { font: 700 10.5px/1 Inter, sans-serif; padding: 5px 6px; border-radius: 7px; background: var(--mf); color: var(--d-m); }
.at .mn-r[aria-pressed="true"] { background: color-mix(in srgb, var(--ms) 15%, transparent); } .at .mn-r[aria-pressed="true"] .mn-ck { background: var(--ms); border-color: var(--ms); color: #2a0610; } .sa .mn-r[aria-pressed="true"] { background: color-mix(in srgb, var(--d-zf) 15%, transparent); } .sa .mn-r[aria-pressed="true"] .mn-ck { background: var(--mz); border-color: var(--mz); color: #042417; } html.gaiss .mn-r[aria-pressed="true"] .mn-ck { color: #fff !important; }
/* darījums: vērtējums, līdzsvara līnija, spēlētāji */
.mn-vd b { display: block; font: 800 24px/1.14 'Plus Jakarta Sans', Inter, sans-serif; letter-spacing: -.02em; } .mn-vd span { display: block; margin-top: 6px; color: var(--d-m); font-size: 13.5px; } .mn-vd.zl b { color: var(--mz); } .mn-vd.dz b { color: var(--mt); } .mn-vd.sk b { color: var(--ms); } .mn-p .mn-vd:not(.zl, .sk, .dz) { color: var(--d-t); }
.mn-ax { padding: 38px 0; } .mn-ax.v1 { padding-bottom: 6px; } .mn-ax > div { position: relative; height: 10px; border-radius: 99px; background: linear-gradient(90deg, color-mix(in srgb, var(--ms) 55%, transparent), color-mix(in srgb, var(--ms) 14%, transparent) 43%, rgba(148,163,184,.24) 43% 57%, color-mix(in srgb, var(--d-zf) 14%, transparent) 57%, color-mix(in srgb, var(--d-zf) 55%, transparent)); } .mn-ax > div::before { content: ""; position: absolute; left: 50%; top: -5px; bottom: -5px; width: 2px; margin-left: -1px; border-radius: 2px; background: var(--d-d); }
.mn-ax b { position: absolute; transform: translateX(-50%); white-space: nowrap; font: 700 12.5px/1 Inter, sans-serif; color: var(--d-m); transition: left .35s cubic-bezier(.3,1.2,.5,1); } .mn-ax em { font-weight: 800; font-size: 15px; color: var(--d-t); } .mn-ax .es { top: -31px; } .mn-ax .vi { bottom: -31px; } .mn-ax b::after { content: ""; position: absolute; left: 50%; width: 16px; height: 16px; margin-left: -8px; border-radius: 50%; border: 3px solid var(--d-galva); } .mn-ax .es::after { top: 28px; background: var(--d-c); } .mn-ax .vi::after { bottom: 28px; background: var(--d-v); }
.mn-sd { display: flex; align-items: center; justify-content: space-between; margin: 14px 0 9px; } .mn-sd b { font: 800 15px/1 Inter, sans-serif; } .mn-ax + .mn-sd { margin-top: 6px; } .mn-chs { display: flex; flex-wrap: wrap; gap: 7px; } .mn-ch { display: inline-flex; align-items: center; min-height: 40px; padding: 4px 4px 4px 5px; border-radius: 99px; border: 1px solid color-mix(in srgb, var(--d-zf) 42%, transparent); background: color-mix(in srgb, var(--d-zf) 10%, transparent); font-weight: 700; font-size: 13px; } .mn-ch.at { border-color: color-mix(in srgb, var(--ms) 42%, transparent); background: color-mix(in srgb, var(--ms) 10%, transparent); } .mn .mn-ch.br { min-height: 40px; padding: 4px 0 4px 5px; border: 1px solid color-mix(in srgb, var(--d-zf) 42%, transparent); background: color-mix(in srgb, var(--d-zf) 10%, transparent); font-weight: 700; font-size: 13px; cursor: pointer; } .mn .mn-ch.br.at { border-color: color-mix(in srgb, var(--ms) 42%, transparent); background: color-mix(in srgb, var(--ms) 10%, transparent); } .mn-ch.br > svg { flex: none; width: 13px; height: 13px; margin: 0 11px 0 8px; color: var(--d-c); transform: rotate(180deg); } .mn-ch.br[aria-expanded="true"] > svg { transform: none; } .mn-ch.br .mn-cn b { margin-left: 8px; font-weight: 700; } .mn-av.ne { background: rgba(148,163,184,.2); color: var(--d-m); } .mn-av.ne svg { width: 13px; height: 13px; }
.mn-ch .mn-av { width: 30px; height: 30px; font-size: 10.5px; } .mn-ch a.mn-cv, .mn-ch a.mn-cv:is(:hover, :visited) { margin-left: 8px; color: inherit !important; text-decoration: none !important; border-bottom: 0; } .mn-cn { display: flex; align-items: baseline; } .mn-ch small { margin-left: 7px; font-size: 12px; font-weight: 600; color: var(--d-d); } .mn .mn-ch button { display: grid; place-items: center; width: 32px; height: 32px; border-radius: 50%; color: var(--d-d); } .mn-ch button svg { width: 13px; height: 13px; } .mn-sd + .mn-chs + .mn-nt { margin-top: 10px; }
.mn-fl { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; margin-top: 16px; } .mn-fl > div { padding: 12px 12px 11px; border-radius: 13px; border: 1px solid var(--d-b2); background: var(--d-flise); } .mn-fl small { display: block; font-size: 12px; line-height: 1.2; color: var(--d-d); white-space: nowrap; } .mn-fl b { display: block; margin-top: 7px; font: 800 20px/1 'Plus Jakarta Sans', Inter, sans-serif; }
/* (v1.1.176) brīvā aģenta / izmetamā izvēle un līgas noteikumu pārbaude */
.mn-fa { margin: 10px 0 2px; border: 1px solid var(--d-seg-loks); border-radius: 15px; overflow: hidden; background: color-mix(in srgb, var(--d-cf) 4%, var(--d-galva)); } .mn-fh { display: flex; align-items: center; gap: 7px; min-height: 48px; padding: 7px 8px 7px 13px; } .mn-fh > b { flex: 1; min-width: 0; font: 700 12.5px/1.25 Inter, sans-serif; } .mn .mn-fh .mn-seg button { min-width: 28px; height: 27px; padding: 0 7px; font-size: 12px; } .mn .mn-fh .mn-ib { width: 34px; height: 34px; border-radius: 10px; } .mn-fa .mn-mk { margin: 0 10px 9px; height: 40px; } .mn-fs { max-height: 330px; overflow-y: auto; overscroll-behavior: contain; }
.mn .mn-fr { display: grid; grid-template-columns: 30px minmax(0, 1fr) 40px 66px 15px; align-items: center; gap: 9px; width: 100%; min-height: 44px; padding: 5px 10px 5px 12px; border-top: 1px solid var(--d-b2); text-align: left; } .mn .mn-fr.h { min-height: 26px; padding-top: 0; padding-bottom: 0; } .mn-fr .mn-av { width: 29px; height: 29px; font-size: 10px; } .mn-fr .mn-n b { font-size: 13px; } .mn-fr .mn-n small { font-size: 11.5px; } .mn-fr > b { text-align: right; font: 800 13px/1 Inter, sans-serif; } .mn-fr > em { text-align: right; font: 700 13px/1 Inter, sans-serif; color: var(--d-m); } .mn-fr.h > b, .mn-fr.h > em { font: 700 11px/1 Inter, sans-serif; color: var(--d-d); cursor: help; } .mn-fr > em.zl { color: var(--mz); } .mn-fr > em.sk { color: var(--ms); } .mn-fr > svg { width: 14px; height: 14px; color: var(--mz); } .mn .mn-fr[aria-pressed="true"] { background: color-mix(in srgb, var(--d-zf) 11%, transparent); } .mn-fa .mn-tk { padding: 13px; border-top: 1px solid var(--d-b2); }
.mn-ce { margin-top: 16px; padding: 13px 14px; border: 1px solid var(--d-b2); border-radius: 15px; background: var(--d-flise); } .mn .mn-ce h4 { margin: 0 0 10px !important; padding: 0 !important; font: 800 11px/1 Inter, sans-serif !important; letter-spacing: .1em; text-transform: uppercase; color: var(--d-d); } .mn .mn-ce ul { display: grid; gap: 8px; margin: 0 !important; padding: 0 !important; list-style: none; } .mn .mn-ce li { display: flex; gap: 9px; margin: 0 !important; padding: 0 !important; font: 500 13px/1.42 Inter, sans-serif; color: var(--d-m); } .mn .mn-ce li[title], .mn .mn-ce li[data-sk] { cursor: help; } .mn-ce li b { color: var(--d-t); font-weight: 700; } .mn-ce li.sk b { color: var(--ms); }
.mn-ce i { flex: none; display: grid; place-items: center; width: 19px; height: 19px; border-radius: 50%; background: color-mix(in srgb, var(--d-cf) 16%, transparent); color: var(--d-c); } .mn-ce i svg { width: 12px; height: 12px; } .mn-ce .ok i { background: color-mix(in srgb, var(--d-zf) 20%, transparent); color: var(--mz); } .mn-ce .dz i { background: color-mix(in srgb, var(--mt) 18%, transparent); color: var(--mt); } .mn-ce .sk i { background: color-mix(in srgb, var(--ms) 20%, transparent); color: var(--ms); } .mn .mn-ce li button { font-weight: 700; color: var(--d-c); } .mn .mn-ce li button:hover { text-decoration: underline; text-underline-offset: 3px; }
/* kategorijas (punktu līgā – nedēļas): pirms → pēc */
.mn-tv { margin: 18px 0 4px; } .mn-tv b { display: block; font-size: 14px; font-weight: 700; } .mn-tv small { font-size: 12.5px; color: var(--d-d); }
.mn table.mn-t { width: calc(100% + 40px); margin: 0 -20px; table-layout: fixed; border-collapse: separate; border-spacing: 0; background: none; color: inherit; } .mn .mn-t :is(th, td) { height: 36px; padding: 0 9px 0 0; border: 0; border-top: 1px solid var(--d-b2); background: none; text-align: right; font: 500 13px/1 Inter, sans-serif; color: var(--d-d); white-space: nowrap; vertical-align: middle; } .mn .mn-t thead th { height: 30px; border-top: 0; font-size: 11.5px; font-weight: 700; }
.mn .mn-t :is(th, td):nth-child(1) { width: 66px; padding-left: 20px; text-align: left; } .mn .mn-t.ned :is(th, td):nth-child(1) { width: 94px; } .mn .mn-t tbody th { font-weight: 700; color: var(--d-t); } .mn .mn-t :is(th, td):nth-child(2) { width: 52px; } .mn .mn-t thead th:nth-child(3) { text-align: center; } .mn .mn-t :is(th, td):nth-child(4) { width: 52px; text-align: left; } .mn .mn-t :is(th, td):nth-child(5) { width: 98px; padding-right: 20px; } .mn .mn-t td.pc { font-weight: 800; color: var(--d-t); } .mn .mn-t td.zl { font-weight: 800; color: var(--mz); } .mn .mn-t td.sk { font-weight: 800; color: var(--ms); }
.mn-bj { position: relative; height: 12px; border-radius: 99px; background: rgba(148,163,184,.13); } .mn-bj::before { content: ""; position: absolute; left: 50%; top: -4px; bottom: -4px; width: 2px; margin-left: -1px; background: var(--d-x); } .mn-bj i { position: absolute; top: 0; bottom: 0; transition: width .3s; } .mn-bj i.zl { left: 50%; border-radius: 0 99px 99px 0; background: var(--d-zf); } .mn-bj i.sk { right: 50%; border-radius: 99px 0 0 99px; background: var(--ms); }
.mn-ac { display: flex; gap: 8px; margin-top: 18px; } .mn .mn-ac button { display: grid; place-items: center; height: 44px; padding: 0 15px; border-radius: 13px; font-weight: 700; font-size: 13.5px; white-space: nowrap; } .mn .mn-ac .mn-cta { flex: 1; background: var(--d-c); color: #04122b; font-weight: 800; } html.gaiss .mn .mn-ac .mn-cta { color: #fff; } .mn .mn-ac .mn-bt { border: 1px solid var(--d-b); background: var(--d-seg); }
/* gatavie piedāvājumi */
.mn-d > .mn-vd + .mn-seg { margin: 14px 0 10px; display: flex; } .mn-d > .mn-seg button { flex: 1; } .mn .mn-of { display: flex; align-items: center; gap: 11px; width: calc(100% + 40px); min-height: 62px; margin: 0 -20px; padding: 9px 20px; border-top: 1px solid var(--d-b2); } .mn-seg + .mn-nt { margin-bottom: 12px; } .mn-n1 { display: flex; align-items: baseline; gap: 5px; min-width: 0; } .mn-n1 b { margin-right: 3px; } .mn-n1 em { flex: none; font: 700 11px/1 Inter, sans-serif; color: var(--d-d); } .mn .mn-n1 em.zl { color: var(--mz); } .mn .mn-n1 em.sk { color: var(--ms); } .mn-avs { display: flex; flex: none; } .mn-avs .mn-av + .mn-av { margin-left: -9px; box-shadow: 0 0 0 2px var(--d-galva), inset 0 0 0 1.5px rgba(255,255,255,.2); } .mn-sk { flex: none; min-width: 40px; text-align: right; } .mn-sk b { display: block; font: 800 14.5px/1.2 Inter, sans-serif; } .mn-sk small { font-size: 11.5px; color: var(--d-d); } .mn-d > .mn-tk { padding: 14px 0 4px; }
.mn-kp { margin: 8px -20px -20px; border-top: 1px solid var(--d-b2); } .mn .mn-kp > button { display: flex; align-items: center; gap: 9px; width: 100%; min-height: 50px; padding: 8px 20px; font-size: 13px; font-weight: 600; color: var(--d-m); } .mn-kp > button span { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; } .mn-kp > button svg:last-child { transform: rotate(180deg); } .mn-kp > button[aria-expanded="true"] svg:last-child { transform: none; } .mn-kp > .mn-nt { padding: 0 20px; } .mn-kn { display: flex; flex-wrap: wrap; gap: 6px; padding: 10px 20px 20px; } .mn .mn-kn button { display: inline-flex; align-items: center; gap: 6px; height: 36px; padding: 0 12px; border-radius: 99px; border: 1px solid var(--d-b); background: var(--d-seg); font-size: 12.5px; font-weight: 600; color: var(--d-m); } .mn .mn-kn button[aria-pressed="true"] { border-color: color-mix(in srgb, var(--mt) 50%, transparent); background: color-mix(in srgb, var(--mt) 14%, transparent); color: var(--mt); }
.mn .mn-at { display: inline-flex; align-items: center; gap: 6px; height: 32px; margin: -6px 0 8px -4px; padding: 0 10px 0 4px; border-radius: 9px; font-size: 13px; font-weight: 700; color: var(--d-c); }
@media (hover: hover) { .mn :is(.mn-r:not([aria-pressed="true"]), .mn-fr:not(.h, [aria-pressed="true"]), .mn-of, .mn-ve, .mn-kp > button, .mn-at, .mn-ch button):hover { background: rgba(148,163,184,.13); } .mn :is(.mn-pl, .mn-ib, .mn-bt, .mn-kn button):hover { background: rgba(148,163,184,.18); } .mn .mn-seg button:hover { color: var(--d-t); } .mn-ch a.mn-cv:hover { text-decoration: underline !important; text-underline-offset: 3px; } .mn .mn-cta:hover { filter: brightness(1.08); } }
@media (max-width: 1400px) { .mn-hp i:nth-child(2) { display: none; } }
@media (max-width: 1280px) {
  .mn-tb { display: grid; grid-template-columns: 1fr 1fr; gap: 4px; margin: 0 0 12px; padding: 4px; border: 1px solid var(--d-b); border-radius: 15px; background: var(--d-seg); } .mn .mn-tb button { height: 44px; border-radius: 11px; text-align: center; font-weight: 700; color: var(--d-m); } .mn-tb b { display: inline-grid; place-items: center; min-width: 21px; height: 21px; margin-left: 5px; border-radius: 99px; background: rgba(148,163,184,.22); font-size: 12px; } .mn .mn-tb button[aria-pressed="true"] { background: var(--d-seg-akt); box-shadow: inset 0 0 0 1px var(--d-seg-loks); color: var(--d-t); }
  .mn-g { grid-template-columns: minmax(0, 1fr) minmax(0, 408px); } .mn-l { grid-area: 1 / 1; } .mn-p { grid-area: 1 / 2; } .mn-g.tg .mn-l.sa, .mn-g.tn .mn-l.at { display: none; }
}
@media (max-width: 768px) {
  .mn-pr { flex-wrap: nowrap; overflow-x: auto; margin: 0 -.8rem 12px; padding: 2px .8rem; scrollbar-width: none; } .mn-pr::-webkit-scrollbar { display: none; } .mn-pr > .mn-lb { display: none; } .mn .mn-pl { flex: none; height: 44px; }
  @media (max-width: 374px) { .mn .mn-r { gap: 8px; padding-left: 10px; padding-right: 10px; } } .mn-g { display: block; } .mn-lh { min-height: 0; } .mn-lh .mn-lb { display: none !important; } .mn-lh .mn-n b { margin: 0; } .mn .mn-seg button { min-width: 36px; height: 36px; } .mn .mn-mk input { font-size: 16px; }
  .mn-p { position: fixed; z-index: 990; top: auto; left: 10px; right: 10px; bottom: calc(82px + env(safe-area-inset-bottom, 0px)); display: flex; flex-direction: column; max-height: calc(100dvh - 156px - env(safe-area-inset-bottom, 0px)); padding: 0; overflow: hidden; background: color-mix(in srgb, var(--d-cf) 5%, var(--d-galva)); border-color: var(--d-seg-loks); box-shadow: 0 -6px 34px rgba(0,0,25,.5); } html.gaiss .mn-p { box-shadow: 0 -6px 30px rgba(11,31,74,.22); }
  .mn .mn-h { display: flex; flex-wrap: wrap; align-items: center; gap: 3px 10px; flex: none; width: 100%; min-height: 66px; padding: 11px 46px 11px 16px; position: relative; } .mn-h .mn-vd { width: 100%; margin: 0; } .mn-h .mn-vd b { font-size: 17px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; } .mn-hn { font-size: 13px; color: var(--d-d); } .mn-hn b { font-size: 14.5px; font-weight: 800; color: var(--d-t); } .mn-hn b + b, .mn-hn b:nth-of-type(2) { margin-left: 12px; } .mn-h > svg { position: absolute; right: 16px; top: 50%; width: 20px; height: 20px; margin-top: -10px; color: var(--d-m); transition: transform .2s; } .mn-p.atv .mn-h > svg { transform: rotate(180deg); }
  .mn .mn-fh .mn-seg button { min-width: 30px; height: 30px; padding: 0 7px; } .mn-fs { max-height: none; } .mn-hr { padding-right: 48px; }
  .mn-d { display: none; } .mn-p.atv .mn-d { display: block; overflow-y: auto; overscroll-behavior: contain; padding: 4px 16px 16px; border-top: 1px solid var(--d-b2); } .mn-d > .mn-vd b { display: none; } .mn-d > .mn-vd span { margin-top: 10px; } .mn-f { display: block; position: fixed; inset: 0; z-index: 989; background: rgba(2,4,30,.62); } html.gaiss .mn-f { background: rgba(11,31,74,.34); }
  .mn table.mn-t, .mn .mn-of { width: calc(100% + 32px); margin-left: -16px; margin-right: -16px; } .mn .mn-of { padding: 9px 16px; } .mn-kp { margin: 8px -16px -16px; } .mn .mn-kp > button { padding: 8px 16px; } .mn-kn { padding: 10px 16px 18px; } .mn .mn-t :is(th, td):nth-child(1) { padding-left: 16px; } .mn .mn-t :is(th, td):nth-child(5) { padding-right: 16px; width: 92px; }
  .stApp [data-testid="stMainBlockContainer"]:has(.mn-vieta) { padding-bottom: calc(6.5rem + 84px + env(safe-area-inset-bottom, 0px)) !important; }
}
@media (max-width: 400px) { .mn .mn-of { gap: 8px; } .mn-of .mn-av { width: 32px; height: 32px; } .mn-sk { min-width: 36px; } .mn-fl { gap: 6px; } .mn-fl > div { padding: 11px 9px 10px; } .mn-fl small { font-size: 11.5px; letter-spacing: -.01em; } }
@media (prefers-reduced-motion: reduce) { .mn * { transition: none !important; } }
</style>"""

FAN_TR_JS = r"""
function mn(w, d) {
  var V = '__V__';
  if (w.__nhlMn) w.__nhlMn.beigt();
  var D = null, P = {}, R = {}, T = {}, DN = {}, VT = [], VISI = [], KES = {}, KP = {}, KV = null, S = null, K = [], OF = [], FOTO = {}, kopets = 0, gaidu = 0;
  var SEC = ['C', 'LW', 'RW', 'D', 'F', 'UTIL'], VEIDI = [['yes', 'Likely yes'], ['best', 'Best for you'], ['one', '1-for-1']];
  var IK = { ok: '<path d="M2.5 7.500l3 3 6-7"/>', pl: '<path d="M7 2.500v9M2.500 7h9"/>', x: '<path d="M3.500 3.500l7 7M10.500 3.500l-7 7"/>', up: '<path d="M3 9l4-4 4 4"/>', me: '<circle cx="6" cy="6" r="3.700"/><path d="m9 9 3 3"/>',
    ex: '<path d="M7 3v4.600M7 10.600v.1"/>', cl: '<circle cx="7" cy="7" r="5"/><path d="M7 4.300V7l1.900 1.200"/>',
    sl: '<rect x="3" y="6.200" width="8" height="5.600" rx="1.300"/><path d="M4.700 6.200V4.600a2.300 2.300 0 0 1 4.600 0v1.600"/>', at: '<path d="M8.500 3l-4 4 4 4"/>' };
  function ik(k) { return '<svg viewBox="0 0 14 14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + IK[k] + '</svg>'; }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function norm(s) { return String(s || '').normalize('NFD').replace(/\p{M}/gu, '').toLowerCase(); }
  function zm(v, n) { var r = Math.abs(v).toFixed(n || 0); return (+r === 0 ? '' : (v > 0 ? '+' : '−')) + r; }                    // skaitlis ar zīmi
  function kr(v) { return v > .5 ? ' zl' : (v < -.5 ? ' sk' : ''); }                                                                 // zaļš / sarkans
  function ord(n) { return n + (n % 100 > 10 && n % 100 < 14 ? 'th' : (['th', 'st', 'nd', 'rd'][n % 10] || 'th')); }
  function dsk(n, v) { return n + ' ' + v + (n === 1 ? '' : 's'); }
  function summa(L) { return L.reduce(function (s, i) { return s + P[i].v; }, 0); }
  function vardi(L, a) { return L.map(function (i) { return P[i].sv; }).join(a || ' + '); }
  function ir(L, i) { return L.indexOf(i) >= 0; }
  function glab(k, v, sesija) { try { var g = sesija ? w.sessionStorage : w.localStorage; if (v === undefined) return JSON.parse(g.getItem(k) || 'null'); g.setItem(k, JSON.stringify(v)); } catch (e) {} return null; }

  // ---------------- dati no Python (fan_tr_dati) ----------------
  var NR = 0;                                            // jaunāko datu kārtas numurs (fan_dati_nr)
  function dati(js, nr) {
    if (nr) { if (nr < NR) return; NR = nr; }
    var N = JSON.parse(js); w.clearTimeout(gaidu);
    if (N.gd) { N.gd = 0; gaidu = w.setTimeout(function () { dati(JSON.stringify(N)); }, 1500); return; }                             // iestatījumi no pārlūka vēl tiek lasīti – tūlīt būs īstie dati
    var jauna = !S || !D || D.l !== N.l || N.demo, uzv = {};
    D = N; P = D.P; R = { 0: [] }; T = {}; DN = {}; VT = []; KES = {}; KP = {}; KV = null;
    D.T.forEach(function (t) { T[t.id] = t; R[t.id] = []; });
    Object.keys(D.S).forEach(function (t) { DN[t] = {}; D.S[t].forEach(function (x) { DN[t][x] = 1; }); });
    SEC.forEach(function (k, j) { for (var n = 0; n < D.V[j]; n++) VT.push(j); });
    Object.keys(P).forEach(function (k) {
      var x = P[k], a = x.n.split(' '); x.id = +k; x.f = x.p === 'G' ? 'G' : (x.p === 'D' ? 'D' : 'F'); x.nm = norm(x.n); x.ini = (a[0].charAt(0) + (a[1] || '').charAt(0)).toUpperCase();
      x.uz = a.slice(1).join(' ') || x.n; uzv[x.uz] = (uzv[x.uz] || 0) + (x.o || !D.lg ? 1 : 0); x.vd = a[0].charAt(0) + '. ' + x.uz; (R[x.o] = R[x.o] || []).push(x.id);
      x.v0 = x.v; if (x.v) x.v = Math.round(x.v);                                                                                      // veseli skaitļi: redzamie skaitļi sasummējas (127 + 110 = 237)
    });
    D.no = D.no || {}; D.FV = D.FV || D.F;
    if (D.lg) D.FV.forEach(function (i) { uzv['*' + P[i].uz] = (uzv['*' + P[i].uz] || uzv[P[i].uz] || 0) + 1; });      // brīvais aģents ar tādu pašu uzvārdu kā kādam komandā – ar vārda pirmo burtu
    Object.keys(P).forEach(function (k) { var u = P[k].uz; P[k].sv = (P[k].o || !D.lg ? uzv[u] : uzv['*' + u]) > 1 ? P[k].vd : u; });                                        // divi Hughes – ar vārda pirmo burtu
    Object.keys(R).forEach(function (t) { R[t].sort(function (a, b) { return P[b].v - P[a].v; }); });
    VISI = Object.keys(P).map(Number).filter(function (i) { return P[i].o && P[i].o !== D.m; }).sort(function (a, b) { return P[b].v - P[a].v; });
    var x; if (jauna) {
      x = D.demo ? null : glab('nhl_mn|' + D.l, undefined, 1); var z = x || {};
      S = { g: z.g || [], n: z.n || [], pt: z.pt || 0, au: z.au || 0, how: z.how || 'yes', fa: '', fb: '', na: 0, nb: 0, qa: '', qb: '', mb: 0, tab: 'g', op: 0, of: 0, kp: 0, br: z.br || [], ct: z.ct || [], bo: '', bf: '', bq: '', bm: 0 };
      K = (D.demo ? null : glab('nhl_mn_k|' + D.l)) || [];
    }
    S.g = S.g.filter(function (i) { return P[i] && (!D.m || P[i].o === D.m); }); S.n = S.n.filter(function (i) { return P[i] && (!D.m || P[i].o !== D.m); });   // sastāvs mainījies
    if (S.n.length && D.lg) { S.pt = P[S.n[0]].o; S.n = S.n.filter(function (i) { return P[i].o === S.pt; }); }
    if (S.pt && !T[S.pt]) S.pt = 0;
    K = K.filter(function (i) { return P[i] && P[i].o === D.m; });
    if (D.iz && w.__nhlMnIz !== D.iz.n + D.l) { w.__nhlMnIz = D.iz.n + D.l; ieprieks(D.iz.i); }
    if (D.demo && D.lg) { D.tests = 1; x = idejas('yes')[0] || idejas('best')[0] || idejas('one')[0]; if (x) { S.g = x.g.slice(); S.n = x.n.slice(); S.pt = x.pt; } }
    zimet();
  }

  function ieprieks(i) {                                 // no Buy low · Sell high: spēlētājs jau izvēlēts, vidū – piedāvājumi viņam
    var x = P[i]; if (!x) return;
    S.g = []; S.n = []; S.br = []; S.ct = []; S.bo = ''; S.pt = S.au = 0; S.of = 0; S.qa = S.qb = S.fa = S.fb = ''; S.how = 'yes'; S.op = tel() ? 1 : 0;
    if (D.m && x.o === D.m) { S.g = [i]; S.tab = 'g'; K = K.filter(function (k) { return k !== i; }); } else { S.n = [i]; S.tab = 'n'; if (D.lg) { S.pt = x.o; S.au = 1; } }
  }

  // ---------------- aprēķins: labākais sastāvs katrai dienai (tas pats, kas fan_optimizet) ----------------
  function sadale(L) {                                   // L – laukuma spēlētāji, labākie pirmie; atgriež ieliktos
    var ip = [], i, n = 0;
    function likt(i, red) {
      for (var j = 0; j < VT.length; j++) if (!red[j] && P[L[i]].e.indexOf(VT[j]) >= 0) { red[j] = 1; if (ip[j] === undefined || likt(ip[j], red)) { ip[j] = i; return true; } }
      return false;
    }
    for (i = 0; i < L.length && n < VT.length; i++) if (likt(i, {})) n++;
    return ip.filter(function (x) { return x !== undefined; }).map(function (x) { return L[x]; });
  }
  function dalit(L) { return [L.filter(function (i) { return P[i].f !== 'G' && !P[i].out; }).sort(function (a, b) { return P[b].g - P[a].g; }), L.filter(function (i) { return P[i].f === 'G' && !P[i].out; })]; }
  function nedela(L, n, tikaiV, L0) {                    // tikaiV – bez kategorijām (ātrāk); L0 – sastāvs, kas spēlē līdz dienai, kad maiņa stājas spēkā (D.no.no)
    var o = { v: 0, sk: 0, eg: 0, c: D.sk.map(function () { return 0; }), q: [0, 0, 0, 0, 0] }, A = dalit(L), A0 = L0 ? dalit(L0) : A;
    D.W[n][1].forEach(function (dn) {
      var M = L0 && dn < D.no.no ? A0 : A, lau = M[0], va = M[1];
      function sp(i) { var x = P[i]; return DN[x.t] && DN[x.t][dn] && !(x.nd > dn) && !(x.ld < dn); }
      sadale(lau.filter(sp)).forEach(function (i) { var x = P[i]; o.v += x.g; if (tikaiV) return; o.sk++; (x.k || []).forEach(function (r, j) { o.c[j] += r; }); });
      var vietas = D.G;
      va.filter(sp).map(function (i) { return [P[i], (P[i].st || {})[dn] || 0]; }).sort(function (a, b) { return b[0].g * b[1] - a[0].g * a[1]; }).forEach(function (z) {
        if (vietas < 1 || z[1] <= 0) return;
        o.v += z[1] * z[0].g; if (!tikaiV) { o.eg += z[1]; (z[0].k || []).forEach(function (r, j) { o.q[j] += z[1] * r; }); } if (z[1] >= .5) vietas--;
      });
    });
    return o;
  }
  function komanda(L, L0) {                              // punkti / vērtība pa nedēļām un tipiska nedēļa pa kategorijām (vidēji nākamajās pilnajās nedēļās)
    var a = (L0 && D.no.no ? 'n' : '') + L.slice().sort().join(); if (KES[a]) return KES[a];
    var W = D.W.map(function (x, i) { return nedela(L, i); }), pil = W.length > 1 ? W.slice(1) : W, c = {};
    function s(f) { return pil.reduce(function (z, x) { return z + f(x); }, 0); }
    D.kl.forEach(function (x) {
      var k = x[0], j = D.sk.indexOf(k), g = ['w', 'so', 'sv'].indexOf(k), e;
      if (k === 'atoi') { e = s(function (y) { return y.sk; }); c[k] = e ? s(function (y) { return y.c[j]; }) / e : 0; }
      else if (k === 'gaa') { e = s(function (y) { return y.eg; }); c[k] = e ? s(function (y) { return y.q[4]; }) / e : null; }
      else if (k === 'svp') { e = s(function (y) { return y.q[3]; }); c[k] = e ? 1 - s(function (y) { return y.q[4]; }) / e : null; }
      else c[k] = s(function (y) { return g >= 0 ? y.q[g] : y.c[j]; }) / pil.length;
    });
    return (KES[a] = { w: W.map(function (x, i) { return L0 && D.no.no > (D.W[i][1][0] || 0) ? nedela(L, i, 1, L0).v : x.v; }), c: c, gs: s(function (y) { return y.eg; }) / pil.length });
  }

  // ---------------- darījums: vērtība abām pusēm ----------------
  function brivie(n, bez) { return D.F.filter(function (i) { return !ir(bez, i); }).slice(0, n); }
  function vgSk(L) { return L.filter(function (i) { return P[i].f === 'G' && !P[i].is; }).length; }
  function izmest(tm, n, bez, inn) {                     // vājākie pēc vērtības; ja vārtsargu būtu vairāk, nekā līga atļauj, – vispirms vārtsargs
    var o = [], lv = D.no.gl ? vgSk(R[tm].filter(function (i) { return !ir(bez, i); }).concat(inn)) - D.no.gl : 0;
    if (lv > 0) o = R[tm].filter(function (i) { return P[i].f === 'G' && !ir(bez, i) && !P[i].nc; }).reverse().slice(0, Math.min(lv, n));
    for (var j = R[tm].length - 1; j >= 0 && o.length < n; j--) { var x = P[R[tm][j]]; if (!ir(bez, x.id) && x.f !== 'G' && !x.nc) o.push(x.id); } return o; }
  function puse(tm, out, inn, iz) {  // iz – {fa: [id | 0 (neviens)], cut: [id]} – paša izvēle
                           // tm – komanda (0 – sastāvs nav zināms): brīvā vieta → labākais brīvais aģents, liekais → jāizmet vājākais
    var t = T[tm], n = inn.length - out.filter(function (i) { return !t || !P[i].is; }).length, fa = [], cut = [], lk = 0;
    if (n < 0) fa = iz && iz.fa ? iz.fa : brivie(-n, inn.concat(out));
    else if (n > 0 && t) cut = iz && iz.cut ? iz.cut : izmest(tm, Math.max(0, n - (t.br || 0)), out, inn);
    else if (n > 0 && D.F.length) lk = n * P[D.F[0]].v;
    var brv = fa; fa = fa.filter(Boolean); var a = summa(out) + summa(cut) + lk, b = summa(inn) + summa(fa), dif = b - a, c = b - summa(fa) / 2;
    // pie – cik viegli piekrist: brīvais aģents, kas aizpildīs vietu, sarunā sver tikai pusi (cilvēks salīdzina pašus spēlētājus)
    return { tm: tm, fa: fa, brv: brv, cut: cut, lk: lk, a: a, b: b, dif: dif, pct: dif / Math.max(Math.abs(a), Math.abs(b), 1) * 100, pie: (c - a) / Math.max(Math.abs(a), Math.abs(c), 1) * 100,
      sar: function () { return R[tm].filter(function (i) { return !ir(out, i) && !ir(cut, i); }).concat(inn, fa); } };
  }
  function darijums(g, n, pt) { return { g: g, n: n, pt: pt, ok: g.length > 0 && n.length > 0, es: puse(D.m, g, n), vi: pt && T[pt] ? puse(pt, n, g) : null }; }
  function pretin() { return S.pt || (D.lg && S.n.length ? P[S.n[0]].o : 0); }
  function godigs(q) { return q.es.pct > -5 && (q.vi ? q.vi.pie > -5 : q.es.pct < 8); }
  function vid(L) {                                      // labākais sastāvs: vidēji nedēļā (nākamās pilnās nedēļas)
    var a = 'v' + L.slice().sort().join(), n = D.W.length, i, s = 0; if (KES[a] !== undefined) return KES[a];
    for (i = n > 1 ? 1 : 0; i < n; i++) s += nedela(L, i, 1).v;
    return (KES[a] = s / Math.max(1, n - 1));
  }
  function ietekme(q) {                                  // cik darījums dod manam nedēļas sastāvam (k: 1 stiprāks, 0 apmēram tas pats, -1 vājāks)
    if (!D.m) return null; var b = vid(R[D.m]), x = vid(q.es.sar()) - b, p = x / Math.max(b, 1) * 100; return { d: x, k: p > 1 ? 1 : (p < -1 ? -1 : 0) };
  }
  // ---- (v1.1.176) brīvais aģents un izmetamais: paša izvēlēts vai – ja nav izvēlēts – labākais manai nedēļai ----
  function brKand(L, kas, n) {                           // kurus brīvos salīdzina: vērtīgākie katrā pozīcijā (kas – tikai šī pozīcija)
    var v = vgSk(L), sk = { F: 0, D: 0, G: 0 };
    return D.FV.filter(function (i) { var x = P[i]; if (x.out || x.o || ir(L, i) || kas && x.f !== kas || x.f === 'G' && (D.no.gl && v >= D.no.gl || !kas && v > D.G) || sk[x.f] >= n) return false; sk[x.f]++; return true; });
  }
  function labakais(K, f) { var b = 0, bv = -1e9; K.forEach(function (i) { var v = f(i); if (v > bv + 1e-9) { bv = v; b = i; } }); return b; }
  var BRN = 12;                                          // cik brīvos katrā pozīcijā salīdzina (viens aprēķins – ap 0.4 ms)
  function autoBr(L) { return labakais(brKand(L, D.G && !vgSk(L) && vgSk(R[D.m]) ? 'G' : '', BRN), function (i) { return vid(L.concat(i)); }) || brivie(1, L)[0] || 0; }      // bez neviena vārtsarga – vispirms vārtsargs
  function izKand(L) { var lv = D.no.gl && vgSk(L) > D.no.gl; return R[D.m].filter(function (i) { return ir(L, i) && !P[i].nc && !P[i].is && (lv ? P[i].f === 'G' : 1); }).reverse(); }
  function bez(L, i) { return L.filter(function (x) { return x !== i; }); }
  function labots(q, br, ct) {                           // darījums ar īsto brīvo aģentu un izmetamo
    if (!q.ok || !(q.es.fa.length || q.es.cut.length)) return q;
    if (!D.m) {                                          // sastāvs nav zināms: paša izvēlēts brīvais aģents, citādi vērtīgākais
      var iz = q.g.concat(q.n), F = q.es.fa.map(function (y, j) { var z = br ? br[j] : null; if (z === undefined || z === null || z && (!P[z] || ir(iz, z))) z = brivie(1, iz)[0] || 0; if (z) iz = iz.concat(z); return z; });
      return { g: q.g, n: q.n, pt: q.pt, ok: q.ok, es: puse(D.m, q.g, q.n, { fa: F }), vi: q.vi };
    }
    var k = 'lb' + [q.g, q.n, q.pt, br || [], ct || []].join('/'), L, fa = [], cut = [], i, x; if (KES[k]) return KES[k];
    L = R[D.m].filter(function (y) { return !ir(q.g, y); }).concat(q.n);
    for (i = 0; i < q.es.cut.length; i++) {
      x = ct && ct[i]; if (!x || !ir(L, x) || !ir(R[D.m], x)) x = labakais(izKand(L).filter(function (y) { return P[y].f !== 'G' || D.no.gl && vgSk(L) > D.no.gl; }).slice(0, 5), function (y) { return vid(bez(L, y)); }) || q.es.cut[i];
      cut.push(x); L = bez(L, x);
    }
    for (i = 0; i < q.es.fa.length; i++) { x = br ? br[i] : null; if (x === undefined || x === null || x && (ir(L, x) || !P[x] || P[x].o)) x = autoBr(L); fa.push(x); if (x) L = L.concat(x); }
    return (KES[k] = { g: q.g, n: q.n, pt: q.pt, ok: q.ok, es: puse(D.m, q.g, q.n, { fa: fa, cut: cut }), vi: q.vi });
  }
  function aizlieg(q) {                                  // ko līga neļautu vai kas sagrauj sastāvu: [virsraksts, teikums] vai null
    var N = D.no, pf = N.pf || 'Your league', v = vgSk(q.es.sar()), z = q.vi ? vgSk(q.vi.sar()) : 0, c = D.kl.filter(function (k) { return ['w', 'gaa', 'svp', 'so', 'sv'].indexOf(k[0]) >= 0; }).map(function (k) { return k[1]; });
    if (N.bg) return ['The trade deadline has passed', pf + ' takes no more trades this season.'];
    if (N.gl && v > N.gl) return [pf + ' would block this trade', 'You would have ' + v + ' goalies and the limit is ' + N.gl + '.'];
    if (N.gl && z > N.gl) return [pf + ' would block this trade', 'They would have ' + z + ' goalies and the limit is ' + N.gl + '.'];
    if (D.G && !v && vgSk(R[D.m])) return ['You would have no goalie', c.length ? (N.gs ? 'Your league needs ' + dsk(N.gs, 'goalie start') + ' a week. ' : '') + 'Without them you lose ' + (c.length > 1 ? c.slice(0, -1).join(', ') + ' and ' + c[c.length - 1] : c[0]) + ' every week.' : 'Your goalie spots would stay empty every week.'];
    return null;
  }
  function verdikts(q) {
    var az = D.m ? aizlieg(q) : null; if (az) return ['sk', az[0], az[1]];
    var m = q.es.pct, t = q.vi ? q.vi.pct : null, ie = ietekme(q), k = ie ? ie.k : 0, pt = ie ? Math.abs(ie.d).toFixed(1) + ' points a week' : '', kat = D.kl.length > 0;
    var st = kat ? 'Your weekly lineup gets stronger.' : 'Your best lineup gains about ' + pt + '.', vj = kat ? 'Your weekly lineup gets weaker, check the categories.' : 'Your best lineup loses about ' + pt + ', check the positions.';
    if (m < -5) return k > 0 ? ['dz', 'Less value, better lineup', st] : ['sk', t === null ? 'You lose this trade' : 'You give too much', t === null ? 'You give up about ' + Math.round(-m) + '% in value.' : (t >= 5 ? 'They gain most of the value.' : 'Neither team gains.')];
    if (k < 0) return ['dz', (m >= 5 ? 'Good' : 'Fair') + ' value, weaker lineup', vj];
    if (t !== null && t < -5) return m < 5 ? ['', 'Fair for you, bad for them', 'They will probably say no.'] : ['dz', 'Great for you, bad for them', 'They will probably say no.'];
    if (t !== null && q.vi.pie < -5) return ['dz', (m < 5 ? 'Fair' : 'Good') + ' for you, hard to sell', 'They only break even by adding a free agent, so they may say no.'];
    if (m < 5) return k > 0 ? ['zl', 'Fair trade, better lineup', st] : (t !== null && q.vi.pie >= 5 ? ['', 'Fair for you, good for them', 'A trade they should accept.'] : ['', 'Fair trade', 'Both sides are worth about the same.']);
    if (t === null) return ['zl', 'You win this trade', 'You gain about ' + Math.round(m) + '% in value.' + (ie && !k ? ' Your weekly lineup stays about the same.' : '')];
    if (q.vi.pie >= 5) return ['zl', 'Both teams win', k > 0 ? 'A trade they should accept.' : 'They should accept, but your weekly lineup stays about the same.'];
    return ['zl', 'Good for you, fair for them', k > 0 ? 'You gain more, and they lose very little or nothing.' : 'You gain value, but your weekly lineup stays about the same.'];
  }

  // ---------------- gatavie piedāvājumi ----------------
  function kombo(L, m, tikai) {                          // visas izvēles līdz m spēlētājiem (tikai – tieši m): [[id, …], vērtību summa]
    var o = [];
    (function f(no, c, v) { for (var i = no; i < L.length; i++) { var x = c.concat(L[i]), y = v + P[L[i]].v; if (!tikai || x.length === m) o.push([x, y]); if (x.length < m) f(i + 1, x, y); } })(0, [], 0);
    return o;
  }
  function kess(k, f) {                                  // atceras rezultātu; jaunu rēķina pēc uzzīmēšanas (null – vēl top), lai pieskāriens reaģē uzreiz
    k += '|' + K.join(); if (KP[k] || D.tests) return KP[k] || (KP[k] = f());
    if (KP.top !== k) { KP.top = k; w.setTimeout(function () { if (KP.top !== k) return; KP.top = 0; if (D && P) { KP[k] = f(); zimet(); } }, 40); }
    return null;
  }
  function iesp(dod, sanem, starp) {                     // ātra pārbaude: vai tas vispār var būt pieņemams abiem (starp – par cik spēlētājiem vairāk atdodu)
    var f = D.F.length ? P[D.F[0]].v : 0; return dod >= (sanem - Math.max(0, -starp) * f / 2) * .9 - 1 && dod <= (sanem + Math.max(0, starp) * f) * 1.06 + 1;
  }
  function der(tm, m) { return R[tm].filter(function (i) { return !P[i].out && P[i].f !== 'G' && !(tm === D.m && ir(K, i)); }).slice(0, m > 2 ? 15 : 24); }
  function labi(q, how) { return q.es.pct > -5 && q.vi.pie >= (how === 'yes' ? 5 : (how === 'best' ? 0 : -5)); }
  function devums(q) {                                   // aptuvenā ietekme uz sastāvu: katra spēlētāja devums atsevišķi (precīzi rēķina tikai labākos)
    var M = R[D.m], b = vid(M);
    function klat(i) { var k = 'k' + i; return KES[k] !== undefined ? KES[k] : (KES[k] = vid(M.concat(i)) - b); } function nost(i) { var k = 'n' + i; return KES[k] !== undefined ? KES[k] : (KES[k] = b - vid(M.filter(function (x) { return x !== i; }))); }
    return q.n.concat(q.es.fa).reduce(function (s, i) { return s + klat(i); }, 0) - q.g.concat(q.es.cut).reduce(function (s, i) { return s + nost(i); }, 0);
  }
  function dazadi(X, n, mainas, maxK, reizes) {          // no sakārtota saraksta n darījumi ar dažādiem spēlētājiem (katrs ne vairāk kā „reizes” reizes)
    var o = [], sk = {}, kom = {}, r = 0;
    function lik(q) {
      var L = mainas(q); if (o.length >= n || ir(o, q) || !L.every(function (z) { return (sk[z[0]] || 0) < (z[1] || r); }) || maxK && (kom[q.pt] || 0) >= maxK) return;
      L.forEach(function (z) { sk[z[0]] = (sk[z[0]] || 0) + 1; }); kom[q.pt] = (kom[q.pt] || 0) + 1; o.push(q);
    }
    for (r = 1; r <= reizes; r++) X.forEach(lik);
    return o;
  }
  function labakie(X, mainas, maxK, viens) {             // no pieņemamajiem – 5, kas visvairāk uzlabo nedēļas sastāvu (un nevienu, kas to pasliktina)
    if (X.length > 45) { X.forEach(function (q) { q.ap = devums(q); }); X = dazadi(X.sort(function (a, b) { return b.ap - a.ap; }), 36, function (q) { return mainas(q).map(function (z) { return [z[0]]; }); }, 0, 5); }
    X.forEach(function (q) { q.ie = ietekme(q); });
    var pec = function (a, b) { return b.ie.d - a.ie.d; };
    return dazadi(X.filter(function (q) { return viens ? q.ie.k >= 0 : q.ie.d > 0; }).sort(pec), 8, mainas, maxK, 2).map(function (q) { var z = labots(q); if (z !== q) z.ie = ietekme(z); return z; })      // tie paši skaitļi, ko rādīs atvērts
      .filter(function (q) { return q.es.pct > -5 && (viens ? q.ie.k >= 0 : q.ie.d > 0) && !aizlieg(q); }).sort(pec).slice(0, 5);
  }
  function citas() { return D.T.map(function (t) { return t.id; }).filter(function (t) { return t !== D.m; }); }
  function piedavajumi(g, n, how) {                      // viena puse zināma → ko dot vai prasīt pretī
    var dot = !g.length, k = dot ? n.length : g.length, m = how === 'one' ? k : Math.min(3, k + 1), pt0 = dot ? P[n[0]].o : S.pt, vz = summa(dot ? n : g);
    return kess([g, n, how, pt0].join('/'), function () {
      var o = [];
      (pt0 ? [pt0] : citas()).forEach(function (pt) {
        kombo(der(dot ? D.m : pt, m), m, how === 'one').forEach(function (c) {
          if (dot ? !iesp(c[1], vz, c[0].length - k) : !iesp(vz, c[1], k - c[0].length)) return;
          var q = dot ? darijums(c[0], n, pt) : darijums(g, c[0], pt); if (labi(q, how)) o.push(q);
        });
      });
      var L = labakie(o, function (q) { return (dot ? q.g : q.n).map(function (i) { return [i]; }); }, pt0 ? 0 : 2, how === 'one'); L.visi = o.length; return L;
    });
  }
  function idejas(how) {                                 // nekas nav izvēlēts: labākās maiņas par labākajiem pretinieku spēlētājiem
    return kess('id/' + how + '/' + S.pt, function () {
      var m = how === 'one' ? 1 : 2, C = kombo(der(D.m, m), m), o = [];
      (S.pt ? [S.pt] : citas()).forEach(function (pt) {
        der(pt, 2).filter(function (i) { return !P[i].s; }).slice(0, S.pt ? 14 : 8).forEach(function (t) {
          C.forEach(function (c) { if (!iesp(c[1], P[t].v, c[0].length - 1)) return; var q = darijums(c[0], [t], pt); if (labi(q, how)) o.push(q); });
        });
      });
      return labakie(o, function (q) { return q.g.map(function (i) { return [i]; }).concat([[q.n[0], 1]]); }, S.pt ? 0 : 2, how === 'one');
    });
  }
  function tuvakais(n) { var L = der(D.m, 1), t = n[0]; if (!L.length || n.length !== 1) return null; L = L.slice().sort(function (a, b) { return Math.abs(P[a].v - P[t].v) - Math.abs(P[b].v - P[t].v); }); return darijums([L[0]], n, pretin()); }

  // ---------------- kategorijas (vai nedēļas punktu līgā): pirms → pēc ----------------
  var MAZ = { pm: .3, gaa: .01, svp: .0005, atoi: .06 };
  function fmt(k, v, liels) {
    if (v === null || v === undefined) return '–';
    if (k === 'svp') return v.toFixed(3).replace(/^0/, '');
    if (k === 'atoi') { var m = Math.round(v * 60); return Math.floor(m / 60) + ':' + ('0' + m % 60).slice(-2); }
    return v.toFixed(k === 'gaa' || liels < 1 ? 2 : 1).replace('-', '−');
  }
  function vieta(o, x, lauks, maz) { return 1 + Object.keys(o).filter(function (t) { return +t !== D.m && o[t] !== null && (x === null || (maz ? lauks(o[t]) < x - 1e-6 : lauks(o[t]) > x + 1e-6)); }).length; }
  function salidz(q) {                                   // [{n, pn, x, y, up, pct, p0, p1}] – rindas tabulai
    var b = {}, a = {}, visi = D.lg ? D.T.map(function (t) { return t.id; }) : [D.m];
    visi.forEach(function (t) { b[t] = a[t] = komanda(R[t]); }); if (q && q.ok) { a[D.m] = komanda(q.es.sar(), R[D.m]); if (q.vi) a[q.pt] = komanda(q.vi.sar(), R[q.pt]); }
    function rinda(n, pn, k, f, maz) {
      var x = f(b[D.m]), y = f(a[D.m]), ir_ = x !== null && y !== null, dl = ir_ ? (maz ? x - y : y - x) : 0, sl = MAZ[k] || Math.max(Math.abs(x) * .01, .005), up = ir_ ? (Math.abs(dl) < sl ? 0 : (dl > 0 ? 1 : -1)) : (y === null && x !== null ? -1 : (x === null && y !== null ? 1 : 0)), zd = x !== null && y === null;      // vairs nav startu – kategorija zaudēta
      return { k: k, n: n, pn: pn, x: x, y: y, up: up, zd: zd, pct: !ir_ ? up * 100 : k === 'pm' ? dl / 6 * 100 : dl / Math.max(Math.abs(x), 1e-6) * 100, p0: D.lg ? vieta(b, x, f, maz) : 0, p1: D.lg ? vieta(a, y, f, maz) : 0 };
    }
    if (D.kl.length) return D.kl.map(function (c) { return rinda(c[1], c[2], c[0], function (o) { return o.c[c[0]]; }, c[0] === 'gaa'); });
    return D.W.map(function (n, i) { return rinda(n[0], '', '', function (o) { return o.w[i]; }); });
  }
  function palidz(i) {                                   // kategorijas, kurās viņš ir starp 20 % labākajiem līgā; vispirms tās, kur mana komanda ir vājāka
    var x = P[i]; if (!D.lg || !D.kl.length || x.f === 'G' || !x.k) return [];
    if (!KV) {
      var visi = Object.keys(P).filter(function (j) { return P[j].o && P[j].f !== 'G' && P[j].k; }), mans = salidz(null);
      KV = D.sk.map(function (k, j) { var L = visi.map(function (z) { return P[z].k[j]; }).sort(function (a, b) { return a - b; }), m = mans.filter(function (r) { return r.k === k; })[0]; return { r: L[Math.floor(L.length * .8)], m: L[Math.floor(L.length * .5)], n: m.n, pn: m.pn, p: m.p0 }; });
    }
    return KV.map(function (z, j) { return { n: z.n, pn: z.pn, p: z.p, s: x.k[j] >= z.r && x.k[j] > 0 ? (x.k[j] - z.m) / Math.max(z.r - z.m, 1e-6) : 0 }; }).filter(function (z) { return z.s > 0; }).sort(function (a, b) { return b.p - a.p || b.s - a.s; });
  }

  // ---------------- izskats ----------------
  function tel(p) { return w.matchMedia('(max-width: ' + (p || 768) + 'px)').matches; }
  function av(i, kl) {
    var x = P[i], u = 'https://assets.nhle.com/mugs/nhl/' + D.fs + '/' + x.t + '/' + i + '.png', s = FOTO[u];
    return '<span class="mn-av' + (s === 1 ? ' ok' : '') + (kl ? ' ' + kl : '') + '" style="--k:' + ((D.KR[x.t] || ['#334155'])[0]) + '"><i>' + esc(x.ini) + '</i>' + (s === 0 ? '' : '<img src="' + u + '" alt="" decoding="async">') + '</span>';
  }
  function avi(L) { return '<span class="mn-avs">' + L.map(function (i) { return av(i); }).join('') + '</span>'; }
  function seg(a, L, v, nos) { return '<div class="mn-seg" role="group" aria-label="' + nos + '">' + L.map(function (x) { return '<button type="button" data-a="' + a + ':' + x[0] + '" aria-pressed="' + (x[0] === v) + '">' + x[1] + '</button>'; }).join('') + '</div>'; }
  function vlT(x) {                                      // no kā salikts skaitlis: 2.43 points per game × 47 games left = 114
    var v = x.f === 'G', n = x.gl; return (n ? (x.v0 || 0) / n : 0).toFixed(2) + (D.kl.length ? ' value' : ' points') + ' per ' + (v ? 'start' : 'game') + ' × ' + n + (v ? ' starts' : ' games') + ' left = ' + Math.round(x.v) + (x.out ? '\nInjured now. The number counts him as healthy.' : '');
  }
  function kolG() {                                      // kolonnas virsraksts virs saraksta
    var k = D.kl.length; return '<div class="mn-hr"><span>Player</span><span class="mn-vh" title="' + (k ? 'Category value he should bring until the end of the season: value per game × games left. In value per game, 1.0 is an average rostered player in one category' : 'Fantasy points he should bring until the end of the season: points per game × games left') + '. For goalies: per start × starts left.">' + (k ? 'Value' : 'Points') + ' left <i>?</i></span></div>';
  }
  function saraksts(s) {
    var b = s === 'n', mans = !b && D.m, q = norm(b ? S.qb : S.qa).trim(), f = b ? S.fb : S.fa, mek = !D.lg && !mans || b && (S.mb || !D.lg), visur = b && D.lg && (!S.pt || q);
    var L = mans ? R[D.m] : (visur ? VISI : R[b && S.pt ? S.pt : 0]), cits = S[b ? 'g' : 'n'], tag = darijums(S.g, S.n, pretin()), lim = (b ? S.nb : S.na) || (tel() ? 10 : 14);
    L = L.filter(function (i) { var x = P[i]; return (!f || x.f === f) && (!q || q.split(/\s+/).every(function (t) { return x.nm.indexOf(t) >= 0; })) && (mans || !ir(cits, i)); });
    var X = L.filter(function (i, k) { return k < lim || ir(S[s], i); }), nos = mans ? T[D.m].n : (b && S.pt && !visur ? T[S.pt].n : D.vs), rad = cits.length && !(tag.ok && godigs(tag));
    return '<section class="mn-l ' + (b ? 'sa' : 'at') + '" data-k="l' + s + '"><div class="mn-lh"><div class="mn-n"><small class="mn-lb">' + (b ? 'You get' : 'You give') + '</small><b>' + esc(nos) + '</b></div>'
      + (b && D.lg ? '<button type="button" class="mn-ib" data-a="mek" aria-label="Find a player in your league" aria-pressed="' + !!S.mb + '">' + ik('me') + '</button>' : '')
      + seg('f' + s, [['', 'All'], ['F', 'F'], ['D', 'D'], ['G', 'G']], f, 'Position') + '</div>'
      + (mek ? '<label class="mn-mk" data-k="mk' + s + '">' + ik('me') + '<input type="search" data-q="' + s + '" placeholder="' + (D.lg ? 'Find a player in your league' : 'Find a player') + '" autocomplete="off" autocapitalize="off" spellcheck="false" enterkeyhint="search" aria-label="Find a player"></label>' : '')
      + kolG() + X.map(function (i) {
        var x = P[i], on = ir(S[s], i), t = '', z;
        if (!on && rad && !x.out && godigs(b ? (S.n.length && (!D.lg || x.o === pretin()) ? darijums(S.g, S.n.concat(i), pretin()) : darijums(S.g, [i], D.lg ? x.o : S.pt)) : darijums(S.g.concat(i), S.n, pretin()))) t = '<span class="mn-tg" title="About the same value for both teams">fair</span>';
        else if (b && !on && !cits.length && !x.s && (z = palidz(i).slice(0, 2)).length) t = '<span class="mn-hp">' + z.map(function (y) { return '<i title="Helps you in ' + esc(y.pn.toLowerCase()) + '">' + esc(y.n) + '</i>'; }).join('') + '</span>';
        return '<button type="button" class="mn-r" data-k="r' + s + i + '" data-a="t:' + s + ':' + i + '" aria-pressed="' + on + '">' + av(i) + '<span class="mn-n"><b>' + esc(x.n) + '</b><small>' + x.p + ' · ' + x.t
          + ' · ' + (visur ? esc(T[x.o].ab || T[x.o].n) : x.gl + (x.f === 'G' ? ' starts left' : ' games left')) + '</small></span>' + (x.s ? '<span class="mn-st" title="' + ({ IR: 'On injured reserve', OUT: 'Out injured', DTD: 'Day to day: may miss the next game', SUSP: 'Suspended' }[x.s] || 'Injured') + '">' + x.s + '</span>' : '') + t + '<span class="mn-vl" title="' + vlT(x) + '">' + Math.round(x.v) + '</span><span class="mn-ck">' + ik(on ? 'ok' : 'pl') + '</span></button>';
      }).join('') + (X.length ? '' : '<div class="mn-tk">' + (q ? 'No player found.' : 'No players here.') + '</div>')
      + (L.length > X.length ? '<button type="button" class="mn-ve" data-a="vel:' + s + '">' + (L.length <= 30 ? 'Show all ' + L.length : 'Show more') + '</button>' : '') + '</section>';
  }
  function cips(i, kl) {                                 // izvēlētais spēlētājs: vārds atver kartīti, × noņem
    var x = P[i], n = '<a class="nav-a mn-cv" data-nav="u:trade-analyzer?' + (x.f === 'G' ? 'g' : 'p') + '=' + i + '" href="#" title="' + esc(x.n) + '. Tap to open his card">' + esc(x.sv) + '</a>';
    return '<span class="mn-ch ' + kl + '" data-k="c' + kl + i + '">' + av(i) + '<span class="mn-cn">' + n + '</span><button type="button" data-a="t:' + (kl === 'at' ? 'g' : 'n') + ':' + i + '" aria-label="Remove ' + esc(x.n) + '">' + ik('x') + '</button></span>';
  }
  function cipsB(i, kl, k, tx) {                         // brīvais aģents / izmetamais: uzspiež – izvēlas citu (k – "f0", "c0" …)
    return '<button type="button" class="mn-ch br ' + kl + '" data-k="b' + k + '" data-a="bo:' + k + '" aria-expanded="' + (S.bo === k) + '" title="' + (kl === 'at' ? 'You get more players than you give, so somebody has to go. Tap to choose who' : 'You give more players than you get, so a roster spot is free. Tap to choose who fills it') + '">'
      + (i ? av(i) : '<span class="mn-av ne">' + ik('pl') + '</span>') + '<span class="mn-cn"><b>' + (i ? esc(P[i].sv) : 'Nobody') + '</b><small>' + (i ? tx : 'free spot') + '</small></span>' + ik('up') + '</button>';
  }
  function puseH(kl, nos, L, sm, papild, tx, pask) {
    return '<div class="mn-sd ' + kl + '"><span class="mn-lb">' + nos + '</span><b title="' + pask + '">' + Math.round(sm) + '</b></div><div class="mn-chs">' + L.map(function (i) { return cips(i, kl); }).join('') + papild.map(function (i, k) { return cipsB(i, kl, (kl === 'at' ? 'c' : 'f') + k, tx); }).join('') + '</div>';
  }
  function izvelne(q) {                                  // atvērtā izvēle: "Who fills the free spot?" vai "Who do you drop?"
    var k = S.bo, f = k.charAt(0) === 'f', n = +k.slice(1), es = q.es, tg = f ? es.brv[n] : es.cut[n], L, b, Q = norm(S.bq).trim(), kk = Q ? Q.split(/\s+/) : [], X, M = !!D.m, sa;            // M – mans sastāvs ir zināms: skaitlis "Your week"
    if (!k || tg === undefined) return ''; b = M ? vid(R[D.m]) : 0; sa = M ? es.sar() : q.g.concat(q.n, es.fa);
    L = f ? (tg ? bez(sa, tg) : sa) : sa.concat(tg);
    if (f) X = Q ? D.FV.filter(function (i) { return !ir(L, i) && !P[i].o && kk.every(function (t) { return P[i].nm.indexOf(t) >= 0; }); }).slice(0, 8) : brKand(L, S.bf, S.bf ? 40 : BRN);
    else X = izKand(L);
    if (tg && !Q && !ir(X, tg) && (!S.bf || P[tg].f === S.bf)) X.push(tg);
    X = X.map(function (i) { return [i, M ? (f ? vid(L.concat(i)) : vid(bez(L, i))) - b : P[i].v]; }).sort(function (x, y) { return y[1] - x[1]; }); if (f && !Q) X = X.filter(function (x, i) { return i < 6 || x[0] === tg; });
    if (f && !Q && !S.bf) X.push([0, M ? vid(L) - b : 0]);
    return '<div class="mn-fa" data-k="fa"><div class="mn-fh"><b>' + (f ? 'Who fills the free spot?' : 'Who do you drop?') + '</b>' + (f ? '<div class="mn-seg" role="group" aria-label="Position">' + [['', 'All'], ['F', 'F'], ['D', 'D'], ['G', 'G']].map(function (o) { return '<button type="button" data-a="bf:' + o[0] + '" aria-pressed="' + (S.bf === o[0]) + '">' + o[1] + '</button>'; }).join('') + '</div><button type="button" class="mn-ib" data-a="bm" aria-label="Find a free agent" aria-pressed="' + !!S.bm + '">' + ik('me') + '</button>' : '') + '</div>'
      + (f && S.bm ? '<label class="mn-mk" data-k="mkb">' + ik('me') + '<input type="search" data-q="b" placeholder="Find a free agent" autocomplete="off" autocapitalize="off" spellcheck="false" enterkeyhint="search" aria-label="Find a free agent"></label>' : '')
      + (X.length ? '<div class="mn-fr h"><span></span><span></span><b title="' + (D.kl.length ? 'Category value' : 'Projected points') + ' until the end of the season">Left</b><em' + (M ? ' title="' + (D.kl.length ? 'How much your average week changes with this trade and him (category value of your best lineup)' : 'How many points your average week changes with this trade and him') + '">Your week' : '>') + '</em><span></span></div>' : '') + '<div class="mn-fs" data-sc="fs">' + X.map(function (z) {
        var i = z[0], x = P[i], on = i === tg; return '<button type="button" class="mn-fr" data-k="z' + i + '" data-a="bi:' + k + ':' + i + '" aria-pressed="' + on + '">' + (i ? av(i) : '<span></span>') + '<span class="mn-n"><b>' + (i ? esc(x.n) : 'Nobody') + '</b>' + (i ? '<small>' + x.p + ' · ' + x.t + (x.s ? ' · ' + x.s : '') + '</small>' : '') + '</span><b>' + (i ? Math.round(x.v) : '') + '</b><em class="' + (!M ? '' : z[1] > .05 ? 'zl' : z[1] < -.05 ? 'sk' : '') + '">' + (M ? zm(z[1], 1) || '0' : '') + '</em>' + (on ? ik('ok') : '<span></span>') + '</button>';
      }).join('') + '</div>' + (X.length ? '' : '<div class="mn-tk">' + (Q ? 'No free agent with that name.' : S.bf === 'G' && D.no.gl && vgSk(L) >= D.no.gl ? 'You already have ' + vgSk(L) + ' goalies, the most ' + (D.no.pf || 'your league') + ' allows.' : 'Nobody here.') + '</div>') + '</div>';
  }
  function parbaude(q) {                                 // vai līga to ļautu un kas mainās sastāvā
    var N = D.no, pf = N.pf || '', L_ = pf || 'your league', es = q.es, vi = q.vi, L = es.sar(), t = T[D.m], o = [], ng = vgSk(L), nv, n1, V, sav = q.n.filter(function (i) { return P[i].out; }), viri = q.n.length > 1, gs, d_, bi;
    function r(kl, z, tx, pask) { o.push('<li class="' + kl + '"' + (pask ? ' title="' + pask + '"' : '') + '><i>' + ik(z) + '</i><span>' + tx + '</span></li>'); }
    n1 = (t.ak || 0) - q.g.filter(function (i) { return !P[i].is; }).length + q.n.length - es.cut.length + es.fa.length;
    if (N.bg) r('sk', 'x', 'The trade deadline was <b>' + N.dl + '</b>, so ' + L_ + ' takes no more trades');
    if (N.lim) r(n1 > N.lim ? 'sk' : 'ok', n1 > N.lim ? 'x' : 'ok', '<b>' + n1 + ' / ' + N.lim + '</b> players after the trade' + (n1 < N.lim ? ', ' + (N.lim - n1) + ' spot' + (N.lim - n1 > 1 ? 's' : '') + ' free' : ''), 'Players on your roster after the trade. IR does not count');
    if (D.G) {
      if (N.gl && ng > N.gl) r('sk', 'x', '<b>' + ng + ' goalies</b>, but ' + L_ + ' allows ' + N.gl);
      else if (!ng) r('sk', 'x', '<b>0 goalies</b> for ' + dsk(D.G, 'spot') + '. ' + (pf ? pf + ' allows it, but ' : '') + (D.G > 1 ? 'the spots stay empty' : 'the spot stays empty'));
      else if (ng < D.G) r('dz', 'ex', '<b>' + dsk(ng, 'goalie') + '</b> for ' + D.G + ' spots, so ' + (D.G - ng) + ' stay' + (D.G - ng > 1 ? '' : 's') + ' empty');
      else r('ok', 'ok', '<b>' + dsk(ng, 'goalie') + '</b> for ' + dsk(D.G, 'spot') + (N.gl ? ' (limit ' + N.gl + ')' : ''));
      for (bi = es.brv.length - 1; bi >= 0 && es.brv[bi] && P[es.brv[bi]].f === 'G'; bi--);                                        // vieta, kurā brīvais aģents vēl nav vārtsargs
      if (ng < D.G && bi >= 0 && (V = brKand(L, 'G', 3)).length) r('in', 'ex', 'Take a goalie as your free agent: ' + V.map(function (i) { return '<button type="button" data-a="bi:f' + bi + ':' + i + '">' + esc(P[i].sv) + '</button>'; }).join(', '));
      gs = N.gs ? komanda(L).gs : 0; if (N.gs && ng && gs < N.gs) r('dz', 'ex', 'About <b>' + gs.toFixed(1) + '</b> goalie starts a week. Your league needs ' + N.gs);
    }
    if (vi) {
      nv = vgSk(vi.sar());
      if (N.gl && nv > N.gl) r('sk', 'x', 'They would have <b>' + nv + ' goalies</b>, but ' + L_ + ' allows ' + N.gl);
      else if (N.gl && nv === N.gl && vgSk(R[q.pt]) < nv) r('ok', 'ok', 'They would have <b>' + nv + ' goalies</b>, the most ' + L_ + ' allows');
      else if (D.G && !nv && vgSk(R[q.pt])) r('dz', 'ex', 'They would have <b>no goalie</b>, so they will probably say no');
      if (vi.cut.length) r('in', 'ex', 'They must drop ' + (vi.cut.length > 1 ? vi.cut.length + ' players' : 'somebody') + ' too. We count <b>' + esc(vardi(vi.cut, ' and ')) + '</b>, their lowest');
      if (vi.fa.length) r('in', 'ex', 'They get ' + (vi.fa.length > 1 ? vi.fa.length + ' free spots' : 'a free spot') + '. We count <b>' + esc(vardi(vi.fa, ' and ')) + '</b>, the best free agent' + (vi.fa.length > 1 ? 's' : ''));
    }
    if (t.iv && es.fa.length) r('dz', 'ex', 'Move <b>' + esc(t.iv.join(' and ')) + '</b> out of IR first. ' + (pf || 'Your league') + ' lets you add nobody until then');
    if (sav.length) r('in', 'ex', '<b>' + esc(vardi(sav, ' and ')) + '</b> ' + (sav.length > 1 ? 'are' : 'is') + ' injured. The value counts ' + (sav.length > 1 ? 'them' : 'him') + ' as healthy');
    if (N.mx > 0) r(t.ms !== null && t.ms >= N.mx ? 'sk' : 'in', t.ms !== null && t.ms >= N.mx ? 'x' : 'ex', 'Your league allows <b>' + dsk(N.mx, 'trade') + '</b> a season' + (t.ms ? ', you made ' + t.ms : ''));
    if (pf && !N.bg && N.nt) {
      d_ = N.h ? (N.h % 24 ? N.h + '-hour' : N.h / 24 + '-day') + ' review: if they say yes today, ' : 'If they say yes now, ';
      r('in', 'cl', d_ + (viri ? 'they play' : 'he plays') + ' for you from <b>' + N.nt + '</b>.' + (N.dl ? ' Trade deadline ' + N.dl : ''), N.h ? 'After both sides agree, the league reviews the trade.' + (N.v ? ' ' + dsk(N.v, 'vote') + ' against it cancel' + (N.v === 1 ? 's' : '') + ' the trade.' : '') : '');
    }
    return o.length ? '<div class="mn-ce"><h4>' + (pf ? esc(pf) : 'Roster') + ' check</h4><ul>' + o.join('') + '</ul></div>' : '';
  }
  function tabula(q) {
    var X = salidz(q), kat = D.kl.length > 0, up = X.filter(function (x) { return x.up > 0; }).length, dn = X.filter(function (x) { return x.up < 0; }).length, n = D.T.length;
    var virs = kat ? (up || dn ? 'Better in ' + up + ', worse in ' + dn + (X.length - up - dn ? ', the same in ' + (X.length - up - dn) : '') : 'No category changes much') : 'Your lineup, week by week';
    return '<div class="mn-tv"><b>' + virs + '</b><small>' + (kat ? 'your typical week by category' : 'projected points from your best lineup every day' + (D.no.no > 0 && D.no.nt ? ', with the trade from ' + D.no.nt : '')) + '</small></div><table class="mn-t' + (kat ? '' : ' ned') + '"><thead><tr><th scope="col"></th><th scope="col" title="With your roster now">Before</th><th scope="col" title="Green: better, red: worse">Change</th><th scope="col" title="With your roster after the trade">After</th>'
      + (D.lg ? '<th scope="col" title="Your place among the ' + n + ' teams in your league">Place of ' + n + '</th>' : '') + '</tr></thead><tbody>' + X.map(function (x) {
        var pl = Math.max(4, Math.min(50, Math.abs(x.pct) * 3.6)), l = Math.max(Math.abs(x.x || 0), Math.abs(x.y || 0));
        return '<tr' + (x.pn ? ' title="' + esc(x.pn) + '"' : '') + '><th scope="row">' + esc(x.n) + '</th><td>' + fmt(x.k, x.x, l) + '</td><td><div class="mn-bj"><i class="' + (x.up > 0 ? 'zl' : 'sk') + '" style="width:' + (x.up ? pl : 0) + '%"></i></div></td><td class="pc' + (x.up > 0 ? ' zl' : (x.up < 0 ? ' sk' : '')) + '">' + (x.zd ? 'lost' : fmt(x.k, x.y, l)) + '</td>'
          + (D.lg ? '<td class="vt' + (x.p1 < x.p0 ? ' zl' : (x.p1 > x.p0 ? ' sk' : '')) + '">' + (x.p0 === x.p1 ? ord(x.p1) : ord(x.p0) + ' → ' + ord(x.p1)) + '</td>' : '') + '</tr>';
      }).join('') + '</tbody></table>';
  }
  function rezultats(q) {
    var es = q.es, vi = q.vi, v = verdikts(q), poz = function (p) { return (50 + Math.max(-30, Math.min(30, p)) * 1.4).toFixed(1) + '%'; }, pz = [], ie = ietekme(q), h, W, W1, sav = q.n.filter(function (i) { return P[i].out; }), kv = D.kl.length ? 'Value' : 'Points';
    h = '<div class="mn-vd ' + v[0] + '"><b>' + v[1] + '</b><span>' + v[2] + '</span></div><div class="mn-ax' + (vi ? '' : ' v1') + '" title="' + kv + ' left you get minus what you give' + (vi ? ', and the same for them' : '') + '. In the middle the trade is even, to the right a side gains."><div><b class="es" style="left:' + poz(es.pct) + '">You <em>' + zm(es.dif) + '</em></b>' + (vi ? '<b class="vi" style="left:' + poz(vi.pct) + '">Them <em>' + zm(vi.dif) + '</em></b>' : '') + '</div></div>'
      + puseH('at', 'You give', q.g, es.a, es.cut, 'dropped', kv + ' left of everybody you give' + (es.cut.length ? ' and drop' : '')) + (S.bo.charAt(0) === 'c' ? izvelne(q) : '')
      + puseH('sa', 'You get', q.n, es.b, es.brv, 'free agent', kv + ' left of everybody you get' + (es.brv.length ? ', with the free agent' : '')) + (S.bo.charAt(0) === 'f' ? izvelne(q) : '');
    if (es.lk) pz.push('You need a roster spot, so a free-agent-level player is counted as dropped.');
    if (!D.m && sav.length) pz.push(vardi(sav, ' and ') + (sav.length > 1 ? ' are' : ' is') + ' out injured; the value counts ' + (sav.length > 1 ? 'them' : 'him') + ' as healthy.');
    if (pz.length) h += '<div class="mn-nt">' + esc(pz.join(' ')) + '</div>';
    if (D.m) {
      h += parbaude(q);
      if (D.kl.length) {
        W = komanda(R[D.m]).w; W1 = komanda(es.sar(), R[D.m]).w;
        h += '<div class="mn-fl">' + [[D.W[0][0], W1[0] - W[0]], D.W[1] ? [D.W[0][0] === 'This week' ? 'Next week' : D.W[1][0], W1[1] - W[1]] : null].filter(Boolean).map(function (x) { return '<div title="Change in the category value of your best lineup' + (D.no.no > 0 && D.no.nt ? ', with the trade from ' + D.no.nt : '') + '"><small>' + x[0] + '</small><b class="' + kr(x[1] * 5) + '">' + zm(x[1], 1) + '</b></div>'; }).join('')
          + '<div title="The same for an average full week"><small>Average week</small><b class="' + kr(ie.d * 5) + '">' + zm(ie.d, 1) + '</b></div></div>';
      }
      h += tabula(q);
    }
    return h + '<div class="mn-ac"><button type="button" class="mn-cta" data-a="kop">' + (kopets ? 'Copied' : 'Copy offer') + '</button>' + (D.lg ? '<button type="button" class="mn-bt" data-a="of:1">Other offers</button>' : '') + '<button type="button" class="mn-bt" data-a="tir">Clear</button></div>';
  }
  function iss(q, gari) {                                // ietekme uz nedēļas sastāvu īsi: kategorijas ▲ ▼ vai punkti nedēļā
    if (!D.kl.length) return gari ? zm(q.ie.d, 1) + ' points a week' : '<em class="zl">' + zm(q.ie.d, 1) + '/wk</em>';
    var X = salidz(q), a = X.filter(function (x) { return x.up > 0; }).length, b = X.filter(function (x) { return x.up < 0; }).length;
    return gari ? 'better in ' + a + ', worse in ' + b : '<em class="zl">▲' + a + '</em><em' + (b ? ' class="sk"' : '') + '>▼' + b + '</em>';
  }
  function piedavH() {                                   // → [virsraksts, apraksts, saturs]
    var n = S.n, g = n.length ? [] : S.g, how = S.how, viens = (n.length || g.length || 1) < 2, h, X, virs, t;
    if (D.no.bg) { OF = []; return ['The trade deadline has passed', (D.no.pf || 'Your league') + ' took trades until ' + D.no.dl + '. You can still compare players here.', '<div class="mn-nt">' + (D.no.pf || 'Your league') + ' took trades until ' + D.no.dl + '. You can still compare players here.</div>']; }
    if (!D.lg) { OF = []; return [S.g.length ? 'Now pick who you get' : (S.n.length ? 'Now pick who you give' : 'Pick players on both sides'), S.g.length || S.n.length ? 'Players marked “fair” match that value.' : 'Tap who you give, then who you get.', '']; }
    function nem(h) { return n.length ? piedavajumi([], n, h) : (g.length ? piedavajumi(g, [], h) : idejas(h)); }
    X = nem(how); var tuvs = 0, gaida; if (X && !X.length && how !== 'one') { t = nem(how === 'yes' ? 'best' : 'one'); if (!t || t.length) { X = t; tuvs = 1; } else if (how === 'yes') { t = nem('one'); if (!t || t.length) { X = t; tuvs = 1; } } }      // tādu nav – rāda tuvākos
    gaida = !X; X = OF = X || [];
    virs = n.length ? (S.of && S.g.length ? 'Other offers for ' : 'Offers for ') + (n.length > 1 ? vardi(n) : P[n[0]].n) : (g.length ? 'What you can get for ' + (g.length > 1 ? vardi(g) : P[g[0]].n) : 'Ready-made trades');
    h = seg('how', viens ? VEIDI : [VEIDI[0], VEIDI[1], ['one', 'Even number']], how, 'Kind of offer') + '<div class="mn-nt">' + (tuvs && !gaida ? 'No offer like that improves your lineup. These are the closest fair ones.' : { yes: 'They gain at least 5%, so they should say yes.', best: 'They lose nothing, you gain the most.', one: viens ? 'One player for one player, fair for both.' : 'The same number of players on both sides.' }[how]) + '</div>'
      + X.map(function (q, i) {
        var a = n.length ? q.g : q.n, b1 = n.length || a.length > 1 ? vardi(a) : P[a[0]].n, b2 = n.length ? iss(q, 1) : (g.length ? T[q.pt].n : 'for ' + vardi(q.g));
        return '<button type="button" class="mn-of" title="' + (D.kl.length ? 'Value' : 'Points') + ' left each side gains or loses' + (q.es.fa.length ? ', with ' + esc(vardi(q.es.fa, ' and ')) + ' as your free agent' : '') + '" data-k="o' + q.g.join('_') + '-' + q.n.join('_') + '" data-a="iz:' + i + '">' + avi(a) + '<span class="mn-n"><span class="mn-n1"><b>' + esc(b1) + '</b>' + (n.length ? '' : iss(q)) + '</span><small>' + esc(b2) + '</small></span><span class="mn-sk"><b class="' + kr(q.es.dif) + '">' + zm(q.es.dif) + '</b><small>you</small></span><span class="mn-sk"><b class="' + kr(q.vi.dif) + '">' + zm(q.vi.dif) + '</b><small>them</small></span></button>';
      }).join('');
    if (gaida) h += '<div class="mn-tk">Looking for good trades…</div>';
    else if (!X.length) {
      t = how === 'one' && n.length === 1 && !X.visi ? tuvakais(n) : null;
      h += '<div class="mn-tk">' + (t ? 'Your closest match is ' + esc(P[t.g[0]].n) + ': ' + (t.es.dif < 0 ? 'you' : 'they') + ' would lose ' + Math.abs(Math.round(Math.min(t.es.pct, t.vi.pct))) + '%. Try “Likely yes” for 2-for-1 offers.' : (X.visi ? 'Fair trades of this kind would make your lineup weaker.' : 'No offer like this.') + ' Try another kind of offer' + (K.length ? ' or unlock a player you keep.' : '.')) + '</div>';
    }
    if (D.m && !(g.length && !n.length)) h += '<div class="mn-kp"><button type="button" data-a="kp" aria-expanded="' + !!S.kp + '">' + ik('sl') + '<span>Players you keep' + (K.length ? ': <b>' + esc(vardi(K, ', ')) + '</b>' : '') + '</span>' + ik('up') + '</button>'
      + (S.kp ? '<div class="mn-nt">Tap a name and he is never offered.</div><div class="mn-kn">' + R[D.m].filter(function (i) { return P[i].f !== 'G'; }).slice(0, 14).map(function (i) { return '<button type="button" data-a="sl:' + i + '" aria-pressed="' + ir(K, i) + '">' + (ir(K, i) ? ik('sl') : '') + esc(P[i].sv) + '</button>'; }).join('') + '</div>' : '') + '</div>';
    return [virs, gaida ? 'Looking for good trades…' : !X.length ? 'No offers of this kind' : (S.op ? 'Tap one to open it' : 'Tap to see ' + dsk(X.length, n.length || g.length ? 'offer' : 'idea')), h];
  }
  function panelis() {
    var q = labots(darijums(S.g, S.n, pretin()), S.br, S.ct), rez = q.ok && !S.of, v, sat, ap;
    if (rez) { v = verdikts(q); ap = '<b class="' + kr(q.es.dif) + '">' + zm(q.es.dif) + '</b> you' + (q.vi ? '<b class="' + kr(q.vi.dif) + '">' + zm(q.vi.dif) + '</b> them' : ''); sat = rezultats(q); }
    else { var x = piedavH(); v = ['', x[0]]; ap = esc(x[1]); sat = (S.of && q.ok ? '<button type="button" class="mn-at" data-a="of:0">' + ik('at') + 'Back to your trade</button>' : '') + '<div class="mn-vd"><b>' + esc(x[0]) + '</b>' + (D.lg ? '' : '<span>' + esc(x[1]) + '</span>') + '</div>' + x[2]; }
    return '<section class="mn-p' + (S.op ? ' atv' : '') + '" data-k="p"><button type="button" class="mn-h" data-a="op" aria-expanded="' + !!S.op + '"><span class="mn-vd ' + v[0] + '"><b>' + esc(v[1]) + '</b></span><span class="mn-hn">' + ap + '</span>' + ik('up') + '</button><div class="mn-d" data-sc="d">' + sat + '</div></section>';
  }
  function html() {
    var par = D.T.filter(function (t) { return t.id !== D.m; }), pil = D.lg || par.length;
    return (pil ? '<div class="mn-pr" data-k="pr" data-sc="pr"><span class="mn-lb">Trade with</span>' + [{ id: 0, n: D.vs, ab: '' }].concat(par).map(function (t) {
      return '<button type="button" class="mn-pl" data-a="pt:' + t.id + '" aria-pressed="' + (S.pt === t.id) + '">' + (t.ab ? '<i>' + esc(t.ab) + '</i>' : '') + '<span>' + esc(t.n) + '</span></button>'; }).join('') + '</div>' : '')
      + '<div class="mn-tb" data-k="tb" role="group" aria-label="Side of the trade">' + [['g', 'You give', S.g], ['n', 'You get', S.n]].map(function (x) { return '<button type="button" data-a="tab:' + x[0] + '" aria-pressed="' + (S.tab === x[0]) + '">' + x[1] + ' <b>' + x[2].length + '</b></button>'; }).join('') + '</div>'
      + '<div class="mn-g t' + S.tab + '" data-k="g">' + saraksts('g') + panelis() + saraksts('n') + '</div>' + (S.op ? '<div class="mn-f" data-k="f" data-a="op"></div>' : '');
  }
  // DOM atjauno pa daļām (nevis no jauna): foto nemirgo, ritinājums un kursors paliek, līnijas punkti slīd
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
    var v = d.querySelector('.mn-vieta'), r, t; if (!v || !D || v.getAttribute('data-l') !== D.l) return;
    r = v.querySelector(':scope > .mn');
    if (!r) {
      r = d.createElement('div'); r.className = 'mn'; v.appendChild(r);
      r.addEventListener('click', klik); r.addEventListener('input', ievade); r.addEventListener('keydown', taust); r.addEventListener('load', foto, true); r.addEventListener('error', foto, true);
    }
    t = d.createElement('template'); t.innerHTML = html(); berni(r, t.content); v.classList.add('gat');
    var p = r.querySelector('.mn-p'); if (p) p.style.setProperty('--ph', p.offsetHeight + 'px');
    if (S.pt !== S.pz) { S.pz = S.pt; p = r.querySelector('.mn-pl[aria-pressed="true"]'); if (p) p.parentNode.scrollLeft = p.offsetLeft - (p.parentNode.clientWidth - p.offsetWidth) / 2; }      // telefonā izvēlētā komanda paliek redzama
    if (!D.demo) { glab('nhl_mn|' + D.l, { g: S.g, n: S.n, pt: S.pt, au: S.au, how: S.how, br: S.br, ct: S.ct }, 1); glab('nhl_mn_k|' + D.l, K); }
  }
  function foto(e) { var t = e.target; if (!t || t.tagName !== 'IMG') return; var ok = e.type === 'load' ? 1 : 0; FOTO[t.getAttribute('src')] = ok; if (ok) t.parentNode.classList.add('ok'); else t.remove(); }

  // ---------------- darbības ----------------
  function izvele(s, i) {
    var L = S[s], k = L.indexOf(i), o = P[i].o; S.of = 0;
    S.bo = ''; S.ct = [];
    if (k >= 0) { L.splice(k, 1); if (!S.n.length && S.au) { S.pt = S.au = 0; S.nb = 0; } if (!S.g.length || !S.n.length) S.br = []; return; }      // (v1.1.176) neviens vairs nav izvēlēts → atkal visas komandas (ja komandu nav izvēlējies pats)
    if (s === 'n' && D.lg) { if (S.pt !== o) { S.n = L = []; if (!S.pt) S.au = 1; } S.pt = o; S.nb = 0; }
    if (L.length < 5) L.push(i);
    if (s === 'n' && S.qb) { S.qb = ''; S.mb = 0; } if (s === 'g' && S.qa) S.qa = '';
    if (!D.lg) d.querySelectorAll('.mn-mk input').forEach(function (x) { x.value = ''; });
  }
  function kopet() {
    var t = 'Trade offer: my ' + S.g.map(function (i) { return P[i].n; }).join(' + ') + ' for your ' + S.n.map(function (i) { return P[i].n; }).join(' + ') + '?';
    function gat() { kopets = 1; zimet(); w.setTimeout(function () { kopets = 0; zimet(); }, 2000); }
    function rok() { var a = d.createElement('textarea'); a.value = t; a.style.cssText = 'position:fixed;top:0;opacity:0'; d.body.appendChild(a); a.select(); try { d.execCommand('copy'); gat(); } catch (e) {} a.remove(); }
    try { w.navigator.clipboard.writeText(t).then(gat, rok); } catch (e) { rok(); }
  }
  function uz(sel) {                                     // ja bloka sākums ir virs ekrāna – paritina līdz tam
    var b = d.querySelector(sel), m = d.querySelector('[data-testid="stMain"]'), t = b && b.offsetHeight ? b.getBoundingClientRect().top - (parseFloat(w.getComputedStyle(d.documentElement).getPropertyValue('--tb-top')) || 70) - 10 : 0;
    if (t < 0 && m) m.scrollBy({ top: t, behavior: w.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  }
  function klik(e) {
    var b = e.target.closest && e.target.closest('[data-a]'); if (!b) return;
    var a = b.getAttribute('data-a').split(':'), k = a[0], x = a[1], q, pt0 = S.pt;
    if (k === 't') izvele(x, +a[2]);
    else if (k === 'pt') { S.au = 0; if (S.pt !== +x) { S.pt = +x; S.n = S.n.filter(function (i) { return S.pt && P[i].o === S.pt; }); S.nb = 0; S.qb = ''; S.mb = 0; S.of = 0; if (tel(1280)) S.tab = 'n'; } }
    else if (k === 'fg') { S.fa = x; S.na = 0; } else if (k === 'fn') { S.fb = x; S.nb = 0; }
    else if (k === 'vel') { var j = x === 'n' ? 'nb' : 'na'; S[j] = (S[j] || (tel() ? 10 : 14)) + 30; }
    else if (k === 'mek') { S.mb = S.mb ? 0 : 1; S.qb = ''; }
    else if (k === 'tab') S.tab = x; else if (k === 'op') S.op = S.op ? 0 : 1; else if (k === 'how') S.how = x; else if (k === 'of') S.of = +x; else if (k === 'kp') S.kp = S.kp ? 0 : 1;
    else if (k === 'sl') { x = +x; K = ir(K, x) ? K.filter(function (i) { return i !== x; }) : K.concat(x); }
    else if (k === 'bo') { S.bo = S.bo === x ? '' : x; S.bf = S.bq = ''; S.bm = 0; }
    else if (k === 'bf') { S.bf = x; S.bq = ''; S.bm = 0; } else if (k === 'bm') { S.bm = S.bm ? 0 : 1; S.bq = ''; S.bf = ''; }
    else if (k === 'bi') { q = x.charAt(0) === 'f' ? S.br : S.ct; for (pt0 = q.length; pt0 < +x.slice(1); pt0++) q[pt0] = null; q[+x.slice(1)] = +a[2]; pt0 = S.pt; S.bo = ''; S.bq = ''; S.bm = 0; }
    else if (k === 'iz') { S.br = []; S.ct = []; S.bo = ''; q = OF[+x]; S.g = q.g.slice(); S.n = q.n.slice(); if (!S.pt) S.au = 1; S.pt = q.pt; S.of = 0; S.nb = 0; }
    else if (k === 'tir') { S.g = []; S.n = []; S.br = []; S.ct = []; S.bo = ''; S.of = 0; if (S.au) S.pt = S.au = 0; }      // komanda bija izvēlēta automātiski → atkal visas
    else if (k === 'kop') { kopet(); return; }
    zimet();
    if (k === 'bm' && S.bm) { q = d.querySelector('.mn-fa .mn-mk input'); if (q) { q.value = ''; q.focus(); } }
    if (k === 'mek' && S.mb) { q = d.querySelector('.mn-l.sa .mn-mk input'); if (q) { q.value = ''; q.focus(); } }
    if (/^(iz|of|op|tir)$/.test(k)) { q = d.querySelector('.mn-d'); if (q) q.scrollTop = 0; if (!tel()) uz('.mn-p'); }      // jauns saturs – no sākuma
    else if (S.pt !== pt0) uz('.mn-l.sa');              // no „All teams” saraksta pārgāja uz vienas komandas sastāvu
  }
  function ievade(e) { var s = e.target.getAttribute && e.target.getAttribute('data-q'); if (!s) return; if (s === 'b') { S.bq = e.target.value; zimet(); return; } S[s === 'n' ? 'qb' : 'qa'] = e.target.value; zimet(); }
  function taust(e) {
    var s = e.target.getAttribute && e.target.getAttribute('data-q'), z;
    if (s === 'b') { if (e.key === 'Escape') { S.bm = 0; S.bq = ''; zimet(); } else if (e.key === 'Enter' && e.target.value.trim()) { z = d.querySelector('.mn-fs .mn-fr'); if (z) z.click(); } return; }
    if (e.key === 'Escape' && S.bo) { S.bo = ''; zimet(); return; }
    if (e.key === 'Escape' && s) { e.target.value = ''; S[s === 'n' ? 'qb' : 'qa'] = ''; if (s === 'n' && D.lg) S.mb = 0; zimet(); }
    else if (e.key === 'Escape' && S.op) { S.op = 0; zimet(); }
    else if (e.key === 'Enter' && s) { var r = d.querySelector('.mn-l.' + (s === 'n' ? 'sa' : 'at') + ' .mn-r'); if (r && e.target.value.trim()) r.click(); }
  }
  var iv = w.setInterval(function () {                   // lapa atvērta no jauna vai Streamlit pārbūvējis vietu → uzzīmē; cita līga → gaida tās datus
    var v = d.querySelector('.mn-vieta'); if (!v || !D) return;
    if (v.getAttribute('data-l') !== D.l) v.classList.remove('gat'); else if (!v.querySelector(':scope > .mn') || !v.classList.contains('gat')) zimet();
  }, 400);
  w.__nhlMn = { v: V, dati: dati, beigt: function () { w.clearInterval(iv); w.clearTimeout(gaidu); w.__nhlMn = null; }, t: { darijums: function (g, n, pt) { return darijums(g, n, pt); }, labots: function (q, br, ct) { return labots(q, br, ct); }, vid: function (L) { return vid(L); }, vgSk: function (L) { return vgSk(L); }, verdikts: function (q) { return verdikts(q); }, komanda: function (L) { return komanda(L); }, salidz: function (q) { return salidz(q); }, st: function () { return { S: S, K: K, R: R, P: P, D: D, OF: OF }; }, idejas: function (h) { return idejas(h); }, piedavajumi: function (g, n, h) { return piedavajumi(g, n, h); } } };
}
"""
