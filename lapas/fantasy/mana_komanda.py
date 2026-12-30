# NHL stats – lapas/fantasy/mana_komanda.py: Fantasy "My team" (kopš v1.1.79) – ESPN līgas imports, sastāvs ar roku,
# Roster optimizer (/my-team), bloks "Your week" Overview augšā, Action feed. Fantasy card (/fantasy-card) – kopš v1.1.164 failā karte.py.
# (v1.1.169) Labākos papildinājumus rāda Pickups lapa (pickups.py); My team – mačs, uzdevumi, sastāvs un šaura josla ar izmēģinātajām maiņām.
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
    ir_r, no_ir = ({m[p["ext_id"]] for p in t["sastavs"] if p["ext_id"] in m and p.get(k)} for k in ("ir_rit", "no_ir"))      # (v1.1.184) pārcelts uz IR / no IR
    s_rit = {m[p["ext_id"]]: p["slots_rit"] for p in t["sastavs"] if p["ext_id"] in m and p.get("slots_rit")}
    sod = fan_sodien()
    for r in rr:                                                   # (v1.1.150) ESPN "Can't drop" – neiesaka izmest
        if r["pid"] in nedr:
            r["drop_ok"] = False
        if r["pid"] in rit:
            r["no_d"] = sod + datetime.timedelta(days=1)
        if r["pid"] in aiz:
            r["lidz_d"], r["drop_ok"] = sod, False
        if r["pid"] in ir_r:                                       # platformā jau pārcelts – vietu sastāvā no rītdienas neaizņem ("ir_v" – kā IR vieta sastāvam ar roku)
            r["ir_v"] = r["ir_rit"] = True
        if r["pid"] in no_ir:
            r["no_ir"] = True
        if r["pid"] in s_rit:
            r["slots_rit"] = s_rit[r["pid"]]
    return rr


def _fan_paliek(r):
    """(v1.1.161) Spēlētājs paliek komandā (nav platformā jau izmests)."""
    return not r.get("lidz_d")


FAN_SARGATS = 80          # (v1.1.156) spēlētāju, kas ir ≥ 80 % ESPN līgu, neiesaka izmest (mazās līgās robeža ir augstāka – _fan_sargats)


def _fan_sargats():
    """(v1.1.184) No cik % paņemtu spēlētāju neiesaka izmest. ESPN procenti nāk no ~10 komandu līgām: tur 80 % ir apmēram 57 % vietā pēc popularitātes no
    visiem, kas līgā ir sastāvos. 4–8 komandu līgā virs 80 % ir gandrīz katrs sastāvā, tāpēc robežu ņem tajā pašā vietā pēc kārtas (4 komandas – ~96 %);
    citādi lapa nekad nevienu neieteiktu izmest un gājienu nebūtu."""
    d = (fan_liga() if fan_ir_platforma(fan_iest().get("avots")) else None) or {}
    n = len(d.get("komandas") or []) * sum(int(v) for k, v in (d.get("vietas") or {}).items() if k != "IR")

    def _rekins():
        es = _fan_espn(VERSIJA)
        r = pd.to_numeric(es["rostered"], errors="coerce").dropna().sort_values(ascending=False) if not es.empty and "rostered" in es else []
        i = max(0, round(0.57 * n) - 1)
        return min(99, max(FAN_SARGATS, int(r.iloc[i]))) if len(r) > i else FAN_SARGATS
    return _fan_vienreiz(("sargats", VERSIJA, n), _rekins) if n else FAN_SARGATS


def _fan_ir_vesels(r):
    """(v1.1.176) Vesels (vai DTD) spēlētājs platformas IR vietā. Kamēr viņš tur ir, ESPN nepieņem nevienu pievienošanu, un, atgriežoties sastāvā,
    viņš aizņem vietu – tāpēc viņu skaita kā jau esošu sastāvā."""
    return r.get("slots") == "IR" and str(r["statuss"]) in ("ACTIVE", "DAY_TO_DAY") and _fan_paliek(r)


def _fan_uz_ir(rindas, vietas):
    """(v1.1.156) Traumētie, kurus var pārcelt uz brīvu IR vietu – tas atbrīvo vietu sastāvā, nevienu neizmetot.
    (v1.1.160) ESPN IR vietā drīkst likt gan IR, gan OUT (vispirms ilgi traumētos – IR)."""
    if not any(r.get("slots") for r in rindas):
        return []
    n = int((vietas or {}).get("IR", 0)) - sum(1 for r in rindas if (r.get("slots") == "IR" or r.get("ir_rit")) and _fan_paliek(r) and not _fan_ir_vesels(r))
    k_ = [r for r in rindas if r.get("slots") not in (None, "IR") and not r.get("ir_rit") and str(r["statuss"]) in ("INJURY_RESERVE", "OUT") and _fan_paliek(r)]
    return sorted(k_, key=lambda r: str(r["statuss"]) != "INJURY_RESERVE")[:max(0, n)]


def _fan_nesasaistito_skaits(rindas):
    """(v1.1.160) Cik manas platformas komandas spēlētāju (ne IR vietā) lietotne neatpazina – tie nav rindās, bet vietu sastāvā aizņem."""
    return sum(1 for p in _fan_nesasaistitie_sar(rindas) if p.get("slots") != "IR" and not p.get("ir_rit"))


def _fan_nesasaistitie_sar(rindas):
    """(v1.1.176) Šie spēlētāji paši (platformas sastāva ieraksti) – sastāva tabulā viņiem ir sava rinda."""
    if not any(r.get("slots") for r in rindas):
        return []
    d, li = fan_liga(), fan_iest().get("liga") or {}
    t = next((t for t in (d or {}).get("komandas", []) if t["id"] == li.get("komanda")), None)
    if t is None:
        return []
    m = fan_uz_nhl(d.get("platforma"))
    return [p for p in t["sastavs"] if p["ext_id"] not in m and not p.get("aiziet")]


