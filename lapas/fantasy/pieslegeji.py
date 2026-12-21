# NHL stats – lapas/fantasy/pieslegeji.py: līgu pieslēdzēji (kopš v1.1.134) – katra platforma (ESPN, vēlāk Fantrax, Yahoo)
# atgriež VIENU kopīgu līgas formātu, ko lieto visas Fantasy lapas. Jaunu platformu pievieno ar vienu ierakstu FAN_PIESLEGEJI.
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi. Visi nosaukumi – fan_ / FAN_.
#
# KOPĪGAIS LĪGAS FORMĀTS (fan_liga_ielasit atgriež šo vai {"kluda": "private" | "notfound" | "empty" | "error: …"}):
#   platforma  – "espn" | "fantrax" | "yahoo"
#   nos        – līgas nosaukums
#   komandas   – [{"id", "nos", "abbr", "sastavs": [{"ext_id" (platformas spēlētāja id), "vards", "slots" (C/LW/RW/F/D/G/UTIL/BE/IR),
#                 "elig" (derīgās vietas), "poz", "inj"}]}]
#   vietas     – {"C": 2, "LW": 2, …} vietu skaits sastāvā
#   pts, gpts  – punkti par statistiku (laukuma spēlētāji / vārtsargi); kategoriju līgā – tukši
#   tips       – platformas punktu veids (piem. "H2H_POINTS"; bez "POINT" = kategoriju līga), kat – kategorijas (FAN_KAT atslēgas)
#   nezin, nezin_k – punktu noteikumi / kategorijas, ko lietotne neskaita
#   maci       – {mača periods: {komandas id: {"pret", "pts", "pret_pts", "kat", "pret_kat"}}}, macu_per – pašreizējais periods
# Spēlētāja id → NHL id: fan_uz_nhl(platforma) (ESPN – fantasy_espn.csv).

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
    try:
        return int(str(SEZONA)[4:8])                          # 20262027 → 2027 (ESPN sezonu sauc pēc beigu gada)
    except Exception:
        d = datetime.date.today()
        return d.year + (1 if d.month >= 8 else 0)


FAN_ESPN_TTL = 120          # (v1.1.142) sekundes: ESPN sastāvs kešatmiņā max 2 min (agrāk 10 min); poga "Refresh" – uzreiz


