# NHL stats – lapas/fantasy/pieslegeji.py: līgu pieslēdzēji (kopš v1.1.134) – katra platforma (ESPN, vēlāk Fantrax, Yahoo)
# atgriež VIENU kopīgu līgas formātu, ko lieto visas Fantasy lapas. Jaunu platformu pievieno ar vienu ierakstu FAN_PIESLEGEJI.
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi. Visi nosaukumi – fan_ / FAN_.
#
# KOPĪGAIS LĪGAS FORMĀTS (fan_liga_ielasit atgriež šo vai {"kluda": "private" | "notfound" | "empty" | "error: …"}):
#   platforma  – "espn" | "fantrax" | "yahoo"
#   nos        – līgas nosaukums
#   komandas   – [{"id", "nos", "abbr", "sastavs": [{"ext_id" (platformas spēlētāja id), "vards", "slots" (C/LW/RW/F/D/G/UTIL/BE/IR),
#                 "elig" (derīgās vietas), "poz", "inj", "drop_ok", "no_rit" (pievienots – spēlē no rītdienas), "aiziet" (izmests – skaitās tikai
#                 līdz šodienas beigām), "ir_rit" (no rītdienas IR vietā), "no_ir" (no rītdienas atkal sastāvā),
#                 "slots_rit" (vieta rītdienas sastāvā, ja cita)}]}]
#   vietas     – {"C": 2, "LW": 2, …} vietu skaits sastāvā
#   pts, gpts  – punkti par statistiku (laukuma spēlētāji / vārtsargi); kategoriju līgā – tukši
#   tips       – platformas punktu veids (piem. "H2H_POINTS"; bez "POINT" = kategoriju līga), kat – kategorijas (FAN_KAT atslēgas)
#   nezin, nezin_k – punktu noteikumi / kategorijas, ko lietotne neskaita
#   maci       – {mača periods: {komandas id: {"pret", "pts", "pret_pts", "kat", "pret_kat", "gs", "jel", "dzivs"}}}, macu_per – pašreizējais periods
#                pts / kat – līdz šim mačā; dzivs = True, ja tajos ir arī šovakar notiekošās spēles; jel – izejas skaitļi GAA, SV% un ATOI precīzai
#                saskaitīšanai: {"gs", "ga", "sa", "min", "toi", "gp"} (minūtes) vai {}; wlt – platformas paša (uzvaras, zaudējumi, neizšķirti) vai None
#   pievieno_no – diena (ISO), no kuras šobrīd pievienots spēlētājs spēlētu, ja šodiena platformā jau slēgta; citādi None
#   poz_lim    – {"G": 4} – cik šīs pozīcijas spēlētāju drīkst būt komandā
#   adds       – {"mac": limits mačā | -1, "pa_dienam": limits × spēļu dienas, "sez": limits sezonā | -1}
#   mainas     – (v1.1.176) līgas noteikumi maiņām (trade): {"beigas": pēdējais brīdis (UTC, ISO) | None, "izsk_h": cik stundu līga pieņemtu maiņu izskata | None,
#                "veto": cik pretbalsu to atceļ | 0, "max": cik maiņu sezonā | -1} vai None, ja platforma to nedod; komandām "mainas_sk" – cik maiņu jau izdarīts
#   periodi    – {mača periods: ("2026-12-21", "2026-12-27")} pirmā un pēdējā diena (mačs var būt arī 2 nedēļas); nav zināms → tukšs
#   vecs       – True, ja platforma tikko neatbildēja un rādīta pēdējā izdevusies kopija ("ielade" – kad tā nolasīta)
#   sov        – {komandas id: {spēlētāja id: (uzvārds, punkti, vārti, piespēles, vārtsarga uzvaras)}} – kas šodien jau savācis punktus sastāvā (bez soliņa un IR; kategoriju līgā
#                punkti ir 0), sp – platformas diena
#   vgs        – (v1.1.168) {spēlētāja id: 1 | 2} – vārtsargi, kas šodien jau stājušies vārtos: 1 – spēle vēl turpinās, 2 – uzvara / zaudējums jau ieskaitīts;
#                None – platforma to nedod
#   dz_t       – (v1.1.165) spēļu laikā: kad (epoch) mača rezultāts pārlasīts atsevišķi – jaunāks par "ielade" (sk. tiesraide.py)
# Spēlētāja id → NHL id: fan_uz_nhl(platforma) (ESPN – fantasy_espn.csv).
#
# KO PLATFORMAI JĀPROT (FAN_PIESLEGEJI ieraksts): ielasit(lid) → līga; uz_nhl() → {ext_id: NHL id}; waivers(lid); rezultats – mačs spēļu laikā (tiesraide.py);
#   (v1.1.172) dienas_sastavi(lid, d) → funkcija bez parametriem, kas nolasa {komandas id: sastāvs dienā d}; dienas_nr(d) → platformas dienas numurs, ko
#   salīdzina ar "sp" (abas – "Last night", nakts.py; bez tām kartītē šīs rindas vienkārši nav); notirit() – iztīra atmiņu.

FAN_SLOTI = {0: "C", 1: "LW", 2: "RW", 3: "F", 4: "D", 5: "G", 6: "UTIL", 7: "BE", 8: "IR"}
FAN_ESPN_STATI = {13: ("pts", "g"), 14: ("pts", "a"), 15: ("pts", "pm"), 17: ("pts", "pim"), 29: ("pts", "sog"), 31: ("pts", "hit"),
                  32: ("pts", "blk"), 38: ("pts", "ppp"), 39: ("pts", "shp"), 22: ("pts", "gwg"), 23: ("pts", "fow"),
                  0: ("gpts", "gs"), 1: ("gpts", "w"), 4: ("gpts", "ga"), 6: ("gpts", "sv"), 7: ("gpts", "so"), 9: ("gpts", "otl")}