def _fan_pilns(rindas, vietas, papild=0, ar_ir=True):
    """(v1.1.150) Sastāvs pilns (bez IR vietām) – pievienojot kādu, platformā kāds jāizmet.
    (v1.1.156) ar_ir – ja kādu var pārcelt uz brīvu IR vietu, sastāvs nav pilns."""
    lim = sum(int(v) for k_, v in (vietas or {}).items() if k_ != "IR")
    n = sum(1 for r in rindas if (r.get("slots") != "IR" or _fan_ir_vesels(r)) and not r.get("ir_v") and _fan_paliek(r)) - (len(_fan_uz_ir(rindas, vietas)) if ar_ir else 0)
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
    kopumā (FP/G) nav labāki par pievienojamo un nav plaši paņemti (≥ 80 % ESPN līgu; _fan_sargats)."""
    sl = _fan_sargats() if sargat else 101
    k_ = [r for r in rindas if not r["varts"] and r.get("slots") != "IR" and not r.get("ir_v") and r.get("drop_ok", True) and not r.get("jauns")
          and r["pid"] not in izsl and (fpx is None or r["fp"] < float(fpx)) and (r.get("rost") or 0) < sl]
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
    d = (fan_liga() if fan_ir_platforma(fan_iest().get("avots")) else None) or {}
    x, sod = datetime.date.fromisoformat(d["pievieno_no"]) if d.get("pievieno_no") else None, fan_sodien()
    if x and x > sod:
        return x
    if d.get("platforma") == "espn" and fan_sakusas()[0]:               # (v1.1.169) spēle tikko sākusies, bet ielādētie līgas dati vēl ir no brīža pirms tās
        try:
            if pd.Timestamp(d.get("ielade")) < min(_fan_sodien_sakumi(VERSIJA, sod).values()) + pd.Timedelta(minutes=3):
                return sod + datetime.timedelta(days=1)
        except Exception:
            pass
    return None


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


def _fan_izmest(rindas, pid):
    """(v1.1.169) Sastāvs pēc spēlētāja izmešanas. ESPN pēc dienas pirmās spēles viņu noņem tikai nākamajā dienā – šovakar viņš vēl skaitās
    (tāpat, ja viņa paša spēle jau ir sākusies)."""
    m = next((r for r in rindas if r["pid"] == pid), None)
    if m is None:
        return list(rindas)
    if fan_pievieno_no() is None and not (m.get("slots") and m["team"] in fan_sakusas()[0]):
        return [r for r in rindas if r["pid"] != pid]
    return [dict(r, lidz_d=fan_sodien(), drop_ok=False) if r["pid"] == pid else r for r in rindas]


def _fan_kat_svari(k0):
    """(v1.1.169) Cik katra kategorija šobrīd sver mačā (iespējas pieaugums uz vienu rādītāja vienību) – ātrai kandidātu atlasei."""
    out = {}
    for (k, a_, b_, _p), sd in zip(k0["rinda"], k0["izk"]):
        if k not in ("gaa", "svp", "atoi") and a_ is not None and b_ is not None:
            out[k] = float(np.exp(-0.5 * ((a_ - b_) / sd) ** 2)) / sd
    return out


def _fan_gajiens(rindas, vietas, rez, nobide, md, k0, jauns, r, varianti, ir, wv, izvele=None):
    """Labākais no izmešanas variantiem (varianti – rindas; None – nevienu) vienam pievienojamajam: uzvaras iespēja, ja ir kategoriju mačs, citādi punkti.
    izvele – (v1.1.184) (jau ieteiktais [pievieno, izmet], {kas šovakar jāliek sastāvā}): starp praktiski vienādiem izmetamajiem (< 0,5) patur jau
    ieteikto (sk. _fan_noturet) un neiesaka izmest to, kuru "Start tonight" tikko lika likt sastāvā."""
    lab = lab_v = None
    turet, sakt = izvele or (None, ())
    for m in varianti:
        rr = _fan_izmest(rindas, m["pid"] if m else None) + [jauns]
        z = fan_optimizet(rr, vietas, nobide, rez["ned"].get("logs"))
        x = {"r": r, "drop": m, "ir": None if m else ir, "ieg": z["proj"] - rez["proj"], "sp": sum(1 for v in z["sunas"][jauns["pid"]].values() if v[0] == "S"),
             "dp": None, "kat": [], "wv": wv.get(jauns["pid"]), "varts": jauns["varts"], "jr": jauns}
        if k0:
            x["_k1"] = fan_kat_prognoze(md, rr, vietas, z, nobide, r2=k0["r2"])
            x["dp"] = (x["_k1"]["p"] - k0["p"]) * 100
        v_ = (x["dp"] if k0 else x["ieg"]) + (0.5 if turet == (jauns["pid"], int(m["pid"]) if m else 0) else 0.0) - (0.5 if m and m["pid"] in sakt else 0.0)
        if lab is None or v_ > lab_v + 1e-9:
            lab, lab_v = x, v_
    return lab


def _fan_gajieni_gatavi(out, k0, n):
    """Sakārto, atstāj n labākos un kategoriju līgā pieliek, kuras kategorijas maiņa kustina visvairāk."""
    out = sorted(out, key=lambda x: -(x["ieg"] if x["dp"] is None else x["dp"]))[:n]
    v0 = {k: (a_, p_) for k, a_, _b, p_ in k0["rinda"]} if k0 else {}
    for x in out if k0 else []:
        iz = []
        for k, a_, _b, p_ in x.pop("_k1")["rinda"]:
            a0, p0 = v0[k]
            if k in FAN_KAT_VARTS or a_ is None or a0 is None or abs(a_ - a0) < (0.1 if k == "atoi" else 0.3):
                continue
            iz.append((abs(p_ - p0), k, a_ - a0))
        x["kat"] = [(k, dv) for _w, k, dv in sorted(iz, key=lambda y: -y[0])[:4]]
    return out


def fan_gajieni(rindas, vietas, rez, kand, nobide=0, md=None, n=6, izvele=None):
    """(v1.1.156) Labākie gājieni (Action feed un Overview; tos pašus skaitļus Pickups lapā rēķina pārlūks): brīvais laukuma spēlētājs + ko izmest (ja vajag).
    [{"r": aģents, "drop": rinda | None, "ir": rinda | None, "ieg": punkti / vērtība, "sp": spēles, "dp": uzvaras iespējas izmaiņa | None,
      "kat": [(kategorija, izmaiņa)], "varts": vārtsargs?}]. Kategoriju līgā ar pretinieku kārto pēc uzvaras iespējas, citādi – pēc punktiem.
    (v1.1.169) Izmetamo kategoriju līgā izvēlas pēc uzvaras iespējas; punktu līgā atrod tiešām labākos (vispirms ieguvums bez izmešanas –
    vairāk par to maiņa dot nevar)."""
    if kand is None or kand.empty:
        return []
    wv = fan_waivers()
    pilns, ir = _fan_pilns(rindas, vietas), _fan_ir_vajag(rindas, vietas)
    uz_ir = {x["pid"] for x in _fan_uz_ir(rindas, vietas)}              # kurš iet uz IR vietu, to nevajag izmest
    kat = bool(fan_kategorijas()) and md is not None and not md.get("kluda")
    dienas, logs = set(rez["dienas"]), rez["ned"].get("logs")
    k0 = fan_kat_prognoze(md, rindas, vietas, rez, nobide) if kat else None
    lk, sv = (fan_kat_likmes(), _fan_kat_svari(k0)) if kat else ({}, {})
    kk = []
    for r in kand.itertuples():                                        # spēles, kurās viņš vēl var spēlēt
        no_ = fan_no_dienas(r.player_id, wv)
        sp_ = sum(1 for d in rez["ned"]["kom"].get(r.team, {}) if d in dienas and (no_ is None or d >= no_))
        if not sp_:
            continue
        jauns = fan_jauna_rinda(r, wv)
        if kat:
            l_ = lk.get(int(r.player_id)) or {}
            kk.append((sp_ * sum(w_ * float(l_.get(k) or 0) for k, w_ in sv.items()), r, jauns))
        else:
            kk.append((fan_optimizet(list(rindas) + [jauns], vietas, nobide, logs)["proj"] - rez["proj"], r, jauns))
    kk.sort(key=lambda x: -x[0])
    if kat:                                                            # 11 labākie uzbrucēji un 11 aizsargi (brīvās vietas bieži ir tikai vieniem)
        kk = [x for ir_d in (False, True) for x in [y for y in kk if (y[1].pos == "D") == ir_d][:11]]
    out, slieksnis = [], 0.5
    for apm, r, jauns in kk:
        if not kat and (apm <= slieksnis or (len(out) >= n and apm <= sorted((x["ieg"] for x in out), reverse=True)[n - 1])):
            break
        lab = _fan_gajiens(rindas, vietas, rez, nobide, md, k0, jauns, r, _fan_izmetamie(rindas, rez, r.fpx, uz_ir)[:3] if pilns else [None], ir, wv, izvele)
        if lab and (lab["dp"] >= 0.5 if kat else lab["ieg"] > slieksnis):
            out.append(lab)
    return _fan_gajieni_gatavi(out, k0, n)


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
    """Atlikušie papildinājumi: "3 of 4 adds left ●●●○" (nezināms – tukšs)."""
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


def _fan_gaidamie_starti(r, rez):
    """(v1.1.169) {diena: starta varbūtība} vārtsargam dienās, kurās šobrīd pievienots spēlētājs vēl var spēlēt."""
    ned = rez["ned"]
    kd, no_, saku = ned["kom"].get(r["team"], {}), r.get("no_d") or fan_pievieno_no(), fan_sakusas()[0] if r.get("jauns") else ()
    dn = [] if r["out"] else [d for d in rez["dienas"] if d in kd and (no_ is None or d >= no_) and not (d == ned["sodien"] and r["team"] in saku)]
    return {d: p_ for d in dn if (p_ := fan_vartsarga_varb(r, d)) > 0}


def _fan_vg_izmetamie(rindas, vietas, rez, sk):
    """(v1.1.169) Kuru izmest vārtsarga dēļ, kam gaidāmi sk starti: vārtsargs ar mazāk startiem vai laukuma spēlētājs ar mazāko FP/G; None – nevienu.
    Ja komandā jau ir līgas limits vārtsargu (ESPN parasti 4) – tikai vārtsargs. Plaši paņemtos (≥ 80 %) neiesaka."""
    d = fan_liga() if fan_ir_platforma(fan_iest().get("avots")) else None
    lim = ((d or {}).get("poz_lim") or {}).get("G")
    vg = [r for r in rindas if r["varts"] and _fan_paliek(r)]
    st_, sl = {r["pid"]: sum(_fan_gaidamie_starti(r, rez).values()) for r in vg}, _fan_sargats()
    vaj = sorted((r for r in vg if r.get("drop_ok", True) and not r.get("jauns") and r.get("slots") != "IR" and not r.get("ir_v")
                  and (r.get("rost") or 0) < sl and st_[r["pid"]] < sk - 0.25), key=lambda r: (st_[r["pid"]], r["fp"]))
    if lim and len(vg) >= lim:
        return vaj[:3]
    if not _fan_pilns(rindas, vietas):
        return [None]
    return vaj[:2] + sorted(_fan_izmetamie(rindas, rez, None, {x["pid"] for x in _fan_uz_ir(rindas, vietas)}), key=lambda r: r["fp"])[:3]


def fan_vartsargu_gajieni(rindas, vietas, rez, nobide=0, md=None, n=3, visi=False, izvele=None):
    """(v1.1.169) Tas pats, kas fan_gajieni, brīvajiem vārtsargiem (+ "st" – {diena: starta varbūtība}). visi – arī tie, kas neko daudz nedod."""
    from types import SimpleNamespace
    g = _fan_vartsargi_bazi(VERSIJA)
    if g.empty:
        return []
    aizn, wv, ir = fan_ligas_aiznemtie(), fan_waivers(), _fan_ir_vajag(rindas, vietas)
    g = g[~g["pid"].isin([r["pid"] for r in rindas]) & ~g["trauma"].isin(FAN_NEVESELS) & fan_vg_pietiek(g, 4)]
    g = g[~g["pid"].isin(aizn)] if aizn is not None else g[g["rost"].fillna(0) <= 50]
    kat = bool(fan_kategorijas()) and md is not None and not md.get("kluda")
    k0 = fan_kat_prognoze(md, rindas, vietas, rez, nobide) if kat else None
    kk = []
    for r in fan_sastava_rindas([int(x) for x in g["pid"]]):
        j = dict(r, jauns=True, no_d=fan_no_dienas(r["pid"], wv))
        st_ = _fan_gaidamie_starti(j, rez)
        if sum(st_.values()) > 0.05:
            kk.append((sum(st_.values()) * j["fp"], j, st_))
    out = []
    for _v, j, st_ in sorted(kk, key=lambda x: -x[0])[:7]:
        r = SimpleNamespace(player_id=j["pid"], name=j["name"], team=j["team"], pos="G", fpx=j["fp"])
        lab = _fan_gajiens(rindas, vietas, rez, nobide, md, k0, j, r, _fan_vg_izmetamie(rindas, vietas, rez, sum(st_.values())), ir, wv, izvele)
        if lab and (visi or (lab["dp"] >= 0.5 if kat else lab["ieg"] > 0.5)):
            out.append(dict(lab, st=st_))
    return _fan_gajieni_gatavi(out, k0, n)


def _fan_gajieni_pec(rindas, vietas, kand, md, pirms=(), rez=None, izvele=None):
    """(v1.1.169) Labākie gājieni (laukuma spēlētāji un vārtsargi kopā) pēc jau ieplānotajiem: pirms = [[pievieno, izmet], …] – tie paši skaitļi,
    ko rāda Pickups lapa, kad šie gājieni ir izmēģināti. kand=None – tikai labākais vārtsargs (arī tad, ja viņš daudz nedod)."""
    rr = _fan_try_sastavs(rindas, pirms) if pirms else rindas
    rz = rez or fan_maca_rez(rr, vietas, 0, fan_optimizet(rr, vietas, 0))
    if kand is None:
        return fan_vartsargu_gajieni(rr, vietas, rz, 0, md, 1, visi=True, izvele=izvele)
    k_ = kand[~kand["player_id"].isin([a for a, _d in pirms])] if pirms and not kand.empty else kand
    return sorted(fan_gajieni(rr, vietas, rz, k_, 0, md, izvele=izvele) + fan_vartsargu_gajieni(rr, vietas, rz, 0, md, izvele=izvele), key=lambda x: -(x["ieg"] if x["dp"] is None else x["dp"]))[:6]


def _fan_noturet(k, gaj):
    """(v1.1.184) Kurš gājiens ir "Best move", ja vairāki dod praktiski to pašu. Spēļu laikā skaitļi mainās ik minūti, un divi vienādi vārtsargi citādi mainītos
    vietām: patur jau ieteikto, kamēr cits nav labāks vismaz par 0,5 (% punkti vai punkti). Pirmoreiz no vienādiem ņem to, kas ir vairāk ESPN līgās (labāks arī vēlāk)."""
    if not gaj:
        return gaj
    v_, kl = (lambda x: x["ieg"] if x["dp"] is None else x["dp"]), (lambda x: (int(x["r"].player_id), int(x["drop"]["pid"]) if x["drop"] else 0))      # noqa: E731
    atm = st.session_state.setdefault("fan_ieteikts", {})
    x = next((x for x in gaj if kl(x) == atm.get(k) and v_(gaj[0]) - v_(x) < 0.5), None)
    if x is None:
        x = max((y for y in gaj if v_(gaj[0]) - v_(y) < 0.1), key=lambda y: _fan_proc(getattr(y["r"], "rostered", None) if y["r"].pos != "G" else y["jr"].get("rost")) or 0)
    atm[k] = kl(x)
    return [x] + [y for y in gaj if y is not x]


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
        return fan_espn_kom_rindas(t), vietas, f'{ie.get("lnos") or d["nos"]} · {fan_knos(ie) or t["nos"]}'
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
    kn = {"knos_id": li["komanda"]} if fan_iest().get("knos") and fan_iest().get("knos_id") is None and li.get("komanda") is not None else {}      # (v1.1.174) paša dotais nosaukums paliek līdzšinējai komandai
    li["komanda"] = v
    st.session_state["_fan_iest_atv"] = False                        # (v1.1.113) komanda izvēlēta → iestatīšana pabeigta (kompakta kartīte)
    fan_saglabat(liga=li, **kn)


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
    ap_ = ap.split(" · ")                                              # (v1.1.174) katra daļa vienā rindā – jauna rinda nesākas ar "·"
    ap_h = " ".join(f'<i style="font-style:normal;white-space:nowrap">{e(x)}{" ·" if n_ < len(ap_) else ""}</i>' for n_, x in enumerate(ap_, 1))
    zt, zk = fan_platformas_zime(ie)
    ren = st.session_state.get("_fan_ren") == i
    with st.container(key="fn_lk"):
        with st.container(horizontal=True, gap="small", key="fn_lk_r", vertical_alignment="center"):
            st.markdown(f'<div class="fn-lk fn-kk" style="--k:{fan_ligas_krasa(ie, i)}"><span class="fn-pf {zk}">{e(zt)}</span><div><b>{e(l_)}</b>'
                        f'<small>{e(k_ + " · " if k_ else "")}{ap_h}</small></div></div>', unsafe_allow_html=True)
            st.button("Edit", key="fn_lk_ed", on_click=_fan_lsw_ren, args=(i,), icon=":material/edit:", type="primary" if ren else "secondary")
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
                st.form_submit_button("Use original", key="fn_lk_o", on_click=_fan_lsw_ren_orig, args=(i,))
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
                st.button("Add another league", key="fan_liga_cita", on_click=fan_liga_pievienot, icon=":material/add:")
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
                    st.markdown('<div class="fn-pop fn-iest-pal">Paste your league\'s address from the browser. The league must be public: League → Settings → '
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
                                        ("Lineup spots", "ak" if ir_sp else "")]), unsafe_allow_html=True)
            fan_mekl_lauks("fan_man_sar", "Add a player or a team", virsraksts="Your players")
            fan_ielimet("fan_man_sar", "your team")                                 # (v1.1.135) no iekopēta lapas teksta
            if not gatavs and fan_vairakas_ligas():                                # (v1.1.132) nosaukums līgu sarakstam
                st.text_input("League name (optional)", value=ie.get("nos_l") or "", key="fan_liga_nos", max_chars=FAN_NOS_MAX,
                              placeholder="e.g. Yahoo – Friends league", on_change=lambda: fan_saglabat(
                                  nos_l=str(st.session_state.get("fan_liga_nos") or "").strip()[:FAN_NOS_MAX]))
            if ie.get("avots") == "espn":
                st.markdown('<div class="fn-pop">Your ESPN league is connected – adding players here switches this team to a hand-entered roster.</div>',
                            unsafe_allow_html=True)
            st.markdown('<div class="pg-lab">Lineup spots</div>', unsafe_allow_html=True)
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
                                        args=("fan_adds_ned", "adds_ned"))
                if not (d and d.get("gs_min") is not None):
                    with c[1 if ar_ad else 0]:
                        st.number_input("Min. goalie starts per week", 0, 20, int(ie.get("gs_min") or 0), 1, key="fan_gs_min", on_change=_fan_noteik_maina,
                                        args=("fan_gs_min", "gs_min"))
                st.markdown('<div class="fn-pop">' + ("Adds: how many players your league lets you add in a week. " if ar_ad else "")
                            + ("Goalie starts: some leagues need a minimum every week. " if not (d and d.get("gs_min") is not None) else "") + "Check your league rules. 0 = no limit.</div>", unsafe_allow_html=True)
        per0 = FAN_FP_PER.get(ie.get("fp_per") or "mix", FAN_FP_PER["mix"])
        per = izvele(fan_t("Projections use FP/G from") + (" · all your leagues" if len(fan_ligas()[0]) > 1 else ""),      # (v1.1.161) iestatījums ir kopīgs
                     list(FAN_FP_PER.values()), default=per0, key="fan_iest_per")
        if per != per0:
            fan_saglabat(fp_per=next(k for k, v in FAN_FP_PER.items() if v == per))
        st.markdown('<div class="fn-pop">Best estimate = the season with a little recent form. The most accurate in our tests.</div>', unsafe_allow_html=True)


# ---------------------------------------------------------------- (v1.1.176) sastāvs tādā pašā secībā kā platformā
# Laukuma vietas, soliņš, IR, tad vārtsargi – kā ESPN komandas lapā. Tukšajai vietai ir sava rinda ar padomu, ko darīt. Izmēģinot maiņu, izmestais paliek
# redzams (DROP) un jaunais ir zem viņa (ADD). Uzspiežot FP/G vai Proj, pārlūks rindas sakārto pēc skaitļa, vēlreiz – atpakaļ (kodols/navigacija.py: sastavs).
FAN_ROS_VIETAS = ["C", "LW", "RW", "F", "D", "UTIL"]                    # platformas secība laukuma spēlētājiem
FAN_ROS_NOS = {"C": "centers", "LW": "left wings", "RW": "right wings", "F": "forwards", "D": "defensemen", "UTIL": "any skater", "G": "goalies"}
_FAN_PL_SVG = ('<svg viewBox="0 0 14 14" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true">'
               '<path d="M7 2.5v9M2.5 7h9"/></svg>')
_FAN_SO_SVG = ('<svg class="fn-so" viewBox="0 0 14 14" width="11" height="11" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" '
               'aria-hidden="true"><path class="a" d="M4 5.5 7 2.5l3 3"/><path class="z" d="M4 8.500l3 3 3-3"/></svg>')


def _fan_ros_sloti(rindas, vietas, rit=False):
    """{spēlētājs: vieta sastāvā}. Platformai – kā tur ir; sastāvam ar roku – labākais izkārtojums pēc prognozes. rit – (v1.1.184) vietas rītdienas
    sastāvā, ja platformā tās jau ir citas: pēc tām skaita aizņemtās un tukšās vietas."""
    if rit and any(r.get("slots_rit") for r in rindas):
        return {r["pid"]: r.get("slots_rit") or r.get("slots") or "BE" for r in rindas}
    if any(r.get("slots") for r in rindas):
        return {r["pid"]: "IR" if r.get("ir_rit") else r.get("slots") or "BE" for r in rindas}      # (v1.1.184) uz IR jau pārceltais – pie IR, kaut arī stāsies spēkā rīt
    out = {r["pid"]: "IR" if r.get("ir_v") else "BE" for r in rindas}
    akt = [r for r in rindas if not r.get("ir_v") and not r["out"]]
    out.update(_fan_sadale(sorted([r for r in akt if not r["varts"]], key=lambda r: -r["fp"]), {k: int((vietas or {}).get(k) or 0) for k in FAN_SLOTU_SECIBA}))
    for r in sorted([r for r in akt if r["varts"]], key=lambda r: -r["fp"] * float(r.get("dala") or 0))[:int((vietas or {}).get("G") or 0)]:
        out[r["pid"]] = "G"
    return out


def _fan_ros_aiznemts(rindas0, sl, pari=(), jauni=None, vietas=None, kur=None):
    """{vieta: cik aizņemtas} – arī ar spēlētājiem, ko lietotne nav atpazinusi. Izmēģinātais ieņem izmestā vietu, ja tai der, citādi – soliņu; ar roku
    ievadītam sastāvam (vietas) – pirmo tukšo vietu, kur viņš der. kur: tajā ieraksta {pid: vieta}."""
    n, R = {}, {r["pid"]: r for r in rindas0}
    for v in [sl[r["pid"]] for r in rindas0 if _fan_paliek(r)] + ["IR" if p.get("ir_rit") else p.get("slots") or "BE" for p in _fan_nesasaistitie_sar(rindas0)]:
        n[v] = n.get(v, 0) + 1
    for a, d in pari:
        v = sl.get(d) if d in R and _fan_paliek(R[d]) else None
        if v:
            n[v] -= 1
        if a in (jauni or {}):
            der = lambda k: k in jauni[a]["elig"] or k == "UTIL" and not jauni[a]["varts"]      # noqa: E731
            v = v if v and der(v) else next((k for k in FAN_ROS_VIETAS + ["G"] if vietas and der(k) and n.get(k, 0) < int(vietas.get(k) or 0)), "BE")
            n[v] = n.get(v, 0) + 1
            if kur is not None:
                kur[a] = v
    return n


def _fan_ros_brivs(rindas0, vietas, aizn):
    """(cik spēlētāju sastāvā, cik drīkst būt, cik vietu brīvas) – bez IR. Negatīvs – kāds jāizmet."""
    lim, n = sum(int(v) for k, v in (vietas or {}).items() if k != "IR"), sum(v for k, v in aizn.items() if k != "IR")
    return n, lim, lim - n - sum(1 for r in rindas0 if _fan_ir_vesels(r))


def _fan_try_uz_ir(rindas0, vietas, pari, sl):
    """(v1.1.178) Izmēģināta maiņa "Nobody – move Rantanen to IR first": kurus pārceļ uz IR vietu, lai jaunajiem sastāvā ir vieta (tie paši, ko rāda panelis)."""
    n = sum(1 for a, d in pari if a and not d)
    return [r["pid"] for r in _fan_uz_ir(rindas0, vietas)][:max(0, n - max(0, _fan_ros_brivs(rindas0, vietas, _fan_ros_aiznemts(rindas0, sl))[2]))] if n else []


def _fan_sakt_tuksas(sakt):
    """(v1.1.187) Tukšās vietas, ko šovakar aizpilda "Start tonight": [(vieta, kurš tajā nonāk, kurš tāpēc tiek sastāvā), …]."""
    return [((x["caur"][-1][1], x["caur"][-1][0]) if x["caur"] else (x["k"], x["r"])) + (x["r"],) for x in (sakt or {}).values() if x["o"] is None]


def _fan_tuksas(rindas, vietas, aizn, rez, sl, sakt=None):
    """Tukšās sastāva vietas: [(vieta, spēlētājs no soliņa, kurš tur der un šajā nedēļā vēl spēlē, | None), …].
    (v1.1.187) sakt – šovakara pārbīdes (_fan_sakt_pari): vietu, ko tās aizpilda, nepiedāvā vēl kādam, un to, kurš jau nāk sastāvā, nepiedāvā otrreiz."""
    plans, nak = _fan_sakt_tuksas(sakt), {x["r"]["pid"] for x in (sakt or {}).values()}
    sols = sorted([r for r in rindas if r["pid"] not in nak and sl.get(r["pid"], "BE") == "BE" and not r["out"] and _fan_paliek(r) and rez["proj_sp"].get(r["pid"], 0) > 0],
                  key=lambda r: -rez["proj_sp"][r["pid"]])
    out = []
    for k in FAN_ROS_VIETAS + ["G"]:
        for _ in range(max(0, int((vietas or {}).get(k) or 0) - aizn.get(k, 0))):
            i = next((i for i, x in enumerate(plans) if x[0] == k), None)
            if i is not None:
                out.append((k, plans.pop(i)[1]))
                continue
            c = next((r for r in sols if (k in r["elig"] or k == "UTIL" and not r["varts"])), None)
            if c is not None:
                sols.remove(c)
            out.append((k, c))
    return out


def _fan_dienu_teksts(pid, rez):
    """Kad viņš vēl spēlē: "Sat and Sun"."""
    d_ = [DN_EN[d.weekday()] for d in rez["dienas"] if rez["sunas"].get(pid, {}).get(d, ("",))[0] in ("S", "B")]
    return " and ".join([", ".join(d_[:-1]), d_[-1]] if len(d_) > 1 else d_)


def _fan_sastavs_bloks(rindas0, rindas, pari, vietas, rez, nob, plat, viet):
    """Virsraksts (cik vietu aizņemts) un sastāva tabula. rindas0 – īstais sastāvs, rindas – ar izmēģinātajām maiņām."""
    e, ie, ned = _html.escape, fan_iest(), rez["ned"]
    sod, forma, sl = ned["sodien"], fan_forma(), _fan_ros_sloti(rindas0, vietas)
    pn = fan_platformas_nos(ie.get("avots")) if plat else ""
    t_in, t_out = [a for a, _d in pari if a], [d for _a, d in pari if d]
    R, jauni = {r["pid"]: r for r in rindas}, {r["pid"]: r for r in rindas if r["pid"] in t_in}
    R_out = {r["pid"]: r["varts"] for r in rindas0}
    kur, uz_ir, slr = {}, _fan_try_uz_ir(rindas0, vietas, pari, sl), _fan_ros_sloti(rindas0, vietas, True)
    sl.update({p_: "IR" for p_ in uz_ir})
    slr.update({p_: "IR" for p_ in uz_ir})
    aizn = _fan_ros_aiznemts(rindas0, slr, pari, jauni, None if any(r.get("slots") for r in rindas0) else vietas, kur)
    sk, lim, brv = _fan_ros_brivs(rindas0, vietas, aizn)
    sakt = _fan_sakt_pari(rindas0, rez, vietas) if nob == 0 else {}        # (v1.1.184) kas šovakar jāliek sastāvā un kura vietā – tie paši pāri, kas Action feed
    sakt_p = {i: x for i, x in sakt.items() if all(q["pid"] in R and q["pid"] not in t_out for q in [x["r"]] + [m for m, _k in x["caur"]])}      # bez tiem, kurus izmēģina izmest
    tuk, caur_r = _fan_tuksas(rindas, vietas, aizn, rez, slr, sakt_p), {m["pid"]: r for _k, m, r in _fan_sakt_tuksas(sakt_p) if m is not r}
    viet_c = any(int(vietas.get(k) or 0) for k in ("C", "LW", "RW"))      # līgā ir atsevišķas C / LW / RW vietas – rāda visas, kas der

    uz_sola = {x["o"]["pid"]: x["r"] for x in sakt.values() if x["o"] is not None}

    def _brid(r):                                                          # spēlē šovakar, bet platformā uz soliņa
        return r["pid"] in sakt

    def sp(r, zem=""):
        poz = "/".join(k for k in ["C", "LW", "RW", "D", "G"] if k in r["elig"]) if viet_c and not r["varts"] else r["pos"]
        h = fan_speletajs_suna({"player_id": r["pid"], "name": r["name"], "team": r["team"], "pos": poz or r["pos"], "status": r["statuss"], "rostered": np.nan},
                               "my-team", ar_rost=False) if not r["varts"] else (
            f'<div class="fn-pc">{fan_foto(r["pid"], r["team"])}<div class="fn-nm"><div class="fn-nr"><b>{fan_vartsarga_saite(r["pid"], r["name"], "my-team")}</b>'
            f'{fan_statuss_html(r["statuss"])}</div><small>{fan_logo(r["team"])}{e(r["team"])} · G</small></div></div>')
        lo = "" if r["varts"] or r["out"] else fan_loma_html(r["pid"])      # (v1.1.187) tikko uz / no PP1 vai augšējām maiņām
        return h.replace("</small>", (zem or (forma.get(r["pid"], "") if not r["out"] else "")) + lo + "</small>", 1)

    def rv(t, kl, pask):                                                   # vieta rindas sākumā
        return f'<span class="fn-rv{" " + kl if kl else ""}"' + (f' title="{e(pask)}"' if pask else "") + f'>{e(t)}</span>'
    rindu, i_ = [], [0]

    def tr(vieta_h, suna, klase="", r=None, dienas=None, proj=None, tx=None):
        a = f' data-i="{i_[0]}"' + (f' data-v="{int(r["varts"])}" data-f="{r["fp"]:.3f}" data-p="{proj or 0:.3f}"' if r is not None else ' data-e="1"')
        i_[0] += 1
        pc = suna.replace('<div class="fn-pc">', f'<div class="fn-pc">{vieta_h}', 1)
        rindu.append(f'<tr{a}{f" class={chr(34)}{klase}{chr(34)}" if klase else ""}><td class="l c0">{pc}</td>' + (
            f'<td class="l fn-et" colspan="{len(ned["dienas"]) + 2}">{tx}</td>' if tx is not None else
            f'<td class="fp">{fan_sk(r["fp"])}</td>' + "".join(f'<td class="c{" sd" if d == sod else ""}">{h_}</td>' for d, h_ in zip(ned["dienas"], dienas))
            + f'<td class="b">{fan_sk(proj, "{:.1f}") if proj is not None else "–"}</td>') + "</tr>")

    def speletajs(r, v, gr):
        """Viena spēlētāja rinda (gr – klase grupas pirmajai rindai) un zem viņa – izmēģinātais, kas nāk viņa vietā."""
        pid, izm = r["pid"], r["pid"] in t_out
        q = R.get(pid)                                                     # izmestais ar jau slēgtu dienu sastāvā vēl skaitās līdz šīsdienas beigām
        kd = ned["kom"].get(r["team"], {})
        dn = [_fan_suna_html(*rez["sunas"][pid].get(d, ("", "")), d, ned, r) if q is not None and not (q.get("lidz_d") and d > q["lidz_d"]) else
              _fan_suna_html("X" if d in kd else "", ("" if kd[d][1] else "@") + kd[d][0] if d in kd else "", d, ned) for d in ned["dienas"]]
        lab = "Bench" if v == "BE" else v
        if izm or r.get("lidz_d"):
            vh = rv("DROP", "z", "You are trying to drop him" if izm and not r.get("lidz_d") else "You dropped him – he counts only until the end of today")
        elif pid in uz_ir:
            vh = rv("IR", "a", f"Move him to the IR spot{f' in {pn}' if pn else ''} first. That frees the roster spot for the new player")
        elif r.get("no_d"):
            d_ = _fan_spelu_diena_no(r["no_d"]) or r["no_d"]              # (v1.1.168) pirmā diena ar spēlēm, ne vienkārši rītdiena
            kad_ = f"{DN_EN[d_.weekday()]} {d_.day}"
            vh = (rv(lab, "t", f"You moved him out of IR after today's games started – he can play from {kad_}") if r.get("no_ir") else
                  rv("NEW", "t", f"You added him after today's games started – he can play from {kad_}"))
        elif r.get("ir_rit"):                                              # (v1.1.184) platformā jau pārcelts, stājas spēkā nākamajā dienā
            d_ = _fan_spelu_diena_no(sod + datetime.timedelta(days=1)) or sod + datetime.timedelta(days=1)
            vh = rv("IR", "", f"You moved him to IR{f' in {pn}' if pn else ''} – it counts from {DN_EN[d_.weekday()]} {d_.day}")
        else:
            vh = rv(lab, ("bn" if v == "BE" else "") + (" w" if _brid(r) else ""), (("On your bench" + (" – but he plays tonight" if _brid(r) else "")) if v == "BE" else
                    "On injured reserve" if v == "IR" else f"In your {v} spot") + (f" in {pn}" if pn else (" – best lineup by our projection" if v not in ("BE", "IR") else "")))
        uzv = lambda q: str(q["name"]).split(" ", 1)[-1]                   # noqa: E731
        zem = (f'<span class="fn-fo m fn-iro" title="{e(pn) or "Your league"} lets you add nobody while a healthy player is in an IR spot">MOVE OUT OF IR</span>' if _fan_ir_vesels(r) and not izm else
               '<span class="fn-fo m fn-iro">MOVE TO IR</span>' if pid in uz_ir else
               f'<span class="fn-fo" title="{e(_fan_sakt_teksts(sakt[pid]))}">{"START FOR " + e(uzv(sakt[pid]["o"]).upper()) if sakt[pid]["o"] is not None else "START TONIGHT"}</span>' if pid in sakt and not izm else
               f'<span class="fn-fo m fn-iro" title="{e(uz_sola[pid]["name"])} should play in this spot tonight">BENCH TONIGHT</span>' if pid in uz_sola and not izm else "")
        tr(vh, sp(r, zem), " ".join(x for x in (gr, "fn-out" if izm or r.get("lidz_d") else "fn-hl" if _brid(r) else "") if x), r, dn, None if izm and q is None else rez["proj_sp"].get(pid, 0))
        a = next((a for a, d in pari if d == pid and a in jauni and jauni[a]["varts"] == r["varts"]), None)
        if a:
            jauns(jauni.pop(a))

    def jauns(r, gr=""):
        dn = [_fan_suna_html(*rez["sunas"][r["pid"]].get(d, ("", "")), d, ned, r) for d in ned["dienas"]]
        tr(rv("ADD", "a", "You are trying this player – he is not on your team"), sp(r), (gr + " fn-in").strip(), r, dn, rez["proj_sp"].get(r["pid"], 0))

    def tuksa(v, n, tx, isi, gr="", kl=""):
        tr(rv("Bench" if v == "BE" else v, "bn" if v == "BE" else "", ""), f'<div class="fn-pc"><span class="fn-ft0"></span><div class="fn-nm"><div class="fn-nr"><b>{"Empty" if n < 2 else f"{n} empty"}</b></div>'
           f'<small>{isi}</small></div></div>', " ".join(x for x in (gr, "fn-em", kl) if x), tx=tx)
    def poga(k=""):                                                        # G vai D vietai panelis uzreiz rāda tikai vārtsargus / aizsargus
        t_ = k if k in ("G", "D") else "1"
        return (f'<a class="nav-a fn-tryb" data-nav="u:my-team?tat={t_}" href="{e(iekseja_saite("my-team", tat=t_))}" target="_blank" rel="noopener">{_FAN_PL_SVG}'
                f'Add a {"goalie" if k == "G" else "player"}</a>')
    liek_pogu, teikts = [brv], []

    def brivi_tx(n):                                                       # garais teikums – tikai pirmajā brīvajā rindā
        if teikts:
            return ""
        teikts.append(1)
        return "You have a free roster spot – add a player and nobody has to go. " if n == 1 else f"You have {n} free roster spots – add players and nobody has to go. "

    def tuksas_rindas(k, gr):
        L = [c for v, c in tuk if v == k]
        for j, c in enumerate(L if len(L) < 3 else L[:1]):
            n = 1 if len(L) < 3 else len(L)
            if c is not None:
                isais = f'{c["name"][0]}. {c["name"].split(" ", 1)[-1]}'
                tx = f'{f"Empty in {e(pn)}. " if pn else ""}' + (
                    f'Move <b>{e(c["name"])}</b> here from your {sl[c["pid"]]} spot – that makes room for <b>{e(caur_r[c["pid"]]["name"])}</b> tonight.' if c["pid"] in caur_r else
                    (f'<b>{e(c["name"])}</b> would fit here' if c["pid"] in t_in else f'Move <b>{e(c["name"])}</b> here from your bench') + f' – he plays {_fan_dienu_teksts(c["pid"], rez)}.')
                pb = liek_pogu[0] > 0                                       # reizē ir arī brīva sastāva vieta (piem., 21 / 22)
                if pb:
                    liek_pogu[0] -= 1
                    tx += f' A roster spot is free too: {poga(k)}'
                tuksa(k, n, tx, f'Put {e(isais)} here{" " + poga(k) if pb else ""}', gr if j == 0 else "")
            elif liek_pogu[0] > 0:
                liek_pogu[0] -= n
                tuksa(k, n, brivi_tx(brv) + poga(k), poga(k), gr if j == 0 else "", "br")
            else:
                tuksa(k, n, "Nobody on your bench can play here " + ("this week." if nob == 0 else "next week."), "Nobody on your bench fits", gr if j == 0 else "", "ir")
    nes = _fan_nesasaistitie_sar(rindas0)

    def nezinamie(k, gr=""):
        for p in [p for p in nes if ("IR" if p.get("ir_rit") else p.get("slots") or "BE") == k and (k != "BE" or (p.get("poz") == "G") == (gr == "G"))]:
            tr(rv("Bench" if k == "BE" else k, "bn" if k == "BE" else "", ""), f'<div class="fn-pc"><span class="fn-ft0"></span><div class="fn-nm"><div class="fn-nr"><b>{e(p.get("vards") or "?")}</b></div>'
               '<small>not in our data</small></div></div>', "fn-em ir", tx=f'He is on your {e(pn)} roster, but we have no NHL data for him yet, so the projections do not count him.')
    for v in FAN_ROS_VIETAS + ["BE"]:                                      # laukuma spēlētāji
        gr = "fn-rg" if rindu else ""
        n0 = len(rindu)
        for r in sorted([r for r in rindas0 if not r["varts"] and sl[r["pid"]] == v], key=lambda r: v == "BE" and r["pos"] == "D"):      # solā – vispirms uzbrucēji, kā ESPN
            speletajs(r, v, gr if len(rindu) == n0 else "")
        nezinamie(v)
        for r in [r for r in jauni.values() if not r["varts"] and (v == "BE" or kur.get(r["pid"]) == v)
                  and not any(a == r["pid"] and d for a, d in pari)]:      # pievienotais bez izmestā (pārējie ir zem sava izmestā)
            jauni.pop(r["pid"])
            jauns(r, gr if len(rindu) == n0 else "")
        if v == "BE":
            for r in [r for r in jauni.values() if not r["varts"] and any(a == r["pid"] and R_out.get(d) for a, d in pari)]:      # izmestais ir vārtsargs
                jauni.pop(r["pid"])
                jauns(r, gr if len(rindu) == n0 else "")
            b_ = min(liek_pogu[0], max(0, int(vietas.get("BE") or 0) - aizn.get("BE", 0)))
            if b_ > 0:
                tuksa("BE", b_, brivi_tx(brv) + poga(), poga(), gr if len(rindu) == n0 else "", "br")
        else:
            tuksas_rindas(v, gr if len(rindu) == n0 else "")
    n0 = len(rindu)                                                        # IR
    for r in [r for r in rindas0 if sl[r["pid"]] == "IR"]:
        speletajs(r, "IR", "fn-rg" if len(rindu) == n0 else "")
    nezinamie("IR")
    n_ir = int(vietas.get("IR") or 0) - aizn.get("IR", 0)
    if n_ir > 0:
        uz = _fan_uz_ir(rindas, vietas)
        tuksa("IR", n_ir, (f'Move <b>{e(uz[0]["name"])}</b> here – that frees a roster spot.' if uz else f'For a player with an IR or OUT tag. He does not count in the {lim}.'),
              (f'Move {e(uz[0]["name"].split(" ", 1)[-1])} here' if uz else "For IR or OUT players"), "fn-rg" if len(rindu) == n0 else "", "" if uz else "ir")
    n0 = len(rindu)                                                        # vārtsargi – kā ESPN, pašās beigās
    for v in ("G", "BE"):
        for r in [r for r in rindas0 if r["varts"] and sl[r["pid"]] == v]:
            speletajs(r, v, "fn-rg" if len(rindu) == n0 else "")
        nezinamie(v, "G")
        if v == "G":
            for r in [r for r in jauni.values() if r["varts"] and kur.get(r["pid"]) == "G"]:
                jauns(jauni.pop(r["pid"]), "fn-rg" if len(rindu) == n0 else "")
            tuksas_rindas("G", "fn-rg" if len(rindu) == n0 else "")
    for r in list(jauni.values()):
        jauns(r, "fn-rg" if len(rindu) == n0 else "")

    # galva un pēdējā rinda – tukšās vietas spēļu dienās
    per_t = {"s": "Season", "l30": "Last 30 days", "l14": "Last 14 days"}.get(ie.get("fp_per"), "Projected")
    pask = FAN_KOL_PASK_KAT if fan_kategorijas() else FAN_KOL_PASK
    kart = " Tap to sort, tap again to go back" + (f" to the {pn} order." if pn else ".")
    kol = lambda k, nos, kl, zem="": (f'<th class="{kl}"><span class="fn-sob" role="button" tabindex="0" data-so="{k}" title="{e(fan_t(pask.get(nos, FAN_KOL_PASK[nos])) + kart)}">'      # noqa: E731
                                      f'<span>{e(fan_t(nos))}{_FAN_SO_SVG}</span>{zem}</span></th>')
    gal = ('<tr><th class="l c0">Player</th>' + kol("f", "FP/G", "fp", f'<span class="fn-per">{per_t}</span>')
           + "".join(f'<th class="c{" sd" if d == sod else ""}"' + (' title="Light night – 7 NHL games or fewer, so most teams have empty spots"' if d in ned["vieglas"] else "")
                     + f'>{DN_EN[d.weekday()]} {d.day}{" ●" if d in ned["vieglas"] else ""}</th>' for d in ned["dienas"]) + kol("p", "Proj", "b") + "</tr>")

    def dienas_tuksas(d):
        p = {k: v for k, v in rez["brivas_poz"].get(d, {}).items() if k != "G" and v > 0}
        n = rez["brivas"].get(d)
        return (f'<span class="fn-ops" title="{n} lineup spot{"s" if n != 1 else ""} with nobody playing on {DN_EN[d.weekday()]}"><span class="fn-pl o">{n}</span><small>{" · ".join(f"{v} {k}" if v > 1 else k for k, v in sorted(p.items(), key=lambda x: FAN_ROS_VIETAS.index(x[0])))}</small></span>'
                if n else ("0" if n is not None else ""))
    rindu.append('<tr class="fn-br fn-rg"><td class="c0"><b title="Lineup spots with nobody playing that day, after we set your best lineup. A free agent who plays that day fills one.">'
                 'Empty on game days</b></td><td></td>' + "".join(f'<td class="c">{dienas_tuksas(d)}</td>' for d in ned["dienas"]) + "<td></td></tr>")

    # virsraksts: cik vietu aizņemts
    zem_l = sum(int(vietas.get(k) or 0) for k in FAN_ROS_VIETAS + ["G"])
    kop_p = (f'{"Your league allows" if plat else "Your settings allow"} {lim} players: {zem_l} in the lineup and {int(vietas.get("BE") or 0)} on the bench.'
             + (" IR does not count." if int(vietas.get("IR") or 0) else "") + " When it is full, every add needs a drop, even if a lineup spot is empty.")
    ves = [r["name"] for r in rindas0 if _fan_ir_vesels(r)]               # veselais IR vietā: platforma liks viņu atgriezt, tāpēc viņu skaita
    if ves:
        kop_p += f' {", ".join(ves)} {"is" if len(ves) == 1 else "are"} healthy but in an IR spot, so {"he counts" if len(ves) == 1 else "they count"} here too.'
    st_ = "full" if brv == 0 else (f"{brv} free" if brv > 0 else f"drop {-brv}")
    cipi = "".join(f'<span{" class=o" if aizn.get(k, 0) < int(vietas.get(k) or 0) else ""} title="{e(f"{aizn.get(k, 0)} of {int(vietas.get(k) or 0)} {k} spots taken ({FAN_ROS_NOS[k]})")}">{k} '
                   f'<b>{aizn.get(k, 0)}/{int(vietas.get(k) or 0)}</b></span>' for k in FAN_ROS_VIETAS + ["G"] if int(vietas.get(k) or 0) or aizn.get(k, 0))
    cipi += f'<span title="Players on your bench. They count in the {lim}.">Bench <b>{aizn.get("BE", 0)}</b></span>'
    if int(vietas.get("IR") or 0):
        cipi += (f'<span class="o" title="{e(", ".join(ves))} {"is" if len(ves) == 1 else "are"} healthy. {e(pn) or "Your league"} lets you add nobody until {"he leaves" if len(ves) == 1 else "they leave"} the IR spot.">IR <b>' if ves else
                 f'<span title="Injured reserve. Players here do not count in the {lim}.">IR <b>')
        cipi += f'{aizn.get("IR", 0)}/{int(vietas["IR"])}</b></span>'
    tb = f'<b>{rez["starti"]}</b> games' + (f' (+{rez["soli"]} on the bench)' if rez["soli"] else "") + f' · <b>{rez["proj"]:.1f}</b> projected' + (f' (#{viet[0]} of {viet[1]})' if viet else "")
    pog2 = "" if pari or st.session_state.get("_fan_try_atv") else (
        f'<a class="nav-a fn-tryb" data-nav="u:my-team?tat=1" href="{e(iekseja_saite("my-team", tat=1))}" target="_blank" rel="noopener" '
        f'title="See your week with another player. Nothing changes in {e(pn or "your league")}.">{_FAN_PL_SVG}Try a player</a>')
    with st.container(key="fn_ros"):
        st.markdown(f'<div class="fn-sec fn-ros-v"><h3>Roster</h3><span class="fn-tot{" br" if brv > 0 else " sk" if brv < 0 else ""}" title="{e(kop_p)}"><b>{sk + len(ves)} / {lim}</b> roster spots · {st_}</span>'
                    f'<span class="fn-rvs">{cipi}</span><span class="fn-rtb" title="Games your best lineup still plays, and the points it should bring{f".&#10;#{viet[0]} of {viet[1]}: your place in the league by these points" if viet else ""}">{tb}</span>{pog2}</div>', unsafe_allow_html=True)
        st.markdown(fan_tabulas_ietvars(f'<thead>{gal}</thead><tbody>{"".join(rindu)}</tbody>', "fn-rost"), unsafe_allow_html=True)
        st.markdown('<div class="fn-piez fn-zim fn-zil">' + "".join(f"<span>{z} {t}</span>" for z, t in (
            ('<span class="fn-ro st">BOS</span>', "plays for you"), ('<span class="fn-ro bn">BOS</span>', "stays on the bench"), ('<span class="fn-ro st vg">BOS</span>', "light night"),
            ('<span class="fn-ro st">BOS<sup>B2B</sup></span>', "second game in two days"), ('<span class="fn-ro ok">BOS ✓</span>', "goalie confirmed"), ('<span class="fn-ro lk">BOS ?</span>', "goalie not confirmed"),
            ('<span class="fn-ro out">BOS</span>', "injured"))) + "</div>", unsafe_allow_html=True)


# ---------------------------------------------------------------- lapa: Roster optimizer
def _fan_suna_html(st_, pr, d, ned, r=None):
    """Viena spēle sastāva tabulā. (v1.1.176) Paskaidrojumā: diena un pretinieks, vai viņš tev tajā dienā skaitās un kas dienai īpašs."""
    e = _html.escape
    if st_ not in ("S", "B", "OUT", "NS", "P", "X"):
        return '<span class="fn-tuks">·</span>'
    kl, zime, kas = {"S": ("st", "", "He plays for you that day"), "B": ("bn", "", "He stays on your bench: better players take every spot he can play in"),
                     "OUT": ("out", "", "Injured, he will not play"), "NS": ("ns", "", "Another goalie should start this game"), "P": ("pg", "", "Already played"),
                     "X": ("pg", "", "Not counted, because you drop him")}[st_]
    if st_ == "S" and r is not None and r["varts"]:                       # (v1.1.156) vārtsargs: apstiprināts ✓ / gaidāms ?
        i_ = _fan_vienreiz("sakuma_vg", lambda: _fan_sakuma_vartsargi(VERSIJA)).get((d, r["team"]))
        ir = bool(i_) and i_[0] == r["name"] and i_[1].lower().startswith("confirm")
        kl, zime, kas = ("ok", " ✓", "He starts, confirmed by his team") if ir else ("lk", " ?", "He should start, but it is not confirmed yet")
    pask = [f'{DN_EN[d.weekday()]} {d.day}: {"at" if pr.startswith("@") else "against"} {da.KOMANDAS.get(pr.lstrip("@"), pr.lstrip("@"))}', kas]
    b2b = r is not None and st_ in ("S", "B", "NS") and (r["team"], d) in ned["b2b"]
    if b2b:
        pask.append("B2B: his team also plays the day before")
    vg = d in ned["vieglas"]
    if vg and st_ in ("S", "B"):
        pask.append("Green line: a light night, 7 NHL games or fewer")
    return (f'<span class="fn-ro {kl}{" vg" if vg and st_ in ("S", "B") else ""}" title="{"&#10;".join(e(x) for x in pask)}">{e(pr)}{zime}{"<sup>B2B</sup>" if b2b else ""}</span>')


# ---------------------------------------------------------------- (v1.1.103; v1.1.176) izmēģinātās maiņas – tikai lapā, platformā nekas nemainās
# Maiņas saliek panelī, kas ir vienāds Pickups un My team lapā. session_state["fan_try"] = [[pievieno, izmet], …] (0 – neviens). Tās paliek, kamēr pārvietojas
# starp šīm lapām; ienākot no citas lapas – atkal īstais sastāvs. Panelis (pārlūkā) pēc katras izmaiņas atsūta visu sarakstu: ?tset=<pievieno>.<izmet>,… (0 – tukšs).
FAN_TRY_LAPAS = ("my-team", "pickups")


def fan_pickup_saite(add_pid, drop_pid=None, nakama=False, lg=None, pirms=()):
    """(v1.1.169) Action feed poga "Open ›": Pickups lapa ar šo maiņu jau atvērtu. pirms = [[pievieno, izmet], …] – "Best move after that": tie jau izmēģināti."""
    p = [*[(int(a), int(d or 0)) for a, d in pirms], (int(add_pid), int(drop_pid or 0))]
    if st.session_state.get("_fan_demo"):                                # parauga komanda: Pickups lapa to nezina, tāpēc maiņu izmēģina tepat
        return _fan_nav_saite("my-team", "Open ›", cls="fn-td-go fn-pku", tset=",".join(f"{a}.{d}" for a, d in p))
    return _fan_nav_saite("pickups", "Open ›", cls="fn-td-go fn-pku", **({"lg": lg} if lg is not None else {}), tadd=",".join(str(a) for a, _d in p),
                          tdrop=",".join(str(d) for _a, d in p), **({"tned": 1} if nakama else {}))


def _fan_try_pari(rindas0):
    """Izmēģinātās maiņas, kas vēl ir spēkā: kas platformā jau izdarīts, no saraksta pazūd."""
    ids = {r["pid"] for r in rindas0}
    p = [[a if a and a not in ids else 0, d if d in ids else 0] for a, d in st.session_state.get("fan_try") or []]
    st.session_state["fan_try"] = p = [x for x in p if x[0] or x[1]]
    return p


def _fan_try_sastavs(rindas0, pari):
    """Sastāvs ar izmēģinātajām maiņām (jaunie – ar "jauns", izmestie – kā _fan_izmest)."""
    rr, ina, wv = list(rindas0), [a for a, _d in pari if a], fan_waivers()
    for _a, d in pari:
        rr = _fan_izmest(rr, d or None)
    return rr + [dict(r, jauns=True, no_d=fan_no_dienas(r["pid"], wv)) for r in (fan_sastava_rindas(ina) if ina else [])]


def _fan_try_pielikt(pari):
    """Pievieno izmēģinātajām (nezināmus un atkārtotus izlaiž)."""
    p, vis = [list(x) for x in st.session_state.get("fan_try") or []], _fan_visi_speletaji(VERSIJA)
    for a, d in pari:
        if a and a in vis and not any(a == x[0] or (d and d == x[1]) for x in p):
            p.append([a, d])
    st.session_state["fan_try"] = p


def _fan_try_ienakot():
    """Ienākot no citas lapas (ne My team vai Pickups) – īstais sastāvs. No paneļa: ?tset= – viss saraksts, ?tat=1 (G, D – tikai šī pozīcija) – atvērt paneli, 0 – aizvērt,
    ?tkeep=1 – saglabāt sastāvā (tikai sastāvam, kas ievadīts ar roku)."""
    if st.session_state.get("_lapa_iepr") not in FAN_TRY_LAPAS:
        st.session_state["fan_try"] = []
        st.session_state.pop("_fan_try_atv", None)
    svess = "tkeep" in st.query_params                                    # saglabāt drīkst tikai paneļa poga, nevis saite no malas
    p = nav_mirkla("tset", "tat", "tkeep")
    if p.get("tset"):
        x = [[int(v) if v.isdigit() else 0 for v in q.partition(".")[::2]] for q in p["tset"].split(",")[:12]]
        st.session_state["fan_try"] = [v for v in x if any(v)]
        st.session_state["_fan_try_atv"] = st.session_state.get("_fan_try_atv") or True
    if p.get("tat"):
        st.session_state["_fan_try_atv"] = f'{time.time_ns()}:{p["tat"] if p["tat"] in ("G", "D") else ""}' if p["tat"] != "0" else False      # G / D – tikai šīs pozīcijas
        if p["tat"] == "0":
            st.session_state["fan_try"] = []
    ie = fan_iest()
    if p.get("tkeep") == "1" and not svess and ie.get("avots") == "manual" and not st.session_state.get("_fan_demo"):
        pari = st.session_state.get("fan_try") or []
        prom = {d for _a, d in pari if d}
        _fan_try_paturet([x for x in ie.get("manual") or [] if int(x) not in prom] + [a for a, _d in pari if a])
        st.rerun()                                                       # lapa jau ir sākusi rēķināt ar veco sastāvu


def _fan_try_lasit(prm):
    """?tadd=<id,…>&tdrop=<id,…> → [(pievieno, izmet), …]"""
    ta, td = ([int(v) if v.isdigit() else 0 for v in str(prm.get(k_) or "").split(",")[:12]] for k_ in ("tadd", "tdrop"))
    return [(a, d) for a, d in zip(ta, td + [0] * len(ta)) if a]


def _fan_try_no_adreses(rindas):
    """My team: ?tadd=<id,…>&tdrop=<id,…> – maiņas pievieno izmēģinātajām; ?tned=1 – rāda nākamo nedēļu."""
    prm = nav_mirkla("tadd", "tdrop", "tned")                            # (v1.1.161) no saites tajā pašā cilnē vai adreses
    if prm.get("tned"):                                                  # (v1.1.163) maiņa nākamajai nedēļai
        st.session_state["fan_k_ned"] = "Next week" if prm["tned"] == "1" else "This week"
    _fan_try_pielikt(_fan_try_lasit(prm))
    _fan_try_pari(rindas)


def _fan_try_paturet(ids):
    """Tikai sastāvam, kas ievadīts ar roku: maiņas saglabā sastāvā."""
    fan_saglabat(avots="manual", manual=[int(x) for x in ids], manual_ts=datetime.date.today().isoformat())      # (v1.1.160) + datums
    st.session_state.pop("fan_man_sar", None)
    st.session_state["fan_try"] = []
    st.session_state.pop("_fan_try_atv", None)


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
    if 'class="fn-sz k"' not in z:                                       # (v1.1.170) saglabāšanas statuss – tikai tad, ja kaut kas nav kārtībā
        return h
    z = z.replace('class="fn-sz s"', 'class="fn-mt-s"').replace('class="fn-sz k"', 'class="fn-mt-s k"').replace('class="fn-sz l"', 'class="fn-mt-s l"')
    return f'{h}{" · " if h else ""}{z}'


def _fan_try_panelis(nob):
    """(v1.1.176) My team: izmēģināšanas panelis – tas pats skripts un tie paši skaitļi, kas Pickups lapā (pickups.py: FAN_PK_JS). Panelis rāda, kas nāk un
    kas iet prom, un ļauj pievienot vēl; katru maiņu tas nosūta šurp (?tset=), un sastāvs zem tā un mačs pārrēķinās. True – panelis ir redzams."""
    if not st.session_state.get("fan_try") and not st.session_state.get("_fan_try_atv"):
        return False
    dati = fan_pk_dati()
    if not dati or not dati["m"]:
        return False
    dati["at"] = st.session_state["_fan_try_atv"] if isinstance(st.session_state.get("_fan_try_atv"), str) else ""      # tikko atvērts ar pogu – uzreiz meklētājs
    st.markdown(FAN_PK_CSS, unsafe_allow_html=True)
    dati["nd"] = nob                                                     # cita nedēļa – skripts paneli pārzīmē
    st.markdown(f'<div class="bp-vieta bp-tv" data-m="t" data-n="{nob}" data-l="{_html.escape(dati["l"])}"><div class="bp-ield">Looking for the best free agents…</div></div>', unsafe_allow_html=True)
    _fan_pk_komponents(dati)
    return True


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
    sait = lambda varts, *a: (fan_vartsarga_saite if varts else fan_karte_saite)(*a, lapa)      # noqa: E731
    t = f'Add {sait(x["varts"], r.player_id, r.name)}' + (f', drop {sait(m["varts"], m["pid"], m["name"])}' if m else "")
    wv = {int(r.player_id): x["wv"]} if x.get("wv") else {}
    t += _fan_waiver_birka(r.player_id, wv)
    sp = f'{e(r.team)} · {e(FAN_POZ.get(r.pos, r.pos))} · ' + (f'{sum(x["st"].values()):.1f} starts' if x["varts"] else f'{x["sp"]} game{"s" if x["sp"] != 1 else ""}')
    lo = None if x["varts"] else next((t_ for t_, k_, _p in fan_loma_zimes(r.player_id) if k_ == "up"), None)      # (v1.1.187) tikko lielāka loma
    if lo:
        sp += " · new on PP1" if lo == "PP1" else f" · moved up to {lo.lower()}"
    if x.get("wv"):
        sp += f' · claim now, joins {DN_EN[x["wv"].weekday()]}'
    if ir:
        sp += f' · move {e(ir["name"].split(" ", 1)[-1])} to IR first'
    return t, sp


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


def _fan_piemers():
    """(v1.1.176) "Look at an example team" (Overview bez komandas): My team uz parauga sastāva – tas pats, ko free plāna priekšskatījums rāda aizmiglotu.
    Nekas netiek saglabāts; beidzas, aizejot no lapas vai kad ir sava komanda. Atgriež parauga iestatījumus vai None."""
    if nav_mirkla("ex").get("ex") == "1":
        st.session_state["_fan_piem"] = True
    elif st.session_state.get("_lapa_iepr") != "my-team":
        st.session_state.pop("_fan_piem", None)
    if not st.session_state.get("_fan_piem") or not ir_funkcija("pro") or any(not fan_liga_tuksa(sn) for sn in fan_ligas()[0]):
        st.session_state.pop("_fan_piem", None)
        return None
    ids, pret = _fan_demo_sastavs(VERSIJA)[0], _fan_demo_pretinieks(VERSIJA)
    return {"avots": "manual", "manual": ids, "manual_ts": datetime.date.today().isoformat(), "pret": pret, "pret_nos": "Example opponent",
            "pret_ned": fan_nedela(0)["dienas"][0].isoformat()} if ids else None


def lapa_fan_komanda():
    piem = None if st.session_state.get("_fan_demo") else _fan_piemers()
    if not piem:
        return _fan_komandas_lapa()
    st.session_state["_fan_demo"] = piem
    try:
        _fan_komandas_lapa()
    finally:
        st.session_state.pop("_fan_demo", None)


def _fan_komandas_lapa():
    """(v1.1.149) My team: līgas kartīte (pārslēgs) + rīkjosla (nedēļa, Refresh, Scoring, Team settings) → mačs (tablo + starti / punkti pa dienām)
    un Action feed (šī līga) → sastāvs pa dienām. (v1.1.169) Papildinājumus izvēlas Pickups lapā; te – tikai šaurā josla, ja kāds tiek izmēģināts."""
    e = _html.escape
    fan_galva("My team", "Your matchup, tasks and lineup.", ligas=False, iestatisana=True)
    fan_karte_no_adreses()
    piem, gs_ = bool(st.session_state.get("_fan_piem")) and bool(st.session_state.get("_fan_demo")), nav_mirkla("gs").get("gs")
    ms = fan_mans_sastavs()
    if gs_ == "ro" and ms is None:                                      # (v1.1.176) no Overview "by hand" – uzreiz sastāva ievade
        st.session_state["fan_iest_avots"] = "Enter roster by hand"
    if ms is None:                                                      # (v1.1.145) iestatīšana ir atvērta augšā – bez lieka bloka
        fan_ligu_parslegs()
        if _fan_kludas_kartite():                                       # (v1.1.160) līga ir iestatīta, bet platforma neatbild
            return
        fan_iestatisana(atverts=True)
        return
    rindas, vietas, avots = ms
    if gs_ == "ie":                                                    # (v1.1.173) no pamācības "Open Team settings" – uzreiz ar atvērtiem iestatījumiem
        st.session_state["_fan_iest_atv"] = True
        st.session_state.pop("_fan_ren", None)
    elif st.session_state.get("_lapa_iepr") != "my-team":
        st.session_state["_fan_iest_atv"] = False                    # (v1.1.155) Team settings aizveras, aizejot no lapas
        st.session_state.pop("_fan_ren", None)
    _fan_try_ienakot()
    _fan_try_no_adreses(rindas)
    rindas0, pari = rindas, _fan_try_pari(rindas)                    # (v1.1.169) izmēģinātās maiņas no Pickups
    t_out = [d for _a, d in pari if d]
    if pari:
        rindas = _fan_try_sastavs(rindas0, pari)
    ie = fan_iest()
    plat = fan_ir_platforma(ie.get("avots")) and bool(fan_liga())
    iest_atv = bool(st.session_state.get("_fan_iest_atv"))
    # (v1.1.151, H2) viena josla: līgas kartīte (ar sinhronizācijas statusu) + nedēļa, ikonas Refresh / Scoring / Team settings
    with st.container(horizontal=True, gap="small", key="fn_mt_hd", vertical_alignment="center"):
        if piem:                                                        # (v1.1.176) parauga komanda (Overview → "Look at an example team")
            st.markdown(f'<div class="fn-piem"><span><b>Example team</b><small>Nothing here is saved</small></span>{_fan_nav_saite("fantasy", "Connect your team ›")}</div>', unsafe_allow_html=True)
        else:
            fan_ligu_parslegs(sinh=_fan_sinh_statuss())
        with st.container(horizontal=True, gap="small", key="fn_mt_tb", vertical_alignment="center", width="content"):
            nob = 0 if izvele("", ["This week", "Next week"], default="This week", key="fan_k_ned") == "This week" else 1
            if plat:
                st.button("Refresh", key="fan_liga_atj", on_click=_fan_liga_atjaunot, icon=":material/refresh:")
            if not piem:
                with st.container(key="fn_popi", horizontal=True, gap="small", width="content"):
                    fan_punktu_poga()
                st.button("Team settings", key="fan_iest_mainit", on_click=_fan_iest_aizvert if iest_atv else _fan_iest_atvert,
                          icon=":material/settings:", type="primary" if iest_atv else "secondary")      # paskaidrojumi pogām – kodols/navigacija.py skaidro (PAS)
    fan_iestatisana()
    if fan_mans_sastavs() is None:
        return
    if fan_pirms_drafta():
        st.markdown(f'<div class="fn-mc-t fn-mc-k"><b>Your league has not drafted yet</b><small>All rosters in {e(fan_platformas_nos(ie.get("avots")))} are still '
                    'empty. Your lineup, matchup and tasks appear here right after the draft – nothing else to set up.</small></div>', unsafe_allow_html=True)
        return
    rez = fan_optimizet(rindas, vietas, nob)
    viet = fan_ligas_vieta(nob)
    izm = _fan_try_panelis(nob)                                         # (v1.1.176) izmēģināšanas panelis; sastāvs – uzreiz zem tā
    if izm:
        _fan_sastavs_bloks(rindas0, rindas, pari, vietas, rez, nob, plat, viet)
    aizn = fan_ligas_aiznemtie()
    kand = fan_brivie_kandidati(aizn)
    if not kand.empty:                                                  # (v1.1.103) bez paša sastāva (arī Try pievienotajiem)
        kand = kand[~kand["player_id"].isin([r["pid"] for r in rindas] + t_out)]
    # (v1.1.151, L3) feed šai līgai: telefonā steidzamais – josla augšā; datorā – blakus mačam
    o_af = None
    if nob == 0 and not pari:
        L_, i_ = fan_ligas()
        o_af = _fan_ligas_kopsavilkums(i_, _fan_liga_snap(ie))
        josla = fan_action_feed_html([o_af], _fan_pirma_spele(), viena=True, tikai={"now", "puck"}, virsr=False)
        if josla:
            st.markdown(f'<div class="fn-nowstrip">{josla}</div>', unsafe_allow_html=True)
    k_l, k_r = st.columns([2.45, 1], gap="medium") if o_af is not None else (st.container(), None)      # izmēģinot vai nākamajā nedēļā uzdevumu nav
    with k_l:
        if plat and nob == 0:
            _fan_maca_fragments(rindas, vietas, rez, nob, kand)
        else:
            fan_maca_bloks(rindas, vietas, rez, nob, kand)                                              # mačs: tablo + pa dienām
    if k_r is not None:
        with k_r:
            st.markdown('<div class="fn-side"></div>', unsafe_allow_html=True)
            _fan_af_fragments(o_af, _fan_liga_snap(ie))

    # (v1.1.176) sastāvs pa dienām – visā platumā, platformas secībā
    if not izm:
        _fan_sastavs_bloks(rindas0, rindas, pari, vietas, rez, nob, plat, viet)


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
        return {"mans": fan_knos(ie) or (t1["nos"] if t1 else "You"), "pret_nos": t2["nos"], "pret_rindas": fan_espn_kom_rindas(t2),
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


def _fan_normali(n):
    """(v1.1.169) n standarta normālie gadījuma skaitļi ar nemainīgu sēklu (mulberry32 + Box–Muller). Pickups lapas skripts (pickups.py)
    izveido tieši tos pašus, tāpēc uzvaras iespēja pārlūkā un šeit sakrīt."""
    m, k = np.uint64(0xFFFFFFFF), 2 * ((n + 1) // 2)
    a = (np.uint64(20262027) + np.arange(1, k + 1, dtype=np.uint64) * np.uint64(0x6D2B79F5)) & m
    t = ((a ^ (a >> np.uint64(15))) * (a | np.uint64(1))) & m
    t = ((t + (((t ^ (t >> np.uint64(7))) * (t | np.uint64(61))) & m)) & m) ^ t
    u = ((t ^ (t >> np.uint64(14))).astype(np.float64) + 0.5) / 4294967296.0
    r, f = np.sqrt(-2.0 * np.log(u[0::2])), 2.0 * np.pi * u[1::2]
    return np.column_stack([r * np.cos(f), r * np.sin(f)]).ravel()[:n]


@st.cache_resource(show_spinner=False, max_entries=100)
def _fan_kat_sakne(kats):
    """Kategoriju savstarpējās saistības matricas sakne (k × k)."""
    w, u = np.linalg.eigh(np.array([[fan_kor(a, b) for b in kats] for a in kats]))
    return np.round(u * np.sqrt(np.clip(w, 1e-6, None)), 6)


@st.cache_resource(show_spinner=False, max_entries=100)
def _fan_kat_izloze(kats):
    """(v1.1.160) Saistītu normālsadalījuma gadījuma skaitļu tabula (4096 × kategorijas) uzvaras iespējai: kategorijas nav neatkarīgas
    (kas uzvar vārtos, biežāk uzvar arī punktos, PPP un +/-). Sēkla nemainīga – tie paši skaitļi katrā aprēķinā."""
    z = _fan_normali(2048 * len(kats)).reshape(2048, len(kats)) @ _fan_kat_sakne(kats).T
    return np.vstack([z, -z])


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
        m, h["gaa0"] = m0 + h["eg"] * 60, (ga0, m0)
        return ((ga0 + h["ga"]) * 60 / m, h["v_ga"] * (60 / m) ** 2 + (0.15 * h["eg"] * 60 / m) ** 2) if m > 15 else (None, 0.0)

    def _svp(h, cur, jel, gs):
        if jel.get("sa"):
            sa0, ga0 = jel["sa"], jel["ga"]
        elif cur.get("svp") is not None and (gs or f_ > 0):
            sa0 = 28.0 * (gs or max(1.0, h["eg"]) * f_ / max(1 - f_, 0.15))
            ga0 = sa0 * (1 - cur["svp"])
        else:
            sa0 = ga0 = 0.0
        sa, h["svp0"] = sa0 + h["sa"], (ga0, sa0)
        return (1 - (ga0 + h["ga"]) / sa, 0.09 * h["sa"] / sa ** 2 + (0.005 * h["sa"] / sa) ** 2) if sa > 5 else (None, 0.0)

    def _atoi(h, cur, jel):
        if jel.get("gp"):
            t0, g0 = jel["toi"], jel["gp"]
        elif cur.get("atoi") is not None and f_ > 0:
            g0 = max(1.0, h["n"]) * f_ / max(1 - f_, 0.15)
            t0 = cur["atoi"] * g0
        else:
            t0 = g0 = 0.0
        g, h["atoi0"] = g0 + h["n"], (t0, g0)
        return ((t0 + h["toi"]) / g, h["n"] * FAN_TOI_DISP / g ** 2 + 0.3 * (h["n"] / g) ** 2) if g > 0.5 else (None, 0.0)
    rinda, izk, iek = [], [], {}                                   # iek – (v1.1.169) izejas skaitļi Pickups lapas skriptam (sk. pickups.py fan_pk_nedela)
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
            iek[k] = (*y[k + "0"], po_, v2)
        else:
            py_ = y["v"][k] + cur_y.get(k, 0.0)
            po_ = o["v"][k] + cur_o.get(k, 0.0)
            sd = math.sqrt(FAN_DISP_K * (y["var"][k] + o["var"][k]) + 0.02)
            p_ = Phi((py_ - po_) / sd)
            izk.append(sd)
            iek[k] = (cur_y.get(k, 0.0), po_, o["var"][k])
        rinda.append((k, py_, po_, min(0.99, max(0.01, p_))))
    p_uzv = _fan_kat_uzvara([(x[0], x[3], s_) for x, s_ in zip(rinda, izk)])
    pp = round(min(0.99, max(0.01, p_uzv)) * 100)
    ex = sum(x[3] for x in rinda)
    return {"rinda": rinda, "p": p_uzv, "pp": pp, "ex": ex, "n": len(rinda), "r2": r2, "egy": y["est"], "ego": o["est"], "kats": kats,
            "izk": izk, "iek": iek, "y": y, "gs": (mn, gm["jau"] if gm else 0, iz_o), "gs_risks": 1 - iz_y if mn else 0.0}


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
        pk_ = f'{FAN_KAT_NOS[k]}: you should finish with {fmt(k, a_)}, they with {fmt(k, b_)}.{" Lower is better." if k == "gaa" else ""} Your chance to win it: {p_ * 100:.0f}%'
        if k in ("gaa", "svp") and kp_["gs_risks"] >= 0.03:                    # (v1.1.184) citādi nav saprotams, kāpēc labākam skaitlim iespēja ir zem 50 %
            pk_ += f'. It includes a {kp_["gs_risks"] * 100:.0f}% risk that your goalies get fewer than {kp_["gs"][0]} starts – then you lose it'
        h += (f'<div class="fn-tug" title="{e(pk_)}"><div class="c"><b>{FAN_KAT[k]}</b><small>{e(FAN_KAT_NOS[k])}</small></div>'
              f'<div class="v{" tt" if p_ > 0.5 else ""}">{fmt(k, a_)}</div><div class="tr"><i class="{kl} {kl_p}" style="{poz}"></i></div>'
              f'<div class="v{" tt" if p_ < 0.5 else ""}">{fmt(k, b_)}</div><div class="p {kl}">{p_ * 100:.0f}%</div></div>')
    zim = ('<span class="fn-mc-c y" title="Categories that can still go either way">Swing: ' + e(", ".join(tuvas)) + '</span>') if tuvas else ""
    st.markdown(
        f'<div class="fn-mc2"><div class="fn-mc-l">{e(virs)}</div>'
        + _fan_tablo(nos_y, f'{_fan_dsk(rez["starti"], "game")} left · {egy:.1f} goalie starts', md["pret_nos"], f'{_fan_dsk(r2["starti"], "game")} left · {ego:.1f} goalie starts',
                     f'<span class="{"g" if ex >= n - ex else ""}">{ex:.1f}</span><i>–</i><span class="{"g" if n - ex > ex else ""}">{n - ex:.1f}</span>',
                     f'expected categories won · leading {sum(1 for x in rinda if x[3] > 0.5)} of {n}')
        + f'<div class="fn-mc-ch"><span class="fn-mc-c" title="How often you would win if the rest of this matchup were played many times. We tested it on two seasons"><b class="{"g" if pp >= 55 else ("r" if pp < 45 else "y")}">{pp}%</b> win chance</span>'
        f'<span class="fn-mc-c" title="Lineup spots with nobody playing that day, after we set your best lineup. A free agent who plays that day fills one">Empty lineup spots <b>{sum(br.values())}</b>{" (" + e(br_t) + ")" if br_t else ""}</span>'
        f'{_fan_gs_cips(rindas, rez, f"{egy:.1f}", f"{ego:.1f}")}{zim}</div>'
        f'<div class="fn-tug fn-tug-h"><div>Category</div><div class="v">You</div><div class="tr0">◀ <span>{e(_fan_iss(md["pret_nos"]))}</span><span>them</span> · you ▶</div><div class="v">Them</div><div class="p">Chance</div></div>'
        f'{h}</div>', unsafe_allow_html=True)
    if md.get("veca_ned"):
        st.markdown('<div class="fn-piez">⚠ This opponent was entered for an earlier week – update it for this week.</div>', unsafe_allow_html=True)
    if not md.get("espn") and not st.session_state.get("_fan_demo"):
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
        return f'<span class="fn-mc-c" title="Starts your goalies should still get this week, against the starts of your opponent">Goalie starts <b>{mani}</b> vs {pret}</span>'
    jau = f' + {g["jau"]:.0f} so far' if g["jau"] else ""
    return (f'<span class="fn-mc-c{" rr" if g["risks"] else ""}" title="Starts your goalies should still get, starts they already have, and how many your league wants{". Too few: add a goalie who starts" if g["risks"] else ""}">'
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
    return ("".join(x[0] for x in v[:3]) or "?").upper()


def _fan_kom_saisin(nos, mana=False):
    """(v1.1.184) Komandas saīsinājums mača galvā – tas pats, kas platformā un Trade analyzer ("AAT"); ja tāda nav – nosaukuma pirmie burti."""
    ie = fan_iest()
    d, mans = fan_liga() if fan_ir_platforma(ie.get("avots")) else None, (ie.get("liga") or {}).get("komanda")
    t = next((t for t in (d or {}).get("komandas", []) if (t["id"] == mans if mana else t["id"] != mans and t["nos"] == nos)), None)
    return str((t or {}).get("abbr") or "").strip()[:4] or _fan_iniciali(nos)


def _fan_tablo(nos_y, apr_y, nos_o, apr_o, rez_h, apaksa):
    """(v1.1.151, P3/C1) Tablo: komandas ar saīsinājumiem (tava – līgas krāsā), liels rezultāts vidū."""
    e = _html.escape
    L_, i_ = fan_ligas()
    kr = fan_ligas_krasa(fan_iest(), i_) if L_ else "#22d3ee"
    p_ = ("Now: the score at this moment&#10;" if "Now " in apr_y else "") + "Games left: games the lineup still plays in this matchup, bench games not counted&#10;Goalie starts: starts the goalies should still get"
    b_ = ("How many categories each team should win in the end: the chances below added up" if fan_kategorijas() else
          "What each team should have in the end: the points now plus points per game × games left, with the best lineup every day")
    ab_y, ab_o = _fan_kom_saisin(nos_y, True), _fan_kom_saisin(nos_o)
    return (f'<div class="fn-sb"><div class="tp"><div class="av{" g" if len(ab_y) > 3 else ""}" style="--k:{kr}">{e(ab_y)}</div><div><b>{e(nos_y)}{" <em>(you)</em>" if nos_y != "You" else ""}</b><small title="{p_}">{apr_y}</small></div></div>'
            f'<div class="big" title="{b_}"><div class="n">{rez_h}</div><small>{apaksa}</small></div>'
            f'<div class="tp r"><div class="av o{" g" if len(ab_o) > 3 else ""}">{e(ab_o)}</div><div><b>{e(nos_o)}</b><small title="{p_}">{apr_o}</small></div></div></div>')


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
            pts.append((x0 + (j + 1) * cw, vad, bool(ned["sk"].get(d, 0)) or d == dien[-1]))
            vd[d] = vad
    mx = max([abs(v) for _x, v, _ in pts] + [5.0]) * 1.25
    yv = lambda v: H / 2 - v / mx * (H / 2 - 26)                       # noqa: E731
    fon = ""
    for j, d in enumerate(dien):
        if d not in rez["dienas"]:
            fon += (f'<rect x="{x0 + j * cw:.0f}" y="6" width="{cw:.0f}" height="{H - 30}" fill="rgba(128,128,160,.06)"/>'
                    f'<text x="{x0 + (j + .5) * cw:.0f}" y="{H / 2 + 24:.0f}" class="nt">{"played" if ned["sk"].get(d, 0) else "no games"}</text>')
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
            kart += f'<div class="fn-rd pg{sd}"><small>{DN_EN[d.weekday()]} {d.day}</small><b>–</b><span>{"played" if d not in rez["dienas"] and ned["sk"].get(d, 0) else "no games"}</span></div>'
            continue
        a_, b_ = rez["proj_d"].get(d, 0.0), r2["proj_d"].get(d, 0.0)
        ps_ = (f'You: {_fan_dsk(rez["starti_d"].get(d, 0), "game")}, {a_:.1f} projected points&#10;Opponent: {_fan_dsk(r2["starti_d"].get(d, 0), "game")}, {b_:.1f}&#10;'
               + (f"{br[d]} empty: lineup spots with nobody playing that day" if br.get(d) else {"live": "The games are on", "played": "The games are over"}.get(pilns, "Full: somebody plays in every spot")))
        kart += (f'<div class="fn-rd{sd}" title="{ps_}"><small>{DN_EN[d.weekday()]} {d.day}</small><b>{a_:.1f}</b>'
                 f'<span>vs {b_:.1f}</span>' + (f'<em>{br[d]} empty</em>' if br.get(d) else f'<em class="z{" lv" if pilns == "live" else ""}">{pilns}</em>') + '</div>')
    gar = f' style="grid-template-columns:repeat({len(dien)},1fr)"' if len(dien) != 7 else ""      # divu nedēļu mačs – 14 dienas
    svg = f'<div title="Your lead, day by day. Above the middle line you are ahead, below it you are behind. The last dot is the projected final">{svg}</div>'
    return (f'<div class="fn-rc-sc"><div class="fn-rc-in"{" style=min-width:1100px" if gar else ""}>{svg}<div class="fn-rds"{gar}>{kart}</div></div></div>')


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
                        'schedule is not set yet). The projection below and Pickups use your league\'s scoring.</small></div>', unsafe_allow_html=True)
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
        zim = f'<span class="fn-mc-p r">Behind – {"set your best lineup every day" if nav_a else "fill every empty spot"}</span>'
    else:
        zim = ""
    nos_y = md["mans"] if md.get("espn") else "You"
    virs = (f'Matchup {md["per"]} · ' if md.get("per") else "Matchup · ") + \
        f'{_fan_dat_no_lidz(ned)}'
    apt = "≈ " if md.get("aptuveni") else ""                        # (v1.1.160) sastāvs ar roku: līdz šim – aptuveni no spēļu protokoliem
    tagad = f'<span class="fn-rz">Now {apt}<b>{ry:.1f}</b></span>{fan_live_punkts() if nobide == 0 else ""} · ' if md["rez"] else ""
    tagad_o = f'Now {apt}<b>{ro:.1f}</b> · ' if md["rez"] else ""
    st.markdown(
        f'<div class="fn-mc2"><div class="fn-mc-l">{e(virs)}</div>'
        + _fan_tablo(nos_y, f'{tagad}{_fan_dsk(rez["starti"], "game")} left · {_fan_dsk(rez["g_jauni"], "goalie start")}', md["pret_nos"],
                     f'{tagad_o}{_fan_dsk(r2["starti"], "game")} left · {_fan_dsk(r2["g_jauni"], "goalie start")}',
                     f'<span class="{"g" if py >= po else ""}">{py:.1f}</span><i>vs</i><span class="{"g" if po > py else ""}">{po:.1f}</span>',
                     f'projected final · {"+" if py >= po else "−"}{abs(py - po):.1f}')
        + f'<div class="fn-mc-ch"><span class="fn-mc-c" title="How often you would win if the rest of this matchup were played many times. We tested it on two seasons"><b class="{"g" if pp >= 55 else ("r" if pp < 45 else "y")}">{pp}%</b> win chance</span>'
        f'<span class="fn-mc-c" title="Lineup spots with nobody playing that day, after we set your best lineup. A free agent who plays that day fills one">Empty lineup spots <b>{sum(br.values())}</b>{" (" + e(br_t) + ")" if br_t else ""}</span>'
        f'{_fan_gs_cips(rindas, rez, rez["g_jauni"], r2["g_jauni"])}{zim.replace("fn-mc-p", "fn-mc-c")}</div>'
        + _fan_vadibas_grafiks(ned, rez, r2, ry - ro, br) + '</div>', unsafe_allow_html=True)
    if md.get("veca_ned"):
        st.markdown('<div class="fn-piez">⚠ This opponent was entered for an earlier week – update it for this week.</div>', unsafe_allow_html=True)
    if not md.get("espn") and not st.session_state.get("_fan_demo"):
        if atv:
            _fan_pret_redaktors()
        else:
            st.button("Edit opponent" if not md.get("veca_ned") else "Update opponent for this week", key="fan_pret_mainit",
                      on_click=_fan_pret_atv, args=(True,), icon=":material/edit:")


# ---------------------------------------------------------------- (v1.1.184) šovakar – kurš jāliek sastāvā un tieši kura vietā
FAN_SAKT_MIN = 0.03       # ja spēlē abi, maiņu iesaka tikai tad, ja soliņa spēlētājs ir vismaz par 3 % labāks


def _fan_sakt_pari(rindas, rez, vietas):
    """Kas platformā sēž uz soliņa, bet šovakar jāliek sastāvā, un kura vietā: {spēlētāja id: {"r": rinda, "k": sastāva vieta, "o": kurš atbrīvo vietu
    (None – vieta ir tukša), "kapec": "out" – traumēts | "nav" – šovakar nespēlē | "ns" – vārtsargs nesāks | "lab" – spēlē abi, bet soliņa spēlētājs ir
    labāks | "" – tukša vieta, "caur": (rinda, tās jaunā vieta) – ja vispirms jāpārbīda kāds trešais (līgās ar C / LW / RW vietām)}}.
    Ņem vērā platformas pozīcijas un to, ka spēlētāju, kura spēle jau sākusies, vairs nevar pārvietot."""
    d0 = rez["ned"]["sodien"]
    if d0 not in rez["dienas"] or not any(r.get("slots") for r in rindas):
        return {}
    saku = fan_sakusas()[0]
    st_ = lambda r: rez["sunas"].get(r["pid"], {}).get(d0, ("",))[0]      # noqa: E731
    der = lambda r, k: k in r["elig"] or (k == "UTIL" and not r["varts"])      # noqa: E731
    akt = {r["pid"]: r for r in rindas if not r.get("no_d")}               # šodien pievienotie šovakar sastāvā vēl nav
    kur = {i: r["slots"] for i, r in akt.items() if r.get("slots") not in (None, "BE", "IR")}
    sec = [k for k in ["C", "LW", "RW", "F", "D", "UTIL", "G"] if int((vietas or {}).get(k) or 0)]
    brv = {k: int(vietas[k]) for k in sec}
    for v in list(kur.values()) + [p.get("slots") for p in _fan_nesasaistitie_sar(rindas) if not p.get("no_rit")]:
        if v in brv:
            brv[v] -= 1

    def atbrivo(o, r):                                                      # vai o var šovakar atdot vietu spēlētājam r: (kārta, iemesls)
        if o["team"] in saku:
            return None
        s_ = st_(o)
        if o["out"]:
            return 1, "out"
        if not s_:
            return 2, "nav"
        if s_ == "NS" and st_(r) == "S":
            return 2, "ns"
        return (3, "lab") if s_ == "B" and r["fp"] >= o["fp"] * (1 + FAN_SAKT_MIN) else None

    def iespejas(r, k, izn=()):                                             # kā r tikt vietā k: [(kārta, vietas nr., FP/G, kurš atbrīvo, iemesls), …]
        out = [(0, sec.index(k), 0.0, None, "")] if brv[k] > 0 else []
        for i, v in kur.items():
            a = atbrivo(akt[i], r) if v == k and i not in izn else None
            if a:
                out.append((a[0], sec.index(k), akt[i]["fp"], akt[i], a[1]))
        return out
    out = {}
    for r in sorted((r for r in akt.values() if r.get("slots") == "BE" and r["team"] not in saku and st_(r) == "S"), key=lambda r: -r["fp"]):
        v, limenis, redz = [], [(r, None, [])], {r["pid"]}                  # īsākais ceļš: uzreiz, tad caur vienu, diviem, trim pārbīdītajiem
        for _ in range(4):
            sol = [(m, k0, ck, k) for m, k0, ck in limenis for k in sec if der(m, k) and k != kur.get(m["pid"])]
            v = [x + (k0 or k, ck + ([(m, k)] if m is not r else []), k) for m, k0, ck, k in sol for x in iespejas(r, k, redz)]
            if v:
                break
            limenis = []
            for m, k0, ck, k in sol:
                for i in [i for i, v_ in kur.items() if v_ == k and i not in redz and akt[i]["team"] not in saku]:
                    redz.add(i)
                    limenis.append((akt[i], k0 or k, ck + ([(m, k)] if m is not r else [])))
        if not v:
            continue
        _a, _b, _c, o, kapec, k, caur, gala = min(v, key=lambda x: x[:3])   # gala – vieta, kas beidzot atbrīvojas
        if o is None:
            brv[gala] -= 1
        else:
            kur.pop(o["pid"])
        kur.update({m["pid"]: k2 for m, k2 in caur})
        kur[r["pid"]] = k
        out[r["pid"]] = {"r": r, "k": k, "o": o, "kapec": kapec, "caur": caur}
    return out


def _fan_sakt_teksts(x, saite=None, isi=False):
    """Apakšrinda uzdevumam "Start tonight": kura vietā likt un kāpēc. isi – vairākiem spēlētājiem: "Marner in MacKinnon's spot – no game tonight"."""
    e, r, o, caur = _html.escape, x["r"], x["o"], x["caur"]
    uz = lambda q: str(q["name"]).split(" ", 1)[-1]                       # noqa: E731
    sv = lambda q: (saite(q, uz(q)) if isi and saite else saite(q) if saite else e(uz(q) if isi else q["name"]))      # noqa: E731
    pied = lambda q: sv(q) + ("'" if str(q["name"]).endswith("s") else "'s")      # noqa: E731
    kapec = {"out": "he is out injured" if o is not None and str(o["statuss"]) != "SUSPENSION" else "he is suspended", "nav": "no game tonight", "ns": "he should not start tonight",
             "lab": f'both play, but {e(uz(r))} projects higher ({r["fp"]:.2f} vs {o["fp"]:.2f} {"value" if fan_kategorijas() else "FP"}/G)' if o is not None else ""}.get(x["kapec"], "")
    if caur:
        t = f'{pied(caur[0][0])} {x["k"]} spot, move ' + ", ".join(f"{sv(m)} to {k2}" for m, k2 in caur) + (f" and bench {sv(o)}" if o is not None else "")
    else:
        t = f"{pied(o)} spot" if o is not None else f'your empty {x["k"]} spot'
    return (f"{e(uz(r))} in " if isi else "Put him in ") + t + (f" – {kapec}" if kapec else "")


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
    vietas_ = (fan_mans_sastavs() or (None, FAN_VIETAS_NOKL))[1]
    pari = _fan_sakt_pari(rindas, rez, vietas_)              # (v1.1.184) kurš jāliek sastāvā un kura vietā
    s_ = lambda r, t=None: (fan_vartsarga_saite if r["varts"] else fan_karte_saite)(r["pid"], t or r["name"], "my-team")      # noqa: E731
    sakt, trau = [], []                                      # (v1.1.118) apvienoti pa veidiem – viena rinda katram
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
            kur_ = f'<br><small>{_fan_sakt_teksts(pari[r["pid"]], s_)}</small>' if r["pid"] in pari else ""      # (v1.1.184) kura vietā
            if uz_sola and st_ == "B":
                continue                                                # abās vārtsargu vietās ir labāki
            if info and info[1].lower().startswith("confirm"):
                if info[0] == r["name"]:
                    out.append(("s", f'<b>Start {nosauk(r)}</b> <small>({e(pr)})</small> – confirmed, but on your {pn} bench{kur_}') if uz_sola else
                               ("z", f'{nosauk(r)} <small>({e(pr)})</small> is the <b>confirmed</b> starter tonight'))
                elif not uz_sola:
                    out.append(("s", f'{nosauk(r)} <b>will not start</b> tonight – {e(info[0])} confirmed for {e(r["team"])}'))
            elif st_ == "NS":
                if not uz_sola:
                    out.append(("o", f'{nosauk(r)} will <b>probably not start</b> tonight ({e(pr)})'))
            elif uz_sola and st_ == "S":
                out.append(("o", f'{nosauk(r)} <small>({e(pr)})</small> will <b>probably start</b> tonight, but he is on your {pn} bench{kur_}'))
            continue
        if r["out"] and akt and st_ and not r.get("ir_rit") and not r.get("lidz_d"):
            trau.append(r)
        elif espn and r["pid"] in pari:
            sakt.append(pari[r["pid"]])
    uz_ir = _fan_uz_ir(rindas, vietas_)
    trau = [r for r in trau if r["pid"] not in {x["pid"] for x in uz_ir} | {x["o"]["pid"] for x in pari.values() if x["o"] is not None}]
    if trau:                                                            # (v1.1.184) IR vieta brīva → "Move … to IR", kāds nāk vietā → "Start tonight"; šeit – kad darīt neko nevar
        out.append(("i", '<b>Injured in your lineup:</b> ' + ", ".join(f'{nosauk(r)} <small>({e(FAN_STATUSS.get(str(r["statuss"]), (str(r["statuss"]),))[0])})</small>' for r in trau)
                    + "<br><small>Nobody on your bench can take " + ("his spot" if len(trau) == 1 else "their spots") + " tonight" + (", and your IR is full" if int(vietas_.get("IR") or 0) else "") + "</small>"))
    ir_v = _fan_ir_vajag(rindas, vietas_)
    ir_lietots, maina = False, None                                     # (v1.1.156) IR un papildinājums – viens uzdevums
    brv = rez["brivas"].get(d0, 0)
    if brv and not visas and not fan_pievieno_no():                     # (v1.1.161) diena platformā slēgta – pievienotais šovakar vairs nespēlētu
        viet_t = f'{brv} empty spot{"s" if brv != 1 else ""} tonight'
        ad = fan_adds_atlikums()
        lab, nav_verts = "", False
        if kand is not None and not kand.empty and not (ad and ad.get("atl") == 0):
            kd, wv = ned["kom"], fan_waivers()
            sod = [(r, kd[r.team][d0]) for r in kand.itertuples() if d0 in kd.get(r.team, {}) and r.team not in saku and int(r.player_id) not in wv
                   and any(rez["brivas_poz"].get(d0, {}).get(k, 0) > 0 for k in fan_elig(r.player_id, r.pos) if k != "G")]
            if sod and gaj is not None and ad and "atl" in ad:           # (v1.1.187) papildinājumu skaits ir ierobežots: šovakar iesaka tikai to, kura ieguvums ir zināms un ir tā vērts
                x_ = next((x for x in gaj if int(x["r"].player_id) in {int(q[0].player_id) for q in sod}), None)
                if x_ is None or _fan_adds_taupit(ad, x_, rindas, rez):
                    sod, nav_verts = [], True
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
                sp_t = f'{ieg_t}{e(r_.team)} {"vs" if maj else "@"} {e(pret)}'
                add_ = f'Add {fan_karte_saite(r_.player_id, r_.name, "my-team")}'
                if ir_v is not None:
                    ir_lietots = True
                    lab = f'{add_}<br><small>First move {nosauk(ir_v)} to IR · {sp_t}</small> {fan_pickup_saite(r_.player_id)}'
                elif not pilns:
                    lab = f'{add_}<br><small>{sp_t} · {viet_t}</small> {fan_pickup_saite(r_.player_id)}'
                elif m_ is not None:
                    maina = (m_["pid"], str(r_.name).split(" ", 1)[-1])
                    lab = (f'{add_}, drop {nosauk(m_)}<br><small>{sp_t} · {viet_t}</small> {fan_pickup_saite(r_.player_id, m_["pid"])}')
        if lab:
            out.append(("o", lab))
        else:                                                           # (v1.1.184) izdarīt neko nevar – tikai ziņa (Optional), ar pozīciju un iemeslu
            poz_ = " · ".join(f"{v} {k}" if v > 1 else k for k, v in rez["brivas_poz"].get(d0, {}).items() if k != "G" and v > 0)
            out.append(("i", f'<b>{viet_t}</b>{f" ({poz_})" if poz_ else ""}<br><small>Nobody on your bench can fill {"it" if brv == 1 else "them"}'
                        + (", and you have no adds left this week" if ad and ad.get("atl") == 0 else ", and no free agent who plays tonight is worth one of your adds" if nav_verts else "") + "</small>"))
    if sakt:                                                            # (v1.1.184) katram – kura vietā; agrāk tikai visu saraksts, kuri šovakar nespēlē
        sakt.sort(key=lambda x: -x["r"]["fp"])
        vai = lambda x: f" (or drop him for {e(maina[1])}, see below)" if maina and x["r"]["pid"] == maina[0] else ""      # noqa: E731
        out.append(("s", "<b>Start tonight:</b> " + ", ".join(f'{nosauk(x["r"])} <small>({e(rez["sunas"][x["r"]["pid"]][d0][1])})</small>' for x in sakt)
                    + "<br><small>" + "<br>".join(_fan_sakt_teksts(x, s_, len(sakt) > 1) + vai(x) for x in sakt) + "</small>"))
    if uz_ir and not ir_lietots:                                        # (v1.1.150) IR vieta brīva
        out.append(("w", f'<b>Move {", ".join(nosauk(r) for r in uz_ir)} to IR</b> – frees a roster spot'))
    sec = {"s": 0, "o": 1, "w": 1, "i": 2, "z": 3}
    return sorted(out, key=lambda x: sec[x[0]])


def _fan_ieg_t(x):
    return f'+{x["dp"]:.0f}% win chance' if x["dp"] is not None else f'+{x["ieg"]:.1f} projected {"value" if fan_kategorijas() else "points"}'


def _fan_rost_t(m):
    """(v1.1.156) Izmetamā spēlētāja popularitāte: " · Rust is 54% rostered"."""
    if not m or m.get("rost") is None:
        return ""
    return f' · {_html.escape(str(m["name"]).split(" ", 1)[-1])} is {m["rost"]:.0f}% rostered'


# ---------------------------------------------------------------- Overview bloks "Your week"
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
    return f' · <b title="Players you can still add in this matchup">{a["atl"]} add{"s" if a["atl"] != 1 else ""} left</b>' if "atl" in a and not a.get("sez") else ""


def _fan_rinda_kat(kp_, md, rindas, rez_m):
    """Overview līgas kartītes rezultāts kategoriju līgā: sagaidāmās uzvarētās kategorijas, uzvaras iespēja, pašreizējais W-L-T."""
    ex, n, pp = kp_["ex"], kp_["n"], kp_["pp"]
    mk, pk = md.get("kat_rez") or ({}, {})
    w_, lz, nz = (md.get("wlt") or fan_kat_wlt(mk, pk, (md.get("mans_gs"), md.get("pret_gs")), (fan_gs_min(rindas, rez_m) or {}).get("min", 0))) if (mk or pk) else (0, 0, 0)      # (v1.1.161) ESPN paša rezultāts
    sod_t = f' · <span class="fn-rz">now {w_}-{lz}-{nz}</span>{fan_live_punkts()}' if (w_ or lz) else ""
    return (f'<span class="s" title="How many categories you and your opponent should win in the end">{ex:.1f} – {n - ex:.1f}</span><span class="w {"g" if pp >= 60 else ("r" if pp < 40 else "a")}" title="Your chance to win this matchup">'
            f'Win {pp}%</span><small>expected categories won{sod_t}</small>')


def _fan_rinda_pts(pg, md):
    """Overview līgas kartītes rezultāts punktu līgā: prognozētais gala rezultāts, uzvaras iespēja, pašreizējie punkti."""
    py, po, pp, ry, ro = pg["py"], pg["po"], pg["pp"], pg["ry"], pg["ro"]
    now = (f'<small>projected final · <span class="fn-rz">now {ry:.1f} – {ro:.1f}</span>{fan_live_punkts()}</small>' if md["rez"] and (ry or ro)
           else '<small>projected final score</small>')
    return (f'<span class="s" title="Projected final result: the points now plus what your players and theirs should still add">{py:.1f} – {po:.1f}</span>'
            f'<span class="w {"g" if pp >= 60 else ("r" if pp < 40 else "a")}" title="Your chance to win this matchup">Win {pp}%</span>{now}')


def _fan_vietu_uzdevumi(rindas, vietas, rez, sakt=None):
    """(v1.1.176) Action feed par sastāva vietām (tikai platformu līgās): [(prioritāte, krāsa, "Roster" | "This week", zīme, virsraksts, apakšrinda), …].
    1) vesels spēlētājs IR vietā – platforma neļauj nevienu pievienot; 2) tukša vieta sastāvā, lai gan uz soliņa ir kāds, kurš tur der un šonedēļ vēl spēlē
    (ja viņš spēlē jau šovakar, to pasaka "Start tonight"; (v1.1.187) sakt – tās pārbīdes: vietu, ko tās aizpilda, otrreiz nepiedāvā)."""
    if not any(r.get("slots") for r in rindas):
        return []
    e = _html.escape
    pn = e(fan_platformas_nos(fan_iest().get("avots")))
    nosauk = lambda r: (fan_vartsarga_saite if r["varts"] else fan_karte_saite)(r["pid"], r["name"], "my-team")      # noqa: E731
    out, ves = [], [r for r in rindas if _fan_ir_vesels(r)]
    if ves:
        out.append((1, "a", "Roster", "!", f'<b>Move {" and ".join(nosauk(r) for r in ves)} out of IR</b>',
                    f'Healthy again · {pn} lets you add nobody until {"he leaves" if len(ves) == 1 else "they leave"} the IR spot'))
    sl, sod, plans = _fan_ros_sloti(rindas, vietas, True), rez["ned"]["sodien"], {m["pid"] for _k, m, _r in _fan_sakt_tuksas(sakt)}
    tuk = [(v, c) for v, c in _fan_tuksas(rindas, vietas, _fan_ros_aiznemts(rindas, sl), rez, sl, sakt)
           if c is not None and c["pid"] not in plans and not rez["sunas"].get(c["pid"], {}).get(sod, ("",))[0]]
    if tuk:
        v0, c0 = tuk[0]
        vt = f'Empty {v0} spot' if len(tuk) == 1 else f"{len(tuk)} empty spots"
        out.append((2, "w", "This week", "", f'<b>{vt} in {pn}:</b> ' + (f'put {nosauk(c0)} there' if len(tuk) == 1 else ", ".join(f"{nosauk(c)} in {v}" for v, c in tuk[:4])),
                    f'On your bench now · plays {_fan_dienu_teksts(c0["pid"], rez)}' if len(tuk) == 1 else "On your bench now, but they play this week"))
    return out


# ---------------------------------------------------------------- (v1.1.187) kad papildinājumu pietaupīt un kad vārtsargu nelikt sastāvā
# Pārbaudīts ar 11 šīs sezonas nedēļām (2640 izdomātas komandas-nedēļas, īstie punkti): papildinājums pirmdien dod ~2,6 punktus, svētdien ~1,2, tāpēc
# "pataupīt pēdējo nedēļas nogalei" tikai zaudē. Bet gājiens, kas dod mazāk par 0,6 spēlēm, nav tā vērts, kamēr nedēļā vēl ir spēles: ar šo robežu
# 3–5 papildinājumi nedēļā deva par 0,3–1,1 punktu vairāk nekā, ja ņem visu, kas ir plusā.
FAN_TAUPIT_SP, FAN_TAUPIT_KAT = 0.6, 1.0        # punktu līgā – daļa no sastāva vidējās spēles; kategoriju līgā – uzvaras iespējas procentpunkti
# Vārtsargs: 868 svētdienās un 2773 sestdienās ar startu palikt uz soliņa atmaksājās tikai ap 2 % gadījumu; no 5 procentpunktiem solītais arī piepildījās.
FAN_SARGA_MIN = 0.05


def _fan_taupit_robeza(rindas, rez, kat=False):
    """No cik liela ieguvuma papildinājumu vērts tērēt (punkti vai uzvaras iespējas procentpunkti); None – pēdējā diena ar spēlēm: taupīt vairs nav kam."""
    ned, sod = rez["ned"], rez["ned"]["sodien"]
    if not any(d > sod and ned["sk"].get(d, 0) for d in rez["dienas"]):
        return None
    if kat:
        return FAN_TAUPIT_KAT
    fp = sorted((r["fp"] for r in rindas if not r["varts"] and not r["out"]), reverse=True)[:15]
    return FAN_TAUPIT_SP * sum(fp) / len(fp) if fp else None


def _fan_adds_taupit(ad, x, rindas, rez):
    """Vai labāko gājienu x labāk vēl nedarīt un papildinājumu pietaupīt: {"atl": cik palicis} vai None (papildinājumu skaits nav ierobežots,
    tas vispirms atbrīvo IR vietu, vai ieguvums ir pietiekams)."""
    if not ad or "atl" not in ad or ad.get("sez") or ad["atl"] < 1 or x["ir"] is not None:
        return None
    rob = _fan_taupit_robeza(rindas, rez, x["dp"] is not None)
    return {"atl": ad["atl"]} if rob is not None and (x["ieg"] if x["dp"] is None else x["dp"]) < rob else None


def _fan_bez_starta(rez, pids, d):
    """rez kopija, kurā šie vārtsargi dienā d nav sastāvā."""
    out = dict(rez)
    for k in ("g_st", "g_exp"):
        out[k] = {p: {a: b for a, b in x.items() if not (p in pids and a == d)} for p, x in rez[k].items()}
    return out


def _fan_vg_sargat(md, rindas, rez, vietas, k0):
    """Kategoriju līga: vai šovakar kāds vārtsargs jāatstāj ārpus sastāva, jo vēl viens starts var tikai sabojāt GAA un SV%, bet startu minimums jau ir.
    {"r": [rindas], "dp": uzvaras iespējas pieaugums (0–1), "kat": [kategorijas, kuras tas sargā], "zud": [ko atdod]} vai None."""
    d0 = rez["ned"]["sodien"]
    if d0 not in rez["dienas"] or not {"gaa", "svp"} & set(k0["kats"]):
        return None
    saku, R = fan_sakusas()[0], {r["pid"]: r for r in rindas}
    st_ = [p for p, x in rez["g_st"].items() if x.get(d0, 0) >= 0.5 and p in R and R[p]["team"] not in saku]
    lab, lk = None, fan_kat_likmes()
    for S in [{p} for p in st_] + ([set(st_)] if len(st_) > 1 else []):
        k1 = fan_kat_prognoze(md, rindas, vietas, _fan_bez_starta(rez, S, d0), 0, r2=k0["r2"], lk=lk)
        if lab is None or k1["p"] > lab[0] + (0.01 if len(S) > 1 else 0):
            lab = (k1["p"], S, k1)
    if lab is None or lab[0] - k0["p"] < FAN_SARGA_MIN:
        return None
    iz = {a[0]: b[3] - a[3] for a, b in zip(k0["rinda"], lab[2]["rinda"]) if a[0] in FAN_KAT_VARTS}
    p1 = {a[0]: a[3] for a in lab[2]["rinda"]}
    kat = [k for k in ("gaa", "svp") if iz.get(k, 0) > 0.02]
    return {"r": sorted((R[p] for p in lab[1]), key=lambda r: -r["fp"]), "dp": lab[0] - k0["p"], "kat": kat, "vada": bool(kat) and all(p1[k] >= 0.5 for k in kat),
            "zud": [k for k in ("w", "sv", "so") if iz.get(k, 0) < -0.05]}


def _fan_vg_sargat_uzd(o, z, k):
    """Uzdevums "Sit … tonight"; padomu likt šo pašu vārtsargu sastāvā noņem. Ja platformā viņš jau ir uz soliņa – tikai ziņa (Optional)."""
    e, ids = _html.escape, {r["pid"] for r in z["r"]}
    nos = " and ".join(fan_vartsarga_saite(r["pid"], r["name"], "my-team") for r in z["r"])
    kat = " and ".join(FAN_KAT[x].replace("-", "−") for x in z["kat"])
    ka = (f"You lead {kat}, and another start can cost you {'it' if len(z['kat']) == 1 else 'them'}" if z["vada"] else
          f"Another start is more likely to hurt your {kat} than to help" if kat else "Another start is more likely to hurt you than to help")
    ka += f'; you give up a little in {" and ".join(FAN_KAT[x] for x in z["zud"])}' if z["zud"] else ""
    o["darbi"] = [d_ for d_ in o["darbi"] if not (d_[2] == "Tonight" and _re_af.search(r"^Start |probably start", _fan_uzd_teksts(d_[4]))
                                                  and ids & {int(n) for n in _re_af.findall(r"[?;&]g=(\d+)", d_[4].split("<br", 1)[0])})]
    if o.get("sakt"):
        o["sakt"] = {i: x for i, x in o["sakt"].items() if i not in ids}
    sola = all(r.get("slots") == "BE" for r in z["r"])
    vf = "Keep" if sola else "Sit"
    o["darbi"].append((1, "a" if not sola else "c", "Tonight", "", f'<b>{vf} {nos} {"on your bench" if sola else ""} tonight</b><br><small>+{z["dp"] * 100:.0f}% win chance · {e(ka)}</small>'.replace("  ", " "),
                       "", _fan_nav_saite("my-team", "Matchup ›" if sola else "Fix lineup ›", lg=k)))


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
            o["kom"] = fan_knos(sn) or (t_d["nos"] if t_d else "") or sn.get("orig_k") or ""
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
        # (v1.1.156) labākie gājieni; (v1.1.169) arī vārtsargi – tie paši skaitļi, ko rāda Pickups lapa. Ja papildinājumu vairs nav – nerēķina
        ad = o["adds_atl"] = fan_adds_atlikums()
        beigusies = bool(ad and ad.get("atl") == 0)                            # (v1.1.161) šonedēļ pievienot vairs nevar
        md_k = _fan_maca_kat(0)
        sakt_k = o["sakt"] = _fan_sakt_pari(rindas, rez, vietas)               # (v1.1.184) kas šovakar jāliek sastāvā – tos pašus neiesaka izmest
        izv_ = (st.session_state.get("fan_ieteikts", {}).get(k), set(sakt_k))
        gaj = o["gaj"] = [] if beigusies else _fan_noturet(k, _fan_gajieni_pec(rindas, vietas, kand, md_k, rez=rez_m, izvele=izv_))
        for lv, h in fan_sovakar_bridinajumi(rindas, rez, kand, gaj):
            for l0 in ("my-team", "pickups"):                                     # saites – šajā līgā
                h = h.replace(f'data-nav="u:{l0}?', f'data-nav="u:{l0}?lg={k}&amp;').replace(f'href="/{l0}?', f'href="/{l0}?lg={k}&amp;')
            if lv in lim:
                sov.append((lim[lv], h))
        for (p_, c_), h0 in sov:                           # (v1.1.147) katrs šovakara brīdinājums – sava rinda laika līnijā
            tr = _re_af.search(r'\s*<a class="nav-a fn-td-go fn-pku".*?</a>', h0, _re_af.S)      # (v1.1.153) poga – rindas labajā malā, kā visur
            go = tr.group(0).strip() if tr else _fan_nav_saite("my-team", "Fix lineup ›" if p_ == 0 else "Lineup ›", **lg_)
            o["darbi"].append((p_, c_, "This week" if c_ == "w" else "Tonight", "", h0.replace(tr.group(0), "") if tr else h0, "", go))
        for x_ in _fan_vietu_uzdevumi(rindas, vietas, rez, sakt_k):            # (v1.1.176) vesels IR vietā, tukša vieta platformas sastāvā
            o["darbi"].append(x_ + (_fan_nav_saite("my-team", "Lineup ›", **lg_),))
        # labākie papildinājumi tavam sastāvam (Overview "Best pickups for you")
        o["adds"] = []
        o["vien"] = "value" if fan_kategorijas() else "pts"
        if not kand.empty:
            for r_, n_, p2, _d in fan_labakie_papildinajumi(rez, kand, 0, 4):
                o["adds"].append((float(p2), int(r_.player_id), r_.name, r_.team, FAN_POZ.get(r_.pos, r_.pos),
                                  f'{n_} game{"s" if n_ != 1 else ""} fit your empty spots', None))
        # mačs
        o["atr"] = fan_live_atr()                                             # (v1.1.165) dati vārtu gaismai
        md = fan_maca_dati(0, kategorijas=True)
        if not md.get("kluda"):
            if fan_kategorijas():                          # (v1.1.145) kategoriju līga – tā pati prognoze kā My team lapā
                kp_ = fan_kat_prognoze(md, rindas, vietas, rez_m, 0)
                ex, n, pp = kp_["ex"], kp_["n"], kp_["pp"]
                o["rinda"] = _fan_rinda_kat(kp_, md, rindas, rez_m)
                sarg = _fan_vg_sargat(md, rindas, rez_m, vietas, kp_)                 # (v1.1.187) vārtsargu šovakar labāk nelikt
                if sarg:
                    _fan_vg_sargat_uzd(o, sarg, k)
            else:
                pg = fan_punktu_prognoze(md, vietas, rez_m, 0)
                py, po, pp = pg["py"], pg["po"], pg["pp"]
                o["rinda"] = _fan_rinda_pts(pg, md)
        if not o["rinda"]:
            o["rinda"] = f'<span class="s">{rez["proj"]:.1f}</span><small>projected points this week</small>'
        # (v1.1.156) vārtsargu startu minimums
        gm = fan_gs_min(rindas, rez_m)
        # (v1.1.169) vairāki papildinājumi vienā sarakstā: katru nākamo rēķina pēc iepriekšējiem (viena brīva IR vieta vai viens izmetamais diviem neder);
        # ja palicis viens papildinājums – sarakstā ir tikai labākais
        gaj_r, gaj_v, pirms, pedejais = gaj, "Best move", [], bool(ad and ad.get("atl") == 1)
        vert, pid_ = (lambda x: x["ieg"] if x["dp"] is None else x["dp"]), (lambda x: int(x["r"].player_id))      # noqa: E731
        sv_ = next((d_ for d_ in o["darbi"] if d_[2] == "Tonight" and "tadd=" in str(d_[6])), None)      # šovakara papildinājums
        sv_p = [int(x) for x in _re_af.search(r"tadd=(\d+)\D+(\d+)", str(sv_[6])).groups()] if sv_ else [0, 0]
        if sv_ and pedejais and gaj and pid_(gaj[0]) != sv_p[0]:
            o["darbi"], sv_ = [d_ for d_ in o["darbi"] if d_ is not sv_], None
        if gm and gm["risks"]:
            g1 = None if beigusies else next(iter(_fan_gajieni_pec(rindas, vietas, None, md_k, izvele=(None, izv_[1]))), None)      # kā Pickups → Goalies
            pap, go, sak_ = ("No adds left this week" if beigusies else ""), _fan_nav_saite("my-team", "Matchup ›", **lg_), "uzreiz"
            if g1 and sv_ and (pedejais or g1["ir"] is not None or (g1["drop"] and g1["drop"]["pid"] == sv_p[1])):      # abus nevar: pirmais tas, kas dod vairāk
                gt = next((x for x in gaj if pid_(x) == sv_p[0]), None)
                if gt is None or vert(gt) <= vert(g1):
                    o["darbi"], sv_ = [d_ for d_ in o["darbi"] if d_ is not sv_], None
                elif not pedejais:
                    g1, sak_ = next(iter(_fan_gajieni_pec(rindas, vietas, None, md_k, [sv_p], izvele=(None, izv_[1]))), None), "pec"
            pirms = [sv_p] if sv_ else []
            if g1 and pedejais and gaj and pid_(gaj[0]) != pid_(g1) and vert(gaj[0]) > vert(g1):      # (v1.1.161) vienīgais papildinājums – labākajam gājienam
                kur_ = "tonight's move" if sv_ else "the move below"
                pap = f"Your last add is worth more on {kur_}"
            elif g1:
                gr, m_, ir_, dp_ = g1["r"], g1["drop"], g1["ir"], g1["dp"]
                dn_ = [d_ for d_, p_ in g1["st"].items() if p_ >= 0.5] or [max(g1["st"], key=g1["st"].get)]
                pap = (f'Add {fan_vartsarga_saite(gr.player_id, gr.name, "my-team")}{_fan_waiver_birka(gr.player_id, {gr.player_id: g1["wv"]} if g1["wv"] else {})}'
                       + (f', drop {e(m_["name"])}' if m_ else (f' – move {e(ir_["name"])} to IR first' if ir_ else ""))
                       + (f' · +{dp_:.0f}% win chance' if dp_ is not None and dp_ >= 0.5 else "") + f' · {sum(g1["st"].values()):.1f} starts ({", ".join(DN_EN[d_.weekday()] for d_ in dn_)})'
                       + (" · your last add this week" if pedejais else ""))
                go = fan_pickup_saite(gr.player_id, m_["pid"] if m_ else None, lg=k, pirms=pirms if sak_ != "uzreiz" else ())
                pirms.append([pid_(g1), int(m_["pid"]) if m_ else 0])
                if ir_ is not None:                                       # (v1.1.161) IR un papildinājums – viens uzdevums
                    o["darbi"] = [d_ for d_ in o["darbi"] if not (d_[2] == "This week" and "to IR</b>" in str(d_[4]))]
            kapec = (f'Your league needs {gm["min"]} goalie starts this week. With fewer, ' + (("GAA and SV% do not count for you." if d is not None else "you can lose the goalie categories.")
                     if fan_kategorijas() else "you lose points."))
            o["darbi"].append((0, "r", "Goalies", "!", f'<span title="{kapec}">Goalie starts: {gm["kopa"]:.1f} of {gm["min"]} needed</span>', pap, go))
        elif sv_:
            pirms = [sv_p]
        if gaj and pirms and not (pirms == [sv_p] and pid_(gaj[0]) == sv_p[0]):      # labākais jau ir šovakara uzdevumos – otru nerāda
            gaj_r, gaj_v = (_fan_gajieni_pec(rindas, vietas, kand, md_k, pirms, izvele=(None, izv_[1])) if not ad or ad.get("atl", 99) > len(pirms) else []), "Best move after that"
        # (v1.1.156) labākais gājiens
        if gaj_r and not beigusies:
            x = gaj_r[0]
            sov_t = " ".join(str(d_[4]) for d_ in o["darbi"] if d_[2] == "Tonight")
            if x["drop"]:
                o["adds"].append((float(x["ieg"]), pid_(x), x["r"].name, x["r"].team, FAN_POZ.get(x["r"].pos, x["r"].pos), f'swap for {x["drop"]["name"]}', int(x["drop"]["pid"])))
            if f"={pid_(x)}&" not in sov_t.replace('"', "&"):                      # tas pats papildinājums jau ir šovakara uzdevumos
                if x["ir"]:                                                    # IR un papildinājums – viens uzdevums
                    o["darbi"] = [d_ for d_ in o["darbi"] if not (d_[2] == "This week" and "to IR</b>" in str(d_[4]))]
                t_, sp_ = _fan_gajiens_tx(x)            # (v1.1.171) saites kā citiem uzdevumiem – uz My team; Overview tās pārraksta uz sevi ar līgu (_fan_ov_saites)
                iv_ = [r["name"].split(" ", 1)[-1] for r in rindas if _fan_ir_vesels(r)]
                sp_ += f' · first move {e(" and ".join(iv_))} out of IR' if iv_ else ""
                if x["drop"] and x["drop"]["pid"] in sakt_k:                   # (v1.1.184) šovakar viņš vēl spēlē tev – "Start tonight" viņu liek sastāvā
                    sp_ += f" · do it after tonight's games – {e(str(x['drop']['name']).split(' ', 1)[-1])} still plays for you"
                taup = _fan_adds_taupit(ad, x, rindas, rez_m) if gaj_v == "Best move" else None
                if taup:                                                       # (v1.1.187) tik mazam ieguvumam papildinājumu labāk netērēt
                    ap_ = f'The best move now is to {t_[0].lower() + t_[1:]}: only {_fan_ieg_t(x)}. An add later this week is usually worth more.'
                    t_ = "Save your last add for now" if taup["atl"] == 1 else f'Save your {taup["atl"]} adds for now'
                    o["darbi"].append((5, "c", "This week", "", f"<b>{t_}</b>", ap_, fan_pickup_saite(pid_(x), x["drop"]["pid"] if x["drop"] else None, lg=k)))
                else:
                    o["darbi"].append((3, "g", "This week", "＋", f"{gaj_v}: " + t_[0].lower() + t_[1:], f'{_fan_ieg_t(x)} · {sp_}',
                                       fan_pickup_saite(pid_(x), x["drop"]["pid"] if x["drop"] else None, lg=k, pirms=pirms if gaj_v != "Best move" else ())))
        # sastāvs ar roku – vecs
        if sn.get("avots") == "manual":
            try:
                dn = (datetime.date.today() - datetime.date.fromisoformat(sn.get("manual_ts") or "")).days
            except Exception:
                dn = None
            if dn is not None and dn > 3:
                o["darbi"].append((1, "a", "Roster", "✎", f"Roster last updated {dn} days ago", "After adds, drops or trades update it",
                                   _fan_nav_saite("my-team", "Update ›", **lg_)))
        o["nakts"] = fan_nakts_josla(k)                                       # (v1.1.172) "Last night": kā šai komandai gāja pagājušajā naktī (nakts.py)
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
_FAN_UZD_VEIDI = (("inj", r"^Injured in your"), ("sit", r"^(Sit|Keep) .+ tonight"), ("tau", r"^Save your "), ("nsx", r"probably not start"), ("ns", r"will not start"), ("gsx", r"probably start"),
                  ("st", r"^Start\b"), ("irv", r"^Move .+ out of IR"), ("ir", r"^Move .+ to IR"), ("tuk", r"^(Empty |\d+ empty )"), ("add", r"^(Add |Best move)"), ("brv", r"empty spots? tonight"),
                  ("beh", r"^Behind in"), ("sw", r"^Swing categories"), ("tuvs", r"^Close matchup"), ("gmin", r"^Goalie starts"), ("upd", r"^Roster last updated"),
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
    Atgriež True, ja līgas ir (citādi – fantasy.py: _fan_ov_bez_komandas)."""
    L, _i = fan_ligas()
    if not fan_vairakas_ligas():                       # free – tikai aktīvā līga
        L = [(_i, L[_i])] if L and not fan_liga_tuksa(L[_i]) else []
    else:
        L = [(k, sn) for k, sn in enumerate(L) if not fan_liga_tuksa(sn)]
    if not L:
        return False
    fan_nakts_ielade([sn for _k, sn in L])                      # (v1.1.172) vakardienas sastāvi visām līgām vienlaikus
    _fan_ov_fragments([_fan_ligas_kopsavilkums(k, sn) for k, sn in L], dict(L))
    return True