@st.cache_data(show_spinner=False, ttl=FAN_ESPN_TTL)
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
    kom = []
    for t in d.get("teams") or []:
        nos = (t.get("name") or f'{t.get("location", "")} {t.get("nickname", "")}'.strip() or t.get("abbrev") or f'Team {t.get("id")}')
        sast = []
        for en in ((t.get("roster") or {}).get("entries") or []):
            pl = ((en.get("playerPoolEntry") or {}).get("player") or {})
            elig = {FAN_SLOTI[s] for s in (pl.get("eligibleSlots") or []) if s in FAN_SLOTI and FAN_SLOTI[s] not in ("BE", "IR")}
            eid = int(en.get("playerId") or pl.get("id") or 0)
            sast.append({"ext_id": eid, "espn_id": eid, "vards": pl.get("fullName", ""),
                         "slots": FAN_SLOTI.get(en.get("lineupSlotId"), "BE"), "elig": sorted(elig),
                         "poz": FAN_ESPN_POZ.get(pl.get("defaultPositionId"), ""), "inj": pl.get("injuryStatus") or "",
                         "drop_ok": pl.get("droppable", True) is not False})          # (v1.1.150) ESPN "Can't drop"
        ov = ((t.get("record") or {}).get("overall") or {})                  # (v1.1.142) bilance un vieta līgā
        rek = (int(ov.get("wins") or 0), int(ov.get("losses") or 0), int(ov.get("ties") or 0)) if ov else None
        vt = t.get("playoffSeed") or t.get("rankCalculatedFinal") or t.get("currentProjectedRank")
        tc = t.get("transactionCounter") or {}                              # (v1.1.156) izmantotie papildinājumi: sezonā un pa mačiem
        mt = tc.get("matchupAcquisitionTotals")
        kom.append({"id": int(t.get("id") or 0), "nos": nos.strip(), "abbr": t.get("abbrev", ""), "sastavs": sast, "rek": rek,
                    "vieta": int(vt) if vt else None,
                    "adds_sez": _fan_skaitlis(tc.get("acquisitions")),
                    "adds_mac": {str(k): _fan_skaitlis(v) or 0 for k, v in mt.items()} if isinstance(mt, dict) else None})
    if not kom:
        return {"kluda": "empty"}
    if (tips and "POINT" not in tips.upper()) or not any(v for v in list(pts.values()) + list(gpts.values())):
        pts, gpts = {}, {}                                    # (v1.1.116) kategoriju / roto līga – punktu nav; projekcijas ar standarta punktiem
        tips = tips or "CATEGORY"
    maci = {}                                                 # (v1.1.131) mačs: periods → komanda → {pret, pts, pret_pts}
    for m_ in d.get("schedule") or []:
        h_, a_ = m_.get("home") or {}, m_.get("away") or {}
        if not h_.get("teamId") or not a_.get("teamId"):
            continue                                          # brīvā nedēļa (bye)
        per = int(m_.get("matchupPeriodId") or 0)
        def _gs(x_):                                          # (v1.1.156) vārtsargu starti mačā (statId 0), ja ESPN tos dod
            v_ = (((x_.get("cumulativeScore") or {}).get("scoreByStat")) or {}).get("0")
            return float(v_["score"]) if isinstance(v_, dict) and v_.get("score") is not None else None
        def _kst(x_):                                         # (v1.1.133) kategoriju vērtības mačā
            o_ = {}
            gs0 = _gs(x_) == 0                                # vēl nav neviena vārtsarga starta – GAA / SV% nav (ESPN dod Infinity / 0)
            for sid, v_ in (((x_.get("cumulativeScore") or {}).get("scoreByStat")) or {}).items():
                k_ = FAN_ESPN_KAT.get(int(sid)) if str(sid).lstrip("-").isdigit() else None
                if k_ and isinstance(v_, dict) and v_.get("score") is not None and not (gs0 and k_ in ("gaa", "svp")):
                    x_v = float(v_["score"])
                    if k_ == "atoi" and x_v > 100:             # (v1.1.159) vidējais spēles laiks – ESPN sekundēs → minūtes
                        x_v /= 60
                    if x_v == x_v and abs(x_v) != float("inf"):
                        o_[k_] = x_v
            return o_
        for x_, y_ in ((h_, a_), (a_, h_)):
            maci.setdefault(per, {})[int(x_["teamId"])] = {"gs": _gs(x_), "pret": int(y_["teamId"]), "pts": float(x_.get("totalPoints") or 0),
                                                           "pret_pts": float(y_.get("totalPoints") or 0), "kat": _kst(x_), "pret_kat": _kst(y_)}
    macu_per = int((d.get("status") or {}).get("currentMatchupPeriod") or 0)
    return {"platforma": "espn", "ielade": datetime.datetime.now(datetime.timezone.utc).isoformat(), "nos": sett.get("name") or f"League {liga_id}", "komandas": kom, "vietas": vietas, "pts": pts, "gpts": gpts, "tips": tips, "nezin": nezin,
            "maci": maci, "macu_per": macu_per, "kat": kat, "nezin_k": nezin_k, "adds": _fan_espn_adds(sett.get("acquisitionSettings")), "gs_min": _fan_espn_gs_min(sett.get("scoringSettings"))}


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
    """(v1.1.156) Papildinājumu limiti no ESPN acquisitionSettings: {"mac": n | -1, "dien": n, "sez": n | -1} vai None, ja ESPN tos nedod.
    -1 – bez limita. matchupLimitPerScoringPeriod = true → matchupAcquisitionLimit ir limits dienā."""
    if not isinstance(a, dict) or (a.get("matchupAcquisitionLimit") is None and a.get("acquisitionLimit") is None):
        return None
    m, s = _fan_skaitlis(a.get("matchupAcquisitionLimit")), _fan_skaitlis(a.get("acquisitionLimit"))
    dien = bool(a.get("matchupLimitPerScoringPeriod"))
    lab = lambda x: x if x is not None and x > 0 else -1               # noqa: E731
    return {"mac": -1 if dien else lab(m), "dien": lab(m) if dien else -1, "sez": lab(s)}


def _fan_laiks_utc(x):
    """ESPN laiks (epoch ms vai ISO teksts) → UTC Timestamp vai None."""
    try:
        t = pd.Timestamp(int(x), unit="ms", tz="UTC") if str(x).isdigit() else pd.Timestamp(str(x))
        return t.tz_localize("UTC") if t.tzinfo is None else t.tz_convert("UTC")
    except Exception:
        return None


@st.cache_data(show_spinner=False, ttl=600)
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




# ---------------------------------------------------------------- pieslēdzēju reģistrs
FAN_PIESLEGEJI = {
    "espn": {"nos": "ESPN", "ielasit": lambda lid: fan_espn_liga(str(lid), fan_espn_sezona()), "uz_nhl": fan_espn_uz_nhl,
             "waivers": lambda lid: fan_espn_waivers(str(lid), fan_espn_sezona()),
             "notirit": lambda: (fan_espn_liga.clear(), fan_espn_waivers.clear())},
}


def fan_ir_platforma(avots):
    """Vai iestatījumu avots ir automātiski ielādējama līga (nevis sastāvs ar roku)."""
    return avots in FAN_PIESLEGEJI


def fan_platformas_nos(avots):
    return (FAN_PIESLEGEJI.get(avots) or {}).get("nos", str(avots or ""))


def fan_liga_ielasit(avots, liga_id):
    """Līga kopīgajā formātā (no kešatmiņas) vai {"kluda": …}."""
    p = FAN_PIESLEGEJI.get(avots)
    if not p or not liga_id:
        return {"kluda": "notfound"}
    d = p["ielasit"](liga_id)
    if not d.get("kluda"):
        d.setdefault("platforma", avots)
        for t in d.get("komandas") or []:
            for sp in t.get("sastavs") or []:
                sp.setdefault("ext_id", sp.get("espn_id"))
    return d


def fan_liga_notirit(avots):
    p = FAN_PIESLEGEJI.get(avots)
    if p and p.get("notirit"):
        p["notirit"]()


def fan_uz_nhl(avots):
    """Platformas spēlētāja id → NHL id."""
    p = FAN_PIESLEGEJI.get(avots or "espn")
    return p["uz_nhl"]() if p else {}
