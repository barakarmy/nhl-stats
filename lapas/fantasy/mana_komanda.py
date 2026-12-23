# NHL stats – lapas/fantasy/mana_komanda.py: Fantasy "My team" (kopš v1.1.79) – ESPN līgas imports, sastāvs ar roku,
# Roster optimizer (/my-team), bloks "Your week" Overview augšā, Action feed. Fantasy card (/fantasy-card) – kopš v1.1.164 failā karte.py.
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi. Visi nosaukumi – fan_ / FAN_.
#
# ESPN pieslēdzējs – lapas/fantasy/pieslegeji.py (kopš v1.1.134). ESPN: publiska līga (League settings → "Make league viewable to public") – lm-api-reads.fantasy.espn.com …/leagues/<ID>?view=mTeam&view=mRoster&view=mSettings
#   sastāvi (playerId = ESPN id → NHL id caur fantasy_espn.csv), vietas sastāvā (lineupSlotCounts), punktu sistēma (scoringItems).
#   Slotu id: 0 C, 1 LW, 2 RW, 3 F, 4 D, 5 G, 6 UTIL, 7 Bench, 8 IR. Statistikas id: 13 G, 14 A, 15 +/-, 17 PIM, 29 SOG, 31 HIT,
#   32 BLK, 38 PPP, 39 SHP; vārtsargi 0 GS, 1 W, 4 GA, 6 SV, 7 SO, 9 OTL (kā espn-api bibliotēkā).
#   Privātai līgai vajag ESPN sīkdatnes (espn_s2, SWID) – netiek atbalstīts (tās ir piekļuves dati); tad – sastāvs ar roku.
# Optimizer (kā Google Sheet Roster Optimizer): katrā dienā spēlētāji ar spēli (bez OUT / IR) pēc FP/G aizņem savas vietas
#   (pozīcija → F → UTIL), pārējie – soliņā; vārtsargi – G vietās, ja sāks (apstiprināts vai startu daļa ≥ 50 %).

FAN_SLOTU_SECIBA = ["C", "LW", "RW", "D", "F", "UTIL"]                    # laukuma spēlētāju vietas (G – atsevišķi)


def fan_elig_no_poz(poz):
    poz = {"L": "LW", "R": "RW"}.get(str(poz), str(poz))
    if poz == "G":
        return {"G"}
    if poz == "D":
        return {"D", "UTIL"}
    return {poz, "F", "UTIL"}


# ---------------------------------------------------------------- līga (pieslēdzēji – pieslegeji.py)
def fan_liga():
    """Ielādētā līga (ESPN / Fantrax / Yahoo – caur pieslēdzēju, no kešatmiņas) vai None."""
    ie = fan_iest()
    li = ie.get("liga") or {}
    if not fan_ir_platforma(ie.get("avots")) or not li.get("id"):
        return None
    d = fan_liga_ielasit(ie["avots"], str(li["id"]))
    return None if d.get("kluda") else d


def fan_ligas_aiznemtie():
    """NHL id visiem spēlētājiem, kas ir kādā līgas komandā (brīvie aģenti līgā = pārējie), vai None, ja līgas nav."""
    d = fan_liga()
    if not d:
        return None
    m = fan_uz_nhl(d.get("platforma"))
    return {m[p["ext_id"]] for t in d["komandas"] for p in t["sastavs"] if p["ext_id"] in m}


def fan_mani_ids():
    """(v1.1.105) NHL id manam sastāvam (ESPN komanda vai ievadīts ar roku) – lai tie neparādās brīvo aģentu sarakstos."""
    ie = fan_iest()
    if ie.get("avots") == "manual":
        return {int(x) for x in ie.get("manual") or []}
    if fan_ir_platforma(ie.get("avots")):
        d = fan_liga()
        li = ie.get("liga") or {}
        t = next((t for t in (d or {}).get("komandas", []) if t["id"] == li.get("komanda")), None)
        if t is not None:
            m = fan_uz_nhl(d.get("platforma"))
            return {m[p["ext_id"]] for p in t["sastavs"] if p["ext_id"] in m}
    return set()


# ---------------------------------------------------------------- sastāvs un optimizētājs
FAN_MAZS_K = 5            # (v1.1.117) mazs paraugs: likme tiek "pievilkta" pie pozīcijas vidējā ar svaru K spēles (sk. _fan_likmes)
FAN_FP_PER = {"mix": "Best estimate", "s": "Season", "l30": "Last 30 days", "l14": "Last 14 days"}      # (v1.1.160) Team settings


def fan_vartsarga_fp(g):
    """Vārtsarga sagaidāmie punkti (kategoriju līgā – vērtība) vienā startā."""
    kats = fan_kategorijas()
    if kats:                                                  # (v1.1.133) kategoriju līga
        return fan_kat_vartsarga(g, kats)
    gp = fan_gpunkti()
    return sum(g[f"l_{k}"] * gp[k] for k in ("w", "ga", "sv", "so", "otl")) + gp["gs"]      # (v1.1.160) sagaidāmais vienā startā


def _fan_proc(x):
    """ESPN rostered % kā skaitlis vai None."""
    try:
        x = float(x)
        return None if x != x else x
    except Exception:
        return None


def fan_sastava_rindas(nhl_ids, elig_karte=None, sloti=None, statusi=None):
    """Sastāva spēlētāji optimizētājam: [{pid, name, team, pos, elig, fp, var, out, varts, dala, statuss, slots, rost}].
    statusi – {NHL id: traumas statuss} no platformas (svaigāks par rīta failu, v1.1.160)."""
    df = fan_speletaji()
    sk = _fan_vienreiz(("sk", id(df)), lambda: {int(r.player_id): r for r in df.itertuples()} if not df.empty else {})
    gk = _fan_vienreiz(("gk", VERSIJA), lambda: {int(g["pid"]): g for g in _fan_vartsargi_bazi(VERSIJA).to_dict("records")})
    es_k = _fan_vienreiz(("es", VERSIJA), lambda: _fan_espn(VERSIJA).set_index("playerId") if not _fan_espn(VERSIJA).empty else pd.DataFrame())
    out = []
    for pid in nhl_ids:
        pid = int(pid)
        slots = (sloti or {}).get(pid)
        if pid in sk:
            r = sk[pid]
            st_ = str((statusi or {}).get(pid) or (r.status if str(r.status) != "nan" else "ACTIVE"))
            out.append({"pid": pid, "name": r.name, "team": r.team, "pos": FAN_POZ.get(r.pos, r.pos),
                        "elig": set((elig_karte or {}).get(pid) or fan_elig(pid, r.pos)), "fp": float(r.fpx), "varts": False, "var": float(r.s_var or 0),
                        "out": st_ in ("INJURY_RESERVE", "OUT", "SUSPENSION") or slots == "IR", "statuss": st_, "slots": slots,
                        "rost": _fan_proc(getattr(r, "rostered", None))})
        elif pid in gk:
            g = gk[pid]
            st_ = str((statusi or {}).get(pid) or g["trauma"])
            out.append({"pid": pid, "name": g["name"], "team": g["team"], "pos": "G", "elig": {"G"}, "fp": fan_vartsarga_fp(g),
                        "varts": True, "dala": g["dala"], "vgl": {k: float(g[f"l_{k}"]) for k in ("w", "ga", "sv", "so", "otl")}, "out": st_ in FAN_NEVESELS or slots == "IR",      # (v1.1.160) DTD vārtsargs var sākt
                        "statuss": st_, "slots": slots, "rost": _fan_proc(g.get("rost"))})
        elif not es_k.empty and pid in es_k.index:                         # spēlētājs bez šīs sezonas statistikas
            e_ = es_k.loc[pid]
            if isinstance(e_, pd.DataFrame):
                e_ = e_.iloc[0]
            poz = str(e_["poz"])
            out.append({"pid": pid, "name": str(e_["vards"]), "team": str(e_["komanda"]), "pos": poz,
                        "elig": set((elig_karte or {}).get(pid) or fan_elig(pid, poz)),
                        "fp": 0.0, "varts": poz == "G", "dala": 0.0, "out": str((statusi or {}).get(pid) or e_["trauma"]) in FAN_NEVESELS or slots == "IR",
                        "statuss": str((statusi or {}).get(pid) or e_["trauma"]), "slots": slots, "rost": _fan_proc(e_.get("rostered"))})
    return out


def fan_vartsarga_varb(r, d):
    """Varbūtība, ka vārtsargs sāks spēli dienā d (paziņots; citādi – pēc pēdējo startu secības, ar B2B)."""
    return fan_starta_varb(r["pid"], r["team"], d)


def fan_vg_vartos():
    """(v1.1.168) {NHL id: 1 – šovakar jau vārtos, 2 – viņa uzvara / zaudējums jau ieskaitīts} no aktīvās līgas platformas; None, ja tā to nedod."""
    ie = fan_iest()
    d = fan_liga() if fan_ir_platforma(ie.get("avots")) else None
    if not d or d.get("vgs") is None:
        return None
    m = fan_uz_nhl(d.get("platforma"))
    return {m[i]: v for i, v in d["vgs"].items() if i in m}


FAN_UZV_GAIDA = 3600      # (v1.1.168) sekundes: ESPN vārtsarga uzvaru ieskaita ar nokavēšanos (22.12.2026 – 23 minūtes pēc spēles beigām)


def _fan_vg_tagad(r, vg, tb, vel):
    """(v1.1.168) Vārtsargs, kas šovakar jau ir vārtos: ko platforma par šo startu vēl NAV ieskaitījusi – {"w", "otl", "so"} varbūtības. Uzvaru ESPN ieskaita
    tikai pēc spēles, tāpēc spēles laikā tās iespēja nāk no rezultāta un atlikušā laika, nevis izkūst kopā ar spēles laiku."""
    s_, w = tb.get(r["team"]) or {}, r.get("vgl") or {}
    if vg == 2 or not w or (s_.get("st") == "post" and time.time() - s_.get("beig", 0) > FAN_UZV_GAIDA) or (not s_ and vel <= 0):
        return {"w": 0.0, "otl": 0.0, "so": 0.0}
    if s_.get("st") == "post":                                         # tikko beigusies – līdz platforma to ieskaita
        return {"w": float(s_["v"] > s_["z"]), "otl": float(s_["v"] < s_["z"] and s_["par"] > 3), "so": float(s_["z"] == 0)}
    if s_.get("st") == "in":
        return dict(zip(("w", "otl", "so"), fan_uzvaras_iespeja(s_["v"], s_["z"], s_["atl"], w["w"], w["ga"])))
    return {k: w[k] for k in ("w", "otl", "so")}


def _fan_sadale(speletaji, cap):
    """(v1.1.116) Laukuma spēlētāji (sakārtoti pēc FP/G, labākais pirmais) → {pid: vieta}. Katram nākamajam meklē vietu, vajadzības gadījumā
    pārbīdot jau ielikto uz citu viņam derīgu vietu (papildinošais ceļš). Tā kā vērtība ir spēlētājam, nevis vietai, šāda kārtība dod
    maksimālos punktus (tāpat kā ESPN "Start active players"), un neviens labāks spēlētājs netiek atstāts uz soliņa vietu dēļ."""
    vietas = [k for k in FAN_SLOTU_SECIBA for _ in range(max(0, int(cap.get(k, 0))))]
    ipas = [None] * len(vietas)

    def _likt(i, redz):
        el = speletaji[i]["elig"]
        for j, k in enumerate(vietas):
            if k in el and j not in redz:
                redz.add(j)
                if ipas[j] is None or _likt(ipas[j], redz):
                    ipas[j] = i
                    return True
        return False
    for i in range(len(speletaji)):
        _likt(i, set())
    return {speletaji[i]["pid"]: vietas[j] for j, i in enumerate(ipas) if i is not None}


FAN_DISP_K = 1.2         # (v1.1.160) izkliedes piedeva: prognozes likmes pašas nav precīzas un komandas biedru rezultāti ir saistīti


def _fan_rindas_disp(r):
    """FP dispersija vienā spēlē (laukuma spēlētājam) vai startā (vārtsargam)."""
    if r["varts"]:
        return _fan_vienreiz(("vdisp", tuple(fan_gpunkti().items()), bool(fan_kategorijas())), fan_vartsarga_disp)
    return float(r.get("var") or 0) or (0.9 * max(r["fp"], 0.5)) ** 2


def fan_optimizet(rindas, vietas, nobide=0, logs=None):
    """Optimizē sastāvu pa dienām. Atgriež {"sunas": {pid: {d: ("S"|"B"|"OUT"|"NS", pretinieks)}}, "brivas": {d: n}, "brivas_poz": {d: {slots: n}},
    "starti", "spele", "soli", "proj", "proj_sp": {pid: punkti}, "dienas"}. Vārtsargiem: "g_exp" – atlikušās startu daļas {pid: {diena: 0–1}}, "g_st" – starti,
    ko platforma vēl nav ieskaitījusi, "g_now" – šovakar vārtos esošo uzvaras / sausās spēles iespējas (v1.1.168).
    logs = (no, līdz) – cits garums nekā nedēļa (sk. fan_nedela). Šovakar jau beigtās spēles vairs neskaita kā atlikušās; to punktus prognozē
    atstāj tikai tad, ja platformas rezultātā šīsdienas vēl nav (v1.1.160: fan_maca_dzivs)."""
    ned = fan_nedela(nobide, logs)
    dienas = ned["atlikusas"] if nobide == 0 or logs else ned["dienas"]
    sunas = {r["pid"]: {} for r in rindas}
    brivas, brivas_poz = {}, {}
    starti = spele = soli = 0
    proj_sp = {r["pid"]: 0.0 for r in rindas}
    g_exp = {r["pid"]: {} for r in rindas if r["varts"]}      # (v1.1.159) {vārtsargs: {diena: starta varbūtība}} – kas ietilpst G vietās
    sp_d = {r["pid"]: {} for r in rindas if not r["varts"]}   # (v1.1.160) {spēlētājs: {diena: atlikusī spēles daļa}} – dienas, kad viņš ir sastāvā
    proj_d, starti_d, g_starti = {}, {}, 0                    # (v1.1.131) pa dienām – mačam pret pretinieku
    dispersija = 0.0
    sod_ir = ned["sodien"] in dienas
    saku, visas = fan_sakusas() if sod_ir else (set(), False)        # (v1.1.155) šovakar jau sākušās spēles: pievienotais vairs nepaspēj
    atl_d = fan_atlikusi_dala() if sod_ir else {}
    dzivs = sod_ir and fan_maca_dzivs()
    vgs, tb = (fan_vg_vartos(), fan_nhl_tablo(ned["sodien"])) if dzivs else (None, {})      # (v1.1.168) kas šovakar jau vārtos; NHL tablo
    g_st, g_now, g_jauni = {r["pid"]: {} for r in rindas if r["varts"]}, {}, 0
    gp_ = None if fan_kategorijas() else fan_gpunkti()
    slegta = visas or (sod_ir and fan_pievieno_no() is not None)       # (v1.1.168) pēc dienas pirmās spēles ESPN pievienotais šovakar vairs nespēlē – tukšās vietas nav aizpildāmas
    slegti = {r["pid"]: r["slots"] for r in rindas if r.get("slots") and r["team"] in saku}      # (v1.1.160) spēle sākusies – platformā vieta slēgta
    for d in ned["dienas"]:
        cap = {k: int(vietas.get(k, 0)) for k in FAN_SLOTU_SECIBA + ["G"]}
        sl_ = slegti if d == ned["sodien"] else {}
        sp = [r for r in rindas if d in ned["kom"].get(r["team"], {}) and not (r.get("jauns") and d == ned["sodien"] and r["team"] in saku)
              and not (r.get("no_d") and d < r["no_d"])                 # (v1.1.156) no waivers – tikai no dienas, kad pievienojas
              and not (r.get("lidz_d") and d > r["lidz_d"])]            # (v1.1.161) platformā jau izmests – skaitās tikai līdz šīs dienas beigām
        # (v1.1.116) laukuma spēlētāji – optimāla sadale ar pārkārtošanu (C/LW spēlētājs aizņem LW, ja tā C paliek tīram centram);
        # vārtsargi – pēc sagaidāmajiem punktiem (starta varbūtība × FP)
        for r in sp:                                                   # (v1.1.160) kas šovakar jau spēlē sastāvā, vietu neatbrīvo; kas uz soliņa – vairs netiek
            if sl_.get(r["pid"]) in cap:
                cap[sl_[r["pid"]]] = max(0, cap[sl_[r["pid"]]] - 1)
        ved = [r for r in sp if d in dienas and not r["out"] and not r["varts"] and r["pid"] not in sl_]
        sad = _fan_sadale(sorted(ved, key=lambda r: -r["fp"]), cap) if ved else {}
        for k_ in FAN_SLOTU_SECIBA:
            cap[k_] -= sum(1 for v_ in sad.values() if v_ == k_)
        sad.update({r["pid"]: sl_[r["pid"]] for r in sp if sl_.get(r["pid"]) in FAN_SLOTU_SECIBA and not r["out"] and not r["varts"]})
        gk_ = {r["pid"]: fan_vartsarga_varb(r, d) for r in sp if r["varts"] and d in dienas and not r["out"]}
        if vgs is not None and d == ned["sodien"]:                     # (v1.1.168) spēle notiek – vairs nav jāmin, kurš ir vārtos
            for r in sp:
                if r["pid"] in gk_ and r["team"] in saku and (r["pid"] in vgs or atl_d.get(r["team"], 1.0) < 0.9):
                    gk_[r["pid"]] = 1.0 if r["pid"] in vgs else 0.0
        for r in sorted(sp, key=lambda r: -(r["fp"] * gk_.get(r["pid"], 1.0))):
            pret, majas = ned["kom"][r["team"]][d]
            pr = ("" if majas else "@") + pret
            if d not in dienas:                                        # aizvadītā diena – tikai pretinieks
                sunas[r["pid"]][d] = ("P", pr)
                continue
            if r["out"]:
                sunas[r["pid"]][d] = ("OUT", pr)
                continue
            vel = atl_d.get(r["team"], 1.0) if d == ned["sodien"] else 1.0      # cik no spēles vēl atlicis (0 = beigusies)
            sv = vel if dzivs else 1.0                                 # cik no spēles vēl jāpieskaita rezultātam
            gaida = 1 if vel > 0 else 0
            if r["varts"]:
                p_ = gk_.get(r["pid"], 0.0)
                der = p_ >= 0.5
                vieta = sl_[r["pid"]] == "G" if r["pid"] in sl_ else cap["G"] > 0
                if der:
                    spele += gaida
                if vieta and p_ > 0:                                   # (v1.1.159) arī < 50 % – ieskaita ar varbūtību
                    if sv > 0:
                        g_exp[r["pid"]][d] = p_ * sv
                    fp_ = p_ * sv * r["fp"]
                    if d == ned["sodien"] and r["pid"] in (vgs or {}):       # (v1.1.168) starts platformā jau ieskaitīts, uzvara – vēl ne
                        n_ = g_now[r["pid"]] = _fan_vg_tagad(r, vgs[r["pid"]], tb, vel)
                        if gp_ and r.get("vgl"):
                            fp_ = sv * sum(r["vgl"][k] * gp_[k] for k in ("ga", "sv")) + sum(n_[k] * gp_[k] for k in n_)
                            dispersija += (1 - sv) * n_["w"] * (1 - n_["w"]) * gp_["w"] ** 2
                    else:
                        g_st[r["pid"]][d] = p_
                        g_jauni += 1 if der else 0
                    proj_sp[r["pid"]] += fp_
                    proj_d[d] = proj_d.get(d, 0.0) + fp_
                    dispersija += p_ * sv * _fan_rindas_disp(r) + p_ * (1 - p_) * r["fp"] ** 2
                if not der:
                    sunas[r["pid"]][d] = ("NS", pr)
                elif vieta:
                    if r["pid"] not in sl_:
                        cap["G"] -= 1
                    sunas[r["pid"]][d] = ("S", pr)
                    starti_d[d] = starti_d.get(d, 0) + 1
                    starti += gaida
                    g_starti += gaida
                else:
                    sunas[r["pid"]][d] = ("B", pr)
                    soli += gaida
                continue
            spele += gaida
            s_ = sad.get(r["pid"])
            if s_:
                sunas[r["pid"]][d] = ("S", pr)
                sp_d[r["pid"]][d] = sv
                proj_sp[r["pid"]] += sv * r["fp"]
                proj_d[d] = proj_d.get(d, 0.0) + sv * r["fp"]
                starti_d[d] = starti_d.get(d, 0) + 1
                dispersija += sv * _fan_rindas_disp(r)
                starti += gaida
            else:
                sunas[r["pid"]][d] = ("B", pr)
                soli += gaida
        if d in dienas and ned["sk"].get(d, 0) > 0 and not (d == ned["sodien"] and slegta):                # (v1.1.150) dienās bez NHL spēlēm brīvu vietu nav
            brivas_poz[d] = {k: v for k, v in cap.items() if v > 0}
            brivas[d] = sum(v for k, v in cap.items() if k != "G")
    return {"sunas": sunas, "brivas": brivas, "brivas_poz": brivas_poz, "starti": starti, "spele": spele, "soli": soli,
            "proj": sum(proj_sp.values()), "proj_sp": proj_sp, "dienas": dienas, "ned": ned,
            "proj_d": proj_d, "starti_d": starti_d, "g_starti": g_starti, "disp": dispersija, "g_exp": g_exp, "sp_d": sp_d,
            "g_st": g_st, "g_now": g_now, "g_jauni": g_jauni}


def fan_brivie_kandidati(aiznemtie, n=60):
    """Brīvie aģenti: līgā – kas nav nevienā komandā; bez līgas – ESPN rostered ≤ 40 %. Veseli, ar spēlēm sezonā."""
    df = fan_speletaji()
    if df.empty:
        return df
    x = df[df["vesels"] & fan_pietiek(df, 10)]                     # (v1.1.117) ieteikumiem – vismaz 10 spēles (sezonas sākumā – mazāk)
    x = x[~x["player_id"].isin(aiznemtie)] if aiznemtie is not None else x[x["rostered"] <= 40]
    return x.sort_values("fpx", ascending=False).head(n)


def fan_labakie_papildinajumi(rez, kandidati, nobide=0, n=8):
    """Brīvais aģents → spēles, kas iekrīt dienās ar brīvu vietu viņa pozīcijā → pievienotie punkti."""
    ned = rez["ned"]
    out = []
    saku = fan_sakusas()[0] if nobide == 0 else set()
    wv = fan_waivers()                                                 # (v1.1.156) no waivers – tikai dienas pēc apstrādes
    for r in kandidati.itertuples():
        elig = fan_elig(r.player_id, r.pos)
        kd = ned["kom"].get(r.team, {})
        no_ = fan_no_dienas(r.player_id, wv)
        der = [d for d in rez["dienas"] if d in kd and not (d == ned["sodien"] and r.team in saku)
               and d >= (no_ or d) and any(rez["brivas_poz"].get(d, {}).get(k, 0) > 0 for k in elig if k != "G")]
        if der:
            out.append((r, len(der), len(der) * r.fpx, der))
    return sorted(out, key=lambda x: -x[2])[:n]


def fan_espn_kom_rindas(t, platforma=None):
    """(v1.1.131) Līgas komandas sastāvs → rindas optimizētājam (ar platformas pozīcijām un vietām sastāvā)."""
    m = fan_uz_nhl(platforma or (fan_liga() or {}).get("platforma") or "espn")
    ids, elig, sloti = [], {}, {}
    for p in t["sastavs"]:
        if p["ext_id"] in m:
            n_ = m[p["ext_id"]]
            ids.append(n_)
            if p["elig"]:
                elig[n_] = set(p["elig"])
            sloti[n_] = p["slots"]
    rr = fan_sastava_rindas(ids, elig, sloti, {m[p["ext_id"]]: p.get("inj") for p in t["sastavs"] if p["ext_id"] in m and p.get("inj")})
    nedr = {m[p["ext_id"]] for p in t["sastavs"] if p["ext_id"] in m and p.get("drop_ok") is False}
    rit = {m[p["ext_id"]] for p in t["sastavs"] if p["ext_id"] in m and p.get("no_rit")}         # (v1.1.161) pēc pirmās spēles sākuma: pievienots …
    aiz = {m[p["ext_id"]] for p in t["sastavs"] if p["ext_id"] in m and p.get("aiziet")}         # … un izmests
    sod = fan_sodien()
    for r in rr:                                                   # (v1.1.150) ESPN "Can't drop" – neiesaka izmest
        if r["pid"] in nedr:
            r["drop_ok"] = False
        if r["pid"] in rit:
            r["no_d"] = sod + datetime.timedelta(days=1)
        if r["pid"] in aiz:
            r["lidz_d"], r["drop_ok"] = sod, False
    return rr


def _fan_paliek(r):
    """(v1.1.161) Spēlētājs paliek komandā (nav platformā jau izmests)."""
    return not r.get("lidz_d")


FAN_SARGATS = 80          # (v1.1.156) spēlētāju, kas ir ≥ 80 % ESPN līgu, neiesaka izmest


def _fan_uz_ir(rindas, vietas):
    """(v1.1.156) Traumētie, kurus var pārcelt uz brīvu IR vietu – tas atbrīvo vietu sastāvā, nevienu neizmetot.
    (v1.1.160) ESPN IR vietā drīkst likt gan IR, gan OUT (vispirms ilgi traumētos – IR)."""
    if not any(r.get("slots") for r in rindas):
        return []
    n = int((vietas or {}).get("IR", 0)) - sum(1 for r in rindas if r.get("slots") == "IR" and _fan_paliek(r))
    k_ = [r for r in rindas if r.get("slots") not in (None, "IR") and str(r["statuss"]) in ("INJURY_RESERVE", "OUT") and _fan_paliek(r)]
    return sorted(k_, key=lambda r: str(r["statuss"]) != "INJURY_RESERVE")[:max(0, n)]


def _fan_nesasaistito_skaits(rindas):
    """(v1.1.160) Cik manas platformas komandas spēlētāju (ne IR vietā) lietotne neatpazina – tie nav rindās, bet vietu sastāvā aizņem."""
    if not any(r.get("slots") for r in rindas):
        return 0
    d, li = fan_liga(), fan_iest().get("liga") or {}
    t = next((t for t in (d or {}).get("komandas", []) if t["id"] == li.get("komanda")), None)
    if t is None:
        return 0
    m = fan_uz_nhl(d.get("platforma"))
    return sum(1 for p in t["sastavs"] if p["ext_id"] not in m and p.get("slots") != "IR" and not p.get("aiziet"))


def _fan_pilns(rindas, vietas, papild=0, ar_ir=True):
    """(v1.1.150) Sastāvs pilns (bez IR vietām) – pievienojot kādu, platformā kāds jāizmet.
    (v1.1.156) ar_ir – ja kādu var pārcelt uz brīvu IR vietu, sastāvs nav pilns."""
    lim = sum(int(v) for k_, v in (vietas or {}).items() if k_ != "IR")
    n = sum(1 for r in rindas if r.get("slots") != "IR" and not r.get("ir_v") and _fan_paliek(r)) - (len(_fan_uz_ir(rindas, vietas)) if ar_ir else 0)
    n += _fan_nesasaistito_skaits(rindas)                               # (v1.1.160) arī neatpazītie spēlētāji aizņem vietu
    return lim > 0 and n + papild >= lim


def _fan_ir_vajag(rindas, vietas, papild=0):
    """(v1.1.156) Kurš jāpārceļ uz IR, lai pievienotu bez izmešanas (None – vieta ir jau tāpat vai arī tas nelīdz)."""
    if _fan_pilns(rindas, vietas, papild, ar_ir=False) and not _fan_pilns(rindas, vietas, papild):
        u = _fan_uz_ir(rindas, vietas)
        return u[0] if u else None
    return None


def _fan_izmetamie(rindas, rez, fpx=None, izsl=(), sargat=True):
    """(v1.1.156) Kandidāti izmešanai pēc prognozes šonedēļ (mazākā pirmā): laukuma spēlētāji, kurus drīkst izmest, nav IR vietā,
    kopumā (FP/G) nav labāki par pievienojamo un nav plaši paņemti (≥ 80 % ESPN līgu)."""
    k_ = [r for r in rindas if not r["varts"] and r.get("slots") != "IR" and not r.get("ir_v") and r.get("drop_ok", True) and not r.get("jauns")
          and r["pid"] not in izsl and (fpx is None or r["fp"] < float(fpx)) and not (sargat and (r.get("rost") or 0) >= FAN_SARGATS)]
    return sorted(k_, key=lambda r: (rez["proj_sp"].get(r["pid"], 0), r["fp"]))


def _fan_izmetamais(rindas, rez, fpx, izsl=(), sargat=True):
    k_ = _fan_izmetamie(rindas, rez, fpx, izsl, sargat)
    return k_[0] if k_ else None