def _fan_dienu_laiki(dienas):
    """(v1.1.189) {diena: (pirmās, pēdējās spēles sākums Rīgas laikā)} – tām dienām, kas ir kalendārā. Diena ir NHL (un ESPN) diena pēc Amerikas datuma:
    trešdienas spēles Rīgā notiek no trešdienas vakara līdz ceturtdienas rītam."""
    def _rekins():
        kal = _fan_kal_rs()
        if kal is None or kal.empty:
            return {}
        t = pd.to_datetime(kal["sakuma_laiks_utc"], utc=True, errors="coerce")
        et = t.dt.tz_convert(FAN_ET).dt.date
        return {d: (x.min().tz_convert(da.LV_TZ), x.max().tz_convert(da.LV_TZ)) for d, x in t[et.isin(set(dienas))].groupby(et)}
    return _fan_vienreiz(("d_laiki", VERSIJA, dienas[0], dienas[-1]), _rekins)


def _fan_dn_laiks(t):
    """Nedēļas diena un pulksteņa laiks Rīgā: "Thu 05:00"."""
    t = t.tz_convert(da.LV_TZ)
    return f"{DN_EN[t.weekday()]} {t:%H:%M}"


def fan_sovakar_josla(mani=None):
    """Overview "Tonight" josla ar nedēļas stabiņiem (HTML). mani – cik manu spēlētāju šovakar spēlē (None – nav komandas).
    (v1.1.189) Laikiem klāt nedēļas diena un pēdējās spēles sākums, zem stabiņiem – ka dienas ir kā ESPN: lietotājs skaitīja pēc Rīgas datuma un domāja, ka te ir kļūda."""
    e, ned = _html.escape, fan_nedela(0)
    sod = ned["sodien"]
    sk = ned["sk"].get(sod, 0)
    sk_v = fan_sakuma_kopsavilkums() if "fan_sakuma_kopsavilkums" in globals() else None
    pv, pirma_t = _fan_puck_ts()
    ped_t = max(fan_sakumi_sovakar().values()) if pirma_t is not None else None
    pirma = _fan_dn_laiks(pirma_t) if pirma_t is not None else ""
    nak = "" if sk else _fan_nakama_spelu_diena()                    # (v1.1.160) dienā bez spēlēm – kad nākamās
    sakusas_ = fan_sakusas()[0]
    n_beig = len(fan_beigusas() & sakusas_) // 2                    # (v1.1.158) beigušās un notiekošās atsevišķi
    n_live = len(sakusas_) // 2 - n_beig
    mx, dl = max([ned["sk"].get(d, 0) for d in ned["dienas"]] + [1]), _fan_dienu_laiki(ned["dienas"])
    kad = lambda d: "" if d not in dl else f', {_fan_dn_laiks(dl[d][0])}' + (f' – {_fan_dn_laiks(dl[d][1])}' if dl[d][1] != dl[d][0] else "") + " in Riga"      # noqa: E731
    stab = "".join(
        f'<div class="{("vg " if d in ned["vieglas"] else "") + ("sd" if d == sod else "") + (" pg" if d < sod else "")}" title="{DN_EN[d.weekday()]} {d:%b} {d.day}: {_fan_dsk(ned["sk"].get(d, 0), "NHL game")}{kad(d)}{" · light night: few teams play, so most fantasy teams have empty spots" if d in ned["vieglas"] else ""}">'
        f'<i style="height:{max(3, round(ned["sk"].get(d, 0) / mx * 46))}px"></i>{DN_EN[d.weekday()]}<br>{ned["sk"].get(d, 0)}</div>'
        for d in ned["dienas"])
    return (
        f'<div class="fn-band"><div><h3>Tonight · {DN_EN[sod.weekday()]} {sod.strftime("%b")} {sod.day}</h3><div class="m">'
        f'<span><b>{sk}</b> game{"s" if sk != 1 else ""}{" · <em>light night</em>" if sod in ned["vieglas"] else ""}{f" · {n_beig} final" if n_beig and n_beig < sk else ""}{f" · {n_live} live" if n_live else ""}</span>'
        + (f'<span>{pv} puck <b>{e(pirma)}</b>{f" · last <b>{e(_fan_dn_laiks(ped_t))}</b>" if ped_t != pirma_t else ""}</span>' if pirma else (f'<span>{"all games finished" if not n_live else "no more games to start"}</span>' if pv == "done" else ""))
        + (f'<span>next games <b>{e(nak)}</b></span>' if nak else "")
        + (f'<span title="Starting goalies already confirmed for tonight, of all who will start">goalies <b>{sk_v[1]}/{sk_v[2]}</b></span>' if sk_v and pirma else "")
        + (f'<span title="Players from your teams who play tonight">your players <b>{mani}</b></span>' if mani is not None else "") + f'</div></div><div class="fn-bars">{stab}<small>NHL days, as in ESPN: a game at 02:00 counts for the day before</small></div></div>')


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
    n, pirma = len(kop), _fan_puck()[1]
    # 1) Tonight + nedēļas stabiņi
    st.markdown(fan_sovakar_josla(len(set().union(*[o["sodien"] for o in kop]) if kop else set())), unsafe_allow_html=True)
    # 2) līgu kartītes – vienmēr vienā rindā
    blv = "full" if n <= 3 else ("compact" if n == 4 else "mini")
    h, akt, tg_ = "", fan_ligas()[1], pd.Timestamp.now(tz="UTC")
    for o in kop:
        nk = o.get("nakts") or ("", None)                            # (v1.1.172) pazūd, kad sākas nākamā spēle (arī tad, ja lapa stāv vaļā)
        td = len([x for x in o["darbi"] if _fan_af_grupa(x[0], x[1], x[2]) != "opt"])
        h += (f'<a class="nav-a fn-gb fn-kk" style="--k:{o["kr"]}"{' data-akt="1"' if o["k"] == akt else ""}{o.get("atr", "")} data-nav="u:my-team?lg={o["k"]}" href="{e(iekseja_saite("my-team", lg=o["k"]))}" '
              f'target="_blank" rel="noopener"><div class="h"><span class="fn-pf {o["zk"]}">{e(o["zt"])}</span><span class="n">{e(o["nos"])}</span></div>'
              f'<div class="tm">{e(o["kom"])}{" · " + e(o["vieta"]) if o["vieta"] else ""}</div>{o["rinda"]}'
              f'<div class="ft"><span><u title="Games your lineup still plays in this matchup">{o["speles"]} games left</u> · <u title="Empty lineup spots: nobody plays there that day. All days of the week together">{o["brivas"]} empty</u>{_fan_adds_kart(o)}</span>'
              f'<span class="td{" z" if not td else ""}" title="{"Tasks of this league, in the list below" if td else "No tasks for this league right now"}">{(str(td) + " to do") if td else "✓ all set"}</span></div>{nk[0] if nk[1] is not None and tg_ < nk[1] else ""}</a>')
    st.markdown((FAN_NAKTS_CSS if "ln-a" in h else "") + f'<div class="fn-gr {blv}{" tel3" if n >= 3 else ""}" style="--n:{n}">{h}</div>', unsafe_allow_html=True)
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


