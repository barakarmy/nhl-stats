# NHL stats – lapas/fantasy/fantasy_kopigie.py: Fantasy sadaļas kopīgais (kopš v1.1.78) – dati, punktu sistēma, nedēļa,
# pretinieku grūtība, tabulas, spēlētāja kartīte (dialogs) un CSS. Izmanto tikai kodols/ un šīs mapes failus.
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi. Visi nosaukumi sākas ar fan_ / FAN_.
#
# DATI (atjaunojas paši, nekas nav jāspiež):
#   sezonas/fantasy_advanced.csv – spēlētāju statistika: sezona (s_), 30 dienas (l30_), 14 dienas (l14_), ESPN rostered % un statuss
#                                  (katru rītu, NHL Daily Update → fantasy_adv.py)
#   sezonas/fantasy_espn.csv     – ESPN rostered % un traumas (arī vārtsargiem)
#   sezonas/nhl_kalendars.csv    – nākamās spēles; jau aizvadītās šīs nedēļas spēles – no speles.csv
#   sezonas/vartsargi.csv, vartsargi_sakuma.csv – vārtsargu starti un apstiprinātie sākuma vārtsargi (ik 30 min vakarā)
# Fantasy nedēļa: pirmdiena–svētdiena pēc NHL (ET) datuma, kā ESPN / Yahoo.

from zoneinfo import ZoneInfo as _FanZI

FAN_ET = _FanZI("America/New_York")
_FAN_ATM = {}                 # (v1.1.160) šīs izpildes atmiņa: fails katrā izpildē tiek izpildīts no jauna, tāpēc sākumā vienmēr tukša


def _fan_vienreiz(atsl, fn):
    """(v1.1.160) Dārgs aprēķins – vienreiz izpildē (atslēgā jābūt visam, no kā rezultāts atkarīgs). Rezultātu nedrīkst mainīt uz vietas."""
    if atsl not in _FAN_ATM:
        _FAN_ATM[atsl] = fn()
    return _FAN_ATM[atsl]


FAN_PUNKTI_NOKL = {"g": 2.0, "a": 1.0, "ppp": 0.5, "shp": 0.5, "sog": 0.1, "hit": 0.1, "blk": 0.5, "pm": 0.0, "pim": 0.0,
                   "gwg": 0.0, "fow": 0.0}   # ESPN noklusējums (v1.1.134: + GWG, FOW)
FAN_PUNKTU_NOS = {"g": "Goals", "a": "Assists", "ppp": "Power-play points", "shp": "Shorthanded points", "sog": "Shots on goal",
                  "hit": "Hits", "blk": "Blocked shots", "pm": "Plus / minus", "pim": "Penalty minutes",
                  "gwg": "Game-winning goals", "fow": "Faceoffs won"}
FAN_PERIODI = {"Season": "s", "30 days": "l30", "14 days": "l14"}
FAN_POZ = {"C": "C", "L": "LW", "R": "RW", "D": "D", "G": "G"}
FAN_VIEGLA_NAKTS = 7          # dienā ≤ 7 spēles (≤ 14 komandas) = "light night": lielākajai daļai līgas dalībnieku ir brīvas vietas sastāvā
FAN_STATUSS = {"INJURY_RESERVE": ("IR", "s"), "OUT": ("OUT", "s"), "DAY_TO_DAY": ("DTD", "o"), "SUSPENSION": ("SUSP", "s")}
FAN_STATUSA_PASK = {"IR": "Injured reserve – out long term; can sit in an IR spot of your fantasy roster.",
                    "OUT": "Out – injured and not expected to play the next game(s).",
                    "DTD": "Day-to-day – minor injury; may play or miss the next game. Check before lineups lock.",
                    "SUSP": "Suspended by the NHL – will miss games."}
# kolonnu paskaidrojumi (kopš v1.1.82) – uzvedot peli uz virsraksta (datorā) vai pieskaroties (telefonā – apakšā, kā statistikā)
FAN_KOL_PASK = {
    "Rost %": "Share of ESPN fantasy leagues where the player is on a roster.",
    "7d": "Change in ESPN rostered % over the last 7 days (percentage points) – rising = others are picking him up.",
    "FP/G": "Fantasy points per game with your scoring (Scoring button).",
    "GP": "Games played in the selected period.", "G": "Goals.", "A": "Assists.", "PPP": "Power-play points.", "SOG": "Shots on goal.",
    "HIT": "Hits.", "BLK": "Blocked shots.", "TOI": "Average ice time per game, minutes.",
    "ΔTOI": "Ice time per game in his last 5 games minus his season average (minutes). Green +1.5 or more – a bigger role (often after a "
            "teammate's injury or a line change), usually before the points show up.",
    "ixG/60": "Individual expected goals per 60 minutes – how dangerous his own shots are.",
    "This week": "Games left this week. Green dot – light night (≤ 7 NHL games), when most fantasy teams have empty lineup spots.",
    "Proj": "Projected fantasy points: projected FP/G × games.",
    "Games": "Games left this week (next week: all games).",
    "Light": "Games on light nights (≤ 7 NHL games) – most fantasy teams have empty lineup spots.",
    "Opponents": "Green – opponent allows many goals (easy matchup), red – allows few (tough). Green underline – light night. "
                 "B2B (on a phone – a yellow dot) – played the day before. Gold outline – our model expects 3.4+ goals for his team. Tap a game for details.",
    "FP/G 30d": "Fantasy points per game over the last 30 days.", "FP/G 14d": "Fantasy points per game over the last 14 days.",
    "Proj pts": "Projected fantasy points: projected FP/G × games.",
    "Proj starts": "Expected starts: confirmed starter (Daily Faceoff) = 1, another confirmed goalie = 0, otherwise our estimate from recent starts, rest, back-to-backs and injuries.",
    "Team games": "Team games in the selected week.", "Start share": "Share of the team's last 10 games he started.",
    "GS": "Games started.", "W": "Wins.", "SV %": "Save percentage.", "GAA": "Goals against average.", "SO": "Shutouts.",
    "G − xG": "Goals minus expected goals. Below zero – unlucky, goals should come (buy low); above zero – lucky, likely to cool off (sell high).",
    "Goals": "Goals in the selected period.", "xG": "Expected goals from his own shots.", "Shots": "Shots on goal.",
    "Sh %": "Shooting percentage – goals ÷ shots on goal.",
    "PDO": "5v5 on-ice shooting % + save %. About 100 is average; far above – lucky, far below – unlucky.",
    "Left": "Games left this week.", "Slots": "Lineup spots the player can fill.", "Starts": "Games where he fits an empty lineup spot.",
    "Bench": "Games he plays but sits on your bench – no empty spot.",
    "FP/G season": "Fantasy points per game this season.", "30 d": "Fantasy points per game, last 30 days.", "14 d": "Fantasy points per game, last 14 days.",
    "Luck adj.": "Correction for shooting luck: half of his goals above (or below) expected × your points per goal.",
    "ROS FP/G": "Rest-of-season FP/G – season average with a little recent form, corrected for small samples and shooting luck.",
    "Games left": "Team regular-season games left (goalies: expected starts).", "ROS pts": "Rest-of-season points = ROS FP/G × games left.",
}


def fan_th(virsraksts, klase=""):
    """Tabulas virsraksts ar paskaidrojumu (ja tāds ir FAN_KOL_PASK). (v1.1.166) (html,) – jau gatavs saturs (Schedule dienu galva)."""
    if isinstance(virsraksts, tuple):
        return f'<th class="{klase}">{virsraksts[0]}</th>'
    e = _html.escape
    pask = FAN_KOL_PASK.get(virsraksts)
    if fan_kategorijas():                                      # (v1.1.133) kategoriju līga
        pask = FAN_KOL_PASK_KAT.get(virsraksts, fan_t(pask) if pask else pask)
        virsraksts = fan_t(virsraksts)
    sat = f'<span class="fn-pk" tabindex="0" title="{e(pask)}">{e(virsraksts)}</span>' if pask else e(virsraksts)      # (v1.1.176) kopīgais burbulis – to neaizsedz pielipusī galva
    return f'<th class="{klase}">{sat}</th>'
FAN_KOL_PASK_KAT = {"FP/G": "Category value per game: each of your league's categories compared with an average rostered player "
                                "(1.0 = average, up to 3), added up.",
                    "FP/G 30d": "Category value per game over the last 30 days.", "FP/G 14d": "Category value per game over the last 14 days.",
                    "Proj": "Projected category value: projected Value/G × games.", "Proj pts": "Projected category value: projected Value/G × games."}
DN_EN = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


# ---------------------------------------------------------------- lietotāja iestatījumi (kopš v1.1.79 – saglabājas pārlūkā)
# st.session_state["fan_iest"] = {"pts": {...}, "gpts": {...}, "avots": "espn" | "manual" | None, "liga": {"id": "...", "komanda": 3},
#                                 "manual": [NHL id, ...], "vietas": {"C": 2, ...}, "fp_per": "mix" | "s" | "l30" | "l14"}
# Glabājas pārlūka localStorage ("nhl_fantasy") – nolasa vienreiz sesijā (fan_kratuve_sinh), raksta pēc katras izmaiņas (fan_saglabat).
# Vēlāk (lietotāju konti) – tas pats vārdnīcas formāts lietotāja ierakstā datubāzē.
FAN_GPUNKTI_NOKL = {"w": 4.0, "ga": -2.0, "sv": 0.2, "so": 3.0, "otl": 1.0, "gs": 0.0}              # ESPN noklusējums vārtsargiem
FAN_GPUNKTU_NOS = {"w": "Wins", "ga": "Goals against", "sv": "Saves", "so": "Shutouts", "otl": "OT losses", "gs": "Games started"}
FAN_VIETAS_NOKL = {"C": 2, "LW": 2, "RW": 2, "F": 0, "D": 4, "UTIL": 1, "G": 2, "BE": 5}             # ESPN standarta līga
_FAN_KR_HTML = """<!doctype html><html><head><meta charset="utf-8"></head><body style="margin:0"><script>
(function () {
  var NOS = 'nhl_fantasy', atbildets = false;
  function send(t, d) { window.parent.postMessage(Object.assign({ isStreamlitMessage: true, type: t }, d), '*'); }
  window.addEventListener('message', function (ev) {
    if (!ev.data || ev.data.type !== 'streamlit:render') return;
    var a = ev.data.args || {};
    try { if (a.rakstit) localStorage.setItem(NOS, a.rakstit); } catch (e) {}
    if (a.lasit && !atbildets) {
      atbildets = true;
      var v = '';
      try { v = localStorage.getItem(NOS) || ''; } catch (e) {}
      send('streamlit:setComponentValue', { value: v, dataType: 'json' });
    }
    send('streamlit:setFrameHeight', { height: 0 });
  });
  send('streamlit:componentReady', { apiVersion: 1 });
})();
</script></body></html>"""


@st.cache_resource(show_spinner=False)
def _fan_kr_komponents():
    """Pārlūka atmiņas komponents Fantasy iestatījumiem (tāpat kā pieteikšanās atcerēšanās komponents)."""
    import streamlit.components.v1 as components
    h = hashlib.md5(_FAN_KR_HTML.encode("utf-8")).hexdigest()[:10]
    mape = os.path.join(tempfile.gettempdir(), f"nhl_fan_kr_{h}")
    os.makedirs(mape, exist_ok=True)
    fails = os.path.join(mape, "index.html")
    if not os.path.exists(fails):
        with open(fails, "w", encoding="utf-8") as f:
            f.write(_FAN_KR_HTML)
    return _deklaret_komponentu(f"nhl_fan_kr_{h}", path=mape)


import threading as _fan_threading
_FAN_CTX = _fan_threading.local()          # (v1.1.159) īslaicīgā līga (fan_ar_ligu) – tikai šīs izpildes pavedienā, nekad sesijas stāvoklī


def fan_ctx_akt():
    """Vai šobrīd rēķina ar īslaicīgu līgu (Overview – visas līgas pēc kārtas)."""
    return getattr(_FAN_CTX, "ie", None) is not None


def fan_iest():
    ie_ = getattr(_FAN_CTX, "ie", None)
    if ie_ is not None:
        return ie_
    if st.session_state.get("_fan_demo"):                    # (v1.1.117) Pro priekšskatījums free plānā – demo sastāvs, nekas netiek saglabāts
        return st.session_state["_fan_demo"]
    return st.session_state.setdefault("fan_iest", {})


# ---------------------------------------------------------------- (v1.1.162) saglabāto iestatījumu pārbaude nolasot
_FAN_IE_TEKSTI = {"avots", "pts_avots", "pret_nos", "pret_ned", "nos_l", "tips_l", "manual_ts", "lnos", "knos", "orig_l", "orig_k", "krasa", "uid", "fp_per"}


def _fan_ie_vert(k, v):
    """(derīga?, vērtība) vienam laukam. Zināmos laukos drīkst būt tikai paredzētais tips; nederīgus saraksta / vārdnīcas elementus izlaiž."""
    sk = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool) and abs(x) < 1e9 and x == x                       # noqa: E731
    if v is None:
        return True, v
    if k in _FAN_IE_TEKSTI:
        return isinstance(v, str), v
    if k == "liga":
        if not isinstance(v, dict) or not isinstance(v.get("id"), (str, int, type(None))) or isinstance(v.get("id"), bool):
            return False, None
        return True, v if v.get("komanda") is None or (isinstance(v["komanda"], (str, int)) and not isinstance(v["komanda"], bool)) else {**v, "komanda": None}
    if k in ("manual", "pret"):
        return isinstance(v, list), [x for x in v if (isinstance(x, int) and not isinstance(x, bool)) or (isinstance(x, str) and x.isdigit())] if isinstance(v, list) else None
    if k in ("kat", "kat_p"):
        return isinstance(v, list), [x for x in v if isinstance(x, str)] if isinstance(v, list) else None
    if k in ("vietas", "pts", "gpts"):
        return isinstance(v, dict), {a: b for a, b in v.items() if sk(b) and (k != "vietas" or b >= 0)} if isinstance(v, dict) else None
    if k == "knos_id":
        return isinstance(v, (str, int)) and not isinstance(v, bool), v
    if k == "pret_rez":
        return isinstance(v, list) and len(v) == 2 and all(x is None or sk(x) for x in v), v
    if k in ("adds_ned", "gs_min"):
        return sk(v), max(0, min(50 if k == "adds_ned" else 20, int(v))) if sk(v) else None
    if k == "slept":                                          # (v1.1.164) paslēptie Action feed uzdevumi (sk. mana_komanda.py)
        return isinstance(v, dict), ({a: b for a, b in v.items() if re.fullmatch(r"[0-9a-f]{8}\.[a-z0-9]+\.[\d-]*", a)
                                      and isinstance(b, str) and re.fullmatch(r"\d{4}-\d\d-\d\d", b)} if isinstance(v, dict) else None)
    return True, v


def fan_iest_tirs(d):
    """(v1.1.162) Izmet laukus ar nederīgu tipu, pārējos atstāj tieši tādus pašus – citādi viena bojāta vērtība pārlūkā vai kontā apturētu visas
    Fantasy lapas, un lietotājs pats to nevarētu salabot."""
    if not isinstance(d, dict):
        return {}
    out = {}
    for k, v in d.items():
        if k == "ligas":
            if isinstance(v, list):
                out[k] = [fan_iest_tirs({a: b for a, b in x.items() if a not in ("ligas", "akt")}) for x in v if isinstance(x, dict)]
        elif k == "akt":
            out[k] = v if isinstance(v, int) and not isinstance(v, bool) and v >= 0 else 0
        else:
            der, v_ = _fan_ie_vert(k, v)
            if der:
                out[k] = v_
    if isinstance(out.get("ligas"), list) and out.get("akt", 0) >= max(1, len(out["ligas"])):
        out["akt"] = 0
    return out


# ---------------------------------------------------------------- (v1.1.112) iestatījumi kontā: privāts GitHub Gist
# Secrets: GIST_TOKEN (GitHub tokens tikai ar "gist" tiesībām), neobligāti GIST_ID. Bez GIST_ID gist tiek atrasts pēc apraksta vai izveidots.
# Glabā pēc plāna ({"admin": {...}, "pro": {...}}) – visi ar vienu paroli redz vienu sastāvu (testēšanai; ar īstiem kontiem – pēc lietotāja).
# Free plāns un bez GIST_TOKEN – kā līdz šim, tikai pārlūkā.
FAN_GIST_APRAKSTS = "nhl-stats fantasy settings (Ice Math)"
FAN_GIST_FAILS = "fantasy_iestatijumi.json"


def _fan_gist_token():
    try:
        return str(st.secrets.get("GIST_TOKEN", "") or "").strip() or None
    except Exception:
        return None


def fan_gist_profils():
    """Gist atslēga šim lietotājam: "admin" / "pro"; None – neglabā kontā (free vai nav tokena)."""
    if not _fan_gist_token():
        return None
    if ir_funkcija("tirgus"):
        return "admin"
    return "pro" if ir_funkcija("pro") else None


@st.cache_resource(show_spinner=False)
def _fan_gist_stavoklis():
    return {"id": None}