def fan_waivers():
    """(v1.1.156) {NHL id: diena, no kuras spēlētājs būtu komandā} – kas līgā šobrīd ir uz waivers."""
    ie = fan_iest()
    p = FAN_PIESLEGEJI.get(ie.get("avots")) or {}
    lid = str((ie.get("liga") or {}).get("id") or "")
    if "waivers" not in p or not lid:
        return {}
    w = p["waivers"](lid)
    if not w:
        return {}
    m = fan_uz_nhl(ie["avots"])
    rit = fan_sodien() + datetime.timedelta(days=1)
    out = {}
    for x, d_ in w.items():
        if x in m:
            out[m[x]] = datetime.date.fromisoformat(d_) if d_ else rit
    return out


def fan_pievieno_no():
    """(v1.1.161) Diena, no kuras šobrīd pievienots spēlētājs spēlētu, ja šodiena platformā jau slēgta (ESPN – pēc dienas pirmās spēles sākuma);
    None – pievienotais var spēlēt uzreiz."""
    x = ((fan_liga() if fan_ir_platforma(fan_iest().get("avots")) else None) or {}).get("pievieno_no")
    x = datetime.date.fromisoformat(x) if x else None
    return x if x and x > fan_sodien() else None


def fan_no_dienas(pid, wv=None):
    """(v1.1.161) Diena, no kuras spēlētu šobrīd pievienots brīvais aģents (waivers apstrāde un / vai nākamā platformas diena); None – uzreiz."""
    a, b = (wv or {}).get(int(pid)), fan_pievieno_no()
    return max(a, b) if a and b else (a or b)


def _fan_waiver_birka(pid, wv):
    d_ = wv.get(int(pid))
    if d_ is None:
        return ""
    return (f' <span class="fn-wv" title="On waivers – put in a claim; if you get him, he joins your team on {DN_EN[d_.weekday()]} {d_.day}">'
            f'WAIVERS · {DN_EN[d_.weekday()].upper()}</span>')


def fan_jauna_rinda(r, wv=None):
    """Brīvais aģents (rinda no fan_brivie_kandidati) → optimizētāja rinda."""
    return {"pid": int(r.player_id), "name": r.name, "team": r.team, "pos": FAN_POZ.get(r.pos, r.pos), "elig": fan_elig(r.player_id, r.pos),
            "fp": float(r.fpx), "var": float(r.s_var or 0), "varts": False, "out": False, "statuss": "ACTIVE", "slots": None, "jauns": True, "no_d": fan_no_dienas(r.player_id, wv)}


def fan_gajieni(rindas, vietas, rez, kand, nobide=0, md=None, n=6):
    """(v1.1.156) Labākie gājieni (kopīgi My team, Action feed un Overview): brīvais aģents + ko izmest (ja vajag).
    [{"r": aģents, "drop": rinda | None, "ir": rinda | None, "ieg": punkti / vērtība, "sp": spēles, "dp": uzvaras iespējas izmaiņa | None,
      "kat": [(kategorija, izmaiņa, palīdz?)]}]. Kategoriju līgā ar pretinieku kārto pēc uzvaras iespējas, citādi – pēc punktiem."""
    if kand is None or kand.empty:
        return []
    wv = fan_waivers()
    pilns, ir = _fan_pilns(rindas, vietas), _fan_ir_vajag(rindas, vietas)
    uz_ir = {x["pid"] for x in _fan_uz_ir(rindas, vietas)}              # kurš iet uz IR vietu, to nevajag izmest
    kat = bool(fan_kategorijas()) and md is not None and not md.get("kluda")
    dienas = set(rez["dienas"])
    atl = {}
    for r in kand.itertuples():                                        # labākie pēc FP/G × spēlēm, kurās viņš vēl var spēlēt
        no_ = fan_no_dienas(r.player_id, wv)
        atl[int(r.player_id)] = sum(1 for d in rez["ned"]["kom"].get(r.team, {}) if d in dienas and (no_ is None or d >= no_)) * float(r.fpx)
    kk = sorted(kand.itertuples(), key=lambda r: -atl[int(r.player_id)])[:14 if kat else 12]
    out = []
    for r in kk:
        if atl[int(r.player_id)] <= 0:
            continue
        jauns = fan_jauna_rinda(r, wv)
        varianti = _fan_izmetamie(rindas, rez, r.fpx, uz_ir)[:3] if pilns else [None]
        lab = None
        for m in varianti:
            rr = [x for x in rindas if m is None or x["pid"] != m["pid"]] + [jauns]
            z = fan_optimizet(rr, vietas, nobide, rez["ned"].get("logs"))
            g_ = z["proj"] - rez["proj"]
            if lab is None or g_ > lab["ieg"] + 1e-9:
                sp_ = sum(1 for v in z["sunas"][jauns["pid"]].values() if v[0] == "S")
                lab = {"r": r, "drop": m, "ir": ir, "ieg": g_, "sp": sp_, "dp": None, "kat": [], "_rr": rr, "_z": z, "wv": wv.get(jauns["pid"])}
        if lab and lab["ieg"] > (0.2 if kat else 0.5):
            out.append(lab)
    out.sort(key=lambda x: -x["ieg"])
    if kat and out:
        k0 = fan_kat_prognoze(md, rindas, vietas, rez, nobide)
        v0 = {k: (a_, p_) for k, a_, _b, p_ in k0["rinda"]}
        lk = fan_kat_likmes()
        for x in out[:9]:
            k1 = fan_kat_prognoze(md, x["_rr"], vietas, x["_z"], nobide, r2=k0["r2"], lk=lk)
            x["dp"] = (k1["p"] - k0["p"]) * 100
            iz = []
            for k, a_, _b, p_ in k1["rinda"]:
                a0, p0 = v0[k]
                if k in FAN_KAT_VARTS or a_ is None or a0 is None or abs(a_ - a0) < (0.1 if k == "atoi" else 0.3):
                    continue
                iz.append((abs(p_ - p0), k, a_ - a0))
            x["kat"] = [(k, dv) for _w, k, dv in sorted(iz, key=lambda y: -y[0])[:4]]
        out = [x for x in out if x["dp"] is not None and x["dp"] >= 0.5]
        out.sort(key=lambda x: -x["dp"])
    for x in out:
        x.pop("_rr", None)
        x.pop("_z", None)
    return out[:n]


def fan_sargatie(rindas, rez, n=3):
    """(v1.1.156) Plaši paņemtie spēlētāji, kurus pēc nedēļas prognozes citādi ieteiktu izmest."""
    visi = [r for r in _fan_izmetamie(rindas, rez, sargat=False) if str(r["statuss"]) != "INJURY_RESERVE"][:5]
    return [r for r in visi if (r.get("rost") or 0) >= FAN_SARGATS][:n]


def _fan_adds_periods(d):
    """(v1.1.161) (mača periods, spēļu dienas tajā), kuram tiktu skaitīts šobrīd veikts papildinājums (svētdienas vakarā – jau nākamajam mačam)."""
    diena = (fan_pievieno_no() or fan_sodien()).isoformat()
    per, (a_, b_) = next(((k, v) for k, v in (d.get("periodi") or {}).items() if v[0] <= diena <= v[1]), (d.get("macu_per"), (None, None)))
    if not a_:
        return per, 0
    return per, len({x[0] for x in _fan_spelu_saraksts(VERSIJA, datetime.date.fromisoformat(a_), datetime.date.fromisoformat(b_))})


def fan_adds_atlikums():
    """(v1.1.156) Papildinājumi šonedēļ: {"atl", "lim"} (zināms atlikums), {"lim"} (tikai limits, ar roku) vai None.
    (v1.1.161) ESPN limits "pa dienām" (pa_dienam) visam mačam ir n × dienas, kurās ir NHL spēles, – tik var pievienot arī vienā dienā."""
    ie = fan_iest()
    rok = int(ie.get("adds_ned") or 0)
    d = fan_liga() if fan_ir_platforma(ie.get("avots")) else None
    if not d:
        return {"lim": rok} if rok > 0 else None
    t = next((t for t in d["komandas"] if t["id"] == (ie.get("liga") or {}).get("komanda")), None)
    a = d.get("adds")
    per, dienas = _fan_adds_periods(d)
    lim = a["mac"] if a else (rok or -1)
    if a and a.get("pa_dienam") and lim > 0:
        lim = lim * dienas if dienas else -1                            # periods nav zināms (roto) – mača limita nav
    izm = (t.get("adds_mac") or {}).get(str(per), 0 if t.get("adds_mac") is not None else None) if t else None
    if lim > 0:
        x = {"lim": lim} if izm is None else {"lim": lim, "atl": max(0, lim - izm)}
        if a and a["sez"] > 0 and t and t.get("adds_sez") is not None and "atl" in x:
            x["atl"] = min(x["atl"], max(0, a["sez"] - t["adds_sez"]))
        return x
    if a and a["sez"] > 0 and t and t.get("adds_sez") is not None:
        return {"lim": a["sez"], "atl": max(0, a["sez"] - t["adds_sez"]), "sez": True}
    return None


def _fan_adds_sez_nav():
    """(v1.1.163) Iztērēts visas sezonas papildinājumu limits – pievienot vairs nevar vispār."""
    ie = fan_iest()
    d = fan_liga() if fan_ir_platforma(ie.get("avots")) else None
    a = (d or {}).get("adds")
    t = next((t for t in d["komandas"] if t["id"] == (ie.get("liga") or {}).get("komanda")), None) if a else None
    return bool(t and a["sez"] > 0 and t.get("adds_sez") is not None and t["adds_sez"] >= a["sez"])


def _fan_adds_atjaunojas():
    """(v1.1.163) (nākamā mača pirmā diena, cik papildinājumu tajā būs | None) vai None – nav zināms vai iztērēts sezonas limits."""
    d = fan_liga() if fan_ir_platforma(fan_iest().get("avots")) else None
    a = (d or {}).get("adds")
    if not a or _fan_adds_sez_nav():
        return None
    p, diena = d.get("periodi") or {}, fan_sodien().isoformat()
    beigas = next((v[1] for v in p.values() if v[0] <= diena <= v[1]), None)
    nak = min((v for v in p.values() if beigas and v[0] > beigas), default=None)
    if not nak:
        return None
    no, lidz = datetime.date.fromisoformat(nak[0]), datetime.date.fromisoformat(nak[1])
    lim = a["mac"]
    if a.get("pa_dienam") and lim > 0:
        lim = lim * len({x[0] for x in _fan_spelu_saraksts(VERSIJA, no, lidz)})
    return no, (lim if lim and lim > 0 else None)


def _fan_adds_nav():
    """(v1.1.163) Teikums, ja šajā mačā pievienot vairs nevar (papildinājumi iztērēti vai pievienotais spēlētu tikai nākamajā nedēļā); citādi ""."""
    a, no_ = fan_adds_atlikums(), fan_pievieno_no()
    if a and a.get("atl") == 0:
        x = _fan_adds_atjaunojas()
        if not x:
            return f'You have no adds left this {"season" if a.get("sez") or _fan_adds_sez_nav() else "week"}.'
        kur = "this week" if x[0] <= fan_nedela(1)["dienas"][-1] else "in this matchup"      # 2 nedēļu mačs
        return (f'You have no adds left {kur} – {f"{x[1]} new ones" if x[1] else "they reset"} {"from" if x[1] else "on"} '
                f'{DN_EN[x[0].weekday()]}, {x[0]:%b} {x[0].day}.')
    if no_ and no_ > fan_nedela(0)["dienas"][-1]:
        return f'This week is closed – a player you add now plays from {DN_EN[no_.weekday()]}, {no_:%b} {no_.day}.'
    return ""


def fan_adds_html():
    """Best moves virsraksta labā puse: "3 of 4 adds left ●●●○" (nezināms – tukšs)."""
    x = fan_adds_atlikums()
    if not x:
        return ""
    if "atl" not in x:
        return f'<span class="fn-al" title="The limit you entered in Team settings">max {x["lim"]} adds a week</span>'
    ti = "Adds left this season" if x.get("sez") else "Adds left in this matchup"
    pk = "".join(f'<u class="{"on" if i < x["atl"] else ""}"></u>' for i in range(x["lim"])) if x["lim"] <= 8 else ""
    return (f'<span class="fn-al{" z" if not x["atl"] else ""}" title="{ti}"><b>{x["atl"]}</b> of {x["lim"]} adds left'
            f'{" this season" if x.get("sez") else ""}{pk}</span>')


def _fan_gs_jau(rindas, ned, platf=None):
    """Šonedēļ jau nospēlētie vārtsargu starti: no platformas, citādi no NHL datiem (sastāva vārtsargi)."""
    if ned.get("nobide", 0) != 0:
        return 0
    if platf is not None:
        return platf
    return _fan_gs_nedela(VERSIJA, ned["dienas"][0], ned["sodien"], tuple(sorted(r["pid"] for r in rindas if r["varts"])))


def fan_gs_min(rindas, rez):
    """(v1.1.156) Vārtsargu startu minimums: {"min", "jau", "gaid", "kopa", "risks"} vai None, ja līgai minimuma nav (Team settings, 0 = nav)."""
    ie = fan_iest()
    d = fan_liga() if fan_ir_platforma(ie.get("avots")) else None
    mn = int((d or {}).get("gs_min") if d and d.get("gs_min") is not None else (ie.get("gs_min") or 0))      # platformas vērtība, citādi – ar roku
    if mn <= 0:
        return None
    ned = rez["ned"]
    if d and d.get("gs_min") is not None and not (d.get("maci") and d.get("macu_per")):      # (v1.1.160) roto / sezonas punkti – nedēļas minimuma nav
        return None
    if d and d.get("maci") and d.get("macu_per"):                     # (v1.1.160) brīvā nedēļa (bye) – minimums neko nemaina
        mp_ = d["maci"].get(fan_maca_logs(ned.get("nobide", 0))[0])
        if mp_ and (ie.get("liga") or {}).get("komanda") not in mp_:
            return None
    jau = None
    if d and ned.get("nobide", 0) == 0:
        jau = ((d.get("maci") or {}).get(d.get("macu_per")) or {}).get((ie.get("liga") or {}).get("komanda"), {}).get("gs")
    jau = _fan_gs_jau(rindas, ned, jau)
    gaid = sum(p_ for x_ in rez["g_st"].values() for p_ in x_.values())      # (v1.1.168) bez startiem, kas jau ir skaitā "jau"
    return {"min": mn, "jau": jau, "gaid": gaid, "kopa": jau + gaid, "risks": jau + gaid < mn - 0.25}


@st.cache_data(show_spinner=False, ttl=900, max_entries=100)
def _fan_gs_nedela(versija, no, lidz, pids):
    """Manu vārtsargu starti šonedēļ līdz šodienai (NHL dati) – ja platforma skaitu nedod."""
    vg = da.ielasit_tabulu("vartsargi")
    if vg is None or vg.empty or not pids:
        return 0
    dt = pd.to_datetime(vg["datums"], errors="coerce").dt.date
    return int((vg["starter"].astype(str).str.lower().isin(["true", "1"]) & vg["playerId"].isin(pids) & (dt >= no) & (dt < lidz)).sum())


def _fan_gs_izdosies(rez, jau, mn):
    """(v1.1.159) Varbūtība sasniegt vārtsargu startu minimumu (Puasona–binomiālais pa atlikušajiem startiem)."""
    vaj = mn - int(jau or 0)
    if vaj <= 0:
        return 1.0
    sad = [1.0]
    for x_ in rez["g_st"].values():
        for p_ in x_.values():
            sad = [(sad[i] if i < len(sad) else 0) * (1 - p_) + (sad[i - 1] * p_ if i else 0) for i in range(len(sad) + 1)]
    return min(1.0, sum(sad[vaj:]))


def _fan_vartsarga_izmest(rindas, rez, sk):
    """(v1.1.161) (vai komandā jau ir līgas limits vārtsargu – ESPN parasti 4, kuru vārtsargu tad izmest: rinda ar mazāk gaidāmajiem startiem | None)."""
    d = fan_liga() if fan_ir_platforma(fan_iest().get("avots")) else None
    lim = ((d or {}).get("poz_lim") or {}).get("G")
    vg = [r for r in rindas if r["varts"] and _fan_paliek(r)]
    if not lim or len(vg) < lim:
        return False, None
    st_ = lambda r: sum(rez["g_st"].get(r["pid"], {}).values())                     # noqa: E731
    k_ = sorted((r for r in vg if r.get("drop_ok", True) and not r.get("jauns")), key=lambda r: (st_(r), r["fp"]))
    return True, (k_[0] if k_ and st_(k_[0]) < sk - 0.25 else None)


def fan_vartsarga_straume(rindas, vietas, rez, aizn):
    """(v1.1.156) Labākais brīvais vārtsargs šonedēļ: (rinda, dienas) vai None – pēc gaidāmajiem startiem, tad SV %."""
    g = fan_vartsargi(0)
    if g.empty:
        return None
    mani = {r["pid"] for r in rindas}
    x = g[~g["pid"].isin(mani | set(aizn or ()))]
    if aizn is None:
        x = x[~(x["rost"] > 40)]
    wv, saku, ned, no_ = fan_waivers(), fan_sakusas()[0], rez["ned"], fan_pievieno_no()
    x = x[(x["trauma"].isin(["ACTIVE", "nan", ""])) & fan_vg_pietiek(x, 5) & (x["proj"] > 0) & ~x["pid"].isin(list(wv))]
    lab = None
    for r in x.sort_values(["proj", "sv"], ascending=False).head(12).itertuples():
        kd = ned["kom"].get(r.team, {})
        dn = [(d, fan_starta_varb(r.pid, r.team, d)) for d in rez["dienas"] if d in kd and not (d == ned["sodien"] and r.team in saku) and not (no_ and d < no_)]
        dn = [(d, p_) for d, p_ in dn if p_ > 0]
        v = (sum(p_ for _d, p_ in dn), float(r.sv or 0))
        if dn and (lab is None or v > lab[0]):
            lab = (v, r, [d for d, p_ in dn if p_ >= 0.5] or [max(dn, key=lambda z: z[1])[0]])
    return (lab[1], lab[2], lab[0][0]) if lab else None


def fan_forma():
    """(v1.1.156) {pid: birka} – ne vairāk kā viena: ▲ HOT / ▼ COLD (14 dienas pret sezonu) vai spēles laika maiņa ≥ 2 min."""
    df = fan_speletaji()
    out = {}
    for r in (df[["player_id", "s_gp", "l14_gp", "s_fp", "l14_fp", "s_toi_gp", "l14_toi_gp"]].itertuples(index=False) if not df.empty else []):
        if not (r.s_gp >= 15 and r.l14_gp >= 4) or pd.isna(r.s_fp) or pd.isna(r.l14_fp) or r.s_fp <= 0:
            continue
        dt = float(r.l14_toi_gp or 0) - float(r.s_toi_gp or 0)
        sal = f"last 14 days {r.l14_fp:.2f} per game, season {r.s_fp:.2f}"
        if r.l14_fp >= 1.5 * r.s_fp:
            out[int(r.player_id)] = f'<span class="fn-fo h" title="Hot – {sal}">▲ HOT</span>'
        elif r.l14_fp <= 0.5 * r.s_fp:
            out[int(r.player_id)] = f'<span class="fn-fo c" title="Cold – {sal}">▼ COLD</span>'
        elif abs(dt) >= 2:
            s_ = int(round(abs(dt) * 60))
            out[int(r.player_id)] = (f'<span class="fn-fo{"" if dt > 0 else " m"}" title="Ice time per game, last 14 days vs season">'
                                     f'TOI {"+" if dt > 0 else "−"}{s_ // 60}:{s_ % 60:02d}</span>')
    return out


def fan_mans_sastavs():
    """(rindas, vietas, avota apraksts) – no ESPN līgas vai ievadīts ar roku; None, ja sastāva nav."""
    ie = fan_iest()
    if fan_ir_platforma(ie.get("avots")):
        d = fan_liga()
        li = ie.get("liga") or {}
        if not d:
            return None
        t = next((t for t in d["komandas"] if t["id"] == li.get("komanda")), None)
        if t is None:
            return None
        vietas = dict(FAN_VIETAS_NOKL)
        if d["vietas"]:
            vietas = {k: d["vietas"].get(k, 0) for k in set(FAN_VIETAS_NOKL) | set(d["vietas"])}
        return fan_espn_kom_rindas(t), vietas, f'{ie.get("lnos") or d["nos"]} · {ie.get("knos") or t["nos"]}'
    if ie.get("avots") == "manual" and ie.get("manual"):
        vietas = dict(FAN_VIETAS_NOKL)
        vietas.update(ie.get("vietas") or {})
        rr = fan_sastava_rindas(ie["manual"])
        ir = sorted([r for r in rr if r["statuss"] in ("INJURY_RESERVE", "OUT")], key=lambda r: r["statuss"] != "INJURY_RESERVE")
        for r in ir[:int(vietas.get("IR") or 0)]:                       # (v1.1.160) traumētie, kas ietilpst IR vietās, neaizņem vietu sastāvā
            r["ir_v"] = True
        return rr, vietas, "Your roster (entered by hand)"
    return None


def fan_ligas_vieta(nobide=0):
    """Prognozētie punkti visām līgas komandām šonedēļ → (mana vieta, komandu skaits) vai None."""
    d = fan_liga()
    li = fan_iest().get("liga") or {}
    if not d:
        return None
    vietas = {k: d["vietas"].get(k, 0) for k in set(FAN_VIETAS_NOKL) | set(d["vietas"])} if d["vietas"] else dict(FAN_VIETAS_NOKL)
    pr = [(t["id"], fan_optimizet(fan_espn_kom_rindas(t, d.get("platforma")), vietas, nobide)["proj"]) for t in d["komandas"]]
    pr.sort(key=lambda x: -x[1])
    vieta = next((i + 1 for i, (k, _p) in enumerate(pr) if k == li.get("komanda")), None)
    vid = sum(p for _k, p in pr) / len(pr) if pr else 0
    return (vieta, len(pr), vid) if vieta else None


# ---------------------------------------------------------------- iestatīšana (ESPN / ar roku)
def _fan_ielade_liga():
    if st.session_state.get("_fan_conn_akt") != fan_ligas()[1]:      # (v1.1.160) lauks jau pazudis (atjaunota cita līga) – novēlots izsaukums
        return
    st.session_state["_fan_iest_atv"] = True
    tx_ = str(st.session_state.get("fan_liga_id") or "")
    cita = next((n_ for a_, n_ in (("yahoo", "Yahoo"), ("fantrax", "Fantrax"), ("sleeper", "Sleeper"), ("cbssports", "CBS")) if a_ in tx_.lower()), None)
    if cita:                                                          # (v1.1.160) citas platformas saite – agrāk ielādēja svešu ESPN līgu ar tādu numuru
        st.session_state["_fan_liga_kl"] = (f"This is a {cita} link. {cita} leagues are added by hand for now: choose “Enter roster by hand” above, "
                                            "then “Paste from your league page”.")
        return
    lid = _fan_liga_id(tx_)                                           # (v1.1.113) arī vesela līgas saite
    if not lid:
        st.session_state["_fan_liga_kl"] = "Paste your ESPN league link or League ID (the number after leagueId= in your league's address)."
        return
    L_, i_ = fan_ligas()
    dub = next((k for k, sn in enumerate(L_) if k != i_ and sn.get("avots") == "espn" and str((sn.get("liga") or {}).get("id")) == str(lid)), None)
    if dub is not None:                                               # (v1.1.145) tā pati līga jau pievienota
        st.session_state["_fan_liga_kl"] = (f'This league is already in your list as “{fan_ligas_nos(L_[dub])[0]}” – '
                                            'switch to it in the league menu at the top.')
        return
    fan_liga_notirit("espn")
    d = fan_liga_ielasit("espn", lid)
    if d.get("kluda"):
        st.session_state["_fan_liga_kl"] = {
            "private": "This league is private. In ESPN: League → Settings → Basic settings → \"Make league viewable to public\" → Yes, "
                       "then load again – or enter your roster by hand.",
            "notfound": "League not found – check the League ID (the number after leagueId= in your ESPN league address).",
            "empty": "The league has no teams yet."}.get(d["kluda"], f"Could not load the league ({d['kluda']}). Try again in a minute.")
        return
    st.session_state.pop("_fan_liga_kl", None)
    upd = {"avots": "espn", "liga": {"id": lid, "komanda": (fan_iest().get("liga") or {}).get("komanda") if (fan_iest().get("liga") or {}).get("id") == lid else None}}
    if d["pts"] or d["gpts"]:                                        # punkti – tieši no līgas (fan_punkti); te – kopija, ja ESPN brīdi neatbild
        upd["pts"] = {k: float(d["pts"].get(k) or 0.0) for k in FAN_PUNKTI_NOKL}
        upd["gpts"] = {k: float(d["gpts"].get(k) or 0.0) for k in FAN_GPUNKTI_NOKL}
        upd["pts_avots"] = "espn"
    upd["kat_p"] = fan_ligas_kat(d)
    _fan_pts_lauki_notirit()
    fan_saglabat(**upd)


@st.dialog("Remove league?")
def _fan_liga_dzest_dialogs():
    """(v1.1.154) Apstiprinājums: Cancel / Remove. Dzēš tikai šeit – platformā nekas nemainās."""
    e = _html.escape
    L, i = fan_ligas()
    if not L or i >= len(L):
        st.rerun()
    sn = L[i]
    citas = [k for k, x in enumerate(L) if k != i and not fan_liga_tuksa(x)]
    plat = FAN_PLATFORMAS.get(sn.get("avots"))
    st.markdown(f'<div class="fn-dz" style="line-height:1.55">Remove <b>{e(fan_ligas_nos(sn)[0])}</b> from your leagues here?<small>'
                + (f'Nothing changes in {e(plat)} – you can add it back any time.' if plat else 'The roster you entered by hand will be deleted.')
                + ('' if citas else ' This is your only league, so you will start with an empty setup.') + '</small></div>', unsafe_allow_html=True)
    with st.container(horizontal=True, horizontal_alignment="right", gap="small"):
        if st.button("Cancel", key="fan_liga_dz_n"):
            st.rerun()
        if st.button("Yes, remove", key="fan_liga_dz", on_click=fan_liga_dzest, type="primary", icon=":material/delete:"):
            st.rerun()


def _fan_liga_atjaunot():
    """(v1.1.142) Poga "Refresh": līgas dati no platformas no jauna (kešatmiņa notīrīta)."""
    fan_liga_notirit(fan_iest().get("avots"))


def fan_nesasaistitie(t, platforma=None):
    """(v1.1.142) Platformas sastāva spēlētāji, kurus neizdodas sasaistīt ar NHL spēlētāju (tie lietotnē netiek rādīti)."""
    m = fan_uz_nhl(platforma or "espn")
    return [p.get("vards") or str(p.get("ext_id")) for p in (t or {}).get("sastavs") or [] if p.get("ext_id") not in m]


def _fan_izvele_komandu():
    li = dict(fan_iest().get("liga") or {})
    v = st.session_state.get("fan_liga_kom")
    if v is None:                                                    # (v1.1.160) uzspiests uz jau izvēlētās komandas – tā paliek
        if li.get("komanda") is not None:
            st.session_state["fan_liga_kom"] = li["komanda"]
        return
    li["komanda"] = v
    st.session_state["_fan_iest_atv"] = False                        # (v1.1.113) komanda izvēlēta → iestatīšana pabeigta (kompakta kartīte)
    fan_saglabat(liga=li)


def _fan_manual_maina():
    st.session_state["_fan_iest_atv"] = True
    fan_saglabat(avots="manual", manual=[int(x) for x in st.session_state.get("fan_man_sar") or []],
                 manual_ts=datetime.date.today().isoformat())                       # (v1.1.135) atgādinājumam par vecu sastāvu


def _fan_vietas_maina(k):
    st.session_state["_fan_iest_atv"] = True
    v = dict(fan_iest().get("vietas") or FAN_VIETAS_NOKL)
    v[k] = int(st.session_state.get(f"fan_v_{k}") or 0)
    fan_saglabat(vietas=v)


@st.cache_data(show_spinner=False, max_entries=2)
def _fan_visi_speletaji(versija):
    """Saraksts manuālai sastāva ievadei: NHL id → "Vārds (KOM · POZ)" (laukuma spēlētāji un vārtsargi)."""
    out = {}
    df = _fan_adv(versija)
    for r in df.itertuples():
        out[int(r.player_id)] = f"{r.name} ({r.team} · {FAN_POZ.get(r.pos, r.pos)})"
    g = _fan_vartsargi_bazi(versija)
    for r in (g.itertuples() if not g.empty else []):
        out.setdefault(int(r.pid), f"{r.name} ({r.team} · G)")
    return dict(sorted(out.items(), key=lambda kv: kv[1]))


# ---------------------------------------------------------------- (v1.1.135) sastāvs no iekopēta lapas teksta (Yahoo u.c.)
FAN_KOM_SINON = {"la": "LAK", "nj": "NJD", "sj": "SJS", "tb": "TBL", "mon": "MTL", "cls": "CBJ", "clb": "CBJ", "was": "WSH", "wsh": "WSH",
                 "utah": "UTA", "uta": "UTA", "nas": "NSH", "anh": "ANA", "cal": "CGY", "ari": "UTA"}