FAN_SPELE_KAV = pd.Timedelta(minutes=25)                          # (v1.1.184) grafika laiks pagājis tik sen, bet tablo spēle vēl nav sākusies → aizkavēta


def fan_sakumi_sovakar():
    """(v1.1.184) {komanda: sākums UTC} šovakar: NHL grafika laiks, ko precizē tablo (ESPN). Sākusies vai pārcelta agrāk → agrākais laiks. Vēlāku tablo laiku
    ņem tikai tad, kad grafika laiks jau pagājis un spēle tiešām nav sākusies: 28.12.2026. WPG–SJS tablo pirms spēles rādīja 03:00, bet tā sākās pēc grafika
    (02:00) – "vēl ir stunda" būtu sliktākā kļūda. Bez tablo – grafiks."""
    def _rekins():
        d0, tg = fan_sodien(), pd.Timestamp.now(tz="UTC")
        sk, tb = dict(_fan_sodien_sakumi(VERSIJA, d0)), fan_nhl_tablo(d0)
        for k, t in sk.items():
            s = tb.get(k) or {}
            t2 = pd.Timestamp(s["t"], unit="s", tz="UTC") if s.get("t") else None
            if s.get("st") in ("in", "post") and t > tg:
                sk[k] = tg
            elif s.get("st") == "pre" and t2 is not None and (t2 < t or t2 > tg >= t + FAN_SPELE_KAV):
                sk[k] = t2
        return sk
    return _fan_vienreiz(("sak_sov", VERSIJA, fan_sodien()), _rekins)