FAN_ESPN_KAT = {13: "g", 14: "a", 15: "pm", 16: "pts", 17: "pim", 29: "sog", 31: "hit", 32: "blk", 38: "ppp", 39: "shp",
                22: "gwg", 23: "fow", 27: "atoi", 1: "w", 6: "sv", 7: "so", 10: "gaa", 11: "svp"}        # (v1.1.133) ESPN statId → kategorija
# (v1.1.134) 22 GWG, 23 FOW – pēc espn-api bibliotēkas numerācijas; jāpārbauda ar īstu līgu, kurā tās ir
FAN_ESPN_POZ = {1: "C", 2: "LW", 3: "RW", 4: "D", 5: "G"}


# ---------------------------------------------------------------- ESPN līga
def fan_espn_sezona():
    """ESPN sezonu sauc pēc beigu gada: 20262027 → 2027. (v1.1.161) Pēc kalendāra, nevis pēc pēdējās spēles – jaunās sezonas līgai jāstrādā
    jau pēc drafta, pirms pirmās spēles."""
    return _fan_vienreiz("gaid_sez", lambda: da.gaidama_sezona(KAL)) % 10000


FAN_ESPN_TTL = 120          # (v1.1.142) sekundes: ESPN sastāvs kešatmiņā max 2 min (agrāk 10 min); poga "Refresh" – uzreiz


@st.cache_data(show_spinner=False, ttl=FAN_ESPN_TTL, max_entries=300)
def fan_espn_liga(liga_id, sezona):
    """Nolasa publisku ESPN līgu. Atgriež {"nos", "komandas": [{"id", "nos", "abbr", "sastavs": [...]}], "vietas", "pts", "gpts"} vai {"kluda": ...}.
    (v1.1.142) + "ielade" (UTC laiks, kad dati nolasīti), komandām "rek" (uzvaras, zaudējumi, neizšķirti) un "vieta" (vieta līgā)."""
    import requests
    parauga = os.environ.get("NHL_ESPN_PARAUGS")              # tikai testiem: JSON fails (vai mape ar <liga_id>.json) ESPN atbildes vietā
    try:
        if parauga:
            if os.path.isdir(parauga):
                parauga = os.path.join(parauga, f"{int(liga_id)}.json")
                if not os.path.exists(parauga):
                    return {"kluda": "notfound"}
            with open(parauga, encoding="utf-8") as f:
                d = json.load(f)
        else:
            url = f"https://lm-api-reads.fantasy.espn.com/apis/v3/games/fhl/seasons/{int(sezona)}/segments/0/leagues/{int(liga_id)}"
            prm = [("view", "mTeam"), ("view", "mRoster"), ("view", "mSettings"), ("view", "mMatchupScore"),   # (v1.1.131) + mači
                   ("view", "mScoreboard")]                 # (v1.1.156) + kategoriju vērtības mačā (scoreByStat) – bez šī skata ESPN tās nedod
            hdr = {"User-Agent": "Mozilla/5.0", "Accept": "application/json", "Cache-Control": "no-cache", "Pragma": "no-cache"}
            # (v1.1.142) papildu parametrs ar laiku – lai starpniekserveri (CDN) neatgriež vecu sastāvu pēc izmaiņām ESPN
            r = requests.get(url, params=prm + [("_", str(int(time.time())))], headers=hdr, timeout=15)
            if r.status_code == 400:                          # ja ESPN nepieņem papildu parametru – bez tā
                r = requests.get(url, params=prm, headers=hdr, timeout=15)
            if r.status_code in (401, 403):
                return {"kluda": "private"}
            if r.status_code == 404:
                return {"kluda": "notfound"}
            r.raise_for_status()
            d = r.json()
    except Exception as ex:
        return {"kluda": f"error: {type(ex).__name__}"}
    try:
        return _fan_espn_apstradat(d, liga_id, sezona)
    except Exception as ex:                                   # (v1.1.162) atbilde citā formā, nekā gaidīts – lapa turpina ar pēdējo izdevušos kopiju
        import sys
        import traceback
        print(f"ESPN līga {liga_id}: neizdevās apstrādāt atbildi\n{traceback.format_exc()}", file=sys.stderr, flush=True)
        return {"kluda": f"error: {type(ex).__name__}"}