def _fan_norm(t):
    """Teksts meklēšanai: bez diakritikas, mazie burti, tikai burti un cipari, atstarpes viena."""
    import re as _re
    import unicodedata as _ud
    t = _ud.normalize("NFKD", str(t)).encode("ascii", "ignore").decode("ascii").lower()
    return " " + _re.sub(r"[^a-z0-9]+", " ", t).strip() + " "


@st.cache_data(show_spinner=False, max_entries=2)
def _fan_vardu_indekss(versija):
    """Spēlētāju vārdi meklēšanai tekstā: pilnais vārds → [id], "V. Uzvārds" → [id]; komanda, pozīcija un rostered % izvēlei starp vienādiem."""
    _js, nos = _fan_mekl_dati(versija)
    es = _fan_espn(versija)
    ros = {int(p): float(r) for p, r in zip(es["playerId"], es["rostered"]) if pd.notna(p) and pd.notna(r)} if not es.empty else {}
    pilni, sais = {}, {}
    vardi = [(pid, v[0]) for pid, v in nos.items()]
    if not es.empty:                                           # (v1.1.160) arī ESPN rakstība (Zack / Zachary Bolduc, JJ / J.J. Moser)
        vardi += [(int(p), v) for p, v in zip(es["playerId"], es["vards"]) if int(p) in nos]
    for pid, vards in vardi:
        n = _fan_norm(vards).strip()
        if not n or " " not in n:
            continue
        d = n.split(" ")
        for vardnica, atsl in ((pilni, n), (sais, f"{d[0][0]} {' '.join(d[1:])}")):
            if pid not in vardnica.setdefault(atsl, []):
                vardnica[atsl].append(pid)
    return pilni, sais, {p: (v[1], v[2]) for p, v in nos.items()}, ros


def fan_teksta_speletaji(teksts):
    """Iekopēts līgas lapas teksts (Yahoo, Fantrax, ESPN, CBS …) → [NHL id] secībā, kādā tie ir tekstā.
    Meklē pilnos vārdus un formu "C. McDavid"; vienādiem vārdiem izvēlas pēc komandas saīsinājuma tuvumā, citādi – populārāko."""
    import re as _re
    pilni, sais, kom, ros = _fan_vardu_indekss(VERSIJA)
    t = _fan_norm(teksts)
    if len(t) < 5:
        return []
    atr = []

    def izvele(ids, poz_beigas):
        if len(ids) == 1:
            return ids[0]
        tuvums = t[poz_beigas:poz_beigas + 40]

        def der_kom(pid):
            k = str(kom.get(pid, ("", ""))[0]).lower()
            return any(f" {x} " in tuvums for x in [k] + [a for a, b in FAN_KOM_SINON.items() if b.lower() == k])
        kand = [p for p in ids if der_kom(p)] or ids
        if len(kand) > 1:                                      # (v1.1.160) divi Elias Pettersson (VAN) – pēc pozīcijas aiz vārda, citādi populārākais
            zimes = tuvums.split()
            grupa = next((("G" if z == "g" else ("D" if z in ("d", "ld", "rd") else "F")) for z in zimes if z in ("c", "lw", "rw", "w", "f", "l", "r", "d", "ld", "rd", "g")), None)
            kand = [p for p in kand if grupa is None or {"G": "G", "D": "D"}.get(kom.get(p, ("", ""))[1], "F") == grupa] or kand
        return max(kand, key=lambda p: ros.get(p, 0))
    aiznemts = [False] * len(t)
    for vardnica in (pilni, sais):                            # vispirms pilnie vārdi, tad saīsinātie (tikai neaizņemtās vietās)
        for n, ids in vardnica.items():
            for m in _re.finditer(" " + _re.escape(n) + " ", t):
                a, b = m.start() + 1, m.end() - 1
                if any(aiznemts[a:b]):
                    continue
                for i in range(a, b):
                    aiznemts[i] = True
                atr.append((a, izvele(ids, b)))
    out = []
    for _a, pid in sorted(atr):
        if pid not in out:
            out.append(pid)
    return out


def _fan_ielim_atrast(atsl):
    st.session_state[f"_fan_ielim_rez_{atsl}"] = fan_teksta_speletaji(st.session_state.get(f"fan_ielim_{atsl}") or "")


def _fan_ielim_lietot(atsl, aizstat):
    rez = st.session_state.get(f"_fan_ielim_rez_{atsl}") or []
    if not rez:
        return
    bija = [int(x) for x in (st.session_state.get(atsl) or [])]
    st.session_state[atsl] = list(rez) if aizstat else bija + [p for p in rez if p not in bija]
    f_ = MEKL_SARAKSTI.get(atsl) if "MEKL_SARAKSTI" in globals() else None
    if f_ and f_ in globals():
        globals()[f_]()
    st.session_state.pop(f"_fan_ielim_rez_{atsl}", None)
    st.session_state[f"fan_ielim_{atsl}"] = ""


def fan_ielimet(atsl, ko="your team"):
    """Poga "Paste from your league page": iekopē komandas lapas tekstu (Ctrl+A, Ctrl+C) – atrastie spēlētāji aizstāj vai papildina sarakstu."""
    e = _html.escape
    with st.popover("Paste from your league page", icon=":material/content_paste:"):
        st.markdown(f'<div class="fn-pop">Open {e(ko)} on Yahoo, Fantrax or any other site, press <b>Ctrl+A</b> and <b>Ctrl+C</b> '
                    '(on a phone: select all, copy), paste it here – we find the players in the text.</div>', unsafe_allow_html=True)
        st.text_area("Page text", key=f"fan_ielim_{atsl}", height=140, label_visibility="collapsed",
                     placeholder="Paste the whole page here…")
        st.button("Find players", key=f"fan_ielim_btn_{atsl}", on_click=_fan_ielim_atrast, args=(atsl,), icon=":material/search:")
        rez = st.session_state.get(f"_fan_ielim_rez_{atsl}")
        if rez is not None:
            _js, nos = _fan_mekl_dati(VERSIJA)
            if not rez:
                st.markdown('<div class="fn-pop" style="color:#fbbf24">No NHL players found in this text – copy the whole team page.</div>',
                            unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="fn-pop"><b>{_fan_dsk(len(rez), "player")} found:</b> '
                            + ", ".join(f"{e(nos[p][0])} <small>({e(nos[p][1])})</small>" for p in rez if p in nos)
                            + '</div>', unsafe_allow_html=True)
                c = st.columns(2)
                with c[0]:
                    st.button("Replace the list", key=f"fan_ielim_az_{atsl}", on_click=_fan_ielim_lietot, args=(atsl, True), type="primary",
                              width="stretch")
                with c[1]:
                    st.button("Add to the list", key=f"fan_ielim_pi_{atsl}", on_click=_fan_ielim_lietot, args=(atsl, False), width="stretch")


def _fan_liga_id(teksts):
    """(v1.1.113) League ID no ievades: vesela saite (…?leagueId=1048213…) vai tikai cipari."""
    import re as _re
    t = str(teksts or "")
    m = _re.search(r"leagueId=(\d+)", t, _re.I)
    if m:
        return m.group(1)
    m = _re.search(r"\d{3,}", t)
    return m.group(0) if m else ""


def _fan_iest_pabeigts(ie):
    if fan_ir_platforma(ie.get("avots")):
        li = ie.get("liga") or {}
        return bool(li.get("id") and li.get("komanda") is not None)
    return ie.get("avots") == "manual" and bool(ie.get("manual"))


def _fan_iest_atvert():
    st.session_state["_fan_iest_atv"] = True


def _fan_iest_aizvert():
    st.session_state.pop("_fan_ren", None)
    st.session_state["_fan_iest_atv"] = False


def _fan_soli_html(soli):
    """soli: [(teksts, stāvoklis "ok"/"ak"/"")] → soļu josla."""
    e = _html.escape
    return '<div class="fn-soli">' + "".join(
        f'<div class="{s_}"><i>{"✓" if s_ == "ok" else n}</i><span>{e(t)}</span></div>' for n, (t, s_) in enumerate(soli, 1)) + "</div>"


def _fan_iest_liga_karte(d):
    """(v1.1.155) Līgas kartīte Team settings augšā (ESPN un ar roku) + Edit: nosaukums, komanda, krāsa – vienīgā vieta, kur to maina."""
    e = _html.escape
    ie = fan_iest()
    L, i = fan_ligas()
    l_, k_ = fan_ligas_nos(ie)
    if d:
        vt = " ".join(f"{a}{b}" for a, b in d["vietas"].items() if b) if d.get("vietas") else ""
        kat = bool(d.get("tips")) and "POINT" not in str(d.get("tips")).upper()
        ap = f'{len(d["komandas"])} teams · {"category league" if kat else "points league"}{" · " + vt if vt else ""} · League ID {(ie.get("liga") or {}).get("id")}'
    elif fan_ir_platforma(ie.get("avots")):                            # (v1.1.160) platformas līga, kas neielādējās (sk. brīdinājumu virs iestatījumiem)
        ap = f'League ID {(ie.get("liga") or {}).get("id") or "–"} · not loaded'
    else:
        ap = f'{_fan_dsk(len(ie.get("manual") or []), "player")} · entered by hand'
    zt, zk = fan_platformas_zime(ie)
    ren = st.session_state.get("_fan_ren") == i
    with st.container(key="fn_lk"):
        with st.container(horizontal=True, gap="small", key="fn_lk_r", vertical_alignment="center"):
            st.markdown(f'<div class="fn-lk fn-kk" style="--k:{fan_ligas_krasa(ie, i)}"><span class="fn-pf {zk}">{e(zt)}</span><div><b>{e(l_)}</b>'
                        f'<small>{e(k_ + " · " if k_ else "")}{e(ap)}</small></div></div>', unsafe_allow_html=True)
            st.button("Edit", key="fn_lk_ed", on_click=_fan_lsw_ren, args=(i,), icon=":material/edit:", type="primary" if ren else "secondary",
                      help="Change the league name, team name and colour (only here – nothing changes in your league)")
        if not ren:
            return
        ol, ok_ = _fan_lsw_orig(i)
        with st.form(key="fn_lk_f", border=False, enter_to_submit=True):
            c = st.columns(2, gap="small")
            with c[0]:
                st.text_input("League name", key=f"fan_ren_l{i}", max_chars=FAN_NOS_MAX, placeholder=ol[:60])
            with c[1]:
                st.text_input("Team name", key=f"fan_ren_k{i}", max_chars=FAN_NOS_MAX, placeholder=(ok_ or "My team")[:60])
            with st.container(key="fn_lsw_kr"):
                st.pills("Colour", list(FAN_KRASAS), format_func=lambda c_: FAN_KRASAS[c_], key=f"fan_ren_c{i}", selection_mode="single")
            plat = FAN_PLATFORMAS.get(ie.get("avots"))
            st.markdown(f'<div class="fn-lsw-o">{e(plat + " name" if plat else "Original")}: “{e(ol)}”{f" · team “{e(ok_)}”" if ok_ else ""}. '
                        'Changes apply after Save.</div>', unsafe_allow_html=True)
            with st.container(horizontal=True, gap="small"):
                st.form_submit_button("Save", key="fn_lk_s", type="primary", on_click=_fan_lsw_ren_sagl, args=(i,), icon=":material/check:")
                st.form_submit_button("Use original", key="fn_lk_o", on_click=_fan_lsw_ren_orig, args=(i,), help="Fill in the original names – press Save to keep them")
                st.form_submit_button("Cancel", key="fn_lk_c", on_click=_fan_lsw_ren, args=(i,))


def _fan_noteik_maina(atsl, lauks):
    fan_saglabat(**{lauks: int(st.session_state.get(atsl) or 0)})


def fan_iestatisana(atverts=False):
    """(v1.1.113) Komandas iestatīšana – soļi (1 avots → 2 līga / spēlētāji → 3 komanda / vietas); kad viss iestatīts – kompakta kartīte.
    ESPN līga (saite vai League ID → komanda) vai sastāvs ar roku; vietas sastāvā; FP/G periods. Augšā – patiess glabāšanas statuss."""
    e = _html.escape
    ie = fan_iest()
    gatavs = _fan_iest_pabeigts(ie)
    atv = atverts or st.session_state.get("_fan_iest_atv", False) or not gatavs
    d = fan_liga() if fan_ir_platforma(ie.get("avots")) else None
    with st.container(key="fn_iest"):
        if not atv:                                                # D: viss iestatīts – kompakta kartīte
            if d:
                li = ie.get("liga") or {}
                kom = {t["id"]: t["nos"] for t in d["komandas"]}
                t_ = next((t for t in d["komandas"] if t["id"] == li.get("komanda")), None)
                if li.get("komanda") in kom and (ie.get("orig_l") != d["nos"] or ie.get("orig_k") != kom[li["komanda"]]):
                    fan_saglabat(orig_l=d["nos"], orig_k=kom[li["komanda"]])      # (v1.1.142) platformas nosaukumi (paša dotie – lnos / knos)
                nes = fan_nesasaistitie(t_, d.get("platforma")) if t_ else []
            else:
                try:                                                               # (v1.1.135) sastāvs nav atjaunots > 3 dienas
                    _dn = (datetime.date.today() - datetime.date.fromisoformat(ie.get("manual_ts") or "")).days
                except Exception:
                    _dn = None
            vecs = ""
            if not d and _dn is not None and _dn > 3:
                vecs = (f'<div class="fn-iest-vecs">Roster last updated {_dn} days ago – after adds, drops or trades update it '
                        '(Edit roster → Paste from your league page).</div>')
            if d and nes:
                vecs += (f'<div class="fn-iest-vecs">Not matched to NHL players (not shown here): {e(", ".join(nes[:6]))}'
                         f'{" …" if len(nes) > 6 else ""}.</div>')
            if vecs:                                                               # (v1.1.149) poga / statuss – My team rīkjoslā
                st.markdown(f'<div class="fn-iest-st">{vecs}</div>', unsafe_allow_html=True)
            return
        # B: soļi
        with st.container(horizontal=True, key="fn_iest_galva", vertical_alignment="center"):
            atp = None if gatavs else _fan_liga_atpakal()                  # (v1.1.154) iesākta jauna līga, bet ir jau pabeigta
            st.markdown(f'<div class="fn-iest-v">{"Team settings" if atp is None else "Add a league"}</div>', unsafe_allow_html=True)
            if atp is not None:
                st.button(f"Cancel – back to {fan_ligas_nos(fan_ligas()[0][atp])[0]}", key="fan_liga_atc", on_click=fan_liga_atcelt, icon=":material/arrow_back:")
            if gatavs and fan_vairakas_ligas():                            # visām līgām (ESPN un ar roku)
                st.button("Add another league", key="fan_liga_cita", on_click=fan_liga_pievienot, icon=":material/add:",
                          help="This league stays – switch between leagues in the menu at the top")
            if gatavs and st.button("Remove league", key="fan_liga_dz_v", icon=":material/delete:"):
                _fan_liga_dzest_dialogs()
            if gatavs:
                st.button("Done", key="fan_iest_gatavs", on_click=_fan_iest_aizvert, type="primary", icon=":material/check:")
        if gatavs:
            _fan_iest_liga_karte(d)
        avots_d = "Enter roster by hand" if ie.get("avots") == "manual" else "ESPN league"
        avots = izvele("", ["ESPN league", "Enter roster by hand"], default=avots_d, key="fan_iest_avots")
        if avots == "ESPN league":
            li = ie.get("liga") or {}
            sav = bool(d)
            if ie.get("avots") == "manual":                               # sastāvs ar roku → var pieslēgt ESPN tai pašai līgai
                li = {}
            if not gatavs:                                                 # (v1.1.154) pabeigtai līgai soļus vairs nerāda
                st.markdown(_fan_soli_html([("ESPN league", "ok"), ("Connect league", "ok" if sav else "ak"),
                                            ("Pick your team", "ok" if sav and li.get("komanda") is not None else ("ak" if sav else ""))]),
                            unsafe_allow_html=True)
            if not sav:
                st.session_state["_fan_conn_akt"] = fan_ligas()[1]          # (v1.1.160) kurai līgai rādīts pieslēgšanas lauks
                c = st.columns([3, 2], gap="medium")
                with c[0]:
                    c2 = st.columns([4, 1], gap="small", vertical_alignment="bottom")
                    with c2[0]:
                        st.text_input("League link or ID", value=str(li.get("id") or ""), key="fan_liga_id", on_change=_fan_ielade_liga,
                                      placeholder="Paste league link or ID", label_visibility="collapsed")
                    with c2[1]:
                        st.button("Connect", on_click=_fan_ielade_liga, key="fan_liga_btn", type="primary", width="stretch")
                with c[1]:
                    st.markdown('<div class="fn-pop fn-iest-pal">Paste the whole address from your browser or just the number after '
                                '<code>leagueId=</code>, e.g. <code>1048213</code>.<br>Private league: League → Settings → '
                                '<b>Make league viewable to public</b>.</div>', unsafe_allow_html=True)
                if st.session_state.get("_fan_liga_kl"):
                    st.markdown(f'<div class="fn-kl">⚠ {e(st.session_state["_fan_liga_kl"])}</div>', unsafe_allow_html=True)
            else:
                kom = {t["id"]: t["nos"] for t in d["komandas"]}
                kat = bool(d.get("tips")) and "POINT" not in str(d.get("tips")).upper()
                if not gatavs:
                    st.markdown(f'<div class="fn-iest-k"><div class="fn-iz espn">ESPN</div><div><b>{e(d["nos"])}</b><small>{len(kom)} teams · '
                                f'{"category league" if kat else "points league"} · League ID {e(str(li.get("id")))}</small></div></div>', unsafe_allow_html=True)
                if not kat and d.get("nezin"):
                    st.markdown(f'<div class="fn-pop">{d["nezin"]} of your league\'s scoring rules are not counted here (e.g. faceoffs, '
                                'game-winning goals) – projections may be slightly lower than in ESPN.</div>', unsafe_allow_html=True)
                if kat:
                    st.markdown('<div class="fn-pop">Category league – players are valued by your league\'s categories ('
                                + ", ".join(FAN_KAT[k] for k in (d.get("kat") or FAN_KAT_NOKL) if k in FAN_KAT) + '). See Scoring.</div>',
                                unsafe_allow_html=True)
                st.markdown('<div class="pg-lab">Which team is yours?</div>', unsafe_allow_html=True)
                if li.get("komanda") in kom:
                    st.session_state.setdefault("fan_liga_kom", li.get("komanda"))
                with st.container(key="fn_liga_pills"):
                    st.pills("Which team is yours?", list(kom), format_func=lambda k_: kom.get(k_, str(k_)), key="fan_liga_kom",
                             on_change=_fan_izvele_komandu, label_visibility="collapsed")
        else:
            vis = _fan_visi_speletaji(VERSIJA)
            if not st.session_state.get("fan_man_sar") and ie.get("manual"):    # (v1.1.111) arī, ja iestatījumi no pārlūka atnāca vēlāk
                st.session_state["fan_man_sar"] = [p for p in (ie.get("manual") or []) if p in vis]
            ir_sp = ie.get("avots") == "manual" and bool(ie.get("manual"))
            st.markdown(_fan_soli_html([("Enter roster by hand", "ok"), ("Add your players", "ok" if ir_sp else "ak"),
                                        ("Lineup slots", "ak" if ir_sp else "")]), unsafe_allow_html=True)
            fan_mekl_lauks("fan_man_sar", "Add players – type a name or a team (e.g. rangers)", virsraksts="Your players")
            fan_ielimet("fan_man_sar", "your team")                                 # (v1.1.135) no iekopēta lapas teksta
            if not gatavs and fan_vairakas_ligas():                                # (v1.1.132) nosaukums līgu sarakstam
                st.text_input("League name (optional)", value=ie.get("nos_l") or "", key="fan_liga_nos", max_chars=FAN_NOS_MAX,
                              placeholder="e.g. Yahoo – Friends league", on_change=lambda: fan_saglabat(
                                  nos_l=str(st.session_state.get("fan_liga_nos") or "").strip()[:FAN_NOS_MAX]))
            if ie.get("avots") == "espn":
                st.markdown('<div class="fn-pop">Your ESPN league is connected – adding players here switches this team to a hand-entered roster.</div>',
                            unsafe_allow_html=True)
            st.markdown('<div class="pg-lab">Lineup slots</div>', unsafe_allow_html=True)
            v = dict(FAN_VIETAS_NOKL)
            v.update(ie.get("vietas") or {})
            with st.container(key="fn_vietas"):
                c = st.columns(9)                                                   # (v1.1.160) + IR vietas; līdz 25 (lielās līgas)
                for i, k in enumerate(["C", "LW", "RW", "F", "D", "UTIL", "G", "BE", "IR"]):
                    with c[i]:
                        st.number_input(k, 0, 25, min(25, int(v.get(k, 0))), 1, key=f"fan_v_{k}", on_change=_fan_vietas_maina, args=(k,))
        if gatavs and not (d and d.get("adds") and d.get("gs_min") is not None):      # (v1.1.156) ko platforma nedod – ievada pats
            with st.container(key="fn_noteik"):
                c = st.columns([1, 1, 2], gap="small")
                ar_ad = not (d and d.get("adds"))
                if ar_ad:
                    with c[0]:
                        st.number_input("Adds per week", 0, 50, int(ie.get("adds_ned") or 0), 1, key="fan_adds_ned", on_change=_fan_noteik_maina,
                                        args=("fan_adds_ned", "adds_ned"), help="How many players your league lets you add per week. 0 = no limit or unknown.")
                if not (d and d.get("gs_min") is not None):
                    with c[1 if ar_ad else 0]:
                        st.number_input("Min. goalie starts per week", 0, 20, int(ie.get("gs_min") or 0), 1, key="fan_gs_min", on_change=_fan_noteik_maina,
                                        args=("fan_gs_min", "gs_min"), help="Some leagues need a minimum number of goalie starts each week. "
                                        "Check your league rules. 0 = no minimum.")
        per0 = FAN_FP_PER.get(ie.get("fp_per") or "mix", FAN_FP_PER["mix"])
        per = izvele(fan_t("Projections use FP/G from") + (" · all your leagues" if len(fan_ligas()[0]) > 1 else ""),      # (v1.1.161) iestatījums ir kopīgs
                     list(FAN_FP_PER.values()), default=per0, key="fan_iest_per")
        if per != per0:
            fan_saglabat(fp_per=next(k for k, v in FAN_FP_PER.items() if v == per))
        st.markdown('<div class="fn-pop">Best estimate = season average + a little recent form, corrected for small samples and shooting luck. On three '
                    'past seasons it was clearly closer to what players did next than the last 30 or 14 days alone.</div>', unsafe_allow_html=True)


FAN_MV_PASK = ('<div class="fn-mv-p">+pts = extra projected points this week. The lineup is re-planned, so the new player may fill a different slot.</div>')


# ---------------------------------------------------------------- lapa: Roster optimizer
def _fan_suna_html(st_, pr, d, ned, r=None):
    e = _html.escape
    vg = " vg" if d in ned["vieglas"] else ""
    sup = ""
    if r is not None and st_ in ("S", "B", "NS") and (r["team"], d) in ned["b2b"]:
        sup = '<sup title="Second game in two days">B2B</sup>'            # (v1.1.156)
    if st_ == "S":
        if r is not None and r["varts"]:                                  # (v1.1.156) vārtsargs: apstiprināts ✓ / gaidāms ?
            i_ = _fan_vienreiz("sakuma_vg", lambda: _fan_sakuma_vartsargi(VERSIJA)).get((d, r["team"]))
            if i_ and i_[0] == r["name"] and i_[1].lower().startswith("confirm"):
                return f'<span class="fn-ro ok{vg}" title="Confirmed starter">{e(pr)} ✓{sup}</span>'
            return f'<span class="fn-ro lk{vg}" title="Likely starter – not confirmed yet">{e(pr)} ?{sup}</span>'
        return f'<span class="fn-ro st{vg}">{e(pr)}{sup}</span>'
    if st_ == "B":
        return f'<span class="fn-ro bn{vg}" title="Bench – no open slot">{e(pr)}{sup}</span>'
    if st_ == "OUT":
        return f'<span class="fn-ro out" title="Injured / out">{e(pr)}</span>'
    if st_ == "NS":
        return f'<span class="fn-ro ns" title="Not expected to start">{e(pr)}{sup}</span>'
    if st_ == "P":
        return f'<span class="fn-ro pg">{e(pr)}</span>'
    return '<span class="fn-tuks">·</span>'


# ---------------------------------------------------------------- (v1.1.103) Try: izmaiņas tikai lapā
def fan_try_poga(add_pid, drop_pid=None, nakama=False):
    """Mazā "Try" saite (Best adds / Swap ideas): ?tadd=<id>[&tdrop=<id>] → spēlētājs uz laiku sastāvā (ESPN nekas nemainās).
    (v1.1.163) nakama – rezultātu rāda nākamajai nedēļai (?tned=1)."""
    e = _html.escape
    prm = {"tadd": int(add_pid), **({"tdrop": int(drop_pid)} if drop_pid is not None else {}), **({"tned": 1} if nakama else {})}
    q = "&".join(f"{k_}={v_}" for k_, v_ in prm.items())
    href = iekseja_saite("my-team", **prm)
    return (f'<a class="nav-a fn-try" data-nav="u:my-team?{e(q)}" href="{e(href)}" target="_blank" rel="noopener" '
            f'title="Try this change here – nothing changes in your league">TRY</a>')


def _fan_try_saite(cls, param, pid, teksts, virsraksts):
    """(v1.1.104) Maza saite tabulā: DROP (?tdrop=) vai TRY × (?tnon= – noņem uz laiku pievienoto)."""
    e = _html.escape
    href = iekseja_saite("my-team", **{param: int(pid)})
    return (f'<a class="nav-a {cls}" data-nav="u:my-team?{param}={int(pid)}" href="{e(href)}" target="_blank" rel="noopener" '
            f'title="{e(virsraksts)}">{e(teksts)}</a>')


def _fan_try_no_adreses(rindas):
    """?tadd / ?tdrop → Try izvēles (fan_try_in / fan_try_out). Bez tdrop izmet spēlētāju ar mazāko prognozi (ne vārtsargu, ne IR vietā)."""
    prm = nav_mirkla("tadd", "tdrop", "tnon", "tned")                   # (v1.1.161) no saites tajā pašā cilnē vai adreses
    if prm.get("tned") == "1":                                          # (v1.1.163) gājiens nākamajai nedēļai
        st.session_state["fan_k_ned"] = "Next week"
    ta, td, tn = prm.get("tadd", ""), prm.get("tdrop", ""), prm.get("tnon", "")
    ina, ara = list(st.session_state.get("fan_try_in") or []), list(st.session_state.get("fan_try_out") or [])
    if tn.isdigit():                                                    # TRY × – noņem uz laiku pievienoto
        st.session_state["fan_try_in"] = [x for x in ina if x != int(tn)]
        return
    if not ta.isdigit():
        if td.isdigit() and int(td) not in ara:                         # DROP tabulā – izmet bez aizvietotāja
            st.session_state["fan_try_out"] = ara + [int(td)]
        return
    a_ = int(ta)
    if a_ not in ina and a_ not in {r["pid"] for r in rindas}:
        ina.append(a_)
    vietas = fan_mans_sastavs()[1]
    kopa = [r for r in rindas if r["pid"] not in ara]
    limits = sum(v for k_, v in vietas.items() if k_ != "IR")          # sastāva vietas (bez IR)
    nob = 0 if st.session_state.get("fan_k_ned", "This week") == "This week" else 1
    jr_ = (fan_sastava_rindas([a_]) or [None])[0]
    if not td.isdigit() and jr_ is not None and jr_["varts"]:           # (v1.1.161) vārtsargu limits (ESPN parasti 4) – izmet vārtsargu
        lim_v, vm_ = _fan_vartsarga_izmest(kopa, fan_optimizet(kopa, vietas, nob), 99.0)
        td = str(vm_["pid"]) if lim_v and vm_ else ""
    if td.isdigit():
        d_ = int(td)
    elif not limits or not _fan_pilns(kopa, vietas, len(ina) - 1):       # (v1.1.156) arī, ja kādu var pārcelt uz IR
        d_ = None                                                       # sastāvā vēl ir brīva vieta – nevienu neizmet
    else:
        rz = fan_optimizet(kopa + [dict(r, jauns=True) for r in fan_sastava_rindas([x for x in ina if x != a_])], vietas, nob)
        iz_ = {x["pid"] for x in _fan_uz_ir(kopa, vietas)}
        _fx = float(jr_["fp"]) if jr_ is not None else 99.0
        m_ = next((x for x in (_fan_izmetamais(kopa, rz, _fx, iz_), _fan_izmetamais(kopa, rz, 99.0, iz_),
                               _fan_izmetamais(kopa, rz, 99.0, iz_, sargat=False)) if x), None)
        d_ = m_["pid"] if m_ else None
    if d_ is not None and d_ not in ara:
        ara.append(d_)
    st.session_state["fan_try_in"], st.session_state["fan_try_out"] = ina, ara
    st.session_state["_fan_try_rit"] = str(time.time_ns())              # (v1.1.160) pēc TRY lapa aizritina līdz rezultātam (navigacija.py tryRit)