def fan_sakusas():
    """(v1.1.155) (komandas, kuru spēle šovakar jau sākusies; vai sākušās visas šodienas spēles)."""
    def _rekins():
        try:
            sk = fan_sakumi_sovakar()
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
            sk = fan_sakumi_sovakar()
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
        sk = fan_sakumi_sovakar()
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
        if viena and "tadd=" not in g_ and "tset=" not in g_:
            g_ = ""
        t_, s_ = (t_, s_) if viena else (_fan_ov_saites(t_, o["k"]), _fan_ov_saites(s_, o["k"]))
        dn = _fan_uzd_diena(x)
        pz = f'Hide until {"tomorrow" if dn else "next week"}'
        x_ = (f'<a class="nav-a fn-ah" data-nav="h:+{a}.{"d" if dn else "n"}" href="#" role="button" aria-label="{pz}" data-pz="{pz}">{_FAN_X_SVG}</a>' if a
              else '<span class="fn-ah-t"></span>')
        return (f'<div class="fn-ti">{_birka(o)}<div class="tx"><b>{t_}</b>'
                f'{"<p>" + s_ + "</p>" if s_ else ""}</div>{g_}{x_}</div>')
    # (v1.1.186) uzdevumu skaits kā telefona lietotnēm: sarkans burbulis virsraksta stūrī; kad nav ko darīt, burbuļa nav (zem tā ir "You are all set")
    h = ('<div class="fn-sec"><h3>Action feed'
         + (f'<span class="fn-nb" title="{stepj} task{"s" if stepj != 1 else ""} to do" aria-label="{stepj} to do">{stepj}</span>' if stepj else "")
         + f'</h3>{fan_zin_html() if "fan_zin_html" in globals() else ""}</div>') if virsr else ""
    if not stepj and tikai is None:
        h += (f'<div class="fn-allset"><b>✓ You are all set</b><span>Nothing {"else is " if slepti else ""}urgent right now.</span></div>')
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