def _fan_gist_api(metode, cels, dati=None):
    fk = os.environ.get("NHL_GIST_TEST_FAILS")                # tikai lokāliem testiem: GitHub vietā – lokāls fails
    if fk:
        g = json.load(open(fk, encoding="utf-8")) if os.path.exists(fk) else None
        if metode == "GET" and cels.startswith("/gists?"):
            return [g] if g else []
        if metode == "POST":
            g = {"id": "test", "description": dati["description"], "files": dati["files"]}
        elif metode == "PATCH":
            g["files"].update(dati["files"])
        if metode != "GET":
            json.dump(g, open(fk, "w", encoding="utf-8"))
        return g
    import urllib.request
    rq = urllib.request.Request("https://api.github.com" + cels, method=metode,
                                data=json.dumps(dati).encode("utf-8") if dati is not None else None,
                                headers={"Authorization": f"Bearer {_fan_gist_token()}", "Accept": "application/vnd.github+json",
                                         "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "nhl-stats"})
    with urllib.request.urlopen(rq, timeout=8) as r:
        return json.loads(r.read().decode("utf-8") or "null")


def _fan_gist_id(izveidot=False):
    s = _fan_gist_stavoklis()
    if s["id"]:
        return s["id"]
    try:
        gid = str(st.secrets.get("GIST_ID", "") or "").strip()
    except Exception:
        gid = ""
    if not gid:
        for g in _fan_gist_api("GET", "/gists?per_page=100") or []:
            if g.get("description") == FAN_GIST_APRAKSTS and FAN_GIST_FAILS in (g.get("files") or {}):
                gid = g["id"]
                break
    if not gid and izveidot:
        g = _fan_gist_api("POST", "/gists", {"description": FAN_GIST_APRAKSTS, "public": False,
                                              "files": {FAN_GIST_FAILS: {"content": "{}"}}})
        gid = g["id"]
    s["id"] = gid or None
    return s["id"]


def _fan_gist_viss():
    gid = _fan_gist_id()
    if not gid:
        return {}
    g = _fan_gist_api("GET", f"/gists/{gid}")
    _fan_gist_zinas(g)
    d = json.loads(((g.get("files") or {}).get(FAN_GIST_FAILS) or {}).get("content") or "{}")
    return d if isinstance(d, dict) else {}


FAN_ZIN_FAILS = "fantasy_zinas.json"      # (v1.1.187) telefoni, kas saņem ziņas pirms spēlēm, un sūtītāja atslēgas – tajā pašā privātajā Gist (zinas.py)
FAN_ZIN_STAV = "fantasy_zinas_stavoklis.json"      # ko sūtītājs (fantasy_zinas.py) šovakar jau nosūtījis; "beidzies" – telefons ziņas vairs nepieņem


def _fan_gist_zinas(g):
    """No jau nolasīta Gist paņem ziņu failu (bez papildu pieprasījuma). Telefonus, kas ziņas vairs nepieņem (izslēgtas telefonā vai tajā 2 nedēļas neatvērta lietotne), izlaiž."""
    def _f(nos):
        try:
            d = json.loads(((g.get("files") or {}).get(nos) or {}).get("content") or "{}")
        except ValueError:
            d = {}
        return d if isinstance(d, dict) else {}
    z, stav = _f(FAN_ZIN_FAILS), _f(FAN_ZIN_STAV)
    dzivs = lambda x: isinstance(x, dict) and ((stav.get(x.get("z")) or {}).get("beidzies") or 0) <= (x.get("l") or 0)      # noqa: E731
    if isinstance(z.get("ier"), dict):
        z["ier"] = {p: [x for x in L or [] if dzivs(x)] for p, L in z["ier"].items()}
    st.session_state["_fan_zin"] = z
    return z


FAN_GIST_SVAIGS_S = 600         # (v1.1.160) ja kopš pēdējās sinhronizācijas pagājis vairāk – lapas sākumā kontu nolasa vēlreiz (cita ierīce?)


def _fan_gist_sinhr():
    """Atzīmē izdevušos apmaiņu ar kontu."""
    st.session_state["_fan_gist_kl"] = None
    st.session_state["_fan_gist_t"] = time.time()
    st.session_state["_fan_gist_laiks"] = datetime.datetime.now(da.LV_TZ).strftime("%H:%M")


def fan_gist_lasit():
    """(iestatījumi vai None, izdevās?) šim profilam. (v1.1.160) Kļūda ≠ tukšs konts – agrāk īslaicīga kļūda ļāva pārlūka vecajiem
    iestatījumiem pārrakstīt kontu."""
    prof = fan_gist_profils()
    if not prof:
        return None, False
    try:
        d = fan_iest_tirs(_fan_gist_viss().get(prof))
        _fan_gist_sinhr()
        return d or None, True
    except Exception as ex:                                   # noqa: BLE001
        st.session_state["_fan_gist_kl"] = f"Could not load saved settings ({type(ex).__name__})"
        return None, False


def fan_gist_rakstit(iest):
    """Saglabā kontā. (v1.1.160) Ja kontā pa to laiku kaut ko mainījusi cita ierīce, izmaiņas apvieno pa līgām (_fan_apvienot)."""
    prof = fan_gist_profils()
    if not prof:
        return
    try:
        gid = _fan_gist_id(izveidot=True)
        viss = _fan_gist_viss()
        vinu, baze = fan_iest_tirs(viss.get(prof)), st.session_state.get("_fan_gist_baze")
        if vinu and isinstance(baze, dict) and vinu != baze and vinu != _fan_kopija(iest):
            jauns = _fan_apvienot(baze, _fan_kopija(iest), vinu)
            iest.clear()
            iest.update(jauns)
        viss[prof] = iest
        _fan_gist_api("PATCH", f"/gists/{gid}", {"files": {FAN_GIST_FAILS: {"content": json.dumps(viss, ensure_ascii=False, indent=1)}}})
        st.session_state["_fan_gist_baze"] = _fan_kopija(iest)
        _fan_gist_sinhr()
    except Exception as ex:                                   # noqa: BLE001
        st.session_state["_fan_gist_kl"] = f"Could not save settings to your account ({type(ex).__name__}) – saved in this browser"
        st.session_state["_fan_gist_rakstit"] = True          # (v1.1.160) mēģina vēlreiz ar nākamo saglabāšanu vai pēc 30 s
        st.session_state["_fan_gist_velreiz"] = time.time() + 30


def _fan_ligu_vardnica(d):
    """{līgas atslēga: kopija} – pabeigtās līgas (atslēga: platforma + ID; ar roku – uid)."""
    L = d.get("ligas") if isinstance(d.get("ligas"), list) and d.get("ligas") else [_fan_liga_snap(d)]
    out = {}
    for k, sn in enumerate(L):
        if fan_liga_tuksa(sn):
            continue
        a = f'{sn["avots"]}:{(sn.get("liga") or {}).get("id")}' if sn.get("avots") in FAN_PLATFORMAS else f'rok:{sn.get("uid") or (sn.get("nos_l") or "") + str(k)}'
        while a in out:
            a += "+"
        out[a] = sn
    return out


def _fan_apvienot(baze, mans, vinu):
    """(v1.1.160) Trīspusēja apvienošana: baze – pēdējais kopīgais stāvoklis, mans – šī ierīce, vinu – konts. Katrai līgai ņem to pusi, kas to
    mainījusi (abas – šī ierīce); izdzēstā paliek izdzēsta, pievienotā – pievienota."""
    b, m, v = _fan_ligu_vardnica(baze), _fan_ligu_vardnica(mans), _fan_ligu_vardnica(vinu)
    out = {}
    for a in list(v) + [x for x in m if x not in v]:
        if a in m and a in v:
            out[a] = v[a] if m[a] == b.get(a) else m[a]
        elif a in m and (a not in b or m[a] != b[a]):
            out[a] = m[a]
        elif a in v and (a not in b or v[a] != b[a]):
            out[a] = v[a]
    kop = {}
    for k in {*mans, *vinu} - set(FAN_LIGAS_ATSL) - {"ligas", "akt"}:
        x = mans.get(k) if mans.get(k) != baze.get(k) else vinu.get(k)
        if k == "slept":                                       # (v1.1.164) paslēptie uzdevumi: abu ierīču jaunie paliek, atsauktie pazūd
            bs, ms, vs = (z.get(k) if isinstance(z.get(k), dict) else {} for z in (baze, mans, vinu))
            x = {a: ms.get(a) or vs.get(a) for a in {*ms, *vs} if a not in bs or (a in ms and a in vs)}
        if x is not None:
            kop[k] = x
    akt_sn = _fan_liga_snap(mans)
    L, atsl = list(out.values()), list(out)
    if fan_liga_tuksa(akt_sn):                                 # šeit tieši tagad pievieno jaunu līgu
        L, i = L + [akt_sn], len(L)
    else:
        i = next((n for n, a in enumerate(atsl) if m.get(a) == akt_sn), 0)
    return {**kop, **_fan_kopija(L[i] if L else {}), "ligas": L or [{}], "akt": i}


def fan_sinh_zime():
    """(v1.1.113) Glabāšanas statuss pēc patiesā stāvokļa: synced (ar pēdējās nolasīšanas / saglabāšanas laiku) / kļūda / tikai pārlūkā."""
    e = _html.escape
    kl_ = st.session_state.get("_fan_gist_kl")
    if not fan_gist_profils():
        return '<span class="fn-sz l" title="Settings are kept in this browser on this device">Saved in this browser</span>'
    if kl_:
        return f'<span class="fn-sz k" title="{e(kl_)}">⚠ Not synced – saved in this browser</span>'
    lk = st.session_state.get("_fan_gist_laiks")
    return f'<span class="fn-sz s" title="Same team and settings on all your devices">☁ Synced{" · " + e(lk) if lk else ""}</span>'


_FAN_KR_VIETAS = {}            # (v1.1.162) šīs izpildes vietas pārlūka atmiņas komponentiem (sk. fan_galva)


def fan_kratuve_sinh():
    """Katras Fantasy lapas sākumā: pirmajā reizē sesijā nolasa iestatījumus no pārlūka; ja tie mainīti – ieraksta.
    (v1.1.112) Pro / admin ar GIST_TOKEN: vispirms no konta (gist); ja tur vēl nekā nav – no pārlūka, un tie tiek pārnesti uz kontu."""
    if fan_gist_profils() and not st.session_state.get("_fan_demo"):
        ok_, tg, gaida = st.session_state.get("_fan_gist_ok"), time.time(), st.session_state.get("_fan_gist_rakstit")
        vecs = ok_ and not gaida and tg - st.session_state.get("_fan_gist_t", 0) > FAN_GIST_SVAIGS_S
        if (not ok_ or vecs) and tg >= st.session_state.get("_fan_gist_velreiz", 0):
            g, izdevas = fan_gist_lasit()
            if not izdevas:                                  # (v1.1.160) konts brīdi nav sasniedzams: strādā ar pārlūka iestatījumiem, kontu nepārraksta
                st.session_state["_fan_gist_velreiz"] = tg + 20
            elif g and (not ok_ or g != st.session_state.get("_fan_gist_baze")):
                if gaida and not ok_:                        # kamēr konts nebija sasniedzams, šeit kaut kas mainīts → apvieno un saglabā
                    ie = fan_iest()
                    jauns = _fan_apvienot(_fan_kopija(st.session_state.get("_fan_gist_pirms") or {}), _fan_kopija(ie), g)
                    ie.clear()
                    ie.update(jauns)
                else:
                    sen = _fan_ligu_vardnica(fan_iest()) if ok_ else {}
                    akt_a = next((a for a, sn in sen.items() if sn == _fan_liga_snap(fan_iest())), None)
                    ie = st.session_state["fan_iest"] = _fan_kopija(g)
                    if ok_:                                  # cita ierīce kaut ko mainījusi: lauki – no jauna, atvērtā līga – šīs ierīces
                        _fan_liga_lauki_notirit()
                        jaunas = _fan_ligu_vardnica(ie)
                        if akt_a in jaunas and isinstance(ie.get("ligas"), list):
                            i = next(n for n, sn in enumerate(ie["ligas"]) if sn is jaunas[akt_a])
                            for k in FAN_LIGAS_ATSL:
                                ie.pop(k, None)
                            ie.update(_fan_kopija(ie["ligas"][i]))
                            ie["akt"] = i
                st.session_state["_fan_gist_baze"] = g
                st.session_state["_fan_kr_ok"] = True       # konta iestatījumi ir galvenie – pārlūka vērtību neielasa
                st.session_state["_fan_kr_rakstit"] = True  # … bet ieraksta tos arī pārlūkā
            elif not ok_:
                st.session_state["_fan_gist_parnest"] = True     # kontā nekā nav → pēc pārlūka nolasīšanas pārnes uz kontu
            if izdevas:
                st.session_state["_fan_gist_ok"] = True
    if not st.session_state.get("_fan_kr_ok"):
        try:
            with _FAN_KR_VIETAS.get("l") or st.container(key="fan_kr_l"):
                v = _fan_kr_komponents()(lasit=True, key="fan_kr_lasit", default=None)
        except Exception:
            v = ""
        st.session_state["_ld_gaida"] = v is None        # (v1.1.180) lapa paliek zem ielādes ripas, līdz pārlūks atbild (ne ilgāk par 2,5 s)
        if v is not None:                                # None – pārlūks vēl nav atbildējis (tad ar noklusējumu; pēc atbildes – pārlāde)
            st.session_state["_fan_kr_ok"] = True
            try:
                d = fan_iest_tirs(json.loads(v)) if v else {}
                if isinstance(d, dict):
                    d.update({k: v_ for k, v_ in fan_iest().items() if k not in d})
                    st.session_state["fan_iest"] = d
                    st.session_state["_fan_gist_pirms"] = _fan_kopija(d)
            except Exception:
                pass
    if st.session_state.get("_fan_kr_ok") and st.session_state.get("_fan_gist_ok") and st.session_state.pop("_fan_gist_parnest", False) and fan_iest():
        fan_gist_rakstit(fan_iest())                         # kontā vēl nekā nebija → pārlūka iestatījumi pāriet uz kontu
    fan_slept_izpildit()                                     # (v1.1.164) Action feed × / Undo / Show
    fan_zin_izpildit()                                       # (v1.1.187) ziņas telefonā: ieslēgt / izslēgt / izmēģināt
    _fan_kr_rakstit_tagad()


def _fan_kr_rakstit_tagad():
    """Ieraksta iestatījumus (kontā un pārlūkā), ja tie mainīti. Vienā izpildē – ne vairāk kā vienu reizi (komponenta atslēga)."""
    if st.session_state.get("_fan_kr_rakstits_izp") == st.session_state.get("_fan_izpilde") or st.session_state.get("_fan_demo"):
        return
    if st.session_state.get("_fan_gist_ok") and st.session_state.get("_fan_gist_rakstit") and time.time() >= st.session_state.get("_fan_gist_velreiz", 0):
        st.session_state["_fan_kr_rakstit"] = True            # (v1.1.160) iepriekšējā saglabāšana kontā neizdevās – mēģina vēlreiz
    if st.session_state.pop("_fan_kr_rakstit", False):
        st.session_state["_fan_kr_rakstits_izp"] = st.session_state.get("_fan_izpilde")
        # (v1.1.160) kontā – tikai, ja tas šajā sesijā jau ir nolasīts (citādi vecs pārlūka stāvoklis varētu to pārrakstīt)
        if st.session_state.get("_fan_gist_ok") and not st.session_state.get("_fan_gist_velak") and st.session_state.pop("_fan_gist_rakstit", False):
            fan_gist_rakstit(fan_iest())
        try:
            with _FAN_KR_VIETAS.get("r") or st.container(key="fan_kr_r"):
                _fan_kr_komponents()(rakstit=json.dumps(fan_iest(), separators=(",", ":")), key="fan_kr_rakstit", default=None)
        except Exception:
            pass


def fan_gist_velais():
    """(v1.1.164) Izpildes pašās beigās (kodols/palaisana.py): kontā saglabā to, kas pārējo lapu neietekmē (paslēptie uzdevumi) – lapa uzzīmējas
    uzreiz, negaidot GitHub atbildi. Ja izpildi pa vidu pārtrauc nākamais klikšķis, atzīme paliek un saglabā nākamajā reizē."""
    if st.session_state.pop("_fan_gist_velak", False) and st.session_state.get("_fan_gist_ok") and st.session_state.pop("_fan_gist_rakstit", False):
        fan_gist_rakstit(fan_iest())


def fan_saglabat(**kw):
    """Maina iestatījumus un atzīmē, ka tie jāieraksta pārlūkā. (v1.1.132) Aktīvās līgas kopija sarakstā "ligas" tiek atjaunota."""
    if st.session_state.get("_fan_demo") or fan_ctx_akt():
        return
    ie = fan_iest()
    ie.update(kw)
    if ie.get("avots") == "manual" and ie.get("manual") and not ie.get("uid"):       # (v1.1.160) pastāvīga atslēga sastāvam ar roku (apvienošanai starp ierīcēm)
        ie["uid"] = f"{time.time_ns():x}"
    L, i = ie.get("ligas"), ie.get("akt", 0)
    if isinstance(L, list) and 0 <= int(i or 0) < len(L):
        L[int(i or 0)] = _fan_liga_snap(ie)
    st.session_state["_fan_kr_rakstit"] = True
    st.session_state["_fan_gist_rakstit"] = True


# ---------------------------------------------------------------- (v1.1.132) vairākas līgas: saraksts "ligas" + aktīvā "akt"
# Aktīvās līgas iestatījumi glabājas augšējā līmenī (kā līdz šim – visas lapas tos lieto bez izmaiņām); "ligas" – visu līgu kopijas.
FAN_PLATFORMAS = {"espn": "ESPN", "fantrax": "Fantrax", "yahoo": "Yahoo"}      # (v1.1.134) automātiski ielādējamas līgas
FAN_LIGAS_ATSL = ("avots", "liga", "manual", "vietas", "pts", "gpts", "pts_avots", "pret", "pret_nos", "pret_rez", "pret_ned", "nos_l", "tips_l", "kat", "manual_ts",
                  "lnos", "knos", "knos_id", "orig_l", "orig_k", "krasa",
                  "uid", "adds_ned", "gs_min", "kat_p")    # (v1.1.160) kat_p – platformas līgas kategorijas ([] = punktu līga), ja platforma brīdi neatbild; (v1.1.156) papildinājumi nedēļā, vārtsargu startu minimums; (v1.1.142) lnos / knos – paša dotie nosaukumi; orig_l / orig_k – platformas nosaukumi
FAN_LIGU_SESIJA = ("fan_man_sar", "fan_pret_sar", "fan_liga_kom", "fan_liga_id", "fan_try", "_fan_pk_iz", "_fan_tr_iz", "_fan_pret_atv", "_fan_liga_kl",
                   "fan_iest_avots", "fan_pret_nos", "fan_pret_ra", "fan_pret_rb", "fan_liga_nos", "fan_liga_izv", "fan_tips_l", "fan_kat_izv",
                   "fan_adds_ned", "fan_gs_min", "fan_tr_a", "fan_tr_b", "fan_tr_partn")


def _fan_kopija(x):
    return json.loads(json.dumps(x))


def _fan_liga_snap(ie):
    return {k: _fan_kopija(ie[k]) for k in FAN_LIGAS_ATSL if k in ie}


def fan_liga_tuksa(sn):
    """Līga nav iestatīta līdz galam: nav avota, sastāvs ar roku tukšs vai platformas līgai nav ID / izvēlētas komandas (v1.1.145)."""
    a_ = sn.get("avots")
    li = sn.get("liga") or {}
    return not a_ or (a_ == "manual" and not sn.get("manual")) or (a_ in FAN_PLATFORMAS and (not li.get("id") or li.get("komanda") is None))


def fan_ligas():
    """Visas lietotāja līgas (kopijas) un aktīvās indekss. Vecie iestatījumi (bez saraksta) = viena līga."""
    ie = fan_iest()
    L = ie.get("ligas")
    if not isinstance(L, list) or not L:
        sn = _fan_liga_snap(ie)
        return ([sn] if not fan_liga_tuksa(sn) else []), 0
    i = int(ie.get("akt") or 0)
    return L, (i if 0 <= i < len(L) else 0)


def fan_ligas_nos_orig(sn):
    """(v1.1.142) Platformas (oriģinālie) nosaukumi (līga, komanda). Vecajiem iestatījumiem – no "nos_l" ("Līga · Komanda")."""
    ol, ok_ = sn.get("orig_l"), sn.get("orig_k")
    if not ol and sn.get("avots") in FAN_PLATFORMAS and " · " in str(sn.get("nos_l") or ""):
        ol, ok_ = str(sn["nos_l"]).split(" · ", 1)
    if not ol:
        if sn.get("avots") in FAN_PLATFORMAS:
            ol = f'{FAN_PLATFORMAS[sn["avots"]]} league {(sn.get("liga") or {}).get("id", "")}'.strip()
        elif sn.get("avots") == "manual":
            ol = str(sn.get("nos_l") or "") or "Roster by hand"
        else:
            ol = "New league"
    if not ok_:
        ok_ = "My team" if sn.get("avots") == "manual" else ""
    return str(ol), str(ok_ or "")


def fan_knos(sn):
    """(v1.1.174) Paša dotais komandas nosaukums vai "". Der tikai tai komandai, kurai to deva (knos_id): ja iestatījumos izvēlas citu komandu
    (piem., lai apskatītu pretinieku), rāda tās īsto nosaukumu. Bez knos_id (vecāki iestatījumi) – pieder izvēlētajai komandai."""
    k, kid = (sn or {}).get("knos"), (sn or {}).get("knos_id")
    return str(k) if k and (kid is None or kid == ((sn.get("liga") or {}).get("komanda"))) else ""


def fan_ligas_nos(sn):
    """(v1.1.142) Rādāmie nosaukumi (līga, komanda): paša dotie, ja ir, citādi platformas."""
    ol, ok_ = fan_ligas_nos_orig(sn)
    return str(sn.get("lnos") or ol), str(fan_knos(sn) or ok_)


def fan_liga_nosaukums(sn):
    l_, k_ = fan_ligas_nos(sn)
    return f"{l_} · {k_}" if k_ else l_


def fan_platformas_zime(sn):
    """(v1.1.142) Platformas nozīmīte: (teksts, klase)."""
    return {"espn": ("ESPN", "e"), "yahoo": ("YAH", "y"), "fantrax": ("FTX", "f")}.get(sn.get("avots"), ("✎", "m"))


FAN_NOS_MAX = 30          # (v1.1.143) paša dotā līgas / komandas nosaukuma garums (garāki tiek saīsināti ar "…" kartītēs un filtrā)


# (v1.1.155) līgu krāsas: "#krāsa" vai motīvs "#a+#b" (pāreja) → nosaukums; secība = automātiskās piešķiršanas secība
FAN_KRASAS = {"#22d3ee": "Ice blue", "#a78bfa": "Violet", "#fbbf24": "Gold", "#fb7185": "Rose", "#a3e635": "Lime", "#60a5fa": "Sky", "#f472b6": "Pink",
              "#34d399": "Mint", "#fb923c": "Orange", "#e2e8f0": "Silver", "#ff4d4d": "Red", "#fde047": "Yellow", "#e879f9": "Magenta",
              "#34d399+#a78bfa": "Northern lights", "#fbbf24+#f43f5e": "Sunset", "#22d3ee+#f472b6": "Neon", "#fde047+#ff4d4d": "Lava",
              "#a3e635+#22d3ee": "Tropic", "#ff4d4d+#60a5fa": "Fire and ice", "#fbbf24+#a78bfa": "Royal", "#f472b6+#fde047": "Candy",
              "#e2e8f0+#22d3ee": "Fresh ice", "#fb923c+#e879f9": "Dusk"}
FAN_KRASAS_SAR = list(FAN_KRASAS)


def fan_ligas_krasa_id(sn, k=0):
    """Līgas krāsas atslēga: lietotāja izvēlētā (sn["krasa"]) vai paletes krāsa pēc kārtas."""
    c = str((sn or {}).get("krasa") or "")
    return c if c in FAN_KRASAS else FAN_KRASAS_SAR[int(k or 0) % len(FAN_KRASAS_SAR)]


def fan_ligas_krasa(sn, k=0):
    """CSS vērtība style="--k:…": galvenā krāsa un otrā (--k2; vienkrāsainām – tā pati)."""
    a, _s, b = fan_ligas_krasa_id(sn, k).partition("+")
    return f"{a};--k2:{b or a}"


def fan_ligu_krasas_pieskirt():
    """(v1.1.147) Katrai pabeigtai līgai – sava krāsa (pirmā vēl neizmantotā); saglabājas, tāpēc nemainās, ja kādu līgu izdzēš."""
    if st.session_state.get("_fan_demo") or not st.session_state.get("_fan_kr_ok"):
        return
    ie = fan_iest()
    L = ie.get("ligas")
    if not isinstance(L, list) or not L:
        return
    akt = int(ie.get("akt") or 0)
    if 0 <= akt < len(L) and ie.get("krasa"):
        L[akt]["krasa"] = ie["krasa"]
    aiz = {sn.get("krasa") for sn in L if sn.get("krasa") in FAN_KRASAS}
    main = False
    for k, sn in enumerate(L):
        if fan_liga_tuksa(sn) or sn.get("krasa") in FAN_KRASAS:
            continue
        c = next((c for c in FAN_KRASAS if c not in aiz), FAN_KRASAS_SAR[k % len(FAN_KRASAS_SAR)])
        sn["krasa"] = c
        aiz.add(c)
        if k == akt:
            ie["krasa"] = c
        main = True
    if main:
        st.session_state["_fan_kr_rakstit"] = True
        st.session_state["_fan_gist_rakstit"] = True
        _fan_kr_rakstit_tagad()


def fan_liga_krasa_iestatit(i, c):
    if st.session_state.get("_fan_demo") or c not in FAN_KRASAS:
        return
    ie, L = _fan_ligas_init()
    if 0 <= i < len(L):
        L[i]["krasa"] = c
        if i == ie["akt"]:
            ie["krasa"] = c
        st.session_state["_fan_kr_rakstit"] = True
        st.session_state["_fan_gist_rakstit"] = True


def fan_liga_parsaukt(i, lnos, knos):
    """(v1.1.142) Līgas / komandas nosaukums, ko lietotājs pats izvēlējies (tukšs = platformas nosaukums). Oriģināls paliek orig_l / orig_k."""
    if st.session_state.get("_fan_demo"):
        return
    ie, L = _fan_ligas_init()
    if not 0 <= i < len(L):
        return
    for k_, v_ in (("lnos", lnos), ("knos", knos)):
        v_ = str(v_ or "").strip()[:FAN_NOS_MAX]
        if v_:
            L[i][k_] = v_
            if i == ie["akt"]:
                ie[k_] = v_
        else:
            L[i].pop(k_, None)
            if i == ie["akt"]:
                ie.pop(k_, None)
    kid = (L[i].get("liga") or {}).get("komanda") if L[i].get("knos") else None      # (v1.1.174) kurai komandai nosaukums dots
    for x in [L[i]] + ([ie] if i == ie["akt"] else []):
        if kid is None:
            x.pop("knos_id", None)
        else:
            x["knos_id"] = kid
    st.session_state["_fan_kr_rakstit"] = True
    st.session_state["_fan_gist_rakstit"] = True


class fan_ar_ligu:
    """(v1.1.142) Konteksts: visas fan_ funkcijas īslaicīgi strādā ar līgu sn (Overview – visas līgas vienlaikus).
    Nekas netiek saglabāts (fan_saglabat šajā laikā neko nedara); sn={} – bez līgas (neitrāli: brīvie aģenti pēc ESPN rostered %)."""
    def __init__(self, sn):
        self.sn = sn

    # (v1.1.159) Agrāk līga uz brīdi tika ielikta st.session_state – ja lietotājs klikšķināja tieši aprēķina laikā, Streamlit izpildi pārtrauca
    # un sesijā varēja palikt cita līga. Tagad sesiju neaiztiek vispār.
    def __enter__(self):
        self.ie0 = getattr(_FAN_CTX, "ie", None)
        ie = {k: v for k, v in fan_iest().items() if k not in FAN_LIGAS_ATSL}
        ie.update(_fan_kopija(self.sn or {}))
        _FAN_CTX.ie = ie
        return ie

    def __exit__(self, *a):
        _FAN_CTX.ie = self.ie0
        return False


def _fan_ligas_init():
    ie = fan_iest()
    if not isinstance(ie.get("ligas"), list) or not ie.get("ligas"):
        sn = _fan_liga_snap(ie)
        ie["ligas"], ie["akt"] = [sn], 0
    ie["akt"] = int(ie.get("akt") or 0) if 0 <= int(ie.get("akt") or 0) < len(ie["ligas"]) else 0
    return ie, ie["ligas"]


def _fan_liga_lauki_notirit():
    """Ievades lauku vērtības pieder iepriekšējai līgai – mainot līgu (vai saņemot izmaiņas no citas ierīces), tās jāaizmirst."""
    for k in FAN_LIGU_SESIJA:
        st.session_state.pop(k, None)
    for k in list(st.session_state.keys()):
        if str(k).startswith(("fan_v_", "fan_pts_", "fan_gpts_")):       # (v1.1.160) + punktu lauki (Scoring logs)
            st.session_state.pop(k, None)


def _fan_liga_ielikt(ie, sn, i):
    for k in FAN_LIGAS_ATSL:
        ie.pop(k, None)
    ie.update(_fan_kopija(sn))
    ie["akt"] = i
    _fan_liga_lauki_notirit()
    st.session_state["_fan_kr_rakstit"] = True
    st.session_state["_fan_gist_rakstit"] = True


def fan_liga_parslegt(i):
    """Pārslēdz uz līgu i (tukšu, nepabeigtu līgu, no kuras aiziet, izmet)."""
    if st.session_state.get("_fan_demo"):
        return
    ie, L = _fan_ligas_init()
    a_ = ie["akt"]
    L[a_] = _fan_liga_snap(ie)
    if fan_liga_tuksa(L[a_]) and a_ != i and len(L) > 1:
        L.pop(a_)
        i = i - 1 if i > a_ else i
    i = max(0, min(i, len(L) - 1))
    _fan_liga_ielikt(ie, L[i], i)
    st.session_state["_fan_iest_atv"] = fan_liga_tuksa(L[i])


def _fan_liga_izv_cb():
    v = st.session_state.get("fan_liga_izv")
    if v is not None:
        fan_liga_parslegt(int(v))


def fan_liga_pievienot():
    """Jauna (tukša) līga – atver iestatīšanu; iepriekšējā paliek sarakstā."""
    if st.session_state.get("_fan_demo"):
        return
    ie, L = _fan_ligas_init()
    L[ie["akt"]] = _fan_liga_snap(ie)
    st.session_state["_fan_liga_iepr"] = ie["akt"]
    if fan_liga_tuksa(L[ie["akt"]]):
        st.session_state["_fan_iest_atv"] = True
        return
    L.append({})
    _fan_liga_ielikt(ie, {}, len(L) - 1)
    st.session_state["_fan_iest_atv"] = True


def fan_liga_atcelt():
    """Jaunas līgas pievienošana atcelta – atpakaļ uz iepriekšējo (vai pirmo pabeigto) līgu."""
    k = _fan_liga_atpakal()
    if k is not None:
        fan_liga_parslegt(k)
    st.session_state["_fan_iest_atv"] = False


def _fan_liga_atpakal():
    """(v1.1.154) Indekss līgai, uz kuru atgriezties no nepabeigtas: iepriekšējā, ja tā ir pabeigta, citādi pirmā pabeigtā; None – citas nav."""
    L, i = fan_ligas()
    der = [k for k, sn in enumerate(L) if k != i and not fan_liga_tuksa(sn)]
    v = st.session_state.get("_fan_liga_iepr")
    return v if v in der else (der[0] if der else None)


def fan_ligas_sakartot(iestatisana=False):
    """(v1.1.154) Aktīvā līga nekad nepaliek tukša, ja ir kāda pabeigta: aizejot no iestatīšanas (vai atverot lapu no jauna),
    nepabeigtā pazūd un izvēlas pabeigto. iestatisana=True (My team) – sesijas laikā iesāktu pievienošanu netraucē."""
    if st.session_state.get("_fan_demo") or not st.session_state.get("_fan_kr_ok"):
        return
    pirmo = not st.session_state.get("_fan_ligas_sak")
    st.session_state["_fan_ligas_sak"] = True
    L, i = fan_ligas()
    if (iestatisana and not pirmo) or not L or not fan_liga_tuksa(L[i]):
        return
    k = _fan_liga_atpakal()
    if k is not None:
        fan_liga_parslegt(k)
        _fan_kr_rakstit_tagad()


def fan_liga_dzest():
    """Izdzēš aktīvo līgu un uzreiz izvēlas nākamo pabeigto (v1.1.154); ja citas nav – iestatīšana no sākuma."""
    if st.session_state.get("_fan_demo"):
        return
    ie, L = _fan_ligas_init()
    a_ = ie["akt"]
    L.pop(a_)
    a_ = sum(1 for sn in L[:a_] if not fan_liga_tuksa(sn))
    L[:] = [sn for sn in L if not fan_liga_tuksa(sn)] or [{}]
    a_ = min(a_, len(L) - 1)
    _fan_liga_ielikt(ie, L[a_], a_)
    st.session_state.pop("_fan_liga_iepr", None)
    st.session_state["_fan_iest_atv"] = fan_liga_tuksa(L[a_])


def fan_vairakas_ligas():
    """Vai plānā drīkst vairākas līgas (Pro / admin)."""
    return ir_funkcija("pro")


def fan_lg_no_adreses():
    """(v1.1.142) ?lg=<n> – atver lapu ar šo līgu (saites no Overview "To do")."""
    if not st.session_state.get("_fan_kr_ok"):                # (v1.1.145) iestatījumi vēl nav nolasīti – parametru apstrādā nākamajā izpildē
        return
    v = nav_mirkla("lg").get("lg", "")
    if v.isdigit() and not st.session_state.get("_fan_demo"):
        L, i = fan_ligas()
        if 0 <= int(v) < len(L) and int(v) != i:
            fan_liga_parslegt(int(v))
            _fan_kr_rakstit_tagad()                             # (v1.1.145) saglabā uzreiz (agrāk – tikai pēc nākamās darbības lapā)


def _fan_lsw_aizvert():
    st.session_state["_fan_lsw_full"] = True                    # pēc izvēles – visas lapas pārrēķins (fragments → st.rerun)
    # (v1.1.161) izvēlne aizveras: jauns logrīks ar citu atslēgu. Ja tikai uzliek stāvokli False, pārlūks to atceras kā atvērtu, un nākamā
    # darbība lapā (piem. Team settings) izvēlni atvēra no jauna
    st.session_state["_fan_lsw_n"] = int(st.session_state.get("_fan_lsw_n") or 0) + 1


def _fan_lsw_izv(i):
    _fan_lsw_aizvert()
    st.session_state.pop("_fan_ren", None)
    fan_liga_parslegt(i)


def _fan_lsw_ren(i):
    st.session_state["_fan_ren"] = None if st.session_state.get("_fan_ren") == i else i
    L, _a = fan_ligas()
    if 0 <= i < len(L):
        ol, ok_ = _fan_lsw_orig(i)                               # (v1.1.148) laukos – pašreizējie nosaukumi (paša dotie vai oriģinālie)
        l_, k_ = (L[i].get("lnos") or ol), (fan_knos(L[i]) or ok_)
        st.session_state[f"fan_ren_l{i}"], st.session_state[f"fan_ren_k{i}"] = l_[:FAN_NOS_MAX], k_[:FAN_NOS_MAX]
        st.session_state[f"fan_ren_c{i}"] = fan_ligas_krasa_id(L[i], i)


def _fan_lsw_orig(i):
    """Platformas (oriģinālie) līgas un komandas nosaukumi līgai i (ja vēl nav saglabāti – no ielādētās līgas)."""
    L, _a = fan_ligas()
    if not 0 <= i < len(L):
        return "", ""
    sn = L[i]
    ol, ok_ = fan_ligas_nos_orig(sn)
    if fan_ir_platforma(sn.get("avots")) and not sn.get("orig_l") and (sn.get("liga") or {}).get("id"):
        d_ = fan_liga_ielasit(sn["avots"], str(sn["liga"]["id"]))
        if not d_.get("kluda"):
            ol = d_["nos"]
            ok_ = next((t["nos"] for t in d_["komandas"] if t["id"] == sn["liga"].get("komanda")), ok_)
    return ol, ok_


def _fan_lsw_ren_orig(i):
    """(v1.1.148) "Use original" – tikai ieliek laukos oriģinālos nosaukumus; spēkā stājas tikai pēc Save."""
    ol, ok_ = _fan_lsw_orig(i)
    st.session_state[f"fan_ren_l{i}"], st.session_state[f"fan_ren_k{i}"] = ol[:FAN_NOS_MAX], ok_[:FAN_NOS_MAX]


def _fan_lsw_ren_sagl(i):
    c = st.session_state.get(f"fan_ren_c{i}")
    if c:
        fan_liga_krasa_iestatit(i, c)
    ol, ok_ = _fan_lsw_orig(i)
    l_ = str(st.session_state.get(f"fan_ren_l{i}") or "").strip()
    k_ = str(st.session_state.get(f"fan_ren_k{i}") or "").strip()
    fan_liga_parsaukt(i, "" if l_ == ol[:FAN_NOS_MAX] else l_, "" if k_ == ok_[:FAN_NOS_MAX] else k_)   # oriģināls = bez paša nosaukuma
    st.session_state.pop("_fan_ren", None)


def _fan_akt_apraksts(sn):
    """Aktīvās līgas apakšvirsraksts kartītē: komanda · šīs nedēļas rezultāts · bilance / vieta (ESPN). Saglabā arī platformas nosaukumus."""
    e = _html.escape
    l_, k_ = fan_ligas_nos(sn)
    dala = [e(k_)] if k_ else []
    if fan_ir_platforma(sn.get("avots")) and (sn.get("liga") or {}).get("id"):
        d = fan_liga_ielasit(sn["avots"], str(sn["liga"]["id"]))
        if d.get("kluda"):
            dala.append(e({"private": "league is private", "notfound": "league not found"}.get(d["kluda"], "could not load the league")))
        else:
            if d.get("vecs"):
                dala.append(e(f"{fan_platformas_nos(sn.get('avots'))} is not answering – showing the last copy"))
            kid = (sn.get("liga") or {}).get("komanda")
            t_ = next((t for t in d.get("komandas") or [] if t["id"] == kid), None)
            if t_ is not None and (sn.get("orig_l") != d["nos"] or sn.get("orig_k") != t_["nos"] or sn.get("kat_p") != fan_ligas_kat(d)):
                fan_saglabat(orig_l=d["nos"], orig_k=t_["nos"], kat_p=fan_ligas_kat(d))      # platformas nosaukumi (oriģināls zem paša dotā)
                l_, k_ = fan_ligas_nos(fan_iest())
                dala = [e(k_)] if k_ else []
            mm = ((d.get("maci") or {}).get(d.get("macu_per")) or {}).get(kid) if d.get("macu_per") else None
            if mm and fan_ligas_kat(d):                        # (v1.1.161) punktu līgā – punkti (ESPN statistiku dod arī tai; rādīja "7-0-6")
                w_, l2, t2 = mm.get("wlt") or fan_kat_wlt(mm.get("kat") or {}, mm.get("pret_kat") or {})      # (v1.1.161) ESPN paša rezultāts
                if w_ or l2:                                      # (v1.1.159) kamēr nekas nav nospēlēts, 0-0-8 nerāda
                    dala.append(f'<span class="fn-rz" title="Your matchup right now: categories you win, lose and tie">this week {w_}-{l2}-{t2}</span>{fan_live_punkts()}')
            elif mm and (mm["pts"] or mm["pret_pts"]):
                dala.append(f'<span class="fn-rz" title="Your matchup right now: your points and theirs">this week {mm["pts"]:.1f} – {mm["pret_pts"]:.1f}</span>{fan_live_punkts()}')
            if t_ is not None and t_.get("rek") and sum(t_["rek"]):          # (v1.1.145) bilance un vieta – tikai pēc aizvadītiem mačiem
                dala.append("-".join(str(x) for x in (t_["rek"] if t_["rek"][2] else t_["rek"][:2])))
                if t_.get("vieta"):
                    dala.append(f'{fan_kartas(t_["vieta"])} of {len(d["komandas"])}')
    elif sn.get("avots") == "manual":
        dala.append(f'{_fan_dsk(len(sn.get("manual") or []), "player")} · entered by hand')
    return l_, " · ".join(dala)


def fan_kartas(n):
    n = int(n)
    return f'{n}{"th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")}'


def fan_kat_wlt(mani, pret, gs=None, mn=0):
    """Kategoriju mačs: (uzvarētās, zaudētās, neizšķirtās) kategorijas pēc līdzšinējām vērtībām (GAA – mazāk ir labāk).
    (v1.1.161) gs = (mani, pretinieka vārtsargu starti), mn – minimums: kamēr tas nav sasniegts, GAA un SV% neskaitās (abiem – neizšķirts)."""
    w_ = l_ = t_ = 0
    for k in set(mani) | set(pret):
        a_, b_ = mani.get(k), pret.get(k)
        if mn and gs and k in ("gaa", "svp"):
            ok1, ok2 = (gs[0] or 0) >= mn, (gs[1] or 0) >= mn
            if not (ok1 and ok2):
                w_, l_, t_ = w_ + (ok1 and not ok2), l_ + (ok2 and not ok1), t_ + (not ok1 and not ok2)
                continue
        if a_ is None or b_ is None:
            continue
        if k == "gaa":
            a_, b_ = -a_, -b_
        if abs(a_ - b_) < 1e-9:
            t_ += 1
        elif a_ > b_:
            w_ += 1
        else:
            l_ += 1
    return w_, l_, t_


def fan_ligu_parslegs(sinh=""):
    """Aktīvās līgas kartīte Fantasy lapu augšā; uzspiežot – saraksts, kurā tikai pārslēdz līgu (v1.1.155: pievienot, dzēst, nosaukums un
    krāsa – tikai My team → Team settings). Ja līga ir viena – kartīte bez izvēlnes."""
    if st.session_state.get("_fan_demo"):
        return
    st.session_state["_fan_lsw_sinh"] = sinh or ""                 # (v1.1.151) My team – sinhronizācijas statuss kartītē
    L, i = fan_ligas()
    if not L or fan_liga_tuksa(L[i] if i < len(L) else {}):
        return
    _fan_lsw_fragments()


@st.fragment
def _fan_lsw_fragments():
    """(v1.1.143) Pārslēgs kā fragments: izvēlnes atvēršana pārzīmē tikai šo daļu; pēc līgas izvēles – visas lapas pārrēķins."""
    if st.session_state.pop("_fan_lsw_full", False):
        st.rerun()
    fan_live_nospiests("lsw", [fan_iest()])                       # (v1.1.165) spēļu laikā rezultāts atjaunojas pats (tiesraide.py)
    e = _html.escape
    L, i = fan_ligas()
    if not L or i >= len(L):
        return
    der = [k for k, sn in enumerate(L) if k == i or not fan_liga_tuksa(sn)] if fan_vairakas_ligas() else [i]
    nos, apr = _fan_akt_apraksts(fan_iest())
    zt, zk = fan_platformas_zime(fan_iest())
    bult = ('<span class="fn-lsw-c"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" '
            'stroke-linejoin="round"><path d="m6 9 6 6 6-6"/></svg></span>') if len(der) > 1 else ""
    fan_live_zime("lsw", [fan_iest()])
    with st.container(key="fn_lsw"):
        st.markdown(f'<div class="fn-lsw-k fn-kk" style="--k:{fan_ligas_krasa(fan_iest(), i)}" data-akt="1"{fan_live_atr()}><span class="fn-pf {zk}">{e(zt)}</span><div class="fn-lsw-t"><b>{e(nos)}</b>'
                    f'<small>{apr}</small>' + (f'<small class="fn-lsw-s">{st.session_state["_fan_lsw_sinh"]}</small>' if st.session_state.get("_fan_lsw_sinh") else "")
                    + f'</div>{bult}</div>', unsafe_allow_html=True)
        if len(der) < 2:
            return
        try:                                                    # Streamlit ≥ 1.5x: stāvoklis atvērts / aizvērts (aizver pēc izvēles)
            pop = st.popover("Switch league", width="content", key=f"fn_lsw_pop{int(st.session_state.get('_fan_lsw_n') or 0)}", on_change="rerun")
        except TypeError:
            pop = st.popover("Switch league", width="content")
        with pop, st.container(key="fn_lsw_menu"):
            for k in der:
                sn = L[k]
                l_, t_ = fan_ligas_nos(sn)
                zt2, zk2 = fan_platformas_zime(sn)
                with st.container(key=f"fn_lsw_r{k}"):
                    st.markdown(f'<div class="fn-lsw-i{" on" if k == i else ""}" style="--k:{fan_ligas_krasa(sn, k)}"><span class="fn-lsw-kr"></span>'
                                f'<span class="fn-pf {zk2}">{e(zt2)}</span><div><b>{e(l_)}</b>'
                                f'<small>{e(t_ or "")}{" · " if t_ else ""}{e(FAN_PLATFORMAS.get(sn.get("avots"), "by hand"))}</small></div></div>', unsafe_allow_html=True)
                    st.button(f"Switch to {l_}", key=f"fn_lsw_o{k}", on_click=_fan_lsw_izv, args=(k,), disabled=k == i)


def _fan_ligas_punkti(kl, nokl):
    """(v1.1.160) Punkti tieši no pieslēgtās līgas (tātad arī pēc izmaiņām platformā), ja lietotājs tos nav mainījis pats; citādi None."""
    ie = fan_iest()
    if ie.get("pts_avots") != "espn" or ie.get("avots") not in FAN_PLATFORMAS or "fan_liga" not in globals():
        return None
    d = fan_liga()
    if not d or not (d.get("pts") or d.get("gpts")):
        return None
    return {k: float((d.get(kl) or {}).get(k) or 0.0) for k in nokl}


def fan_punkti():
    p = dict(FAN_PUNKTI_NOKL)
    p.update(_fan_ligas_punkti("pts", FAN_PUNKTI_NOKL) or {k: float(v) for k, v in (fan_iest().get("pts") or {}).items() if k in p})
    return p


def fan_gpunkti():
    p = dict(FAN_GPUNKTI_NOKL)
    p.update(_fan_ligas_punkti("gpts", FAN_GPUNKTI_NOKL) or {k: float(v) for k, v in (fan_iest().get("gpts") or {}).items() if k in p})
    return p


def _fan_pts_maina(k, vartsargs=False):
    p, gp = fan_punkti(), fan_gpunkti()                        # (v1.1.160) maina vienu vērtību – pārējās paliek, kādas tās ir tagad
    (gp if vartsargs else p)[k] = float(st.session_state.get(f"fan_{'gpts' if vartsargs else 'pts'}_{k}") or 0)
    fan_saglabat(pts=p, gpts=gp, pts_avots="custom")


def _fan_pts_lauki_notirit():
    for k in list(FAN_PUNKTI_NOKL) + list(FAN_GPUNKTI_NOKL):
        st.session_state.pop(f"fan_pts_{k}", None)
        st.session_state.pop(f"fan_gpts_{k}", None)


def _fan_pts_atjaunot(no_ligas=False):
    """Poga: līgas punkti (pieslēgtai līgai) vai ESPN standarts."""
    fan_saglabat(pts=dict(FAN_PUNKTI_NOKL), gpts=dict(FAN_GPUNKTI_NOKL), pts_avots="espn" if no_ligas else None)
    _fan_pts_lauki_notirit()


def fan_punktu_poga():
    """Poga "Scoring" (uznirstošais logs): punkti laukuma spēlētājiem un vārtsargiem. Der visām Fantasy lapām; saglabājas pārlūkā."""
    p, gp = fan_punkti(), fan_gpunkti()
    ie = fan_iest()
    avots = ie.get("pts_avots")
    kats = fan_kategorijas()
    espn_l = ie.get("avots") in FAN_PLATFORMAS and "fan_liga" in globals() and bool(fan_liga())
    if kats:                                                   # (v1.1.133) kategoriju līga
        with st.popover("Scoring · categories", icon=":material/scoreboard:"):
            if espn_l:
                st.markdown(f'<div class="fn-pop">Categories from your {_html.escape(fan_platformas_nos(ie.get("avots")))} league:</div>'
                            + '<div class="fn-kat-l">' + "".join(f'<span title="{_html.escape(FAN_KAT_NOS[k])}">{FAN_KAT[k]}</span>' for k in kats)
                            + '</div>', unsafe_allow_html=True)
                if (fan_liga() or {}).get("nezin_k"):
                    st.markdown(f'<div class="fn-pop" style="color: var(--d-dz)">{fan_liga()["nezin_k"]} of your league\'s categories are not '
                                'counted yet, so the projection leaves them out.</div>', unsafe_allow_html=True)
            else:
                _fan_kat_iestatijumi(kats)
        return
    nos = f"Scoring · {FAN_PLATFORMAS.get(ie.get('avots'), 'ESPN')} league" if avots == "espn" and espn_l else ("Scoring" if p == FAN_PUNKTI_NOKL and gp == FAN_GPUNKTI_NOKL else "Scoring · custom")
    with st.popover(nos, icon=":material/scoreboard:"):
        if not espn_l:
            _fan_kat_iestatijumi(None)
        pn_ = _html.escape(FAN_PLATFORMAS.get(ie.get("avots"), "ESPN"))
        st.markdown('<div class="fn-pop">'
                    + (f"Loaded from your {pn_} league; you can still change them." if avots == "espn" and espn_l else
                       ("You changed these – they no longer follow your league." if espn_l else
                        "Connect your ESPN league on the My team page to load its scoring automatically.")) + '</div>', unsafe_allow_html=True)
        c = st.columns(3)
        for i, k in enumerate(FAN_PUNKTI_NOKL):
            with c[i % 3]:
                st.number_input(FAN_PUNKTU_NOS[k], value=float(p[k]), step=0.1, format="%.1f", key=f"fan_pts_{k}",
                                on_change=_fan_pts_maina, args=(k,))
        st.markdown('<div class="fn-pop" style="margin-top:6px"><b>Goalies</b></div>', unsafe_allow_html=True)
        c = st.columns(3)
        for i, k in enumerate(FAN_GPUNKTI_NOKL):
            with c[i % 3]:
                st.number_input(FAN_GPUNKTU_NOS[k], value=float(gp[k]), step=0.1, format="%.1f", key=f"fan_gpts_{k}",
                                on_change=_fan_pts_maina, args=(k, True))
        if espn_l and avots != "espn" and ((fan_liga() or {}).get("pts") or (fan_liga() or {}).get("gpts")):
            st.button("Use my league's scoring", on_click=_fan_pts_atjaunot, args=(True,), key="fan_pts_liga", type="primary")      # (v1.1.160)
        elif not espn_l:
            st.button("Reset to ESPN default", on_click=_fan_pts_atjaunot, key="fan_pts_reset")


def _fan_tips_maina():
    v = st.session_state.get("fan_tips_l")
    if v is None:                                              # (v1.1.160) uzspiests uz jau izvēlētā – paliek, kā bija
        st.session_state["fan_tips_l"] = "Categories" if fan_kategorijas() else "Points"
        return
    fan_saglabat(tips_l="cat" if v == "Categories" else "pts", kat=fan_iest().get("kat") or list(FAN_KAT_NOKL))


def _fan_kat_maina():
    v = [k for k in FAN_KAT if k in (st.session_state.get("fan_kat_izv") or [])]
    fan_saglabat(kat=v or list(FAN_KAT_NOKL))


def _fan_kat_iestatijumi(kats):
    """Sastāvs ar roku: līgas veids (punkti / kategorijas) un kategoriju izvēle."""
    st.segmented_control("League type", ["Points", "Categories"], default="Categories" if kats else "Points", key="fan_tips_l",
                         on_change=_fan_tips_maina)
    if kats:
        st.session_state.setdefault("fan_kat_izv", list(kats))
        st.pills("Your league's categories", list(FAN_KAT), format_func=lambda k: FAN_KAT[k], selection_mode="multi", key="fan_kat_izv",
                 on_change=_fan_kat_maina)


def fan_filtri(apraksts):
    """Poga "Filters · …" (uznirstošais logs) – papildu filtri; uz telefona neaizņem pusi ekrāna."""
    return st.popover(apraksts, icon=":material/filter_list:")


# ---------------------------------------------------------------- dati
FAN_ADV_KOL = ("gp", "g", "a", "pts", "ppp", "sog", "hit", "blk", "shp", "pm", "pim", "fow", "gwg", "toi_gp", "sog60", "iff60", "icf60", "ixg60",
               "iscf60", "ihdcf60", "g_ixg", "toi5_gp", "cf60", "ca60", "xgf60", "xga60", "scf60", "sca60", "hdcf60", "hdca60", "cf_pct", "xgf_pct", "pdo")


@st.cache_data(show_spinner=False, max_entries=2)
def _fan_adv(versija):
    df = da.ielasit_tabulu("fantasy_advanced")
    if df is None or df.empty:
        return pd.DataFrame()
    df = df.copy()
    df["player_id"] = pd.to_numeric(df["player_id"], errors="coerce")
    df = df.dropna(subset=["player_id"])
    df["player_id"] = df["player_id"].astype(int)
    truk = [f"{p}_{k}" for p in FAN_PERIODI.values() for k in FAN_ADV_KOL if f"{p}_{k}" not in df.columns]
    if truk:                                                   # (v1.1.161) piem., jaunās sezonas 1. dienā maiņu datu (onice.csv) vēl nav
        df = pd.concat([df, pd.DataFrame(np.nan, index=df.index, columns=truk)], axis=1)
    # (v1.1.160) Fantasy pozīcija – kā ESPN (piem. Guentzel NHL datos ir C, ESPN – LW); ja ESPN to nezina, paliek NHL
    ep, atp = _fan_pozicijas(versija), {"C": "C", "LW": "L", "RW": "R", "D": "D"}
    df["pos"] = [atp.get((ep.get(p) or ("",))[0], v) for p, v in zip(df["player_id"], df["pos"])]
    return _fan_sezonas_sakums(versija, df)


# ---------------------------------------------------------------- (v1.1.161) sezonas sākums
# Pirms jaunās sezonas 1. spēles dati ir no pagājušās sezonas (sk. da.aktiva_mape); pirmajās dienās – tikai par tiem, kas jau spēlējuši
# (2026/27 pēc 1. dienas – 111 no 362 spēlētājiem ar ≥ 5 % rostered). Trūkstošos papildina no ESPN saraksta, prognoze – no pagājušās sezonas.
FAN_SAK_SPELES = 5           # kamēr komandai ir mazāk spēļu, spēlētāja "0 spēles" vēl neko nenozīmē


def fan_starpsezona():
    """(v1.1.161) Pagājušās sezonas dati vēl ir pēdējie: jaunās sezonas pirmā spēle nav aizvadīta."""
    try:
        return bool(SEZONA) and _fan_vienreiz("gaid_sez", lambda: da.gaidama_sezona(KAL)) > int(SEZONA)
    except Exception:
        return False


def _fan_sak_svars(versija):
    """(v1.1.161) Cik ļoti ticēt šīs sezonas līgas vidējiem: 0 – pirms 1. spēles, 1 – kopš komandas aizvadījušas 20 spēles; pārējais – pagājusī sezona."""
    return min(1.0, _fan_sezonas_speles(versija) / 20)


def _fan_bez_spelem_der(kom_sp, gp0, rost, trauma):
    """Vai spēlētāju, kas šosezon vēl nav spēlējis, rādīt: sākumā – kas spēlēja pērn vai ir ≥ 1 % līgu; vēlāk – tikai traumētos un plaši paņemtos."""
    if kom_sp < FAN_SAK_SPELES:
        return gp0 >= 10 or rost >= 1
    return rost >= 10 or (str(trauma) in FAN_NEVESELS and (rost >= 0.5 or gp0 >= 20))


def _fan_sezonas_sakums(versija, df):
    """Kolonnas iepr_gp (spēles pagājušajā sezonā) un kom_sp (komandas spēles šosezon) + rindas spēlētājiem, kas šosezon vēl nav spēlējuši."""
    es, aizv = _fan_espn(versija), _fan_kom_aizvaditas(versija)
    if fan_starpsezona() and not es.empty:                    # komandas un statusi – no ESPN; bez komandas (beidzis karjeru, nav līguma) – nost
        e_ = es.set_index("playerId").reindex(df["player_id"])
        der = e_["komanda"].isin(da.KOMANDAS).to_numpy()
        if der.sum() >= 100:
            df = df[der].copy()
            for k, c in (("team", "komanda"), ("status", "trauma"), ("rostered", "rostered")):
                df[k] = e_[c].to_numpy()[der]
    gp0 = fan_iepr_sezona()[0]
    gp0 = gp0["gp"] if not gp0.empty else pd.Series(dtype=float)
    jauni = []
    for r in (es.itertuples() if not es.empty and not fan_starpsezona() else []):
        if r.poz not in ("C", "LW", "RW", "D") or r.komanda not in da.KOMANDAS:
            continue
        jauni.append((int(r.playerId), str(r.vards), str(r.komanda), {"LW": "L", "RW": "R"}.get(r.poz, r.poz), _fan_proc(r.rostered) or 0.0, str(r.trauma)))
    ir = set(df["player_id"])
    jauni = [x for x in jauni if x[0] not in ir and _fan_bez_spelem_der(aizv.get(x[2], 0), float(gp0.get(x[0], 0.0)), x[4], x[5])]
    if jauni:
        n = pd.DataFrame({"player_id": [x[0] for x in jauni], "name": [x[1] for x in jauni], "team": [x[2] for x in jauni], "pos": [x[3] for x in jauni],
                          "rostered": [x[4] for x in jauni], "status": [x[5] for x in jauni]})
        for k in ("gp", "g", "a", "pts", "ppp", "sog", "hit", "blk", "shp", "pm", "pim", "fow", "gwg"):
            if f"s_{k}" in df.columns:
                n[f"s_{k}"] = 0
        if "stats_through" in df.columns:
            n["stats_through"] = df["stats_through"].iloc[0]
        for c in df.columns.difference(n.columns):
            n[c] = pd.Series(np.nan, index=n.index, dtype=df[c].dtype if df[c].dtype.kind == "f" else "float64")
        df = pd.concat([df, n[list(df.columns)]], ignore_index=True)
    df["iepr_gp"] = df["player_id"].map(gp0).fillna(0.0).astype(float)
    df["kom_sp"] = df["team"].map(lambda k: aizv.get(str(k), 0)).astype(int)
    return df


def fan_pietiek(df, n):
    """(v1.1.161) Pietiek spēļu, lai spēlētāju ieteiktu: n šosezon (sākumā mazāk, sk. fan_slieksnis); kamēr viņa komanda aizvadījusi < 5 spēles –
    der arī 20+ spēles pagājušajā sezonā."""
    return (df["s_gp"] >= fan_slieksnis(n)) | ((df["kom_sp"] < FAN_SAK_SPELES) & (df["iepr_gp"] >= 20))


def fan_vg_pietiek(g, n):
    """(v1.1.161) Vārtsargam pietiek startu, lai viņu ieteiktu: n šosezon (sākumā mazāk); kamēr komandai < 5 spēles – der arī 20+ starti pagājušajā sezonā."""
    a = _fan_kom_aizvaditas(VERSIJA)
    agri = pd.Series([a.get(str(k), 0) < FAN_SAK_SPELES for k in g["team"]], index=g.index, dtype=bool)
    return (g["gs"] >= fan_slieksnis(n)) | (agri & (g["gs0"] >= 20))


@st.cache_data(show_spinner=False, max_entries=2)
def _fan_pozicijas(versija):
    """(v1.1.160) {NHL id: (galvenā pozīcija, visas pozīcijas, kurās ESPN ļauj likt …)} no fantasy_espn.csv (kolonnas poz un elig)."""
    es, der, out = _fan_espn(versija), ("C", "LW", "RW", "D", "G"), {}
    for r in (es.itertuples() if not es.empty else []):
        g = str(r.poz) if str(r.poz) in der else ""
        visas = [x for x in str(getattr(r, "elig", "") or "").split("/") if x in der]
        v = ([g] if g else []) + [x for x in visas if x != g]
        if v:
            out[int(r.playerId)] = tuple(v)
    return out


def fan_elig(pid, poz):
    """(v1.1.160) Vietas, kurās spēlētāju var likt: ESPN pozīcijas (arī vairākas, piem. C un LW), citādi – pēc dotās pozīcijas."""
    v = _fan_vienreiz("pozicijas", lambda: _fan_pozicijas(VERSIJA)).get(int(pid))
    return set().union(*(fan_elig_no_poz(x) for x in v)) if v else fan_elig_no_poz(poz)


@st.cache_data(show_spinner=False, max_entries=2)
def _fan_espn(versija):
    df = da.ielasit_tabulu("fantasy_espn")
    if df is None or df.empty:
        return pd.DataFrame()
    df = df.dropna(subset=["playerId"]).copy()
    df["playerId"] = df["playerId"].astype(int)
    return df.drop_duplicates("playerId")


# ---------------------------------------------------------------- (v1.1.133) kategoriju līgas (H2H categories / roto)
# Spēlētāja vērtība = katras līgas kategorijas devums uz spēli, salīdzinot ar vidējo rostered spēlētāju (1.0 = vidēji šajā kategorijā,
# robežās 0–3, lai retas kategorijas, piem. SHP, nepārspīlē). Summa pa kategorijām = "Value/G" – to lieto tāpat kā FP/G visur.
FAN_KAT = {"g": "G", "a": "A", "pts": "PTS", "pm": "+/-", "pim": "PIM", "ppp": "PPP", "shp": "SHP", "sog": "SOG", "hit": "HIT", "blk": "BLK",
           "gwg": "GWG", "fow": "FOW", "atoi": "ATOI",
           "w": "W", "so": "SO", "sv": "SV", "gaa": "GAA", "svp": "SV%"}
FAN_KAT_NOS = {"g": "Goals", "a": "Assists", "pts": "Points", "pm": "Plus / minus", "pim": "Penalty minutes", "ppp": "Power-play points",
               "shp": "Shorthanded points", "sog": "Shots on goal", "hit": "Hits", "blk": "Blocked shots", "gwg": "Game-winning goals",
               "fow": "Faceoffs won", "atoi": "Average time on ice", "w": "Wins", "so": "Shutouts",
               "sv": "Saves", "gaa": "Goals-against average", "svp": "Save %"}
FAN_KAT_VARTS = ("w", "so", "sv", "gaa", "svp")
FAN_KAT_NOKL = ["g", "a", "pm", "ppp", "sog", "hit", "w", "gaa", "svp", "so"]     # Yahoo standarta H2H kategorijas (pārbaudīts 16.12.2026)


def fan_ligas_kat(d):
    """Platformas līgas kategorijas (saraksts); punktu līgai – []."""
    if d.get("tips") and "POINT" not in str(d["tips"]).upper():
        return [k for k in (d.get("kat") or FAN_KAT_NOKL) if k in FAN_KAT] or list(FAN_KAT_NOKL)
    return []


def fan_kategorijas():
    """Kategoriju līgas kategorijas (saraksts) vai None (punktu līga). ESPN – no līgas iestatījumiem; ar roku – Scoring logā."""
    ie = fan_iest()
    if ie.get("avots") in FAN_PLATFORMAS and "fan_liga" in globals():
        d = fan_liga()
        return (fan_ligas_kat(d) if d else ie.get("kat_p")) or None      # (v1.1.160) platforma neatbild – pēc iepriekš zināmā
    if ie.get("tips_l") == "cat":
        return [k for k in (ie.get("kat") or FAN_KAT_NOKL) if k in FAN_KAT] or list(FAN_KAT_NOKL)
    return None


def fan_t(s):
    """Teksts kategoriju līgai: FP/G → Value/G utt. (punktu līgā – bez izmaiņām)."""
    if not fan_kategorijas():
        return s
    for a_, b_ in (("FP/G", "Value/G"), ("FP / start", "Value / start"), ("FP per start", "value per start"), ("Proj pts", "Proj value"),
                   ("Projected points", "Projected value"), ("proj pts", "proj value"), ("fantasy points", "category value"), ("ROS pts", "ROS value")):
        s = s.replace(a_, b_)
    return s


@st.cache_data(show_spinner=False, max_entries=2)
def _fan_sezonas_speles(versija):
    """(v1.1.160) Cik spēļu šosezon vidēji (mediāna) aizvadījusi komanda."""
    a = _fan_kom_aizvaditas(versija)
    return float(np.median(list(a.values()))) if a else 0.0


def fan_slieksnis(n):
    """(v1.1.160) Minimālais spēļu skaits: n, bet sezonas sākumā – ne vairāk kā puse no komandu aizvadītajām spēlēm (citādi pirmajās
    nedēļās nebūtu ne ieteikumu, ne kategoriju vērtības)."""
    return int(min(n, max(1, _fan_sezonas_speles(VERSIJA) // 2)))


@st.cache_data(show_spinner=False, max_entries=2)
def _fan_kat_baze(versija):
    """Vidējie rādītāji uz spēli (laukuma spēlētāji: 300 labākie ar 20+ GP) un uz startu (vārtsargi ar 10+ startiem)."""
    out = {}
    df = _fan_adv(versija)
    if not df.empty:
        gp = pd.to_numeric(df["s_gp"], errors="coerce")
        x = df[gp >= fan_slieksnis(20)].copy()
        gpx = pd.to_numeric(x["s_gp"], errors="coerce")
        x = x.assign(_r=pd.to_numeric(x["s_pts"], errors="coerce") / gpx).sort_values("_r", ascending=False).head(300)
        gpx = pd.to_numeric(x["s_gp"], errors="coerce")
        for k in ("g", "a", "pts", "pm", "pim", "ppp", "shp", "sog", "hit", "blk", "gwg", "fow"):
            if f"s_{k}" not in x.columns:
                continue
            v = pd.to_numeric(x.get(f"s_{k}"), errors="coerce") / gpx
            if k == "fow":                                     # (v1.1.134) iemetieni – tikai tie, kas tos ņem (centri)
                v = v[v > 1]
            out[k] = (float(v.mean()), float(v.std() or 1.0))
        v = pd.to_numeric(x.get("s_toi_gp"), errors="coerce")               # (v1.1.159) vidējais spēles laiks (minūtes)
        out["atoi"] = (float(v.mean()), float(v.std() or 1.0))
    w, ie_ = _fan_sak_svars(versija), fan_iepr_sezona()[0]
    if w < 1 and not ie_.empty:                                             # (v1.1.161) sezonas sākumā – galvenokārt pagājušās sezonas vidējie
        x = ie_[ie_["gp"] >= 20]
        x = x.assign(_r=x["pts"] / x["gp"]).sort_values("_r", ascending=False).head(300)
        for k in ("g", "a", "pts", "pim", "ppp", "shp", "sog", "hit", "blk", "fow"):
            if k not in x:
                continue
            v = x[k] / x["gp"]
            v = v[v > 1] if k == "fow" else v
            m1, s1 = out.get(k, (np.nan, np.nan))
            m0, s0 = float(v.mean()), float(v.std() or 1.0)
            out[k] = tuple(float(w * a_ + (1 - w) * b_) if np.isfinite(a_) else b_ for a_, b_ in ((m1, m0), (s1, s0))) if np.isfinite(m0) else out.get(k, (0.0, 1.0))
    g = _fan_vartsargi_bazi(versija)
    if not g.empty:
        x = g[(g["gs"] >= fan_slieksnis(10)) | ((w < 1) & (g["gs0"] >= 20))]
        if not x.empty:                                                    # (v1.1.160) likmes – jau sarauktas (sk. _fan_vartsargi_bazi)
            for k, v in (("w", x["l_w"]), ("so", x["l_so"]), ("sv", x["l_sv"]), ("gaa", x["l_ga"]), ("svp", x["l_svp"])):
                v = pd.to_numeric(v, errors="coerce")
                out[k] = (float(v.mean()), float(v.std() or 1.0))
    return {k: (m_, s_ if np.isfinite(s_) else 1.0) for k, (m_, s_) in out.items() if np.isfinite(m_)}      # (v1.1.161) bez datiem – kategoriju neskaita


def _fan_kat_devums(k, v, b):
    """Viena kategorija: vērtība uz spēli → devums (1.0 = vidēji), 0–3."""
    m, s = b.get(k, (0.0, 1.0))
    if k in ("pm", "gaa", "svp", "atoi"):
        d = 1 + ((m - v) if k == "gaa" else (v - m)) / (s or 1.0)
    else:
        d = v / m if m else 0
    return np.clip(d, 0, 3)


def fan_kat_vertiba_df(df, per, kats):
    """Laukuma spēlētāju Value/G periodam per (Series)."""
    b = _fan_kat_baze(VERSIJA)
    gp = pd.to_numeric(df.get(f"{per}_gp"), errors="coerce").replace(0, np.nan)
    s_ = 0
    for k in kats:
        if k in FAN_KAT_VARTS:
            continue
        v = (pd.to_numeric(df.get(f"{per}_toi_gp"), errors="coerce").fillna(0) if k == "atoi"
             else pd.to_numeric(df.get(f"{per}_{k}", 0), errors="coerce").fillna(0) / gp)
        s_ = s_ + _fan_kat_devums(k, v, b)
    return s_ if not isinstance(s_, int) else pd.Series(0.0, index=df.index)


def fan_kat_vartsarga(g, kats):
    """Vārtsarga Value / start (tikai līgas vārtsargu kategorijas)."""
    b = _fan_kat_baze(VERSIJA)
    vert = {"w": g["l_w"], "so": g["l_so"], "sv": g["l_sv"], "gaa": g["l_ga"], "svp": g["l_svp"]}
    return float(sum(_fan_kat_devums(k, float(vert[k]), b) for k in kats if k in FAN_KAT_VARTS and pd.notna(vert.get(k))))


def fan_kat_likmes(df=None):
    """Katra spēlētāja sagaidāmais uz spēli (laukuma) / startu (vārtsargi) pa kategorijām – mača prognozei. {pid: {k: v}}.
    (v1.1.160) Laukuma spēlētājiem – tās pašas likmes, no kurām rēķina FP/G (sk. _fan_likmes)."""
    per = fan_iest().get("fp_per") or "mix"
    return _fan_vienreiz(("lk", VERSIJA, per), lambda: _fan_kat_likmes(per))


def _fan_kat_likmes(per):
    out = {}
    lk = _fan_likmes(VERSIJA, per)
    if not lk.empty:
        for pid, r in zip(lk.index, lk.to_dict("records")):
            out[int(pid)] = r
    g = _fan_vartsargi_bazi(VERSIJA)
    for x in (g.to_dict("records") if not g.empty else []):
        out[int(x["pid"])] = {"w": x["l_w"], "so": x["l_so"], "sv": x["l_sv"], "ga": x["l_ga"], "sa": x["l_sv"] + x["l_ga"]}
    return out


# (v1.1.160) Sagaidāmais vienā spēlē ("mix", noklusējums). Pārbaudīts ar 3 sezonām – ko spēlētājs dara nākamajā nedēļā un nākamajās 6 nedēļās:
# pēdējo 30 dienu vidējais kļūdās par ~15 % vairāk, 14 dienu – par ~35 % vairāk nekā sezona ar mazu formas piedevu.
#   1) sezonas likme pievilkta pozīcijas vidējam ar svaru FAN_LK_K spēles (sitieniem un iemetieniem gandrīz nemaz – tie ir spēlētāja loma);
#   2) pēdējās 30 dienas – ar svaru spēles / (spēles + 40), t. i. aptuveni 20–25 %;
#   3) puse no vārtiem virs sagaidāmajiem (G − ixG, līgas līmenī izlīdzināts) ir veiksme, kas neatkārtosies;
#   4) pozīcijas vidējā vietā – paša spēlētāja pagājusī sezona (svars līdz FAN_IEPR_K = 30 spēlēm): pēc 1. nedēļas kļūda par ~40 % mazāka,
#      pēc 5 nedēļām par ~15 %, pēc 12 – par ~5 %.
FAN_LK_K = {"a": 8, "pm": 60, "ppp": 10, "gwg": 20, "sog": 4, "hit": 1, "fow": 0, "atoi": 2}      # pārējiem – FAN_MAZS_K; +/- gandrīz tikai nejaušība
FAN_FORMA_K = 40
FAN_VEIKSMES_DALA = 0.5
FAN_IEPR_K = 30
FAN_IEPR_KAT = ("g", "a", "pts", "pim", "ppp", "shp", "sog", "hit", "blk")      # +/- un spēles laiks no pagājušās sezonas neko nepasaka


def _fan_iepr_mape():
    """(v1.1.160) Pagājušās sezonas datu mape (sezonas/vesture/<sezona>) vai None."""
    try:
        m = da.VESTURES_MAPE / str(int(SEZONA) - 10001)
        return m if (m / "speletaji.csv").exists() else None
    except Exception:
        return None


@st.cache_data(show_spinner=False, max_entries=2)
def _fan_iepr_sezona(mape, laiks):
    """(v1.1.160) (laukuma spēlētāji, vārtsargi) pagājušajā regulārajā sezonā: summas pa kategorijām un gp; vārtsargiem – startu summas un gs."""
    from pathlib import Path
    m = Path(mape)
    rs = lambda d: d[(pd.to_numeric(d["game_id"], errors="coerce") // 10000) % 100 == 2]      # noqa: E731
    sp = rs(da.ielasit_tabulu("speletaji", m))
    sp = sp[sp["pozicija"] != "G"]
    g = sp.groupby("playerId")
    sk = lambda k: pd.to_numeric(sp[k], errors="coerce").fillna(0).groupby(sp["playerId"]).sum()      # noqa: E731
    out = pd.DataFrame({"gp": g["game_id"].nunique(), "g": sk("goals"), "a": sk("assists"), "pim": sk("pim"), "sog": sk("sog"), "hit": sk("hits"), "blk": sk("blockedShots")})
    out["pts"] = out["g"] + out["a"]
    out["aizs"] = (g["pozicija"].last() == "D").astype(float)
    out["atoi"] = pd.to_numeric(sp["toi"].map(da.toi_minutes), errors="coerce").fillna(0).groupby(sp["playerId"]).sum()      # minūtes kopā (kā citi – dala ar gp)
    fo = da.ielasit_tabulu("iemetieni", m)                                       # (v1.1.161) ja arhīvā ir
    if fo is not None and {"playerId", "fow", "game_id"} <= set(fo.columns):
        fo = rs(fo)
        out["fow"] = pd.to_numeric(fo["fow"], errors="coerce").fillna(0).groupby(pd.to_numeric(fo["playerId"], errors="coerce")).sum().reindex(out.index).fillna(0)
    va = da.ielasit_tabulu("varti", m)
    va = rs(va) if va is not None and not va.empty else None
    for sit, k in (("pp", "ppp"), ("sh", "shp")):
        if va is None:
            continue
        w = va[va["strength"].astype(str).str.lower() == sit]
        n = pd.concat([pd.to_numeric(w[c], errors="coerce") for c in ("scorer_id", "assist1_id", "assist2_id")]).dropna().astype(int).value_counts()
        out[k] = n.reindex(out.index).fillna(0)
    vg = da.ielasit_tabulu("vartsargi", m)
    vs = pd.DataFrame()
    if vg is not None and not vg.empty:
        v = _fan_vartsargu_tabula(rs(vg))
        v = v[v["st_"]]
        vs = v.groupby("playerId").agg(gs=("st_", "sum"), w=("w_", "sum"), so=("so_", "sum"), sv=("sv_", "sum"), ga=("ga_", "sum"), otl=("o_", "sum")).astype(float)
    return out.astype(float), vs


def fan_iepr_sezona():
    """(laukuma spēlētāji, vārtsargi) pagājušajā sezonā vai tukšas tabulas (kešatmiņa mainās tikai kopā ar failu)."""
    m = _fan_iepr_mape()
    if m is None:
        return pd.DataFrame(), pd.DataFrame()
    try:
        return _fan_vienreiz(("iepr", str(m)), lambda: _fan_iepr_sezona(str(m), os.path.getmtime(m / "speletaji.csv")))
    except Exception:
        return pd.DataFrame(), pd.DataFrame()


@st.cache_data(show_spinner=False, max_entries=8)
def _fan_likmes(versija, per="mix"):
    """Laukuma spēlētāju sagaidāmie rādītāji vienā spēlē: tabula {NHL id: g, a, pts, …, atoi}. per: "mix" (ieteicamais), "s" – sezona,
    "l30" / "l14" – tikai šis periods (ja tajā < 3 spēles vai sezonā maz spēļu – kopā ar sezonu)."""
    df = _fan_adv(versija)
    if df.empty:
        return pd.DataFrame()
    df = df.drop_duplicates("player_id").set_index("player_id")
    sk = lambda k: pd.to_numeric(df[k], errors="coerce").fillna(0.0) if k in df else pd.Series(0.0, index=df.index)      # noqa: E731
    gp = sk("s_gp")
    grupa = df["pos"].map(lambda x: "D" if x == "D" else "F")
    pietiek = gp >= fan_slieksnis(20)
    p2 = per if per in ("l30", "l14") else "l30"
    gp2 = sk(f"{p2}_gp")
    ie_ = fan_iepr_sezona()[0]
    gp0 = ie_["gp"].reindex(df.index).fillna(0.0) if not ie_.empty else pd.Series(0.0, index=df.index)
    w_ = _fan_sak_svars(versija)
    out = {}
    for k in ("g", "a", "pts", "pm", "pim", "ppp", "shp", "sog", "hit", "blk", "gwg", "fow", "atoi"):
        if k == "atoi":
            sez, ped = sk("s_toi_gp") * gp, sk(f"{p2}_toi_gp") * gp2
        else:
            sez, ped = sk(f"s_{k}"), sk(f"{p2}_{k}")
        likme = (sez / gp.where(gp > 0))
        vid = grupa.map(likme[pietiek].groupby(grupa[pietiek]).median()).fillna(likme.median() if likme.notna().any() else 0.0).fillna(0.0)
        if w_ < 1 and k in ie_ and not ie_.empty:                              # (v1.1.161) sezonas sākumā pozīcijas vidējais – no pagājušās sezonas
            r0 = ie_[ie_["gp"] >= 20]
            vid = vid * w_ + (1 - w_) * grupa.map((r0[k] / r0["gp"]).groupby(r0["aizs"].map({1.0: "D", 0.0: "F"})).median()).fillna(vid)
        kk = FAN_LK_K.get(k, FAN_MAZS_K)
        if k in FAN_IEPR_KAT and k in ie_ and not ie_.empty:                    # sākumpunkts – pagājusī sezona (pievilkta vidējam), ja viņš tajā spēlēja
            dala = (gp0 / 40).clip(upper=1.0)
            iepr = (ie_[k].reindex(df.index).fillna(0.0) + vid * 10) / (gp0 + 10)
            k1 = FAN_IEPR_K * dala
            vid, kk = (iepr * k1 + vid * kk * (1 - dala)) / (k1 + kk * (1 - dala)).where(k1 + kk * (1 - dala) > 0, 1.0), k1 + kk * (1 - dala)
        elif k in ("fow", "atoi") and k in ie_ and not ie_.empty:               # (v1.1.161) iemetieni un spēles laiks – pagājusī sezona tikai pašā sākumā
            n_ = 20 if k == "fow" else 5
            k0 = n_ * (1 - gp / n_).clip(lower=0) * (gp0 / 40).clip(upper=1.0)
            vid = (ie_[k].reindex(df.index).fillna(0.0) / gp0.where(gp0 > 0)).fillna(0.0) * k0 + vid * kk
            kk = k0 + kk
            vid = vid / kk.where(kk > 0, 1.0)
        s_ = (sez + vid * kk) / (gp + kk).where(gp + kk > 0, 1.0)
        if per == "mix":
            v = (ped + s_ * FAN_FORMA_K) / (gp2 + FAN_FORMA_K)
        elif per == "s":
            v = s_.where(gp < 40, likme)
        else:
            v = (ped / gp2.where(gp2 > 0)).where(gp2 >= 3, s_)
            v = v.where(gp >= 20, (v * gp + s_ * FAN_MAZS_K) / (gp + FAN_MAZS_K))
        out[k] = v.fillna(s_)
    if per == "mix":
        ixg = sk("s_ixg60") * sk("s_toi_gp") * gp / 60
        ixg = ixg * (sk("s_g").sum() / ixg.sum() if ixg.sum() > 0 else 1.0)          # līgas līmenis (ixG bez vārtiem tukšos vārtos)
        veiksme = (FAN_VEIKSMES_DALA * (sk("s_g") - ixg) / gp.where(gp > 0)).where(gp >= 5, 0.0).fillna(0.0)
        out["g"] = (out["g"] - veiksme).clip(lower=0.0)
        out["pts"] = out["g"] + out["a"]
    return pd.DataFrame(out)


# (v1.1.160) Vienas spēles izkliede: skaitāmajiem rādītājiem dispersija = FAN_PHI × vidējais (sodiem un +/- – lielāka), FAN_KOR – savstarpējā
# saistība vienā spēlē (vārti dod arī PPP, +/-, metienus). Izmērīts 2024/25–2026/27 sezonā; vajag uzvaras iespējai ar jebkuru punktu sistēmu.
FAN_PHI = {"g": 1.0, "a": 1.0, "pts": 1.0, "ppp": 1.0, "shp": 1.0, "gwg": 1.0, "sog": 1.1, "hit": 1.15, "blk": 1.1, "pim": 4.0, "fow": 1.4}
FAN_PM_DISP, FAN_TOI_DISP = 1.4, 6.0                       # +/- un spēles laika (min) dispersija vienā spēlē
FAN_KOR = {("g", "pts"): .60, ("g", "pm"): .30, ("g", "ppp"): .25, ("g", "shp"): .12, ("g", "sog"): .31, ("g", "gwg"): .41, ("a", "pts"): .79,
           ("a", "pm"): .36, ("a", "ppp"): .37, ("a", "shp"): .10, ("pts", "pm"): .46, ("pts", "ppp"): .45, ("pts", "shp"): .15, ("pts", "sog"): .21,
           ("pts", "gwg"): .25, ("pm", "sog"): .09, ("pm", "gwg"): .17, ("pm", "shp"): .08, ("ppp", "sog"): .10, ("ppp", "gwg"): .10,
           ("sog", "gwg"): .12, ("sog", "atoi"): .17, ("blk", "atoi"): .13, ("hit", "atoi"): .09, ("fow", "atoi"): .13,
           ("w", "gaa"): .55, ("w", "svp"): .50, ("w", "so"): .24, ("w", "sv"): .35, ("gaa", "svp"): .90, ("gaa", "so"): .42, ("svp", "so"): .38,
           ("sv", "svp"): .25}                             # vārtsargu kategorijām "labāk" virzienā (GAA – mazāk)
FAN_VARTS_KOV = {("w", "w"): .250, ("ga", "ga"): 2.343, ("sv", "sv"): 53.46, ("so", "so"): .049, ("otl", "otl"): .096, ("w", "ga"): -.419, ("w", "sv"): .631,
                 ("w", "so"): .026, ("w", "otl"): -.053, ("ga", "sv"): -1.009, ("ga", "so"): -.143, ("ga", "otl"): .055, ("sv", "so"): .084,
                 ("sv", "otl"): .230, ("so", "otl"): -.005}      # viena vārtsarga starta kovariācijas


def fan_kor(a, b):
    return 1.0 if a == b else FAN_KOR.get((a, b), FAN_KOR.get((b, a), 0.0))


def _fan_speles_disp(lk, p):
    """(v1.1.160) FP dispersija vienā spēlē katram laukuma spēlētājam (no sagaidāmajām likmēm lk un punktu sistēmas p)."""
    kk = [k for k, v in p.items() if v and k in lk]
    sd = {k: p[k] * (np.sqrt(FAN_PM_DISP) if k == "pm" else np.sqrt(lk[k].clip(lower=0.01) * FAN_PHI.get(k, 1.0))) for k in kk}
    out = pd.Series(0.0, index=lk.index)
    for a in kk:
        for b in kk:
            out = out + sd[a] * sd[b] * fan_kor(a, b)
    return out.clip(lower=0.0)


def fan_vartsarga_disp():
    """(v1.1.160) Vārtsarga FP dispersija vienā startā ar lietotāja punktu sistēmu (kategoriju līgā – vērtības vienībās aptuveni)."""
    if fan_kategorijas():
        return 2.0
    gp = fan_gpunkti()
    return max(0.1, sum(gp[a] * gp[b] * v * (1 if a == b else 2) for (a, b), v in FAN_VARTS_KOV.items()))


def fan_speletaji():
    """Laukuma spēlētāji ar FP/G pēc lietotāja punktu sistēmas: {s,l30,l14}_fp – perioda vidējais; fpx – sagaidāmais FP/G (ar to rēķina visas
    prognozes; periods – Team settings, noklusējums "mix"), s_var – tā dispersija; ixG, Δ7d, šīs nedēļas spēles (wk), statuss.
    (v1.1.160) Vienā izpildē rēķina vienreiz katrai punktu sistēmai; rezultātu nedrīkst mainīt uz vietas."""
    p, kats, ned = fan_punkti(), fan_kategorijas(), fan_nedela(0)
    per = fan_iest().get("fp_per") or "mix"
    saku = frozenset(fan_sakusas()[0])
    return _fan_vienreiz(("sp", VERSIJA, per, tuple(p.items()), tuple(kats or ()), ned["sodien"], saku), lambda: _fan_speletaji(p, kats, ned, saku, per))


def fan_vert_no_likmem(lk, p, kats):
    """(v1.1.160) Sagaidāmās likmes → FP/G (punktu līga) vai Value/G (kategoriju līga)."""
    if kats:
        b = _fan_kat_baze(VERSIJA)
        kk = [k for k in kats if k not in FAN_KAT_VARTS and k in lk]
        return sum((pd.Series(_fan_kat_devums(k, lk[k], b), index=lk.index) for k in kk), pd.Series(0.0, index=lk.index))
    return sum((lk[k] * v for k, v in p.items() if v and k in lk), pd.Series(0.0, index=lk.index))


def _fan_speletaji(p, kats, ned, saku, progn_per):
    df = _fan_adv(VERSIJA)
    if df.empty:
        return df
    jauns = {}
    for per in FAN_PERIODI.values():
        gp = pd.to_numeric(df.get(f"{per}_gp"), errors="coerce").replace(0, np.nan)
        if kats:
            jauns[f"{per}_fp"] = fan_kat_vertiba_df(df, per, kats).where(gp.notna())
        else:
            s_ = sum(pd.to_numeric(df.get(f"{per}_{k}", 0), errors="coerce").fillna(0) * v for k, v in p.items() if v)
            jauns[f"{per}_fp"] = (s_ / gp) if not isinstance(s_, int) else 0.0
        jauns[f"{per}_ixg"] = pd.to_numeric(df.get(f"{per}_ixg60"), errors="coerce") * pd.to_numeric(df.get(f"{per}_toi_gp"), errors="coerce") * gp.fillna(0) / 60
    lk = _fan_likmes(VERSIJA, progn_per)
    jauns["fpx"] = df["player_id"].map(fan_vert_no_likmem(lk, p, kats)).fillna(0.0)
    jauns["s_var"] = df["player_id"].map(_fan_speles_disp(lk, p)).fillna(0.0) if not kats else 1.0
    df = pd.concat([df, pd.DataFrame(jauns, index=df.index)], axis=1)
    df["delta7"] = pd.to_numeric(df["rostered_7d"], errors="coerce")          # fantasy_adv.py: rostered_7d = izmaiņa 7 dienās (procentpunkti)
    # (v1.1.160) šīs nedēļas atlikušās spēles, kurās viņš vēl var palīdzēt (šovakar jau sākusies spēle vairs neskaitās)
    atl = {t: [d for d in ned["atlikusas"] if d in kd and not (d == ned["sodien"] and t in saku)] for t, kd in ned["kom"].items()}
    df["wk"] = df["team"].map(lambda t: len(atl.get(t, ())))
    df["wk_viegl"] = df["team"].map(lambda t: sum(1 for d in atl.get(t, ()) if d in ned["vieglas"]))
    df["vesels"] = ~df["status"].isin(["INJURY_RESERVE", "OUT", "SUSPENSION"])
    return df


def fan_sodien():
    """Spēļu diena (ET datums). (v1.1.168) Pēc pusnakts ET vēl iepriekšējā diena, kamēr nav beigusies tās pēdējā spēle (rietumkrasta vakaros līdz ~1:45 ET) –
    citādi lapa jau rādītu nākamo dienu ar 0 spēlēm, kaut spēles vēl notiek."""
    return _fan_vienreiz(("sodien",), _fan_sodien)


def _fan_sodien():
    tg = pd.Timestamp.now(tz="UTC")
    et = tg.tz_convert(FAN_ET)
    d = et.date()
    if et.hour < 5:
        v = d - datetime.timedelta(days=1)
        try:
            sk = _fan_sodien_sakumi(VERSIJA, v)                       # mana_komanda.py: {komanda: sākums UTC}
            raw = RAW_VISS if "RAW_VISS" in globals() else RAW
            if raw is not None and not raw.empty and "datums" in raw:  # spēles, kuru rezultāts jau ir datos, ir beigušās
                x = raw[pd.to_datetime(raw["datums"], errors="coerce").dt.date == v]
                beig = set(x["home_team"].astype(str)) | set(x["away_team"].astype(str))
                sk = {k: t for k, t in sk.items() if k not in beig}
            tb = fan_nhl_tablo(v) if sk else {}                        # tiesraide.py: kura spēle vēl notiek; nav pieejams – pēc pulksteņa
            if any(tb[k]["st"] in ("pre", "in") if k in tb else tg - t < FAN_SPELE_BEIG for k, t in sk.items()):
                return v
        except Exception:
            pass
    return d


def _fan_kal_rs():
    """(v1.1.161) Kalendāra regulārās sezonas spēles (kalendārā tips ir "RS" / "PO")."""
    if KAL is None or KAL.empty or "speles_tips" not in KAL.columns:
        return KAL
    return KAL[KAL["speles_tips"].astype(str).isin([da.TIPS_RS, "2", "2.0"])]


@st.cache_data(show_spinner=False, ttl=900, max_entries=60)
def _fan_spelu_saraksts(versija, no, lidz):
    """Regulārās sezonas spēles [no; lidz] pēc NHL datuma: aizvadītās (speles.csv) + nākamās (nhl_kalendars.csv). [(datums, mājas, viesi)].
    (v1.1.161) Bez izslēgšanas spēlēm – fantasy līgas beidzas līdz ar regulāro sezonu."""
    out = {}
    raw = RAW_VISS if "RAW_VISS" in globals() else RAW
    if raw is not None and not raw.empty and {"datums", "home_team", "away_team"} <= set(raw.columns):
        r = (raw[raw["tips"] == da.TIPS_RS] if "tips" in raw.columns else raw)[["datums", "game_id", "home_team", "away_team"]].copy()
        r["d"] = pd.to_datetime(r["datums"], errors="coerce").dt.date
        for x in r[(r["d"] >= no) & (r["d"] <= lidz)].itertuples():
            out[int(x.game_id)] = (x.d, str(x.home_team), str(x.away_team))
    kal = _fan_kal_rs()
    if kal is not None and not kal.empty:
        k = kal[["datums", "game_id", "majas_komanda", "viesu_komanda"]].copy()
        k["d"] = pd.to_datetime(k["datums"], errors="coerce").dt.date
        for x in k[(k["d"] >= no) & (k["d"] <= lidz)].itertuples():
            out.setdefault(int(x.game_id), (x.d, str(x.majas_komanda), str(x.viesu_komanda)))
    return list(out.values())


def fan_pirmdiena():
    """(v1.1.161) Pašreizējās fantasy nedēļas pirmdiena; pirms sezonas – 1. spēļu nedēļas (plāno sezonas atklāšanu, nevis tukšu nedēļu)."""
    sod = fan_sodien()

    def _pirmd():
        p = sod - datetime.timedelta(days=sod.weekday())
        p0 = _fan_sezonas_pirmdiena() if fan_starpsezona() else None
        return max(p, p0) if p0 else p
    return _fan_vienreiz(("pirmd", VERSIJA, sod), _pirmd)


def fan_nedela(nobide=0, logs=None):
    """Fantasy nedēļa (P–Sv, ET datums): dienas, spēļu skaits dienā, komanda → {datums: (pretinieks, mājās?)}, vieglās naktis, atlikušās dienas.
    (v1.1.160) logs = (pirmā, pēdējā diena) – cits garums (mačs, kas ilgst divas nedēļas); b2b – {(komanda, diena)} otrā diena pēc kārtas."""
    sod = fan_sodien()
    if logs:
        no, lidz = logs
    else:
        no = fan_pirmdiena() + datetime.timedelta(weeks=nobide)
        lidz = no + datetime.timedelta(days=6)
    return _fan_vienreiz(("ned", VERSIJA, sod, no, lidz, nobide, bool(logs)), lambda: _fan_nedela(sod, no, lidz, nobide, logs))


def _fan_nedela(sod, no, lidz, nobide, logs):
    dienas = [no + datetime.timedelta(days=i) for i in range((lidz - no).days + 1)]
    sp = _fan_spelu_saraksts(VERSIJA, dienas[0] - datetime.timedelta(days=1), dienas[-1])
    sk = {d: 0 for d in dienas}
    kom, visas = {}, {}
    for d, m, v in sp:
        visas.setdefault(m, set()).add(d)
        visas.setdefault(v, set()).add(d)
        if d < dienas[0]:                                  # (v1.1.160) svētdiena pirms nedēļas – tikai B2B noteikšanai
            continue
        sk[d] = sk.get(d, 0) + 1
        kom.setdefault(m, {})[d] = (v, True)
        kom.setdefault(v, {})[d] = (m, False)
    return {"dienas": dienas, "sk": sk, "kom": kom, "vieglas": {d for d in dienas if 0 < sk[d] <= FAN_VIEGLA_NAKTS},
            "atlikusas": [d for d in dienas if d >= sod], "sodien": sod, "nobide": nobide, "logs": logs,
            "b2b": {(k, d) for k, dd in visas.items() for d in dd if d - datetime.timedelta(days=1) in dd}}


@st.cache_data(show_spinner=False, max_entries=2)
def _fan_kom_stiprums(versija):
    """Komanda → (vārti par spēli, ielaistie par spēli, vieta pēc ielaistajiem 1 = ielaiž visvairāk, vieta pēc gūtajiem 1 = gūst vismazāk)."""
    raw = RAW_VISS if "RAW_VISS" in globals() else RAW
    if raw is None or raw.empty:
        return {}
    r = raw.copy()
    if "tips" in r.columns and (r["tips"] == da.TIPS_RS).any():
        r = r[r["tips"] == da.TIPS_RS]                     # tikai regulārā sezona
    rindas = []
    for x in r.itertuples():
        try:
            rindas.append((x.home_team, float(x.home_total), float(x.away_total)))
            rindas.append((x.away_team, float(x.away_total), float(x.home_total)))
        except Exception:
            continue
    t = pd.DataFrame(rindas, columns=["k", "gf", "ga"]).groupby("k").agg(gf=("gf", "mean"), ga=("ga", "mean"), n=("gf", "size"))
    w, m = _fan_sak_svars(versija), _fan_iepr_mape()
    if w < 1 and m is not None:                              # (v1.1.161) pirmajās 20 spēlēs – kopā ar pagājušo sezonu (sākumā tikai tā)
        p_ = da.ielasit_speles(m)
        p_ = p_[p_["tips"] == da.TIPS_RS] if p_ is not None else None
        if p_ is not None and len(p_):
            t0 = pd.concat([p_.rename(columns={"home_team": "k", "home_total": "gf", "away_total": "ga"})[["k", "gf", "ga"]],
                            p_.rename(columns={"away_team": "k", "away_total": "gf", "home_total": "ga"})[["k", "gf", "ga"]]]).groupby("k").mean()
            t = t.reindex(t.index.union(t0.index))
            n_, k_ = t["n"].fillna(0), 20 * (1 - w)
            for c in ("gf", "ga"):
                t[c] = (t[c].fillna(0) * n_ + t0[c].reindex(t.index).fillna(t0[c].mean()) * k_) / (n_ + k_)
    t["ga_r"] = t["ga"].rank(ascending=False, method="min")
    t["gf_r"] = t["gf"].rank(ascending=True, method="min")
    return {k: (round(v.gf, 2), round(v.ga, 2), int(v.ga_r), int(v.gf_r)) for k, v in t.iterrows()}


def fan_pretinieka_klase(pret, vartsargam=False):
    """Zaļš – viegls pretinieks (ielaiž daudz; vārtsargam – gūst maz), sarkans – grūts; vidējie – bez krāsas."""
    s_ = _fan_vienreiz("kom_stipr", lambda: _fan_kom_stiprums(_statistikas_v())).get(pret)
    if not s_:
        return ""
    r = s_[3] if vartsargam else s_[2]
    return "z" if r <= 10 else ("s" if r >= 23 else "")


FAN_VARTS_K = 20         # (v1.1.160) vārtsarga starti ir ļoti nejauši: rādītājus uz startu pievelk līgas vidējam ar svaru 20 starti
#                          (pārbaudīts ar 4 sezonām: nākamo 5 startu kļūda par ~25 % mazāka nekā ar tīro vidējo)
FAN_NEVESELS = ("OUT", "INJURY_RESERVE", "SUSPENSION")


def _fan_vartsargu_tabula(vg):
    """vartsargi.csv ar palīgkolonnām: tm_ minūtes, sp spēlēja, st_ sāka, sv_ / sa_ / ga_, w_ / o_, so_ (sausā spēle – sāka un nostāvēja viens)."""
    rs = (pd.to_numeric(vg["game_id"], errors="coerce") // 10000) % 100 == 2      # (v1.1.161) tikai regulārā sezona (kā fantasy līgās)
    vg = (vg[rs] if rs.any() else vg).copy()
    vg["tm_"] = pd.to_numeric(vg["toi"].map(da.toi_minutes), errors="coerce").fillna(0)
    vg["sp"] = vg["tm_"] > 0
    vg["sv_"] = pd.to_numeric(vg["saves"], errors="coerce").fillna(0)
    vg["sa_"] = pd.to_numeric(vg["shotsAgainst"], errors="coerce").fillna(0)
    vg["ga_"] = pd.to_numeric(vg["goalsAgainst"], errors="coerce").fillna(0)
    vg["st_"] = vg["starter"].astype(str).str.lower().isin(["true", "1"])
    vg["w_"], vg["o_"] = vg["decision"].astype(str) == "W", vg["decision"].astype(str) == "O"
    vg["so_"] = vg["st_"] & (vg["ga_"] == 0) & (vg.groupby(["game_id", "team"])["sp"].transform("sum") == 1)
    return vg.sort_values(["datums", "game_id"])


def _fan_jaunaka_komanda(kom, bijusas, ped, espn_kom, espn_dat):
    """(v1.1.160) Komanda pēc maiņas: ESPN komanda, ja tā ir jaunāka par pēdējo spēli un viņš tajā šosezon vēl nav bijis."""
    der = isinstance(espn_kom, str) and espn_kom and espn_kom != kom and espn_kom not in bijusas and str(espn_dat) >= str(ped)
    return espn_kom if der else kom


def _fan_vartsargi_bazi(versija=None):
    """(v1.1.162) Pārrēķina tikai, kad mainās spēles, ESPN saraksts vai kalendārs – paziņotie sākuma vārtsargi (ieraksts ik pusstundu) to neietekmē."""
    return _fan_vartsargi_bazi_kess((_statistikas_v(), _faila_v("fantasy_espn"), _kalendara_v()))


@st.cache_data(show_spinner=False, ttl=900, max_entries=2)
def _fan_vartsargi_bazi_kess(versija):
    """Vārtsargi šosezon: starti, SV %, GAA, komanda, startu daļa komandas pēdējās 10 spēlēs, ESPN rostered %, trauma.
    w, so, svn, gan, otl – tikai no startiem (uz startu rēķina fantasy punktus); w_vis – visas uzvaras; l_* – sagaidāmais vienā startā
    (v1.1.160: pievilkts līgas vidējam, FAN_VARTS_K)."""
    vg = da.ielasit_tabulu("vartsargi")
    if vg is None or vg.empty:
        return pd.DataFrame()
    vg = _fan_vartsargu_tabula(vg)
    ped10 = {k: list(g["game_id"].drop_duplicates())[-10:] for k, g in vg.groupby("team")}
    es = _fan_espn(VERSIJA)
    esg = es[es["poz"] == "G"].set_index("playerId") if not es.empty else pd.DataFrame()
    kol = {"w": "w_", "so": "so_", "sv": "sv_", "ga": "ga_", "otl": "o_"}
    starti = vg[vg["st_"]]
    iepr = fan_iepr_sezona()[1]
    vid = {k: float(starti[c].mean()) if len(starti) else 0.0 for k, c in kol.items()}
    w_, aizv, starp = _fan_sak_svars(VERSIJA), _fan_kom_aizvaditas(VERSIJA), fan_starpsezona()
    if w_ < 1 and not iepr.empty and iepr["gs"].sum() > 0:                  # (v1.1.161) sezonas sākumā līgas vidējais – galvenokārt no pagājušās sezonas
        vid = {k: w_ * v + (1 - w_) * float(iepr[k].sum() / iepr["gs"].sum()) for k, v in vid.items()}
    rows = []
    for pid, g0 in vg.groupby("playerId"):
        g = g0[g0["sp"]]
        if g.empty:
            continue
        r_e = esg.loc[int(pid)] if not esg.empty and int(pid) in esg.index else {}
        t = _fan_jaunaka_komanda(str(g0.iloc[-1]["team"]), set(g0["team"].astype(str)), g0.iloc[-1]["datums"], r_e.get("komanda"), r_e.get("datums"))
        if starp and not esg.empty:                                        # (v1.1.161) starp sezonām – komanda no ESPN; bez komandas – nost
            t = str(r_e.get("komanda"))
            if t not in da.KOMANDAS:
                continue
        s_, sa, tm = g[g["st_"]], g["sa_"].sum(), g["tm_"].sum()
        gs, p10 = len(s_), ped10.get(t, [])
        # sagaidāmais vienā startā: šī sezona + līgas vidējais (20 starti) + viņa pagājusī sezona (līdz 20 startiem)
        gs0 = float(iepr["gs"].get(int(pid), 0.0)) if not iepr.empty else 0.0
        k0 = 20.0 * min(1.0, gs0 / 20)
        lik = {f"l_{k}": (float(s_[c].sum()) + FAN_VARTS_K * vid[k] + (k0 * (float(iepr[k].get(int(pid), 0.0)) + 30 * vid[k]) / (gs0 + 30) if k0 else 0.0))
               / (gs + FAN_VARTS_K + k0) for k, c in kol.items()}
        rows.append({"pid": int(pid), "name": str(g0.iloc[-1]["vards"]), "team": t, "gs": gs, "gs0": gs0, "gp": int(g["game_id"].nunique()),
                     "w": int(s_["w_"].sum()), "w_vis": int(g["w_"].sum()), "sv": (g["sv_"].sum() / sa) if sa else np.nan,
                     "gaa": g["ga_"].sum() * 60 / tm if tm else np.nan, "so": int(g["so_"].sum()),
                     "svn": float(s_["sv_"].sum()), "gan": float(s_["ga_"].sum()), "otl": int(s_["o_"].sum()),
                     "dala": int(s_["game_id"].isin(p10).sum()) / len(p10) if p10 else 0.0,
                     **lik, "l_svp": lik["l_sv"] / max(1e-9, lik["l_sv"] + lik["l_ga"]),
                     "rost": float(pd.to_numeric(r_e.get("rostered", np.nan), errors="coerce")),
                     "trauma": str(r_e.get("trauma") or "ACTIVE") if str(r_e.get("trauma")) != "nan" else "ACTIVE"})
    ir = {r["pid"] for r in rows}
    for pid, r_e in (esg.iterrows() if not esg.empty and not starp else []):    # (v1.1.161) šosezon vēl nav spēlējuši (sk. _fan_sezonas_sakums)
        t, gs0, rost = str(r_e.get("komanda")), float(iepr["gs"].get(int(pid), 0.0)) if not iepr.empty else 0.0, _fan_proc(r_e.get("rostered")) or 0.0
        if int(pid) in ir or t not in da.KOMANDAS or not _fan_bez_spelem_der(aizv.get(t, 0), gs0, rost, r_e.get("trauma")):
            continue
        k0 = 20.0 * min(1.0, gs0 / 20)
        lik = {f"l_{k}": (FAN_VARTS_K * vid[k] + (k0 * (float(iepr[k].get(int(pid), 0.0)) + 30 * vid[k]) / (gs0 + 30) if k0 else 0.0)) / (FAN_VARTS_K + k0)
               for k in kol}
        rows.append({"pid": int(pid), "name": str(r_e["vards"]), "team": t, "gs": 0, "gs0": gs0, "gp": 0, "w": 0, "w_vis": 0, "sv": np.nan, "gaa": np.nan, "so": 0,
                     "svn": 0.0, "gan": 0.0, "otl": 0, "dala": min(0.8, gs0 / 82) if not aizv.get(t) else 0.0, **lik,
                     "l_svp": lik["l_sv"] / max(1e-9, lik["l_sv"] + lik["l_ga"]), "rost": rost,
                     "trauma": str(r_e.get("trauma") or "ACTIVE") if str(r_e.get("trauma")) != "nan" else "ACTIVE"})
    return pd.DataFrame(rows)


@st.cache_data(show_spinner=False, ttl=900, max_entries=2)
def _fan_sakuma_vartsargi(versija):
    """(datums ET, komanda) → (vārtsargs, statuss) no Daily Faceoff (vartsargi_sakuma.csv)."""
    s = da.ielasit_tabulu("vartsargi_sakuma")
    if s is None or s.empty:
        return {}
    out = {}
    kan = _fan_vartsargu_vardi(versija)                       # (v1.1.159) "Leevi Merilainen" → "Leevi Meriläinen", kā mūsu datos
    for x in s.itertuples():
        try:
            out[(pd.to_datetime(x.datums_et).date(), str(x.komanda))] = (kan.get(fan_vards_norm(x.vartsargs), str(x.vartsargs)), str(x.statuss))
        except Exception:
            continue
    return out


def fan_vards_norm(v):
    """Vārds salīdzināšanai: bez diakritikas zīmēm un lielajiem burtiem."""
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFKD", str(v)) if not unicodedata.combining(c)).lower().replace("-", " ").strip()


@st.cache_data(show_spinner=False, ttl=900, max_entries=2)
def _fan_vartsargu_vardi(versija):
    g = _fan_vartsargi_bazi(versija)
    return {fan_vards_norm(n): n for n in g["name"]} if not g.empty else {}


# (v1.1.160) Kurš sāks: svars = (startu daļa pēdējās 10 spēlēs + 0.5)² · 4, ja bija pieteikumā pēdējā spēlē, · 0.6, ja sāka pēdējo spēli
# (· 0.05, ja šī ir otrā diena pēc kārtas). Koeficienti – no 3 sezonām (7 392 starti), pārbaudīts ar šo sezonu: log loss 0.80 → 0.69,
# otrajā vakarā pēc kārtas 0.67 → 0.39. Nedēļu iet spēli pa spēlei: nākamā starta iespēja atkarīga no tā, kurš sāka iepriekšējo.
# (v1.1.161) Tā pati formula ir prognožu modelī: modelis.ticamie_vartsargi.
FAN_ST_PIET, FAN_ST_PED, FAN_ST_B2B, FAN_ST_CITS = 4.0, 0.6, 0.05, 0.25


@st.cache_data(show_spinner=False, ttl=300, max_entries=20)
def _fan_startu_plans(versija, sodien, lidz):
    """(v1.1.160) {(komanda, diena): {vārtsarga NHL id: varbūtība sākt}} visām spēlēm līdz dienai lidz (paziņotie sākuma vārtsargi ieskaitīti)."""
    vg = da.ielasit_tabulu("vartsargi")
    if vg is None or vg.empty:
        return {}
    vg = _fan_vartsargu_tabula(vg)
    vg["d_"] = pd.to_datetime(vg["datums"], errors="coerce").dt.date
    vg["playerId"] = pd.to_numeric(vg["playerId"], errors="coerce").fillna(0).astype(int)
    baze = _fan_vartsargi_bazi(versija)
    b_k = {int(r.pid): r for r in baze.itertuples()} if not baze.empty else {}
    sak = _fan_sakuma_vartsargi(versija)
    grafiks = {}
    for d, m, v in _fan_spelu_saraksts(versija, sodien - datetime.timedelta(days=4), lidz):
        grafiks.setdefault(m, set()).add(d)
        grafiks.setdefault(v, set()).add(d)
    out = {}
    for r in vg[vg["st_"] & (vg["d_"] >= sodien - datetime.timedelta(days=4))].itertuples():      # jau aizvadītās (arī šovakar) – zināms
        out[(str(r.team), r.d_)] = {int(r.playerId): 1.0}
    for kom, dienas in grafiks.items():
        g = vg[vg["team"] == kom]
        sp = [x for _k, x in g.groupby("game_id", sort=False)][-10:]
        ped_d = sp[-1]["d_"].iloc[0] if sp else None
        st_ = [next(iter(x.loc[x["st_"], "playerId"]), None) for x in sp]
        piet = set(sp[-1]["playerId"]) if sp else set()
        kand = {p for p in st_ if p} | piet
        # vēl: vesels, šajā komandā, bijis pamatvārtsargs (atgriežas pēc traumas); nost: traumētie un aizmainītie
        kand |= {p for p, r in b_k.items() if r.team == kom and r.gs >= fan_slieksnis(5) and r.trauma not in FAN_NEVESELS}
        if len(sp) < FAN_SAK_SPELES:                                       # (v1.1.161) sezonas pirmās spēles – arī pagājušās sezonas vārtsargi
            kand |= {p for p, r in b_k.items() if r.team == kom and r.gs0 >= 5 and r.trauma not in FAN_NEVESELS}
        der = {p for p in kand if p not in b_k or (b_k[p].team == kom and b_k[p].trauma not in FAN_NEVESELS)}
        kand = sorted(der or kand)
        if not kand:
            continue
        n = max(1, len(st_))
        svars = {}
        for p in kand:
            dala = st_.count(p) / n
            if not dala and p not in piet and p in b_k:                    # atgriežas: sezonas daļa, kad vēl spēlēja
                dala = min(0.6, b_k[p].gs / max(1.0, _fan_sezonas_speles(versija)))
            if len(sp) < FAN_SAK_SPELES and p in b_k:                      # (v1.1.161) pirmajās spēlēs daļa – galvenokārt no pagājušās sezonas
                dala = (dala * len(sp) + min(0.8, b_k[p].gs0 / 82) * FAN_SAK_SPELES) / (len(sp) + FAN_SAK_SPELES)
            svars[p] = (dala + 0.5) ** 2 * (FAN_ST_PIET if p in piet else 1.0) * (0.7 if p in b_k and b_k[p].trauma == "DAY_TO_DAY" else 1.0)
        if len(svars) == 1:                                                # (v1.1.161) vesels tikai viens – otrs vēl nav zināms (izsaukums no AHL)
            svars[None] = FAN_ST_CITS
        kas = {st_[-1]: 1.0} if st_ and st_[-1] else {None: 1.0}             # sadalījums: kurš sāka iepriekšējo spēli
        iepr = ped_d
        for d in sorted(x for x in dienas if ped_d is None or x > ped_d):
            f = FAN_ST_B2B if iepr is not None and (d - iepr).days == 1 else FAN_ST_PED
            p_ = dict.fromkeys(svars, 0.0)
            for j, q in kas.items():
                w = {p: sv * (f if p == j and p is not None else 1.0) for p, sv in svars.items()}
                kopa = sum(w.values())
                for p in p_:
                    p_[p] += q * w[p] / kopa
            info = sak.get((d, kom))
            if info:                                                        # Daily Faceoff
                ident = next((p for p in kand if p in b_k and b_k[p].name == info[0]), None) or next((p for p, r in b_k.items() if r.name == info[0]), None)
                t_ = info[1].lower()
                a_ = 1.0 if t_.startswith("confirm") else (0.85 if t_.startswith(("likely", "expected", "probable")) else (0.5 if ident else 0.0))
                p_ = {p: (1 - a_) * q for p, q in p_.items()}
                if ident:
                    p_[ident] = p_.get(ident, 0.0) + a_
            out[(kom, d)] = {p: round(q, 4) for p, q in p_.items() if q >= 0.005 and p is not None}
            kas = dict(p_)
            pal = 1.0 - sum(kas.values())
            if pal > 1e-6:                                                  # paziņots kāds, kura mūsu datos nav
                kas[None] = kas.get(None, 0.0) + pal
            iepr = d
    return out


def fan_startu_plans():
    """(v1.1.160) {(komanda, diena): {vārtsargs: varbūtība}} šai un divām nākamajām nedēļām (vienreiz izpildē)."""
    sod = fan_sodien()
    lidz = fan_pirmdiena() + datetime.timedelta(days=20)
    return _fan_vienreiz(("pl", VERSIJA, sod), lambda: _fan_startu_plans(VERSIJA, sod, lidz))


def fan_starta_varb(pid, kom, d):
    """(v1.1.160) Varbūtība, ka vārtsargs sāks komandas spēli dienā d (sk. _fan_startu_plans)."""
    return fan_startu_plans().get((kom, d), {}).get(int(pid), 0.0)


def fan_vartsargi(nobide=0):
    """Vārtsargi ar prognozētajiem startiem nedēļā (proj – startu varbūtību summa; apst – apstiprinātie; wk – komandas spēles)."""
    g = _fan_vartsargi_bazi(VERSIJA)
    if g.empty:
        return g
    ned = fan_nedela(nobide)
    sak = _fan_sakuma_vartsargi(VERSIJA)
    dienas = ned["atlikusas"] if nobide == 0 else ned["dienas"]
    saku = fan_sakusas()[0] if nobide == 0 else set()                       # (v1.1.160) šovakar jau sākušās spēles vairs neskaita
    prog, apst, pret = [], [], []
    for x in g.itertuples():
        kd = ned["kom"].get(x.team, {})
        dn = [d for d in dienas if d in kd and not (d == ned["sodien"] and x.team in saku)]
        prog.append(round(sum(fan_starta_varb(x.pid, x.team, d) for d in dn), 1))
        apst.append(sum(1 for d in dn if (sak.get((d, x.team)) or ("", ""))[0] == x.name and sak[(d, x.team)][1].lower().startswith("confirm")))
        pret.append(len(dn))
    g = g.copy()
    g["proj"], g["apst"], g["wk"] = prog, apst, pret
    return g


# ---------------------------------------------------------------- noformējums
def fan_foto(pid, kom, liels=False):
    sez = int(str(SEZONA)[:4]) if SEZONA else datetime.date.today().year
    cls = "fn-ft fn-ft-l" if liels else "fn-ft"
    return (f'<span class="{cls}" style="background-image:url(\'https://assets.nhle.com/mugs/nhl/{sez}{sez + 1}/{_html.escape(str(kom))}/{int(pid)}.png\')">'
            f'</span>')


def fan_logo(kom):
    return f'<img class="fn-lg" src="{_html.escape(da.logo_url(kom))}" alt="">'


def fan_karte_saite(pid, teksts, lapa_url):
    """Vārds → Fantasy spēlētāja kartīte (dialogs) tajā pašā lapā: navIet("u:<lapa>?p=<id>"); bez skripta – jaunā cilnē."""
    e = _html.escape
    href = iekseja_saite(lapa_url, p=int(pid))
    return f'<a class="nav-a fn-a" data-nav="u:{e(lapa_url)}?p={int(pid)}" href="{e(href)}" target="_blank" rel="noopener">{e(teksts)}</a>'


def fan_vartsarga_saite(pid, teksts, lapa_url):
    """(v1.1.93) Vārtsarga vārds → vārtsarga kartīte (dialogs, ?g=<id>)."""
    e = _html.escape
    href = iekseja_saite(lapa_url, g=int(pid))
    return f'<a class="nav-a fn-a" data-nav="u:{e(lapa_url)}?g={int(pid)}" href="{e(href)}" target="_blank" rel="noopener">{e(teksts)}</a>'


def fan_statuss_html(statuss):
    s_ = FAN_STATUSS.get(str(statuss))
    if not s_:
        return ""
    return f' <span class="fn-pl fn-st {s_[1]}" tabindex="0" title="{_html.escape(FAN_STATUSA_PASK.get(s_[0], ""))}">{s_[0]}</span>'


def fan_speletajs_suna(r, lapa_url, ar_rost=True):
    """Spēlētāja šūna: foto, vārds (saite uz kartīti), komanda · pozīcija · rostered %."""
    e = _html.escape
    rost = f' · {r["rostered"]:.0f}% rost' if ar_rost and pd.notna(r.get("rostered")) else ""
    gp_ = pd.to_numeric(r.get("s_gp"), errors="coerce")                # (v1.1.117) mazs paraugs – birka "8 GP"
    ks_ = pd.to_numeric(r.get("kom_sp"), errors="coerce")               # (v1.1.161) sezonas sākumā – tikai tiem, kas spēlējuši mazāk par komandu
    gpz = (f'<span class="fn-gpz" title="Only {gp_:.0f} games this season – small sample, FP/G can be inflated">{gp_:.0f} GP</span>'
           if pd.notna(gp_) and 0 < gp_ < min(15, ks_ if pd.notna(ks_) and ks_ > 0 else 15) else
           '<span class="fn-gpz" title="No games yet this season – the projection comes from last season">0 GP</span>' if gp_ == 0 and ks_ > 0 else "")
    return (f'<div class="fn-pc">{fan_foto(r["player_id"], r["team"])}<div class="fn-nm"><div class="fn-nr"><b>{fan_karte_saite(r["player_id"], r["name"], lapa_url)}'
            f'</b>{fan_statuss_html(r.get("status"))}{gpz}</div><small>{fan_logo(r["team"])}{e(str(r["team"]))} · {e(FAN_POZ.get(str(r["pos"]), str(r["pos"])))}{rost}'
            f'{_fan_waiver_birka(r["player_id"], fan_waivers()) if lapa_url == "pickups" else ""}</small></div></div>')


@st.cache_data(show_spinner=False, ttl=900, max_entries=2)
def _fan_modela_varti(versija):
    """(v1.1.118) Prognožu modeļa sagaidāmie vārti (no sezonas datiem prognozes_arhivs.csv): (ET datums, komanda) → (savējie, pretinieka)."""
    p = da.ielasit_tabulu("prognozes_arhivs")
    if p is None or p.empty or "lh" not in p.columns:
        return {}
    p = p.sort_values("ielade").drop_duplicates("game_id", keep="last")
    out = {}
    for r in p.itertuples():
        try:
            d = pd.Timestamp(r.sakums_utc).tz_convert(FAN_ET).date() if pd.Timestamp(r.sakums_utc).tzinfo else \
                pd.Timestamp(r.sakums_utc).tz_localize("UTC").tz_convert(FAN_ET).date()
            out[(d, str(r.majas))] = (float(r.lh), float(r.la))
            out[(d, str(r.viesi))] = (float(r.la), float(r.lh))
        except Exception:
            continue
    return out


@st.cache_data(show_spinner=False, ttl=900, max_entries=4)
def _fan_toi_pedejas(versija, n=5):
    """(v1.1.119) No katras spēles datiem (speletaji.csv): playerId → (vidējais TOI pēdējās n spēlēs, sezonā, spēļu skaits)."""
    sp = da.ielasit_tabulu("speletaji")
    if sp is None or sp.empty:
        return {}
    x = sp[["playerId", "datums", "game_id", "toi"]].copy()
    x["tm"] = x["toi"].map(da.toi_minutes)
    x = x[x["tm"] > 0].sort_values(["datums", "game_id"])
    g = x.groupby("playerId")["tm"]
    ped = g.apply(lambda s: s.tail(n).mean())
    return {int(p): (float(ped[p]), float(v), int(c)) for p, v, c in zip(g.mean().index, g.mean().values, g.count().values)}


def fan_op_papildu(kom, d, ned):
    """(v1.1.118) Pretinieka čipam: (klases, virsraksta teksts, B2B zīme). B2B – komandai spēle arī iepriekšējā dienā;
    modelis – sagaidāmie vārti šai komandai (ja prognoze jau ir), ≥ 3.4 – "hx" (augsts)."""
    b2b = (kom, d) in ned["b2b"]
    mv = _fan_vienreiz("modela_varti", lambda: _fan_modela_varti(VERSIJA)).get((d, kom))
    kl = (" b2b" if b2b else "") + (" hx" if mv and mv[0] >= 3.4 else "")
    t = (" · back-to-back (played yesterday)" if b2b else "") + (f" · model: {mv[0]:.1f} expected goals for {kom}" if mv else "")
    return kl, t, ('<sup>B2B</sup>' if b2b else "")


def fan_op_teksts(kom, d, pret, majas, ned, vartsargam=False):
    """(v1.1.120) Čipa paskaidrojuma sākums: diena, pretinieks, grūtība, vieglā nakts."""
    kl = fan_pretinieka_klase(pret, vartsargam)
    gr = {"z": " · easy opponent", "s": " · tough opponent"}.get(kl, "")
    return (f'{DN_EN[d.weekday()]} {d.day}: {kom} {"vs" if majas else "@"} {pret}{gr}'
            + (f" · light night ({_fan_dsk(ned['sk'].get(d, 0), 'game')})" if d in ned["vieglas"] else ""))


def fan_op_html(klases, saturs_html, teksts):
    """(v1.1.120) Pretinieka čips ar paskaidrojumu – uzbraucot ar peli vai pieskaroties (kopīgais burbulis: kodols/navigacija.py skaidro)."""
    return f'<span class="{klases} fn-opt" tabindex="0" title="{_html.escape(teksts.lstrip(" ·"))}">{saturs_html}</span>'


def fan_pretinieki_html(kom, ned=None, vartsargam=False, tikai_atlikusas=True, vartsarga_vards=None):
    """Pretinieku čipi (vs BOS / @BOS) ar grūtības krāsu; (v1.1.118) B2B zīme un modeļa sagaidāmie vārti (virsrakstā, augsti – izcelti)."""
    ned = ned or fan_nedela(0)
    kd = ned["kom"].get(kom, {})
    dienas = ned["atlikusas"] if (tikai_atlikusas and ned["nobide"] == 0) else ned["dienas"]
    out = []
    for d in dienas:
        if d in kd:
            pret, majas = kd[d]
            kl, t, sup = fan_op_papildu(kom, d, ned)
            if vartsarga_vards:                                       # (v1.1.121) vārtsargam: apstiprināts starts – ✓ čipā
                info = _fan_vienreiz("sakuma_vg", lambda: _fan_sakuma_vartsargi(VERSIJA)).get((d, kom))
                if info and info[1].lower().startswith("confirm"):
                    if info[0] == vartsarga_vards:
                        kl, t, sup = kl + " apst", t + " · ✓ confirmed starter", " ✓" + sup
                    else:
                        kl, t = kl + " cits", t + f" · {info[0]} confirmed – he will not start"
            out.append(fan_op_html(f'fn-op {fan_pretinieka_klase(pret, vartsargam)}{" vg" if d in ned["vieglas"] else ""}{kl}',
                                   f'{DN_EN[d.weekday()][:2]} {"" if majas else "@"}{_html.escape(pret)}{sup}',
                                   fan_op_teksts(kom, d, pret, majas, ned, vartsargam) + t))
    return "".join(out) or '<span class="fn-tuks">–</span>'


def fan_tabula(rindas, kolonnas, klase="", rklase=None):
    """Vienkārša HTML tabula: kolonnas = [(virsraksts, funkcija(rinda) → HTML, klase)]; pirmā kolonna pielīp pie kreisās malas."""
    e = _html.escape
    gal = "".join(fan_th(v, f'{c}{" c0" if i == 0 else ""}') for i, (v, _f, c) in enumerate(kolonnas))
    rindas = list(rindas)
    free_ = not ir_funkcija("pro") and len(rindas) > FAN_FREE_RINDAS     # (v1.1.89) free: pirmās rindas + izplūdušas kopijas + Pro kartīte
    redz = rindas[:FAN_FREE_RINDAS] if free_ else rindas

    def rinda(r, kl=""):
        return (f'<tr{kl}>' + "".join(f'<td class="{c}{" c0" if i == 0 else ""}">{f(r)}</td>' for i, (_v, f, c) in enumerate(kolonnas)) + "</tr>")
    rr = "".join(rinda(r, (f' class="{rklase(r)}"' if rklase and rklase(r) else "")) for r in redz)     # (v1.1.149) rindas klase
    if free_:                                      # izplūdušas ir to pašu redzamo rindu kopijas – slēgtie dati HTML nenonāk
        rr += "".join(rinda(r, ' class="fn-blur" aria-hidden="true"') for r in redz)
    h = fan_tabulas_ietvars(f'<thead><tr>{gal}</tr></thead><tbody>{rr}</tbody>', klase)
    if free_:
        h += pro_bloks(f"see all {len(rindas)} rows – the free plan shows the top {FAN_FREE_RINDAS}.")
    return h


FAN_FREE_RINDAS = 3          # (v1.1.89) cik rindas fantasy tabulās redz free plāns


def fan_tabulas_ietvars(saturs, klase=""):
    """Tabulas ietvars kā statistikas lapās (tb-wrap, kopš v1.1.81): telefonā ēna labajā malā, vienreizēja "pavelc" animācija,
    vilkšana aiz pirmās kolonnas ritina lapu; datorā, ja tabula ietilpst, galva pielīp zem joslas."""
    return f'<div class="fn-tw tb-wrap {klase}"><table class="fn-tb">{saturs}</table></div>'


def fan_sk(x, f="{:.2f}", tuks="–"):
    try:
        if x is None or (isinstance(x, float) and np.isnan(x)) or pd.isna(x):
            return tuks
        return f.format(x)
    except Exception:
        return tuks


def _fan_galva_html(uzr, virsraksts, apraksts):
    """(v1.1.170) Lapas galva ar "?" pie virsraksta – īsa tūre šajā lapā (celvedis.py: fan_ture_html)."""
    h, q = lapas_galva(uzr, virsraksts, apraksts), fan_ture_html()
    if not q:
        return h
    i = h.index("</div>", h.index('class="lg-v"'))
    return h[:i] + q + h[i:]


def fan_galva(virsraksts, apraksts, ligas=True, iestatisana=False, sanu=False, nobide=0):
    """Katras Fantasy lapas sākums: CSS, iestatījumu nolasīšana, virsraksts un (ligas=True) līgas kartīte zem tā; sanu=True – līgas kartīte virsraksta rindā pa labi.
    nobide – par cik nedēļām uz priekšu ir lapā redzamā nedēļa (Schedule)."""
    st.markdown(FAN_CSS, unsafe_allow_html=True)
    st.session_state["_fan_izpilde"] = st.session_state.get("_fan_izpilde", 0) + 1
    # (v1.1.162) komponentiem vienmēr ir sava vieta (arī tukša): agrāk tie parādījās un pazuda, viss zem tiem pabīdījās par vienu elementu, un
    # pārlūks lapu zīmēja no jauna – pirmajās izmaiņās aizvērās atvērtais filtru / Scoring logs
    _FAN_KR_VIETAS.update(l=st.container(key="fan_kr_l"), r=st.container(key="fan_kr_r"))
    fan_kratuve_sinh()
    fan_lg_no_adreses()                                         # (v1.1.142) ?lg=<n> – saite uz konkrētu līgu
    fan_ligas_sakartot(iestatisana)                             # (v1.1.154) vienmēr izvēlēta kāda pabeigta līga
    fan_ligu_krasas_pieskirt()                                  # (v1.1.147) līgu krāsas
    ned = fan_nedela(1 if iestatisana and st.session_state.get("fan_k_ned") == "Next week" else nobide)      # (v1.1.159) My team → Next week
    d0, d1 = ned["dienas"][0], ned["dienas"][-1]
    uzr = f"Fantasy · week of {d0.strftime('%b')} {d0.day} – {d1.strftime('%b') + ' ' if d1.month != d0.month else ''}{d1.day}"
    if sanu:                                                    # (v1.1.164) Fantasy card, (v1.1.166) Schedule
        with st.container(key="galva_fc"):
            st.markdown(_fan_galva_html(uzr, virsraksts, apraksts), unsafe_allow_html=True)
            with st.container(key="gdala_fc"):
                fan_ligu_parslegs()
    else:
        st.markdown(_fan_galva_html(uzr, virsraksts, apraksts), unsafe_allow_html=True)
    if fan_sezona_beigusies():                                  # (v1.1.160)
        st.markdown('<div class="fn-k fn-tuks" style="margin:0 0 12px">The NHL regular season is over, so there are no games to plan. '
                    'These pages start working again when the new schedule is out.</div>', unsafe_allow_html=True)
    elif fan_starpsezona():                                     # (v1.1.161)
        sez = f"{int(SEZONA) // 10000}/{int(SEZONA) % 100:02d}"
        st.markdown(f'<div class="fn-k fn-tuks" style="margin:0 0 12px">Pre-season: projections use last season\'s numbers ({sez}) and switch to the new '
                    'season after the first games.</div>', unsafe_allow_html=True)
    if ligas:
        fan_ligu_parslegs()                                     # (v1.1.142) aktīvās līgas kartīte + izvēlne (B); Overview – neitrāls


def fan_dati_nr(atsl, js):
    """(v1.1.176) Datu kārtas numurs lapas skriptam (Pickups, Trade). Pārlādējot lapu, Streamlit reizēm vēlreiz ielādē iepriekšējo kadru jau pēc jaunā, un tā
    vecie dati aizstāja jaunos – lapa palika pie "Looking for the best free agents…". Skripts datus ar mazāku numuru atmet. Tie paši dati – tas pats numurs."""
    import hashlib
    h, v = hashlib.md5(js.encode()).hexdigest(), st.session_state.setdefault("_fan_dati_nr", {})
    if v.get(atsl, ("",))[0] != h:
        v[atsl] = (h, time.time_ns() // 1000000)
    return v[atsl][1]


def fan_sezona_beigusies():
    """(v1.1.160) Regulārajā sezonā vairs nav nevienas nākamās spēles (izslēgšanas spēles vai vasara)."""
    try:
        if RAW_VISS is None or RAW_VISS.empty:
            return False
        sod, ped = fan_sodien(), pd.to_datetime(RAW_VISS["datums"], errors="coerce").max().date()
        if KAL is None or KAL.empty:                              # kalendāra nav: sezona beigusies tikai tad, ja sen nav bijis spēļu
            return (sod - ped).days > 10 or bool((RAW_VISS["tips"] == da.TIPS_PO).any())
        # (v1.1.161) kalendārā tips ir "RS" / "PO"; agrāk salīdzināja ar skaitli, tāpēc 3 dienu pauzē (Ziemassvētki, All-Star) rakstīja, ka sezona beigusies
        return not (pd.to_datetime(_fan_kal_rs()["datums"], errors="coerce").dt.date >= sod).any()
    except Exception:
        return False


def fan_svaigums():
    """Datu datums (paraksts zem tabulām)."""
    df = _fan_adv(VERSIJA)
    if df.empty or "stats_through" not in df.columns:
        return ""
    try:
        d = pd.to_datetime(df["stats_through"].dropna().max()).date()
        return f"Stats through {d.strftime('%b')} {d.day} · ESPN rostered % updated every morning"
    except Exception:
        return ""


# ---------------------------------------------------------------- spēlētāja kartīte (dialogs)
def _fan_karte_aizvert():
    try:
        adrese_nonemt("p", "g", "kl")                          # visus vienā reizē – pārlūka vēsturē viens ieraksts
    except Exception:
        pass


class _fan_kartes_vide:
    """(v1.1.162) Kartīte ar līgas `kl` (numurs sarakstā) punktiem un sastāvu – Overview, kur redzamas visas līgas; citādi aktīvā līga."""
    def __init__(self, kl):
        L, akt = fan_ligas()
        self.kl = int(kl) if kl.isdigit() and int(kl) < len(L) and int(kl) != akt else None
        self.c = fan_ar_ligu(L[self.kl]) if self.kl is not None else None

    def __enter__(self):
        if self.c is not None:
            self.c.__enter__()["akt"] = self.kl

    def __exit__(self, *a):
        return self.c.__exit__(*a) if self.c is not None else False


@st.dialog(" ", width="large", on_dismiss=_fan_karte_aizvert)
def _fan_karte_dialogs(pid, kl=""):
    with _fan_kartes_vide(kl):
        fan_speletaja_karte(pid)


@st.dialog(" ", width="large", on_dismiss=_fan_karte_aizvert)
def _fan_vartsarga_dialogs(pid, kl=""):
    with _fan_kartes_vide(kl):
        fan_vartsarga_karte(pid)


def fan_karte_no_adreses():
    """Ja adresē ir ?p=<id> – atver Fantasy spēlētāja kartīti, ?g=<id> – vārtsarga kartīti (dialogs). Jāizsauc katras Fantasy lapas sākumā.
    (v1.1.162) ?p= ar vārtsarga id arī atver vārtsarga kartīti (agrāk "Player not found"); ?kl=<n> – ar šīs līgas punktiem."""
    p = str(st.query_params.get("p") or "")
    g = str(st.query_params.get("g") or "")
    kl = str(st.query_params.get("kl") or "")
    if p.isdigit() and "G" in (_fan_vienreiz("pozicijas", lambda: _fan_pozicijas(VERSIJA)).get(int(p)) or ()):
        p, g = "", p
    if p.isdigit():
        _fan_karte_dialogs(int(p), kl)
    elif g.isdigit():
        _fan_vartsarga_dialogs(int(g), kl)


def _fan_trends(jauns, vecs):
    if jauns is None or vecs is None or pd.isna(jauns) or pd.isna(vecs) or not vecs:
        return ""
    d = (jauns - vecs) / abs(vecs)
    if d >= 0.12:
        return '<span class="fn-pl z">▲</span>'
    if d <= -0.12:
        return '<span class="fn-pl s">▼</span>'
    return '<span class="fn-pl cy">=</span>'


def fan_mani_komandas():
    """(v1.1.166) {komanda: cik tavu spēlētāju tajā ir} izvēlētajā līgā (bez tiem, kas nespēlē traumas dēļ); sastāva nav – {}."""
    try:
        ms, o = fan_mans_sastavs(), {}
        for r in (ms[0] if ms else []):
            if not r.get("out"):
                o[r["team"]] = o.get(r["team"], 0) + 1
        return o
    except Exception:
        return {}


def fan_dienas_klases(d, ned):
    """Nedēļas kalendāra dienas klases: vg – vieglā nakts, tk – nav spēļu, sd – šodiena, pg – pagājusi."""
    n = ned["sk"].get(d, 0)
    return "kd" + (" vg" if d in ned["vieglas"] else "") + ("" if n else " tk") + (" sd" if d == ned["sodien"] else "") + (" pg" if d < ned["sodien"] else "")


def fan_dienas_html(d, ned, mani=None, atr=""):
    """(v1.1.166) Nedēļas kalendāra diena: datums gredzenā (pilns aplis – 16 spēles, spēlē visas komandas), nedēļas diena, NHL spēļu skaits un
    ★ – cik tavu spēlētāju todien spēlē. mani – fan_mani_komandas(); atr – papildu atribūti (Schedule: diena ir poga)."""
    n = ned["sk"].get(d, 0)
    m = sum(v for k, v in (mani or {}).items() if d in ned["kom"].get(k, {})) if n else 0
    t = (f'{DN_EN[d.weekday()]} {d.day}: {_fan_dsk(n, "game") if n else "no games"}' + (", light night" if d in ned["vieglas"] else "")
         + (f", {m} of your players" if m else ""))
    return (f'<div class="kd-i"{atr} title="{t}" aria-label="{t}"><span class="kd-r" style="--p:{round(min(n, 16) / 16 * 100)}"><b>{d.day}</b></span>'
            f'<span class="kd-a"><small>{DN_EN[d.weekday()]}</small>' + (f'<i>{n}<u> game{"" if n == 1 else "s"}</u></i>' if n else "")
            + ((f'<em>★ {m}<u> yours</u></em>' if m else "<em></em>") if mani and n else "") + '</span></div>')


FAN_CSS = """<style>
.fn-u { font-size: 11px; font-weight: 800; letter-spacing: .16em; text-transform: uppercase; color: var(--d-c); display: flex; align-items: center; gap: 6px; }
.fn-k { background: var(--d-galva); border: 1px solid var(--d-b); border-radius: 18px; padding: 16px 18px; box-shadow: var(--d-kart-ena); box-sizing: border-box; min-width: 0; }
.fn-kh2 { display: flex; align-items: center; gap: 8px; margin: 0 0 10px; } .fn-kh2 b { font-size: 16px; font-weight: 800; color: var(--d-t); margin-right: auto; }
.fn-g4 { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; margin: 0 0 14px; }
.fn-g2 { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; }
/* (v1.1.166) nedēļas kalendārs: diena = datums gredzenā (loks – cik no 16 spēlēm), nedēļas diena, spēļu skaits, ★ tavi spēlētāji. Josla .kd-j (Streamers, Overview) vai Schedule tabulas galva (.fn-kal) */
.kd-i { display: grid; grid-template-columns: auto auto; justify-content: center; align-items: center; gap: 12px; --kc: var(--d-c); letter-spacing: 0; text-transform: none; }
.kd.vg .kd-i { --kc: #34d399; } html.gaiss .kd.vg .kd-i { --kc: #10b981; }
.kd-r { position: relative; display: grid; place-items: center; width: 46px; height: 46px; } .kd-r b { position: relative; z-index: 1; font: 800 18px/1 'Plus Jakarta Sans', Inter, sans-serif; color: var(--d-t); }
.kd-r::before { content: ""; position: absolute; inset: 0; border-radius: 50%; background: conic-gradient(var(--kc) calc(var(--p, 0) * 1%), rgba(148,163,184,.2) 0); -webkit-mask: radial-gradient(closest-side, transparent calc(100% - 4.5px), #000 calc(100% - 4px)); mask: radial-gradient(closest-side, transparent calc(100% - 4.5px), #000 calc(100% - 4px)); }
.kd.sd .kd-r::after { content: ""; position: absolute; inset: 7px; border-radius: 50%; background: var(--d-c); } .kd.sd .kd-r b { color: #04122b; } html.gaiss .kd.sd .kd-r b { color: #fff; }
.kd-a { display: grid; gap: 5px; text-align: left; } .kd-a :is(i, em, u) { font-style: normal; text-decoration: none; white-space: nowrap; }
.kd-a small { font: 800 10.5px/1 Inter, sans-serif; letter-spacing: .1em; text-transform: uppercase; color: var(--d-d); } .kd.sd .kd-a small { color: var(--d-c); }
.kd-a i { font: 700 12.5px/1 Inter, sans-serif; color: var(--d-t); } .kd-a i u { font-weight: 600; color: var(--d-d); } .kd.vg .kd-a :is(i, i u) { color: var(--d-zals); }
.kd-a em { min-height: 11px; font: 800 11px/1 Inter, sans-serif; color: var(--d-v); } .kd-a em u { font-weight: 600; }
.kd.tk .kd-i { grid-template-columns: auto; justify-items: center; gap: 6px; opacity: var(--d-pag); } .kd.tk .kd-r { width: 34px; height: 34px; } .kd.tk .kd-r b { font-size: 14px; } .kd.tk.sd .kd-r::after { inset: 5px; } .kd.tk.sd .kd-i { opacity: 1; } .ln-kt > span.nl.nl { color: color-mix(in srgb, var(--d-t) 45%, transparent); } .kd.pg .kd-i { opacity: var(--d-pag); }
.kd-j { display: grid; grid-template-columns: repeat(7, minmax(0, 1fr)); overflow: hidden; border: 1px solid var(--d-b); border-radius: 16px; background: var(--d-galva); box-shadow: var(--d-kart-ena); }
.kd-j > .kd { display: grid; align-content: center; padding: 12px 4px; min-width: 0; border-left: 1px solid var(--d-b); } .kd-j > .kd:first-child { border-left: 0; } .kd-j > .kd.sd { background: color-mix(in srgb, var(--d-cf) 9%, transparent); }
@media (max-width: 960px) { .kd-i { grid-template-columns: auto; justify-items: center; gap: 7px; } .kd-a { justify-items: center; } .kd-r { width: 38px; height: 38px; } .kd-r b { font-size: 15px; } .kd.sd .kd-r::after { inset: 6px; } .kd-a em u { display: none; } }
@media (max-width: 640px) {
  .kd-i, .kd.tk .kd-i { gap: 6px; } .kd-r { width: 32px; height: 32px; } .kd-r b { font-size: 13px; } .kd-r::before { -webkit-mask: radial-gradient(closest-side, transparent calc(100% - 3.5px), #000 calc(100% - 3px)); mask: radial-gradient(closest-side, transparent calc(100% - 3.5px), #000 calc(100% - 3px)); } .kd.sd .kd-r::after { inset: 5px; }
  .kd.tk .kd-r { width: 24px; height: 24px; } .kd.tk .kd-r b { font-size: 11px; } .kd.tk.sd .kd-r::after { inset: 0; } .kd-a small { font-size: 9px; letter-spacing: .03em; } .kd-a i { font-size: 9.5px; letter-spacing: -.01em; } .kd-a em { min-height: 9.5px; font-size: 9.5px; } .kd-j > .kd { padding: 10px 1px 9px; }
}
.fn-pc { display: flex; gap: 10px; align-items: center; min-width: 0; }
.fn-ft { flex: none; width: 36px; height: 36px; border-radius: 50%; background: rgba(148,163,184,.18) center / cover no-repeat; }
.fn-ft-l { width: 78px; height: 78px; }
.fn-lg { width: 20px; height: 20px; vertical-align: -5px; margin-right: 4px; }
.fn-nm { min-width: 0; } .fn-nm b { display: block; font-weight: 700; color: var(--d-t); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.fn-nm small { display: block; color: var(--d-d); font-size: 12px; white-space: nowrap; }
/* (v1.1.163) spēlētāja vārds uzvedas kā poga: uzbraucot ar peli – gaišs fons zem visa bloka (foto, vārds, komanda), teksts krāsu nemaina un nepasvītrojas */
a.nav-a.fn-a, a.nav-a.fn-a:hover, a.nav-a.fn-a:visited { color: inherit !important; text-decoration: none !important; border-bottom: 0; }
.fn-pc:has(a.fn-a), a.nav-a.fn-a { --fn-uz: rgba(148,163,184,.17); --fn-sp: rgba(148,163,184,.3); border-radius: 7px; transition: background .12s, box-shadow .12s; }
@media (hover: hover) {
  :is(.fn-pc:hover:has(a.fn-a), td.c0:hover > .fn-pc:has(a.fn-a)) { background: var(--fn-uz); box-shadow: 0 0 0 5px var(--fn-uz); }
  :is(a.nav-a.fn-a:hover, td.c0:hover > a.nav-a.fn-a) { background: var(--fn-uz); box-shadow: 0 0 0 4px var(--fn-uz); }
}
.fn-pc:active:has(a.fn-a) { background: var(--fn-sp); box-shadow: 0 0 0 5px var(--fn-sp); } a.nav-a.fn-a:active { background: var(--fn-sp); box-shadow: 0 0 0 4px var(--fn-sp); }
.fn-pc a.nav-a.fn-a, .fn-pc a.nav-a.fn-a:hover, .fn-pc a.nav-a.fn-a:active { background: none; box-shadow: none; }
.fn-pc:has(a.fn-a:focus-visible) { outline: 2px solid var(--d-c); outline-offset: 4px; } .fn-pc a.fn-a:focus-visible { outline: none; }
:is([role="dialog"], [data-testid="stMain"]) a[data-testid="stPageLink-NavLink"] [data-testid="stIconMaterial"] { color: var(--d-c) !important; }      /* (v1.1.162) "Full stats card" ikona tumšajā motīvā nebija redzama */
/* (v1.1.162) kartīti atver visa spēlētāja šūna, ne tikai vārds (skripts: navKlik) */
.fn-pc:has(a.fn-a), .fn-tb td.c0:has(a.fn-a) { cursor: pointer; }
.fn-pl { display: inline-block; font-size: 11.5px; font-weight: 700; padding: 2px 8px; border-radius: 7px; white-space: nowrap; background: rgba(148,163,184,.15); color: var(--d-d); vertical-align: 1px; }
.fn-pl.z { background: rgba(52,211,153,.15); color: var(--d-zals); } .fn-pl.s { background: rgba(248,113,113,.15); color: var(--d-sark); }
.fn-pl.o { background: rgba(251,146,60,.15); color: var(--d-or); } .fn-pl.cy { background: rgba(34,211,238,.14); color: var(--d-c); }
.fn-op { display: inline-block; font-size: 11.5px; font-weight: 700; padding: 2px 6px; border-radius: 6px; margin: 1px 3px 1px 0; background: rgba(148,163,184,.13); color: var(--d-t); white-space: nowrap; }
.fn-op.z { background: rgba(52,211,153,.17); color: var(--d-zals); } .fn-op.s { background: rgba(248,113,113,.15); color: var(--d-sark); }
.fn-op.vg { box-shadow: inset 0 -2px 0 #34d399; }
.fn-op.apst { box-shadow: inset 0 0 0 1.5px var(--d-zals); }
.fn-op sup { font-size: 8px; font-weight: 800; margin-left: 2px; color: var(--d-dz); letter-spacing: .02em; vertical-align: 4px; }   /* (v1.1.118) B2B */
.fn-op.pg:not(:hover):not(:focus):not(:focus-within) { opacity: var(--d-pag); }     /* pagājušās dienas – blāvas, bet burbulis pilnā krāsā */
.fn-op.hx { outline: 1.5px solid #fbbf24; outline-offset: -1.5px; }          /* modelis: ≥ 3.4 sagaidāmie vārti */
.fn-opt { cursor: pointer; }
.fn-op.cits { text-decoration: line-through; opacity: .55; }
html.gaiss .fn-op.hx { outline-color: #d97706; }
.fn-tuks { color: var(--d-d); } .fn-k.fn-tuks { font-size: 14px; line-height: 1.5; }
.fn-tw.tb-wrap { padding: 0 !important; margin: 0 0 .6rem; }
/* (v1.1.83) ritinot kolonnas "pielīp" pie pielīpošās kolonnas malas – nepaliek pusē nogrieztas šūnas tai blakus (scroll-padding-left iestata skripts) */
.fn-tw.tb-wrap { scroll-snap-type: x mandatory; }
.fn-tw.tb-wrap .fn-tb thead th:not(:first-child) { scroll-snap-align: start; }
/* (v1.1.82) pielīpošā pirmā kolonna: necaurspīdīga, ar malu un ēnu – pārējās kolonnas neplūst kopā ar to; vārda šūna fiksētā platumā */
.fn-tb :is(td, th):first-child { box-shadow: inset -1px 0 0 var(--d-b), 8px 0 10px -8px rgba(0,0,0,.45), -3px 0 0 var(--d-galva); padding-right: 12px; }
html.gaiss .fn-tb :is(td, th):first-child { box-shadow: inset -1px 0 0 var(--d-b), 8px 0 10px -8px rgba(11,31,74,.18), -3px 0 0 var(--d-galva); }
.fn-tb td:first-child .fn-pc:has(.fn-ft) { width: 210px; max-width: 210px; }
.fn-q { display: inline-grid; place-items: center; width: 28px; height: 28px; margin-left: 14px; border-radius: 50%; border: 1px solid var(--d-seg-loks); background: color-mix(in srgb, var(--d-cf) 10%, transparent); color: var(--d-c); font: 700 15px/1 Inter, sans-serif; letter-spacing: 0; vertical-align: 7px; cursor: pointer; position: relative; user-select: none; -webkit-user-select: none; -webkit-tap-highlight-color: transparent; } .fn-q:hover { background: color-mix(in srgb, var(--d-cf) 22%, transparent); }
.fn-q::after { content: ""; position: absolute; inset: -9px; border-radius: 50%; } html[data-tu0] .fn-q { animation: fn-qp 1.8s ease-out .8s 3; } @keyframes fn-qp { 0% { box-shadow: 0 0 0 0 color-mix(in srgb, var(--d-cf) 55%, transparent); } 70%, 100% { box-shadow: 0 0 0 13px transparent; } } @media (prefers-reduced-motion: reduce) { html[data-tu0] .fn-q { animation: none; } }
.fn-gb .ft u { text-decoration: none; }
.fn-zim { line-height: 2.1; } .fn-zil { display: flex; flex-wrap: wrap; gap: 8px 18px; line-height: 1.4; } .fn-zil > span { display: inline-flex; align-items: center; gap: 7px; }
/* ēna labajā malā – bez mask-image (tā padara tabulu par "fixed" paskaidrojumu konteineru, un paskaidrojumi telefonā nonāk tabulas vidū) */
.fn-tw.tb-wrap.tb-vel { -webkit-mask-image: none !important; mask-image: none !important;
  box-shadow: inset -30px 0 20px -20px rgba(0,0,0,.6), var(--d-kart-ena) !important; }
html.gaiss .fn-tw.tb-wrap.tb-vel { box-shadow: inset -30px 0 20px -20px rgba(11,31,74,.22), var(--d-kart-ena) !important; }
.fn-tb thead th { z-index: 3; } .fn-tb thead th:first-child { z-index: 4; }     /* virsraksts (ar paskaidrojumiem) virs pielīpošās kolonnas */
.fn-nm small { overflow: hidden; text-overflow: ellipsis; }
.fn-tb td:first-child .fn-pc:not(:has(.fn-ft)) { min-width: 64px; }        /* komandas šūna (Schedule) – pretinieki nesaplūst ar komandu */
.fn-nr { display: flex; align-items: center; gap: 6px; min-width: 0; } .fn-nr > b { min-width: 0; flex: 0 1 auto; }
.fn-nr > .fn-st { flex: none; margin-left: 0; }
.fn-pk, .fn-st { cursor: help; } .fn-pk:hover, .fn-pk:focus { color: var(--d-t); } :is(.fn-pk, .fn-st, .fn-opt):focus:not(:focus-visible) { outline: none; }      /* (v1.1.176) paskaidrojumi – kopīgais burbulis */
/* (v1.1.82) izvēlētie spēlētāji multiselect laukā – vairākās rindās (nevis viena rinda, kur pirmie pazūd) */
[data-testid="stMultiSelectTagsContainer"], [data-testid="stMultiSelectTagsContainer"] > span[role="group"] {
  flex-wrap: wrap !important; overflow: visible !important; max-height: none !important; -webkit-mask-image: none !important; mask-image: none !important; }
[data-testid="stMultiSelect"] [role="group"] { height: auto !important; max-height: none !important; }
.fn-tw.tb-wrap.der .fn-tb th { top: max(0px, calc(var(--tb-top, 0px) - 9px)); z-index: 2; }      /* (v1.1.166) pielīp cieši zem joslas – starp joslu un virsrakstu vairs neredz rindu galus */
.st-key-fn_popi { flex-wrap: wrap; row-gap: 8px !important; }
[data-testid="stMainBlockContainer"] [data-testid="stElementContainer"]:has(> iframe[height="0"]), [data-testid="stMainBlockContainer"] [data-testid="stElementContainer"]:has(> div > iframe[height="0"]) { position: absolute !important; }
.fn-tw.tb-wrap.der .fn-tb th:first-child { z-index: 3; }
.fn-tw.tb-wrap.der .fn-tb :is(td, th):first-child { box-shadow: inset -1px 0 0 var(--d-b); } .fn-tw.tb-wrap.der .fn-tb thead th:first-child { border-top-left-radius: 15px; } .fn-tw.tb-wrap.der .fn-tb thead th:last-child { border-top-right-radius: 15px; }
.fn-tw.tb-wrap.der .fn-tb tbody tr:not(:has(~ tr:not([hidden]))) td:first-child { border-bottom-left-radius: 15px; } .fn-tw.tb-wrap.der .fn-tb tbody tr:not(:has(~ tr:not([hidden]))) td:last-child { border-bottom-right-radius: 15px; }      /* (v1.1.174) stūri kā kartītei */
.fn-tw.tb-wrap.der .fn-tb tr { border: 0; } .fn-tw.tb-wrap.der .fn-tb thead th { border-top: 0; } .fn-tw.tb-wrap.der .fn-tb :is(td, th):first-child { border-left: 0; } .fn-tw.tb-wrap.der .fn-tb :is(td, th):last-child { border-right: 0; } .fn-tw.tb-wrap.der .fn-tb tbody tr:not(:has(~ tr:not([hidden]))) td { border-bottom: 0; }
@media (max-width: 640px) { .fn-tw.fn-kal.der .fn-tb :is(td, th):nth-child(9) { border-right: 0; } .fn-tw.fn-kal.der .fn-tb thead th:nth-child(9) { border-top-right-radius: 15px; } .fn-tw.fn-kal.der .fn-tb tbody tr:not(:has(~ tr:not([hidden]))) td:nth-child(9) { border-bottom-right-radius: 15px; } }      /* telefonā Schedule pēdējā kolonna ir GP */
@media (max-width: 900px), (hover: none) { .fn-tw.tb-wrap:not(.der) .fn-tb :is(td, th).c0 { touch-action: none; } }
/* izkrītošie saraksti (multiselect / selectbox) tumšajā motīvā – nevis balti */
html:not(.gaiss) [data-testid="stMultiSelectDropdown"], html:not(.gaiss) [data-testid="stSelectboxVirtualDropdown"],
html:not(.gaiss) [data-baseweb="popover"] [role="listbox"] { background: #0b1150 !important; border: 1px solid var(--d-b) !important; }
[data-testid="stMultiSelectDropdown"] [role="option"], [data-testid="stSelectboxVirtualDropdown"] [role="option"] { color: var(--d-t) !important; }
[data-testid="stMultiSelectDropdown"] [role="option"] *, [data-testid="stSelectboxVirtualDropdown"] [role="option"] * { color: inherit !important; background: transparent; }
[data-testid="stMultiSelectDropdown"] [role="option"]:hover, [data-testid="stMultiSelectDropdown"] [role="option"][aria-selected="true"],
[data-testid="stSelectboxVirtualDropdown"] [role="option"]:hover, [data-testid="stSelectboxVirtualDropdown"] [role="option"][aria-selected="true"] {
  background: color-mix(in srgb, var(--d-cf) 16%, transparent) !important; }
html:not(.gaiss) [data-testid="stMultiSelectDropdown"] > div > div:first-child:not([role]) { background: transparent !important; }
.fn-tw { overflow-x: auto; border-radius: 16px; border: 1px solid var(--d-b); background: var(--d-galva); box-shadow: var(--d-kart-ena); margin: 0 0 .6rem; }
.fn-tb { width: 100%; border-collapse: separate; border-spacing: 0; font-size: 13px; color: var(--d-t); }
.fn-tb th { font-size: 10.5px; font-weight: 800; letter-spacing: .08em; text-transform: uppercase; color: var(--d-d); text-align: right; padding: 10px 8px;
  border-bottom: 1px solid var(--d-b); white-space: nowrap; background: var(--d-galva); position: sticky; top: 0; }
.fn-tb td { padding: 7px 8px; border-bottom: 1px solid var(--d-b); text-align: right; white-space: nowrap; vertical-align: middle; }
.fn-tb tr:last-child td { border-bottom: 0; }
.fn-tb th:first-child, .fn-tb td:first-child { text-align: left; position: sticky; left: 0; background: var(--d-galva); z-index: 1; padding-left: 14px; }
.fn-tb td.l, .fn-tb th.l { text-align: left; } .fn-tb td.c, .fn-tb th.c { text-align: center; }
.fn-tb td.b { font-weight: 800; } .fn-tb td.fp { font-weight: 800; color: var(--d-c); }
.fn-tb tbody tr:hover td { background: color-mix(in srgb, var(--d-cf) 6%, var(--d-galva)); }
.fn-tb .fn-pc { max-width: 260px; }
.fn-kt td:first-child { color: var(--d-d); font-weight: 600; }
.fn-pop { color: var(--d-d); font-size: 13px; margin-bottom: 8px; }
.fn-piez { color: var(--d-d); font-size: 12.5px; margin: 4px 2px 14px; line-height: 1.5; }
.fn-sar-v { font-size: 12px; font-weight: 800; letter-spacing: .14em; text-transform: uppercase; color: var(--d-c); margin: 6px 0 8px; }
[class*="st-key-fn_bl_"] { background: var(--d-galva); border: 1px solid var(--d-b); border-radius: 18px; padding: 14px 18px 16px !important; box-shadow: var(--d-kart-ena); }
[class*="st-key-fn_bl_"] [data-testid="stMarkdownContainer"], [class*="st-key-fn_bl_"] [data-testid="stMarkdown"] { margin-bottom: 0 !important; }
.fn-ro { display: inline-block; min-width: 44px; font-size: 11.5px; font-weight: 800; padding: 3px 5px; border-radius: 7px; text-align: center; }
.fn-ro.st { background: rgba(34,211,238,.18); color: var(--d-c); } .fn-ro.bn { background: rgba(251,146,60,.2); color: var(--d-or); }
.fn-ro.out { background: rgba(248,113,113,.14); color: var(--d-sark); text-decoration: line-through; } .fn-ro.ns { background: rgba(148,163,184,.13); color: var(--d-d); }
.fn-ro.pg { background: transparent; color: var(--d-d); opacity: var(--d-pag); } .fn-ro.vg { box-shadow: inset 0 -2px 0 #34d399; }
.fn-tb tr.fn-br td { background: color-mix(in srgb, #fbbf24 6%, var(--d-galva)); }      /* necaurspīdīgs – pielīpošā šūna aizsedz ritināto */
.fn-mv { display: grid; grid-template-columns: minmax(0, 1fr) 26px minmax(0, 1fr) auto; gap: 10px; align-items: center; padding: 10px 12px; border-radius: 14px;
  background: rgba(148,163,184,.07); margin-top: 8px; }
.fn-bar { display: grid; grid-template-columns: 70px minmax(0, 1fr) 60px; gap: 10px; align-items: center; margin-top: 8px; font-size: 13px; color: var(--d-d); }
.fn-bar > div { height: 12px; border-radius: 99px; background: rgba(148,163,184,.14); overflow: hidden; } .fn-bar i { display: block; height: 100%; border-radius: 99px; }
.fn-bar b { color: var(--d-t); text-align: right; font-size: 15px; }
.fn-ar { color: var(--d-c); font: 800 18px 'Inter', sans-serif; text-align: center; }
.fn-sar-dod { color: var(--d-sark) !important; } .fn-sar-gut { color: var(--d-zals) !important; }    /* (v1.1.117) motīvam atbilstošas */
.fn-sg-n { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; } .fn-sg small { display: block; font-size: 12px; color: var(--d-d); margin-top: 2px; }
.fn-sgs { font-weight: 800; } .fn-sgs.ok { color: var(--d-zals); } .fn-sgs.lk { color: var(--d-dz); } .fn-sgs.un, .fn-sgs.pr { color: var(--d-d); font-weight: 600; }
.fn-sgz { font: 800 10px 'Inter', sans-serif; letter-spacing: .04em; padding: 2px 6px; border-radius: 6px; background: var(--d-flise); color: var(--d-d); }
.fn-sgz.tavs { background: rgba(34,211,238,.16); color: var(--d-c); } .fn-sgz.fa { background: rgba(52,211,153,.16); color: var(--d-zals); }
.fn-sgt td.l small { display: block; color: var(--d-d); font-size: 12px; } .fn-sgt td.l small .fn-lg { width: 14px; height: 14px; vertical-align: -2px; margin: 0 3px 0 0; }
.fn-sgt td { vertical-align: middle; }
.fn-sgt td:first-child { min-width: 78px; white-space: normal; } .fn-sgt td:not(:first-child) { min-width: 190px; white-space: normal; }
@media (max-width: 640px) { .fn-sgt td:not(:first-child) { min-width: 165px; } .fn-sgt td:first-child { min-width: 64px; padding-right: 6px; }
  .fn-sgt td:first-child small .fn-lg { display: none; } }
.fn-sgp { display: flex !important; align-items: center; gap: 12px; margin: 12px 0 2px; padding: 12px 16px; border-radius: 14px;
  border: 1px solid color-mix(in srgb, var(--d-zf) 35%, transparent); background: color-mix(in srgb, var(--d-zf) 8%, transparent);
  text-decoration: none !important; border-bottom-width: 1px !important; color: var(--d-t) !important; }      /* (v1.1.123) Overview → Starting goalies */
.fn-sgp:hover { background: color-mix(in srgb, var(--d-zf) 14%, transparent); }
a.nav-a.fn-sgp, a.nav-a.fn-sgp:hover { border-bottom: 1px solid color-mix(in srgb, var(--d-zf) 35%, transparent) !important; color: var(--d-t) !important; }   /* (v1.1.124) bez punktētās līnijas */
.fn-sgp .ik { width: 34px; height: 34px; border-radius: 10px; display: grid; place-items: center; flex: none; font: 900 14px 'Inter', sans-serif;
  background: rgba(52,211,153,.18); color: var(--d-zals); }
.fn-sgp .t { flex: 1; min-width: 0; } .fn-sgp .t b { display: block; font-size: 14.5px; } .fn-sgp .t small { display: block; font-size: 12.5px; color: var(--d-d); }
.fn-sgp .ar { font-size: 22px; color: var(--d-zals); }
.fn-sgo { margin: 12px 0 2px; padding: 12px 16px 8px; border-radius: 14px; border: 1px solid color-mix(in srgb, var(--d-zf) 35%, transparent);
  background: color-mix(in srgb, var(--d-zf) 7%, transparent); }      /* (v1.1.125) Overview Starting goalies – variants C */
.fn-sgo-h { display: flex; align-items: center; gap: 12px; margin-bottom: 4px; }
.fn-sgo-h .ik { width: 34px; height: 34px; border-radius: 10px; display: grid; place-items: center; flex: none; font: 900 14px 'Inter', sans-serif;
  background: rgba(52,211,153,.18); color: var(--d-zals); }
.fn-sgo-h .t { flex: 1; min-width: 0; } .fn-sgo-h .t b { display: block; font-size: 14.5px; } .fn-sgo-h .t small { display: block; font-size: 12.5px; color: var(--d-d); }
.fn-sgo-h .t small b.sk { display: inline; font-size: 12.5px; color: var(--d-zals); }
a.nav-a.fn-sgo-a, a.nav-a.fn-sgo-a:hover { flex: none; font-size: 12.5px; font-weight: 700; color: var(--d-zals) !important; text-decoration: none !important;
  border: 1px solid color-mix(in srgb, var(--d-zf) 40%, transparent) !important; border-radius: 999px; padding: 4px 11px; }
a.nav-a.fn-sgo-a:hover { background: color-mix(in srgb, var(--d-zf) 14%, transparent); }
.fn-sgo-v { font-size: 11px; font-weight: 800; letter-spacing: .06em; text-transform: uppercase; color: var(--d-d); margin: 10px 0 2px; }
.fn-sgo-r { padding: 6px 0; border-top: 1px solid color-mix(in srgb, var(--d-t) 8%, transparent); }
.fn-sgo-v + .fn-sgo-r { border-top: 0; }
.fn-sgo-r .n { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; } .fn-sgo-r .n .fn-lg { width: 16px; height: 16px; }
.fn-sgo-r small { display: block; font-size: 12px; color: var(--d-d); margin-top: 1px; }
.fn-sgo .fn-tuks { padding: 6px 0 4px; font-size: 13px; line-height: 1.45; }
.fn-mc { background: var(--d-galva); border: 1px solid var(--d-b); border-radius: 18px; padding: 16px 18px; box-shadow: var(--d-kart-ena); margin: 0 0 12px; }   /* (v1.1.131) mačs */
.fn-mc-l { font-size: 10.5px; font-weight: 800; letter-spacing: .14em; text-transform: uppercase; color: var(--d-d); margin-bottom: 10px; }
.fn-mc-sb { display: grid; grid-template-columns: minmax(0, 1fr) auto minmax(0, 1fr); gap: 16px; align-items: center; }
.fn-mc-sb .tm b { display: block; font-size: 15px; color: var(--d-t); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.fn-mc-sb .tm small { display: block; font-size: 12.5px; color: var(--d-d); } .fn-mc-sb .tm small b { display: inline; font-size: 12.5px; }
.fn-mc-sb .tm.r { text-align: right; }
.fn-mc-sb .sc { text-align: center; } .fn-mc-sb .sc div { font: 800 32px 'Plus Jakarta Sans', 'Inter', sans-serif; letter-spacing: -.02em; color: var(--d-t); white-space: nowrap; }
.fn-mc-sb .sc i { font-style: normal; font-size: 16px; color: var(--d-d); font-weight: 600; } .fn-mc-sb .sc small { font-size: 12px; color: var(--d-d); }
.fn-mc .g { color: var(--d-zals) !important; } .fn-mc .r { color: var(--d-sark); }
.fn-mc-bar { height: 9px; border-radius: 6px; background: rgba(248,113,113,.75); overflow: hidden; margin: 12px 0 6px; }
.fn-mc-bar i { display: block; height: 100%; background: var(--d-zf); }
.fn-mc-z { display: flex; justify-content: space-between; gap: 10px; flex-wrap: wrap; font-size: 12.5px; color: var(--d-d); }
.fn-mc-pl { display: flex; gap: 8px; flex-wrap: wrap; margin-top: 10px; }
.fn-mc-p { font-size: 12px; border: 1px solid var(--d-b); border-radius: 999px; padding: 3px 10px; color: var(--d-t); }
.fn-mc-p.y { color: var(--d-dz); border-color: rgba(251,191,36,.45); } .fn-mc-p.g { border-color: rgba(52,211,153,.45); } .fn-mc-p.r { border-color: rgba(248,113,113,.45); }
.fn-mc-sc { overflow-x: auto; -webkit-overflow-scrolling: touch; }
.fn-mc-t2 { border-collapse: collapse; width: 100%; font-size: 13px; min-width: 640px; }
.fn-mc-t2 th { font-size: 10px; letter-spacing: .1em; text-transform: uppercase; color: var(--d-d); text-align: center; padding: 4px 6px 8px; font-weight: 800; }
.fn-mc-t2 td { text-align: center; padding: 7px 6px; border-top: 1px solid var(--d-b); color: var(--d-t); white-space: nowrap; font-variant-numeric: tabular-nums; }
.fn-mc-t2 .l { text-align: left; } .fn-mc-t2 td.l b { color: var(--d-t); } .fn-mc-t2 tr.vd td { color: var(--d-d); font-size: 12.5px; }
.fn-mc-t2 tr.vd td.g, .fn-mc-t2 tr.vd td.r { font-weight: 700; } .fn-mc-t2 tr.vd td.r { color: var(--d-sark); } .fn-mc-t2 td.pg { opacity: var(--d-pag); } .fn-mc-t2 td.tt { font-weight: 800; }
.fn-mc-t2 td.sd { box-shadow: inset 0 0 0 2px var(--d-c); border-radius: 6px; }
.fn-mc-o { display: inline-block; font-size: 10.5px; font-weight: 800; padding: 1px 6px; border-radius: 6px; background: rgba(52,211,153,.15); color: var(--d-zals); margin-left: 3px; }
.fn-mc-tip { margin-top: 12px; font-size: 12.5px; line-height: 1.5; padding: 9px 12px; border-radius: 12px; color: var(--d-t);
  background: color-mix(in srgb, var(--d-zf) 8%, transparent); border: 1px solid color-mix(in srgb, var(--d-zf) 32%, transparent); }
.fn-mc-tip small { color: var(--d-d); }
.fn-mc-kt td small { color: var(--d-d); font-size: 11.5px; margin-left: 4px; } .fn-mc-kt { min-width: 520px; }      /* (v1.1.133) kategorijas */
.fn-mc-pw { white-space: nowrap; } .fn-mc-pb { display: inline-block; width: 90px; height: 7px; border-radius: 4px; background: rgba(148,163,184,.18);
  vertical-align: middle; margin-right: 8px; overflow: hidden; } .fn-mc-pb i { display: block; height: 100%; border-radius: 4px; }
.fn-mc-pb i.g { background: var(--d-zf); } .fn-mc-pb i.r { background: #f87171; } .fn-mc-pb i.y { background: #fbbf24; }
.fn-mc-pw b.y { color: var(--d-dz); }
.fn-mc-t b { display: block; font-size: 15px; color: var(--d-t); } .fn-mc-t small { display: block; font-size: 12.5px; color: var(--d-d); margin-top: 2px; }
.fn-mc-k { background: var(--d-galva); border: 1px solid var(--d-b); border-radius: 18px; padding: 14px 18px; margin: 0 0 12px; }
.st-key-fn_mc_tuks, .st-key-fn_mc_kl { background: var(--d-galva); border: 1px solid var(--d-b); border-radius: 18px; padding: 14px 18px; margin: 0 0 12px; }
.st-key-fn_mc_kl { border-color: rgba(251,191,36,.55); } .st-key-fn_mc_kl small { display: block; font-size: 12.5px; color: var(--d-d); margin-top: 2px; }
.st-key-fn_mc_tuks > div:first-child, .st-key-fn_mc_kl > div:first-child { flex: 1 1 auto; min-width: 0; }
.st-key-fn_pret_red { background: var(--d-galva); border: 1px solid var(--d-b); border-radius: 18px; padding: 14px 18px 16px; margin: 0 0 12px; }
@media (max-width: 640px) {
  .fn-mc { padding: 14px; } .fn-mc-sb { grid-template-columns: 1fr 1fr; gap: 8px 12px; } .fn-mc-sb .sc { grid-column: 1 / -1; grid-row: 1; }
  .fn-mc-sb .sc div { font-size: 28px; } .st-key-fn_mc_tuks, .st-key-fn_mc_kl { flex-wrap: wrap; } }
.fn-kat-l { display: flex; flex-wrap: wrap; gap: 6px; margin: 6px 0 2px; } .fn-kat-l span { font-size: 12px; font-weight: 800; padding: 3px 9px;
  border-radius: 8px; border: 1px solid var(--d-b); color: var(--d-t); }
/* (v1.1.142) līgu pārslēgs B: aktīvās līgas kartīte; neredzama popover poga pārklāj visu kartīti */
.st-key-fn_lsw { position: relative; width: max-content; max-width: 100%; margin: -4px 0 14px; }
.fn-lsw-k { display: flex; align-items: center; gap: 12px; padding: 9px 14px 9px 10px; border-radius: 16px; border: 1px solid var(--d-b);
  background: var(--d-kart); box-shadow: var(--d-kart-ena); min-width: 260px; max-width: min(520px, 100%); }
.fn-lsw-t { min-width: 0; } .fn-lsw-t b { display: block; font-size: 15.5px; color: var(--d-t); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.fn-lsw-t small { display: block; font-size: 12px; color: var(--d-m); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.fn-lsw-c { margin-left: auto; padding-left: 10px; color: var(--d-d); display: flex; align-items: center; }
.st-key-fn_lsw:hover .fn-lsw-k { border-color: color-mix(in srgb, var(--d-cf) 55%, transparent); }
.st-key-fn_lsw [data-testid="stPopover"] { position: absolute !important; inset: 0; margin: 0 !important; z-index: 2; }
.st-key-fn_lsw [data-testid="stPopover"] > div, .st-key-fn_lsw [data-testid="stPopover"] button { width: 100% !important; height: 100% !important; }
.st-key-fn_lsw [data-testid="stPopover"] button { opacity: 0; cursor: pointer; }
.fn-pf { display: inline-grid; place-items: center; width: 32px; height: 32px; border-radius: 10px; font: 900 9.5px/1 Inter, sans-serif; letter-spacing: .02em;
  color: #fff; flex: none; }
.fn-pf.e { background: #e11d48; } .fn-pf.y { background: #7c3aed; } .fn-pf.f { background: #0284c7; } .fn-pf.m { background: #475569; font-size: 14px; }
/* izvēlne */
[data-testid="stPopoverBody"]:has(.st-key-fn_lsw_menu) { padding: 8px 8px 10px; }
@media (min-width: 641px) { [data-testid="stPopoverBody"]:has(.st-key-fn_lsw_menu) { width: 400px !important; } }      /* (v1.1.174) */
@media (min-width: 1001px) { body:has([class*="st-key-fn_mt_hd"]) [data-testid="stPopoverBody"]:has(.st-key-fn_lsw_menu) { width: 470px !important; } }
.st-key-fn_lsw_menu { gap: 2px !important; width: 100%; min-width: 0; }
.st-key-fn_lsw_menu [data-testid="stTextInput"] input { background: var(--d-flise) !important; color: var(--d-t) !important; }
.st-key-fn_lsw_menu [data-testid="stTextInput"] input::placeholder { color: var(--d-d) !important; opacity: 1 !important; }
.st-key-fn_lsw_menu [data-testid="InputInstructions"] { display: none; }
.st-key-fn_lsw_menu [data-testid="stForm"] { padding: 0; border: 0; }
.fn-kl { margin: 6px 0; padding: 10px 14px; border-radius: 12px; font-size: 13.5px; color: var(--d-t);
  background: color-mix(in srgb, var(--d-dzelt) 12%, transparent); border: 1px solid color-mix(in srgb, var(--d-dzelt) 45%, transparent); }
.st-key-fn_lsw_menu [data-testid="stTextInput"] > div > div, .st-key-fn_lsw_menu [data-baseweb="input"] { background: var(--d-flise) !important;
  border-color: var(--d-b) !important; }
.st-key-fn_lsw_menu [class*="st-key-fn_lsw_r"] { position: relative; border-radius: 12px; padding: 2px 4px; }
.st-key-fn_lsw_menu [class*="st-key-fn_lsw_r"]:hover { background: var(--d-seg-h); }
.st-key-fn_lsw_menu [class*="st-key-fn_lsw_r"] { flex-wrap: nowrap !important; }
.st-key-fn_lsw_menu [class*="st-key-fn_lsw_r"] > div:first-child { flex: 1 1 auto; min-width: 0; }
.st-key-fn_lsw_menu [class*="st-key-fn_lsw_r"] > div:first-child [data-testid="stMarkdownContainer"],
.st-key-fn_lsw_menu [class*="st-key-fn_lsw_r"] > div:first-child [data-testid="stMarkdown"] { min-width: 0; max-width: 100%; }
.fn-lsw-i { display: flex; align-items: center; gap: 11px; padding: 8px 4px; min-height: 48px; max-width: 100%; overflow: hidden; }
.fn-lsw-i > div { min-width: 0; }
.fn-lsw-i b { display: block; font-size: 14px; color: var(--d-t); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.fn-lsw-i small { display: block; font-size: 11.5px; color: var(--d-d); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.fn-lsw-i i { margin-left: auto; font-style: normal; font-weight: 900; color: var(--d-c); padding-right: 6px; }
/* "Open" poga pārklāj visu rindu (bez ✎) */
.st-key-fn_lsw_menu [class*="st-key-fn_lsw_o"] { position: absolute !important; left: 0; top: 0; bottom: 0; right: 0; width: auto !important;
  height: auto !important; z-index: 1; }
.st-key-fn_lsw_menu [class*="st-key-fn_lsw_o"] > div, .st-key-fn_lsw_menu [class*="st-key-fn_lsw_o"] [data-testid="stButton"] {
  width: 100% !important; height: 100% !important; }
.st-key-fn_lsw_menu [class*="st-key-fn_lsw_o"] button { width: 100% !important; height: 100% !important; opacity: 0; cursor: pointer; }
.st-key-fn_lsw_menu [class*="st-key-fn_lsw_r"] [data-testid="stMarkdownContainer"] { margin: 0 !important; }      /* teksts precīzi rindas vidū */
.st-key-fn_lsw_menu [class*="st-key-fn_lsw_o"] button:disabled { cursor: default; }
.fn-lsw-o { font-size: 11.5px; color: var(--d-d); line-height: 1.45; margin: 2px 0 6px; }
/* (v1.1.142) Overview: līgu kartītes + To do */
.fn-lcg { display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 12px; margin: 2px 0 14px; }
a.fn-lc { display: block; padding: 14px; border-radius: 18px; border: 1px solid var(--d-b); background: var(--d-kart); box-shadow: var(--d-kart-ena);
  color: var(--d-t) !important; text-decoration: none !important; transition: border-color .15s; }
a.fn-lc:hover { border-color: color-mix(in srgb, var(--d-cf) 55%, transparent); }
.fn-lc .hd { display: flex; gap: 10px; align-items: center; } .fn-lc .hd > div { min-width: 0; }
.fn-lc .hd b { display: block; font-size: 14.5px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.fn-lc .hd small { display: block; color: var(--d-d); font-size: 11.5px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.fn-lc .mu { display: grid; grid-template-columns: minmax(0, 1fr) auto; align-items: center; column-gap: 8px; row-gap: 2px; margin-top: 12px;
  padding: 10px 12px; border-radius: 12px; background: var(--d-flise); min-height: 62px; }
.fn-lc .mu .s { grid-column: 1; grid-row: 1; font: 800 19px Inter, sans-serif; font-variant-numeric: tabular-nums; white-space: nowrap; }
.fn-lc .mu small { grid-column: 1 / -1; grid-row: 2; color: var(--d-d); font-size: 11.5px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.fn-lc .mu .w { grid-column: 2; grid-row: 1; justify-self: end; font: 800 11.5px Inter, sans-serif; padding: 3px 8px; border-radius: 8px; white-space: nowrap; }
.fn-lc .w.g { background: color-mix(in srgb, var(--d-zf) 16%, transparent); color: var(--d-zals); }
.fn-lc .w.r { background: color-mix(in srgb, var(--d-sf) 16%, transparent); color: var(--d-sark); }
.fn-lc .w.a { background: color-mix(in srgb, var(--d-dzelt) 16%, transparent); color: var(--d-dzelt-t); }
.fn-lc .ft { display: flex; gap: 14px; align-items: center; margin-top: 10px; font-size: 12px; color: var(--d-d); }
.fn-lc .ft b { color: var(--d-t); }
.fn-lc .ft .td { margin-left: auto; font-weight: 800; font-size: 11px; padding: 2px 8px; border-radius: 7px; background: color-mix(in srgb, var(--d-dzelt) 16%, transparent); color: var(--d-dzelt-t); }
.fn-lc .ft .td.z { background: color-mix(in srgb, var(--d-zf) 14%, transparent); color: var(--d-zals); }
.st-key-fn_td { border: 1px solid var(--d-b); border-radius: 18px; background: var(--d-kart); box-shadow: var(--d-kart-ena); padding: 10px 8px 6px; gap: 4px !important; }
.st-key-fn_td_h { padding: 0 8px; }
.st-key-fn_td_h > div:last-child { margin-left: auto; }
.st-key-fn_td_sel { width: 240px; max-width: 100%; margin-left: auto; }
.st-key-fn_td_sel [data-baseweb="select"] > div { background: var(--d-flise) !important; border-color: var(--d-b) !important; border-radius: 12px; }
.fn-td-v { font: 800 18px Inter, sans-serif; color: var(--d-t); white-space: nowrap; }
.fn-td-v span { font-size: 11px; font-weight: 800; padding: 2px 7px; border-radius: 7px; background: var(--d-flise); color: var(--d-d); vertical-align: 3px; margin-left: 4px; }
.fn-td-r { display: flex; gap: 12px; align-items: flex-start; padding: 11px 10px; }
.fn-td-r + .fn-td-r { border-top: 1px solid var(--d-b2); }
.fn-td-r .ic { flex: none; width: 32px; height: 32px; border-radius: 10px; display: grid; place-items: center; font-size: 15px; font-weight: 900; }
.fn-td-r .ic.r { background: color-mix(in srgb, var(--d-sf) 15%, transparent); color: var(--d-sark); }
.fn-td-r .ic.a { background: color-mix(in srgb, var(--d-dzelt) 15%, transparent); color: var(--d-dzelt-t); }
.fn-td-r .ic.g { background: color-mix(in srgb, var(--d-zf) 15%, transparent); color: var(--d-zals); }
.fn-td-r .ic.c { background: color-mix(in srgb, var(--d-cf) 15%, transparent); color: var(--d-c); }
.fn-td-r .tx { flex: 1; min-width: 0; font-size: 13.5px; line-height: 1.4; color: var(--d-t); }
.fn-td-r .tx b { font-weight: 700; } .fn-td-r .tx p { margin: 3px 0 0; color: var(--d-d); font-size: 12px; line-height: 1.45; }
.fn-td-r .tx small { color: var(--d-d); }
.fn-td-r .pr { font: 800 9.5px Inter, sans-serif; letter-spacing: .12em; text-transform: uppercase; margin-right: 7px; }
.fn-td-r .pr.r { color: var(--d-sark); } .fn-td-r .pr.a { color: var(--d-dzelt-t); } .fn-td-r .pr.g { color: var(--d-zals); } .fn-td-r .pr.c { color: var(--d-c); }
a.fn-td-go { flex: none; align-self: center; color: var(--d-c) !important; font-weight: 800; font-size: 12px; white-space: nowrap; text-decoration: none !important;
  border: 1px solid color-mix(in srgb, var(--d-cf) 45%, transparent); padding: 5px 10px; border-radius: 10px; }
a.fn-td-go:hover { background: color-mix(in srgb, var(--d-cf) 10%, transparent); }
.fn-ov-x { margin-bottom: 12px; }
.fn-ov-l > div { display: flex; justify-content: space-between; gap: 10px; padding: 6px 0; font-size: 13px; color: var(--d-d); }
.fn-ov-l > div + div { border-top: 1px solid var(--d-b2); } .fn-ov-l b { color: var(--d-t); text-align: right; }
.fn-ov-fa { padding: 6px 0; } .fn-ov-fa + .fn-ov-fa { border-top: 1px solid var(--d-b2); }
.fn-ov-fa b { font-size: 13.5px; } .fn-ov-fa small { display: block; font-size: 11.5px; color: var(--d-d); } .fn-ov-fa .g { color: var(--d-zals); }
@media (max-width: 640px) {
  .fn-lcg { display: flex; overflow-x: auto; scroll-snap-type: x mandatory; gap: 10px; margin-right: -.8rem; padding-right: .8rem; scrollbar-width: none; }
  .fn-lcg::-webkit-scrollbar { display: none; }
  .fn-lcg > a.fn-lc { flex: 0 0 84%; scroll-snap-align: start; }
  .fn-lcg > a.fn-lc:only-child { flex-basis: 100%; }
  .fn-td-r { flex-wrap: wrap; padding: 10px 6px; } .fn-td-r .tx { flex: 1 1 calc(100% - 46px); } a.fn-td-go { margin-left: 44px; }
  .st-key-fn_td_h { flex-wrap: wrap; } .st-key-fn_td_h > div:last-child { margin-left: 0; width: 100%; overflow-x: auto; }
}
/* (v1.1.146) vienkāršotais Overview */
.fn-hero { display: flex; flex-wrap: wrap; align-items: center; gap: 8px 20px; padding: 12px 16px; border-radius: 16px; border: 1px solid var(--d-b);
  background: var(--d-kart); margin: 0 0 14px; font-size: 13px; color: var(--d-d); }
.fn-hero > b { font-size: 15px; color: var(--d-t); } .fn-hero span b { color: var(--d-t); }
.fn-hero i.vg { font-style: normal; font: 800 11px Inter, sans-serif; padding: 3px 8px; border-radius: 8px;
  background: color-mix(in srgb, var(--d-zf) 15%, transparent); color: var(--d-zals); }
a.fn-hero-go { margin-left: auto; color: var(--d-c) !important; font-weight: 800; text-decoration: none !important; }
.fn-sec { display: flex; align-items: baseline; gap: 10px; margin: 6px 0 8px; flex-wrap: wrap; }
.fn-sec h3 { font: 800 18px Inter, sans-serif; margin: 0; padding: 0; color: var(--d-t); } .fn-sec > span { color: var(--d-d); font-size: 12.5px; }
.fn-sec h3 .fn-nb { display: inline-block; position: relative; top: -8px; box-sizing: border-box; min-width: 18px; height: 18px; padding: 0 5px; margin-left: 2px; border-radius: 9px; background: #e0242a; color: #fff; font: 800 11.5px/18px Inter, sans-serif; text-align: center; font-variant-numeric: tabular-nums; letter-spacing: 0; cursor: default; }      /* (v1.1.186) uzdevumu skaits Action feed virsrakstā – kā telefona lietotnēm */
/* (v1.1.187) zvaniņš: ziņas telefonā (zinas.py); ieslēgts – aizpildīts */
.fn-sec .fn-zin { margin-left: auto; align-self: center; display: inline-flex; align-items: center; gap: 6px; padding: 5px 12px 5px 9px; border-radius: 99px; border: 1px solid var(--d-b);
  color: var(--d-d); font: 700 12.5px/1.2 Inter, sans-serif; cursor: pointer; white-space: nowrap; -webkit-user-select: none; user-select: none; }
.fn-zin svg { flex: none; width: 15px; height: 15px; } .fn-zin:hover { color: var(--d-t); border-color: color-mix(in srgb, var(--d-cf) 45%, transparent); }
.fn-zin[data-sis="1"] { color: var(--d-c); border-color: color-mix(in srgb, var(--d-cf) 45%, transparent); } .fn-zin[data-sis="1"] svg { fill: currentColor; }
.fn-zin:focus-visible { outline: 2px solid var(--d-c); outline-offset: 2px; }
.fn-sec a { margin-left: auto; color: var(--d-c) !important; font-weight: 800; font-size: 13px; text-decoration: none !important; }
.fn-dn, .fn-bp { border: 1px solid var(--d-b); border-radius: 18px; background: var(--d-kart); box-shadow: var(--d-kart-ena); padding: 2px 6px; }
.fn-dn-r { display: flex; gap: 12px; align-items: center; padding: 12px 8px; }
.fn-dn-r + .fn-dn-r { border-top: 1px solid var(--d-b2); }
.fn-dn-r .dot { flex: none; width: 9px; height: 9px; border-radius: 50%; }
.fn-dn-r .dot.r { background: var(--d-sf); } .fn-dn-r .dot.a { background: var(--d-dzelt); } .fn-dn-r .dot.g { background: var(--d-zf); } .fn-dn-r .dot.c { background: var(--d-cf); }
.fn-dn-r .lg { flex: none; width: 96px; font: 800 10px Inter, sans-serif; padding: 3px 6px; border-radius: 7px; background: var(--d-flise); color: var(--d-d);
  text-align: center; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.fn-dn-r .tx { flex: 1; min-width: 0; font-size: 13.5px; line-height: 1.4; color: var(--d-t); } .fn-dn-r .tx b { font-weight: 700; }
.fn-dn-r .tx p { margin: 3px 0 0; color: var(--d-d); font-size: 12px; line-height: 1.45; }
.fn-dn-r .tx small { color: var(--d-d); }
.st-key-fn_dn_vairak details { border: 0 !important; background: transparent !important; } .st-key-fn_dn_vairak summary { color: var(--d-c) !important; font-weight: 800; }
.fn-bp-r { display: flex; align-items: center; gap: 11px; padding: 10px 8px; }
.fn-bp-r + .fn-bp-r { border-top: 1px solid var(--d-b2); }
.fn-bp-r img { width: 34px; height: 34px; border-radius: 50%; object-fit: cover; flex: none; }
.fn-bp-r .tx { flex: 1; min-width: 0; } .fn-bp-r .tx b { font-size: 14px; } .fn-bp-r .tx small { display: block; font-size: 11.5px; color: var(--d-d); }
.fn-bp-r .v { text-align: right; font: 800 16px Inter, sans-serif; color: var(--d-zals); white-space: nowrap; }
.fn-bp-r .v small { display: block; font: 600 10.5px Inter, sans-serif; color: var(--d-d); max-width: 110px; overflow: hidden; text-overflow: ellipsis; }
a.fn-bp-try { flex: none; font: 800 10.5px Inter, sans-serif; letter-spacing: .06em; padding: 4px 8px; border-radius: 7px; text-decoration: none !important;
  color: var(--d-c) !important; border: 1px solid color-mix(in srgb, var(--d-cf) 45%, transparent); }
.fn-ov-pogas { display: flex; flex-wrap: wrap; gap: 8px; margin: 14px 0 6px; }
.fn-ov-pogas a { border: 1px solid var(--d-b); border-radius: 12px; padding: 9px 14px; font-weight: 700; font-size: 13px; color: var(--d-t) !important;
  background: var(--d-kart); text-decoration: none !important; }
.fn-ov-pogas a:hover { border-color: color-mix(in srgb, var(--d-cf) 55%, transparent); }
@media (max-width: 640px) {
  .fn-dn-r { flex-wrap: wrap; padding: 11px 4px; gap: 6px 10px; } .fn-dn-r .lg { width: auto; max-width: 160px; }
  .fn-dn-r .tx { flex: 1 1 100%; order: 3; } .fn-dn-r a.fn-td-go { order: 4; margin-left: 0; } a.fn-hero-go { margin-left: 0; }
  .fn-bp-r .v small { max-width: 120px; }
}
/* (v1.1.147) līgas krāsa: tonis + stūru akcenti (augšā pa labi, apakšā pa kreisi) */
.fn-kk { position: relative; overflow: hidden; border: 0 !important;
  background: linear-gradient(135deg, color-mix(in srgb, var(--k) 28%, var(--d-kart)), color-mix(in srgb, var(--k2, var(--k)) 10%, var(--d-kart)) 80%) !important; }
/* (v1.1.174) siltās krāsas (Gold, Yellow, Lime, Orange un pāri ar tām) tumši zilajā izskatījās brūnganas: fons paliek zils, krāsa spīd stūros. .gd-lkr – tā pati kartīte pamācībā */
html:not(.gaiss) :is(.fn-kk, .gd-lkr):is([style*="#fbbf24"], [style*="#fde047"], [style*="#a3e635"], [style*="#fb923c"]) { background: radial-gradient(75% 150% at 100% 0%, color-mix(in srgb, var(--k2, var(--k)) 24%, transparent), transparent 70%),
  radial-gradient(75% 150% at 0% 100%, color-mix(in srgb, var(--k) 24%, transparent), transparent 70%), rgba(9,14,66,.72) !important; box-shadow: inset 0 0 0 1px var(--d-b); }
html:not(.gaiss) [class*="st-key-fn_mt_hd"] .fn-kk { box-shadow: none !important; }
/* (v1.1.155) stūri: biezāki un košāki, motīviem – krāsu pāreja; k2 = otrā krāsa */
.fn-kk { --ka: var(--k); --kb: var(--k2, var(--k)); }
.fn-kk::before, .fn-kk::after { content: ""; position: absolute; inset: 0; z-index: 1; pointer-events: none; border-radius: inherit; padding: 4px;
  -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0); -webkit-mask-composite: xor;
  mask: linear-gradient(#000 0 0) content-box exclude, linear-gradient(#000 0 0); }
.fn-kk::before { background: linear-gradient(90deg, transparent calc(100% - min(170px, 46%)), var(--ka) calc(100% - min(170px, 46%) + 1px), var(--kb)); clip-path: inset(0 0 calc(100% - min(50px, 58%)) 50%); }
.fn-kk::after { background: linear-gradient(90deg, var(--kb), var(--ka) min(170px, 46%), transparent calc(min(170px, 46%) + 1px)); clip-path: inset(calc(100% - min(50px, 58%)) 50% 0 0); }
/* (v1.1.164) stūru animācija (kodols/navigacija.py, sturi): tās laikā parastos stūrus aizstāj zīmējums kartītes iekšpusē */
.fn-kk.ka-on::before, .fn-kk.ka-on::after { opacity: 0 !important; } .fn-kk.ka-on { overflow: visible !important; z-index: 2; isolation: isolate; }
/* (v1.1.165) rezultāts spēļu laikā (tiesraide.py): slēptā poga, sarkanais punkts un jaunais skaitlis brīdī, kad iedegas vārtu gaisma */
.stApp [data-testid="stLayoutWrapper"]:has(> [class*="st-key-fn_live_"]), .stApp [class*="st-key-fn_live_"] { display: none !important; }
.fn-lv { display: inline-block; width: 7px; height: 7px; margin-left: 6px; border-radius: 50%; background: #ff4d5e; vertical-align: 1px; animation: fnLv 2.4s ease-in-out infinite; }
@keyframes fnLv { 50% { opacity: .3; } }
.fn-rz { transition: color .5s; } .fn-rz.uz { color: var(--d-lv) !important; font-weight: 800; }
@media (prefers-reduced-motion: reduce) { .fn-lv { animation: none; } }
html.gaiss .fn-kk { --ka: color-mix(in srgb, var(--k) 82%, #0b1f4a); --kb: color-mix(in srgb, var(--k2, var(--k)) 82%, #0b1f4a); }
.fn-lk { display: flex; align-items: center; gap: 12px; padding: 13px 16px; border-radius: 14px; }
.fn-lk > div { min-width: 0; } .fn-lk b { display: block; font-size: 15.5px; color: var(--d-t); } .fn-lk small { display: block; font-size: 12px; color: var(--d-m); }
.st-key-fn_lk { gap: 10px !important; } .st-key-fn_lk_r > div:first-child { flex: 1 1 auto !important; min-width: 0; }
.st-key-fn_lk [data-testid="stForm"] { padding: 12px 14px !important; border: 1px solid var(--d-b) !important; border-radius: 14px; background: var(--d-flise); }
.st-key-fn_lk [data-testid="InputInstructions"] { display: none; }
.st-key-fn_lk [data-testid="stBaseButton-secondaryFormSubmit"] { background: var(--d-flise) !important; color: var(--d-t) !important; border: 1px solid var(--d-b) !important; }
.st-key-fn_lk label p { color: var(--d-d) !important; font-size: 12px !important; }
/* (v1.1.149) My team: rīkjosla, mačs vienā kartītē, sastāva ESPN vieta */
[class*="st-key-fn_mt_tb"] { flex-wrap: wrap !important; row-gap: 8px !important; margin: -14px 0 2px !important; }
[class*="st-key-fn_mt_tb"] > div { width: auto !important; flex: none !important; }
[class*="st-key-fn_mt_tb"] [class*="st-key-pg_fan_k_ned"] .pg-lab { display: none; }
.fn-mt-st { display: flex; gap: 6px; flex-wrap: wrap; align-items: center; min-height: 40px; }
.fn-mt-st .fn-sz { font-size: 11.5px; padding: 3px 9px; }
.fn-iest-st .fn-iest-vecs { margin: 0 0 8px; }
.fn-mc.fn-mc1 .fn-mc-sc { margin-top: 14px; border-top: 1px solid var(--d-b); padding-top: 4px; }
.fn-mc-t2 th.l { text-align: left; font-size: 10.5px; letter-spacing: .08em; text-transform: uppercase; color: var(--d-d); white-space: nowrap; }
.fn-sl { display: inline-block; font: 800 10px Inter, sans-serif; padding: 2px 6px; border-radius: 5px; background: var(--d-flise); color: var(--d-d); letter-spacing: .03em; }
.fn-sl.bn { background: rgba(148,163,184,.14); } .fn-sl.ir { background: rgba(248,113,113,.10); color: var(--d-sark); }
.fn-sl.w { background: rgba(248,113,113,.2); color: var(--d-sark); } .fn-sl.t { background: rgba(34,211,238,.14); color: var(--d-c); }
.fn-tb tr.fn-hl td { background: rgba(248,113,113,.07) !important; } html.gaiss .fn-tb tr.fn-hl td { background: rgba(220,38,38,.06) !important; }
.fn-tb tr.fn-tr-t td { background: rgba(34,211,238,.06) !important; }
.fn-tb tr.fn-hl td:first-child { background: color-mix(in srgb, #f87171 7%, var(--d-galva)) !important; } html.gaiss .fn-tb tr.fn-hl td:first-child { background: color-mix(in srgb, #dc2626 6%, var(--d-galva)) !important; } .fn-tb tr.fn-tr-t td:first-child { background: color-mix(in srgb, #22d3ee 6%, var(--d-galva)) !important; }      /* (v1.1.170) pielīpošā šūna necaurspīdīga – telefonā zem vārda vairs nespīd cauri ritinātie skaitļi */
.fn-tb td.sd { background: rgba(34,211,238,.06); } .fn-tb th.sd { background: linear-gradient(rgba(34,211,238,.08), rgba(34,211,238,.08)), var(--d-galva) !important; }
.fn-ros-v { margin-top: 18px; } .fn-ros-v span b { color: var(--d-t, inherit); }
/* (v1.1.156) atlikušie papildinājumi, waivers; tabulā – forma, periods, vārtsarga statuss */
.fn-wv { display: inline-block; font: 800 9.5px Inter, sans-serif; letter-spacing: .05em; padding: 3px 6px; border-radius: 5px; background: rgba(251,191,36,.16); color: var(--d-dz); vertical-align: 2px; white-space: nowrap; }
html.gaiss .fn-wv { color: var(--d-dz); background: rgba(217,119,6,.14); }
.fn-ti b small { font-weight: 500; }
.fn-al { font-size: 12px; font-weight: 700; color: var(--d-d); white-space: nowrap; } .fn-al b { color: var(--d-t); }
.fn-al u { display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-left: 4px; background: rgba(148,163,184,.3); text-decoration: none; }
.fn-al u.on { background: #22d3ee; } html.gaiss .fn-al u.on { background: #0891b2; } .fn-al.z b { color: var(--d-sark); }
.fn-cd { font-variant-numeric: tabular-nums; white-space: nowrap; text-transform: none; letter-spacing: .02em; } .fn-cd.driz { color: var(--d-sark); }      /* (v1.1.163) atskaite līdz spēlei */
.fn-mc-c.rr { border-color: rgba(248,113,113,.5); color: var(--d-sark); background: rgba(248,113,113,.08); } .fn-mc-c.rr b { color: var(--d-sark); }
.fn-tb .fn-nm small:has(.fn-fo, .fn-wv, .fn-sgz, .fn-lo) { display: flex; flex-wrap: wrap; align-items: center; gap: 3px 4px; white-space: normal !important; overflow: visible !important; } .fn-tb .fn-nm small:has(.fn-fo, .fn-wv, .fn-sgz, .fn-lo) > * { margin-left: 0; margin-right: 0; }
.fn-fo { display: inline-block; font: 800 9.5px Inter, sans-serif; letter-spacing: .03em; padding: 3px 6px; border-radius: 5px; margin-left: 6px; white-space: nowrap; background: rgba(52,211,153,.13); color: var(--d-zals); }
.fn-fo.h { background: rgba(251,146,60,.16); color: var(--d-or); } .fn-fo.c { background: rgba(96,165,250,.16); color: #60a5fa; } .fn-fo.m { background: rgba(148,163,184,.16); color: var(--d-d); }
/* (v1.1.187) loma: tikko uz PP1 vai augšējām maiņām (↑) / no tām nost (↓) */
.fn-lo { display: inline-block; font: 800 9.5px Inter, sans-serif; letter-spacing: .03em; padding: 3px 5px 3px 6px; border-radius: 5px; margin-left: 6px; white-space: nowrap; color: var(--d-zals); box-shadow: inset 0 0 0 1px currentColor; }
.fn-lo.dn { color: var(--d-sark); } .fn-lo i { font-style: normal; margin-left: 2px; }
html.gaiss .fn-fo { color: var(--d-zals); } html.gaiss .fn-fo.h { color: var(--d-or); } html.gaiss .fn-fo.c { color: #1d4ed8; } html.gaiss .fn-fo.m { color: #475569; }
.fn-per { display: block; font: 800 9px Inter, sans-serif; letter-spacing: .05em; color: var(--d-c); white-space: nowrap; margin-top: 2px; }
.fn-ro.ok { background: rgba(52,211,153,.16); color: var(--d-zals); }
.fn-ro.lk { background: transparent; border: 1px dashed rgba(251,191,36,.7); color: var(--d-dz); padding: 2px 5px; } html.gaiss .fn-ro.lk { color: var(--d-dz); border-color: rgba(180,83,9,.6); }
.fn-ro sup { font-size: 8px; font-weight: 800; color: var(--d-dz); margin-left: 2px; line-height: 0; }
.fn-lig { white-space: nowrap; }
html.gaiss .fn-kk { background: linear-gradient(135deg, color-mix(in srgb, var(--k) 20%, #fff), color-mix(in srgb, var(--k2, var(--k)) 10%, #fff) 80%) !important; }
.st-key-fn_lsw:hover .fn-lsw-k.fn-kk { filter: brightness(1.08); }
/* (v1.1.151) My team: H2 josla, P3 mačs, C1 kategorijas, L3 labā kolonna */
[class*="st-key-fn_mt_hd"] { flex-wrap: wrap !important; row-gap: 10px !important; padding: 0 !important; margin: -6px 0 2px !important;
  border: 1px solid var(--d-b); border-radius: 18px; background: var(--d-galva); box-shadow: var(--d-kart-ena); overflow: visible; }
[class*="st-key-fn_mt_hd"] > div { width: auto !important; }
[class*="st-key-fn_mt_hd"] > div:last-child { margin-left: auto; }
[class*="st-key-fn_mt_tb"] [class*="st-key-fn_popi"] [data-testid="stPopover"] { margin: 0 !important; }
[class*="st-key-fn_mt_hd"] > div:first-child { flex: 0 1 470px !important; min-width: 0; }
[class*="st-key-fn_mt_hd"] .st-key-fn_lsw { margin: 0 !important; width: 100%; min-width: 0; }
[class*="st-key-fn_mt_hd"] .fn-lsw-k { border-radius: 17px 0 0 17px; min-height: 64px; border: 0 !important; }
[class*="st-key-fn_mt_tb"] { margin: 0 12px 0 auto !important; padding: 8px 0; flex-wrap: wrap !important; row-gap: 8px !important; }
[class*="st-key-fn_mt_tb"] > div { width: auto !important; flex: none !important; }
[class*="st-key-fn_mt_tb"] [class*="st-key-pg_fan_k_ned"] .pg-lab { display: none; }
/* (v1.1.153) ikonu pogas: kvadrāts 42×42, ikona tieši centrā (teksts paslēpts pavisam, arī tā atstarpe) */
.st-key-fan_liga_atj button, .st-key-fan_iest_mainit button, [class*="st-key-fn_mt_tb"] [class*="st-key-fn_popi"] [data-testid="stPopoverButton"] { width: 42px !important; min-width: 42px !important; height: 42px !important; min-height: 42px !important; padding: 0 !important; margin: 0 !important;
  display: grid !important; place-items: center !important; border-radius: 12px !important; }
.st-key-fan_liga_atj button [data-testid="stMarkdownContainer"], .st-key-fan_iest_mainit button [data-testid="stMarkdownContainer"], [class*="st-key-fn_mt_tb"] [class*="st-key-fn_popi"] [data-testid="stPopoverButton"] [data-testid="stMarkdownContainer"] { display: none !important; }
.st-key-fan_liga_atj button *, .st-key-fan_iest_mainit button *, [class*="st-key-fn_mt_tb"] [class*="st-key-fn_popi"] [data-testid="stPopoverButton"] * { gap: 0 !important; margin: 0 !important; }
.st-key-fan_liga_atj button [data-testid="stIconMaterial"], .st-key-fan_iest_mainit button [data-testid="stIconMaterial"], [class*="st-key-fn_mt_tb"] [class*="st-key-fn_popi"] [data-testid="stPopoverButton"] [data-testid="stIconMaterial"] { font-size: 21px !important; width: 21px !important; height: 21px !important; line-height: 21px !important; color: var(--d-c) !important; }
.st-key-fan_iest_mainit button[data-testid="stBaseButton-primary"] [data-testid="stIconMaterial"] { color: inherit !important; }
.st-key-fan_liga_atj button:hover, .st-key-fan_iest_mainit button:hover, [class*="st-key-fn_mt_tb"] [class*="st-key-fn_popi"] [data-testid="stPopoverButton"]:hover { border-color: color-mix(in srgb, var(--d-cf) 60%, transparent) !important; background: color-mix(in srgb, var(--d-cf) 10%, transparent); }
[class*="st-key-fn_mt_tb"] [data-testid="stPopoverButton"] > div > div:last-child:not(:first-child) { display: none !important; }
[class*="st-key-fn_mt_tb"] { gap: 10px !important; align-items: center !important; }
.fn-lsw-s { margin-top: 3px; } .fn-mt-s { color: var(--d-zals); font-weight: 700; } .fn-mt-s.k { color: var(--d-dz); } .fn-mt-s.l { color: var(--d-d); font-weight: 600; }
.fn-mt-s i { display: inline-block; width: 6px; height: 6px; border-radius: 50%; background: #34d399; margin-right: 5px; vertical-align: 1px; box-shadow: 0 0 0 3px rgba(52,211,153,.18); }
html.gaiss .fn-mt-s i { background: #059669; }
.fn-mc2 { background: var(--d-galva); border: 1px solid var(--d-b); border-radius: 20px; padding: 16px 18px; box-shadow: var(--d-kart-ena); margin-bottom: 8px; }
.fn-sb { display: grid; grid-template-columns: 1fr auto 1fr; gap: 16px; align-items: center; margin-top: 8px; }
.fn-sb .tp { display: flex; align-items: center; gap: 11px; min-width: 0; } .fn-sb .tp.r { flex-direction: row-reverse; text-align: right; }
.fn-sb .av { width: 44px; height: 44px; border-radius: 14px; display: grid; place-items: center; font: 900 14px Inter, sans-serif; flex: none;
  background: color-mix(in srgb, var(--k, #22d3ee) 22%, transparent); color: color-mix(in srgb, var(--k, #22d3ee) 80%, #fff); }
html.gaiss .fn-sb .av { color: color-mix(in srgb, var(--k, #22d3ee) 34%, #0b1f4a); } .fn-sb .av.g { font-size: 12px; letter-spacing: -.02em; }
.fn-sb .av.o, html.gaiss .fn-sb .av.o { background: rgba(248,113,113,.18); color: var(--d-sark); }
.fn-sb .tp b { display: block; font-size: 15px; color: var(--d-t); } .fn-sb .tp > div > b { line-height: 1.25; overflow: hidden; overflow-wrap: anywhere; display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 3; }      /* (v1.1.174) garš nosaukums – vairākās rindās, ne ar "…" */
.fn-sb .tp b em { font-style: normal; font-weight: 600; font-size: 12px; color: var(--d-d); }
.fn-sb .tp > div { min-width: 0; } .fn-sb .tp small { color: var(--d-d); font-size: 12px; display: block; line-height: 1.35; } .fn-sb .tp small b { display: inline; font-size: 12px; }
.fn-sb .big { text-align: center; } .fn-sb .big .n { white-space: nowrap; font: 900 40px Inter, sans-serif; letter-spacing: -.04em; line-height: 1; color: var(--d-t); }
.fn-sb .big .n i { font-style: normal; font-size: 20px; font-weight: 600; color: var(--d-d); margin: 0 10px; }
.fn-sb .big .g { color: var(--d-zf); } .fn-sb .big small { color: var(--d-d); font-size: 12px; }
.fn-mc-ch { display: flex; gap: 8px; flex-wrap: wrap; justify-content: center; margin: 18px 0 16px; }
.fn-mc-ch + .fn-tug-h { border-top: 1px solid var(--d-b2); padding-top: 14px; margin-top: 0; }
/* (v1.1.157) līgas kartīte tieši joslas augstumā arī tad, ja līga ir tikai viena (Streamlit teksta blokam ir -16px apakšā) */
.st-key-fn_lsw { gap: 0 !important; } .st-key-fn_lsw [data-testid="stMarkdownContainer"]:has(> .fn-lsw-k) { margin-bottom: 0 !important; }
.fn-mc-c { font-size: 12px; padding: 6px 11px; border-radius: 99px; background: var(--d-flise); border: 1px solid var(--d-b); color: var(--d-d); }
.fn-mc-c b { color: var(--d-t); } .fn-mc-c b.g { color: var(--d-zals); } .fn-mc-c b.r { color: var(--d-sark); } .fn-mc-c b.y { color: var(--d-dz); }
.fn-mc-c.y { border-color: rgba(251,191,36,.45); color: var(--d-dz); background: rgba(251,191,36,.06); } .fn-mc-c.g { color: var(--d-zals); } .fn-mc-c.r { color: var(--d-sark); }
.fn-rc-sc { overflow-x: auto; margin-top: 8px; } .fn-rc-in { min-width: 540px; }
.fn-rc text { font: 700 11px Inter, sans-serif; text-anchor: middle; fill: var(--d-d); } .fn-rc text.vl { fill: var(--d-t); font-size: 12px; }
.fn-rc text.nt { font-weight: 500; font-size: 10.5px; } .fn-rc text.ah { fill: var(--d-zals); text-anchor: start; font-weight: 800; } .fn-rc text.bh { fill: var(--d-sark); text-anchor: start; font-weight: 800; }
.fn-rc .nl { stroke: var(--d-x); stroke-dasharray: 4 5; } .fn-rc .ln { fill: none; stroke: var(--d-cf); stroke-width: 3; stroke-linejoin: round; }
.fn-rc circle.g { fill: var(--d-zf); } .fn-rc circle.r { fill: var(--d-sf); }
.fn-rds { display: grid; grid-template-columns: repeat(7, 1fr); gap: 6px; margin-top: 4px; }
.fn-rd { text-align: center; padding: 8px 4px; border-radius: 12px; border: 1px solid var(--d-b); background: var(--d-flise); display: flex; flex-direction: column; gap: 1px; }
.fn-rd small { font: 800 10.5px Inter, sans-serif; letter-spacing: .06em; color: var(--d-d); text-transform: uppercase; }
.fn-rd b { font: 800 14px Inter, sans-serif; color: var(--d-t); } .fn-rd span { font-size: 11px; color: var(--d-d); }
.fn-rd em { font-style: normal; font: 800 10.5px Inter, sans-serif; color: var(--d-dz); } .fn-rd em.z { color: var(--d-d); font-weight: 600; } .fn-rd em.z.lv { color: var(--d-lv); font-weight: 800; }
.fn-rd.sd { border-color: rgba(34,211,238,.5); background: rgba(34,211,238,.07); } .fn-rd.pg { opacity: var(--d-pag); }
.fn-mc-lg { color: var(--d-d); font-size: 11.5px; margin: 6px 0 2px; }
.fn-mc2 .fn-mc-tip { margin-top: 12px; }
.fn-tug { display: grid; grid-template-columns: minmax(110px,1.1fr) 64px minmax(120px,3fr) 64px 64px; gap: 10px; align-items: center; padding: 7px 0; border-bottom: 1px solid var(--d-b2); font-size: 13px; }
.fn-tug .c b { display: block; color: var(--d-t); } .fn-tug .c small { color: var(--d-d); font-size: 11px; }
.fn-tug .v { text-align: center; color: var(--d-m); } .fn-tug .v.tt { color: var(--d-t); font-weight: 800; }
.fn-tug .tr { position: relative; height: 12px; border-radius: 99px; background: var(--d-sliede); }
.fn-tug .tr::after { content: ""; position: absolute; left: 50%; top: -4px; bottom: -4px; width: 2px; transform: translateX(-50%); background: var(--d-x); }
.fn-tug .tr i { position: absolute; top: 0; bottom: 0; min-width: 6px; } .fn-tug .tr i.lb { border-radius: 0 99px 99px 0; } .fn-tug .tr i.kr { border-radius: 99px 0 0 99px; }      /* (v1.1.163) pie vidus līnijas – taisna mala */
.fn-tug .tr i.g { background: #34d399; } .fn-tug .tr i.r { background: #f87171; } .fn-tug .tr i.y { background: #fbbf24; }
.fn-tug .p { font: 800 13px Inter, sans-serif; text-align: right; } .fn-tug .p.g { color: var(--d-zals); } .fn-tug .p.r { color: var(--d-sark); } .fn-tug .p.y { color: var(--d-dz); }
.fn-tug-h { font: 800 10.5px Inter, sans-serif !important; letter-spacing: .1em; text-transform: uppercase; color: var(--d-d); border: 0; margin-top: 6px; }
.fn-tug-h .p { font: inherit !important; } .fn-tug-h > div { white-space: nowrap; }
.fn-tug-h .tr0 { text-align: center; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; } .fn-tug-h .tr0 span + span { display: none; }
@media (max-width: 640px) { .fn-tug-h .tr0 span { display: none; } .fn-tug-h .tr0 span + span { display: inline; } }      /* (v1.1.163) telefonā garš nosaukums aizņēma "you ▶" vietu */
[data-testid="stHorizontalBlock"]:has(.fn-side) { align-items: flex-start; }
.fn-side-af .fn-sec, [data-testid="stColumn"]:has(.fn-side) .fn-sec { margin-top: 0; }
.fn-nowstrip { display: none; }
.fn-km { display: inline-block; width: 38px; flex: none; }      /* (v1.1.157) Schedule: zvaigznītes vienā kolonnā */
.fn-mk { display: inline-block; min-width: 34px; box-sizing: border-box; text-align: center; margin-left: 0; font: 800 10px Inter, sans-serif; padding: 2px 7px; border-radius: 99px; background: rgba(167,139,250,.18); color: var(--d-v); }
/* (v1.1.164) līgas kartīte virsraksta rindā pa labi (fan_galva sanu=True) */
.st-key-gdala_fc, .st-key-gdala_fc > div { width: 400px !important; max-width: 100%; } .st-key-gdala_fc .st-key-fn_lsw { width: 100%; margin: 0 !important; } .st-key-gdala_fc .fn-lsw-k { min-height: 62px; }
@media (max-width: 640px) { [class*="st-key-galva_fc"] > div:has(> .st-key-gdala_fc) { flex: 1 1 100%; } .st-key-gdala_fc, .st-key-gdala_fc > div { width: 100% !important; } }
/* (v1.1.166) Schedule: tabula kā kalendārs – dienas vienādā platumā, spēles kā bloki; pieskaroties dienai, paliek tikai tās komandas (skripts: grKlik) */
.st-key-fn_gr_tb { flex-wrap: wrap !important; gap: 10px 16px !important; } .st-key-fn_gr_tb > div { width: auto !important; flex: none !important; } .st-key-fn_gr_tb > div:has(.kd-leg) { margin-left: auto; } .st-key-fn_gr_tb [data-testid="stMarkdownContainer"] { margin-bottom: 0 !important; }
.kd-leg { display: flex; align-items: center; gap: 14px; font-size: 12px; font-weight: 600; color: var(--d-d); white-space: nowrap; } .kd-leg span { display: inline-flex; align-items: center; gap: 6px; } .kd-leg span::before { content: ""; width: 10px; height: 10px; border-radius: 3px; background: rgba(148,163,184,.3); } .kd-leg .z::before { background: rgba(52,211,153,.6); } .kd-leg .s::before { background: rgba(248,113,113,.6); }
.fn-kal .fn-tb { table-layout: fixed; } .fn-kal .fn-tb th { vertical-align: middle; } .fn-kal .fn-tb th.c0 { width: 152px; } .fn-kal .fn-tb th.kd-s { width: 56px; padding: 0 4px; }
.fn-kal .fn-tb th.kd { padding: 0; } .fn-kal .fn-tb th.kd .kd-i { padding: 11px 4px; } .fn-kal .fn-tb th.kd.tk { width: 5.2%; } .fn-kal .fn-tb td.kd.tk { background: repeating-linear-gradient(135deg, rgba(148,163,184,.075) 0 1.5px, transparent 1.5px 9px); }
.fn-kal .fn-tb td { padding: 4px 5px; height: 38px; box-sizing: border-box; } .fn-kal .fn-tb td.c0 { padding-left: 14px; } .fn-kal .fn-tb :is(td, th).kd { border-left: 1px solid var(--d-b2); }
.fn-kal .fn-op.fn-opt { display: flex; align-items: center; justify-content: center; height: 30px; margin: 0; padding: 0 4px; border-radius: 8px; font-size: 12.5px; text-decoration: none; } .fn-op .at { font-style: normal; }
.kd-g { display: grid; justify-items: start; gap: 7px; letter-spacing: 0; text-transform: none; } .kd-g > i { display: none; font: 600 9.5px/1 Inter, sans-serif; } .kd-g small { font: 500 11.5px/1 Inter, sans-serif; } .kd-n::before { content: attr(data-n) " teams"; font: 800 15px/1 Inter, sans-serif; color: var(--d-t); }
.kd-x { display: none; position: relative; font: 700 12px/1 Inter, sans-serif; color: var(--d-c); cursor: pointer; } .kd-x::after { content: ""; position: absolute; inset: -9px -8px; } .kd-x:hover { text-decoration: underline; } .fn-tb.atl .kd-x { display: block; } .fn-tb.atl .kd-g > :is(small, i) { display: none; }
.kd-t { display: none; font: 600 11.5px/1.15 Inter, sans-serif; color: var(--d-m); } .kd-t::before { content: attr(data-t); } .fn-tb.atl .kd-t:not([data-t=""]) { display: block; }      /* (v1.1.171) cik no izvēlētajām dienām šīs komandas spēlē */
.fn-tb.atl:not(.g0) td:nth-child(2) .fn-op, .fn-tb.atl:not(.g1) td:nth-child(3) .fn-op, .fn-tb.atl:not(.g2) td:nth-child(4) .fn-op, .fn-tb.atl:not(.g3) td:nth-child(5) .fn-op, .fn-tb.atl:not(.g4) td:nth-child(6) .fn-op, .fn-tb.atl:not(.g5) td:nth-child(7) .fn-op, .fn-tb.atl:not(.g6) td:nth-child(8) .fn-op { opacity: .3; filter: grayscale(1); } .fn-tb.atl .kd-i:not([aria-pressed="true"]) { opacity: var(--d-pag); }      /* neizvēlētās dienas – blāvas */
.fn-kal .kd-i[data-gd] { cursor: pointer; transition: background .12s; } @media (hover: hover) { .fn-kal .kd-i[data-gd]:hover { background: rgba(148,163,184,.12); } } .fn-kal .kd-i[data-gd]:focus-visible { outline: 2px solid var(--d-c); outline-offset: -3px; border-radius: 10px; }
.fn-kal .kd-i[aria-pressed="true"] { opacity: 1 !important; background: color-mix(in srgb, var(--d-cf) 20%, transparent); box-shadow: inset 0 3px 0 var(--d-c); }
.fn-tb.g0 td:nth-child(2), .fn-tb.g1 td:nth-child(3), .fn-tb.g2 td:nth-child(4), .fn-tb.g3 td:nth-child(5), .fn-tb.g4 td:nth-child(6), .fn-tb.g5 td:nth-child(7), .fn-tb.g6 td:nth-child(8) { background: color-mix(in srgb, var(--d-cf) var(--gi, 13%), var(--d-galva)) !important; } html.gaiss .fn-kal { --gi: 8%; }
@media (max-width: 1240px) { .fn-kal .kd-i { gap: 8px; } .fn-kal .kd:not(.tk) .kd-r { width: 36px; height: 36px; } .fn-kal .kd:not(.tk) .kd-r b { font-size: 15px; } .fn-kal .kd.sd .kd-r::after { inset: 6px; } .fn-kal .kd.tk.sd .kd-r::after { inset: 4px; } .fn-kal .kd-a i { font-size: 11.5px; } .fn-kal .kd-a em u { display: none; } .fn-kal .fn-tb th.c0 { width: 134px; } .fn-kal .fn-tb th.kd-s { width: 46px; } }
@media (max-width: 1090px) { .fn-kal .kd-i { grid-template-columns: auto; justify-items: center; } .fn-kal .kd-a { justify-items: center; } }
@media (max-width: 760px) { .fn-kal .fn-op.fn-opt, .fn-op.b2z { position: relative; } :is(.fn-kal .fn-op, .fn-op.b2z) sup { position: absolute; top: 3px; right: 3px; width: 5px; height: 5px; margin: 0; border-radius: 50%; background: var(--d-dzelt); font-size: 0; } .fn-zim .fn-op.b2z { padding-right: 11px; } }      /* šaurās šūnās B2B – punkts stūrī; (v1.1.174) .b2z – tāds pats paraugs paskaidrojumā un pamācībā */
@media (max-height: 500px) { .fn-kal .fn-tb th { position: static !important; } }
@media (max-width: 640px) {
  .st-key-fn_gr_tb > div:has(.kd-leg) { order: 3; margin-left: 0; } .kd-leg { gap: 10px; } .kd-leg span:not([class]) { display: none; }
  .fn-kal .fn-tb th.c0 { width: 56px; } .fn-kal .fn-tb :is(td, th).kd-s:not(:nth-child(9)) { display: none; } .fn-kal .fn-tb th.kd-s { width: 26px; padding: 0; font-size: 9.5px; letter-spacing: 0; }
  .fn-kal .fn-tb th.kd .kd-i { padding: 9px 0 8px; gap: 6px; } .fn-kal .kd:not(.tk) .kd-r { width: 32px; height: 32px; } .fn-kal .kd:not(.tk) .kd-r b { font-size: 13px; } .fn-kal .kd.sd .kd-r::after { inset: 5px; } .fn-kal .kd.tk.sd .kd-r::after { inset: 0; } .fn-kal .fn-tb th.kd.tk { width: 26px; } .fn-kal .fn-tb th.kd { vertical-align: top; } .fn-kal .kd.tk .kd-r { margin: 4px 0; } .fn-kal .kd-a i { font-size: 11px; } .fn-kal .kd-a i u { display: none; }
  .fn-kal .fn-tb td { padding: 3px 1px; } .fn-kal .fn-tb :is(td, th).c0 { padding: 0 4px 0 6px; }
  .fn-kal .fn-op.fn-opt { height: 28px; padding: 0; border-radius: 6px; font-size: 10.5px; letter-spacing: -.01em; } .fn-kal .fn-op .at { font-size: 8.5px; }
  .fn-kal .fn-tb td.c0 .fn-pc:has(.fn-km) { min-width: 0 !important; display: grid; grid-template-columns: auto auto; justify-content: start; gap: 1px 4px; } .fn-kal .fn-km { width: auto; font-size: 11.5px; } .fn-kal .fn-lg { width: 16px; height: 16px; margin: 0; } .fn-kal .fn-pc .fn-mk { grid-column: 2; min-width: 0; padding: 0; background: none; font-size: 9px; text-align: left; }
  .kd-g { gap: 5px; grid-template-rows: 32px 9px; align-items: center; } .kd-g small { display: none; } .kd-g > i { display: block; font-style: normal; } .kd-g > i:nth-of-type(1) { grid-row: 3; line-height: 11px; } .kd-g > i:nth-of-type(2) { grid-row: 4; }
  .kd-n::before { content: attr(data-n); font-size: 15px; } .kd-n::after { content: "teams"; display: block; margin-top: 3px; font: 600 9.5px/1 Inter, sans-serif; } .kd-t { font-size: 9.5px; line-height: 1; white-space: nowrap; } .kd-t::before { content: attr(data-s); } .fn-tb.atl .kd-x { grid-row: 3 / 5; padding: 4px 0; font-size: 11px; }
}
@media (max-width: 350px) { .fn-kal .fn-op.fn-opt { font-size: 9.2px; } .fn-kal .fn-op .at { font-size: 7.5px; } }
@media (max-width: 640px) {
  [class*="st-key-fn_mt_hd"] > div:first-child { flex: 1 1 100% !important; } [class*="st-key-fn_mt_hd"] .fn-lsw-k { border-radius: 17px 17px 0 0; }
  [class*="st-key-fn_mt_hd"] > div:last-child { flex: 1 1 100% !important; margin-left: 0; } [class*="st-key-fn_mt_tb"] { width: calc(100% - 20px) !important; margin: 0 10px !important; padding: 0 0 10px; justify-content: space-between; }
  .fn-km { width: 29px; } .fn-tb td.c0 .fn-pc:has(.fn-km) { min-width: 98px !important; } .fn-pc .fn-mk { min-width: 28px; padding: 2px 4px; }
  .fn-nowstrip { display: block; margin-bottom: 16px; } .fn-nowstrip .fn-tl { margin-bottom: 0; }
  .fn-side-af .fn-afg-now, .fn-side-af .fn-afg-puck, .fn-side-af:has(.fn-afg-now, .fn-afg-puck) .fn-sec { display: none; }      /* (v1.1.170) šie uzdevumi telefonā jau ir augšā – virsraksts bez tiem liekas */
  .fn-sb { grid-template-columns: 1fr 1fr; } .fn-sb .big { grid-column: 1 / 3; grid-row: 1; } .fn-sb .big .n { font-size: 38px; }
  .fn-sb { align-items: start; } .fn-sb .av { width: 36px; height: 36px; border-radius: 10px; font-size: 12px; letter-spacing: -.01em; } .fn-sb .av.g { font-size: 10px; } .fn-sb .tp { align-items: flex-start; } .fn-sb .tp b { font-size: 13.5px; }
  .fn-tb .fn-nr { flex-wrap: wrap; row-gap: 3px; }
  .fn-tug { grid-template-columns: 54px 48px 1fr 48px 40px; gap: 6px; font-size: 12px; } .fn-tug .c small { display: none; } .fn-tug-h { font-size: 8.5px !important; letter-spacing: .02em; }
}

@media (max-width: 400px) {      /* (v1.1.174) mazie telefoni: nedēļa, Refresh, Scoring un zobrats vienā rindā */
  [class*="st-key-fn_mt_tb"] { gap: 7px !important; flex-wrap: nowrap !important; } [class*="st-key-fn_mt_tb"] [class*="st-key-pgr_"] button { padding-left: 9px !important; padding-right: 9px !important; min-width: 0 !important; } [class*="st-key-fn_mt_tb"] [class*="st-key-pgr_"] button p { white-space: nowrap; }
}
@media (max-width: 340px) { [class*="st-key-fn_mt_tb"] { flex-wrap: wrap !important; } }
@media (max-width: 374px) { [class*="st-key-fn_mt_tb"] { gap: 5px !important; width: calc(100% - 14px) !important; margin: 0 7px !important; } [class*="st-key-fn_mt_tb"] [class*="st-key-pgr_"] button { padding-left: 6px !important; padding-right: 6px !important; } [class*="st-key-fn_mt_tb"] [class*="st-key-pgr_"] button p { font-size: 13px !important; } }
@media (min-width: 1001px) and (max-width: 1300px) {      /* (v1.1.174) planšete guļus, šaurs logs: poga zem uzdevuma teksta, mača apraksts divās rindās – vairāk vietas nosaukumiem */
  .fn-side-af .fn-ti { flex-wrap: wrap; gap: 8px 12px; } .fn-side-af .fn-ti .tx { flex: 1 1 100%; } .fn-side-af .fn-ti a.fn-td-go { margin-left: auto; } .fn-sb .big small { display: block; max-width: 160px; margin: 2px auto 0; }
}
@media (min-width: 641px) and (max-width: 1000px) {      /* (v1.1.174) planšete stāvus */
  [class*="st-key-galva_fc"] { flex-wrap: nowrap; } [class*="st-key-galva_fc"] > div:not(:has(.st-key-gdala_fc)) { flex: 1 1 0; } [class*="st-key-galva_fc"] > div:has(.st-key-gdala_fc) { flex: 0 1 400px; }      /* līgas kartīte paliek blakus virsrakstam arī garam aprakstam */
  [class*="st-key-fn_mt_hd"] { flex-wrap: nowrap !important; } [class*="st-key-fn_mt_hd"] > div:first-child { flex: 1 1 0 !important; }
  [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] .fn-side) { flex-direction: column; gap: 6px; } [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] .fn-side) > [data-testid="stColumn"] { width: 100% !important; min-width: 100% !important; flex: none !important; }
  .fn-nowstrip { display: block; margin-bottom: 16px; } .fn-nowstrip .fn-tl { margin-bottom: 0; }
  .fn-side-af .fn-afg-now, .fn-side-af .fn-afg-puck, .fn-side-af:has(.fn-afg-now, .fn-afg-puck) .fn-sec { display: none; }
}
@media (min-width: 641px) and (max-width: 1100px) { .st-key-fn_ros .fn-tb :is(td, th):not(:first-child) { padding-left: 5px; padding-right: 5px; } .st-key-fn_ros .fn-tb td:first-child .fn-pc:has(.fn-ft) { width: 186px; max-width: 186px; } }      /* viss sastāvs bez ritināšanas uz sāniem */
.fn-lsw-kr { flex: none; width: 5px; height: 34px; border-radius: 4px; background: linear-gradient(var(--k), var(--k2, var(--k))); }
.fn-lsw-i { padding-left: 10px !important; border-radius: 10px; } .fn-lsw-i.on { background: color-mix(in srgb, var(--k) 16%, transparent); } html:not(.gaiss) .fn-lsw-i.on:is([style*="#fbbf24"], [style*="#fde047"], [style*="#a3e635"], [style*="#fb923c"]) { background: linear-gradient(90deg, color-mix(in srgb, var(--k) 20%, transparent), transparent 55%), rgba(148,163,184,.09); }
[class*="st-key-fn_lsw_kr"] button { min-width: 34px !important; width: 34px; height: 34px; min-height: 34px !important; padding: 0 !important; border-radius: 50% !important;
  border: 3px solid transparent !important; background-origin: border-box !important; font-size: 0 !important; overflow: hidden; }
[class*="st-key-fn_lsw_kr"] button * { font-size: 0 !important; }
[class*="st-key-fn_lsw_kr"] button[data-testid*="Active"], [class*="st-key-fn_lsw_kr"] button[aria-pressed="true"], [class*="st-key-fn_lsw_kr"] button[aria-checked="true"] {
  border-color: var(--d-t) !important; box-shadow: 0 0 0 3px var(--d-galva) inset !important; }
/*KRASU_CSS*/
/* Overview: Tonight josla ar nedēļas stabiņiem */
.fn-band { display: grid; grid-template-columns: 1.15fr 1fr; gap: 18px; align-items: center; padding: 14px 18px; border-radius: 16px; border: 1px solid var(--d-b);
  background: linear-gradient(90deg, color-mix(in srgb, var(--d-cf) 12%, var(--d-kart)), var(--d-kart)); margin: 0 0 14px; }
.fn-band h3 { margin: 0; padding: 0; font: 800 22px Inter, sans-serif; color: var(--d-t); }
.fn-band .m { display: flex; gap: 6px 18px; flex-wrap: wrap; margin-top: 6px; color: var(--d-d); font-size: 13px; } .fn-band .m b { color: var(--d-t); }
.fn-band em { font-style: normal; font-weight: 800; color: var(--d-zals); }
.fn-bars { display: grid; grid-template-columns: repeat(7, 1fr); grid-template-rows: 76px auto; gap: 0 6px; align-items: end; }
.fn-bars small { grid-column: 1 / -1; margin-top: 6px; text-align: center; font: 500 10.5px/1.3 Inter, sans-serif; color: var(--d-d); }
.fn-bars div { text-align: center; font-size: 10.5px; color: var(--d-d); line-height: 1.25; }
.fn-bars i { display: block; margin: 0 auto 4px; width: 70%; border-radius: 4px 4px 0 0; background: color-mix(in srgb, var(--d-t) 18%, transparent); }
.fn-bars .vg i { background: var(--d-zf); } .fn-bars .vg { color: var(--d-zals); } .fn-bars .sd { color: var(--d-t); font-weight: 800; }
.fn-bars .pg { opacity: var(--d-pag); }
/* Overview: līgu kartītes – vienmēr vienā rindā */
.fn-gr { display: grid; grid-template-columns: repeat(var(--n), minmax(0, 1fr)); gap: 10px; margin: 0 0 18px; }
a.fn-gb { display: block; border-radius: 16px; padding: 13px 14px; min-width: 0; color: var(--d-t) !important; text-decoration: none !important; }
a.fn-gb:hover { filter: brightness(1.08); }
.fn-gb .h { display: flex; align-items: center; gap: 8px; min-width: 0; padding-right: 64px; }
.fn-gb .n { font: 800 13.5px Inter, sans-serif; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.fn-gb .tm { font-size: 11px; color: var(--d-m); margin-top: 2px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.fn-gb .s { display: block; font: 800 22px Inter, sans-serif; margin-top: 8px; letter-spacing: -.02em; white-space: nowrap; }
.fn-gb small { display: block; font-size: 11px; color: var(--d-m); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.fn-gb .w { position: absolute; top: 12px; right: 12px; font: 800 11.5px Inter, sans-serif; padding: 3px 8px; border-radius: 8px; white-space: nowrap;
  background: color-mix(in srgb, var(--k) 22%, rgba(0,0,0,.25)); color: color-mix(in srgb, var(--k) 80%, #fff); }
html.gaiss .fn-gb .w { background: color-mix(in srgb, var(--k) 25%, #fff); color: color-mix(in srgb, var(--k) 34%, #0b1f4a); }
.fn-gb .ft { display: flex; justify-content: space-between; align-items: center; gap: 8px; font-size: 11px; color: var(--d-m); margin-top: 8px; }
.fn-gb .ft span:first-child { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.fn-gb .td { flex: none; font: 800 11px Inter, sans-serif; padding: 2px 8px; border-radius: 7px; background: linear-gradient(90deg, var(--k), var(--k2, var(--k))); color: #081028; }
.fn-gb .td.z { background: color-mix(in srgb, var(--d-zf) 20%, transparent); color: var(--d-zals); }
.fn-gr.compact .s { font-size: 18px; } .fn-gr.compact .tm, .fn-gr.compact small { display: none; }
.fn-gr.mini a.fn-gb { padding: 10px 11px; } .fn-gr.mini .fn-pf, .fn-gr.mini .tm, .fn-gr.mini .s, .fn-gr.mini small, .fn-gr.mini .ft span:first-child { display: none; }
.fn-gr.mini .h { padding-right: 0; } .fn-gr.mini .n { font-size: 12.5px; }
.fn-gr.mini .w { position: static; display: inline-block; margin-top: 6px; } .fn-gr.mini .ft { margin-top: 6px; justify-content: flex-start; }
/* Overview: Action feed laika līnija */
.fn-tl { position: relative; padding-left: 22px; margin-bottom: 8px; }
.fn-tl::before { content: ""; position: absolute; left: 6px; top: 6px; bottom: 6px; width: 2px; background: var(--d-b); }
.fn-tl .tg { position: relative; margin: 14px 0 6px; font: 800 11px Inter, sans-serif; letter-spacing: .14em; text-transform: uppercase; color: var(--p); }
.fn-afg-now .tg { color: var(--d-sark); } .fn-afg-puck .tg { color: var(--d-dz); } .fn-afg-week .tg { color: var(--d-c); }      /* (v1.1.174) grupas krāsa pēc motīva; punkts – košs */
.fn-tl .tg::before { content: ""; position: absolute; left: -21px; top: 1px; width: 12px; height: 12px; border-radius: 50%; background: var(--p); }
.fn-ti { display: flex; align-items: center; gap: 12px; padding: 10px 12px; margin: 6px 0; border-radius: 12px; background: var(--d-galva); border: 1px solid var(--d-b2); }
.fn-ti .ch { flex: none; font: 800 10.5px Inter, sans-serif; padding: 3px 9px; border-radius: 20px; color: #081028; background: linear-gradient(90deg, var(--k), var(--k2, var(--k))); max-width: 160px;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
@media (min-width: 641px) { .fn-ti .ch { box-sizing: border-box; min-width: var(--ch, 0); text-align: center; } }      /* (v1.1.162) */
.fn-ti .tx { flex: 1; min-width: 0; font-size: 13.5px; line-height: 1.4; color: var(--d-t); } .fn-ti .tx b { font-weight: 700; }
.fn-ti .tx p { margin: 2px 0 0; color: var(--d-d); font-size: 12px; } .fn-ti .tx small { color: var(--d-d); }
.fn-ti a.fn-td-go { flex: none; }
/* (v1.1.164) uzdevumu var paslēpt: × rindas galā, tikko paslēptais – pārtraukta rinda ar "Undo", apakšā – "1 hidden task · Show" */
a.nav-a.fn-ah, .fn-ah-t { flex: none; width: 30px; margin: 0 -4px; } a.nav-a.fn-ah { position: relative; align-self: center; height: 30px; display: grid; place-items: center;
  border: 0 !important; border-radius: 10px; color: var(--d-d) !important; transition: background .12s; }
a.nav-a.fn-ah:hover { background: rgba(148,163,184,.2); color: var(--d-t) !important; } a.nav-a.fn-ah:active { background: rgba(148,163,184,.34); }
a.nav-a.fn-ah:focus-visible, a.nav-a.fn-ti-u:focus-visible { outline: 2px solid var(--d-c); outline-offset: 1px; }
@media (hover: hover) { a.nav-a.fn-ah:hover::after { content: attr(data-pz); position: absolute; right: 0; bottom: calc(100% + 7px); z-index: 30; padding: 7px 11px; border-radius: 10px;
  font: 600 12px/1.3 Inter, sans-serif; white-space: nowrap; color: var(--d-t); background: #0d1459; border: 1px solid var(--d-b); box-shadow: 0 10px 24px rgba(0,0,20,.45); pointer-events: none; }
  html.gaiss a.nav-a.fn-ah:hover::after { background: #fff; box-shadow: 0 10px 24px rgba(11,31,74,.18); } }
.fn-ti { transition: opacity .15s; } .fn-ti:has(> a.fn-ah.kal-gaida) { opacity: .35; } a.fn-ah.kal-gaida { animation: none !important; }
.fn-ti-h { display: flex; align-items: center; gap: 10px; min-width: 0; margin: 6px 0; padding: 9px 14px; border: 1px dashed var(--d-b); border-radius: 12px; font-size: 13px; color: var(--d-d); }
.fn-ti-h > span { flex: none; } .fn-ti-h > b { flex: 1; min-width: 0; font-weight: 600; line-height: 1.35; color: var(--d-m); }
.fn-ti-h .ch { font: 800 10.5px Inter, sans-serif; padding: 3px 9px; border-radius: 20px; color: #081028; background: var(--k); max-width: 160px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
a.nav-a.fn-ti-u { flex: none; color: var(--d-c) !important; font-weight: 800; border: 0 !important; border-radius: 6px; } a.nav-a.fn-ti-u:hover { background: color-mix(in srgb, var(--d-cf) 14%, transparent); box-shadow: 0 0 0 5px color-mix(in srgb, var(--d-cf) 14%, transparent); }
.fn-ti-s { margin: 2px 0 8px 22px; font-size: 12.5px; color: var(--d-d); } .fn-ti-s ~ .fn-ti-h { margin-left: 22px; }
@media (min-width: 1001px) { .fn-side-af .fn-ti { position: relative; } .fn-side-af a.nav-a.fn-ah { position: absolute; top: 5px; right: 6px; width: 28px; height: 28px; margin: 0; } .fn-side-af .fn-ti:has(a.fn-ah) .tx { padding-right: 24px; } .fn-side-af .fn-ti:has(a.fn-ah):has(a.fn-td-go) { box-sizing: border-box; min-height: 80px; } .fn-side-af .fn-ti:has(a.fn-ah) a.fn-td-go { align-self: flex-end; } }      /* My team šaurā kolonna */
.fn-side-af .fn-ti-h { flex-wrap: wrap; gap: 3px 10px; } .fn-side-af .fn-ti-h > b { order: 2; flex: 1 1 100%; } .fn-side-af .fn-ti-h > a { margin-left: auto; }
.fn-allset { display: flex; flex-direction: column; gap: 4px; padding: 14px 16px; border-radius: 12px; margin: 4px 0 4px;
  background: color-mix(in srgb, var(--d-zf) 9%, transparent); border: 1px solid color-mix(in srgb, var(--d-zf) 40%, transparent); }
.fn-allset b { color: var(--d-zals); font-size: 15px; } .fn-allset span { color: var(--d-d); font-size: 13px; }
@media (max-width: 640px) {
  .fn-band { grid-template-columns: 1fr; } .fn-band h3 { font-size: 19px; }
  .fn-gr { display: flex; overflow-x: auto; scroll-snap-type: x mandatory; margin-right: -.8rem; padding-right: .8rem; scrollbar-width: none; }
  .fn-gr::-webkit-scrollbar { display: none; }
  .fn-gr > a.fn-gb { flex: 0 0 82%; scroll-snap-align: start; } .fn-gr > a.fn-gb:only-child { flex-basis: 100%; }
  .fn-gr.compact > a.fn-gb, .fn-gr.mini > a.fn-gb, .fn-gr.tel3 > a.fn-gb { flex-basis: 40%; }
  .fn-gr.compact .fn-pf, .fn-gr.compact .s, .fn-gr.compact .ft span:first-child,
  .fn-gr.tel3 .fn-pf, .fn-gr.tel3 .s, .fn-gr.tel3 .tm, .fn-gr.tel3 small, .fn-gr.tel3 .ft span:first-child { display: none; }
  .fn-gr.compact .h, .fn-gr.tel3 .h { padding-right: 0; }
  .fn-gr.compact .w, .fn-gr.tel3 .w { position: static; display: inline-block; margin-top: 6px; }
  .fn-ti { flex-wrap: wrap; } .fn-ti .tx { flex-basis: 100%; order: 3; } .fn-ti a.fn-td-go { order: 4; margin-left: auto; }
  .fn-ti { position: relative; } .fn-ti a.nav-a.fn-ah { position: absolute; top: 4px; right: 5px; width: 36px; height: 34px; margin: 0; } .fn-ah-t { display: none; }      /* (v1.1.164) */
  .fn-ti:has(a.fn-ah):not(:has(.ch)) .tx { padding-right: 32px; } .fn-ti:has(a.fn-ah) .ch { max-width: calc(100% - 44px); }
  .fn-ti-h { flex-wrap: wrap; gap: 4px 10px; } .fn-ti-h > b { order: 2; flex: 1 1 100%; } .fn-ti-h > a { margin-left: auto; } .fn-ti-h .ch { display: none; }
}
/* pārsaukšanas formas pogas (tumšajā motīvā "Use original" bija balta) */
.st-key-fn_lsw_menu [data-testid="stBaseButton-secondaryFormSubmit"] { background: var(--d-flise) !important; color: var(--d-t) !important;
  border: 1px solid var(--d-b) !important; }
@media (max-width: 640px) {      /* telefonā – apakšējā lapa */
  .st-key-fn_lsw { width: 100%; } .fn-lsw-k { min-width: 0; }
  [data-testid="stPopoverBody"]:has(.st-key-fn_lsw_menu) { position: fixed !important; left: 0 !important; right: 0 !important; top: auto !important;
    bottom: 0 !important; transform: none !important; inset: auto 0 0 0 !important; width: 100vw !important; max-width: 100vw !important;
    border-radius: 22px 22px 0 0 !important; max-height: 80vh; overflow-y: auto; padding: 16px 10px calc(84px + env(safe-area-inset-bottom)) !important;
    z-index: 1000060 !important; box-shadow: 0 -20px 50px rgba(0,0,0,.45) !important; }
  [data-testid="stPopoverBody"]:has(.st-key-fn_lsw_menu)::before { content: ""; display: block; width: 42px; height: 4px; border-radius: 4px;
    background: var(--d-b); margin: -6px auto 8px; }
  .st-key-fn_lsw_menu { min-width: 0; }
}
.st-key-fn_iest_lig { margin-left: auto; flex: 0 0 auto !important; width: auto !important; justify-content: flex-end; }
.fn-gpz { flex: none; font: 800 10px 'Inter', sans-serif; letter-spacing: .04em; padding: 2px 6px; border-radius: 6px; cursor: help;
  color: #fbbf24; background: rgba(251,191,36,.12); }
html.gaiss .fn-gpz { color: var(--d-dz); background: rgba(245,158,11,.14); }
/* (v1.1.113) Team settings: soļi (B) un kompakta kartīte (D) */
.st-key-fn_iest { border: 1px solid var(--d-b); border-radius: 18px; background: var(--d-kart); padding: 14px 18px; margin: 4px 0 12px; gap: 10px; }
.fn-iest-v { font: 700 15px 'Inter', sans-serif; color: var(--d-t); }
.st-key-fn_iest [data-testid="stMarkdownContainer"] { margin-bottom: 0 !important; }      /* (v1.1.115) vispārējā −16px atstarpe lika elementiem pārklāties */
.st-key-fn_iest_galva > div:nth-child(2) { margin-left: auto; } .st-key-fn_iest .pg-lab { margin-left: 0; }
.st-key-fn_iest_galva { align-items: center !important; }
[data-testid="stDialog"]:has(.fn-dz) > div { background: var(--d-galva) !important; color: var(--d-t) !important; }
[data-testid="stDialog"]:has(.fn-dz) > div { border: 1px solid var(--d-b); border-radius: 18px; }
[data-testid="stDialog"]:has(.fn-dz) h1, [data-testid="stDialog"]:has(.fn-dz) h2, [data-testid="stDialog"]:has(.fn-dz) .fn-dz, [data-testid="stDialog"]:has(.fn-dz) .fn-dz b, [data-testid="stDialog"]:has(.fn-dz) button[aria-label="Close"] { color: var(--d-t) !important; }
[data-testid="stDialog"]:has(.fn-dz) .fn-dz small { display: block; margin-top: 4px; color: var(--d-d) !important; font-size: 13px; margin-bottom: 10px; }
[data-testid="stDialog"] .st-key-fan_liga_dz button * { color: #fff !important; }
.st-key-fan_liga_dz_v button { color: var(--d-sark) !important; } .st-key-fan_liga_dz_v button:hover { border-color: rgba(248,113,113,.6) !important; background: rgba(248,113,113,.1) !important; }
html.gaiss .st-key-fan_liga_dz_v button { color: var(--d-sark) !important; }
.st-key-fan_liga_dz button { background: #dc2626 !important; border-color: #dc2626 !important; color: #fff !important; } .st-key-fan_liga_dz button:hover { background: #b91c1c !important; }
.st-key-fan_liga_dz button p { color: #fff !important; }
.st-key-fn_iest_d > div:first-child { flex: 1 1 auto; min-width: 0; }
.st-key-fn_iest [data-testid="stTextInput"] div:has(> input), .st-key-fn_pret_red [data-testid="stTextInput"] div:has(> input) { background: #0f1660 !important; border-color: var(--d-b) !important; border-radius: 12px; }
html.gaiss .st-key-fn_iest [data-testid="stTextInput"] div:has(> input), html.gaiss .st-key-fn_pret_red [data-testid="stTextInput"] div:has(> input) { background: #fff !important; }
.st-key-fn_iest [data-testid="stTextInput"] input, .st-key-fn_pret_red [data-testid="stTextInput"] input { color: var(--d-t) !important; height: 42px; font-size: 14.5px; }
.st-key-fn_iest [data-testid="stTextInput"] input::placeholder, .st-key-fn_pret_red [data-testid="stTextInput"] input::placeholder { color: var(--d-d) !important; opacity: 1; }
.st-key-fn_iest [data-testid="stTextInput"] > div:has(input:focus), .st-key-fn_pret_red [data-testid="stTextInput"] > div:has(input:focus) { border-color: var(--d-c) !important; }
.fn-sz { display: inline-block; font-size: 12px; font-weight: 700; padding: 4px 10px; border-radius: 99px; white-space: nowrap; cursor: help; }
.fn-sz.s { color: var(--d-zals); background: rgba(52,211,153,.12); }
.fn-sz.k { color: var(--d-dz); background: rgba(251,191,36,.12); }
.fn-sz.l { color: var(--d-d); background: var(--d-flise); }
.fn-iest-k { display: flex; align-items: center; gap: 12px; min-width: 0; }
.fn-iest-k b { display: block; font-size: 15px; color: var(--d-t); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.fn-iest-k small { display: block; font-size: 12px; color: var(--d-d); }
.fn-iest-k > div:last-child { min-width: 0; }
[data-testid="stPopoverBody"] [data-testid="stTextArea"] div:has(> textarea) { background: #0f1660 !important; border-color: var(--d-b) !important; border-radius: 12px; }
[data-testid="stPopoverBody"] [data-testid="stTextArea"] textarea { background: transparent !important; color: var(--d-t) !important; font-size: 13px; }
[data-testid="stPopoverBody"] [data-testid="stTextArea"] textarea::placeholder { color: var(--d-d) !important; opacity: 1; }
html.gaiss [data-testid="stPopoverBody"] [data-testid="stTextArea"] div:has(> textarea) { background: #fff !important; }      /* (v1.1.135) */
.fn-iest-sz { margin-top: 6px; } .fn-iest-vecs { margin-top: 6px; font-size: 12px; color: var(--d-dz); } .fn-iest-sz .fn-sz { font-size: 11.5px; padding: 3px 9px; }
.fn-iz { width: 38px; height: 38px; border-radius: 11px; display: grid; place-items: center; flex: none; font: 900 10.5px 'Inter', sans-serif; }
.fn-iz.espn { background: #d0021b; color: #fff; } .fn-iz.rok { background: rgba(167,139,250,.18); color: var(--d-v); font-size: 16px; }
.st-key-fn_liga_k { border: 1px solid rgba(52,211,153,.3); background: rgba(52,211,153,.06); border-radius: 14px; padding: 10px 12px; }
.st-key-fn_liga_k > div:first-child { flex: 1 1 auto; min-width: 0; }
.fn-soli { display: flex; align-items: center; margin: 2px 0 4px; }
.fn-soli > div { display: flex; align-items: center; gap: 8px; font-size: 13px; color: var(--d-d); flex: 1; white-space: nowrap; }
.fn-soli > div:last-child { flex: 0 0 auto; }
.fn-soli > div:not(:last-child)::after { content: ''; flex: 1; height: 1px; background: var(--d-b); margin: 0 10px; min-width: 14px; }
.fn-soli i { width: 24px; height: 24px; border-radius: 50%; display: grid; place-items: center; font: 800 12px 'Inter', sans-serif; font-style: normal;
  border: 1px solid var(--d-b); flex: none; }
.fn-soli .ok { color: var(--d-t); } .fn-soli .ok i { background: var(--d-zals); color: #0b1f4a; border: 0; }
.fn-soli .ak { color: var(--d-t); font-weight: 700; } .fn-soli .ak i { background: var(--d-c); color: #0b1f4a; border: 0; }
html.gaiss .fn-soli .ak i, html.gaiss .fn-soli .ok i { color: #fff; }
.fn-iest-pal { border-left: 2px solid var(--d-b); padding-left: 14px; margin: 0; }
.fn-iest-pal code { background: color-mix(in srgb, var(--d-cf) 14%, transparent); color: var(--d-c2); padding: 1px 6px; border-radius: 5px; }
.st-key-fn_liga_pills button { border-radius: 11px !important; padding: 8px 14px !important; min-height: 40px; background: var(--d-flise) !important;
  border: 1px solid var(--d-b) !important; color: var(--d-t) !important; }
.st-key-fn_liga_pills button:hover { border-color: color-mix(in srgb, var(--d-cf) 55%, transparent) !important; }
.st-key-fn_liga_pills button[aria-checked="true"], .st-key-fn_liga_pills button[data-testid="stBaseButton-pillsActive"] {
  background: color-mix(in srgb, var(--d-cf) 14%, transparent) !important; border-color: var(--d-c) !important; color: var(--d-c) !important; font-weight: 700; }
@media (max-width: 640px) {
  .fn-soli span { display: none; } .fn-soli .ak span { display: inline; }
  /* (v1.1.120) kompaktā kartīte telefonā: 1. rinda – ikona + nosaukums; 2. rinda – statuss pa kreisi, poga pa labi */
  .st-key-fn_iest { padding: 12px 14px; }
  /* (v1.1.174) Team settings telefonā: virsraksts un Done vienā rindā, zem tā Add un Remove; Edit visā platumā; prognožu izvēle 2 × 2 */
  .st-key-fn_iest_galva { flex-wrap: wrap !important; gap: 8px !important; } .st-key-fn_iest_galva > div { order: 2; flex: 1 1 auto !important; width: auto !important; } .st-key-fn_iest_galva > div:nth-child(2) { margin-left: 0; }
  .st-key-fn_iest_galva > div:first-child { order: 0; flex: 1 1 calc(100% - 120px) !important; } .st-key-fn_iest_galva > .st-key-fan_iest_gatavs { order: 1; flex: 0 0 auto !important; }
  .st-key-fn_iest_galva button { width: 100%; padding: 4px 10px; } .st-key-fn_iest_galva :is(.st-key-fan_liga_cita, .st-key-fan_liga_dz_v) button p { font-size: 13.5px; white-space: nowrap; }
  .st-key-fn_lk_r { gap: 8px !important; } .st-key-fn_lk_r > .st-key-fn_lk_ed { flex: 1 1 100% !important; width: 100% !important; } .st-key-fn_lk_ed button { width: 100%; }
  .st-key-fn_iest .st-key-pgr_fan_iest_per { display: grid !important; grid-template-columns: 1fr 1fr; gap: 3px !important; } .st-key-fn_iest [class*="st-key-pgr_"] > div { flex: 1 1 auto !important; width: auto !important; } .st-key-fn_iest [class*="st-key-pgr_"] button { width: 100%; padding-left: 8px !important; padding-right: 8px !important; }
  .st-key-fn_iest_d { flex-wrap: wrap !important; row-gap: 10px !important; }
  .st-key-fn_iest_d > div:first-child { flex: 1 1 100% !important; }
  .st-key-fn_iest_d > div:last-child { flex: 0 0 auto !important; width: auto !important; margin-left: auto; }
  .st-key-fn_iest_d button { min-height: 36px; padding: 4px 12px; }
  .fn-iest-k b { white-space: normal; font-size: 14.5px; line-height: 1.3; }
  .fn-iz { width: 34px; height: 34px; }
}
/* (v1.1.108) Overview "Moves for you" – trīs kartītes */
.fn-sar-v span { color: var(--d-d); font-weight: 500; letter-spacing: 0; text-transform: none; }
/* (v1.1.169) izmēģinātās maiņas: šaurā josla augšā (My team, Pickups) un birka pie spēlētāja */
.fn-try-z { display: inline-flex; align-items: center; height: 18px; box-sizing: border-box; margin-left: 6px; padding: 0 6px; border-radius: 6px; font: 800 10px/1 'Inter', sans-serif;
  letter-spacing: .06em; white-space: nowrap; color: #0b1f4a !important; background: var(--d-c); } html.gaiss .fn-try-z { color: #fff !important; }
/* (v1.1.176) My team: sastāvs platformas secībā – vieta rindas sākumā, grupas līnija, tukšās vietas, izmēģinātie (ADD / DROP) */
.fn-ros-v { gap: 8px 14px; align-items: center; } .fn-ros-v h3 { margin-right: 2px !important; } .fn-ros-v > span.fn-tot { display: inline-flex; align-items: center; gap: 7px; min-height: 32px; padding: 0 13px; border-radius: 99px; border: 1px solid var(--d-seg-loks); background: var(--d-seg-akt); color: var(--d-t); font: 600 13px/1 Inter, sans-serif; cursor: help; } .fn-tot b { font-weight: 800; }
.fn-ros-v > span.fn-tot.br { border-color: color-mix(in srgb, var(--d-zf) 55%, transparent); background: color-mix(in srgb, var(--d-zf) 14%, transparent); } .fn-ros-v > span.fn-tot.sk { border-color: color-mix(in srgb, var(--d-sf) 55%, transparent); background: color-mix(in srgb, var(--d-sf) 14%, transparent); }
.fn-ros-v > .fn-rvs { display: inline-flex; flex-wrap: wrap; gap: 5px 14px; color: var(--d-d); font: 600 12.5px/1.2 Inter, sans-serif; } .fn-rvs > span { cursor: help; } .fn-ros-v .fn-rvs b { color: var(--d-t); font-weight: 800; } .fn-ros-v .fn-rvs .o b { color: var(--d-dz); } .fn-ros-v > .fn-rtb { margin-left: auto; cursor: help; } .fn-ros-v > .fn-rtb + .fn-tryb { margin-left: 0; }
:is(a.nav-a.fn-tryb, a.nav-a.fn-tryb:hover, a.nav-a.fn-tryb:visited) { display: inline-flex; align-items: center; gap: 7px; min-height: 34px; padding: 0 13px; border-radius: 11px; border: 1px solid var(--d-seg-loks) !important; background: color-mix(in srgb, var(--d-cf) 11%, transparent); color: var(--d-c) !important; font: 700 13px/1 Inter, sans-serif; text-decoration: none !important; white-space: nowrap; } a.nav-a.fn-tryb:hover { background: color-mix(in srgb, var(--d-cf) 21%, transparent); } .fn-tryb svg { flex: none; }
.fn-rv { flex: none; width: 38px; font: 800 11px/1 Inter, sans-serif; letter-spacing: .03em; color: var(--d-d); } .fn-rv[title], .fn-rv[data-sk] { cursor: help; } .fn-rv.w, .fn-rv.z { color: var(--d-sark); } .fn-rv.a { color: var(--d-zals); } .fn-rv.t { color: var(--d-c); } .fn-rost .fn-tb td:first-child .fn-pc:has(.fn-ft, .fn-ft0) { width: 292px; max-width: 292px; }
.fn-nm small .fn-fo.fn-iro { color: var(--d-dz); background: color-mix(in srgb, #fbbf24 15%, transparent); } .fn-ft0 { flex: none; width: 36px; height: 36px; border-radius: 50%; border: 1.5px dashed var(--d-x); } .fn-rost .fn-tb tr.fn-rg > td { border-top: 2px solid var(--d-b) !important; } [class*="st-key-fn_mt_hd"]:has(.fn-piem) { border-color: color-mix(in srgb, #fbbf24 42%, transparent); background: color-mix(in srgb, #fbbf24 8%, var(--d-galva)); } .fn-piem { display: flex; align-items: center; flex-wrap: wrap; gap: 8px 22px; min-height: 64px; padding: 9px 16px; color: var(--d-m); } .fn-piem b { display: block; color: var(--d-t); font: 700 15.5px/1.3 Inter, sans-serif; } .fn-piem small { display: block; font: 500 13px/1.35 Inter, sans-serif; color: var(--d-d); } .fn-piem a.fn-td-go { margin: 0; } [class*="st-key-fn_mt_hd"] [data-testid="stMarkdownContainer"]:has(.fn-piem) { margin: 0 !important; }
.fn-em .fn-nm small { display: none; } .fn-em .fn-nm b { color: var(--d-m); font-weight: 700; }
.fn-tb tr.fn-em > td { background: color-mix(in srgb, #fbbf24 5%, var(--d-galva)) !important; } .fn-tb tr.fn-em.ir > td { background: var(--d-galva) !important; } .fn-tb tr.fn-em.br > td { background: color-mix(in srgb, var(--d-zf) 7%, var(--d-galva)) !important; } .fn-tb td.fn-et { white-space: normal !important; text-align: left !important; padding: 8px 18px !important; font: 500 12.5px/1.45 Inter, sans-serif !important; color: var(--d-dz) !important; } .fn-tb .fn-et b { color: var(--d-t); font-weight: 700; } .fn-tb .ir > .fn-et { color: var(--d-d) !important; } .fn-tb .br > .fn-et { color: var(--d-m) !important; } .fn-et .fn-tryb { margin-left: 8px; vertical-align: middle; }
.fn-tb tr.fn-in > td { background: color-mix(in srgb, var(--d-zf) 9%, var(--d-galva)) !important; } .fn-tb tr.fn-out > td { background: color-mix(in srgb, #f87171 7%, var(--d-galva)) !important; } .fn-out .fn-ft { filter: grayscale(1); opacity: .55; } .fn-out .fn-nm b, .fn-out .fn-nm b a.fn-a { color: var(--d-d) !important; text-decoration: line-through; } .fn-tb tr.fn-out td:not(:first-child) { color: var(--d-d); } .fn-out .fn-fo { display: none; }
.fn-ops { display: inline-grid; justify-items: center; gap: 3px; } .fn-ops small { max-width: 84px; font: 700 10px/1.25 Inter, sans-serif; color: var(--d-dz); white-space: normal; }
.fn-sob { display: inline-block; cursor: pointer; user-select: none; -webkit-user-select: none; -webkit-tap-highlight-color: transparent; } .fn-sob > span:first-child { display: inline-flex; align-items: center; gap: 5px; } .fn-sob .fn-per { display: block; } .fn-so { flex: none; color: var(--d-d); } .fn-sob:hover, .fn-sob:hover .fn-so { color: var(--d-t); } .fn-sob:focus-visible { outline: 2px solid var(--d-c); outline-offset: 4px; border-radius: 4px; }
.fn-tb.so-f [data-so="f"] .fn-so, .fn-tb.so-p [data-so="p"] .fn-so { color: var(--d-c); } .fn-tb.so-f [data-so="f"] .a, .fn-tb.so-p [data-so="p"] .a { display: none; } .fn-tb:is(.so-f, .so-p) tr[data-e] { display: none; } .fn-rost .fn-tb:is(.so-f, .so-p) tr.fn-gr:not(.fn-br, .so-g) > td { border-top: 1px solid var(--d-b2) !important; }
@media (min-width: 1001px) and (max-width: 1180px) { .fn-rost .fn-tb td:first-child .fn-pc:has(.fn-ft, .fn-ft0) { width: 262px; max-width: 262px; } }
@media (min-width: 1300px) { .fn-rost .fn-tb td:first-child .fn-pc:has(.fn-ft, .fn-ft0) { width: 336px; max-width: 336px; } }      /* (v1.1.185) "START FOR KAPRIZOV" vienā rindā ar komandu */
@media (max-width: 1000px) { .fn-rost .fn-tb td:first-child .fn-pc:has(.fn-ft, .fn-ft0) { width: 238px; max-width: 238px; } .fn-em .fn-nm small { display: block; color: var(--d-dz); white-space: normal; } .fn-em.ir .fn-nm small { color: var(--d-d); } .fn-em .fn-nm small .fn-tryb { margin-top: 3px; min-height: 32px; } .fn-tb td.fn-et { font-size: 0 !important; padding: 0 !important; } .fn-tb td.fn-et > * { display: none; } }
@media (max-width: 640px) { .fn-ros-v h3 { flex: 1 1 auto; } .fn-ros-v > :is(.fn-rvs, .fn-rtb) { flex: 1 1 100%; margin: 0; } .fn-ros-v > .fn-tryb { order: 1; } .fn-ros-v > .fn-tot { order: 2; } .fn-ros-v > .fn-rvs { order: 3; } .fn-ros-v > .fn-rtb { order: 4; } .fn-rost .fn-tb td:first-child .fn-pc:has(.fn-ft, .fn-ft0) { width: 200px; max-width: 200px; gap: 8px; } .fn-rv { width: 27px; font-size: 10px; letter-spacing: 0; } .fn-ft0 { width: 30px; height: 30px; } }
/* (v1.1.169) sadaļas cilnes (Trade analyzer · Buy low / Sell high) */
.fn-ci { display: inline-flex; margin: 0 0 15px; padding: 3px; border-radius: 12px; border: 1px solid var(--d-b); background: var(--d-seg); } .fn-ci a.nav-a, .fn-ci a.nav-a:is(:hover, :visited) { display: grid; place-items: center; height: 34px; padding: 0 14px; border: 0 !important; border-radius: 9px; font: 600 13.5px/1 Inter, sans-serif !important; color: var(--d-m) !important; text-decoration: none !important; white-space: nowrap; }
.fn-ci a.nav-a:hover { color: var(--d-t) !important; } .fn-ci a.nav-a.akt, .fn-ci a.nav-a.akt:is(:hover, :visited) { background: var(--d-seg-akt); box-shadow: inset 0 0 0 1px var(--d-seg-loks); color: var(--d-t) !important; pointer-events: none; } @media (max-width: 640px) { .fn-ci { display: flex; } .fn-ci a.nav-a { flex: 1; padding: 0 4px; font-size: 13px !important; } }
a.nav-a.fn-li, a.nav-a.fn-li:is(:hover, :visited) { color: var(--d-c) !important; font-weight: 700; text-decoration: none !important; border-bottom: 0; } a.nav-a.fn-li:hover { text-decoration: underline !important; text-underline-offset: 3px; }
.fn-nr > .fn-try-z { flex: none; margin-left: 0; }
.st-key-fn_vietas [data-testid="stHorizontalBlock"] { flex-wrap: wrap !important; gap: 8px !important; }
.st-key-fn_vietas [data-testid="stHorizontalBlock"] > div { min-width: calc(25% - 8px) !important; flex: 1 1 calc(25% - 8px) !important; width: auto !important; }
.st-key-fn_vietas [data-testid="stNumberInputStepDown"], .st-key-fn_vietas [data-testid="stNumberInputStepUp"] { display: none !important; }
.st-key-fan_kr_l, .st-key-fan_kr_r { position: absolute !important; width: 0; height: 0; overflow: hidden; margin: 0 !important; padding: 0 !important; }
.stApp [data-testid="stLayoutWrapper"]:has(> :is(.st-key-fan_kr_l, .st-key-fan_kr_r)) { position: absolute !important; width: 0; height: 0; overflow: hidden; }
/* logrīki Fantasy lapās (skaitļu lauki, izvēlnes, punktu poga, slēdzis) – lapas krāsās, abos motīvos */
:is(.stApp, [data-testid="stPopoverBody"]) [data-testid="stNumberInput"] [data-baseweb="input"], :is(.stApp, [data-testid="stPopoverBody"]) [data-testid="stNumberInputContainer"], :is(.stApp, [data-testid="stPopoverBody"]) [data-baseweb="select"] > div {
  background: var(--d-galva) !important; border: 1px solid var(--d-b) !important; color: var(--d-t) !important; }
:is(.stApp, [data-testid="stPopoverBody"]) [data-testid="stNumberInput"] input, :is(.stApp, [data-testid="stPopoverBody"]) [data-baseweb="select"] input, :is(.stApp, [data-testid="stPopoverBody"]) [data-baseweb="select"] [class*="singleValue"],
:is(.stApp, [data-testid="stPopoverBody"]) [data-baseweb="select"] div { color: var(--d-t) !important; -webkit-text-fill-color: var(--d-t); background: transparent !important; }
:is(.stApp, [data-testid="stPopoverBody"]) [data-baseweb="select"] > div { background: var(--d-galva) !important; }
:is(.stApp, [data-testid="stPopoverBody"]) [data-testid="stNumberInputStepDown"], :is(.stApp, [data-testid="stPopoverBody"]) [data-testid="stNumberInputStepUp"] { background: transparent !important; color: var(--d-d) !important; }
:is(.stApp, [data-testid="stPopoverBody"]) [data-testid="stNumberInputStepDown"]:hover, :is(.stApp, [data-testid="stPopoverBody"]) [data-testid="stNumberInputStepUp"]:hover { color: var(--d-c) !important; }
:is(.stApp, [data-testid="stPopoverBody"]) [data-baseweb="select"] svg { color: var(--d-d) !important; fill: var(--d-d) !important; }
[data-baseweb="popover"] ul[role="listbox"], [data-baseweb="popover"] [data-baseweb="menu"] { background: var(--d-galva) !important; border: 1px solid var(--d-b); }
[data-baseweb="popover"] li[role="option"] { color: var(--d-t) !important; background: transparent !important; }
[data-baseweb="popover"] li[role="option"]:hover, [data-baseweb="popover"] li[aria-selected="true"] { background: color-mix(in srgb, var(--d-cf) 14%, transparent) !important; }
:is(.stApp, [data-testid="stPopoverBody"]) [data-testid="stWidgetLabel"] p { color: var(--d-d) !important; font-size: 12.5px !important; font-weight: 600 !important; }
.stApp [data-testid="stPopoverButton"] { background: var(--d-galva) !important; border: 1px solid var(--d-b) !important; color: var(--d-t) !important;
  border-radius: 12px !important; margin-top: 22px; }
[class*="st-key-fn_popi"] { display: flex !important; flex-direction: row !important; flex-wrap: wrap !important; gap: 8px !important; }      /* (v1.1.161) atstarpe starp pogām */
[class*="st-key-fn_popi"] > div { width: auto !important; flex: none !important; min-width: 0; }
@media (max-width: 640px) { .stApp [data-testid="stPopoverButton"] { margin-top: 2px; } }
[data-testid="stPopoverBody"] [data-testid="stCheckbox"] { margin-top: 6px; }
.stApp [data-testid="stPopoverButton"] p, .stApp [data-testid="stPopoverButton"] span { color: var(--d-t) !important; }
[data-testid="stPopoverBody"] { background: var(--d-galva) !important; border: 1px solid var(--d-b) !important; color: var(--d-t); }
:is(.stApp, [data-testid="stPopoverBody"]) [data-testid="stCheckbox"] label p { color: var(--d-t) !important; }

[data-testid="stDialog"]:has(.fc-h) > div { background: #0b1150 !important; color: var(--d-t) !important;
  border: 1px solid var(--d-b) !important; border-radius: 22px !important; }
[data-testid="stDialog"]:has(.fc-h) button[aria-label="Close"], [data-testid="stDialog"]:has(.fc-h) button[aria-label="Close"] * { color: var(--d-t) !important; }
html.gaiss [data-testid="stDialog"]:has(.fc-h) > div { background: #ffffff !important; }
div[role="dialog"] .fn-tw { background: transparent; box-shadow: none; } div[role="dialog"] .fn-tb th, div[role="dialog"] .fn-tb td:first-child { background: transparent; }
@media (max-width: 760px) {
  .fn-g4 { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px; } .fn-g2 { grid-template-columns: 1fr; }
  .fn-k { padding: 12px 14px; border-radius: 16px; }
  .fn-tb { font-size: 12px; } .fn-tb td:first-child .fn-pc:has(.fn-ft) { width: 150px; max-width: 150px; } .fn-tb .fn-ft { width: 30px; height: 30px; } .fn-ft-l { width: 60px; height: 60px; } .fn-kv { font-size: 22px; }
  .fn-kt td, .fn-kt th { padding: 6px 5px; } .fn-kt th:first-child, .fn-kt td:first-child { padding-left: 8px; white-space: normal; min-width: 92px; }
  /* (v1.1.99) telefonā Drop un Add viens zem otra, pilni vārdi; punkti labajā pusē */
  .fn-mv { grid-template-columns: minmax(0, 1fr) auto; grid-template-areas: "d p" "a p"; row-gap: 4px; }
  .fn-mv > .fn-nm:first-child { grid-area: d; } .fn-mv > .fn-ar { display: none; } .fn-mv > .fn-nm:nth-child(3) { grid-area: a; }
  .fn-mv > .fn-pl { grid-area: p; grid-column: auto; justify-self: end; align-self: center; }
  .fn-mv .fn-nm b { white-space: normal; overflow: visible; }

}
</style>"""
FAN_CSS = FAN_CSS.replace("/*KRASU_CSS*/", "\n".join(
    f'[class*="st-key-fn_lsw_kr"] button:nth-of-type({n_ + 1}) {{ background: linear-gradient(135deg, {c_.split("+")[0]} 35%, {c_.split("+")[-1]} 65%) border-box !important; }}'
    for n_, c_ in enumerate(FAN_KRASAS)))