def _fan_try_atiestatit():
    st.session_state["fan_try_in"], st.session_state["fan_try_out"] = [], []


def _fan_try_parsl():
    """(v1.1.149) Rīkjoslas poga "Try changes": atver / aizver paneli (aizverot – izmaiņas atiestata)."""
    if st.session_state.get("_fan_try_atv") or st.session_state.get("fan_try_in") or st.session_state.get("fan_try_out"):
        st.session_state["_fan_try_atv"] = False
        _fan_try_atiestatit()
    else:
        st.session_state["_fan_try_atv"] = True


def _fan_sinh_statuss():
    """(v1.1.149) Rīkjoslas statuss: kad sastāvs nolasīts no platformas + glabāšanas statuss."""
    e = _html.escape
    ie = fan_iest()
    d = fan_liga() if fan_ir_platforma(ie.get("avots")) else None
    h = ""
    if d:
        try:
            _t = pd.Timestamp(d.get("ielade")).tz_convert(da.LV_TZ)
            pn = e(fan_platformas_nos(ie.get("avots")))
            h = (f'<span class="fn-mt-s" title="Your roster is read from {pn} – changes there show up here within 2 minutes or right away with Refresh">'
                 f'<i></i>{pn} {_t:%H:%M}</span>')
        except Exception:
            h = ""
    z = fan_sinh_zime()
    z = z.replace('class="fn-sz s"', 'class="fn-mt-s"').replace('class="fn-sz k"', 'class="fn-mt-s k"').replace('class="fn-sz l"', 'class="fn-mt-s l"')
    return f'{h}{" · " if h else ""}{z}'


def _fan_try_paturet(ids):
    """Tikai sastāvam, kas ievadīts ar roku: izmaiņas saglabā sastāvā."""
    fan_saglabat(avots="manual", manual=[int(x) for x in ids], manual_ts=datetime.date.today().isoformat())      # (v1.1.160) + datums
    st.session_state.pop("fan_man_sar", None)
    _fan_try_atiestatit()


def _fan_uzvaras_iespeja(rindas, vietas, nob, rez):
    """(v1.1.160) Uzvaras iespēja (veseli %) šim sastāvam punktu vai kategoriju mačā; None, ja mača nav (roto, bye, pretinieks nav ievadīts)."""
    kat = bool(fan_kategorijas())
    md = fan_maca_dati(nob, kategorijas=kat)
    if md.get("kluda"):
        return None
    rm = fan_maca_rez(rindas, vietas, nob, rez, md)
    return (fan_kat_prognoze(md, rindas, vietas, rm, nob) if kat else fan_punktu_prognoze(md, vietas, rm, nob))["pp"]


def _fan_try_josla(rindas0, vietas, nob, rez, t_in, t_out, avots, rindas=None):
    """Josla "Try changes": ko pievieno / izmet (tikai lapā), salīdzinājums ar īsto sastāvu, Reset, Keep (tikai sastāvam ar roku)."""
    e = _html.escape
    vis = _fan_visi_speletaji(VERSIJA)
    ids0 = [r["pid"] for r in rindas0]
    sav = {r["pid"]: f'{r["name"]} ({r["team"]} · {r["pos"]})' for r in rindas0}
    ar_roku = fan_iest().get("avots") == "manual"
    aktivs = bool(t_in or t_out)
    st.session_state["fan_try_in"] = [k for k in (st.session_state.get("fan_try_in") or []) if k in vis and k not in ids0]
    st.session_state["fan_try_out"] = [k for k in (st.session_state.get("fan_try_out") or []) if k in sav]
    if not (aktivs or st.session_state.get("_fan_try_atv")):          # (v1.1.149) panelis – atver rīkjoslas poga "Try changes"
        return
    with st.container(key="fn_try"):
        with st.container(key="fn_try_p", border=True):
            st.markdown('<div class="fn-try-v">Try changes' + (' <span>active</span>' if aktivs else "")
                        + f'<i class="fn-try-rit" data-n="{e(st.session_state.get("_fan_try_rit") or "")}"></i></div>', unsafe_allow_html=True)
            st.markdown('<div class="fn-piez" style="margin:0 0 8px">Add or drop players to see how your week changes. '
                        + ("This happens only on this page – press <b>Keep</b> to save it to your roster." if ar_roku else
                           "This happens only on this page – nothing changes in your league.") + '</div>', unsafe_allow_html=True)
            _fan_mekl_dati_lapa()                                       # (v1.1.153) datu iframe ārpus kolonnām – Add / Drop vienā augstumā
            c = st.columns(2, gap="small")
            with c[0]:
                fan_mekl_lauks("fan_try_in", "Search players to add", izsl=ids0, virsraksts="Add")          # (v1.1.111)
            with c[1]:
                fan_mekl_lauks("fan_try_out", "Search your roster", tikai=ids0, virsraksts="Drop")
            if aktivs:
                r0 = fan_optimizet(rindas0, vietas, nob)
                dp, ds = rez["proj"] - r0["proj"], rez["starti"] - r0["starti"]
                kr = lambda v, f_: f'<b style="color:{"#34d399" if v > 0 else ("#f87171" if v < 0 else "var(--d-d)")}">{f_.format(v)}</b>'  # noqa: E731
                uz0, uz1 = (_fan_uzvaras_iespeja(rindas0, vietas, nob, r0), _fan_uzvaras_iespeja(rindas, vietas, nob, rez)) if rindas is not None else (None, None)
                uzv = f'Win chance <b>{uz0}% → {uz1}%</b> {kr(uz1 - uz0, "{:+d}%")} · ' if uz0 is not None and uz1 is not None else ""      # (v1.1.160)
                st.markdown(f'<div class="fn-try-r">{uzv}{fan_t("Projected points")} <b>{r0["proj"]:.1f} → {rez["proj"]:.1f}</b> {kr(dp, "{:+.1f}")} · '
                            f'Usable starts <b>{r0["starti"]} → {rez["starti"]}</b> {kr(ds, "{:+d}")} · '
                            f'Open slots <b>{sum(r0["brivas"].values())} → {sum(rez["brivas"].values())}</b></div>', unsafe_allow_html=True)
                with st.container(horizontal=True, gap="small"):
                    st.button("Reset", key="fan_try_reset", on_click=_fan_try_atiestatit, icon=":material/restart_alt:")
                    if ar_roku:
                        jauns = [p_ for p_ in ids0 if p_ not in t_out] + t_in
                        st.button("Keep – save to my roster", key="fan_try_keep", type="primary", on_click=_fan_try_paturet, args=(jauns,),
                                  icon=":material/check:")


def _fan_maca_kat(nobide=0):
    """Kategoriju līgas mača dati gājienu vērtēšanai vai None."""
    if not fan_kategorijas():
        return None
    md = fan_maca_dati(nobide, kategorijas=True)
    return None if md.get("kluda") else md


def _fan_gajiens_tx(x, lapa="my-team"):
    """(virsraksts, apakšrinda) vienam gājienam."""
    e = _html.escape
    r, m, ir = x["r"], x["drop"], x["ir"]
    t = f'Add {fan_karte_saite(r.player_id, r.name, lapa)}' + (f', drop {fan_karte_saite(m["pid"], m["name"], lapa)}' if m else "")
    wv = {int(r.player_id): x["wv"]} if x.get("wv") else {}
    t += _fan_waiver_birka(r.player_id, wv)
    sp = f'{e(r.team)} · {e(FAN_POZ.get(r.pos, r.pos))} · {x["sp"]} start{"s" if x["sp"] != 1 else ""}'
    if x.get("wv"):
        sp += f' · claim now, joins {DN_EN[x["wv"].weekday()]}'
    if ir:
        sp += f' · no drop needed – {e(ir["name"].split(" ", 1)[-1])} to IR'
    return t, sp + _fan_rost_t(m)


def _fan_gajiens_html(x, nakama=False):
    t, sp = _fan_gajiens_tx(x)
    v = f'+{x["dp"]:.0f}%<i>win chance</i>' if x["dp"] is not None else f'+{x["ieg"]:.1f}'
    kc = ""
    if x["kat"]:
        def _f(k, dv):
            a_ = f"{abs(dv):.1f}" if abs(dv) < 3 else f"{abs(dv):.0f}"
            return f'<i class="{"m" if dv < 0 else ""}">{"−" if dv < 0 else "+"}{a_} {_html.escape(FAN_KAT.get(k, k))}</i>'
        kc = '<div class="fn-kc">' + "".join(_f(k, dv) for k, dv in x["kat"]) + "</div>"
    return (f'<div class="fn-bm"><span class="v">{v}</span><div class="tx"><b>{t}</b><small>{sp}</small>{kc}</div>'
            f'{fan_try_poga(x["r"].player_id, x["drop"]["pid"] if x["drop"] else None, nakama)}</div>')


def _fan_kludas_kartite():
    """(v1.1.160) Līga ir iestatīta, bet to nevar nolasīt: paskaidrojums + "Try again". True – pietiek ar kartīti (kļūda ir uz laiku);
    False – zemāk vajag arī iestatīšanu (līga slēgta, nav atrasta vai komandas tajā vairs nav)."""
    e = _html.escape
    ie = fan_iest()
    if not fan_ir_platforma(ie.get("avots")) or not _fan_iest_pabeigts(ie):
        return False
    d, pn = fan_liga_ielasit(ie["avots"], str(ie["liga"]["id"])), fan_platformas_nos(ie.get("avots"))
    kl = d.get("kluda")
    uz_laiku = bool(kl) and kl not in FAN_PASTAVIGAS_KL
    v, t = {"private": (f"{pn} says this league is private", 'Make it viewable again (League → Settings → Basic settings → "Make league viewable to public" → Yes), then try again.'),
            "notfound": ("League not found", f"It may have been deleted in {pn}, or a new season has a new League ID – connect it again below."),
            "empty": ("The league has no teams", "Check the League ID below."),
            None: ("Your team is no longer in this league", "Pick your team again below.")}.get(
        kl, (f"{pn} is not answering right now", "Your league, team and settings are safe – this page comes back as soon as it answers. Usually it takes a minute or two."))
    with st.container(horizontal=True, gap="small", key="fn_mc_kl", vertical_alignment="center"):
        st.markdown(f'<div class="fn-mc-t"><b>⚠ {e(v)}</b><small>{e(t)}</small></div>', unsafe_allow_html=True)
        st.button("Try again", key="fan_liga_velreiz", on_click=_fan_liga_atjaunot, icon=":material/refresh:", type="primary")
    return uz_laiku


def fan_pirms_drafta():
    """(v1.1.160) Pieslēgtā līga vēl nav draftējusi – visām komandām sastāvi ir tukši, tāpēc nav ko rēķināt un ieteikt."""
    d = fan_liga() if fan_ir_platforma(fan_iest().get("avots")) else None
    return bool(d) and not any(t["sastavs"] for t in d["komandas"])


def lapa_fan_komanda():
    """(v1.1.149) My team: līgas kartīte (pārslēgs) + rīkjosla (nedēļa, Refresh, Scoring, Try changes, Team settings) →
    mačs (tablo + starti / punkti pa dienām) → sastāvs pa dienām → Action feed (šī līga) + Best moves."""
    e = _html.escape
    fan_galva("My team", "Who actually fits your lineup each day – open slots, bench games and the best adds for your league.", ligas=False, iestatisana=True)
    fan_karte_no_adreses()
    ms = fan_mans_sastavs()
    if ms is None:                                                      # (v1.1.145) iestatīšana ir atvērta augšā – bez lieka bloka
        fan_ligu_parslegs()
        if _fan_kludas_kartite():                                       # (v1.1.160) līga ir iestatīta, bet platforma neatbild
            return
        fan_iestatisana(atverts=True)
        return
    rindas, vietas, avots = ms
    if st.session_state.get("_lapa_iepr") != "my-team":          # (v1.1.103) ienākot no citas lapas – Try notīrīts
        _fan_try_atiestatit()
        st.session_state["_fan_try_atv"] = False
        st.session_state["_fan_iest_atv"] = False                    # (v1.1.155) Team settings aizveras, aizejot no lapas
        st.session_state.pop("_fan_ren", None)
    _fan_try_no_adreses(rindas)
    rindas0 = rindas
    ids0 = {r["pid"] for r in rindas0}
    t_in = [p_ for p_ in (st.session_state.get("fan_try_in") or []) if p_ not in ids0]
    t_out = [p_ for p_ in (st.session_state.get("fan_try_out") or []) if p_ in ids0]
    if t_in or t_out:
        rindas = [r for r in rindas0 if r["pid"] not in t_out] + [dict(r, jauns=True, no_d=fan_no_dienas(r["pid"], fan_waivers())) for r in fan_sastava_rindas(t_in)]
    ie = fan_iest()
    plat = fan_ir_platforma(ie.get("avots")) and bool(fan_liga())
    try_on = bool(t_in or t_out or st.session_state.get("_fan_try_atv"))
    iest_atv = bool(st.session_state.get("_fan_iest_atv"))
    # (v1.1.151, H2) viena josla: līgas kartīte (ar sinhronizācijas statusu) + nedēļa, Try changes, ikonas Refresh / Scoring / Team settings
    with st.container(horizontal=True, gap="small", key="fn_mt_hd", vertical_alignment="center"):
        fan_ligu_parslegs(sinh=_fan_sinh_statuss())
        with st.container(horizontal=True, gap="small", key="fn_mt_tb", vertical_alignment="center", width="content"):
            nob = 0 if izvele("", ["This week", "Next week"], default="This week", key="fan_k_ned") == "This week" else 1
            st.button("Try changes", key="fan_try_btn", on_click=_fan_try_parsl, icon=":material/science:", type="primary" if try_on else "secondary",
                      help="Add or drop players to see how your week changes – nothing changes in your league")
            if plat:
                st.button("Refresh", key="fan_liga_atj", on_click=_fan_liga_atjaunot, icon=":material/refresh:",
                          help=f"Refresh – load your roster, lineup and matchup from {fan_platformas_nos(ie.get('avots'))} again now")
            with st.container(key="fn_popi", horizontal=True, gap="small", width="content"):
                fan_punktu_poga()
            st.button("Team settings", key="fan_iest_mainit", on_click=_fan_iest_aizvert if iest_atv else _fan_iest_atvert,
                      icon=":material/settings:", type="primary" if iest_atv else "secondary",
                      help="Team settings – league, your team, roster, lineup slots and the FP/G period")
    fan_iestatisana()
    if fan_mans_sastavs() is None:
        return
    if fan_pirms_drafta():
        st.markdown(f'<div class="fn-mc-t fn-mc-k"><b>Your league has not drafted yet</b><small>All rosters in {e(fan_platformas_nos(ie.get("avots")))} are still '
                    'empty. Your lineup, matchup and best moves appear here right after the draft – nothing else to set up.</small></div>', unsafe_allow_html=True)
        return
    rez = fan_optimizet(rindas, vietas, nob)
    ned = rez["ned"]
    _fan_try_josla(rindas0, vietas, nob, rez, t_in, t_out, avots, rindas)
    rez_m = fan_maca_rez(rindas, vietas, nob, rez)                       # (v1.1.160) visam mačam (parasti = nedēļa)
    aizn = fan_ligas_aiznemtie()
    kand = fan_brivie_kandidati(aizn)
    if not kand.empty:                                                  # (v1.1.103) bez paša sastāva (arī Try pievienotajiem)
        kand = kand[~kand["player_id"].isin([r["pid"] for r in rindas] + t_out)]
    viet = fan_ligas_vieta(nob)
    brivas = rez["brivas"]
    # (v1.1.151, L3) feed šai līgai: telefonā steidzamais – josla augšā; datorā – labā kolonna (pielīp, ritinot)
    o_af = None
    if nob == 0 and not (t_in or t_out):
        L_, i_ = fan_ligas()
        o_af = _fan_ligas_kopsavilkums(i_, _fan_liga_snap(ie))
        josla = fan_action_feed_html([o_af], _fan_pirma_spele(), viena=True, tikai={"now", "puck"}, virsr=False)
        if josla:
            st.markdown(f'<div class="fn-nowstrip">{josla}</div>', unsafe_allow_html=True)
    k_l, k_r = st.columns([2.45, 1], gap="medium")
    with k_l:
        if plat and nob == 0:
            _fan_maca_fragments(rindas, vietas, rez, nob, kand)
        else:
            fan_maca_bloks(rindas, vietas, rez, nob, kand)                                              # mačs: tablo + pa dienām

        # sastāvs pa dienām
        sod = ned["sodien"]

        forma = fan_forma()

        def _brid(r):                                                   # spēlē šovakar, bet ESPN uz soliņa
            return nob == 0 and r.get("slots") == "BE" and rez["sunas"].get(r["pid"], {}).get(sod, ("",))[0] == "S"

        def sp(r):
            rr = {"player_id": r["pid"], "name": r["name"], "team": r["team"], "pos": {"LW": "L", "RW": "R"}.get(r["pos"], r["pos"]),
                  "status": r["statuss"], "rostered": np.nan}
            h = fan_speletajs_suna(rr, "my-team", ar_rost=False) if not r["varts"] else (
                f'<div class="fn-pc">{fan_foto(r["pid"], r["team"])}<div class="fn-nm"><div class="fn-nr"><b>{fan_vartsarga_saite(r["pid"], r["name"], "my-team")}</b>{fan_statuss_html(r["statuss"])}</div>'
                f'<small>{fan_logo(r["team"])}{e(r["team"])} · G</small></div></div>')
            if r["pid"] in t_in:                                         # (v1.1.103) uz laiku pievienotais; (v1.1.104) TRY × noņem
                h = h.replace("</b>", "</b>" + _fan_try_saite("fn-try-z", "tnon", r["pid"], "TRY", "Remove this tried player"), 1)
            elif r.get("slots") != "IR" and not r.get("lidz_d"):          # (v1.1.104) DROP – izmēģina bez šī spēlētāja
                h = h.replace("</b>", "</b>" + _fan_try_saite("fn-drop", "tdrop", r["pid"], "DROP", "Try your week without this player"), 1)
            if forma.get(r["pid"]) and not r["out"]:                       # (v1.1.156) forma – ne vairāk kā viena birka
                h = h.replace("</small>", forma[r["pid"]] + "</small>", 1)
            return h

        def slot(r):
            sl = r.get("slots")
            if r.get("lidz_d"):                                          # (v1.1.161) platformā jau izmests / pievienots pēc šodienas pirmās spēles
                return '<span class="fn-sl ir" title="You dropped him – he counts only until the end of today">DROP</span>'
            if r.get("no_d") and r["pid"] not in t_in:
                d_ = _fan_spelu_diena_no(r["no_d"]) or r["no_d"]          # (v1.1.168) pirmā diena ar spēlēm, ne vienkārši rītdiena
                return f'<span class="fn-sl t" title="You added him after today\'s games started – he can play from {DN_EN[d_.weekday()]} {d_.day}">NEW</span>'
            if not sl:
                return '<span class="fn-sl t">NEW</span>' if r["pid"] in t_in else ""
            sl_t = {"BE": "BN"}.get(sl, sl)
            return f'<span class="fn-sl{" bn" if sl == "BE" else (" ir" if sl == "IR" else "")}{" w" if _brid(r) else ""}">{e(sl_t)}</span>'
        if plat:
            kol = [("Player", sp, "l"), (fan_platformas_nos(ie.get("avots")), slot, "c"), ("FP/G", lambda r: fan_sk(r["fp"]), "fp")]
        else:
            kol = [("Player", sp, "l"), ("Slots", lambda r: e("/".join(k for k in ["C", "LW", "RW", "D", "G"] if k in r["elig"])), "c"),
                   ("FP/G", lambda r: fan_sk(r["fp"]), "fp")]
        for d in ned["dienas"]:
            kol.append((f"{DN_EN[d.weekday()]} {d.day}" + (" ●" if d in ned["vieglas"] else ""),
                        (lambda d_: lambda r: _fan_suna_html(*rez["sunas"][r["pid"]].get(d_, ("", "")), d_, ned, r))(d), "c" + (" sd" if d == sod else "")))
        kol += [("Proj", lambda r: fan_sk(rez["proj_sp"].get(r["pid"], 0), "{:.1f}"), "b")]
        rk = sorted(rindas, key=lambda r: (r["varts"], -rez["proj_sp"].get(r["pid"], 0), -r["fp"]))
        tab = fan_tabula(rk, kol, rklase=lambda r: "fn-hl" if _brid(r) else ("fn-tr-t" if r["pid"] in t_in else ""))
        sunas_br = []
        for d in ned["dienas"]:
            if brivas.get(d):
                sunas_br.append('<td class="c"><span class="fn-pl o">' + str(brivas[d]) + '</span></td>')
            else:
                sunas_br.append('<td class="c">' + ("0" if d in brivas else "") + '</td>')
        brivas_rinda = ('<tr class="fn-br"><td class="c0"><b style="color:#fbbf24">Open slots</b></td><td></td><td></td>' + "".join(sunas_br)
                        + "<td></td></tr>")
        tab = tab.replace("</tbody>", brivas_rinda + "</tbody>")
        per_t = {"s": "Season", "l30": "Last 30 days", "l14": "Last 14 days"}.get(ie.get("fp_per"), "Projected")      # (v1.1.156) no kura perioda ir vērtība
        tab = _re_af.sub(r'(<th class="fp">.*?)</th>', lambda m_: m_.group(1) + f'<span class="fn-per">{per_t}</span></th>', tab, count=1, flags=_re_af.S)
        n_br = sum(brivas.values())
        kop_t = [_fan_dsk(len(rindas), "player"),
                 f'usable starts <b>{rez["starti"]}</b>/{rez["spele"]}',
                 (f'<b>{rez["soli"]}</b> game{"s" if rez["soli"] != 1 else ""} stuck on the bench' if rez["soli"] else "no games lost to the bench"),
                 f'<b>{n_br}</b> open slots',
                 f'{e(fan_t("Projected points"))} <b>{rez["proj"]:.1f}</b>' + (f' · #{viet[0]} of {viet[1]}' if viet else "")]
        n_out = sum(1 for r in rindas if r["out"])
        if n_out:
            kop_t.append(f'{n_out} injured / IR')
        st.markdown(f'<div class="fn-sec fn-ros-v"><h3>Roster</h3><span>{" · ".join(kop_t)}</span></div>', unsafe_allow_html=True)
        st.markdown(tab, unsafe_allow_html=True)
        st.markdown('<div class="fn-piez"><span class="fn-ro st">BOS</span> starts · <span class="fn-ro bn">BOS</span> bench (no open slot or already locked) · '
                    '<span class="fn-lig"><span class="fn-ro ok">BOS ✓</span> goalie confirmed</span> · '
                    '<span class="fn-lig"><span class="fn-ro lk">BOS ?</span> likely, not confirmed</span> · '
                    '<span class="fn-lig"><span class="fn-ro ns">BOS</span> goalie not expected to start</span> · '
                    '<span class="fn-lig"><span class="fn-ro">BOS<sup>B2B</sup></span> second game in two days</span> · <span class="fn-ro out">BOS</span> injured · ● light night'
                    + (' · <span class="fn-sl bn w">BN</span> plays tonight but sits on your bench' if plat else "") + '. '
                    + fan_t('Best players by FP/G fill their slots first (position → F → UTIL). Goalies start when confirmed or when they start ≥ 50% of games.</div>'),
                    unsafe_allow_html=True)

    # Action feed (šī līga) + Best moves – labajā kolonnā
    c1 = c2 = k_r
    with c1:
        st.markdown('<div class="fn-side"></div>', unsafe_allow_html=True)
        if o_af is not None:
            _fan_af_fragments(o_af, _fan_liga_snap(ie))
        else:
            st.markdown('<div class="fn-sec"><h3>Action feed</h3><span>this league</span></div><div class="fn-tuks">'
                        + ("Shown for this week." if nob else "Shown for your real roster – reset Try changes to see it.") + '</div>',
                        unsafe_allow_html=True)
    with c2:
        # (v1.1.156) viens aprēķins ar Action feed; kategoriju līgā – pēc uzvaras iespējas
        ad = fan_adds_atlikums() if nob == 0 else None
        no_ = fan_pievieno_no() if nob == 0 else None
        # (v1.1.163) papildinājumu šajā mačā vairs nav (vai pievienotais spēlētu tikai nākamajā) – ko darīt tālāk: gājieni nākamajai nedēļai
        beidz = bool(ad and ad.get("atl") == 0)
        sez_b = beidz and (bool(ad.get("sez")) or _fan_adds_sez_nav())      # sezonas limits iztērēts – pievienot vairs nevar vispār
        nak = _fan_adds_atjaunojas() if beidz else ((no_, None) if no_ and no_ > rez_m["ned"]["dienas"][-1] else None)
        velu = bool(nak and nak[0] > fan_nedela(1)["dienas"][-1])      # mačs ilgst vēl arī visu nākamo nedēļu – gājienu nav ko rādīt
        nb_g, rez_g = (1, fan_optimizet(rindas, vietas, 1)) if nak and not velu else (nob, rez)
        if sez_b or velu:
            gaj = []
        elif nak:
            gaj = fan_gajieni(rindas, vietas, fan_maca_rez(rindas, vietas, 1, rez_g), kand, 1, _fan_maca_kat(1))
        else:
            gaj = o_af["gaj"] if o_af is not None and "gaj" in o_af else fan_gajieni(rindas, vietas, rez_m, kand, nob, _fan_maca_kat(nob))
        kt_ = any(x["dp"] is not None for x in gaj)
        h = "".join(_fan_gajiens_html(x, nakama=bool(nak)) for x in gaj)
        apr = ("in your league · " if aizn is not None else "") + (f'+% = your win chance {"this" if nb_g == 0 else "next"} week' if kt_ else
               f'+ = extra projected {"value" if fan_kategorijas() else "points"} {"this" if nb_g == 0 else "next"} week')
        sarg = fan_sargatie(rindas, rez_g) if h and _fan_pilns(rindas, vietas) else []
        nd = ('<div class="fn-nd">Not suggested as drops: ' + ", ".join(f'{e(r["name"])} ({r["rost"]:.0f}% rostered)' for r in sarg) + '</div>') if sarg else ""
        beigti = ""
        if nak:
            n_, dat_ = nak[1], f"{DN_EN[nak[0].weekday()]}, {nak[0]:%b} {nak[0].day}"
            beigti = ((f'You have used all your adds {"in this matchup" if velu else "this week"}. {f"You get {n_} new ones" if n_ else "They reset"} on <b>{dat_}</b>'
                       if beidz else f'This week is closed – a player you add now plays from <b>{dat_}</b>')
                      + (". These adds help you most next week:" if h else "."))
        elif sez_b:
            beigti = "You have used all your adds for this season. You can still set your lineup and use the IR slot – see the Action feed."
        elif beidz and h:
            beigti = "No adds left this week – these are ideas for later."
        elif no_ and h:                                                 # (v1.1.161) diena platformā slēgta – pievienotais spēlē no nākamās
            sp_ = _fan_spelu_diena_no(no_) or no_                         # (v1.1.168) ja pēc tam ir dienas bez spēlēm – pirmā diena ar spēlēm
            beigti = f"Today's games have started – a player you add now can play from {DN_EN[sp_.weekday()]} {sp_.day}{'' if sp_ == no_ else ', the next game day'}."
        tuksa = sez_b or velu                                           # tikai paskaidrojums, bez gājieniem
        beigti = f'<div class="fn-nd{" fn-nd-a" if nak or tuksa else ""}" style="margin-bottom:8px">{beigti}</div>' if beigti else ""
        tuks = "" if tuksa else ('<div class="fn-tuks">' + (f'No add raises your win chance{" next week" if nak else ""}.' if _fan_maca_kat(nb_g) else
                                                             f'No move gains more than 0.5 {"next" if nb_g else "this"} week.') + '</div>')
        apr = "" if tuksa else f'<div class="fn-nd" style="margin:{"-2px" if nak and h else "-4px"} 0 8px">{apr}</div>'
        st.markdown(f'<div class="fn-sec fn-bmh"><h3>{"Next week’s moves" if nak and not velu else "Best moves"}</h3>{fan_adds_html() if nob == 0 else ""}</div>'
                    + (beigti + apr if nak else apr + beigti) + (h or tuks) + nd, unsafe_allow_html=True)