def fan_espn_rezultats(liga_id):
    """(v1.1.165) Tikai mača rezultāts – spēļu laikā to pārlasa bieži, tāpēc bez sastāviem un iestatījumiem (~95 KB; visa līga ~660 KB). Kļūda → None."""
    import requests
    try:
        parauga = os.environ.get("NHL_ESPN_PARAUGS")
        if parauga:
            f_ = next((x for x in (os.path.join(parauga, f"{int(liga_id)}{g}.json") for g in ("_live", "")) if os.path.isdir(parauga) and os.path.exists(x)), None)
            if not f_:
                return None
            with open(f_, encoding="utf-8") as f:
                d = json.load(f)
        else:
            url = f"https://lm-api-reads.fantasy.espn.com/apis/v3/games/fhl/seasons/{fan_espn_sezona()}/segments/0/leagues/{int(liga_id)}"
            r = requests.get(url, params=[("view", "mMatchupScore"), ("view", "mScoreboard"), ("_", str(int(time.time())))], timeout=6,
                             headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json", "Cache-Control": "no-cache"})
            r.raise_for_status()
            d = r.json()
        x = _fan_espn_maci(d[0] if isinstance(d, list) else d)
        return x if x["maci"] and x["macu_per"] else None
    except Exception:
        return None


def _fan_espn_apstradat(d, liga_id, sezona):
    """ESPN atbilde → līga kopīgajā formātā (sk. fan_espn_liga)."""
    if isinstance(d, list):
        d = d[0] if d else {}
    sett = d.get("settings") or {}
    vietas = {}
    for k, n in ((sett.get("rosterSettings") or {}).get("lineupSlotCounts") or {}).items():
        try:
            nos = FAN_SLOTI.get(int(k))
        except Exception:
            nos = None
        if nos and int(n or 0) > 0:
            vietas[nos] = int(n)
    pts, gpts = {}, {}
    tips = str((sett.get("scoringSettings") or {}).get("scoringType") or "")
    nezin = 0
    kat, nezin_k = [], 0                                      # (v1.1.133) kategoriju līgas kategorijas
    for it in (sett.get("scoringSettings") or {}).get("scoringItems") or []:
        k_ = FAN_ESPN_KAT.get(int(it.get("statId", -1)))
        if k_ and k_ not in kat:
            kat.append(k_)
        elif not k_:
            nezin_k += 1
    for it in (sett.get("scoringSettings") or {}).get("scoringItems") or []:
        m = FAN_ESPN_STATI.get(int(it.get("statId", -1)))
        if m:
            (pts if m[0] == "pts" else gpts)[m[1]] = float(it.get("points") or 0)
        elif float(it.get("points") or 0):
            nezin += 1                                        # (v1.1.116) līgas punktu noteikums, ko lietotne neskaita (piem. iemetieni)
    sta = d.get("status") or {}
    sp_, tsp = _fan_skaitlis(d.get("scoringPeriodId") or sta.get("latestScoringPeriod")), _fan_skaitlis(sta.get("transactionScoringPeriod"))
    nak, jau_sodien = {}, False
    if sp_ and tsp and tsp > sp_:                             # (v1.1.161) diena ESPN jau slēgta – maiņas stājas spēkā dienā tsp
        nak, jau_sodien = _fan_espn_nak_sastavi(liga_id, sezona, tsp), _fan_espn_ir_sodien(sp_, tsp)
    kom = []
    for t in d.get("teams") or []:
        nos = (t.get("name") or f'{t.get("location", "")} {t.get("nickname", "")}'.strip() or t.get("abbrev") or f'Team {t.get("id")}')
        sast = _fan_espn_sastavs(t)
        if int(t.get("id") or 0) in nak:                                    # (v1.1.161) pēc pirmās spēles veiktās maiņas
            sast = _fan_espn_apvienot(sast, nak[int(t["id"])], jau_sodien)
        ov = ((t.get("record") or {}).get("overall") or {})                  # (v1.1.142) bilance un vieta līgā
        rek = (int(ov.get("wins") or 0), int(ov.get("losses") or 0), int(ov.get("ties") or 0)) if ov else None
        vt = t.get("playoffSeed") or t.get("rankCalculatedFinal") or t.get("currentProjectedRank")
        tc = t.get("transactionCounter") or {}                              # (v1.1.156) izmantotie papildinājumi: sezonā un pa mačiem
        mt = tc.get("matchupAcquisitionTotals")
        kom.append({"id": int(t.get("id") or 0), "nos": nos.strip(), "abbr": t.get("abbrev", ""), "sastavs": sast, "rek": rek,
                    "vieta": int(vt) if vt else None,
                    "adds_sez": _fan_skaitlis(tc.get("acquisitions")), "mainas_sk": _fan_skaitlis(tc.get("trades")),
                    "adds_mac": {str(k): _fan_skaitlis(v) or 0 for k, v in mt.items()} if isinstance(mt, dict) else None})
    if not kom:
        return {"kluda": "empty"}
    if (tips and "POINT" not in tips.upper()) or not any(v for v in list(pts.values()) + list(gpts.values())):
        pts, gpts = {}, {}                                    # (v1.1.116) kategoriju / roto līga – punktu nav; projekcijas ar standarta punktiem
        tips = tips or "CATEGORY"
    rz = _fan_espn_maci(d)                                    # (v1.1.131) mači; (v1.1.165) tā pati funkcija arī rezultātam spēļu laikā
    maci, macu_per = _fan_maci_kat(rz["maci"], kat), rz["macu_per"]
    return {"pievieno_no": (fan_sodien() + datetime.timedelta(days=1)).isoformat() if tsp and sp_ and tsp > sp_ and not jau_sodien else None,
            "poz_lim": _fan_espn_poz_lim(sett.get("rosterSettings")), "platforma": "espn", "ielade": datetime.datetime.now(datetime.timezone.utc).isoformat(), "nos": sett.get("name") or f"League {liga_id}", "komandas": kom, "vietas": vietas, "pts": pts, "gpts": gpts, "tips": tips, "nezin": nezin,
            "maci": maci, "macu_per": macu_per, "sov": rz["sov"], "vgs": rz["vgs"], "sp": rz["sp"], "periodi": _fan_espn_periodi(sett.get("scheduleSettings"), macu_per), "kat": kat, "nezin_k": nezin_k,
            "adds": _fan_espn_adds(sett.get("acquisitionSettings")), "mainas": _fan_espn_mainas(sett.get("tradeSettings")), "gs_min": _fan_espn_gs_min(sett.get("scoringSettings"))}


def _fan_espn_maci(d):
    """ESPN schedule → {"maci": {mača periods: {komandas id: {"pret", "pts", "pret_pts", …}}}, "macu_per", "sov", "vgs", "sp"} (sk. kopīgo formātu faila
    sākumā). Kategorijas – visas, ko ESPN dod; līgas pašas – _fan_maci_kat."""
    maci, sov, vgs = {}, {}, None
    for m_ in d.get("schedule") or []:
        h_, a_ = m_.get("home") or {}, m_.get("away") or {}
        if not h_.get("teamId") or not a_.get("teamId"):
            continue                                          # brīvā nedēļa (bye)
        per = int(m_.get("matchupPeriodId") or 0)
        hp, ap = _fan_espn_puse(h_), _fan_espn_puse(a_)
        dz = hp["dzivs"] and ap["dzivs"]                      # abām pusēm ir arī šovakara rezultāti; citādi abām – bez tiem
        for x_, xp, y_, yp in ((h_, hp, a_, ap), (a_, ap, h_, hp)):
            x1, y1 = (xp["tagad"], yp["tagad"]) if dz else (xp["bez"], yp["bez"])
            maci.setdefault(per, {})[int(x_["teamId"])] = {"pret": int(y_["teamId"]), "pts": x1["pts"], "pret_pts": y1["pts"], "kat": x1["kat"], "pret_kat": y1["kat"],
                                                           "gs": x1["gs"], "jel": x1["jel"], "pret_jel": y1["jel"], "dzivs": dz, "wlt": x1["wlt"], "uzv": x1["uzv"]}
            s_ = _fan_espn_sovakar(x_)
            if s_:
                sov[int(x_["teamId"])] = s_
            if (x_.get("rosterForCurrentScoringPeriod") or {}).get("entries"):
                vgs = {**(vgs or {}), **_fan_espn_vartos(x_)}
    sta = d.get("status") or {}
    return {"maci": maci, "macu_per": int(sta.get("currentMatchupPeriod") or 0), "sov": sov, "vgs": vgs, "sp": _fan_skaitlis(d.get("scoringPeriodId") or sta.get("latestScoringPeriod"))}


def _fan_maci_kat(maci, kat):
    """Mači tikai ar līgas kategorijām – (v1.1.161) ESPN dod arī izejas skaitļus (SV, GA …)."""
    if not kat:
        return maci
    t = lambda v: {k: a for k, a in v.items() if k in kat}               # noqa: E731
    return {p: {i: {**m, "kat": t(m["kat"]), "pret_kat": t(m["pret_kat"]), "uzv": [k for k in m["uzv"] or [] if k in kat] if m["uzv"] is not None else None}
                for i, m in x.items()} for p, x in maci.items()}


def _fan_espn_sodien(en):
    """(v1.1.168) Sastāva ieraksta šīs dienas statistika: {ESPN stat id: vērtība} vai {} (spēle vēl nav sākusies vai viņš nespēlē)."""
    pl = (en.get("playerPoolEntry") or {}).get("player") or {}
    return next((s.get("stats") or {} for s in pl.get("stats") or [] if s.get("statSourceId") == 0 and s.get("statSplitTypeId") == 5), {})


def _fan_espn_vartos(x):
    """(v1.1.168) Vārtsargi, kuru šīsdienas startu ESPN jau ieskaitījis (stat 0): {ESPN id: 1 – vēl spēlē, 2 – uzvara / zaudējums (1, 2, 9) jau ieskaitīts}."""
    out = {}
    for en in (x.get("rosterForCurrentScoringPeriod") or {}).get("entries") or []:
        st_ = _fan_espn_sodien(en)
        pid = _fan_skaitlis(en.get("playerId") or (en.get("playerPoolEntry") or {}).get("id"))
        if pid and _fan_skaitlis(st_.get("0")):
            out[pid] = 2 if any(_fan_skaitlis(st_.get(k)) for k in ("1", "2", "9")) else 1
    return out


def _fan_espn_sovakar(x):
    """(v1.1.165) Kas šodien (ESPN dienā) jau savācis punktus sastāvā: {ESPN spēlētāja id: (uzvārds, punkti, vārti, piespēles, uzvaras)}.
    (v1.1.168) Vārti, piespēles un vārtsarga uzvara – no spēlētāja šīs dienas statistikas: kategoriju līgā ESPN punktu nedod (tur punkti ir 0)."""
    out = {}
    for en in (x.get("rosterForCurrentScoringPeriod") or {}).get("entries") or []:
        pe = en.get("playerPoolEntry") or {}
        pl, p = pe.get("player") or {}, pe.get("appliedStatTotal")
        pid = _fan_skaitlis(en.get("playerId") or pe.get("id") or pl.get("id"))
        st_ = _fan_espn_sodien(en)
        p, g, a, w = float(p) if isinstance(p, (int, float)) else 0.0, *(_fan_skaitlis(st_.get(k)) or 0 for k in ("13", "14", "1"))
        if pid and (p or g or a or w) and FAN_SLOTI.get(en.get("lineupSlotId"), "BE") not in ("BE", "IR"):
            out[pid] = (str(pl.get("lastName") or str(pl.get("fullName") or "").split(" ", 1)[-1]), round(p, 2), g, a, w)
    return out


def _fan_espn_rez(c, pts):
    """Viena mača puse no ESPN cumulativeScore / cumulativeScoreLive: {"pts", "kat", "gs", "jel", "wlt", "uzv" – kategorijas, kurās šobrīd uzvar}."""
    st_ = {}
    for sid, v_ in (((c or {}).get("scoreByStat")) or {}).items():
        try:
            x = float(v_["score"])
            if x == x and abs(x) != float("inf"):
                st_[int(sid)] = x
        except Exception:
            continue
    gs = st_.get(0)
    kat = {}
    for sid, x in st_.items():
        k_ = FAN_ESPN_KAT.get(sid)
        if not k_ or (gs == 0 and k_ in ("gaa", "svp")):       # vēl nav neviena vārtsarga starta – GAA / SV% nav (ESPN dod Infinity / 0)
            continue
        kat[k_] = x / 60 if k_ == "atoi" and x > 100 else x    # (v1.1.159) vidējais spēles laiks – ESPN sekundēs → minūtes
    jel = {}                                                   # (v1.1.160) izejas skaitļi: 3 SA, 4 GA, 6 SV, 8 vārtsargu sekundes, 26 laukuma laiks (s)
    if gs is not None and 4 in st_ and st_.get(8, 0) > 0:
        jel.update({"gs": gs, "ga": st_[4], "sa": st_.get(3, st_[4] + st_.get(6, 0)), "min": st_[8] / 60})
    if st_.get(26) and st_.get(27):
        jel.update({"toi": st_[26] / 60, "gp": st_[26] / st_[27]})
    wlt = None                                                 # (v1.1.161) ESPN paša skaitītās uzvaras–zaudējumi–neizšķirti (ievēro vārtsargu startu minimumu)
    if st_ and all(isinstance((c or {}).get(k_), (int, float)) for k_ in ("wins", "losses", "ties")):
        wlt = (int(c["wins"]), int(c["losses"]), int(c["ties"]))
    uzv = [FAN_ESPN_KAT[int(s_)] for s_, v_ in (((c or {}).get("scoreByStat")) or {}).items() if str(s_).isdigit() and int(s_) in FAN_ESPN_KAT and (v_ or {}).get("result") == "WIN"]
    return {"pts": float(pts or 0), "kat": kat, "gs": gs, "jel": jel, "wlt": wlt, "uzv": uzv if wlt else None}      # (v1.1.165) uzv


def _fan_espn_puse(x):
    """(v1.1.160) Mača puse: "bez" – rezultāts bez šīsdienas spēlēm (ESPN to pārrēķina naktī), "tagad" – kopā ar šovakar notiekošajām / beigušajām."""
    bez = _fan_espn_rez(x.get("cumulativeScore"), x.get("totalPoints"))
    live_k, live_p = x.get("cumulativeScoreLive"), x.get("totalPointsLive")
    ir_k = bool(((x.get("cumulativeScore") or {}).get("scoreByStat")))
    dz = bool((live_k or {}).get("scoreByStat")) if ir_k else live_p is not None
    return {"bez": bez, "tagad": _fan_espn_rez(live_k, live_p if live_p is not None else x.get("totalPoints")) if dz else bez, "dzivs": dz}


def _fan_sezonas_pirmdiena():
    """(v1.1.160) Sezonas pirmās spēles nedēļas pirmdiena – ESPN 1. nedēļas sākums. (v1.1.161) Pirms 1. spēles – no kalendāra."""
    raw = RAW_VISS if "RAW_VISS" in globals() else RAW
    sez, d = da.gaidama_sezona(KAL), []
    for t in (raw, KAL):
        try:
            d.append(pd.to_datetime(t.loc[pd.to_numeric(t["sezona"], errors="coerce") == sez, "datums"], errors="coerce").min())
        except Exception:
            continue
    d = [x for x in d if pd.notna(x)]
    if not d:
        return None
    d0 = min(d).date()
    return d0 - datetime.timedelta(days=d0.weekday())


FAN_MACS_MAX_NED = 4        # garāks "mačs" nav mačs, bet visa sezona (roto, sezonas punkti)


def _fan_espn_periodi(s, macu_per):
    """(v1.1.160) Mača perioda datumi no scheduleSettings.matchupPeriods ({"13": [13], "20": [20, 21]} – NHL nedēļas, P–Sv).
    Pašreizējo periodu piesaista šai nedēļai; divu nedēļu mačam pirmo / otro nedēļu nosaka pēc sezonas nedēļas numura."""
    mp = (s or {}).get("matchupPeriods")
    if not isinstance(mp, dict) or not macu_per:
        return {}
    try:
        ned = {int(k): [int(x) for x in v] for k, v in mp.items() if v}
    except Exception:
        return {}
    if macu_per not in ned or len(ned[macu_per]) > FAN_MACS_MAX_NED:      # roto / sezonas punktu līgā "periods" ir visa sezona → plāno pa nedēļām
        return {}
    sod = fan_sodien()
    pirmd = fan_pirmdiena()
    p0 = _fan_sezonas_pirmdiena()
    c = (pirmd - p0).days // 7 + 1 if p0 else ned[macu_per][0]
    # pirmdienas naktī (ET) ESPN vēl dažas stundas rāda iepriekšējo periodu, lai gan jaunā nedēļa jau sākusies
    vel_vecais = sod == pirmd and datetime.datetime.now(FAN_ET).hour < 6 and c not in ned[macu_per] and c in ned.get(macu_per + 1, [])
    v = ned[macu_per]
    enk, enk_ned = pirmd, c if (c in v or vel_vecais) else (v[-1] if c > v[-1] else v[0])      # šī pirmdiena = nedēļa enk_ned
    if p0 and c < 1:                                                     # (v1.1.161) sezona vēl nav sākusies – 1. nedēļa sākas p0, nevis šodien
        enk, enk_ned = p0, 1
    out = {}
    for k, v in ned.items():
        a_ = enk + datetime.timedelta(weeks=v[0] - enk_ned)
        b_ = enk + datetime.timedelta(weeks=v[-1] - enk_ned, days=6)
        out[k] = (a_.isoformat(), b_.isoformat())
    return out


def _fan_skaitlis(x):
    try:
        return int(x)
    except Exception:
        return None


def _fan_espn_gs_min(s):
    """(v1.1.156) Vārtsargu startu minimums mačā: scoringSettings.statQualificationMinimum {"limitValue": 3, "statId": 0} (0 = GS). Nav → 0."""
    if not isinstance(s, dict):
        return None
    q = s.get("statQualificationMinimum") or {}
    return max(0, _fan_skaitlis(q.get("limitValue")) or 0) if _fan_skaitlis(q.get("statId")) == 0 else 0


def _fan_espn_adds(a):
    """(v1.1.156) Papildinājumu limiti no ESPN acquisitionSettings: {"mac": n | -1, "pa_dienam": bool, "sez": n | -1} vai None, ja ESPN tos nedod.
    -1 – bez limita. (v1.1.161) matchupLimitPerScoringPeriod = true → limits visam mačam ir n × spēļu dienas mačā (ESPN rāda "Used/Max: 4 / 4"), nevis n dienā."""
    if not isinstance(a, dict) or (a.get("matchupAcquisitionLimit") is None and a.get("acquisitionLimit") is None):
        return None
    m, s = _fan_skaitlis(a.get("matchupAcquisitionLimit")), _fan_skaitlis(a.get("acquisitionLimit"))
    lab = lambda x: x if x is not None and x > 0 else -1               # noqa: E731
    return {"mac": lab(m), "pa_dienam": bool(a.get("matchupLimitPerScoringPeriod")), "sez": lab(s)}


def _fan_espn_mainas(t):
    """(v1.1.176) ESPN tradeSettings {"deadlineDate": 1772125200000 (ms), "revisionHours": 48, "vetoVotesRequired": 1, "max": -1} → kopīgais formāts."""
    if not isinstance(t, dict):
        return None
    dl, h, v, m = (_fan_skaitlis(t.get(k)) for k in ("deadlineDate", "revisionHours", "vetoVotesRequired", "max"))
    beigas = None
    if dl and dl > 0:
        try:
            beigas = datetime.datetime.fromtimestamp(dl / 1000, datetime.timezone.utc).isoformat()
        except Exception:
            beigas = None
    return {"beigas": beigas, "izsk_h": h if h is not None and h >= 0 else None, "veto": max(0, v or 0), "max": m if m is not None and m > 0 else -1}


def _fan_espn_poz_lim(r):
    """(v1.1.161) Cik vienas pozīcijas spēlētāju drīkst būt komandā (rosterSettings.positionLimits, piem. {"5": 4} – ne vairāk kā 4 vārtsargi)."""
    out = {}
    for k, n in ((r or {}).get("positionLimits") or {}).items():
        poz, n_ = FAN_ESPN_POZ.get(_fan_skaitlis(k)), _fan_skaitlis(n)
        if poz and n_ is not None and n_ > 0:
            out[poz] = n_
    return out


def _fan_espn_sastavs(t):
    """Komandas sastāvs no ESPN mRoster ierakstiem."""
    sast = []
    for en in ((t.get("roster") or {}).get("entries") or []):
        pl = ((en.get("playerPoolEntry") or {}).get("player") or {})
        elig = {FAN_SLOTI[s] for s in (pl.get("eligibleSlots") or []) if s in FAN_SLOTI and FAN_SLOTI[s] not in ("BE", "IR")}
        eid = int(en.get("playerId") or pl.get("id") or 0)
        sast.append({"ext_id": eid, "espn_id": eid, "vards": pl.get("fullName", ""),
                     "slots": FAN_SLOTI.get(en.get("lineupSlotId"), "BE"), "elig": sorted(elig),
                     "poz": FAN_ESPN_POZ.get(pl.get("defaultPositionId"), ""), "inj": pl.get("injuryStatus") or "",
                     "drop_ok": pl.get("droppable", True) is not False})          # (v1.1.150) ESPN "Can't drop"
    return sast


def _fan_espn_nak_sastavi(liga_id, sezona, tsp):
    """(v1.1.161) Sastāvi, kas stājas spēkā ESPN dienā tsp: {komandas id: sastāvs}. Kad dienas pirmā spēle sākusies, ESPN sastāvu slēdz – pievienotie
    un izmestie parādās tikai šeit (parastajā atbildē – līdz ESPN dienas maiņai ap 3–4 no rīta ET vēl vecais sastāvs). Kļūda → {} (paliek vecais)."""
    import requests
    try:
        parauga = os.environ.get("NHL_ESPN_PARAUGS")
        if parauga:
            f_ = os.path.join(parauga, f"{int(liga_id)}_sp{int(tsp)}.json")
            if not os.path.isdir(parauga) or not os.path.exists(f_):
                return {}
            with open(f_, encoding="utf-8") as f:
                d = json.load(f)
        else:
            url = f"https://lm-api-reads.fantasy.espn.com/apis/v3/games/fhl/seasons/{int(sezona)}/segments/0/leagues/{int(liga_id)}"
            r = requests.get(url, params=[("view", "mRoster"), ("scoringPeriodId", int(tsp))], timeout=12,
                             headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json", "Cache-Control": "no-cache"})
            r.raise_for_status()
            d = r.json()
        if isinstance(d, list):
            d = d[0] if d else {}
        out = {int(t.get("id") or 0): _fan_espn_sastavs(t) for t in d.get("teams") or []}
        return {k: v for k, v in out.items() if v}
    except Exception:
        return {}


def fan_espn_dienas_nr(d):
    """(v1.1.172) ESPN dienas numurs (scoringPeriodId): dienas kopš sezonas pirmās spēles + 1 (2026. g. 29. sept. = 1, 22. dec. = 85) vai None."""
    raw = RAW_VISS if "RAW_VISS" in globals() else RAW
    try:
        n = (d - pd.to_datetime(raw["datums"], errors="coerce").min().date()).days + 1
        return n if n > 0 else None
    except Exception:
        return None


def fan_espn_dienas_sastavi(lid, d):
    """(v1.1.172) Funkcija bez parametriem, kas nolasa visu komandu sastāvus iepriekšējā dienā d – kurš bija sastāvā un kurš uz soliņa: {komandas id: sastāvs}
    vai {} (kļūda). Atsevišķi no izsaukšanas, lai vairākas līgas var nolasīt vienlaikus (nakts.py)."""
    nr, sez = fan_espn_dienas_nr(d), fan_espn_sezona()
    return lambda: _fan_espn_nak_sastavi(lid, sez, nr) if nr else {}


def _fan_espn_ir_sodien(sp, tsp):
    """(v1.1.161) Vai ESPN diena tsp ir šodiena (ET)? Pēc pusnakts ET ESPN vēl dažas stundas rāda vakardienu (sp), un spēkā jau ir šodienas sastāvs.
    ESPN dienas numurs = dienas kopš sezonas pirmās spēles + 1 (2026. g. 29. sept. = 1, 21. dec. = 84)."""
    raw = RAW_VISS if "RAW_VISS" in globals() else RAW
    try:
        n = (fan_sodien() - pd.to_datetime(raw["datums"], errors="coerce").min().date()).days + 1
        if n in (sp, sp + 1):
            return n >= tsp
    except Exception:
        pass
    return datetime.datetime.now(FAN_ET).hour < 6


def _fan_espn_apvienot(sast, nak, jau_sodien):
    """(v1.1.161) Šovakara sastāvs + maiņas, kas stājas spēkā nākamajā ESPN dienā. Pievienotajam – "no_rit" (spēlē no rītdienas), izmestajam –
    "aiziet" (šovakar vēl skaitās). Ja nākamā ESPN diena ir jau šodiena – spēkā ir tikai jaunais sastāvs.
    (v1.1.184) Arī pārcelšana uz IR stājas spēkā tikai nākamajā dienā: "ir_rit" – no rītdienas IR vietā; "no_ir" – no rītdienas atkal sastāvā;
    "slots_rit" – vieta rītdienas sastāvā, ja tā ir cita nekā šovakar.
    Pievienotajam vieta ir tā, ko ESPN viņam jau ielikusi rītdienai (piem., izmestā aizsarga D vieta), nevis vienmēr soliņš."""
    if jau_sodien:
        return nak
    rit, veci, out = {p["ext_id"]: p for p in nak}, {p["ext_id"] for p in sast}, []
    for p in sast:
        q = rit.get(p["ext_id"])
        if q is None:
            out.append({**p, "aiziet": True})
        elif q["slots"] == "IR" and p["slots"] != "IR":
            out.append({**p, "ir_rit": True, "slots_rit": "IR"})
        elif p["slots"] == "IR" and q["slots"] != "IR":
            out.append({**p, "slots": q["slots"], "no_rit": True, "no_ir": True})
        else:                                                 # rītdienas sastāvā jau pārlikts citā vietā (piem., aizpildīta uz IR pārceltā vieta)
            out.append(p if q["slots"] == p["slots"] else {**p, "slots_rit": q["slots"]})
    return out + [{**p, "no_rit": True} for p in nak if p["ext_id"] not in veci]


def _fan_laiks_utc(x):
    """ESPN laiks (epoch ms vai ISO teksts) → UTC Timestamp vai None."""
    try:
        t = pd.Timestamp(int(x), unit="ms", tz="UTC") if str(x).isdigit() else pd.Timestamp(str(x))
        return t.tz_localize("UTC") if t.tzinfo is None else t.tz_convert("UTC")
    except Exception:
        return None


@st.cache_data(show_spinner=False, ttl=600, max_entries=100)
def fan_espn_waivers(liga_id, sezona):
    """(v1.1.156) Spēlētāji uz waivers šajā līgā: {ESPN id: datums (ET, ISO), no kura viņš būtu komandā, vai ""}. Kļūda → {} (birku vienkārši nerāda)."""
    import requests
    try:
        parauga = os.environ.get("NHL_ESPN_PARAUGS")
        if parauga:
            f_ = os.path.join(parauga, f"{int(liga_id)}_waivers.json")
            if not os.path.isdir(parauga) or not os.path.exists(f_):
                return {}
            with open(f_, encoding="utf-8") as f:
                d = json.load(f)
        else:
            url = f"https://lm-api-reads.fantasy.espn.com/apis/v3/games/fhl/seasons/{int(sezona)}/segments/0/leagues/{int(liga_id)}"
            flt = {"players": {"filterStatus": {"value": ["WAIVERS"]}, "limit": 400,
                               "sortPercOwned": {"sortPriority": 1, "sortAsc": False}}}
            r = requests.get(url, params=[("view", "kona_player_info")], timeout=12,
                             headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json", "X-Fantasy-Filter": json.dumps(flt)})
            r.raise_for_status()
            d = r.json()
        if isinstance(d, list):
            d = d[0] if d else {}
        out = {}
        for p in d.get("players") or []:
            if str(p.get("status") or "").upper() != "WAIVERS":
                continue
            t = _fan_laiks_utc(p.get("waiverProcessDate")) if p.get("waiverProcessDate") else None
            out[int(p.get("id") or 0)] = t.tz_convert("America/New_York").date().isoformat() if t is not None else ""
        return out
    except Exception:
        return {}


def fan_espn_uz_nhl():
    es = _fan_espn(VERSIJA)
    if es.empty:
        return {}
    return {int(e): int(n) for e, n in zip(es["espn_id"], es["playerId"]) if pd.notna(e) and pd.notna(n)}




def fan_espn_ielasit(lid):
    """(v1.1.161) Līga šīs sezonas ESPN datos; starp sezonām, kamēr līga jaunajai sezonai vēl nav atjaunota ESPN ("renew"), – pagājušās sezonas līga."""
    sez = fan_espn_sezona()
    d = fan_espn_liga(str(lid), sez)
    if d.get("kluda") in ("notfound", "empty") and fan_starpsezona():
        v = fan_espn_liga(str(lid), sez - 1)
        return d if v.get("kluda") else v
    return d


# ---------------------------------------------------------------- pieslēdzēju reģistrs
FAN_PIESLEGEJI = {
    "espn": {"nos": "ESPN", "ielasit": fan_espn_ielasit, "uz_nhl": fan_espn_uz_nhl,
             "waivers": lambda lid: fan_espn_waivers(str(lid), fan_espn_sezona()),
             "rezultats": fan_espn_rezultats,                 # (v1.1.165) tikai mača rezultāts spēļu laikā (tiesraide.py)
             "dienas_sastavi": fan_espn_dienas_sastavi, "dienas_nr": fan_espn_dienas_nr,      # (v1.1.172) kurš spēlēja iepriekšējā dienā (nakts.py)
             "notirit": lambda: (fan_espn_liga.clear(), fan_espn_waivers.clear())},
}


def fan_ir_platforma(avots):
    """Vai iestatījumu avots ir automātiski ielādējama līga (nevis sastāvs ar roku)."""
    return avots in FAN_PIESLEGEJI


def fan_platformas_nos(avots):
    return (FAN_PIESLEGEJI.get(avots) or {}).get("nos", str(avots or ""))


FAN_PASTAVIGAS_KL = ("private", "notfound", "empty")        # kļūdas, kuras gaidīšana neizlabos (citas – platforma uz brīdi neatbild)


@st.cache_resource(show_spinner=False)
def _fan_ligu_atmina():
    """(v1.1.160) Pēdējā izdevusies katras līgas kopija (visām sesijām) – ja platforma uz brīdi neatbild, lapa turpina strādāt ar to."""
    return {}


def fan_liga_ielasit(avots, liga_id):
    """Līga kopīgajā formātā (no kešatmiņas; vienā izpildē – vienreiz) vai {"kluda": …}. Ja platforma uz brīdi neatbild – pēdējā izdevusies
    kopija ar "vecs": True (v1.1.160)."""
    p = FAN_PIESLEGEJI.get(avots)
    if not p or not liga_id:
        return {"kluda": "notfound"}

    def _ielasit():
        d, atm, k = p["ielasit"](liga_id), _fan_ligu_atmina(), (avots, str(liga_id))
        if d.get("kluda"):
            if d["kluda"] in FAN_PASTAVIGAS_KL or k not in atm:
                return d
            return fan_live_uzlikt({**atm[k], "vecs": True}, k)
        d.setdefault("platforma", avots)
        for t in d.get("komandas") or []:
            for sp in t.get("sastavs") or []:
                sp.setdefault("ext_id", sp.get("espn_id"))
        if len(atm) > 300:
            atm.clear()
        atm[k] = d
        return fan_live_uzlikt(d, k)                           # (v1.1.165) spēļu laikā atsevišķi pārlasītais rezultāts, ja tas ir jaunāks
    return _fan_vienreiz(("liga", avots, str(liga_id)), _ielasit)


def fan_liga_notirit(avots):
    _FAN_ATM.clear()
    for k in [k for k in list(_fan_live_atmina()) if k[0] == avots]:    # (v1.1.165) Refresh – arī rezultāts no jaunās ielādes
        _fan_live_atmina().pop(k, None)
    p = FAN_PIESLEGEJI.get(avots)
    if p and p.get("notirit"):
        p["notirit"]()


def fan_uz_nhl(avots):
    """Platformas spēlētāja id → NHL id."""
    p = FAN_PIESLEGEJI.get(avots or "espn")
    return _fan_vienreiz(("uz_nhl", avots or "espn", VERSIJA), p["uz_nhl"]) if p else {}