# ---------------------------------------------------------------- (v1.1.131) mačs pret pretinieku (H2H): A tablo + B dienas pret dienu
def _fan_pret_maina():
    """Sastāvs ar roku: pretinieka spēlētāji (meklētājs fan_pret_sar) – saglabā kopā ar nedēļu, kurai tie ievadīti."""
    fan_saglabat(pret=[int(x) for x in st.session_state.get("fan_pret_sar") or []], pret_ned=fan_nedela(0)["dienas"][0].isoformat())


def _fan_pret_rez_maina():
    try:
        a_ = float(st.session_state.get("fan_pret_ra") or 0)
        b_ = float(st.session_state.get("fan_pret_rb") or 0)
    except Exception:
        a_, b_ = 0.0, 0.0
    fan_saglabat(pret_rez=[a_, b_], pret_ned=fan_nedela(0)["dienas"][0].isoformat())


def _fan_pret_nos_maina():
    fan_saglabat(pret_nos=str(st.session_state.get("fan_pret_nos") or "").strip()[:40])


def _fan_pret_atv(v):
    st.session_state["_fan_pret_atv"] = v


def fan_maca_logs(nobide=0):
    """(v1.1.160) (mača periods, garums): kurš platformas mačs attiecas uz nedēļu; garums = (pirmā, pēdējā diena), ja mačs nav tieši šī
    kalendārā nedēļa (piem. divu nedēļu mačs ap All-Star pārtraukumu vai izslēgšanas spēlēs), citādi None."""
    ie = fan_iest()
    d = fan_liga() if fan_ir_platforma(ie.get("avots")) else None
    if not d or not d.get("macu_per"):
        return None, None
    ned = fan_nedela(nobide)
    w = ned["dienas"]
    diena = max(w[0], ned["sodien"]) if nobide == 0 else w[0]
    for per, (a_, b_) in sorted((d.get("periodi") or {}).items()):
        try:
            a_, b_ = datetime.date.fromisoformat(a_), datetime.date.fromisoformat(b_)
        except Exception:
            continue
        if a_ <= diena <= b_:
            return per, (None if (a_, b_) == (w[0], w[-1]) else (a_, b_))
    return d["macu_per"] + nobide, None


def fan_maca_rez(rindas, vietas, nobide, rez, md=None):
    """(v1.1.160) Sastāva prognoze visam mačam: tā pati, kas nedēļai (rez), vai – ja mačs ilgst citādi – pārrēķināta mača garumam."""
    logs = md.get("logs") if md and not md.get("kluda") else fan_maca_logs(nobide)[1]
    return rez if not logs else fan_optimizet(rindas, vietas, nobide, logs)


@st.cache_data(show_spinner=False, ttl=900, max_entries=60)
def _fan_spelu_rez(versija, no, lidz):
    """(v1.1.160) Īstie rādītāji spēlēs no dienas no līdz (neieskaitot) lidz: {(NHL id, diena): {kat: vērtība}}; vārtsargiem – w, so, sv, ga, sa, otl, min, gs."""
    out = {}
    a_, b_ = no.isoformat(), lidz.isoformat()
    sp = da.ielasit_tabulu("speletaji")
    if sp is not None and not sp.empty:
        x = sp[(sp["datums"].astype(str).str[:10] >= a_) & (sp["datums"].astype(str).str[:10] < b_) & (sp["pozicija"] != "G")]
        pp = {}
        va = da.ielasit_tabulu("varti")
        if va is not None and not va.empty:
            v = va[(va["datums"].astype(str).str[:10] >= a_) & (va["datums"].astype(str).str[:10] < b_)]
            for sit, k in (("pp", "ppp"), ("sh", "shp")):
                w = v[v["strength"].astype(str).str.lower() == sit]
                for c in ("scorer_id", "assist1_id", "assist2_id"):
                    for g_, p_ in zip(w["game_id"], pd.to_numeric(w[c], errors="coerce")):
                        if pd.notna(p_):
                            pp[(int(g_), int(p_), k)] = pp.get((int(g_), int(p_), k), 0) + 1
        fo = da.ielasit_tabulu("iemetieni")
        fk = {}
        if fo is not None and not fo.empty:
            f = fo[(fo["datums"].astype(str).str[:10] >= a_) & (fo["datums"].astype(str).str[:10] < b_)]
            fk = {(int(g_), int(p_)): float(n_) for g_, p_, n_ in zip(f["game_id"], f["playerId"], pd.to_numeric(f["fow"], errors="coerce").fillna(0))}
        sk = lambda r, k: float(v_) if pd.notna(v_ := pd.to_numeric(getattr(r, k, 0), errors="coerce")) else 0.0      # noqa: E731
        for r in x.itertuples():
            t_ = da.toi_minutes(r.toi)
            if not t_ or t_ != t_:
                continue
            g_, p_ = int(r.game_id), int(r.playerId)
            out[(p_, datetime.date.fromisoformat(str(r.datums)[:10]))] = {
                "g": sk(r, "goals"), "a": sk(r, "assists"), "pts": sk(r, "goals") + sk(r, "assists"), "pm": sk(r, "plusMinus"), "pim": sk(r, "pim"),
                "ppp": pp.get((g_, p_, "ppp"), 0), "shp": pp.get((g_, p_, "shp"), 0), "sog": sk(r, "sog"), "hit": sk(r, "hits"), "blk": sk(r, "blockedShots"),
                "gwg": 0.0, "fow": fk.get((g_, p_), 0.0), "toi": t_}
    vg = da.ielasit_tabulu("vartsargi")
    if vg is not None and not vg.empty:
        x = _fan_vartsargu_tabula(vg)
        x = x[(x["datums"].astype(str).str[:10] >= a_) & (x["datums"].astype(str).str[:10] < b_) & x["sp"]]
        for r in x.itertuples():
            out[(int(r.playerId), datetime.date.fromisoformat(str(r.datums)[:10]))] = {
                "w": float(r.w_), "so": float(r.so_), "sv": float(r.sv_), "ga": float(r.ga_), "sa": float(r.sa_), "otl": float(r.o_), "min": float(r.tm_), "gs": float(r.st_)}
    return out


def fan_lidz_sim(rindas, vietas):
    """(v1.1.160) Sastāvam, kas ievadīts ar roku: aptuveni, kas šonedēļ jau savākts (īstās spēles līdz vakardienai, labākais sastāvs katrā dienā,
    pašreizējais sastāvs) → {"pts", "kat", "jel", "gs"} tādā pašā formā kā no platformas."""
    ned = fan_nedela(0)
    d0, sod = ned["dienas"][0], ned["sodien"]
    o = {"pts": 0.0, "kat": {}, "jel": {}, "gs": 0}
    if sod <= d0:
        return o
    rz = _fan_vienreiz(("rez", VERSIJA, d0, sod), lambda: _fan_spelu_rez(VERSIJA, d0, sod))
    p, gp = fan_punkti(), fan_gpunkti()
    s_ = dict.fromkeys(("g", "a", "pts", "pm", "pim", "ppp", "shp", "sog", "hit", "blk", "gwg", "fow", "toi", "gpl", "w", "so", "sv", "ga", "sa", "otl", "min", "gs"), 0.0)
    for d in (x for x in ned["dienas"] if x < sod):
        sp = sorted([r for r in rindas if not r["varts"] and (r["pid"], d) in rz and r.get("slots") != "IR" and not r.get("ir_v")], key=lambda r: -r["fp"])
        for pid in _fan_sadale(sp, {k: int(vietas.get(k, 0)) for k in FAN_SLOTU_SECIBA}):
            for k, v in rz[(pid, d)].items():
                s_[k] += v
            s_["gpl"] += 1
        for r in sorted([r for r in rindas if r["varts"] and (r["pid"], d) in rz], key=lambda r: -r["fp"])[:int(vietas.get("G", 0))]:
            for k, v in rz[(r["pid"], d)].items():
                s_[k] += v
    o["pts"] = sum(s_[k] * v for k, v in p.items()) + sum(s_[k] * v for k, v in gp.items())
    if s_["gpl"] or s_["min"]:
        o["kat"] = {k: s_[k] for k in FAN_KAT if k in s_}
        if s_["gpl"]:
            o["kat"]["atoi"] = s_["toi"] / s_["gpl"]
            o["jel"].update({"toi": s_["toi"], "gp": s_["gpl"]})
        if s_["min"]:
            o["kat"]["gaa"], o["kat"]["svp"] = s_["ga"] * 60 / s_["min"], (s_["sv"] / s_["sa"] if s_["sa"] else 0.0)
            o["jel"].update({"gs": s_["gs"], "ga": s_["ga"], "sa": s_["sa"], "min": s_["min"]})
    o["gs"] = int(s_["gs"])
    return o


def fan_maca_dati(nobide=0, kategorijas=False):
    """Mača dati: {"kluda"} vai {"mans", "pret_nos", "pret_rindas", "rez": (mani, pretinieks) | None, "per", "veca_ned", "logs"}.
    ESPN – pretinieks un jau iegūtie punkti no līgas grafika; ar roku – pretinieks ievadīts lapā (iegūtos punktus var ierakstīt)."""
    ie = fan_iest()
    pirmd = fan_nedela(nobide)["dienas"][0]
    if fan_ir_platforma(ie.get("avots")):
        d = fan_liga()
        li = ie.get("liga") or {}
        if not d:
            return {"kluda": "nav"}
        if d.get("tips") and "POINT" not in str(d["tips"]).upper() and not kategorijas:
            return {"kluda": "cat"}
        if not d.get("maci") or not d.get("macu_per"):
            return {"kluda": "grafiks"}
        per, logs = fan_maca_logs(nobide)
        tagad = nobide == 0 or per == d["macu_per"]                 # pašreizējais mačs (divu nedēļu mačam – arī "Next week")
        mm = (d["maci"].get(per) or {}).get(li.get("komanda"))
        if not mm:
            return {"kluda": "bye"}
        kom = {t["id"]: t for t in d["komandas"]}
        t2, t1 = kom.get(mm["pret"]), kom.get(li.get("komanda"))
        if t2 is None:
            return {"kluda": "nav"}
        return {"mans": ie.get("knos") or (t1["nos"] if t1 else "You"), "pret_nos": t2["nos"], "pret_rindas": fan_espn_kom_rindas(t2),
                "rez": (mm["pts"], mm["pret_pts"]) if tagad else None, "per": per, "logs": logs, "tagad": tagad, "veca_ned": False, "espn": True,
                "kat_rez": (mm.get("kat") or {}, mm.get("pret_kat") or {}) if tagad else None,
                "kat_jel": (mm.get("jel") or {}, mm.get("pret_jel") or {}) if tagad else None,
                "wlt": mm.get("wlt") if tagad else None,
                "mans_gs": mm.get("gs") if tagad else None,
                "pret_gs": ((d["maci"].get(per) or {}).get(mm["pret"]) or {}).get("gs") if tagad else None}
    if nobide:
        return {"kluda": "nakama"}
    if fan_kategorijas() and not kategorijas:
        if ie.get("pret"):
            return {"kluda": "cat"}                            # ar roku ievadīts pretinieks ir šīs nedēļas
    pret = [int(x) for x in ie.get("pret") or []]
    if not pret:
        return {"kluda": "tukss"}
    sva = ie.get("pret_ned") == fan_nedela(0)["dienas"][0].isoformat()
    rz = ie.get("pret_rez") if (sva and nobide == 0) else None
    pr_r, ms = fan_sastava_rindas(pret), fan_mans_sastavs()
    # (v1.1.160) kas šonedēļ jau savākts: ierakstītais rezultāts, citādi – aptuveni no spēļu protokoliem (kategorijām – vienmēr)
    a_, b_ = (fan_lidz_sim(ms[0], ms[1]), fan_lidz_sim(pr_r, ms[1])) if ms and sva else ({"pts": 0.0, "kat": {}, "jel": {}, "gs": 0},) * 2
    rok = (float(rz[0]), float(rz[1])) if rz and (rz[0] or rz[1]) else None
    apt = bool(a_["kat"] or b_["kat"])
    return {"mans": "You", "pret_nos": ie.get("pret_nos") or "Opponent", "pret_rindas": pr_r,
            "rez": rok or ((a_["pts"], b_["pts"]) if apt else None), "aptuveni": apt and not rok, "kat_rez": (a_["kat"], b_["kat"]), "kat_jel": (a_["jel"], b_["jel"]),
            "mans_gs": a_["gs"], "pret_gs": b_["gs"], "per": None, "logs": None, "tagad": True,
            "veca_ned": not sva and nobide == 0, "espn": False, "pirmd": pirmd}


def _fan_pret_redaktors():
    """Sastāvs ar roku: pretinieka spēlētāji, nosaukums un (neobligāti) pašreizējais rezultāts."""
    ie = fan_iest()
    vis = _fan_visi_speletaji(VERSIJA)
    if not st.session_state.get("fan_pret_sar") and ie.get("pret"):
        st.session_state["fan_pret_sar"] = [p for p in (ie.get("pret") or []) if p in vis]
    kat = bool(fan_kategorijas())                                   # (v1.1.160) kategoriju līgā punktu lauku nav
    with st.container(key="fn_pret_red"):
        c = st.columns([1.4, 1, 1], gap="small")
        with c[0]:
            st.text_input("Opponent's team name", value=ie.get("pret_nos") or "", key="fan_pret_nos", on_change=_fan_pret_nos_maina,
                          placeholder="Opponent", max_chars=40)
        sva = ie.get("pret_ned") == fan_nedela(0)["dienas"][0].isoformat()
        rz = (ie.get("pret_rez") or [0, 0]) if sva else [0, 0]
        if not kat:                                                 # mīnus arī ir iespējams (vārtsargu ielaistie vārti)
            with c[1]:
                st.number_input("Your points so far", min_value=-999.0, step=0.1, value=float(rz[0] or 0), key="fan_pret_ra", on_change=_fan_pret_rez_maina,
                                format="%.1f")
            with c[2]:
                st.number_input("Opponent's points so far", min_value=-999.0, step=0.1, value=float(rz[1] or 0), key="fan_pret_rb",
                                on_change=_fan_pret_rez_maina, format="%.1f")
        fan_mekl_lauks("fan_pret_sar", "Add opponent's players – type a name or a team (e.g. rangers)", izsl=list(fan_mani_ids()),
                       virsraksts="Opponent's players")
        fan_ielimet("fan_pret_sar", "your opponent's team")                         # (v1.1.135)
        st.markdown('<div class="fn-piez" style="margin-top:6px">' + ("This week so far is estimated from box scores – both current rosters, best lineup each day."
                    if kat else "Points so far – copy them from your league\'s matchup page (optional; without them we estimate them from this week\'s "
                    "box scores). They reset every Monday.") + '</div>', unsafe_allow_html=True)
        st.button("Done", key="fan_pret_gat", on_click=_fan_pret_atv, args=(False,), icon=":material/check:")


FAN_G_DISP = {"w": .250, "so": .049, "sv": 53.5, "ga": 2.34}      # (v1.1.160) dispersija vienā vārtsarga startā (3 sezonas)
FAN_VESELIE = ("g", "a", "pts", "pm", "pim", "ppp", "shp", "sog", "hit", "blk", "gwg", "fow", "w", "so", "sv")      # skaitāmās – te iespējams neizšķirts


def _fan_kat_puse(rindas, rez, likmes, kats):
    """Vienas puses prognoze atlikušajām spēlēm: {"v": {kat: sagaidāmais}, "var": {kat: dispersija}, "eg": vārtsargu starti (šovakar notiekošajam – atlikusī
    daļa), "est": vēl neieskaitītie starti, "sa", "ga", "sv": sagaidāmie metieni / vārti / atvairītie, "v_ga": vārtu dispersija, "n": laukuma spēlētāju
    spēles, "toi": to minūtes}."""
    o = {"v": dict.fromkeys(kats, 0.0), "var": dict.fromkeys(kats, 0.0), "eg": 0.0, "est": sum(p_ for x_ in rez["g_st"].values() for p_ in x_.values()), "sa": 0.0, "ga": 0.0, "sv": 0.0, "v_ga": 0.0, "n": 0.0, "toi": 0.0}
    v, var = o["v"], o["var"]
    for r in rindas:
        lk = likmes.get(r["pid"])
        if not lk:
            continue
        if r["varts"]:
            pp = list(rez["g_exp"].get(r["pid"], {}).values())
            e_, nn = sum(pp), sum(p_ * (1 - p_) for p_ in pp if p_ < 1)      # sagaidāmie starti un to skaita nenoteiktība
            o["eg"] += e_
            for k in ("sa", "ga", "sv"):
                o[k] += e_ * lk[k]
            o["v_ga"] += e_ * FAN_G_DISP["ga"]
            now_ = rez["g_now"].get(r["pid"])                          # (v1.1.168) jau vārtos: uzvara un sausā spēle – pēc rezultāta un atlikušā laika
            e_v = e_ - (rez["g_exp"].get(r["pid"], {}).get(rez["ned"]["sodien"], 0.0) if now_ else 0.0)
            for k in ("w", "so", "sv"):
                if k in v:
                    x_ = now_ if now_ and k != "sv" else None
                    v[k] += (e_v if x_ else e_) * lk[k] + (x_[k] if x_ else 0.0)
                    var[k] += (e_v if x_ else e_) * (FAN_G_DISP["sv"] if k == "sv" else lk[k] * (1 - min(lk[k], 1))) + nn * lk[k] ** 2 + (x_[k] * (1 - x_[k]) if x_ else 0.0)
            continue
        n = sum(rez["sp_d"].get(r["pid"], {}).values())
        if n <= 0:
            continue
        o["n"] += n
        o["toi"] += n * lk.get("atoi", 0.0)
        for k in kats:
            if k in FAN_KAT_VARTS or k == "atoi":
                continue
            x = lk.get(k, 0.0)
            v[k] += n * x
            var[k] += n * (FAN_PM_DISP if k == "pm" else max(x, 0.01) * FAN_PHI.get(k, 1.0))
    return o


@st.cache_resource(show_spinner=False, max_entries=100)
def _fan_kat_izloze(kats):
    """(v1.1.160) Saistītu normālsadalījuma gadījuma skaitļu tabula (4096 × kategorijas) uzvaras iespējai: kategorijas nav neatkarīgas
    (kas uzvar vārtos, biežāk uzvar arī punktos, PPP un +/-). Sēkla nemainīga – tie paši skaitļi katrā aprēķinā."""
    k = np.array([[fan_kor(a, b) for b in kats] for a in kats])
    w, u = np.linalg.eigh(k)
    sakne = u * np.sqrt(np.clip(w, 1e-6, None))
    z = np.random.default_rng(20262027).standard_normal((2048, len(kats)))
    return np.vstack([z, -z]) @ sakne.T


def _fan_kat_uzvara(rinda):
    """(v1.1.160) Iespēja uzvarēt vairāk kategoriju nekā pretinieks (neizšķirts – puse) no [(kat, iespēja, izkliede)]."""
    from statistics import NormalDist
    if not rinda:
        return 0.5
    x = _fan_kat_izloze(tuple(k for k, _p, _s in rinda))
    z = np.array([NormalDist().inv_cdf(min(0.999, max(0.001, p_))) for _k, p_, _s in rinda])
    rob = np.array([0.5 / max(s_, 0.5) if k in FAN_VESELIE else 0.0 for k, _p, s_ in rinda])      # skaitāmajām: starpība < 0.5 = neizšķirts
    d = x + z
    r = (d > rob).sum(axis=1) - (d < -rob).sum(axis=1)
    return float((r > 0).mean() + 0.5 * (r == 0).mean())


def fan_kat_prognoze(md, rindas, vietas, rez, nobide=0, r2=None, lk=None):
    """(v1.1.145) Kategoriju mača prognoze (kopīga My team un Overview): rinda [(kat, mani, pretinieks, iespēja)], pp – uzvaras %,
    ex – sagaidāmās uzvarētās kategorijas, n, r2 (pretinieka optimizācija), egy / ego – vārtsargu starti.
    (v1.1.160) GAA, SV% un ATOI – no izejas skaitļiem (vārti, metieni, minūtes līdz šim + sagaidāmie), nevis pēc pagājušo dienu skaita."""
    import math
    ned = rez["ned"]
    kats = fan_kategorijas() or list(FAN_KAT_NOKL)
    r2 = r2 or fan_optimizet(md["pret_rindas"], vietas, nobide, ned.get("logs"))
    lk = lk or fan_kat_likmes()
    y, o = _fan_kat_puse(rindas, rez, lk, kats), _fan_kat_puse(md["pret_rindas"], r2, lk, kats)
    cur_y, cur_o = md.get("kat_rez") or ({}, {})
    jel_y, jel_o = md.get("kat_jel") or ({}, {})
    f_ = (len(ned["dienas"]) - len(rez["dienas"])) / len(ned["dienas"]) if md.get("tagad", nobide == 0) else 0.0      # pagājusī mača daļa (rezervei)
    Phi = lambda z: 0.5 * (1 + math.erf(z / math.sqrt(2)))         # noqa: E731
    gm = fan_gs_min(rindas, rez)
    mn = gm["min"] if gm else 0
    iz_y = _fan_gs_izdosies(rez, gm["jau"], mn) if mn else 1.0
    iz_o = _fan_gs_izdosies(r2, _fan_gs_jau(md["pret_rindas"], ned, md.get("pret_gs")), mn) if mn else 1.0

    def _gaa(h, cur, jel, gs):
        """(GAA, dispersija) mača beigās vai (None, 0)."""
        if jel.get("min"):
            ga0, m0 = jel["ga"], jel["min"]
        elif cur.get("gaa") is not None and gs:
            ga0, m0 = cur["gaa"] * gs, gs * 60.0
        elif cur.get("gaa") is not None and f_ > 0:                # izejas skaitļu nav – pēc pagājušās mača daļas
            m0 = max(1.0, h["eg"]) * 60 * f_ / max(1 - f_, 0.15)
            ga0 = cur["gaa"] * m0 / 60
        else:
            ga0 = m0 = 0.0
        m = m0 + h["eg"] * 60
        return ((ga0 + h["ga"]) * 60 / m, h["v_ga"] * (60 / m) ** 2 + (0.15 * h["eg"] * 60 / m) ** 2) if m > 15 else (None, 0.0)

    def _svp(h, cur, jel, gs):
        if jel.get("sa"):
            sa0, ga0 = jel["sa"], jel["ga"]
        elif cur.get("svp") is not None and (gs or f_ > 0):
            sa0 = 28.0 * (gs or max(1.0, h["eg"]) * f_ / max(1 - f_, 0.15))
            ga0 = sa0 * (1 - cur["svp"])
        else:
            sa0 = ga0 = 0.0
        sa = sa0 + h["sa"]
        return (1 - (ga0 + h["ga"]) / sa, 0.09 * h["sa"] / sa ** 2 + (0.005 * h["sa"] / sa) ** 2) if sa > 5 else (None, 0.0)

    def _atoi(h, cur, jel):
        if jel.get("gp"):
            t0, g0 = jel["toi"], jel["gp"]
        elif cur.get("atoi") is not None and f_ > 0:
            g0 = max(1.0, h["n"]) * f_ / max(1 - f_, 0.15)
            t0 = cur["atoi"] * g0
        else:
            t0 = g0 = 0.0
        g = g0 + h["n"]
        return ((t0 + h["toi"]) / g, h["n"] * FAN_TOI_DISP / g ** 2 + 0.3 * (h["n"] / g) ** 2) if g > 0.5 else (None, 0.0)
    rinda, izk = [], []
    for k in kats:
        if k in ("gaa", "svp", "atoi"):
            if k == "atoi":
                (py_, v1), (po_, v2) = _atoi(y, cur_y, jel_y), _atoi(o, cur_o, jel_o)
            else:
                f = _gaa if k == "gaa" else _svp
                (py_, v1), (po_, v2) = f(y, cur_y, jel_y, md.get("mans_gs")), f(o, cur_o, jel_o, md.get("pret_gs"))
            if py_ is None and po_ is None:
                p_ = 0.5
            elif py_ is None:
                p_ = 0.1
            elif po_ is None:
                p_ = 0.9
            else:
                p_ = Phi((po_ - py_ if k == "gaa" else py_ - po_) / max(math.sqrt(v1 + v2), 1e-4))
            if mn and k != "atoi":                             # (v1.1.159) bez vārtsargu startu minimuma GAA / SV% neskaitās
                p_ = iz_y * iz_o * p_ + iz_y * (1 - iz_o) + 0.5 * (1 - iz_y) * (1 - iz_o)
            izk.append(1.0)
        else:
            py_ = y["v"][k] + cur_y.get(k, 0.0)
            po_ = o["v"][k] + cur_o.get(k, 0.0)
            sd = math.sqrt(FAN_DISP_K * (y["var"][k] + o["var"][k]) + 0.02)
            p_ = Phi((py_ - po_) / sd)
            izk.append(sd)
        rinda.append((k, py_, po_, min(0.99, max(0.01, p_))))
    p_uzv = _fan_kat_uzvara([(x[0], x[3], s_) for x, s_ in zip(rinda, izk)])
    pp = round(min(0.99, max(0.01, p_uzv)) * 100)
    ex = sum(x[3] for x in rinda)
    return {"rinda": rinda, "p": p_uzv, "pp": pp, "ex": ex, "n": len(rinda), "r2": r2, "egy": y["est"], "ego": o["est"], "kats": kats}


def fan_maca_kat_bloks(md, rindas, vietas, rez, nobide, kand):
    """(v1.1.133) Kategoriju līgas mačs: A – prognozētais kategoriju rezultāts un uzvaras iespēja; B – katra kategorija (tu / pretinieks / iespēja)."""
    import math
    e = _html.escape
    kp_ = fan_kat_prognoze(md, rindas, vietas, rez, nobide)
    rinda, pp, ex, n, r2, egy, ego, kats = (kp_[k_] for k_ in ("rinda", "pp", "ex", "n", "r2", "egy", "ego", "kats"))
    ned = rez["ned"]
    br = {d: c for d, c in rez["brivas"].items() if c > 0}
    br_t = " · ".join(f"{DN_EN[d.weekday()]} {c}" for d, c in br.items())
    tuvas = [FAN_KAT[k] for k, _a, _b, p_ in sorted(rinda, key=lambda x: abs(x[3] - 0.5)) if 0.35 <= p_ <= 0.65][:4]
    nos_y = md["mans"] if md.get("espn") else "You"
    virs = (f'Matchup {md["per"]} · ' if md.get("per") else "Matchup · ") + \
        f'{_fan_dat_no_lidz(ned)} · categories'

    def fmt(k, x):
        if x is None:
            return "–"
        if k == "atoi":
            return f"{int(round(x * 60)) // 60}:{int(round(x * 60)) % 60:02d}"
        return f"{x:.2f}" if k == "gaa" else (f"{x:.3f}".lstrip("0") if k == "svp" else f"{round(x, 1) + 0.0:.1f}")      # + 0.0 – bez "-0.0"
    h = ""
    for k, a_, b_, p_ in rinda:                                   # (v1.1.151, C1) virves vilkšana: josla uz vadošās puses
        kl = "g" if p_ >= 0.55 else ("r" if p_ < 0.45 else "y")
        w_ = abs(p_ - 0.5) * 100
        poz, kl_p = (f"left:50%;width:{w_:.0f}%", "lb") if p_ >= 0.5 else (f"right:50%;width:{w_:.0f}%", "kr")      # (v1.1.163) pie vidus līnijas – taisna mala
        h += (f'<div class="fn-tug"><div class="c"><b>{FAN_KAT[k]}</b><small>{e(FAN_KAT_NOS[k])}</small></div>'
              f'<div class="v{" tt" if p_ > 0.5 else ""}">{fmt(k, a_)}</div><div class="tr"><i class="{kl} {kl_p}" style="{poz}"></i></div>'
              f'<div class="v{" tt" if p_ < 0.5 else ""}">{fmt(k, b_)}</div><div class="p {kl}">{p_ * 100:.0f}%</div></div>')
    pad = ""
    if br:                                                       # (v1.1.159) vārdi – tikai Best moves (viens saraksts)
        pad = (f'<div class="fn-mc-tip">💡 You have <b>{sum(br.values())}</b> open slots – more games mean more of every counting category. '
               + ((_fan_adds_nav() if nobide == 0 else "") or 'See Best moves for the adds that raise your win chance most.') + '</div>')
    zim = ('<span class="fn-mc-c y">Swing: ' + e(", ".join(tuvas)) + '</span>') if tuvas else ""
    st.markdown(
        f'<div class="fn-mc2"><div class="fn-mc-l">{e(virs)}</div>'
        + _fan_tablo(nos_y, f'{_fan_dsk(rez["starti"], "game")} left · {egy:.1f} goalie starts', md["pret_nos"], f'{_fan_dsk(r2["starti"], "game")} left · {ego:.1f} goalie starts',
                     f'<span class="{"g" if ex >= n - ex else ""}">{ex:.1f}</span><i>–</i><span class="{"g" if n - ex > ex else ""}">{n - ex:.1f}</span>',
                     f'expected categories won · leading {sum(1 for x in rinda if x[3] > 0.5)} of {n}')
        + f'<div class="fn-mc-ch"><span class="fn-mc-c"><b class="{"g" if pp >= 55 else ("r" if pp < 45 else "y")}">{pp}%</b> win chance</span>'
        f'<span class="fn-mc-c">Open slots left <b>{sum(br.values())}</b>{" (" + e(br_t) + ")" if br_t else ""}</span>'
        f'{_fan_gs_cips(rindas, rez, f"{egy:.1f}", f"{ego:.1f}")}{zim}</div>'
        f'<div class="fn-tug fn-tug-h"><div>Category</div><div class="v">You</div><div class="tr0">◀ <span>{e(_fan_iss(md["pret_nos"]))}</span><span>them</span> · you ▶</div><div class="v">Them</div><div class="p">Chance</div></div>'
        f'{h}{pad}</div>', unsafe_allow_html=True)
    pn = fan_platformas_nos(fan_iest().get("avots"))
    piez = (f"Categories so far from {pn}" + (" (tonight's games included)" if fan_maca_dzivs() else "") + "; the rest is our projection – each player's per-game numbers × his starts in the best lineup each day, "
            "goalies by start chance (GAA, SV% and ice time: so far and projected combined).") if md.get("espn") else (
        ("This week so far is estimated from box scores (current rosters, best lineup each day); the rest" if md.get("aptuveni") else "The rest of the week")
        + " is our projection – per-game numbers × starts in the best lineup each day, goalies by start chance.")
    if md.get("veca_ned"):
        piez = "⚠ This opponent was entered for an earlier week – update it for this week. " + piez
    st.markdown(f'<div class="fn-piez">{e(piez)}</div>', unsafe_allow_html=True)
    if not md.get("espn"):
        if st.session_state.get("_fan_pret_atv", False):
            _fan_pret_redaktors()
        else:
            st.button("Edit opponent" if not md.get("veca_ned") else "Update opponent for this week", key="fan_pret_mainit",
                      on_click=_fan_pret_atv, args=(True,), icon=":material/edit:")


def _fan_dsk(n, vards):
    """Skaits ar vārdu: 1 game, 2 games."""
    return f'{n} {vards}{"" if n == 1 else "s"}'


def _fan_dat_no_lidz(ned):
    a_, b_ = ned["dienas"][0], ned["dienas"][-1]
    return f"{a_:%b} {a_.day} – " + (f"{b_:%b} " if b_.month != a_.month else "") + str(b_.day)


def _fan_gs_cips(rindas, rez, mani, pret):
    """(v1.1.156) Vārtsargu startu čips; ja līgai ir minimums un tas ir apdraudēts – sarkans."""
    g = fan_gs_min(rindas, rez)
    if not g:
        return f'<span class="fn-mc-c">Goalie starts <b>{mani}</b> vs {pret}</span>'
    jau = f' + {g["jau"]:.0f} so far' if g["jau"] else ""
    return (f'<span class="fn-mc-c{" rr" if g["risks"] else ""}" title="Starts still expected this week, already played and your league minimum">'
            f'Goalie starts <b>{mani}</b> vs {pret}{jau} · min {g["min"]}</span>')


def _fan_iss(t, n=18):
    """(v1.1.161) Nosaukums īsāk – pa veseliem vārdiem ("Magnus's Magnificent Team" → "Magnus's")."""
    t = " ".join(str(t).split())
    if len(t) <= n:
        return t
    v = t[:n + 1].rsplit(" ", 1)[0]
    return v if len(v) <= n else t[:n - 1].rstrip() + "…"


def _fan_iniciali(t):
    v = [x for x in str(t).replace("'s", "").split() if x[:1].isalnum()]
    return ("".join(x[0] for x in v[:2]) or "?").upper()


def _fan_tablo(nos_y, apr_y, nos_o, apr_o, rez_h, apaksa):
    """(v1.1.151, P3/C1) Tablo: komandas ar iniciāļiem (tava – līgas krāsā), liels rezultāts vidū."""
    e = _html.escape
    L_, i_ = fan_ligas()
    kr = fan_ligas_krasa(fan_iest(), i_) if L_ else "#22d3ee"
    return (f'<div class="fn-sb"><div class="tp"><div class="av" style="--k:{kr}">{e(_fan_iniciali(nos_y))}</div><div><b>{e(nos_y)} <em>(you)</em></b><small>{apr_y}</small></div></div>'
            f'<div class="big"><div class="n">{rez_h}</div><small>{apaksa}</small></div>'
            f'<div class="tp r"><div class="av o">{e(_fan_iniciali(nos_o))}</div><div><b>{e(nos_o)}</b><small>{apr_o}</small></div></div></div>')


def _fan_vadibas_grafiks(ned, rez, r2, vad0, br):
    """(v1.1.151, P3) Tavas vadības līnija pa dienām (SVG) + dienu kartītes (starti · punkti, brīvās vietas)."""
    dien = ned["dienas"]
    W, H, x0 = 1000, 170, 20
    cw = (W - 2 * x0) / len(dien)
    pts, vad, vd = [], vad0, {}
    pirm = next((j for j, d in enumerate(dien) if d in rez["dienas"]), None)
    if pirm is not None:
        pts.append((x0 + pirm * cw, vad, False))
    for j, d in enumerate(dien):
        if d in rez["dienas"]:
            vad += rez["proj_d"].get(d, 0.0) - r2["proj_d"].get(d, 0.0)
            pts.append((x0 + (j + 1) * cw, vad, True))
            vd[d] = vad
    mx = max([abs(v) for _x, v, _ in pts] + [5.0]) * 1.25
    yv = lambda v: H / 2 - v / mx * (H / 2 - 26)                       # noqa: E731
    fon = ""
    for j, d in enumerate(dien):
        if d not in rez["dienas"]:
            fon += (f'<rect x="{x0 + j * cw:.0f}" y="6" width="{cw:.0f}" height="{H - 30}" fill="rgba(128,128,160,.06)"/>'
                    f'<text x="{x0 + (j + .5) * cw:.0f}" y="{H / 2 + 24:.0f}" class="nt">played</text>')
        elif ned["sk"].get(d, 0) == 0:
            fon += (f'<rect x="{x0 + j * cw:.0f}" y="6" width="{cw:.0f}" height="{H - 30}" fill="rgba(128,128,160,.06)"/>'
                    + (f'<text x="{x0 + (j + .5) * cw:.0f}" y="{H / 2 + (24 if vd.get(d, 0) >= 0 else -14):.0f}" class="nt">no games</text>'
                       if len(dien) <= 8 else ""))      # 14 dienās pārklājas; (v1.1.168) teksts – nulles līnijas otrā pusē, lai līnija neiet tam pāri
        if d == ned["sodien"]:
            fon += f'<rect x="{x0 + j * cw:.0f}" y="6" width="{cw:.0f}" height="{H - 30}" fill="rgba(34,211,238,.07)" rx="8"/>'
    dn = "".join(f'<text x="{x0 + (j + .5) * cw:.0f}" y="{H - 6}" class="dn">{DN_EN[d.weekday()].upper()} {d.day}</text>' for j, d in enumerate(dien))
    lin = lauk = pk = ""
    if len(pts) >= 2:
        lin = " ".join(f'{"M" if k == 0 else "L"}{x:.0f},{yv(v):.0f}' for k, (x, v, _m) in enumerate(pts))
        lauk = (f'<path d="{lin} L{pts[-1][0]:.0f},{H / 2:.0f} L{pts[0][0]:.0f},{H / 2:.0f} Z" '
                f'fill="{"rgba(52,211,153,.16)" if pts[-1][1] >= 0 else "rgba(248,113,113,.16)"}"/>')
        pk = "".join(f'<circle cx="{x:.0f}" cy="{yv(v):.0f}" r="5" class="{"g" if v >= 0 else "r"}"/>'
                     f'<text x="{x:.0f}" y="{yv(v) - 11:.0f}" class="vl">{"+" if v >= 0 else "−"}{abs(v):.1f}</text>' for x, v, m in pts if m)
    svg = (f'<svg class="fn-rc" viewBox="0 0 {W} {H}" width="100%"><defs><linearGradient id="fnar" x1="0" y1="0" x2="0" y2="1">'
           '<stop offset="0" stop-color="#34d399" stop-opacity=".35"/><stop offset=".5" stop-color="#34d399" stop-opacity=".02"/>'
           '<stop offset=".5" stop-color="#f87171" stop-opacity=".02"/><stop offset="1" stop-color="#f87171" stop-opacity=".35"/></linearGradient></defs>'
           f'{fon}<line x1="{x0}" x2="{W - x0}" y1="{H / 2}" y2="{H / 2}" class="nl"/>{lauk}'
           + (f'<path d="{lin}" class="ln"/>' if lin else "") + f'{pk}{dn}<text x="{x0 + 4}" y="20" class="ah">YOU AHEAD</text>'
           f'<text x="{x0 + 4}" y="{H - 30}" class="bh">BEHIND</text></svg>')
    kart = ""
    sakusas_ = fan_sakusas()[0] if ned["sodien"] in rez["dienas"] else set()
    for d in dien:
        sd = " sd" if d == ned["sodien"] else ""
        pilns = "full"
        if sd and sakusas_:                                            # (v1.1.168) šovakar spēles jau sākušās – vietas vairs nav aizpildāmas
            pilns = "played" if len(sakusas_) == 2 * ned["sk"].get(d, 0) and sakusas_ <= fan_beigusas() else "live"
        if d not in rez["dienas"] or ned["sk"].get(d, 0) == 0:
            kart += f'<div class="fn-rd pg{sd}"><small>{DN_EN[d.weekday()]} {d.day}</small><b>–</b><span>{"played" if d not in rez["dienas"] else "no games"}</span></div>'
            continue
        a_, b_ = rez["proj_d"].get(d, 0.0), r2["proj_d"].get(d, 0.0)
        kart += (f'<div class="fn-rd{sd}"><small>{DN_EN[d.weekday()]} {d.day}</small><b>{rez["starti_d"].get(d, 0)} · {a_:.1f}</b>'
                 f'<span>vs {r2["starti_d"].get(d, 0)} · {b_:.1f}</span>' + (f'<em>+{br[d]} open</em>' if br.get(d) else f'<em class="z{" lv" if pilns == "live" else ""}">{pilns}</em>') + '</div>')
    gar = f' style="grid-template-columns:repeat({len(dien)},1fr)"' if len(dien) != 7 else ""      # divu nedēļu mačs – 14 dienas
    return (f'<div class="fn-rc-sc"><div class="fn-rc-in"{" style=min-width:1100px" if gar else ""}>{svg}<div class="fn-rds"{gar}>{kart}</div></div></div>'
            '<div class="fn-mc-lg">Line = your running lead at the end of each day · cards = your starts · projected points (vs opponent)</div>')


def fan_punktu_prognoze(md, vietas, rez, nobide=0):
    """(v1.1.160) Punktu mačs (kopīgi My team un Overview): {"py", "po" – prognozētais gala rezultāts, "ry", "ro" – līdz šim, "p" – uzvaras
    iespēja 0–1, "pp" – procentos, "r2" – pretinieka optimizācija}. rez – mača garumam (fan_maca_rez)."""
    import math
    r2 = fan_optimizet(md["pret_rindas"], vietas, nobide, rez["ned"].get("logs"))
    ry, ro = md.get("rez") or (0.0, 0.0)
    py, po = ry + rez["proj"], ro + r2["proj"]
    sd = math.sqrt(max(FAN_DISP_K * (rez["disp"] + r2["disp"]), 0.01))
    p_ = 0.5 * (1 + math.erf((py - po) / (sd * math.sqrt(2))))
    p_ = 1.0 if p_ > 0.99 and sd < 0.2 else (0.0 if p_ < 0.01 and sd < 0.2 else min(0.99, max(0.01, p_)))      # viss nospēlēts – droši
    return {"py": py, "po": po, "ry": ry, "ro": ro, "p": p_, "pp": round(p_ * 100), "r2": r2}


@st.fragment
def _fan_maca_fragments(rindas, vietas, rez, nobide, kand):
    """(v1.1.165) Pieslēgtas līgas šīs nedēļas mačs: spēļu laikā rezultāts, prognoze un uzvaras iespēja atjaunojas paši (tiesraide.py)."""
    if fan_live_nospiests("mt", [fan_iest()]):
        rez = fan_optimizet(rindas, vietas, nobide)
    fan_live_zime("mt", [fan_iest()])
    fan_maca_bloks(rindas, vietas, rez, nobide, kand)


@st.fragment
def _fan_af_fragments(o, sn):
    """My team labā kolonna: Action feed šai līgai. (v1.1.165) Fragments – lai uzvaras iespēja uzdevumos spēļu laikā sakrīt ar maču blakus."""
    if fan_live_nospiests("af", [sn]) and o["live_v"] != fan_live_ver(sn):
        o.update(_fan_ligas_kopsavilkums(o["k"], sn))
    fan_live_zime("af", [sn])
    st.markdown(f'<div class="fn-side-af">{fan_action_feed_html([o], _fan_pirma_spele(), viena=True)}</div>', unsafe_allow_html=True)


def fan_maca_bloks(rindas, vietas, rez, nobide, kand):
    """A: tablo (prognozētais gala rezultāts, uzvaras iespēja, atlikušās spēles, brīvās vietas, vārtsargu starti);
    B: dienas pret dienu (starti · punkti, vadība kumulatīvi) + padoms, ko pievienot dienās ar brīvām vietām."""
    e = _html.escape
    md = fan_maca_dati(nobide)
    ie = fan_iest()
    atv = st.session_state.get("_fan_pret_atv", False) and ie.get("avots") == "manual"
    kl = md.get("kluda")
    if kl:
        if kl == "cat":
            md = fan_maca_dati(nobide, kategorijas=True)
            kl = md.get("kluda")
            if not kl:
                fan_maca_kat_bloks(md, rindas, vietas, fan_maca_rez(rindas, vietas, nobide, rez, md), nobide, kand)
                return
        if kl == "tukss":
            if atv:
                st.markdown('<div class="fn-sar-v">Weekly matchup · set your opponent</div>', unsafe_allow_html=True)
                _fan_pret_redaktors()
            else:
                with st.container(horizontal=True, gap="small", key="fn_mc_tuks", vertical_alignment="center"):
                    st.markdown('<div class="fn-mc-t"><b>Weekly matchup</b><small>Add your opponent\'s players to see the projected score, '
                                'your win chance and which days to add players.</small></div>', unsafe_allow_html=True)
                    st.button("Set opponent", key="fan_pret_set", on_click=_fan_pret_atv, args=(True,), icon=":material/person_add:")
        elif kl == "cat":
            st.markdown('<div class="fn-mc-t fn-mc-k"><b>Weekly matchup</b><small>Your league uses categories – the points-based matchup '
                        'projection is not available yet.</small></div>', unsafe_allow_html=True)
        elif kl == "bye":
            st.markdown(f'<div class="fn-mc-t fn-mc-k"><b>Weekly matchup</b><small>No matchup {"this" if nobide == 0 else "next"} week '
                        '(bye week).</small></div>', unsafe_allow_html=True)
        elif kl == "grafiks":                                      # (v1.1.160) roto / sezonas punktu līga vai grafika vēl nav
            st.markdown('<div class="fn-mc-t fn-mc-k"><b>No weekly matchups</b><small>Your league has no head-to-head schedule (roto or season points, or the '
                        'schedule is not set yet). The projection and Best moves below use your league\'s scoring.</small></div>', unsafe_allow_html=True)
        elif kl == "nakama":
            st.markdown('<div class="fn-mc-t fn-mc-k"><b>Next week</b><small>For a roster entered by hand the matchup is shown for this week only.</small></div>',
                        unsafe_allow_html=True)
        return
    rez = fan_maca_rez(rindas, vietas, nobide, rez, md)
    pg = fan_punktu_prognoze(md, vietas, rez, nobide)
    r2, ned, ry, ro, py, po, pp = pg["r2"], rez["ned"], pg["ry"], pg["ro"], pg["py"], pg["po"], pg["pp"]
    br = {d: n for d, n in rez["brivas"].items() if n > 0}
    br_t = " · ".join(f"{DN_EN[d.weekday()]} {n}" for d, n in br.items())
    nav_a = _fan_adds_nav() if nobide == 0 else ""                 # (v1.1.163) papildinājumu šajā mačā vairs nav – neiesaka pievienot
    if 35 <= pp <= 65:
        zim = f'<span class="fn-mc-p y">Close – one good {"night" if nav_a else "add"} can swing it</span>'
    elif pp >= 80:
        zim = '<span class="fn-mc-p g">Comfortable lead</span>'
    elif pp <= 20:
        zim = f'<span class="fn-mc-p r">Behind – {"set your best lineup every day" if nav_a else "stream every open slot"}</span>'
    else:
        zim = ""
    nos_y = md["mans"] if md.get("espn") else "You"
    virs = (f'Matchup {md["per"]} · ' if md.get("per") else "Matchup · ") + \
        f'{_fan_dat_no_lidz(ned)}'
    apt = "≈ " if md.get("aptuveni") else ""                        # (v1.1.160) sastāvs ar roku: līdz šim – aptuveni no spēļu protokoliem
    tagad = f'<span class="fn-rz">Now {apt}<b>{ry:.1f}</b></span>{fan_live_punkts() if nobide == 0 else ""} · ' if md["rez"] else ""
    tagad_o = f'Now {apt}<b>{ro:.1f}</b> · ' if md["rez"] else ""
    if br:
        dn = " and ".join(DN_EN[d.weekday()] for d in br) if len(br) <= 3 else f"{len(br)} days"
        pad = (f'<div class="fn-mc-tip">💡 Open slots on <b>{e(dn)}</b>. '
               + (nav_a or 'Tap <b>TRY</b> in Best moves to see how an add changes your score.') + '</div>')
    elif not br and rez["dienas"]:
        pad = f'<div class="fn-mc-tip">Your lineup is full every day{". " + nav_a if nav_a else " – points can only come from better players (see Best moves)."}</div>'
    else:
        pad = ""
    st.markdown(
        f'<div class="fn-mc2"><div class="fn-mc-l">{e(virs)}</div>'
        + _fan_tablo(nos_y, f'{tagad}{_fan_dsk(rez["starti"], "game")} left · {_fan_dsk(rez["g_jauni"], "goalie start")}', md["pret_nos"],
                     f'{tagad_o}{_fan_dsk(r2["starti"], "game")} left · {_fan_dsk(r2["g_jauni"], "goalie start")}',
                     f'<span class="{"g" if py >= po else ""}">{py:.1f}</span><i>vs</i><span class="{"g" if po > py else ""}">{po:.1f}</span>',
                     f'projected final · {"+" if py >= po else "−"}{abs(py - po):.1f}')
        + f'<div class="fn-mc-ch"><span class="fn-mc-c"><b class="{"g" if pp >= 55 else ("r" if pp < 45 else "y")}">{pp}%</b> win chance</span>'
        f'<span class="fn-mc-c">Open slots left <b>{sum(br.values())}</b>{" (" + e(br_t) + ")" if br_t else ""}</span>'
        f'{_fan_gs_cips(rindas, rez, rez["g_jauni"], r2["g_jauni"])}{zim.replace("fn-mc-p", "fn-mc-c")}</div>'
        + _fan_vadibas_grafiks(ned, rez, r2, ry - ro, br) + pad + '</div>', unsafe_allow_html=True)
    pn = fan_platformas_nos(fan_iest().get("avots"))
    piez = (f"Points so far from {pn} (" + ("tonight's games included" if fan_maca_dzivs() else "updated after each day")
            + "); the rest is our projection – FP/G × games, best lineup each day, "
            "goalies by start chance. Win chance assumes normal game-to-game swings.") if md.get("espn") else (
        "Projection for the rest of the week" + (" plus an estimate of the points so far from this week's box scores (your current rosters, best lineup "
                                                 "each day) – type the exact score in Edit opponent" if md.get("aptuveni") else
                                                 (" plus the points you entered" if md["rez"] else ""))
        + ". FP/G × games, best lineup each day, goalies by start chance.")
    if md.get("veca_ned"):
        piez = "⚠ This opponent was entered for an earlier week – update it for this week. " + piez
    st.markdown(f'<div class="fn-piez">{e(piez)}</div>', unsafe_allow_html=True)
    if not md.get("espn"):
        if atv:
            _fan_pret_redaktors()
        else:
            st.button("Edit opponent" if not md.get("veca_ned") else "Update opponent for this week", key="fan_pret_mainit",
                      on_click=_fan_pret_atv, args=(True,), icon=":material/edit:")


# ---------------------------------------------------------------- (v1.1.118) šovakar – brīdinājumi
def fan_sovakar_bridinajumi(rindas, rez, kand=None, gaj=None):
    """Šī vakara (ET) brīdinājumi: [(līmenis "s"/"o"/"z"/"i", HTML)]. ESPN – salīdzina ar īsto sastāvu ESPN (r["slots"]):
    spēlē, bet ESPN uz soliņa; ESPN sastāvā, bet nespēlē / traumēts; vārtsargs nesāks; brīvās vietas → labākais papildinājums šovakar."""
    e = _html.escape
    ned = rez["ned"]
    d0 = ned["sodien"]
    if d0 not in rez["dienas"]:
        return []
    sak = _fan_sakuma_vartsargi(VERSIJA)
    espn = any(r.get("slots") for r in rindas)
    pn = e(fan_platformas_nos(fan_iest().get("avots")) if fan_ir_platforma(fan_iest().get("avots")) else "")
    out = []
    nosauk = lambda r: (fan_vartsarga_saite if r["varts"] else fan_karte_saite)(r["pid"], r["name"], "my-team")      # noqa: E731
    sakt, trau, sol_b, trau_id = [], [], [], set()                      # (v1.1.118) apvienoti pa veidiem – viena rinda katram
    saku, visas = fan_sakusas()                                         # (v1.1.155) spēle sākusies – spēlētājs platformā slēgts, uzdevuma vairs nav
    for r in rindas:
        if r["team"] in saku:
            continue
        st_, pr = rez["sunas"].get(r["pid"], {}).get(d0, ("", ""))
        sl = r.get("slots")
        akt = sl not in (None, "BE", "IR")
        if r["varts"]:
            if not st_ or st_ == "OUT":
                continue
            info = sak.get((d0, r["team"]))
            uz_sola = sl == "BE"                                        # (v1.1.160) vārtsargs uz soliņa: jāliek sastāvā, ja sāk; ja nesāk – viss kārtībā
            if info and info[1].lower().startswith("confirm"):
                if info[0] == r["name"]:
                    out.append(("s", f'<b>Start {nosauk(r)}</b> <small>({e(pr)})</small> – confirmed starter tonight, but he sits on your {pn} bench') if uz_sola else
                               ("z", f'{nosauk(r)} <small>({e(pr)})</small> is the <b>confirmed</b> starter tonight'))
                elif not uz_sola:
                    out.append(("s", f'{nosauk(r)} <b>will not start</b> tonight – {e(info[0])} confirmed for {e(r["team"])}'))
            elif st_ == "NS":
                if not uz_sola:
                    out.append(("o", f'{nosauk(r)} is <b>not expected to start</b> tonight ({e(pr)}) – starter not confirmed yet'))
            elif uz_sola and st_ == "S":
                out.append(("o", f'{nosauk(r)} <small>({e(pr)})</small> is <b>expected to start</b> tonight, but he sits on your {pn} bench'))
            continue
        if r["out"] and akt and st_:
            trau_id.add(r["pid"])
            trau.append(f'{nosauk(r)} <small>({e(FAN_STATUSS.get(str(r["statuss"]), (str(r["statuss"]),))[0])})</small>')
        elif espn and st_ == "S" and sl == "BE":
            sakt.append(f'{nosauk(r)} <small>({e(pr)})</small>')
        elif st_ == "B":
            sol_b.append(f'{nosauk(r)} <small>({e(pr)})</small>')
    nesp = []
    if espn:
        nesp = [r for r in rindas if not r["varts"] and r.get("slots") not in (None, "BE", "IR")
                and not rez["sunas"].get(r["pid"], {}).get(d0)]
    if sakt:                                                            # (v1.1.150) kam atbrīvot vietu – tajā pašā rindā
        out.append(("s", f'<b>Start {len(sakt)}</b> – they play tonight but sit on your {pn} bench: ' + ", ".join(sakt)
                    + (f'<br><small>Make room by benching someone who does not play tonight: {", ".join(nosauk(r) for r in nesp[:6])}</small>' if nesp else "")))
    if trau:
        out.append(("s", '<b>Injured in your active lineup</b> – move to IR or the bench: ' + ", ".join(trau)))
    if sol_b:
        out.append(("i", f'{len(sol_b)} play{"s" if len(sol_b) == 1 else ""} tonight but every slot they fit is taken by better players: '
                         + ", ".join(sol_b)))
    vietas_ = (fan_mans_sastavs() or (None, FAN_VIETAS_NOKL))[1]
    uz_ir = _fan_uz_ir(rindas, vietas_)
    ir_v = _fan_ir_vajag(rindas, vietas_)
    ir_lietots = False                                                  # (v1.1.156) IR un papildinājums – viens uzdevums
    brv = rez["brivas"].get(d0, 0)
    if brv and not visas and not fan_pievieno_no():                     # (v1.1.161) diena platformā slēgta – pievienotais šovakar vairs nespēlētu
        viet_t = f'{brv} open slot{"s" if brv != 1 else ""} tonight'
        ad = fan_adds_atlikums()
        lab = ""
        if kand is not None and not kand.empty and not (ad and ad.get("atl") == 0):
            kd, wv = ned["kom"], fan_waivers()
            sod = [(r, kd[r.team][d0]) for r in kand.itertuples() if d0 in kd.get(r.team, {}) and r.team not in saku and int(r.player_id) not in wv
                   and any(rez["brivas_poz"].get(d0, {}).get(k, 0) > 0 for k in fan_elig(r.player_id, r.pos) if k != "G")]
            if sod:
                r_, (pret, maj) = sod[0]
                pilns = _fan_pilns(rindas, vietas_)
                m_ = _fan_izmetamais(rindas, rez, r_.fpx, {x["pid"] for x in uz_ir}) if pilns else None
                ids = {int(x[0].player_id): x for x in sod}              # (v1.1.156) ja kāds no labākajiem nedēļas gājieniem spēlē šovakar – tas
                lab_g = next((x for x in gaj or [] if int(x["r"].player_id) in ids), None)
                ieg_t = ""
                if lab_g is not None:
                    r_, (pret, maj) = ids[int(lab_g["r"].player_id)]
                    m_, ieg_t = lab_g["drop"], _fan_ieg_t(lab_g) + " · "
                sp_t = f'{ieg_t}{e(r_.team)} {"vs" if maj else "@"} {e(pret)} tonight · {r_.fpx:.2f} {fan_t("FP/G")}'
                add_ = f'Add {fan_karte_saite(r_.player_id, r_.name, "my-team")}'
                if ir_v is not None:
                    ir_lietots = True
                    lab = f'{add_} – no drop needed<br><small>First move {nosauk(ir_v)} to IR (slot is free) · {sp_t}</small> {fan_try_poga(r_.player_id)}'
                elif not pilns:
                    lab = f'{add_} – {viet_t}<br><small>{sp_t}</small> {fan_try_poga(r_.player_id)}'
                elif m_ is not None:
                    lab = (f'{add_}, drop {nosauk(m_)}<br><small>{viet_t} · {sp_t}{_fan_rost_t(m_)}</small> {fan_try_poga(r_.player_id, m_["pid"])}')
        out.append(("o", lab or f'<b>{viet_t}</b>'))
    if uz_ir and not ir_lietots:                                        # (v1.1.150) IR vieta brīva
        uz_b = [r for r in uz_ir if r.get("slots") == "BE" or r["pid"] not in trau_id]      # aktīvajā sastāvā šovakar – jau rindā "Injured in your active lineup"
        if uz_b:
            out.append(("w", f'<b>Move {", ".join(nosauk(r) for r in uz_b)} to IR</b> – injured reserve slot is free; '
                             'this opens a roster spot for an add without dropping anyone'))
    sec = {"s": 0, "o": 1, "w": 1, "i": 2, "z": 3}
    return sorted(out, key=lambda x: sec[x[0]])


def _fan_ieg_t(x):
    return f'+{x["dp"]:.0f}% win chance' if x["dp"] is not None else f'+{x["ieg"]:.1f} projected {"value" if fan_kategorijas() else "points"}'


def _fan_rost_t(m):
    """(v1.1.156) Izmetamā spēlētāja popularitāte: " · Rust is 54% rostered"."""
    if not m or m.get("rost") is None:
        return ""
    return f' · {_html.escape(str(m["name"]).split(" ", 1)[-1])} is {m["rost"]:.0f}% rostered'


def fan_sovakar_html(br):
    if not br:
        return ""
    ik = {"s": "!", "o": "•", "w": "•", "i": "i", "z": "✓"}
    return ('<div class="fn-sov"><div class="fn-sov-v">Tonight</div>' + "".join(
        f'<div class="fn-sov-r {lv}"><i>{ik[lv]}</i><span>{h}</span></div>' for lv, h in br) + "</div>")


# ---------------------------------------------------------------- Overview bloks "Your week"
def fan_tava_nedela_bloks():
    """Overview augšā, ja komanda iestatīta: starti, brīvās vietas, prognoze (+ vieta līgā), labākās 3 izmaiņas."""
    e = _html.escape
    ms = fan_mans_sastavs()
    if ms is None:
        with st.container(key="fn_bl_tuks"):
            with st.container(key="fn_kh_tuks"):
                st.markdown('<div class="fn-blv">Make it yours</div>', unsafe_allow_html=True)
                lp_ = fan_lapa_pec_url("my-team")
                if lp_ is not None:
                    with st.container(key="fn_saite_tuks"):
                        st.page_link(lp_, label="Set up my team ›")
            st.markdown('<div class="fn-ka">Load your ESPN league (or enter your roster by hand) – open slots, bench games and moves '
                        'for your team appear here, and free agents are taken from your league.</div>', unsafe_allow_html=True)
        st.markdown('<div style="height:14px"></div>', unsafe_allow_html=True)
        return
    rindas, vietas, avots = ms
    rez = fan_optimizet(rindas, vietas, 0)
    aizn = fan_ligas_aiznemtie()
    kand = fan_brivie_kandidati(aizn)
    if not kand.empty:
        kand = kand[~kand["player_id"].isin([r["pid"] for r in rindas])]
    idejas = [(x["drop"], x["r"], x["ieg"]) for x in fan_gajieni(rindas, vietas, rez, kand, 0, None, 6) if x["drop"]][:3]
    viet = fan_ligas_vieta(0)
    br = rez["brivas"]
    kp = [("Usable starts", f'{rez["starti"]} / {rez["spele"]}', f'{rez["soli"]} bench games'),
          ("Open slots", str(sum(br.values())), " · ".join(f"{DN_EN[d.weekday()]} {n}" for d, n in br.items() if n) or "full"),
          ("Projected points", f'{rez["proj"]:.1f}', f"#{viet[0]} of {viet[1]} in your league" if viet else "rest of this week")]
    # (v1.1.108) variants B: trīs kartītes – liels ieguvums, IN / OUT, "Try ›" atver My team ar šo maiņu izmēģinātu
    def _try_saite(a_pid, d_pid):
        href = iekseja_saite("my-team", tadd=int(a_pid), tdrop=int(d_pid))
        return (f'<a class="nav-a fn-try" data-nav="u:my-team?tadd={int(a_pid)}&amp;tdrop={int(d_pid)}" href="{e(href)}" '
                f'target="_blank" rel="noopener" title="Open My team with this swap tried – nothing changes in your league">TRY</a>')
    mv = "".join(f'<div class="fn-mvb-k"><div class="fn-mvb-v"><span title="Extra projected points this week">+{g_:.1f}</span>{_try_saite(a.player_id, m["pid"])}</div>'
                 f'<div class="fn-mvb-r"><i class="in">IN</i><b>{fan_karte_saite(a.player_id, a.name, "fantasy")}</b>'
                 f'<small>{e(a.team)} · {e(FAN_POZ.get(a.pos, a.pos))}</small></div>'
                 f'<div class="fn-mvb-r o"><i>OUT</i><b>{fan_karte_saite(m["pid"], m["name"], "fantasy")}</b></div></div>' for m, a, g_ in idejas)
    mv = f'<div class="fn-mvb">{mv}</div>' if mv else ""
    with st.container(key="fn_bl_tava"):
        with st.container(key="fn_kh_tava"):
            st.markdown(f'<div class="fn-blv">Your week <span class="fn-ka" style="font-weight:600">· {e(avots)}</span></div>', unsafe_allow_html=True)
            lp_ = fan_lapa_pec_url("my-team")
            if lp_ is not None:
                with st.container(key="fn_saite_tava"):
                    st.page_link(lp_, label="My team ›")
        st.markdown(fan_sovakar_html(fan_sovakar_bridinajumi(rindas, rez, kand)) +            # (v1.1.118) šovakar
                    '<div class="fn-g4 fn-g3">' + "".join(f'<div class="fn-k fn-kp"><div class="l">{e(l_)}</div><div class="n">{e(n_)}</div>'
                    f'<div class="a">{e(a_)}</div></div>' for l_, n_, a_ in kp) + "</div>"
                    + (f'<div class="fn-sar-v">Moves for you <span>· extra projected points this week</span></div>{mv}' if mv else '<div class="fn-tuks">No moves that gain points this week.</div>'),
                    unsafe_allow_html=True)
    st.markdown('<div style="height:14px"></div>', unsafe_allow_html=True)


# ---------------------------------------------------------------- (v1.1.142) Overview: visas līgas + "To do" (makets OV)
def _fan_nav_saite(cels, teksts, cls="fn-td-go", **param):
    """Iekšēja saite (atveras tajā pašā lietotnē, kā citas fantasy saites)."""
    e = _html.escape
    from urllib.parse import urlencode
    q = urlencode(param)
    href = iekseja_saite(cels, **param)
    return f'<a class="nav-a {cls}" data-nav="u:{e(cels)}{"?" + e(q) if q else ""}" href="{e(href)}" target="_blank" rel="noopener">{teksts}</a>'


import re as _re_af


def _fan_adds_kart(o):
    """(v1.1.156) Overview līgas kartīte: " · 3 adds left"."""
    a = o.get("adds_atl") or {}
    return f' · <b>{a["atl"]} add{"s" if a["atl"] != 1 else ""} left</b>' if "atl" in a and not a.get("sez") else ""


def _fan_rinda_kat(kp_, md, rindas, rez_m):
    """Overview līgas kartītes rezultāts kategoriju līgā: sagaidāmās uzvarētās kategorijas, uzvaras iespēja, pašreizējais W-L-T."""
    ex, n, pp = kp_["ex"], kp_["n"], kp_["pp"]
    mk, pk = md.get("kat_rez") or ({}, {})
    w_, lz, nz = (md.get("wlt") or fan_kat_wlt(mk, pk, (md.get("mans_gs"), md.get("pret_gs")), (fan_gs_min(rindas, rez_m) or {}).get("min", 0))) if (mk or pk) else (0, 0, 0)      # (v1.1.161) ESPN paša rezultāts
    sod_t = f' · <span class="fn-rz">now {w_}-{lz}-{nz}</span>{fan_live_punkts()}' if (w_ or lz) else ""
    return (f'<span class="s">{ex:.1f} – {n - ex:.1f}</span><span class="w {"g" if pp >= 60 else ("r" if pp < 40 else "a")}">'
            f'Win {pp}%</span><small>expected categories won{sod_t}</small>')


def _fan_rinda_pts(pg, md):
    """Overview līgas kartītes rezultāts punktu līgā: prognozētais gala rezultāts, uzvaras iespēja, pašreizējie punkti."""
    py, po, pp, ry, ro = pg["py"], pg["po"], pg["pp"], pg["ry"], pg["ro"]
    now = (f'<small>projected final · <span class="fn-rz">now {ry:.1f} – {ro:.1f}</span>{fan_live_punkts()}</small>' if md["rez"] and (ry or ro)
           else '<small>projected final score</small>')
    return f'<span class="s">{py:.1f} – {po:.1f}</span><span class="w {"g" if pp >= 60 else ("r" if pp < 40 else "a")}">Win {pp}%</span>{now}'


def _fan_ligas_kopsavilkums(k, sn):
    """Vienas līgas kopsavilkums Overview kartītei un darbi "To do" sarakstam (aprēķins līgas kontekstā, nekas netiek saglabāts)."""
    e = _html.escape
    l_, t_ = fan_ligas_nos(sn)
    zt, zk = fan_platformas_zime(sn)
    o = {"k": k, "kr": fan_ligas_krasa(sn, k), "nos": l_, "kom": t_, "zt": zt, "zk": zk, "darbi": [], "adds": [], "vien": "pts", "rinda": "", "vieta": "", "piez": [], "mani": set(), "aizn": None,
         "sodien": set(), "speles": 0, "brivas": 0}
    lg_ = {"lg": k}
    o["lid"], o["live_v"] = _fan_uzd_liga(sn), fan_live_ver(sn)
    with fan_ar_ligu(sn):
        d = fan_liga() if fan_ir_platforma(sn.get("avots")) else None
        if fan_ir_platforma(sn.get("avots")) and d is None:
            kl = fan_liga_ielasit(sn["avots"], str((sn.get("liga") or {}).get("id") or "")).get("kluda", "")
            tx = {"private": "the league is private – make it viewable to the public", "notfound": "league not found"}.get(
                kl, f"{fan_platformas_nos(sn.get('avots'))} is not answering right now – your settings are safe, try again in a minute")
            o["darbi"].append((0, "r", "League", "!", f"Could not load {e(l_)}", f"{e(tx)}",
                               _fan_nav_saite("my-team", "Check ›", **lg_)))
            o["rinda"] = '<span class="s dim">–</span>'
            return o
        if d is not None:                                   # nosaukumi no platformas, ja līga vēl nav bijusi atvērta (orig_l / orig_k nav saglabāti)
            t_d = next((t for t in d["komandas"] if t["id"] == (sn.get("liga") or {}).get("komanda")), None)
            o["nos"] = sn.get("lnos") or sn.get("orig_l") or d["nos"]
            o["kom"] = sn.get("knos") or sn.get("orig_k") or (t_d["nos"] if t_d else "")
            l_ = o["nos"]
        ms = fan_mans_sastavs()
        if ms is None:
            o["darbi"].append((1, "a", "Setup", "✎", f"Finish setting up {e(l_)}", "Pick your team or add your players",
                               _fan_nav_saite("my-team", "Set up ›", **lg_)))
            o["rinda"] = '<span class="s dim">–</span><small>team not set up yet</small>'
            return o
        if fan_pirms_drafta():
            o["rinda"] = '<span class="s dim">–</span><small>draft not done yet – rosters are empty</small>'
            return o
        rindas, vietas, _a = ms
        rez = fan_optimizet(rindas, vietas, 0)
        rez_m = fan_maca_rez(rindas, vietas, 0, rez)                       # (v1.1.160) visam mačam (ja tas ilgst divas nedēļas)
        ned = rez["ned"]
        sod = ned["sodien"]
        o["mani"] = {r["pid"] for r in rindas}
        o["sodien"] = {r["pid"] for r in rindas if not r["out"] and sod in ned["kom"].get(r["team"], {}) and sod in rez["dienas"]}
        o["speles"], o["brivas"] = rez["starti"], sum(rez["brivas"].values())
        aizn = fan_ligas_aiznemtie()
        o["aizn"] = aizn
        kand = fan_brivie_kandidati(aizn)
        if not kand.empty:
            kand = kand[~kand["player_id"].isin(list(o["mani"]))]
        # šovakar: tie paši brīdinājumi, kas My team lapā
        lim = {"s": (0, "r"), "o": (1, "a"), "w": (2, "w"), "i": (4, "c")}      # w – nav piesaistīts šovakara spēlēm (This week)
        sov = []
        gaj = o["gaj"] = fan_gajieni(rindas, vietas, rez_m, kand, 0, _fan_maca_kat(0))      # (v1.1.156) tas pats saraksts, kas My team "Best moves"
        for lv, h in fan_sovakar_bridinajumi(rindas, rez, kand, gaj):
            h = h.replace('data-nav="u:my-team?', f'data-nav="u:my-team?lg={k}&amp;').replace('href="/my-team?', f'href="/my-team?lg={k}&amp;')   # TRY – šajā līgā
            if lv in lim:
                sov.append((lim[lv], h))
        for (p_, c_), h0 in sov:                           # (v1.1.147) katrs šovakara brīdinājums – sava rinda laika līnijā
            tr = _re_af.search(r'\s*<a class="nav-a fn-try".*?</a>', h0, _re_af.S)      # (v1.1.153) TRY – rindas labajā malā, kā visur
            go = tr.group(0).strip() if tr else _fan_nav_saite("my-team", "Fix lineup ›" if p_ == 0 else "Lineup ›", **lg_)
            o["darbi"].append((p_, c_, "This week" if c_ == "w" else "Tonight", "", h0.replace(tr.group(0), "") if tr else h0, "", go))
        # labākie papildinājumi tavam sastāvam (Overview "Best pickups for you")
        o["adds"] = []
        o["vien"] = "value" if fan_kategorijas() else "pts"
        if not kand.empty:
            for r_, n_, p2, _d in fan_labakie_papildinajumi(rez, kand, 0, 4):
                o["adds"].append((float(p2), int(r_.player_id), r_.name, r_.team, FAN_POZ.get(r_.pos, r_.pos),
                                  f'{n_} game{"s" if n_ != 1 else ""} fit your open slots', None))
        # mačs
        o["atr"] = fan_live_atr()                                             # (v1.1.165) dati vārtu gaismai
        ad = o["adds_atl"] = fan_adds_atlikums()
        beigusies = bool(ad and ad.get("atl") == 0)                            # (v1.1.161) šonedēļ pievienot vairs nevar
        md = fan_maca_dati(0, kategorijas=True)
        if not md.get("kluda"):
            if fan_kategorijas():                          # (v1.1.145) kategoriju līga – tā pati prognoze kā My team lapā
                kp_ = fan_kat_prognoze(md, rindas, vietas, rez_m, 0)
                ex, n, pp = kp_["ex"], kp_["n"], kp_["pp"]
                o["rinda"] = _fan_rinda_kat(kp_, md, rindas, rez_m)
                vajas = [FAN_KAT.get(k, k) for k, _a, _b, p_ in sorted(kp_["rinda"], key=lambda x: x[3]) if p_ < 0.4]
                tuvas = [FAN_KAT.get(k, k) for k, _a, _b, p_ in sorted(kp_["rinda"], key=lambda x: abs(x[3] - 0.5)) if 0.35 <= p_ <= 0.65]
                if pp < 40:
                    o["darbi"].append((2, "a", "This week", "⚑", f'Behind in your matchup – {pp}% win chance',
                                       f'{ex:.1f} vs {n - ex:.1f} expected categories vs {e(md["pret_nos"])}'
                                       + (f' – likely losing {e(", ".join(vajas[:4]))}' if vajas else ""),
                                       _fan_nav_saite("my-team", "Matchup ›", **lg_)))
                elif tuvas:
                    o["darbi"].append((4, "c", "Categories", "⚖", f'Swing categories: {e(", ".join(tuvas[:4]))}',
                                       f'{pp}% win chance – ' + ("the closest ones this week" if beigusies else "add players who help there"),
                                       _fan_nav_saite("my-team", "Matchup ›", **lg_)))
            else:
                pg = fan_punktu_prognoze(md, vietas, rez_m, 0)
                py, po, pp = pg["py"], pg["po"], pg["pp"]
                o["rinda"] = _fan_rinda_pts(pg, md)
                if pp < 40:
                    o["darbi"].append((2, "a", "This week", "⚑", f'Behind in your matchup – {pp}% win chance',
                                       f'{py:.1f} vs {po:.1f} projected vs {e(md["pret_nos"])} – ' + ("set your best lineup every day" if beigusies else "fill every open slot"),
                                       _fan_nav_saite("my-team", "Matchup ›", **lg_)))
                elif pp <= 60:
                    o["darbi"].append((4, "c", "This week", "⚖", f'Close matchup – {pp}% win chance',
                                       f'{py:.1f} vs {po:.1f} projected – one good ' + ("night" if beigusies else "add") + " can swing it",
                                       _fan_nav_saite("my-team", "Matchup ›", **lg_)))
        if not o["rinda"]:
            o["rinda"] = f'<span class="s">{rez["proj"]:.1f}</span><small>projected points this week</small>'
        # (v1.1.156) vārtsargu startu minimums
        gm = fan_gs_min(rindas, rez_m)
        gaj_r, gaj_v = gaj, "Best move"                                        # ko rādīt rindā "Best move"
        if gm and gm["risks"]:
            str_ = None if beigusies else fan_vartsarga_straume(rindas, vietas, rez, aizn)
            pap, go = (" You have no adds left this week." if beigusies else ""), _fan_nav_saite("my-team", "Matchup ›", **lg_)
            ir_ = m_ = None
            if str_:
                lim_v, m_ = _fan_vartsarga_izmest(rindas, rez, str_[2])         # (v1.1.161) komandā jau ir līgas limits vārtsargu → jāizmet vārtsargs
                if lim_v and m_ is None:
                    str_ = None
                elif not lim_v:
                    ir_ = _fan_ir_vajag(rindas, vietas)
                    if _fan_pilns(rindas, vietas):
                        m_ = _fan_izmetamais(rindas, rez, 99.0, {x["pid"] for x in _fan_uz_ir(rindas, vietas)})
            if str_:
                gr, dn_, sk_ = str_
                g_rr = [dict(x, jauns=True, no_d=fan_no_dienas(gr.pid)) for x in fan_sastava_rindas([int(gr.pid)])]
                dp_, md_ = None, _fan_maca_kat(0)
                if g_rr and md_:                                          # (v1.1.159) cik šis vārtsargs dod uzvaras iespējai
                    rr_ = [x for x in rindas if m_ is None or x["pid"] != m_["pid"]] + g_rr
                    k0_ = fan_kat_prognoze(md_, rindas, vietas, rez_m, 0)
                    dp_ = (fan_kat_prognoze(md_, rr_, vietas, fan_optimizet(rr_, vietas, 0, rez_m["ned"].get("logs")), 0, r2=k0_["r2"])["p"] - k0_["p"]) * 100
                pap = (f' Best stream: {fan_vartsarga_saite(int(gr.pid), gr.name, "my-team")} – about {sk_:.1f} starts '
                       f'({", ".join(DN_EN[d_.weekday()] for d_ in dn_)})' + (f', +{dp_:.0f}% win chance' if dp_ is not None and dp_ >= 0.5 else ""))
                pap += f', drop {e(m_["name"])}.' if m_ else (f' – no drop needed, move {e(ir_["name"])} to IR.' if ir_ else ".")
                go = _fan_nav_saite("my-team", "TRY", cls="fn-try", lg=k, tadd=int(gr.pid), **({"tdrop": int(m_["pid"])} if m_ else {}))
                if ir_ is not None:                                       # (v1.1.161) IR un papildinājums – viens uzdevums
                    o["darbi"] = [d_ for d_ in o["darbi"] if not (d_[2] == "This week" and "to IR</b>" in str(d_[4]))]
                # (v1.1.159) palicis viens papildinājums vai brīva ir viena IR vieta – abus nevar: pirmais tas, kas dod vairāk
                pedejais = bool(ad and ad.get("atl") == 1)
                sv_ = [d_ for d_ in o["darbi"] if d_[2] == "Tonight" and "tadd=" in str(d_[6])]
                kapec = "you have 1 add left" if pedejais else "there is one free roster spot"
                if (pedejais or ir_ is not None) and sv_:
                    if gaj and dp_ is not None and (gaj[0]["dp"] or 0) > dp_:
                        pap += f' Do tonight\'s add first – {kapec}.'
                    else:
                        o["darbi"] = [d_ for d_ in o["darbi"] if d_ not in sv_]
                        pap += f' Do this first – {kapec}; other adds are in Best moves.'
                if pedejais:                                              # (v1.1.161) vienīgais papildinājums – vārtsargam vai labākajam gājienam
                    if gaj and dp_ is not None and (gaj[0]["dp"] or 0) > dp_:
                        pap = f' You have 1 add left – the best move below is worth more than a goalie stream (+{dp_:.0f}%).' if not sv_ else pap
                        go = _fan_nav_saite("my-team", "Matchup ›", **lg_) if not sv_ else go
                    else:
                        gaj_r = []
                elif ir_ is not None and gaj and gaj[0]["ir"] is not None and g_rr:      # (v1.1.161) IR vieta būs aizņemta – nākamais gājiens jārēķina pēc šī
                    rr_ = [dict(x, slots="IR", out=True) if x["pid"] == ir_["pid"] else x for x in rindas] + [dict(g_rr[0], slots="BE")]
                    gaj_r = fan_gajieni(rr_, vietas, fan_maca_rez(rr_, vietas, 0, fan_optimizet(rr_, vietas, 0)), kand, 0, md_)
                    gaj_v = "Best move after that"
            o["darbi"].append((0, "r", "Goalies", "!", f'Goalie minimum at risk: about {gm["kopa"]:.1f} of {gm["min"]} starts',
                               f'Your league needs {gm["min"]} goalie starts this week'
                               + ((" – miss it and GAA and SV% will not count for you." if d is not None else " – miss it and you can lose the goalie categories.") if fan_kategorijas() else ".") + pap, go))
        # (v1.1.156) labākais gājiens
        if gaj_r and not beigusies:
            x = gaj_r[0]
            sov_t = " ".join(str(d_[4]) for d_ in o["darbi"] if d_[2] == "Tonight")
            if x["drop"]:
                o["adds"].append((float(x["ieg"]), int(x["r"].player_id), x["r"].name, x["r"].team, FAN_POZ.get(x["r"].pos, x["r"].pos),
                                  f'swap for {x["drop"]["name"]}', int(x["drop"]["pid"])))
            if f"p={int(x['r'].player_id)}" not in sov_t:                      # tas pats papildinājums jau ir šovakara uzdevumos
                if x["ir"]:                                                    # IR un papildinājums – viens uzdevums
                    o["darbi"] = [d_ for d_ in o["darbi"] if not (d_[2] == "This week" and "to IR</b>" in str(d_[4]))]
                t_, sp_ = _fan_gajiens_tx(x, "fantasy")
                ieg = _fan_ieg_t(x)
                prm = {"tadd": int(x["r"].player_id), **({"tdrop": int(x["drop"]["pid"])} if x["drop"] else {})}
                o["darbi"].append((3, "g", "This week", "＋", f"{gaj_v}: " + t_[0].lower() + t_[1:], f'{ieg} · {sp_}',
                                   _fan_nav_saite("my-team", "TRY", cls="fn-try", lg=k, **prm)))
        # sastāvs ar roku – vecs
        if sn.get("avots") == "manual":
            try:
                dn = (datetime.date.today() - datetime.date.fromisoformat(sn.get("manual_ts") or "")).days
            except Exception:
                dn = None
            if dn is not None and dn > 3:
                o["darbi"].append((1, "a", "Roster", "✎", f"Roster last updated {dn} days ago", "After adds, drops or trades update it",
                                   _fan_nav_saite("my-team", "Update ›", **lg_)))
        if d is not None:
            t_d = next((t for t in d["komandas"] if t["id"] == (sn.get("liga") or {}).get("komanda")), None)
            if t_d is not None:
                if t_d.get("vieta") and t_d.get("rek") and sum(t_d["rek"]):
                    o["vieta"] = f'{fan_kartas(t_d["vieta"])} of {len(d["komandas"])}'
                nes = fan_nesasaistitie(t_d, d.get("platforma"))
                if nes:
                    o["darbi"].append((5, "c", "Roster", "?", f'{len(nes)} player{"s" if len(nes) != 1 else ""} not matched to NHL players',
                                       f'{e(", ".join(nes[:4]))} – not counted in projections', _fan_nav_saite("my-team", "Open ›", **lg_)))
    if fan_sezona_beigusies():                                               # (v1.1.161) regulārā sezona beigusies – līgā vairs nav ko darīt
        o["darbi"] = [d_ for d_ in o["darbi"] if d_[2] in ("League", "Setup")]
    _fan_slept_dalit(o)                                                      # (v1.1.164) paslēptie – neskaitās un nav redzami
    return o


FAN_AF_GRUPAS = [("now", "Now", "#f87171"), ("puck", "Before puck", "#fbbf24"), ("week", "This week", "#22d3ee"), ("opt", "Optional", "#94a3b8")]


def _fan_af_grupa(p_, c_, w_):
    """Action feed laika līnijas grupa: now / puck (pirms pirmās spēles) / week / opt."""
    if w_ == "Tonight":
        return {"r": "now", "a": "puck"}.get(c_, "opt")
    if w_ in ("League", "Setup") or p_ == 0:
        return "now"
    return "opt" if p_ >= 5 else "week"


# ---------------------------------------------------------------- (v1.1.164) Action feed: uzdevumu var paslēpt (×)
# fan_iest()["slept"] = {"<līga>.<veids>.<spēlētāju id>": "2026-12-23"} – datums (ET), no kura uzdevums atkal redzams: steidzamie un šovakara – nākamajā
# spēļu dienā, nedēļas – nākamajā nedēļā. Paslēpj tikai šajā lapā, platformā nekas nemainās. Tas pats uzdevums = tā pati līga, veids un spēlētāji
# (vai daļa no tiem); ja klāt nāk cits spēlētājs vai situācija kļūst nopietnāka (cits veids), uzdevums parādās no jauna.
_FAN_UZD_VEIDI = (("inj", r"^Injured in your active lineup"), ("nsx", r"not expected to start"), ("ns", r"will not start"), ("gsx", r"expected to start"),
                  ("st", r"^Start\b"), ("pilns", r"every slot they fit"), ("ir", r"^Move .+ to IR"), ("add", r"^(Add |Best move)"), ("brv", r"open slots? tonight"),
                  ("beh", r"^Behind in"), ("sw", r"^Swing categories"), ("tuvs", r"^Close matchup"), ("gmin", r"^Goalie minimum"), ("upd", r"^Roster last updated"),
                  ("nes", r"not matched to NHL"))
_FAN_X_SVG = ('<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" aria-hidden="true">'
              '<path d="M6 6l12 12M18 6 6 18"/></svg>')


def _fan_uzd_liga(sn):
    """Pastāvīga īsa līgas atslēga (platforma, līga un komanda; ar roku ievadītai – tās uid)."""
    lg = sn.get("liga") or {}
    a = f'{sn["avots"]}:{lg.get("id")}:{lg.get("komanda")}' if fan_ir_platforma(sn.get("avots")) else f'rok:{sn.get("uid") or sn.get("nos_l") or ""}'
    return f"{zlib.crc32(a.encode()):08x}"


def _fan_uzd_teksts(t_):
    """Uzdevuma virsraksts bez HTML (līdz pirmajai jaunajai rindai)."""
    return _html.unescape(_re_af.sub(r"<[^>]+>", "", t_.split("<br", 1)[0])).strip()


def _fan_uzd_atsl(o, x):
    """Uzdevuma atslēga paslēpšanai; "" – paslēpt nevar (kļūda līgas ielādē, nepabeigta iestatīšana)."""
    if x[2] in ("League", "Setup") or not o.get("lid"):
        return ""
    tx = _fan_uzd_teksts(x[4])
    ids = sorted({int(n) for n in _re_af.findall(r"[?;&][pg]=(\d+)", x[4].split("<br", 1)[0])})
    v_ = next((v for v, rx in _FAN_UZD_VEIDI if _re_af.search(rx, tx)), "") or f'x{zlib.crc32(_re_af.sub(r"[(].*?[)]|[0-9.%]+", "", tx).encode()):08x}'
    return f'{o["lid"]}.{v_}.{"-".join(map(str, ids))}'


def _fan_uzd_diena(x):
    """Vai uzdevumu paslēpj līdz rītdienai (steidzamie un šovakara); pārējos – līdz nākamajai nedēļai."""
    return x[2] == "Tonight" or _fan_af_grupa(x[0], x[1], x[2]) in ("now", "puck")


def _fan_slept_sedz(slepta, atsl):
    """Vai paslēptais uzdevums attiecas arī uz `atsl`: tā pati līga un veids, un neviena jauna spēlētāja."""
    a, b = slepta.split("."), atsl.split(".")
    return a[:2] == b[:2] and set(b[2].split("-")) - {""} <= set(a[2].split("-"))


def _fan_slept_dalit(o):
    """Sadala uzdevumus: o["darbi"] – redzamie (pēc tiem skaita "N to do"), o["visi"] – visi pēc kārtas: (uzdevums, atslēga, paslēpts līdz | "")."""
    sod = fan_sodien().isoformat()
    akt = {a: d for a, d in (fan_iest().get("slept") or {}).items() if d > sod}
    o["visi"] = []
    for x in o["darbi"]:
        a = _fan_uzd_atsl(o, x)
        o["visi"].append((x, a, max((d for s_, d in akt.items() if _fan_slept_sedz(s_, a)), default="") if a else ""))
    o["darbi"] = [x for x, _a, d in o["visi"] if not d]


def fan_slept_izpildit():
    """Action feed × / Undo / Show (kodols/meklesana.py, "h:…") – kad iestatījumi jau ir nolasīti. Sauc fan_kratuve_sinh pirms saglabāšanas."""
    lapa_ = str(getattr(globals().get("lapas"), "url_path", ""))
    if (st.session_state.get("_fan_slept_ped") or ("", lapa_))[1] != lapa_:      # "Undo" rinda – tikai lapā, kurā paslēpa
        st.session_state.pop("_fan_slept_ped", None)
        st.session_state.pop("_fan_slept_radit", None)
    k = st.session_state.get("_fan_slept_req")
    if not k or not st.session_state.get("_fan_kr_ok") or st.session_state.get("_fan_demo"):
        return
    st.session_state.pop("_fan_slept_req", None)
    if k[0] == "*":
        st.session_state["_fan_slept_radit"] = k == "*1"
        return
    m = _re_af.fullmatch(r"([+-])([0-9a-f]{8}\.[a-z0-9]+\.[\d-]*)(?:\.([dn]))?", k)
    if not m:
        return
    sod = fan_sodien()
    sl = {a: d for a, d in (fan_iest().get("slept") or {}).items() if d > sod.isoformat()}
    if m[1] == "+":
        sl[m[2]] = (sod + datetime.timedelta(days=1) if m[3] == "d" else fan_pirmdiena() + datetime.timedelta(days=7)).isoformat()
        st.session_state["_fan_slept_ped"] = (m[2], lapa_)
    else:
        sl = {a: d for a, d in sl.items() if not _fan_slept_sedz(a, m[2])}
        st.session_state.pop("_fan_slept_ped", None)
    st.session_state["_fan_gist_velak"] = True                              # kontā saglabā pēc lapas uzzīmēšanas
    fan_saglabat(slept=sl)


def fan_visas_ligas_bloks():
    """(v1.1.147, makets B + E) Ja ir vismaz viena līga: "Tonight" josla ar nedēļas stabiņiem → līgu kartītes (līgas krāsa, stūru akcenti;
    vienmēr vienā rindā: 1–3 pilnas, 4 kompaktas, 5–6 mini; telefonā – ritināma rinda) → Action feed laika līnija (Now → Before puck →
    This week → Optional; viss redzams; izpildītais pazūd pēc nākamās datu ielādes; ja nekā steidzama – "You are all set").
    Atgriež True, ja līgas ir (citādi – vecais Overview ar "Make it yours")."""
    L, _i = fan_ligas()
    if not fan_vairakas_ligas():                       # free – tikai aktīvā līga
        L = [(_i, L[_i])] if L and not fan_liga_tuksa(L[_i]) else []
    else:
        L = [(k, sn) for k, sn in enumerate(L) if not fan_liga_tuksa(sn)]
    if not L:
        return False
    _fan_ov_fragments([_fan_ligas_kopsavilkums(k, sn) for k, sn in L], dict(L))
    return True


@st.fragment
def _fan_ov_fragments(kop, L):
    """Overview saturs. (v1.1.165) Fragments: spēļu laikā pārlasa rezultātu un pārzīmējas pats (tiesraide.py), bez visas lapas pārrēķina.
    kop – līgu kopsavilkumi, L – {numurs: līgas iestatījumi}."""
    e = _html.escape
    if fan_live_nospiests("ov", L.values()):
        for i, o in enumerate(kop):
            if o["live_v"] != fan_live_ver(L[o["k"]]):                     # tikai līgām, kurās kaut kas mainījies
                kop[i] = _fan_ligas_kopsavilkums(o["k"], L[o["k"]])
    fan_live_zime("ov", L.values())
    ned = fan_nedela(0)
    sod = ned["sodien"]
    n = len(kop)
    # 1) Tonight + nedēļas stabiņi
    sk = ned["sk"].get(sod, 0)
    sk_v = fan_sakuma_kopsavilkums() if "fan_sakuma_kopsavilkums" in globals() else None
    pv, pirma = _fan_puck()
    nak = "" if sk else _fan_nakama_spelu_diena()                    # (v1.1.160) dienā bez spēlēm – kad nākamās
    sakusas_ = fan_sakusas()[0]
    n_beig = len(fan_beigusas() & sakusas_) // 2                    # (v1.1.158) beigušās un notiekošās atsevišķi
    n_live = len(sakusas_) // 2 - n_beig
    mani_sod = set().union(*[o["sodien"] for o in kop]) if kop else set()
    mx = max([ned["sk"].get(d, 0) for d in ned["dienas"]] + [1])
    stab = "".join(
        f'<div class="{("vg " if d in ned["vieglas"] else "") + ("sd" if d == sod else "") + (" pg" if d < sod else "")}">'
        f'<i style="height:{max(3, round(ned["sk"].get(d, 0) / mx * 46))}px"></i>{DN_EN[d.weekday()]}<br>{ned["sk"].get(d, 0)}</div>'
        for d in ned["dienas"])
    st.markdown(
        f'<div class="fn-band"><div><h3>Tonight · {DN_EN[sod.weekday()]} {sod.strftime("%b")} {sod.day}</h3><div class="m">'
        f'<span><b>{sk}</b> game{"s" if sk != 1 else ""}{" · <em>light night</em>" if sod in ned["vieglas"] else ""}{f" · {n_beig} final" if n_beig and n_beig < sk else ""}{f" · {n_live} live" if n_live else ""}</span>'
        + (f'<span>{pv} puck <b>{e(pirma)}</b></span>' if pirma else (f'<span>{"all games finished" if not n_live else "no more games to start"}</span>' if pv == "done" else ""))
        + (f'<span>next games <b>{e(nak)}</b></span>' if nak else "")
        + (f'<span>goalies <b>{sk_v[1]}/{sk_v[2]}</b></span>' if sk_v and pirma else "")
        + f'<span>your players <b>{len(mani_sod)}</b></span></div></div><div class="fn-bars">{stab}</div></div>', unsafe_allow_html=True)
    # 2) līgu kartītes – vienmēr vienā rindā
    blv = "full" if n <= 3 else ("compact" if n == 4 else "mini")
    h, akt = "", fan_ligas()[1]
    for o in kop:
        td = len([x for x in o["darbi"] if _fan_af_grupa(x[0], x[1], x[2]) != "opt"])
        h += (f'<a class="nav-a fn-gb fn-kk" style="--k:{o["kr"]}"{' data-akt="1"' if o["k"] == akt else ""}{o.get("atr", "")} data-nav="u:my-team?lg={o["k"]}" href="{e(iekseja_saite("my-team", lg=o["k"]))}" '
              f'target="_blank" rel="noopener"><div class="h"><span class="fn-pf {o["zk"]}">{e(o["zt"])}</span><span class="n">{e(o["nos"])}</span></div>'
              f'<div class="tm">{e(o["kom"])}{" · " + e(o["vieta"]) if o["vieta"] else ""}</div>{o["rinda"]}'
              f'<div class="ft"><span>{o["speles"]} GP left · {o["brivas"]} open{_fan_adds_kart(o)}</span>'
              f'<span class="td{" z" if not td else ""}">{(str(td) + " to do") if td else "✓ all set"}</span></div></a>')
    st.markdown(f'<div class="fn-gr {blv}{" tel3" if n >= 3 else ""}" style="--n:{n}">{h}</div>', unsafe_allow_html=True)
    # 3) Action feed – laika līnija
    st.markdown(fan_action_feed_html(kop, pirma), unsafe_allow_html=True)


@st.cache_data(show_spinner=False, ttl=60, max_entries=10)
def _fan_sodien_sakumi(versija, diena):
    """(v1.1.155) Šodienas (ET) spēles: {komanda: sākums UTC}."""
    kal = _fan_kal_rs()
    if kal is None or kal.empty:
        return {}
    t = pd.to_datetime(kal["sakuma_laiks_utc"], utc=True, errors="coerce")
    x = kal[t.dt.tz_convert(FAN_ET).dt.date == diena]
    o = {}
    for r in x.itertuples():
        t_ = pd.to_datetime(r.sakuma_laiks_utc, utc=True, errors="coerce")
        if pd.notna(t_):
            o[str(r.majas_komanda)] = o[str(r.viesu_komanda)] = t_
    return o


def fan_sakusas():
    """(v1.1.155) (komandas, kuru spēle šovakar jau sākusies; vai sākušās visas šodienas spēles)."""
    def _rekins():
        try:
            sk = _fan_sodien_sakumi(VERSIJA, fan_sodien())
        except Exception:
            return set(), False
        tg = pd.Timestamp.now(tz="UTC")
        x = {k for k, t in sk.items() if t <= tg}
        return x, bool(sk) and len(x) == len(sk)
    return _fan_vienreiz(("saku", VERSIJA, fan_sodien()), _rekins)


def fan_beigusas():
    """(v1.1.158) Komandas, kuru šodienas spēle ir beigusies: pēc NHL tablo (v1.1.168), rezultāts jau ir datos vai – ja tablo nav pieejams – kopš sākuma
    pagājušas 3 h 15 min."""
    def _rekins():
        try:
            d0 = fan_sodien()
            sk = _fan_sodien_sakumi(VERSIJA, d0)
        except Exception:
            return set()
        tg, tb = pd.Timestamp.now(tz="UTC"), fan_nhl_tablo(d0)
        out = {k for k, t in sk.items() if (tb[k]["st"] in ("post", "x") if k in tb else tg - t >= FAN_SPELE_BEIG)}
        raw = RAW_VISS if "RAW_VISS" in globals() else RAW
        if raw is not None and not raw.empty and "datums" in raw:
            x = raw[pd.to_datetime(raw["datums"], errors="coerce").dt.date == d0]
            out |= set(x["home_team"].astype(str)) | set(x["away_team"].astype(str))
        return out
    return _fan_vienreiz(("beig", VERSIJA, fan_sodien()), _rekins)


def fan_atlikusi_dala():
    """(v1.1.160) {komanda: cik no šovakara spēles vēl atlicis} tikai jau sāktajām spēlēm: 0 = beigusies, citādi pēc NHL tablo spēles laika (v1.1.168)
    vai – ja tablo nav pieejams – pēc pulksteņa (spēle ~2 h 35 min)."""
    def _rekins():
        try:
            sk = _fan_sodien_sakumi(VERSIJA, fan_sodien())
        except Exception:
            return {}
        tg, beig, tb = pd.Timestamp.now(tz="UTC"), fan_beigusas(), fan_nhl_tablo(fan_sodien())
        return {k: 0.0 if k in beig else tb[k]["atl"] if k in tb else min(1.0, max(0.05, 1 - (tg - t).total_seconds() / 60 / 155)) for k, t in sk.items() if t <= tg}
    return _fan_vienreiz(("atl_d", VERSIJA, fan_sodien()), _rekins)


def fan_maca_dzivs():
    """(v1.1.160) Vai aktīvās līgas mača rezultātā jau ieskaitītas arī šovakar notiekošās / beigušās spēles (ESPN "live" rezultāts)."""
    ie = fan_iest()
    d = fan_liga() if fan_ir_platforma(ie.get("avots")) else None
    if not d:
        return False
    m = ((d.get("maci") or {}).get(d.get("macu_per")) or {}).get((ie.get("liga") or {}).get("komanda"))
    return bool(m and m.get("dzivs"))


def _fan_puck_ts():
    """(v1.1.155) ("first" / "next" / "done" / "", sākums UTC | None): nākamā spēle, kas šovakar vēl nav sākusies."""
    try:
        sk = _fan_sodien_sakumi(VERSIJA, fan_sodien())
    except Exception:
        sk = {}
    if not sk:
        return "", None
    tg = pd.Timestamp.now(tz="UTC")
    vel = [t for t in sk.values() if t > tg]
    if not vel:
        return "done", None
    return ("first" if len(vel) == len(sk) else "next"), min(vel)


def _fan_puck():
    """("first" / "next" / "done" / "", laiks LV vai "") – sk. _fan_puck_ts."""
    v_, t_ = _fan_puck_ts()
    return v_, f"{t_.tz_convert(da.LV_TZ):%H:%M}" if t_ is not None else ""


def fan_atskaite_html(t):
    """(v1.1.163) Atskaite līdz spēles sākumam: "5h 12m 43s", ik sekundi atjauno lapas skripts (navigacija.py cdLaiks); uzbraucot – pulksteņa laiks."""
    tg = pd.Timestamp.now(tz="UTC")
    s = max(0, int((t - tg).total_seconds()))
    h_, m_, s_ = s // 3600, s % 3600 // 60, s % 60
    return (f'<span class="fn-cd" data-cd="{int(t.timestamp() * 1000)}" data-sv="{int(tg.timestamp() * 1000)}" title="{t.tz_convert(da.LV_TZ):%H:%M} Riga time">'
            f'{f"{h_}h " if h_ else ""}{m_:02d}m {s_:02d}s</span>')


def _fan_spelu_diena_no(no):
    """(v1.1.168) Pirmā diena ar NHL spēlēm, sākot ar dienu no (to ieskaitot), vai None (grafikā vairs nav)."""
    kal = _fan_kal_rs()
    if kal is None or kal.empty:
        return None
    d_ = pd.to_datetime(kal["datums"], errors="coerce").dt.date
    return min((x for x in d_ if pd.notna(x) and x >= no), default=None)


def _fan_nakama_spelu_diena():
    """(v1.1.160) Nākamā diena ar spēlēm: "Sat Dec 26" vai "" (grafikā vairs nav)."""
    d_ = _fan_spelu_diena_no(fan_sodien() + datetime.timedelta(days=1))
    return f"{DN_EN[d_.weekday()]} {d_:%b} {d_.day}" if d_ else ""


def _fan_pirma_spele():
    """Šovakar nākamās vēl nesākušās spēles laiks (LV) vai ""."""
    return _fan_puck()[1]


def _fan_ov_saites(h, k):
    """(v1.1.162) Overview: spēlētāja vārds atver kartīti turpat (ar šīs līgas punktiem), nevis pārceļ uz My team."""
    return _re_af.sub(r'(data-nav="u:|href="/)my-team\?(?:lg=\d+&amp;)?([pg])=', lambda m: f'{m[1]}fantasy?kl={int(k)}&amp;{m[2]}=', h or "")


def fan_action_feed_html(kop, pirma="", viena=False, tikai=None, virsr=True):
    """(v1.1.149) Action feed laika līnija (Now → Before puck → This week → Optional). viena=True – My team (tikai šī līga):
    bez līgas birkas un bez saitēm atpakaļ uz šo pašu lapu (paliek tikai Try)."""
    e = _html.escape
    n = len(kop)
    grp = {g: [] for g, _t, _c in FAN_AF_GRUPAS}
    ped, radit = (st.session_state.get("_fan_slept_ped") or ("",))[0], bool(st.session_state.get("_fan_slept_radit"))
    slepti = []                                                     # (v1.1.164) paslēptie: (kopsavilkums, uzdevums, atslēga, līdz)
    for o in kop:
        for x, a, lidz in o.get("visi") or [(x, "", "") for x in o["darbi"]]:
            if lidz:
                slepti.append((o, x, a, lidz))
                if radit or a != ped:
                    continue
            grp[_fan_af_grupa(x[0], x[1], x[2])].append((o, x, a, lidz))
    if tikai is not None:                                           # (v1.1.151) tikai dažas grupas (telefona josla augšā)
        grp = {g: (v if g in tikai else []) for g, v in grp.items()}
        if not any(grp.values()):
            return ""
    stepj = sum(1 for g in ("now", "puck", "week") for x in grp[g] if not x[3])

    def _birka(o):
        return "" if viena else f'<span class="ch" style="--k:{o["kr"]}">{e(o["nos"])}</span>'

    def _slepta(o, x, a, lidz, saraksta=False):                      # tikko paslēptais (vietā – "Undo") vai rinda paslēpto sarakstā
        d_ = datetime.date.fromisoformat(lidz)
        kad = "tomorrow" if d_ - fan_sodien() <= datetime.timedelta(days=1) else f"{DN_EN[d_.weekday()]} {d_:%b} {d_.day}"
        return (f'<div class="fn-ti-h">{_birka(o) if saraksta else ""}<span>Hidden until {kad}{"" if saraksta else ":"}</span><b>{e(_fan_uzd_teksts(x[4]))}</b>'
                f'<a class="nav-a fn-ti-u" data-nav="h:-{a}" href="#" role="button">{"Show again" if saraksta else "Undo"}</a></div>')

    def _rinda(o, x, a, lidz):
        if lidz:
            return _slepta(o, x, a, lidz)
        t_, s_, g_ = x[4], x[5], x[6]
        if viena and "tadd=" not in g_:
            g_ = ""
        t_, s_ = (t_, s_) if viena else (_fan_ov_saites(t_, o["k"]), _fan_ov_saites(s_, o["k"]))
        dn = _fan_uzd_diena(x)
        pz = f'Hide until {"tomorrow" if dn else "next week"}'
        x_ = (f'<a class="nav-a fn-ah" data-nav="h:+{a}.{"d" if dn else "n"}" href="#" role="button" aria-label="{pz}" data-pz="{pz}">{_FAN_X_SVG}</a>' if a
              else '<span class="fn-ah-t"></span>')
        return (f'<div class="fn-ti">{_birka(o)}<div class="tx"><b>{t_}</b>'
                f'{"<p>" + s_ + "</p>" if s_ else ""}</div>{g_}{x_}</div>')
    h = (f'<div class="fn-sec"><h3>Action feed</h3><span>'
         + ("this league · " if viena else "")
         + (f'{stepj} to do · done items disappear after the next update' if stepj else "nothing urgent") + '</span></div>') if virsr else ""
    if not stepj and tikai is None:
        h += (f'<div class="fn-allset"><b>✓ You are all set</b><span>Nothing {"else is " if slepti else ""}urgent in {"this league" if viena else ("your league" if n == 1 else f"all {n} leagues")}. '
              'The feed refills by itself when news arrives – starting goalies are checked every 30 minutes before games.</span></div>')
    gar = 0 if viena else max([len(str(x[0]["nos"])) for v in grp.values() for x in v] or [0])      # (v1.1.162) līgu birkas vienādā platumā – teksts vienā līnijā
    h += f'<div class="fn-tl" style="--ch:{min(160, round(gar * 6.3 + 20))}px">'
    for g, nos, kr in FAN_AF_GRUPAS:
        if not grp[g]:
            continue
        nos_ = e(nos)
        if g == "puck" and pirma:                                   # (v1.1.163) pulksteņa laika vietā – cik atlicis līdz tuvākajai spēlei
            t_p = _fan_puck_ts()[1]
            nos_ = f"{nos_} · {fan_atskaite_html(t_p) if t_p is not None else e(pirma)}"
        h += (f'<div class="fn-afg fn-afg-{g}"><div class="tg" style="--p:{kr}">{nos_}</div>'
              + "".join(_rinda(*x) for x in sorted(grp[g], key=lambda x: (x[1][0], x[0]["k"]))) + "</div>")
    h += "</div>"
    if slepti and tikai is None:
        ns = len(slepti)
        h += (f'<div class="fn-ti-s">{ns} hidden task{"s" if ns != 1 else ""} · <a class="nav-a fn-ti-u" data-nav="h:*{0 if radit else 1}" href="#" role="button">{"Close" if radit else "Show"}</a></div>'
              + ("".join(_slepta(*x, saraksta=True) for x in slepti) if radit else ""))
    return h


# ---------------------------------------------------------------- spēlētāju meklētāji lapās
_FAN_POZ_GARI = {"C": "Center", "L": "Left wing", "R": "Right wing", "D": "Defenseman"}


@st.cache_data(show_spinner=False, ttl=3600, max_entries=2)
def _fan_mekl_dati(versija):
    """(v1.1.109/111) Lapas meklētāja dati (kā augšējai lupai): laukuma spēlētāji, vārtsargi, komandas → (JSON, {id: (vārds, komanda, poz)})."""
    import json as _json
    df = _fan_adv(versija)
    it, nos = [], {}
    if not df.empty:
        for r in df.itertuples():
            ros = pd.to_numeric(getattr(r, "rostered", 0), errors="coerce")
            it.append(["p", str(int(r.player_id)), str(r.name), f"{_FAN_POZ_GARI.get(r.pos, r.pos)} · {r.team}", str(r.team),
                       int(ros) if pd.notna(ros) else 0])
            nos[int(r.player_id)] = (str(r.name), str(r.team), FAN_POZ.get(r.pos, r.pos))
    g = _fan_vartsargi_bazi(versija)
    for r in (g.itertuples() if not g.empty else []):
        if int(r.pid) not in nos:
            it.append(["g", str(int(r.pid)), str(r.name), f"Goalie · {r.team}", str(r.team), 0])
            nos[int(r.pid)] = (str(r.name), str(r.team), "G")
    for k in sorted(da.KOMANDAS):
        it.append(["t", k, da.pilns_nosaukums(k), f"Team · {k}", k, 1000])
    js = _json.dumps({"i": it, "l": {k: da.logo_url(k) for k in da.KOMANDAS}}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return js, nos


_FAN_MEKL_IELIKTS = [False]           # katrā izpildē fails tiek izpildīts no jauna → dati pārlūkā tiek ielikti vienreiz izpildē


def _fan_mekl_dati_lapa():
    """Dati pārlūkā (window.__nhlMeklFan) – vienreiz katrā lapas izpildē."""
    import streamlit.components.v1 as components
    if not _FAN_MEKL_IELIKTS[0]:
        _FAN_MEKL_IELIKTS[0] = True
        components.html(f"<script>window.parent.__nhlMeklFan = {_fan_mekl_dati(VERSIJA)[0]};</script>", height=0)
    return _fan_mekl_dati(VERSIJA)[1]


_MEKL_SVG = ('<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round">'
             '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>')


def _fan_mekl_html(data_uz, vieta, veidi="pgt", tikai=None, izsl=None, cls=""):
    e = _html.escape
    atr = f' data-tikai="{",".join(str(int(x)) for x in tikai)}"' if tikai is not None else ""
    atr += f' data-izsl="{",".join(str(int(x)) for x in izsl)}"' if izsl else ""
    return (f'<div class="mekl-inl{cls}" data-avots="__nhlMeklFan" data-uz="{e(data_uz)}" data-veidi="{e(veidi)}"{atr}>'
            f'<span class="mekl-lauks">{_MEKL_SVG}<input class="mekl-in" type="search" placeholder="{e(vieta)}" autocomplete="off" autocorrect="off" '
            'autocapitalize="off" spellcheck="false" enterkeyhint="go" aria-label="Search for a player">'
            '<span class="mekl-x" role="button" tabindex="0" aria-label="Clear">×</span></span>'
            '<span class="mekl-sar" role="listbox"></span></div>')


def fan_meklesana(lapa_url, vieta="Search for a player…"):
    """(v1.1.109) Meklētājs lapā (viens spēlētājs): izvēle → navIet("u:<lapa>?p=<id>"). Tikai laukuma spēlētāji un komandas."""
    _fan_mekl_dati_lapa()
    st.markdown(_fan_mekl_html(f"u:{lapa_url}?p=", vieta, veidi="pt"), unsafe_allow_html=True)


def fan_mekl_lauks(atsl, vieta="Search for a player…", tikai=None, izsl=None, virsraksts=None):
    """(v1.1.111) Meklētājs vairākiem spēlētājiem: izvēlētie – čipi ar × (session_state[atsl] = [id, ...]); pievieno / noņem caur
    navIet("s:<atsl>:+<id>" / "-<id>") → kodols/meklesana.py _mekl_iet (MEKL_SARAKSTI). tikai – atļautie id; izsl – izslēgtie."""
    e = _html.escape
    nos = _fan_mekl_dati_lapa()
    vert = [int(x) for x in (st.session_state.get(atsl) or [])]
    if st.session_state.get("_fan_demo"):                              # (v1.1.117) Pro priekšskatījums
        vert = list((st.session_state["_fan_demo"].get("_lauki") or {}).get(atsl, []))
    cipi = "".join(
        f'<span class="mekl-cip"><img src="{e(da.logo_url(nos[x][1]))}" alt=""><b>{e(nos[x][0])}</b><small>{e(nos[x][1])} · {e(nos[x][2])}</small>'
        f'<a class="nav-a mekl-cip-x" data-nav="s:{e(atsl)}:-{x}" href="#" title="Remove" aria-label="Remove">×</a></span>'
        for x in vert if x in nos)
    izsl_ = list(izsl or []) + vert
    tik_ = [x for x in tikai if x not in vert] if tikai is not None else None
    st.markdown((f'<div class="mekl-virs">{e(virsraksts)}</div>' if virsraksts else "")
                + _fan_mekl_html(f"s:{atsl}:+", vieta, tikai=tik_, izsl=izsl_, cls=" pl")
                + (f'<div class="mekl-cipi">{cipi}</div>' if cipi else ""), unsafe_allow_html=True)
    return vert


def _fan_demo_baze(versija, df):
    """Stabili spēlētāji demo sastāviem (20+ spēles) ar _fp – punkti spēlē. (v1.1.161) Sezonas sākumā (vēl nav 20 spēļu) – sagaidāmie punkti
    spēlē tiem, kas regulāri spēlēja pagājušajā sezonā; citādi Pro priekšskatījums pirmajos mēnešos būtu tukšs."""
    gp = pd.to_numeric(df["s_gp"], errors="coerce").fillna(0)
    x = df[gp >= 20].copy()
    if len(x) >= 200:
        return x.assign(_fp=pd.to_numeric(x["s_pts"] if "s_pts" in x.columns else x.get("s_p", 0), errors="coerce").fillna(0) / x["s_gp"])
    x, lk = df[(gp >= 20) | (df["iepr_gp"] >= 40)].copy(), _fan_likmes(versija)
    return x.assign(_fp=x["player_id"].map(lk["pts"]).fillna(0.0) if not lk.empty else 0.0)


@st.cache_data(show_spinner=False, ttl=3600, max_entries=2)
def _fan_demo_sastavs(versija):
    """(v1.1.117) Demo sastāvs Pro priekšskatījumam: stabili spēlētāji pa pozīcijām + 2 vārtsargi; demo maiņa Trade analyzer."""
    df = _fan_adv(versija)
    if df.empty:
        return [], [], []
    x = _fan_demo_baze(versija, df)
    ids = []
    for poz, n in (("C", 3), ("L", 3), ("R", 3), ("D", 5)):
        ids += [int(v) for v in x[x["pos"] == poz].sort_values("_fp", ascending=False)["player_id"].iloc[8:8 + n]]
    g = _fan_vartsargi_bazi(versija)
    if not g.empty:
        ids += [int(v) for v in g.sort_values("dala", ascending=False)["pid"].iloc[4:6]]
    dod = ids[1:3]
    san = [int(v) for v in x.sort_values("_fp", ascending=False)["player_id"].iloc[2:3]]
    return ids, dod, san


@st.cache_data(show_spinner=False, ttl=3600, max_entries=2)
def _fan_demo_pretinieks(versija):
    """(v1.1.131) Demo pretinieks: nākamie stabilie spēlētāji pa pozīcijām + 2 vārtsargi."""
    df = _fan_adv(versija)
    if df.empty:
        return []
    x = _fan_demo_baze(versija, df)
    ids = []
    for poz, n in (("C", 3), ("L", 3), ("R", 3), ("D", 5)):
        ids += [int(v) for v in x[x["pos"] == poz].sort_values("_fp", ascending=False)["player_id"].iloc[14:14 + n]]
    g = _fan_vartsargi_bazi(versija)
    if not g.empty:
        ids += [int(v) for v in g.sort_values("dala", ascending=False)["pid"].iloc[7:9]]
    return ids


def fan_pro_demo(url):
    """(v1.1.117) Free plānā zem Pro kartītes – īstā lapa uz demo sastāva, aizmiglota un neaktīva (redzams, ko iegūst ar Pro)."""
    ids, dod, sa_ = _fan_demo_sastavs(VERSIJA)
    if not ids:
        return
    st.markdown('<style>.st-key-pro_demo { filter: blur(4px) saturate(.9); opacity: .7; pointer-events: none; user-select: none; max-height: 1050px;'
                ' overflow: hidden; -webkit-mask-image: linear-gradient(#000 65%, transparent); mask-image: linear-gradient(#000 65%, transparent);'
                ' margin-top: 10px; }</style><div class="pro-demo-v">Preview with a sample team</div>', unsafe_allow_html=True)
    pret = ids[3:] + ids[:3]                                   # (v1.1.131) demo pretinieks (cits sastāva sakārtojums – tikai priekšskatījumam)
    pret = _fan_demo_pretinieks(VERSIJA) or pret
    st.session_state["_fan_demo"] = {"avots": "manual", "manual": ids, "pret": pret, "pret_nos": "Sample opponent",
                                     "pret_ned": fan_nedela(0)["dienas"][0].isoformat(), "_lauki": {"fan_tr_a": dod, "fan_tr_b": sa_}}
    plans0 = st.session_state.get("abonements")
    st.session_state["abonements"] = "pro"                     # priekšskatījums rāda pilno Pro skatu (tikai šīs izpildes laikā)
    try:
        with st.container(key="pro_demo"):
            if url == "my-team":
                lapa_fan_komanda()
            elif url == "trade-analyzer":
                lapa_fan_maina()
            elif url == "fantasy-card":
                lapa_fan_karte()
    finally:
        st.session_state.pop("_fan_demo", None)
        st.session_state["abonements"] = plans0
