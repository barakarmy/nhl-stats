"""
shorts.py – Ice Math (@IceMathHockey) YouTube Shorts: dati, teksti un loģika visiem video veidiem.

PATS NETIEK PALAISTS – palaid ShortsB.py (izskats, kustība, fons, mūzika, logo), kas importē šo failu,
tāpēc abiem jābūt vienā mapē. Abi faili glabājas TIKAI datorā nhl-stats mapē (.gitignore; nav publiskajā repo).
No repozitorija vajag: xg.py, sezonas/ (dati, xG modelis, vēsture kopš 2023/24), sezonas/fantasy_espn*.csv.
Pilna pamācība: SHORTS_KOMANDAS.txt.

VIDEO VEIDI (python ShortsB.py ...; grafiks kopš 12.12.2026 – SHORTS_KOMANDAS.txt 2. sadaļa):
  --veids pirkt_pardot     pirmdienā: 2 SELL HIGH + 2 BUY LOW pēc sezonas vārtiem pret xG (≥ 40 % ESPN) – pirkt_pardot_dati.
  --veids vartsargu_streameri   sestdienā: 3 vārtsargi ≤ 50 % ESPN nākamajai nedēļai (paredzamie starti, pretinieku
        uzbrukums) + SIT THESE – vartsargu_streameri_dati. Abu video izskats – ShortsB.py.
  --veids speletaji | vartsargi | komandas  xG Luck Report (līdz 11.12.2026 pirmdienās; tagad pēc izvēles, bez atskata):
        spēlētāji – vārti pret xG; vārtsargi – GSAx; komandas – PDO, GD pret xGD. 3 "laimīgie" + 3 "nelaimīgie".
        Blakus MP4 – .json ar sarakstu atskatam.
  --atskats video/<mape>   ceturtdienā ~3,5 nedēļas vēlāk (pirmā ceturtdiena pēc ATSKATS_DIENAS = 21 dienas):
        tas pats saraksts, visas spēles no oriģinālā datu datuma līdz jaunākajiem datiem; zaļš = prognoze
        piepildījās, sarkans = nē; < 2 spēles – "TOO FEW GAMES · NOT COUNTED" (pateikts jau ievadā).
        Der arī fantasy video (otrdienas atskats: ADD/STREAM pret mediānu brīvajiem, DROP/BENCH pret savu grupu,
        EVEN netiek skaitīts; sezonas rezultāts – video/fantasy_rezultati.json).
  --veids fantasy          trešdienā: nākamās nedēļas grafiks + 3 pickups (≤ 40 % ESPN rostered) + 2 drops.
  --fakti / --veids fakts --fakts 1,3,5   piektdienā: līdz 5 faktiem (pēdējās 7 dienas līdz datu datumam +
        šobrīd aktīvās sērijas). Vērtējums: retums 55 % + slavenība 25 % + svaigums 20 % + aktīva sērija +8;
        bieži notikumi −25 "(bieži)", atkārtojums 28 dienās −40. Vēsture – video/fakti_vesture.json.
  --veids tiesnesi         mēneša pēdējā piektdienā: ~14 ainas (stingrākie/saudzīgākie, tiesnesis pa spēlēm,
        trakākā spēle pa periodiem + vairākums, periodi līgā, 3 papildainas, mainīgas beigas).
  --gaida                  kuriem video jātaisa atskats un kad.

DATI UN DATUMI: dati GitHub atjaunojas ~08:40 pēc Rīgas laika → pirms ģenerēšanas git pull (pēc ~09:00).
  Katrā kadrā "STATS THROUGH <datums>" = pēdējā NHL spēļu diena (ASV datums), Latvijā parasti vakardiena.
  --lidz 2026-10-18 – izmantot datus tikai līdz šim datumam (citai nedēļai / atkārtošanai).

REZULTĀTS: katrai ģenerācijai sava mape video/<datums>_<veids>/ – .mp4, .txt (virsraksts, apraksts, runa,
  piespraužamais komentārs), thumbnail.png, INFO.txt (kad, kādi dati, komanda, vai/kad atskats), .json (xG, fantasy).
"""
import argparse
import asyncio
import json
import re
import os
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import timedelta

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
import xg as xgm  # noqa: E402

W, H, FPS = 1080, 1920, 30
BG_TOP, BG_BOT = (10, 15, 28), (22, 32, 58)
BALTS, PELEKS, TUMSS, MELNS = (245, 247, 250), (148, 163, 184), (30, 41, 59), (8, 15, 30)
ZALS, SARKANS, ZILS, DZELTENS = (34, 197, 94), (239, 68, 68), (56, 189, 248), (250, 204, 21)
NEITRALS = (100, 116, 139)
XG_BISTAMI = 0.09          # "high-danger" iespēja (~25 % neblokēto metienu; tāpat kā onice.py)
XG_IESPEJA = 0.045         # "scoring chance" (~55 % neblokēto metienu)

KOMANDAS = {
    "ANA": ("Anaheim", "Ducks", (252, 76, 2)), "BOS": ("Boston", "Bruins", (252, 181, 20)),
    "BUF": ("Buffalo", "Sabres", (0, 48, 135)), "CGY": ("Calgary", "Flames", (200, 16, 46)),
    "CAR": ("Carolina", "Hurricanes", (206, 17, 38)), "CHI": ("Chicago", "Blackhawks", (207, 10, 44)),
    "COL": ("Colorado", "Avalanche", (111, 38, 61)), "CBJ": ("Columbus", "Blue Jackets", (0, 38, 84)),
    "DAL": ("Dallas", "Stars", (0, 104, 71)), "DET": ("Detroit", "Red Wings", (206, 17, 38)),
    "EDM": ("Edmonton", "Oilers", (252, 76, 0)), "FLA": ("Florida", "Panthers", (200, 16, 46)),
    "LAK": ("Los Angeles", "Kings", (162, 170, 173)), "MIN": ("Minnesota", "Wild", (21, 71, 52)),
    "MTL": ("Montreal", "Canadiens", (175, 30, 45)), "NSH": ("Nashville", "Predators", (255, 184, 28)),
    "NJD": ("New Jersey", "Devils", (206, 17, 38)), "NYI": ("New York", "Islanders", (0, 83, 155)),
    "NYR": ("New York", "Rangers", (0, 56, 168)), "OTT": ("Ottawa", "Senators", (218, 26, 50)),
    "PHI": ("Philadelphia", "Flyers", (247, 73, 2)), "PIT": ("Pittsburgh", "Penguins", (252, 181, 20)),
    "SJS": ("San Jose", "Sharks", (0, 109, 117)), "SEA": ("Seattle", "Kraken", (153, 217, 217)),
    "STL": ("St. Louis", "Blues", (0, 47, 135)), "TBL": ("Tampa Bay", "Lightning", (0, 40, 104)),
    "TOR": ("Toronto", "Maple Leafs", (0, 32, 91)), "UTA": ("Utah", "Mammoth", (113, 175, 229)),
    "VAN": ("Vancouver", "Canucks", (0, 32, 91)), "VGK": ("Vegas", "Golden Knights", (185, 151, 91)),
    "WSH": ("Washington", "Capitals", (200, 16, 46)), "WPG": ("Winnipeg", "Jets", (4, 30, 66)),
}


def uz_fona(bg):
    """Teksta krāsa, kas labi redzama uz dotā fona (gaišām komandu krāsām – tumšs teksts)."""
    r, g, b = bg[:3]
    return MELNS if 0.299 * r + 0.587 * g + 0.114 * b > 150 else BALTS


def kkrasa(kom):
    return KOMANDAS.get(str(kom), ("", str(kom), NEITRALS))[2]


def kom_nos(kom):
    return KOMANDAS.get(str(kom), ("", str(kom)))[1]


# fonti: vispirms mape shorts_fonti\ blakus skriptam (Inter .otf – nav jāinstalē), tad sistēmas mapes
FONTU_MAPES = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "shorts_fonti"),
               "/usr/share/fonts/opentype/inter", "C:/Windows/Fonts",
               os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "Windows", "Fonts"),   # "Install" tikai sev
               "/Library/Fonts", "/System/Library/Fonts/Supplemental", "/usr/share/fonts/truetype/dejavu"]


def _inter(v):
    """Inter faila nosaukumi: .otf (rsms.me), .ttf, Google Fonts statiskie (Inter_18pt-Black.ttf u.c.)."""
    return [f"Inter-{v}.otf", f"Inter-{v}.ttf", f"Inter_18pt-{v}.ttf", f"Inter_24pt-{v}.ttf", f"Inter_28pt-{v}.ttf"]


FONTI = {"black": _inter("Black") + ["ariblk.ttf", "Arial Black.ttf", "DejaVuSans-Bold.ttf"],
         "bold": _inter("ExtraBold") + _inter("Bold") + ["arialbd.ttf", "Arial Bold.ttf", "DejaVuSans-Bold.ttf"],
         "semi": _inter("SemiBold") + ["seguisb.ttf", "arialbd.ttf", "Arial Bold.ttf", "DejaVuSans-Bold.ttf"],
         "reg": _inter("Medium") + _inter("Regular") + ["arial.ttf", "Arial.ttf", "DejaVuSans.ttf"]}
_fcache = {}


def fonts(veids, izm):
    k = (veids, izm)
    if k not in _fcache:
        for nos in FONTI[veids]:
            p = next((os.path.join(m, nos) for m in FONTU_MAPES if os.path.exists(os.path.join(m, nos))), None)
            if p:
                _fcache[k] = ImageFont.truetype(p, izm)
                break
        else:
            _fcache[k] = ImageFont.load_default(izm)
    return _fcache[k]


def dat(d, gads=False):
    """'Oct 19' vai 'Oct 19, 2026' (strādā arī Windows)."""
    d = pd.Timestamp(d)
    return f"{d:%b} {d.day}" + (f", {d.year}" if gads else "")


def periods_txt(no, lidz):
    no, lidz = pd.Timestamp(no), pd.Timestamp(lidz)
    if no.year != lidz.year:
        return f"{dat(no, True)} – {dat(lidz, True)}"
    return f"{dat(no)} – {dat(lidz, True)}"


def spelu(n):
    return f"{n} game" + ("" if n == 1 else "s")


def bez_neg_nulles(s):
    """"+0.00" / "-0.0" → "0.00" / "0.0" (noapaļota nulle bez zīmes; agrāk kartītēs "−0.00")."""
    s = str(s)
    return s[1:] if re.fullmatch(r"[+\-−]0(\.0+)?", s) else s


def minus(s):
    return s.replace("-", "−")


def sk1(x, zime=False):
    """Skaitlis ar vienu decimāldaļu, bet vesels – bez ".0": 4.0 → "4", 2.2 → "2.2", zime=True: 6.0 → "+6", -3.4 → "-3.4".
    Kopš 14.12.2026 vārtsargu streameros un pirkt/pārdot video (kā fantasy video, kur skaiti vienmēr ir veseli)."""
    v = round(float(x), 1)
    if abs(v) < 0.05:
        v = 0.0
    t = f"{v:+.1f}" if zime else f"{v:.1f}"
    return t[:-2] if t.endswith(".0") else t


def sk(v):
    """numpy → python skaitlis JSON failam."""
    if isinstance(v, (np.integer,)):
        return int(v)
    if isinstance(v, (np.floating, float)):
        return None if not np.isfinite(v) else round(float(v), 4)
    return v


# ================================================================ dati

def ielasit(lidz=None):
    m = pd.read_csv(os.path.join(BASE, "sezonas", "metieni.csv"), low_memory=False)
    if lidz:
        m = m[m["datums"] <= lidz]
    mod = xgm.ielasit_modeli()
    if mod is None:
        raise SystemExit("Nav xG modeļa (sezonas/vesture/xg_modelis.json).")
    m["xg"] = xgm.xg_varbutibas(m, mod)
    m = m[m["xg"].notna()].copy()                                   # bez tukšajiem vārtiem un metienu sērijas
    m["varti"] = pd.to_numeric(m["varti"], errors="coerce").fillna(0)
    m["metejs"] = pd.to_numeric(m["metejs"], errors="coerce")
    m["vartsargs"] = pd.to_numeric(m["vartsargs"], errors="coerce")
    m["uz_v"] = m["tips"].astype(str).isin(["sog", "goal"]).astype(int)
    return m


def logs(m, dienas=None):
    if dienas:
        sak = (pd.Timestamp(m["datums"].max()) - timedelta(days=dienas - 1)).strftime("%Y-%m-%d")
        m = m[m["datums"] >= sak]
    return m


def speletaju_vardi():
    sp = pd.read_csv(os.path.join(BASE, "sezonas", "speletaji.csv"), encoding="utf-8-sig", low_memory=False)
    sp = sp.sort_values("datums").drop_duplicates("playerId", keep="last")
    sp["playerId"] = pd.to_numeric(sp["playerId"], errors="coerce")
    return sp.set_index("playerId")[["vards", "team", "pozicija", "numurs"]]


def speletaju_tabula(m, min_metieni=0):
    g = m.groupby("metejs").agg(G=("varti", "sum"), xG=("xg", "sum"), met=("xg", "size"), sog=("uz_v", "sum"),
                                sp=("game_id", "nunique"))
    g = g[g["met"] >= min_metieni].copy()
    g["d"] = g["G"] - g["xG"]
    return g


def komandu_tabula(m):
    gf = m.groupby("komanda").agg(GF=("varti", "sum"), xGF=("xg", "sum"), SF=("uz_v", "sum"))
    ga = m.groupby("pretinieks").agg(GA=("varti", "sum"), xGA=("xg", "sum"), SA=("uz_v", "sum"))
    gp = pd.concat([m[["game_id", "komanda"]], m[["game_id", "pretinieks"]].rename(columns={"pretinieks": "komanda"})]) \
        .drop_duplicates().groupby("komanda").size().rename("GP")
    t = gf.join(ga, how="outer").join(gp, how="outer").fillna(0)
    t["sh"] = (t["GF"] / t["SF"].where(t["SF"] > 0)) * 100
    t["sv"] = (1 - t["GA"] / t["SA"].where(t["SA"] > 0)) * 100
    t["PDO"] = t["sh"] + t["sv"]
    t["GD"], t["xGD"] = t["GF"] - t["GA"], t["xGF"] - t["xGA"]
    return t


def vartsargu_tabula(m):
    x = m[m["vartsargs"].notna()]
    g = x.groupby("vartsargs").agg(kom=("pretinieks", "last"), met=("xg", "size"), SA=("uz_v", "sum"), GA=("varti", "sum"),
                                   xGA=("xg", "sum"), GP=("game_id", "nunique"))
    g["GSAx"] = g["xGA"] - g["GA"]
    g["sv"] = (1 - g["GA"] / g["SA"].where(g["SA"] > 0)) * 100
    g["GSAx_sp"] = g["GSAx"] / g["GP"]
    return g


def bilance(no=None, lidz=None):
    """Komandu W-L-OTL un punkti no sezonas/speles.csv (regulārā sezona, pēc izvēles – datumu intervālā)."""
    s = pd.read_csv(os.path.join(BASE, "sezonas", "speles.csv"), encoding="utf-8-sig", low_memory=False)
    s = s[s["home_total"].notna() & (s["speles_tips"].astype(str) == "2")]
    if no:
        s = s[s["datums"] >= no]
    if lidz:
        s = s[s["datums"] <= lidz]
    r = {}
    for x in s.itertuples(index=False):
        ot = str(x.spele_beidzas) != "REG"
        for k in (x.home_team, x.away_team):
            b = r.setdefault(k, [0, 0, 0])
            if x.uzvaretajs == k:
                b[0] += 1
            elif ot:
                b[2] += 1
            else:
                b[1] += 1
    return {k: (v[0], v[1], v[2], 2 * v[0] + v[2]) for k, v in r.items()}


def zimogs_jauns(no, lidz, dienas):
    return f"STATS THROUGH {dat(lidz, True).upper()}  ·  " + (f"LAST {dienas} DAYS" if dienas else "SEASON TO DATE")


ATSKATS_DIENAS = 21        # xG atskats ne agrāk kā pēc 3 nedēļām (vārtsargiem / komandām vajag vairāk spēļu)


def atskata_diena():
    """Kad būs atskats: pirmā ceturtdiena pēc ATSKATS_DIENAS dienām (tāpat kā INFO.txt "ieteicamais")."""
    d = pd.Timestamp.now().normalize() + timedelta(days=ATSKATS_DIENAS)
    return d + timedelta(days=(3 - d.weekday()) % 7)


def atskata_teksts(runai=True):
    d = atskata_diena()
    return f"We'll check back on {d:%B} {d.day}." if runai else f"Check-back: {dat(d)}"


def skripts():
    """Faila nosaukums, ar kuru skripts palaists (ShortsB.py) – lai instrukcijās būtu pareizā komanda."""
    n = os.path.basename(sys.argv[0]) if sys.argv and sys.argv[0] else ""
    return n if n.lower().endswith(".py") and n.lower() != "shorts.py" else "ShortsB.py"


# ================================================================ frāzes balsij (dažādība)

class Frazes:
    """Kontekstuāla frāžu izvēle.
    Katra frāze = (teksts, tonis, tagi). Toņi: analytical / cheeky / dramatic / accountability.
    Tagi: "=x" – frāze der TIKAI, ja situācijā ir x (piem. "=sv" – PDO galvenokārt no vārtsarga);
          "x"  – frāze īpaši der situācijai x (piem. "maz" – maza izlase), bet var tikt izmantota arī citur.
    Izvēle: neatkārto frāzi vienā video, izvairās no frāzēm, kas bija pēdējos video (video/frazes_vesture.json),
    un nedod divreiz pēc kārtas vienu toni."""
    vesture = set()          # frāzes no pēdējiem video (ielādē main): pēdējie 3 + šī paša veida pēdējie 3
    veids = None             # šī video veids (main)
    jaunas = []              # šajā palaišanā izmantotās (main saglabā vēsturē)

    def __init__(self):
        import random
        self.rnd = random.Random()
        self.izmantotas = set()
        self.tonis = None

    def __call__(self, grupa, ctx=()):
        ctx = set(ctx)
        visas = FRAZES[grupa]
        der = [f for f in visas if all(t[1:] in ctx for t in f[2] if t.startswith("="))] or list(visas)

        def punkti(f):
            p_ = self.rnd.random() * 2.5
            if f[0] in self.izmantotas:
                p_ -= 100                                             # nekad divreiz vienā video
            if f[0] in Frazes.vesture:
                p_ -= 6                                               # bija pēdējos video
            if any(t.lstrip("=") in ctx for t in f[2]):
                p_ += 3                                               # tieši par šo situāciju
            if f[1] == self.tonis:
                p_ -= 1.5                                             # cits tonis nekā iepriekšējai frāzei
            return p_
        x = max(der, key=punkti)
        self.izmantotas.add(x[0])
        self.tonis = x[1]
        Frazes.jaunas.append(x[0])
        return x[0]


FRAZU_VESTURE = "frazes_vesture.json"
FRAZU_VESTURE_N = 80             # cik pēdējo video glabāt (~3 mēneši; līdz 10.11.2026 – 20 ≈ 3 nedēļas)
FRAZU_VEIDA_N = 3                # kartīšu frāzes / beigu frāze / jautājums neatkārtojas arī šī paša veida pēdējos 3 video

# video beigu teikums (pirms "Follow…") – nejauši, neatkārto pēdējos video lietotos
BEIGU_FRAZES = {
    "speletaji": ["Luck runs out. Expected goals don't.",
                  "Shooting luck fades. Good chances don't.",
                  "Hot sticks cool off. The chances tell you who's for real.",
                  "Finishing streaks come and go. Shot quality stays.",
                  "Goals are loud. Expected goals are honest.",
                  "The scoreboard lies for a while. Never for long."],
    "komandas": ["PDO always comes back to one hundred.",
                 "Over a full season, PDO drifts back to one hundred.",
                 "Bounces even out. They always do.",
                 "Luck evens out over a season. The process stays.",
                 "Hot shooting and hot goaltending never last forever.",
                 "Bounces are borrowed. Eventually, they get paid back."],
    "vartsargi": ["Goalies run hot and cold. The numbers show which one is real.",
                  "Save percentage swings. Expected goals tell the real story.",
                  "A hot goalie can steal a month. Can he keep it up?",
                  "Every goalie streak ends. The only question is when.",
                  "Goaltending is voodoo. The numbers help a little.",
                  "One hot month doesn't make a wall. Three might."],
}


# streameru video (trešdiena): ievads un grafika teikums
STREAM_IEVADS = ["{N} fantasy hockey streamers for the rest of the week, all {rost}.",
                 "Need games before Sunday? {N} streamers, all {rost}.",
                 "{N} quick adds for the rest of the week, all {rost}.",
                 "{N} players to stream before Sunday, all {rost}.",
                 "Short on games this week? {N} streamers, all {rost}.",
                 "Your streaming options for the rest of the week: {N} players, all {rost}."]
STREAM_GRAFIKS = ["First, the schedule. {k} {teams} {plays} {g} games before Sunday.",
                  "The schedule first: {k} {teams} still {has} {g} games this week.",
                  "Here's who plays the most: {k} {teams} with {g} games before Sunday.",
                  "{k} {teams} {plays} {g} games before Sunday. That's where the streams are.",
                  "Most games left this week: {k} {teams} with {g}."]

# ---- ievadi / beigas / virsraksti (kopš 10.11.2026 – lai viena veida video nesākas un nebeidzas vārds vārdā vienādi;
#      izvēle reta_frase pēc video veida; pirmais katrā sarakstā – līdzšinējais teksts)
XG_IEVADS = {
    "speletaji": ["Which NHL scorers are running on luck? Goals versus expected goals, {no} to {lidz}.",
                  "Lucky or due? Goals against expected goals, {no} to {lidz}.",
                  "Who's scoring more than the chances say, and who's getting robbed? {no} to {lidz}.",
                  "Goals versus expected goals since {no}. Here's who's lucky, and who's due.",
                  "Expected goals cut through the hot streaks. Here's the luck report, {no} to {lidz}."],
    "vartsargi": ["Which NHL goalies are stealing games, and which are costing them? Goals saved above expected.",
                  "Goals saved above expected: who's stealing games, and who's leaking them?",
                  "Which goalies are really hot, and which are just lucky? Goals saved above expected.",
                  "Save percentage can fool you. Goals saved above expected can't. Here's who's stealing games."],
    "komandas": ["Which NHL teams are living on luck? PDO adds shooting and save percentage. Average is one hundred.",
                 "PDO is shooting plus save percentage, and it drifts back to one hundred. Here's who's furthest away.",
                 "Lucky or good? PDO tells us which teams are riding the bounces. Average is one hundred.",
                 "Which records are real? PDO, shooting plus save percentage, where one hundred is average."],
}
FANTASY_IEVADS = [   # (ar drop spēlētājiem, bez) – {N} Three, {n} three, {D} two
    ("{N} fantasy hockey {pickups} for next week, all {rost}, plus {D} {players} to drop or bench.",
     "{N} fantasy hockey {pickups} for next week, all {rost}."),
    ("Next week's fantasy waiver wire: {n} {adds}, all {rost}, and {D} {players} to cut.",
     "Next week's fantasy waiver wire: {n} {adds}, all {rost}."),
    ("{N} {pickups} your league is sleeping on, all {rost}, plus {D} {drops}.",
     "{N} {pickups} your league is sleeping on, all {rost}."),
    ("Your waiver wire for next week: {n} {adds}, all {rost}, and {D} {drops}.",
     "Your waiver wire for next week: {n} {adds}, all {rost}."),
]
FANTASY_GRAFIKS = [  # (ir komandas ar 2 spēlēm, nav)
    ("First, the schedule. {k} teams play four games next week, {d} play only two.",
     "First, the schedule. {k} teams play four games next week."),
    ("The schedule first: {k} teams get four games next week, {d} get just two.",
     "The schedule first: {k} teams get four games next week."),
    ("Start with the schedule. Four games for {k} teams, only two for {d}.",
     "Start with the schedule. Four games for {k} teams next week."),
]
FANTASY_DROP_SAK = {"vairaki": ["Now, players to drop or bench. ", "Now, the players to cut or bench. ", "Time for the drops. ",
                                "And {D} players we'd move on from. "],
                    "viens": ["Now, one player to drop or bench. ", "Time for the drop. ", "And one player we'd move on from. "]}
XG_ATS_IEVADS = ["On {d}, we flagged {n} NHL {X} as lucky or unlucky. Here's what happened next.",
                 "Back on {d}, the numbers flagged {n} NHL {X}. Here's what happened since.",
                 "Our xG list from {d}: {n} NHL {X}, lucky or unlucky. Time to check."]
XG_ATS_BEIGAS = [("The call went {r}.", "No hiding misses. Follow for weekly NHL stats."),   # ShortsB: → "Follow for the next call…"
                 ("{r} this time.", "Every call, no edits. Follow, and we'll check the next list too."),
                 ("That's {r}.", "Hits and misses, all on the record. Follow for the next check-back."),
                 ("Final count: {r}.", "We always check our work. Follow for the next one.")]
# Stingrais vērtējums (kopš nedēļas 30.11.–6.12.2026): ieteikums ir pareizs TIKAI tad, ja tas pārspēja tipisko spēlētāju;
# tieši tipisks = NO EDGE = neizdevies (skaitās kā kļūda). Agrākās nedēļas – kā līdz šim (EVEN netika skaitīts).
FANTASY_ATS_STINGRI_NO = "2026-11-30"
FA_NO_EDGE = {"add": ["Only typical. No edge, so that one counts as a miss.",
                      "Same as a typical pickup. No edge counts against us.",
                      "Matched a typical waiver add. That's a miss in our book."],
              "drop": ["Right at typical. No edge, so that one goes against us.",
                       "Exactly typical for his group. We count that as a miss.",
                       "No worse than a typical rostered player. That one's on us."]}
FAN_ATS_IEVADS = ["Here's how our fantasy picks did, week of {no} to {lidz}.",     # bez jautājuma: jaunajā izskatā pirms tā
                  "Time to check last week's fantasy calls. {no} to {lidz}.",     # jau ir rezultāts ("3 for 3 last week")
                  "Last week's pickups, {no} to {lidz}."]
FAN_ATS_BEIGAS = ["We went {t} for {k} last week{vien}, and {H} for {T} this season. Follow for weekly fantasy hockey tips.",
                  "{t} for {k} last week{vien}, {H} for {T} on the season. New picks every Sunday. Follow so you don't miss them.",
                  "Last week: {t} for {k}{vien}. Season: {H} for {T}. Follow for Sunday's pickups."]
# YouTube virsrakstu saraksti (kopš 09.12.2026 – vairāk variantu; izvēlas virsraksts_galigais: neatkārtojas, visilgāk nelietotais)
VIRSR_XG_ATS = ["We called these NHL {X} lucky. Were we right? ({rez}) 🏒",
                "Did xG get it right? Our calls on NHL {X}, checked ({rez})",
                "Hit or miss? We checked our xG calls on NHL {X} ({rez})",
                "{rez} on our xG calls – all the NHL {X} we flagged, checked",
                "xG follow-up: how our NHL {X} calls aged ({rez})",
                "Three weeks later: were the numbers right about these NHL {X}? ({rez})",
                "Lucky or not? Checking our NHL {X} calls – {rez}"]
VIRSR_FAN_ATS = ["Our fantasy hockey picks went {rez} last week – full results 🏒",
                 "Did our fantasy pickups pay off? {rez} last week",
                 "{rez}: every fantasy hockey pick from last week, checked",
                 "Fantasy waiver recap: we went {rez} – no edits",
                 "Fantasy hockey report card, week of {wk}: {rez}",
                 "We went {rez} on last week's fantasy hockey picks – here's every call",
                 "How did last week's fantasy pickups do? {rez}, no excuses",
                 "Grading our fantasy hockey picks for {wk}: {rez}",
                 "Did you add our picks? Here's how they did ({rez})",
                 "Last week's fantasy hockey adds and drops: {rez} – the receipts",
                 "Fantasy hockey hits and misses, {wk}: we went {rez}",
                 "{rez} last week – our fantasy hockey waiver calls, graded"]
# kad nesaskaitīto (EVEN / gandrīz nespēlēja) vairāk nekā skaitīto – virsrakstā nav "1/1" (tas maldinātu)
VIRSR_FAN_ATS_KLUSS = ["Every fantasy hockey pick from last week, checked 🏒",
                       "Fantasy waiver recap: how last week's picks really did",
                       "Our fantasy hockey picks from last week – the full results, no edits",
                       "Fantasy hockey report card: our picks for {wk}, graded",
                       "Last week's fantasy hockey picks – hits, misses and too close to call",
                       "How did our fantasy pickups really do? Week of {wk}, every call"]
VIRSR_TIESNESI = ["NHL referee report: {Men} {gads} – Who called the most penalties? 🦓",
                  "Which NHL ref called the most penalties in {Men}?",
                  "The strictest NHL referee of {Men} – the numbers",
                  "{Men} {gads} referee report: who blew the whistle the most?",
                  "NHL refs in {Men} {gads}: the strictest, the most lenient, the wildest game",
                  "Who calls the most penalties? NHL referee report for {Men} {gads}"]
PIN_KOMENTARS_EPASTS = [
    "Want the full fantasy hockey sheet (Google Sheets, updated daily)? Our email is in the description. "
    "Send us a message with the subject \"SHEET\" and we'll get back to you with all the info!",
    "Which pickup are you grabbing? And if you want the full daily sheet, email us – subject \"SHEET\", address in the description.",
    "Questions about a player? Ask below. For the full daily fantasy sheet, email us with the subject \"SHEET\" (address in the description).",
    "Want our full fantasy hockey sheet? It updates every day. Email address is in the description – subject \"SHEET\"."]
ROST_TIP = {"EXPECT A COOLDOWN": ["EXPECT A COOLDOWN", "COOLDOWN AHEAD"],          # rostered rinda xG kartītē (ekrānā)
            "SELL-HIGH CANDIDATE": ["SELL-HIGH CANDIDATE", "SELL HIGH NOW"],
            "GOALS ARE COMING": ["GOALS ARE COMING", "DON'T SELL LOW"],
            "BUY-LOW CANDIDATE": ["BUY-LOW CANDIDATE", "BUY LOW NOW"],
            "RIDE THE HOT HAND": ["RIDE THE HOT HAND", "START HIM"],
            "HOLD – HE'LL TURN IT": ["HOLD – HE'LL TURN IT", "DON'T DROP HIM"],
            "BENCH UNTIL HE TURNS IT": ["BENCH UNTIL HE TURNS IT", "SIT HIM FOR NOW"]}
GRAFIKA_BIRKAS = ["Ride the schedule", "Chase the games", "Volume wins the week", "Games are points"]

# fantasy video beigas (krāsu skaidrojums + follow) – neatkārto pēdējos 5 fantasy video (katrs variants ~reizi 6 nedēļās)
FANTASY_BEIGAS = [
    "Green matchups are the weakest defenses by expected goals against. Follow for weekly fantasy hockey tips.",
    "Green means a soft defense, red means a tough one. Follow for weekly fantasy hockey tips.",
    "The greener the schedule, the better the week. Follow for fantasy pickups every week.",
    "Check the colors: green games are the easiest matchups. Follow for next week's pickups.",
    "Soft defenses in green, tough ones in red. Plan your lineup around them. Follow for weekly fantasy tips.",
    "Schedule wins fantasy weeks, and green games are where the points are. Follow for weekly fantasy hockey tips.",
]


AKT_MAPE = {"mape": None}                 # main() ieliek a.mape – lai reta_frase() zina, kur ir vēsture


def reta_frase(saraksts, mape=None, veids=None, n=5):
    """Nejaušs variants, kas nav bijis pēdējos n video (veids=None – jebkura veida; citādi tikai šī veida video).
    Vēsture: video\\frazes_vesture.json. Izmantotais tiek pierakstīts vēsturē."""
    import random
    bija = set()
    try:
        with open(os.path.join(mape or AKT_MAPE["mape"], FRAZU_VESTURE), encoding="utf-8") as f:
            vest = [v for v in json.load(f) if veids is None or v.get("veids") == veids]
        bija = {x for v in vest[-n:] for x in v.get("frazes", [])}
    except Exception:                                                 # noqa: BLE001
        pass
    atsl = lambda x: x if isinstance(x, str) else repr(x)          # noqa: E731  (pāri – vēsturē kā teksts)
    der = [x for x in saraksts if atsl(x) not in bija and atsl(x) not in Frazes.jaunas] or saraksts
    x = random.choice(der)
    Frazes.jaunas.append(atsl(x))
    return x


# ---- teksti, kas citādi skanētu katrā video vienādi (izvēle ar reta_frase – ilgāka vēsture)
KAS_TAS = ["Who is it?", "Can you guess who?", "Any idea who?", "Who do you think it is?", "Take a guess.", "Who could it be?"]
KAS_VINI = ["Who are they?", "Can you guess who?", "Any idea who?", "Take a guess."]
VERDIKTA_APAKSA = ["NUMBERS TELL A STORY. HERE'S WHAT IT MEANS.", "HERE'S THE BOTTOM LINE.", "WHAT THE NUMBERS ARE SAYING.",
                   "THE SHORT VERSION.", "STRIP OUT THE NOISE. HERE'S WHAT'S LEFT.", "IF YOU REMEMBER ONE THING…"]
UZLIME_NR1 = ["STAY FOR #1", "#1 WILL SURPRISE YOU", "WAIT FOR #1", "DON'T SKIP #1"]
UZLIME_MINI = ["GUESS BEFORE THE REVEAL", "MAKE YOUR GUESS", "WHO'S YOUR PICK?", "REVEAL COMING UP"]
UZLIME_ATSKATS = ["SEE EVERY CALL", "HITS AND MISSES", "EVERY CALL, NO EDITS", "THE FULL SCORECARD"]
UZLIME_FANTASY = ["SAVE THIS FOR YOUR WAIVERS", "BEAT YOUR LEAGUE TO THEM", "GRAB THEM BEFORE MONDAY",
                  "YOUR WAIVER CHEAT SHEET", "WHO TO ADD, WHO TO CUT"]
UZLIME_STREAMERI = ["STREAM BEFORE SUNDAY", "3 QUICK ADDS", "BEAT YOUR LEAGUE TO THEM",
                    "YOUR STREAMING CHEAT SHEET", "SAVE THIS FOR YOUR LINEUP"]
FAKTI_BEIGAS = [("WHICH ONE SURPRISED YOU MOST?", "Which one surprised you? Comment the number."),
                ("WHICH STAT WINS THE WEEK?", "Which stat wins the week? Comment the number."),
                ("PICK ONE. COMMENT THE NUMBER.", "Pick your favorite and drop the number in the comments."),
                ("WHICH ONE DIDN'T YOU SEE COMING?", "Which one didn't you see coming? Comment the number."),
                ("VOTE WITH A NUMBER.", "Vote for the best one with a number in the comments.")]
# Google Sheets piedāvājums fantasy / streameru video. YouTube NAV privāto ziņu, un saites Shorts aprakstā / komentāros
# nav klikšķināmas – tāpēc (kopš 04.11.2026): e-pasts aprakstā, temats "SHEET" (balss, verdikta aina, apraksts, piespraustais
# komentārs); ar saiti (Etsy) → "Link in the channel". Bez e-pasta (KONTAKTS_EPASTS = "") → vecais "Comment SHEET".
KONTAKTS_EPASTS = "icemathhockey@gmail.com"   # --kontakts cits@epasts.lv to aizstāj vienam video
JAUNI_TEKSTI = True               # jaunā izskata balss teksti (piem. ", and climbing." pie rostered %); ShortsB.py --vecais → False
ISS = False                       # ShortsB --iss: īsā versija – SHEET piedāvājums tikai aprakstā/komentārā, ne balsī
SHEET_SAITE = ""                  # piem. "https://www.etsy.com/listing/..." – kad būs Etsy sludinājums
FANTASY_CTA = ["Want the full fantasy sheet, updated every day? Comment SHEET below.",
               "The full fantasy sheet updates every day. Comment SHEET if you want it.",
               "Want every player, every day, in one sheet? Comment SHEET below."]
# Fantasy / streameru kartītes balsī – rostered % teikums (kopš 04.11.2026 nejaušs variants; aug ≥ +0,5 / krīt ≤ −0,5 punkti
# pēdējās ~5 dienās (tā pati līkne, kas kartītē "ROSTERED ON ESPN · LAST 5 DAYS"); vienā video neatkārtojas,
# un ne tie paši, kas pēdējos 2 šī veida video). {r} = rostered %, {a} = 100 − r (cik līgās brīvs).
FANTASY_PEDEJAIS = ["And now, our top pickup of the week.", "And finally, the number one add.", "Now, the pickup we like most.",
                    "And the best add of the week."]
ROST_KAPJ = ["Rostered in only {r} percent of leagues, and climbing.",
             "Only {r} percent of leagues have him, and that number is rising.",
             "He's in just {r} percent of leagues, but more managers are grabbing him.",
             "Still available in {a} percent of leagues, but managers are catching on.",
             "Only {r} percent rostered so far, and the number keeps going up.",
             "{r} percent rostered, and rising. The secret is getting out.",
             "Rostered in just {r} percent of leagues, and trending up.",
             "Only {r} percent of managers have him, but that's changing.",
             "Just {r} percent rostered, and his ownership is on the rise.",
             "Still only {r} percent rostered, but the adds are picking up.",
             "He's in only {r} percent of leagues, and more teams add him every day."]
ROST_PARASTI = ["Rostered in only {r} percent of leagues.",
                "Only {r} percent of leagues have him.",
                "He's rostered in just {r} percent of leagues.",
                "Still available in {a} percent of leagues.",
                "Only {r} percent rostered on ESPN.",
                "Just {r} percent of managers have him.",
                "{r} percent rostered. Most leagues are sleeping on him.",
                "Still on the wire in most leagues: just {r} percent rostered.",
                "Owned in only {r} percent of leagues."]
ROST_KRIT = ["Rostered in only {r} percent of leagues, and some managers are even dropping him.",
             "Only {r} percent rostered, and that number is dropping. Their loss.",
             "Managers are letting him go: just {r} percent rostered.",
             "His rostered rate is falling, down to {r} percent. That's your window.",
             "Only {r} percent of leagues have him, and fewer every day.",
             "Just {r} percent rostered, and sliding. Nobody's watching.",
             "Still available in {a} percent of leagues, and more managers are cutting him.",
             "Rostered in just {r} percent of leagues, and trending down. Good timing to grab him.",
             "Only {r} percent rostered, and dropping. The numbers say that's a mistake.",
             "Fewer managers have him every day. Just {r} percent now."]
ROST_MAZ_KAPJ = ["Rostered in almost no leagues, but that's starting to change.",
                 "Almost nobody has him yet, but the adds are coming in.",
                 "Barely rostered anywhere, and climbing.",
                 "He's on the wire almost everywhere, but managers are starting to notice."]
ROST_MAZ = ["Rostered in almost no leagues.", "Almost nobody has him.", "He's on the wire in nearly every league.",
            "Barely rostered anywhere."]


def rost_teikums(rost, tend, veids):
    """Rostered % teikums kartītei (balsij). tend: 1 = aug, -1 = krīt, 0 = līdzīgi (pēdējās ~5 dienās).
    --vecais (JAUNI_TEKSTI = False) – vecais vienādais teksts."""
    if not JAUNI_TEKSTI:
        return (f"Rostered in only {rost:.0f} percent of leagues" if rost >= 0.5 else "Rostered in almost no leagues") + "."
    if rost >= 0.5:
        sar = ROST_KAPJ if tend > 0 else (ROST_KRIT if tend < 0 else ROST_PARASTI)
    else:
        sar = ROST_MAZ_KAPJ if tend > 0 else ROST_MAZ
    robezas = {"most leagues": 45, "sleeping on him": 45, "Nobody's watching": 20}   # neder, ja rostered % jau liels
    sar = [x for x in sar if all(k not in x or rost < v for k, v in robezas.items())] or sar
    return reta_frase(sar, veids=veids, n=2).format(r=f"{rost:.0f}", a=f"{100 - rost:.0f}")


FANTASY_CTA_EPASTS = ["Want the full fantasy sheet, updated every day? Drop us an email with the subject SHEET. "
                      "The address is in the description.",
                      "The full fantasy sheet updates every day. For more info, drop us an email with the subject SHEET. "
                      "The address is in the description.",
                      "Want every player, every day, in one sheet? Email us with the subject SHEET for more info. "
                      "The address is in the description.",
                      "Want every skater's numbers, updated daily? Email us with the subject SHEET. The address is in the description.",
                      "Our full fantasy sheet updates every morning. Email us with the subject SHEET. The address is in the description.",
                      "Track every player yourself with our daily fantasy sheet. Send an email with the subject SHEET. "
                      "The address is in the description."]
FANTASY_CTA_SAITE = ["Want the full fantasy sheet, updated every day? The link is in the channel.",
                     "The full fantasy sheet updates every day. Find the link in the channel.",
                     "Want every player, every day, in one sheet? The link is in the channel."]
YT_NOKL_TAGI = {"#nhl", "#hockey", "#fantasyhockey", "#nhlstats"}   # jau ir YouTube Upload defaults – .txt tos nedublē
# āķa balss (ShortsB): {G} {vv} {x} – spēlētāji; {gs} – vārtsargi; {w} {l} – komandas
AKIS_SP = ["{G} {vv}. He should have {x}.", "{G} {vv}, but only {x} expected.", "{G} {vv}. The chances say {x}."]
AKIS_SP_NE = ["{G} {vv}. He should have {x}.", "{G} {vv} on {x} expected.", "The chances say {x}. He has {G}."]
AKIS_VA_LABS = ["This goalie is stealing games: {gs} saved above expected.", "{gs} saved above expected. This goalie is stealing games.",
                "One goalie has saved {gs} more than expected."]
AKIS_VA_SLIKTS = ["This goalie is costing his team: {gs} worse than expected.", "{gs} worse than expected. This goalie is costing games.",
                  "One goalie has allowed {gs} more than expected."]
AKIS_KOM_LAIM = ["This team is {w} and {l}. And it's mostly luck.", "{w} wins, {l} losses. And a lot of it is luck.",
                 "This team is {w} and {l}, and the numbers say it won't last."]
AKIS_KOM_NELAIM = ["This team is {w} and {l}. But they're better than that.", "{w} and {l}, but the numbers say they deserve more.",
                   "This team's record is lying. They're better than {w} and {l}."]
# tiesnešu ainu ievadi (mēneša video – neatkārto pēdējos 2 tiesnešu video)
REF_GAME_BY_GAME = ["Game by game: {n} of his {m} games went over the league average.",
                    "Look at his nights: {n} of {m} games went over the league average.",
                    "It wasn't one wild night. {n} of his {m} games went over the league average."]
REF_PERIODI = ["Period by period: the {per} alone had {k} penalties.", "Break it down: the {per} alone had {k} penalties.",
               "The {per} alone had {k} penalties."]
REF_LIGA = ["Across the league, the {per} period had the most whistles: {pct} percent of all penalties.",
            "League-wide, the {per} period is when the whistles come: {pct} percent of all penalties.",
            "And when do refs call the most? The {per} period: {pct} percent of all penalties."]


def beigu_frase(veids):
    import random
    v = BEIGU_FRAZES[veids]
    der = [x for x in v if x not in Frazes.vesture and x not in Frazes.jaunas] or v
    x = random.choice(der)
    if x not in Frazes.jaunas:
        Frazes.jaunas.append(x)
    return x


def _fr(*rindas):
    """("teksts", "tonis", "tagi atstarpēm") → [(teksts, tonis, (tagi,))]."""
    return [(r[0], r[1], tuple(r[2].split()) if len(r) > 2 else ()) for r in rindas]


_ATS_OK = _fr(("Called it.", "accountability"), ("Right on cue.", "cheeky"), ("The numbers held up.", "analytical"))
_ATS_NE = _fr(("Not this time.", "accountability"), ("The model missed.", "accountability"), ("The story changed.", "dramatic"))
_ATS_MAZ = _fr(("Too early to tell.", "analytical"), ("Small sample.", "analytical"), ("Check back later.", "accountability"),
               ("Not enough games to judge.", "analytical"), ("The jury is still out.", "dramatic"))

FRAZES = {
    # ---- xG video: spēlētāji (maz = < 20 metieni; xg_aug = 3+ xG – stiprs process)
    "sp_laim": _fr(("The finishing is running hot.", "analytical"),
                   ("He's scoring more than the chances suggest.", "analytical"),
                   ("Can he keep this pace?", "dramatic", "maz"),
                   ("Regression risk: elevated.", "analytical"),
                   ("Great results. Let's see the shot quality.", "cheeky", "maz"),
                   ("Sell high?", "cheeky"),
                   ("The puck keeps finding the net.", "cheeky"),
                   ("That shooting percentage won't hold.", "analytical"),
                   ("Enjoy it while it lasts.", "cheeky"),
                   ("The goals are ahead of the chances.", "analytical")),
    "sp_nelaim": _fr(("The chances are there.", "analytical", "xg_aug"),
                     ("The finishing hasn't followed.", "analytical"),
                     ("Bad results. Promising process.", "cheeky", "=xg_aug"),
                     ("A buy-low candidate?", "dramatic"),
                     ("The shot quality is encouraging.", "analytical", "=xg_aug"),
                     ("Don't judge the player by goals alone.", "cheeky"),
                     ("The goals should follow.", "analytical", "xg_aug"),
                     ("Snakebitten, not struggling.", "cheeky"),
                     ("The chances say patience.", "analytical", "xg_aug"),
                     ("A breakout is coming.", "dramatic", "=xg_aug")),
    # ---- komandas (sh / sv – no kā galvenokārt nāk PDO novirze; xgd+ / xgd- – xG starpība; maz = < 6 spēles)
    "kom_laim": _fr(("The bounces are going their way.", "cheeky"),
                    ("They're finishing everything right now.", "analytical", "=sh"),
                    ("Their goalie is doing a lot of the work.", "analytical", "=sv"),
                    ("The scoreboard may be flattering them.", "cheeky", "=xgd-"),
                    ("Can the hot streak hold?", "dramatic", "maz"),
                    ("The results are running ahead of the process.", "analytical", "=xgd-"),
                    ("Good team. Unsustainably good results?", "dramatic", "=xgd+"),
                    ("Everything is going in.", "cheeky", "sh"),
                    ("The record is ahead of the play.", "analytical", "xgd-"),
                    ("Luck is on their side.", "dramatic"),
                    ("This pace won't hold.", "analytical")),
    "kom_nelaim": _fr(("The scoreboard is telling a different story.", "dramatic"),
                      ("The process looks better than the results.", "analytical", "xgd+"),
                      ("They're creating more than they're getting.", "analytical", "=sh"),
                      ("Don't confuse bad results with bad hockey.", "cheeky", "=xgd+"),
                      ("The finishing hasn't caught up.", "analytical", "=sh"),
                      ("The saves haven't been there.", "analytical", "=sv"),
                      ("Worth watching before the turnaround.", "dramatic", "maz"),
                      ("The bounces owe them.", "cheeky"),
                      ("Better than the standings say.", "analytical", "xgd+"),
                      ("The turnaround is coming.", "dramatic"),
                      ("Unlucky, not bad.", "cheeky")),
    # ---- vārtsargi (maz = < 5 spēles; xga_aug = komanda ielaiž daudz xG – aizsardzība nepalīdz)
    "va_labs": _fr(("He's saving more than expected.", "analytical"),
                   ("That's a serious hot streak.", "dramatic"),
                   ("The numbers are elite right now.", "analytical"),
                   ("Can he sustain this level?", "dramatic", "maz"),
                   ("He's keeping them in games.", "cheeky", "xga_aug"),
                   ("He's stopping everything.", "dramatic"),
                   ("Elite saves, night after night.", "analytical"),
                   ("He's covering for his defense.", "analytical", "=xga_aug"),
                   ("Hard to beat right now.", "cheeky")),
    "va_slikts": _fr(("The results look worse than the saves.", "analytical", "=xga_aug"),
                     ("Below expected. But for how long?", "dramatic"),
                     ("The defense matters, too.", "analytical", "=xga_aug"),
                     ("Is this a slump or a warning sign?", "dramatic"),
                     ("The next stretch will tell us more.", "accountability", "maz"),
                     ("The saves just aren't there.", "analytical"),
                     ("Too many soft goals.", "dramatic"),
                     ("A rough stretch in net.", "analytical"),
                     ("He needs a reset.", "dramatic")),
    # ---- xG atskats: pēc rezultāta (vispārīgās + konkrētās situācijas frāzes)
    "maz": _ATS_MAZ,
    "kom_maz": _ATS_MAZ,
    "sp_laim_ok": _ATS_OK + _fr(("Back to earth.", "cheeky"), ("The regression showed up.", "analytical", "=atdzisa"),
                                ("The heater cooled off.", "cheeky", "=atdzisa"), ("Right back to normal.", "analytical", "=normal"),
                                ("Exactly what the chances said.", "analytical", "=normal")),
    "sp_laim_ne": _ATS_NE + _fr(("Still hot.", "dramatic"), ("The heater continues.", "cheeky"),
                                ("Regression can wait.", "cheeky")),
    "sp_nelaim_ok": _ATS_OK + _fr(("The goals came.", "dramatic", "=varti"), ("The dam finally broke.", "dramatic", "=varti"),
                                  ("The finishing caught up.", "analytical"), ("Right back to normal.", "analytical", "=normal"),
                                  ("Back on track.", "cheeky")),
    "sp_nelaim_ne": _ATS_NE + _fr(("Still snakebitten.", "cheeky"), ("The chances are there.", "analytical"),
                                  ("No payoff yet.", "analytical")),
    "kom_laim_ok": _ATS_OK + _fr(("The bounces evened out.", "cheeky"), ("The luck ran out.", "dramatic"),
                                 ("Reality checked in.", "cheeky")),
    "kom_laim_ne": _ATS_NE + _fr(("Still riding the bounces.", "cheeky"), ("The luck held.", "dramatic")),
    "kom_nelaim_ok": _ATS_OK + _fr(("The results caught up.", "analytical"), ("The bounces finally came.", "cheeky"),
                                   ("The turnaround is here.", "dramatic")),
    "kom_nelaim_ne": _ATS_NE + _fr(("Still waiting on the bounces.", "cheeky"), ("No turnaround yet.", "analytical")),
    "va_labs_ok": _ATS_OK + _fr(("Back to earth.", "cheeky"), ("The wall cracked.", "dramatic"),
                                ("The hot streak cooled.", "analytical")),
    "va_labs_ne": _ATS_NE + _fr(("Still stealing games.", "dramatic"), ("The wall is still standing.", "cheeky")),
    "va_slikts_ok": _ATS_OK + _fr(("Found his game.", "dramatic"), ("The saves came back.", "analytical"),
                                  ("The slump is over.", "dramatic")),
    "va_slikts_ne": _ATS_NE + _fr(("Still searching for saves.", "analytical"), ("No bounce back yet.", "analytical")),
    # ---- fantasy (īsi – rīcība, ne filozofija; sched4 = 4 spēles nākamnedēļ)
    "f_add": _fr(("Worth a pickup.", "analytical"), ("Get ahead of the rush.", "cheeky"),
                 ("Add before the schedule turns.", "dramatic", "=sched4"), ("Grab him before your league does.", "cheeky"),
                 ("The underlying numbers back it up.", "analytical"), ("This is a smart add.", "analytical"),
                 ("A low-risk add.", "analytical"), ("The role is growing.", "analytical"),
                 ("He's earned a roster spot.", "cheeky"), ("Don't wait on this one.", "dramatic")),
    "f_stream": _fr(("Good short-term play.", "analytical"), ("Ride the schedule.", "cheeky", "=sched"),
                    ("A matchup play.", "analytical"), ("Stream him this week.", "analytical"),
                    ("Use him, then move on.", "cheeky"), ("Four games make him useful.", "analytical", "=sched4"),
                    ("Plug him in and ride the games.", "cheeky", "sched"), ("A good one-week rental.", "analytical"),
                    ("Volume makes him worth it.", "analytical", "sched"), ("Use the soft matchups.", "analytical")),
    "f_bench": _fr(("Sit him for now.", "analytical"), ("Better options this week.", "analytical"),
                   ("Wait for a better spot.", "cheeky"), ("Keep him, but not in your lineup.", "analytical"),
                   ("This is a week to bench him.", "analytical")),
    "f_drop": _fr(("Time to move on?", "dramatic"), ("The roster spot matters.", "analytical"),
                  ("There may be better options.", "analytical"), ("The leash is getting short.", "cheeky"),
                  ("Your bench spot deserves better.", "cheeky"),
                  ("The production isn't there.", "analytical"), ("Free up the spot.", "cheeky"),
                  ("Someone on waivers can do more.", "analytical"), ("Time to cut bait.", "dramatic")),
    # ---- fantasy atskats
    "fa_hit": _fr(("Pickup paid off.", "analytical"), ("Good read.", "cheeky"), ("That worked.", "accountability"),
                  ("He delivered.", "dramatic"), ("Exactly what we hoped for.", "accountability")),
    "fa_miss": _fr(("This one missed.", "accountability"), ("Not the result we wanted.", "accountability"),
                   ("Back to the waiver wire.", "cheeky"), ("He didn't deliver.", "accountability"),
                   ("A quiet week for him.", "analytical")),
    "fa_good": _fr(("The process was right.", "analytical"), ("Good call. Good result.", "accountability"),
                   ("A winning week for the list.", "analytical"), ("The numbers came through.", "analytical")),
    "fa_bad": _fr(("We got this wrong.", "accountability"), ("The numbers didn't deliver.", "analytical"),
                  ("A tough week for the list.", "accountability"), ("We'll own this one.", "accountability")),
}

# beigu kadra jautājums skatītājam (komentāru lodziņā) – pēc video veida
JAUTAJUMI = {
    "speletaji": ["BUY LOW OR STAY AWAY?", "SELL HIGH OR RIDE IT?", "WILL THIS HOLD FOR A MONTH?", "WHO'S THE REAL DEAL?",
                  "WHO BREAKS OUT NEXT?", "LUCK OR SKILL?"],
    "komandas": ["CONTENDER OR MIRAGE?", "WILL THE BOUNCES LAST?", "WHICH TEAM TURNS IT AROUND?", "REAL OR LUCKY?",
                 "WHO MAKES THE PLAYOFFS?", "WHICH TEAM IS FOR REAL?"],
    "vartsargi": ["REAL OR REGRESSION?", "SLUMP OR WARNING SIGN?", "WHO'S THE BEST GOALIE RIGHT NOW?", "WILL THE WALL HOLD?",
                  "WHO STARTS IN THE PLAYOFFS?", "HOT HAND OR FLUKE?"],
    "atskats": ["DID WE GET THIS ONE RIGHT?", "WHICH CALL SURPRISED YOU?", "WHO SHOULD WE FLAG NEXT?",
                "WHICH CALL WOULD YOU MAKE?", "GOOD MODEL OR GOOD LUCK?"],
    "streameri": ["WHO ARE YOU STREAMING?", "WHO'S YOUR WEEKEND ADD?", "STREAM OR STAND PAT?", "WHO DID WE MISS?",
                  "WHICH ONE ARE YOU ADDING?"],
    "fantasy": ["WHO ARE YOU ADDING?", "WHO'S YOUR SLEEPER PICK?", "ADD OR PASS?", "WHO ARE YOU DROPPING?",
                "WHO DID WE MISS?"],
}


def jautajums(veids):
    import random
    v = JAUTAJUMI.get(veids)
    if not v:
        return None
    sv = [x for x in v if x not in Frazes.vesture] or v
    x = random.choice(sv)
    Frazes.jaunas.append(x)
    return x


# ================================================================ THE FINAL VERDICT (beigu aina ar 3 mini kartītēm)
def ripas_punkti(x, n=150):
    """Metieni uzbrukuma zonā (spoguļoti uz x ≥ 0): [(x, y, vārti)] – mini laukumam kartītē."""
    if x is None or not len(x):
        return []
    x = x.tail(n)
    xs = pd.to_numeric(x["x"], errors="coerce").to_numpy()
    ys = pd.to_numeric(x["y"], errors="coerce").to_numpy()
    sg = np.where(xs < 0, -1, 1)
    return [(float(a), float(b), int(g)) for a, b, g in zip(xs * sg, ys * sg, x["varti"]) if np.isfinite(a) and np.isfinite(b)]


def vk(virs, vards, flizes, sal, birka, kr, vizu="badge", badge="", bkr=None, punkti=None, varti_kr=None, liels=""):
    """Viena verdikta kartīte. vizu: rink (mini laukums ar metieniem) / badge (komandas aplis) / skaitlis / logo."""
    return {"virs": virs, "vards": vards, "flizes": flizes, "sal": sal, "birka": birka, "kr": kr, "vizu": vizu,
            "badge": badge, "bkr": bkr, "punkti": punkti or [], "varti_kr": varti_kr, "liels": liels}


# ================================================================ jauni video

def veids_speletaji(m, a):
    mm = logs(m, a.dienas)
    g = speletaju_tabula(mm, a.min_metieni).join(speletaju_vardi())
    g = g[g["vards"].notna()]
    laim = g.sort_values(["d", "G"], ascending=[False, False]).head(a.top)
    nelaim = g[g["xG"] >= 1.5].sort_values(["d", "xG"], ascending=[True, False]).head(a.top)
    if laim.empty or nelaim.empty:
        return None
    no, lidz = mm["datums"].min(), mm["datums"].max()

    def karte(pid, r, nr, lucky):
        v = str(r["vards"]).split(" ", 1)
        poz = {"C": "Center", "L": "Left wing", "R": "Right wing", "D": "Defense"}.get(str(r["pozicija"]), str(r["pozicija"]))
        num = "" if pd.isna(r["numurs"]) else f"#{int(r['numurs'])}  ·  "
        sh = r["G"] / r["sog"] * 100 if r["sog"] else 0
        return {"nr": nr, "akc": ZALS if lucky else SARKANS,
                "augsa": ("LUCKY  ·  " + ("SMALL SAMPLE" if r["sog"] < 20 else "REGRESSION RISK")) if lucky
                         else ("UNLUCKY  ·  " + ("STRONG PROCESS" if r["xG"] >= 3 else ("SMALL SAMPLE" if r["sog"] < 20 else "DUE FOR GOALS"))),
                "v1": v[0] if len(v) > 1 else "", "v2": v[-1], "badge": str(r["team"]), "bkr": kkrasa(r["team"]),
                "info": f"{num}{poz}  ·  {int(r['sp'])} GP",
                "bars": [("GOALS", r["G"], BALTS, "{:.0f}"), ("EXPECTED (xG)", r["xG"], ZILS, "{:.1f}")],
                "liels": minus(f"{r['G'] - r['xG']:+.1f}"),
                "apaksa": f"goals vs expected  ·  {sh:.0f}% shooting on {int(r['sog'])} SOG"}
    kartes = [karte(p, r, i, True) for i, (p, r) in enumerate(laim.iterrows(), 1)]
    kartes += [karte(p, r, i, False) for i, (p, r) in enumerate(nelaim.iterrows(), 1)]
    for c_, (_, r_) in zip(kartes, pd.concat([laim, nelaim]).iterrows()):
        c_["_poz"] = r_["pozicija"]
    xg_karte = xg_viz_drosi(xg_viz_speletaji, kartes, list(laim.index) + list(nelaim.index), mm,
                            mm["varti"].sum() / max(1, mm["uz_v"].sum()) * 100, len(laim), g)
    runa = [reta_frase(XG_IEVADS["speletaji"], veids="speletaji", n=3).format(no=dat(no), lidz=dat(lidz))]
    F = Frazes()
    fr = []
    for i, (_, r) in enumerate(laim.iterrows()):
        fr.append(F("sp_laim", ["maz"] if r["sog"] < 20 else []))
        runa.append(f"{r['vards']} has {int(r['G'])} goals on just {xgv(r['xG'])} expected. " + fr[-1])
    for i, (_, r) in enumerate(nelaim.iterrows()):
        g_ = int(r["G"])
        ctx = (["xg_aug"] if r["xG"] >= 3 else []) + (["maz"] if r["sog"] < 20 else [])
        fr.append(F("sp_nelaim", ctx))
        runa.append(f"{r['vards']}: {g_} goal{'' if g_ == 1 else 's'}, but {xgv(r['xG'])} expected. " + fr[-1])
    lg_sh = mm["varti"].sum() / max(1, mm["uz_v"].sum()) * 100

    def sp_vk(pid, r, lucky, frase):
        sh_ = r["G"] / r["sog"] * 100 if r["sog"] else 0
        return vk("THE LUCKIEST" if lucky else "THE UNLUCKIEST", f"{r['vards']}  ·  {r['team']}",
                  [("GOALS", f"{int(r['G'])}"), ("xG", f"{r['xG']:.1f}")],
                  f"{sh_:.0f}% shooting  (league {lg_sh:.1f}%)", frase, ZALS if lucky else SARKANS, vizu="rink",
                  badge=str(r["team"]), bkr=kkrasa(r["team"]), punkti=ripas_punkti(mm[mm["metejs"] == pid]))
    verdikts = [sp_vk(laim.index[0], laim.iloc[0], True, fr[0]),
                sp_vk(nelaim.index[0], nelaim.iloc[0], False, fr[len(laim)]),
                vk("THE MODEL", "OWN xG MODEL", [("SHOTS", f"{len(mm):,}".replace(",", " ")), ("LEAGUE SH%", f"{lg_sh:.1f}%")],
                   periods_txt(no, lidz), atskata_teksts(False), ZILS, vizu="logo")]
    runa.append(f"{beigu_frase('speletaji')} {atskata_teksts()} Follow for weekly NHL stats.")
    for c_, f_ in zip(kartes, fr):                                    # zīmogs krīt, kad balss sāk šo frāzi
        c_["_zim_frase"] = f_
    rinda = lambda r: {"vards": r["vards"], "team": r["team"], "G": sk(r["G"]), "xG": sk(r["xG"]), "sog": sk(r["sog"]), "sp": sk(r["sp"])}  # noqa: E731
    return {
        "xg_karte": xg_karte,
        "intro": {"tag": "NHL  ·  xG LUCK REPORT", "rindas": [("WHO'S", BALTS), ("RUNNING", BALTS), ("ON LUCK?", DZELTENS)],
                  "apaksa": ["Goals vs expected goals (xG)", periods_txt(no, lidz)],
                  "legenda": [("LUCKY  →  a cooldown is coming", ZALS, MELNS), ("UNLUCKY  →  due for goals", SARKANS, BALTS)]},
        "kartes": kartes,
        "outro": {"rindas": [("LUCK RUNS OUT.", BALTS), ("xG DOESN'T.", DZELTENS)],
                  "info": [f"Own xG model · {len(mm):,} unblocked shots".replace(",", " "), atskata_teksts(False)],
                  "komentars": jautajums("speletaji"), "komentars2": "Tell us in the comments", "verdikts": verdikts},
        "zimogs": zimogs_jauns(no, lidz, a.dienas), "runa": runa, "lidz": lidz, "periods": periods_txt(no, lidz),
        "thumb": {"tag": "NHL  ·  xG LUCK REPORT", "hook": ["RUNNING", "ON LUCK?"], "vards": str(laim.iloc[0]["vards"]).split(" ")[-1],
                  "badge": str(laim.iloc[0]["team"]), "skaitlis": minus(f"{laim.iloc[0]['G'] - laim.iloc[0]['xG']:+.1f}"), "kr": ZALS,
                  "apaksa": "goals above expected", "datums": lidz},
        "virsraksts": f"{laim.iloc[0]['vards']} is running HOT… but xG says it won't last 🏒",
        "saraksts": [f"{r['vards']} ({r['team']}): {int(r['G'])} G vs {r['xG']:.1f} xG" for _, r in pd.concat([laim, nelaim]).iterrows()],
        "apraksts": "Goals vs expected goals (xG) – who's lucky and who's due.",
        "momentuzn": {"laim": {str(int(p)): rinda(r) for p, r in laim.iterrows()},
                      "nelaim": {str(int(p)): rinda(r) for p, r in nelaim.iterrows()}},
    }


def veids_komandas(m, a):
    mm = logs(m, a.dienas)
    t = komandu_tabula(mm)
    t = t[t["GP"] >= 3]
    if len(t) < 2 * a.top:
        return None
    laim = t.sort_values("PDO", ascending=False).head(a.top)
    nelaim = t.sort_values("PDO").head(a.top)
    no, lidz = mm["datums"].min(), mm["datums"].max()
    bil = bilance(lidz=lidz)

    def karte(kom, r, nr, lucky):
        pils, nos, kr = KOMANDAS.get(kom, ("", kom, NEITRALS))
        w, l_, o, p = bil.get(kom, (0, 0, 0, 0))
        return {"nr": nr, "akc": ZALS if lucky else SARKANS,
                "augsa": ("HIGH PDO  ·  " + ("GOOD TEAM, LUCKY TOO" if r["xGD"] >= 0 else "REGRESSION RISK")) if lucky
                         else ("LOW PDO  ·  " + ("STRONG PROCESS" if r["xGD"] >= 0 else "BETTER THAN RECORD")),
                "v1": pils, "v2": nos, "badge": kom, "bkr": kr, "info": f"Season record {w}-{l_}-{o}  ·  {p} PTS",
                "bars": [("GOAL DIFFERENCE", r["GD"], BALTS, "{:+.0f}"), ("EXPECTED (xG DIFF)", r["xGD"], ZILS, "{:+.1f}")],
                "diverg": True, "liels": f"PDO {r['PDO']:.1f}",
                "apaksa": f"{r['sh']:.1f} SH% + {r['sv']:.1f} SV%  ·  avg ≈ 100"}
    kartes = [karte(k, r, i, True) for i, (k, r) in enumerate(laim.iterrows(), 1)]
    kartes += [karte(k, r, i, False) for i, (k, r) in enumerate(nelaim.iterrows(), 1)]
    xg_karte = xg_viz_drosi(xg_viz_komandas, kartes, list(laim.index) + list(nelaim.index), mm, t,
                 t["GF"].sum() / max(1, t["SF"].sum()) * 100, (1 - t["GA"].sum() / max(1, t["SA"].sum())) * 100, len(laim), bil)
    zime = lambda v: ("plus " if v >= 0 else "minus ") + f"{abs(v):.0f}"   # noqa: E731
    zime_xg = lambda v: ("plus " if v >= 0 else "minus ") + xgv(abs(v))     # noqa: E731  (x.5 paliek)
    runa = [reta_frase(XG_IEVADS["komandas"], veids="komandas", n=3)]
    F = Frazes()
    lg_sh = t["GF"].sum() / max(1, t["SF"].sum()) * 100
    lg_sv = (1 - t["GA"].sum() / max(1, t["SA"].sum())) * 100

    def kom_ctx(r, lucky):
        d_sh, d_sv = r["sh"] - lg_sh, r["sv"] - lg_sv                 # no kā nāk PDO novirze
        avots = ("sh" if d_sh >= d_sv else "sv") if lucky else ("sh" if d_sh <= d_sv else "sv")
        return [avots, "xgd+" if r["xGD"] >= 0 else "xgd-"] + (["maz"] if r["GP"] < 6 else [])
    fr = []
    for k, r in laim.iterrows():
        fr.append(F("kom_laim", kom_ctx(r, True)))
        runa.append(f"The {kom_nos(k)}: PDO {r['PDO']:.1f}. Goal difference {zime(r['GD'])}, but expected {'only ' if r['xGD'] >= 0 else ''}{zime_xg(r['xGD'])}. " + fr[-1])
    for k, r in nelaim.iterrows():
        fr.append(F("kom_nelaim", kom_ctx(r, False)))
        runa.append(f"The {kom_nos(k)}: PDO {r['PDO']:.1f}. Goal difference {zime(r['GD'])}, expected {zime_xg(r['xGD'])}. " + fr[-1])

    def kom_vk(k, r, lucky, frase):
        return vk("HIGHEST PDO" if lucky else "LOWEST PDO", f"{kom_nos(k).upper()}  ·  PDO {r['PDO']:.1f}",
                  [("GOAL DIFF", f"{r['GD']:+.0f}"), ("xG DIFF", f"{r['xGD']:+.1f}")],
                  f"{r['sh']:.1f} SH% + {r['sv']:.1f} SV%", frase, ZALS if lucky else SARKANS, vizu="rink",
                  badge=k, bkr=KOMANDAS.get(k, ("", k, NEITRALS))[2], punkti=ripas_punkti(mm[mm["komanda"] == k]))
    verdikts = [kom_vk(laim.index[0], laim.iloc[0], True, fr[0]), kom_vk(nelaim.index[0], nelaim.iloc[0], False, fr[len(laim)]),
                vk("THE LEAGUE", "PDO AVERAGE ≈ 100", [("SH%", f"{lg_sh:.1f}%"), ("SV%", f"{lg_sv:.1f}%")],
                   periods_txt(no, lidz), atskata_teksts(False), ZILS, vizu="logo")]
    runa.append(f"{beigu_frase('komandas')} {atskata_teksts()} Follow for weekly NHL stats.")
    for c_, f_ in zip(kartes, fr):                                    # zīmogs krīt, kad balss sāk šo frāzi
        c_["_zim_frase"] = f_
    rinda = lambda r: {k_: sk(r[k_]) for k_ in ("PDO", "sh", "sv", "GD", "xGD", "GP")}   # noqa: E731
    return {
        "xg_karte": xg_karte,
        "intro": {"tag": "NHL  ·  TEAM LUCK REPORT", "rindas": [("WHICH TEAMS", BALTS), ("ARE LIVING", BALTS), ("ON LUCK?", DZELTENS)],
                  "apaksa": ["PDO = shooting % + save %  ·  avg ≈ 100", periods_txt(no, lidz)],
                  "legenda": [("HIGH PDO  →  expect a drop", ZALS, MELNS), ("LOW PDO  →  better days ahead", SARKANS, BALTS)]},
        "kartes": kartes,
        "outro": {"rindas": [("PDO ALWAYS", BALTS), ("COMES BACK.", DZELTENS)],
                  "info": ["All situations, empty-net goals excluded", atskata_teksts(False)],
                  "komentars": jautajums("komandas"), "komentars2": "Tell us in the comments", "verdikts": verdikts},
        "zimogs": zimogs_jauns(no, lidz, a.dienas), "runa": runa, "lidz": lidz, "periods": periods_txt(no, lidz),
        "thumb": {"tag": "NHL  ·  TEAM LUCK REPORT", "hook": ["LIVING", "ON LUCK?"], "vards": kom_nos(laim.index[0]),
                  "badge": laim.index[0], "skaitlis": f"PDO {laim.iloc[0]['PDO']:.1f}", "kr": ZALS,
                  "apaksa": "league average ≈ 100", "datums": lidz},
        "virsraksts": f"The {kom_nos(laim.index[0])} are winning on LUCK – here's the proof 🏒",
        "saraksts": [f"{' '.join(KOMANDAS.get(k, ('', k))[:2]).strip()}: PDO {r['PDO']:.1f}, GD {r['GD']:+.0f} vs xGD {r['xGD']:+.1f}"
                     for k, r in pd.concat([laim, nelaim]).iterrows()],
        "apraksts": "PDO (shooting % + save %) and goal difference vs expected goal difference.",
        "momentuzn": {"laim": {k: rinda(r) for k, r in laim.iterrows()}, "nelaim": {k: rinda(r) for k, r in nelaim.iterrows()}},
    }


def veids_vartsargi(m, a):
    mm = logs(m, a.dienas)
    g = vartsargu_tabula(mm)
    g = g[(g["GP"] >= 3) & (g["met"] >= max(60, a.min_metieni * 4))].copy()
    if len(g) < 2 * a.top:
        return None
    vg = pd.read_csv(os.path.join(BASE, "sezonas", "vartsargi.csv"), encoding="utf-8-sig", low_memory=False)
    vg["playerId"] = pd.to_numeric(vg["playerId"], errors="coerce")
    vg = vg.sort_values("datums").drop_duplicates("playerId", keep="last").set_index("playerId")
    g = g.join(vg[["vards", "numurs"]])
    g = g[g["vards"].notna()]
    labie = g.sort_values("GSAx", ascending=False).head(a.top)
    sliktie = g.sort_values("GSAx").head(a.top)
    xga_vid = g["xGA"].sum() / max(1, g["GP"].sum())                  # līgas vidējais xGA spēlē (šiem vārtsargiem)
    va_ctx = lambda r: (["maz"] if r["GP"] < 5 else []) + (["xga_aug"] if r["xGA"] / r["GP"] >= xga_vid * 1.1 else [])  # noqa: E731
    no, lidz = mm["datums"].min(), mm["datums"].max()

    def karte(r, nr, labs):
        v = str(r["vards"]).split(" ", 1)
        num = "" if pd.isna(r["numurs"]) else f"#{int(r['numurs'])}  ·  "
        return {"nr": nr, "akc": ZALS if labs else SARKANS,
                "augsa": ("RED HOT  ·  " + ("SMALL SAMPLE" if r["GP"] < 5 else "SAVING ABOVE EXPECTED")) if labs
                         else ("ICE COLD  ·  " + ("DEFENSE NOT HELPING" if r["xGA"] / r["GP"] >= xga_vid * 1.1
                                                   else ("SMALL SAMPLE" if r["GP"] < 5 else "BELOW EXPECTED"))),
                "v1": v[0] if len(v) > 1 else "", "v2": v[-1], "badge": str(r["kom"]), "bkr": kkrasa(r["kom"]),
                "info": f"{num}Goalie  ·  {int(r['GP'])} GP",
                "bars": [("GOALS ALLOWED", r["GA"], BALTS, "{:.0f}"), ("EXPECTED (xGA)", r["xGA"], ZILS, "{:.1f}")],
                "liels": minus(f"{r['GSAx']:+.1f}"),
                "apaksa": f"saved above expected  ·  .{round(r['sv'] * 10):03d} SV%  ·  {int(r['SA'])} shots"}
    kartes = [karte(r, i, True) for i, (_, r) in enumerate(labie.iterrows(), 1)]
    kartes += [karte(r, i, False) for i, (_, r) in enumerate(sliktie.iterrows(), 1)]
    xg_karte = xg_viz_drosi(xg_viz_vartsargi, kartes, list(labie.index) + list(sliktie.index), mm,
                            (1 - g["GA"].sum() / max(1, g["SA"].sum())) * 100, len(labie), g)
    runa = [reta_frase(XG_IEVADS["vartsargi"], veids="vartsargi", n=3)]
    F = Frazes()
    fr = []
    for _, r in labie.iterrows():
        fr.append(F("va_labs", va_ctx(r)))
        runa.append(f"{r['vards']}: {varti_v(r['GSAx'])} saved above expected. {int(r['GA'])} allowed on {xgv(r['xGA'])} expected. " + fr[-1])
    for _, r in sliktie.iterrows():
        fr.append(F("va_slikts", va_ctx(r)))
        runa.append(f"{r['vards']}: {varti_v(abs(r['GSAx']))} worse than expected. {int(r['GA'])} allowed on {xgv(r['xGA'])} expected. " + fr[-1])
    lg_sv_ = (1 - g["GA"].sum() / max(1, g["SA"].sum())) * 100
    svf = lambda v: f".{round(v * 10):03d}"   # noqa: E731

    def va_vk(gid, r, labs, frase):
        return vk("SAVING THE MOST" if labs else "COSTING THE MOST", f"{r['vards']}  ·  {r['kom']}",
                  [("SV%", svf(r["sv"])), ("GSAx", minus(f"{r['GSAx']:+.1f}"))],
                  f"league {svf(lg_sv_)}  ·  {int(r['GP'])} GP  ·  {int(r['SA'])} shots", frase, ZALS if labs else SARKANS,
                  vizu="rink", badge=str(r["kom"]), bkr=kkrasa(r["kom"]), punkti=ripas_punkti(mm[mm["vartsargs"] == gid]),
                  varti_kr=SARKANS)
    verdikts = [va_vk(labie.index[0], labie.iloc[0], True, fr[0]), va_vk(sliktie.index[0], sliktie.iloc[0], False, fr[len(labie)]),
                vk("THE LEAGUE", "GOALIES THIS PERIOD", [("SV%", svf(lg_sv_)), ("SHOTS", f"{int(g['SA'].sum()):,}".replace(",", " "))],
                   periods_txt(no, lidz), atskata_teksts(False), ZILS, vizu="logo")]
    runa.append(f"{beigu_frase('vartsargi')} {atskata_teksts()} Follow for weekly NHL stats.")
    for c_, f_ in zip(kartes, fr):                                    # zīmogs krīt, kad balss sāk šo frāzi
        c_["_zim_frase"] = f_
    rinda = lambda r: {"vards": r["vards"], "kom": r["kom"], **{k_: sk(r[k_]) for k_ in ("GSAx", "GSAx_sp", "GA", "xGA", "SA", "sv", "GP")}}  # noqa: E731
    return {
        "xg_karte": xg_karte,
        "intro": {"tag": "NHL  ·  GOALIE REPORT", "rindas": [("WHO'S", BALTS), ("STEALING", BALTS), ("GAMES?", DZELTENS)],
                  "apaksa": ["Goals saved above expected (GSAx)", periods_txt(no, lidz)],
                  "legenda": [("STEALING  →  saves more than expected", ZALS, MELNS), ("COSTING  →  lets in more than expected", SARKANS, BALTS)]},
        "kartes": kartes,
        "outro": {"rindas": [("SAVE % LIES.", BALTS), ("GSAx DOESN'T.", DZELTENS)],
                  "info": ["GSAx = expected goals against − goals allowed", atskata_teksts(False)],
                  "komentars": jautajums("vartsargi"), "komentars2": "Tell us in the comments", "verdikts": verdikts},
        "zimogs": zimogs_jauns(no, lidz, a.dienas), "runa": runa, "lidz": lidz, "periods": periods_txt(no, lidz),
        "thumb": {"tag": "NHL  ·  GOALIE REPORT", "hook": ["STEALING", "GAMES"], "vards": str(labie.iloc[0]["vards"]).split(" ")[-1],
                  "badge": str(labie.iloc[0]["kom"]), "skaitlis": minus(f"{labie.iloc[0]['GSAx']:+.1f}"), "kr": ZALS,
                  "apaksa": "goals saved above expected", "datums": lidz},
        "virsraksts": f"{labie.iloc[0]['vards']} is STEALING games – the numbers 🥅",
        "saraksts": [f"{r['vards']} ({r['kom']}): GSAx {r['GSAx']:+.1f}, {int(r['GA'])} GA vs {r['xGA']:.1f} xGA"
                     for _, r in pd.concat([labie, sliktie]).iterrows()],
        "apraksts": "Goals saved above expected (GSAx) – which goalies steal games and which cost them.",
        "momentuzn": {"laim": {str(int(p)): rinda(r) for p, r in labie.iterrows()},
                      "nelaim": {str(int(p)): rinda(r) for p, r in sliktie.iterrows()}},
    }


VEIDI = {"speletaji": veids_speletaji, "komandas": veids_komandas, "vartsargi": veids_vartsargi}


# ================================================================ xG video jaunajā izskatā – kartīšu dati
# Katrai kartītei c["viz"] = {"spec": [5 rindas flīžu], "poz", "grupa", "zimogs", "tablo_lab", "tablo_txt", "kart", "aki"}.
# ShortsB.py tās zīmē vienādā stilā (_nv_flizes_spec). Viss aizsargāts – kļūda nesalauž parasto video.

ATSKATS_XG_BALSS = {
    "perfekti": ["Every call held up.", "A perfect read.", "Clean sweep.", "Not a single miss.", "The model nailed it."],
    "labi": ["Most calls held up.", "A strong read.", "The model was mostly right.", "We'll take that.", "Mostly right."],
    "vairak": ["More hits than misses.", "More right than wrong.", "On the right side.", "Positive, not perfect.",
               "A winning read, barely."],
    "puse": ["Half right.", "A split decision.", "Right down the middle.", "Half hits, half misses.", "An even split."],
    "slikti": ["Not our best call.", "The model missed this time.", "We missed more than we hit.", "Not good enough.",
               "No hiding this one."],
}
ATSKATS_XG_JOSLA = {
    "perfekti": ["...EVERY CALL HELD UP", "...A PERFECT READ", "...CLEAN SWEEP"],
    "labi": ["...MOST CALLS HELD UP", "...A STRONG READ", "...WE'LL TAKE THAT"],
    "vairak": ["...MORE HITS THAN MISSES", "...MORE RIGHT THAN WRONG", "...POSITIVE, NOT PERFECT"],
    "puse": ["...HALF RIGHT", "...A SPLIT DECISION", "...RIGHT DOWN THE MIDDLE"],
    "slikti": ["...NOT OUR BEST CALL", "...THE MODEL MISSED", "...NO HIDING THIS ONE"],
}


# xG kartīšu papildu balss (jaunais izskats): 1 fakts no flīzēm + fantasy teikums; ≥ 4 varianti, reta_frase (neatkārtojas)
XG_FAKTI = {
    "sp_sh": ["He's shooting {sh} percent. League average: {lg}.", "{sh} percent of his shots go in. Most players: about {lg}.",
              "That's {sh} percent shooting, against a league average of {lg}.", "His shooting percentage is {sh}. The league average is {lg}."],
    "sp_seri": ["A goal in {k} of his last {n} games.", "He's scored in {k} of his last {n} games.",
                "{k} of his last {n} games with a goal.", "Goals in {k} of {n} games lately."],
    "sp_sausais": ["No goals in {k} straight games.", "{k} straight games without a goal.",
                   "Scoreless in his last {k} games.", "That's {k} games in a row without a goal."],
    "sp_metieni": ["He's putting {s} shots on goal a game.", "{s} shots on goal per game. The volume is there.",
                   "Still shooting: {s} shots on goal a game.", "{s} shots a game. The chances keep coming."],
    "va_sv": ["He's stopping {sv} percent of shots. League average: {lg}.", "{sv} percent saves, against a league average of {lg}.",
              "Save percentage: {sv}. League: {lg}.", "{sv} percent saved. Most goalies: about {lg}."],
    "va_seri_labs": ["Better than expected in {k} of his last {n} games.", "{k} of his last {n} games above expected.",
                     "He's beaten the model in {k} of {n} games.", "Above expected in {k} of his last {n} starts."],
    "va_seri_slikts": ["Worse than expected in {k} of his last {n} games.", "{k} of his last {n} games below expected.",
                       "Below the model in {k} of {n} games.", "Under expected in {k} of his last {n} starts."],
    "va_slodze": ["He's facing {sa} shots a game.", "{sa} shots a night. That's a heavy workload.",
                  "The defense isn't helping: {sa} shots a game.", "Facing {sa} shots every game."],
    "kom_sh": ["They're shooting {sh} percent. League average: {lg}.", "Their shooters convert {sh} percent. Normal is about {lg}.",
               "A {sh} percent shooting rate, against a league average of {lg}.", "Team shooting: {sh} percent. League: {lg}."],
    "kom_sv": ["Their goalies are stopping {sv} percent. League average: {lg}.", "Their goalies save {sv} percent. League: {lg}.",
               "Team save percentage: {sv}. Normal is about {lg}.", "Their goaltending is at {sv} percent. League: {lg}."],
    "kom_uzv": ["They've won {k} of their last {n}.", "{k} wins in their last {n} games.",
                "Winners in {k} of their last {n}.", "{k} of their last {n} went their way."],
    "kom_zaud": ["They've lost {k} of their last {n}.", "{k} losses in their last {n} games.",
                 "Only {w} wins in their last {n}.", "{k} of their last {n} got away from them."],
}
XG_FANTASY = {
    "sp_laim": ["Rostered in {r} percent of ESPN leagues. A sell-high candidate.", "{r} percent rostered on ESPN. Sell high while you can.",
                "{r} percent of fantasy teams have him. This is the time to sell high.", "A sell-high candidate, rostered in {r} percent of leagues."],
    "sp_laim_zv": ["Enjoy it, but expect a cooldown.", "Don't expect this pace to last.", "Keep him, but expect fewer goals.",
                   "Ride it, but the cooldown is coming."],
    "sp_nelaim": ["Rostered in {r} percent of ESPN leagues. A buy-low candidate.", "{r} percent rostered on ESPN. Buy low.",
                  "A buy-low target, rostered in {r} percent of leagues.", "{r} percent rostered. The goals should come."],
    "sp_nelaim_zv": ["Don't panic. The goals should come.", "Hold him. The goals are coming.", "Don't sell low. The chances are there.",
                     "Be patient. The goals will follow."],
    "va_labs": ["{r} percent rostered on ESPN. Ride the hot hand.", "Rostered in {r} percent of leagues. Ride him while it lasts.",
                "Fantasy managers: ride the hot hand.", "Start him while he's hot."],
    "va_slikts": ["{r} percent rostered on ESPN. Bench him until he turns it around.", "Rostered in {r} percent of leagues. Sit him for now.",
                  "Fantasy managers: bench him for now.", "Sit him until the numbers turn."],
    "va_slikts_zv": ["Don't drop him. He'll turn it around.", "Hold him. Better days are coming.", "Patience. He's better than this.",
                     "Keep him. This should turn."],
}


def _xg_frase(saraksts, veids, **v):
    return reta_frase(saraksts, veids=veids, n=3).format(**{**{"sh": "", "lg": "", "k": "", "n": "", "s": "", "sv": "", "sa": "",
                                                                "r": "", "w": ""}, **v})


def _rost_now(e_now, pid):
    try:
        pid = int(float(pid))
        if e_now is not None and pid in e_now.index and pd.notna(e_now.loc[pid]["rostered"]):
            return float(e_now.loc[pid]["rostered"])
    except Exception:                                                 # noqa: BLE001
        pass
    return None


def rez_gadijums(ok, kopa):
    d_ = ok / kopa
    return "perfekti" if d_ >= 1 else "labi" if d_ >= 0.75 else "vairak" if d_ > 0.5 else "puse" if d_ == 0.5 else "slikti"


def _dd(d):
    d = pd.Timestamp(d)
    return f"{d:%b} {d.day}".upper()


def _espn_tendence():
    pe = os.path.join(BASE, "sezonas", "fantasy_espn.csv")
    pv = os.path.join(BASE, "sezonas", "fantasy_espn_vesture.csv")
    if not os.path.exists(pe):
        return None, None
    e_ = pd.read_csv(pe)
    e_ = e_[pd.to_numeric(e_["playerId"], errors="coerce").notna()].copy()
    e_["playerId"] = e_["playerId"].astype(int)
    return e_.drop_duplicates("playerId").set_index("playerId"), (pd.read_csv(pv) if os.path.exists(pv) else None)


def _rost_rinda(e_now, vest, pid, lucky, kas):
    """5. rinda: ESPN rostered tendence (fantasy saikne: lucky → sell high, unlucky → buy low) vai paskaidrojums."""
    try:
        pid = int(float(pid))
        if e_now is not None and pid in e_now.index:
            x = e_now.loc[pid]
            rv = []
            if vest is not None and pd.notna(x.get("espn_id")):
                h = vest[vest["espn_id"] == x["espn_id"]].sort_values("datums").tail(5)
                rv = [(dat(d_) if i_ == 0 else str(pd.Timestamp(d_).day), float(v_)) for i_, (d_, v_) in enumerate(zip(h["datums"], h["rostered"]))]
            if pd.notna(x["rostered"]):
                zv = float(x["rostered"]) >= 90                            # zvaigzne – "sell high" neder
                if kas == "sp":
                    tip = ("EXPECT A COOLDOWN" if zv else "SELL-HIGH CANDIDATE") if lucky else ("GOALS ARE COMING" if zv else "BUY-LOW CANDIDATE")
                else:
                    tip = ("RIDE THE HOT HAND" if lucky else ("HOLD – HE'LL TURN IT" if zv else "BENCH UNTIL HE TURNS IT"))
                tip = reta_frase(ROST_TIP.get(tip, [tip]), veids="speletaji" if kas == "sp" else "vartsargi", n=1)
                return {"tips": "rost", "rost": float(x["rostered"]), "rost_vest": rv if len(rv) >= 2 else [], "tip": tip}
    except Exception:                                                 # noqa: BLE001
        pass
    return None


def _teksts_rinda(c, apaksa):
    det = str(c.get("augsa", "")).split("·")[-1].strip()
    return {"tips": "teksts", "lab": "WHAT IT MEANS", "val": det, "sub": apaksa}


def xg_viz_speletaji(kartes, ids, mm, lg_sh, n_laim, g=None):
    e_now, vest = _espn_tendence()
    for i, (c, pid) in enumerate(zip(kartes, ids)):
        lucky = i < n_laim
        sub = mm[mm["metejs"] == pid]
        pg = sub.groupby("game_id").agg(datums=("datums", "first"), G=("varti", "sum"), xG=("xg", "sum"),
                                        sog=("uz_v", "sum")).sort_values("datums")
        G, xG, sog, gp, met = int(sub["varti"].sum()), float(sub["xg"].sum()), int(sub["uz_v"].sum()), int(sub["game_id"].nunique()), len(sub)
        sh, d_ = (G / sog * 100 if sog else 0.0), G - xG
        last = pg.tail(7)
        r5 = _rost_rinda(e_now, vest, pid, lucky, "sp") or _teksts_rinda(c, f"{sh:.0f}% shooting vs {lg_sh:.1f}% league average")
        c["viz"] = {
            "spec": [
                ("pair", {"tips": "skaitlis", "lab": "GOALS", "val": str(G), "sub": f"{gp} GP", "bars": [int(x) for x in last["G"]], "bars_lab": "BY GAME"},
                         {"tips": "skaitlis", "lab": "SHOTS ON GOAL", "val": str(sog), "sub": f"{sog / max(gp, 1):.1f} per game",
                          "bars": [int(x) for x in last["sog"]], "bars_lab": "BY GAME"}),
                ("pair", {"tips": "ripa", "lab": "SHOT MAP", "punkti": ripas_punkti(sub, 80), "varti_kr": DZELTENS,
                          "txt": [f"{met} shots", f"{G} goal{'' if G == 1 else 's'}"]},
                         {"tips": "skaitlis", "lab": "SHOOTING %", "val": f"{sh:.0f}%", "sub": f"league {lg_sh:.1f}%",
                          "gauge": {"frac": min(1.0, sh / 30), "mark": min(1.0, lg_sh / 30), "txt": "scale 0–30%"}}),
                ("full", {"tips": "joslas", "lab": "GOALS VS EXPECTED (xG)",
                          "rind": [("GOALS", G, f"{G}", "prim"), ("EXPECTED", xG, sk1(xG), "pel")], "chip": (minus(sk1(d_, True)), c["akc"])}),
                ("full", {"tips": "speles", "lab": f"GAME BY GAME  ·  LAST {len(last)} GP",
                          "speles": [{"aug": _dd(x.datums), "vid": f"{int(x.G)}G", "apa": f"{x.xG:.1f} xG", "kr": ZALS if x.G > 0 else None}
                                     for x in last.itertuples(index=False)]}),
                ("full", r5)],
            "poz": POZ_GARA.get(str(c.get("_poz", "")), ""), "grupa": "laim" if lucky else "nelaim",
            "zimogs": "LUCKY" if lucky else "UNLUCKY", "tablo_lab": "LUCKY" if lucky else "UNLUCKY",
            "tablo_txt": str(c.get("augsa", "")).split("·")[-1].strip(),
            "kart": {"liels": minus(sk1(d_, True)), "maz": f"{G} G · {sk1(xG)} xG"},
            "aki": {"liels": f"{G} GOAL{'' if G == 1 else 'S'}", "apli": [f"+{int(x)}" if x else "0" for x in pg.tail(6)["G"]],
                    "izcelt": [int(np.argmax(pg.tail(6)["G"].to_numpy()))] if len(pg) else [],
                    "zem": f"ON {sk1(xG)} EXPECTED (xG)", "josla": "...AND IT WON'T LAST" if lucky else "...AND HE'S DUE"},
            "xy": (xG, G)}
        # papildu balss: fakts + fantasy
        pl = pg.tail(min(10, len(pg)))
        n_, k_ = len(pl), int((pl["G"] > 0).sum())
        sausais = 0
        for x in pg["G"].to_numpy()[::-1]:
            if x > 0:
                break
            sausais += 1
        if lucky:
            fakts = (_xg_frase(XG_FAKTI["sp_seri"], "speletaji", k=k_, n=n_) if (n_ >= 5 and k_ / n_ >= 0.5 and sh < 1.6 * lg_sh)
                     else _xg_frase(XG_FAKTI["sp_sh"], "speletaji", sh=f"{sh:.0f}", lg=f"{lg_sh:.0f}"))
        elif sausais >= 3:
            fakts = _xg_frase(XG_FAKTI["sp_sausais"], "speletaji", k=sausais)
        elif sog / max(gp, 1) >= 2.8:
            fakts = _xg_frase(XG_FAKTI["sp_metieni"], "speletaji", s=sk1(sog / max(gp, 1)))
        else:
            fakts = _xg_frase(XG_FAKTI["sp_sh"], "speletaji", sh=f"{sh:.0f}", lg=f"{lg_sh:.0f}")
        r_ = _rost_now(e_now, pid)
        fant = ""
        if r_ is not None:
            atsl = ("sp_laim" if lucky else "sp_nelaim") + ("_zv" if r_ >= 90 else "")
            fant = _xg_frase(XG_FANTASY[atsl], "speletaji", r=(f"{r_:.0f}" if r_ >= 1 else "under 1"))
        c["viz"].update(runa_fakts=fakts, runa_fant=fant, runa_pap=(fakts + " " + fant).strip())
    if g is None:
        return None
    return {"punkti": [(float(a_), float(b_)) for a_, b_ in zip(g["xG"], g["G"])], "veids": "diag",
            "x_lab": "EXPECTED GOALS (xG)", "y_lab": "GOALS", "linija": "GOALS = xG",
            "augsa": ("LUCKY", ZALS), "apaksa": ("UNLUCKY", SARKANS)}


def xg_viz_vartsargi(kartes, ids, mm, lg_sv, n_labie, g=None):
    e_now, vest = _espn_tendence()
    for i, (c, gid) in enumerate(zip(kartes, ids)):
        labs = i < n_labie
        sub = mm[mm["vartsargs"] == gid]
        pg = sub.groupby("game_id").agg(datums=("datums", "first"), GA=("varti", "sum"), xGA=("xg", "sum"),
                                        SA=("uz_v", "sum")).sort_values("datums")
        pg["gs"] = pg["xGA"] - pg["GA"]
        GA, xGA, SA, gp = int(sub["varti"].sum()), float(sub["xg"].sum()), int(sub["uz_v"].sum()), int(sub["game_id"].nunique())
        gs, sv = xGA - GA, (1 - GA / SA) * 100 if SA else 0.0
        svf = lambda v: f".{round(v * 10):03d}"                         # noqa: E731
        last = pg.tail(7)
        r5 = _rost_rinda(e_now, vest, gid, labs, "va") or _teksts_rinda(c, f"{svf(sv)} save % vs {svf(lg_sv)} league")
        c["viz"] = {
            "spec": [
                ("pair", {"tips": "skaitlis", "lab": "GOALS ALLOWED", "val": str(GA), "sub": f"{gp} GP", "bars": [int(x) for x in last["GA"]], "bars_lab": "BY GAME"},
                         {"tips": "skaitlis", "lab": "SHOTS FACED", "val": str(SA), "sub": f"{SA / max(gp, 1):.0f} per game",
                          "bars": [int(x) for x in last["SA"]], "bars_lab": "BY GAME"}),
                ("pair", {"tips": "ripa", "lab": "GOALS AGAINST", "punkti": ripas_punkti(sub, 80), "varti_kr": SARKANS,
                          "txt": [f"{len(sub)} shots", f"{GA} goal{'' if GA == 1 else 's'}"]},
                         {"tips": "skaitlis", "lab": "SAVE %", "val": svf(sv), "sub": f"league {svf(lg_sv)}",
                          "gauge": {"frac": min(1.0, max(0.0, (sv - 87) / 7)), "mark": min(1.0, max(0.0, (lg_sv - 87) / 7)), "txt": "scale .870–.940"}}),
                ("full", {"tips": "joslas", "lab": "GOALS ALLOWED VS EXPECTED",
                          "rind": [("ALLOWED", GA, f"{GA}", "prim"), ("EXPECTED", xGA, f"{xGA:.1f}", "pel")],
                          "chip": (minus(f"{gs:+.1f}"), c["akc"])}),
                ("full", {"tips": "speles", "lab": f"GAME BY GAME  ·  SAVED ABOVE EXPECTED",
                          "speles": [{"aug": _dd(x.datums), "vid": minus(f"{x.gs:+.1f}"), "apa": f"{int(x.GA)} GA",
                                      "kr": ZALS if x.gs >= 0 else SARKANS} for x in last.itertuples(index=False)]}),
                ("full", r5)],
            "poz": "G", "grupa": "laim" if labs else "nelaim",
            "zimogs": "STEALING" if labs else "COSTING", "tablo_lab": "RED HOT" if labs else "ICE COLD",
            "tablo_txt": str(c.get("augsa", "")).split("·")[-1].strip(),
            "kart": {"liels": minus(f"{gs:+.1f}"), "maz": f"{svf(sv)} SV%"},
            "aki": {"liels": minus(f"{gs:+.1f}"), "apli": [minus(f"{x:+.1f}") for x in pg.tail(5)["gs"]],
                    "apli_kr": [ZALS if x >= 0 else SARKANS for x in pg.tail(5)["gs"]], "izcelt": [],
                    "zem": "GOALS SAVED ABOVE EXPECTED", "josla": "...HE'S STEALING GAMES" if labs else "...HE'S COSTING GAMES"},
            "xy": (xGA, GA)}
        pl = pg.tail(min(10, len(pg)))
        n_, k_ = len(pl), int((pl["gs"] >= 0).sum())
        if labs:
            fakts = (_xg_frase(XG_FAKTI["va_seri_labs"], "vartsargi", k=k_, n=n_) if n_ >= 4 and k_ / n_ >= 0.6
                     else _xg_frase(XG_FAKTI["va_sv"], "vartsargi", sv=f"{sv:.1f}", lg=f"{lg_sv:.1f}"))
        elif n_ >= 4 and (n_ - k_) / n_ >= 0.6:
            fakts = _xg_frase(XG_FAKTI["va_seri_slikts"], "vartsargi", k=n_ - k_, n=n_)
        elif SA / max(gp, 1) >= 30:
            fakts = _xg_frase(XG_FAKTI["va_slodze"], "vartsargi", sa=f"{SA / max(gp, 1):.0f}")
        else:
            fakts = _xg_frase(XG_FAKTI["va_sv"], "vartsargi", sv=f"{sv:.1f}", lg=f"{lg_sv:.1f}")
        r_ = _rost_now(e_now, gid)
        fant = ""
        if r_ is not None:
            atsl = "va_labs" if labs else ("va_slikts_zv" if r_ >= 90 else "va_slikts")
            fant = _xg_frase(XG_FANTASY[atsl], "vartsargi", r=(f"{r_:.0f}" if r_ >= 1 else "under 1"))
        c["viz"].update(runa_fakts=fakts, runa_fant=fant, runa_pap=(fakts + " " + fant).strip())
    if g is None:
        return None
    return {"punkti": [(float(a_), float(b_)) for a_, b_ in zip(g["xGA"], g["GA"])], "veids": "diag",
            "x_lab": "EXPECTED GOALS AGAINST", "y_lab": "GOALS ALLOWED", "linija": "ALLOWED = EXPECTED",
            "augsa": ("COSTING", SARKANS), "apaksa": ("STEALING", ZALS)}


def _kom_rezultati(kom, no, lidz):
    s = pd.read_csv(os.path.join(BASE, "sezonas", "speles.csv"), encoding="utf-8-sig", low_memory=False)
    s = s[s["home_total"].notna() & (s["datums"] >= no) & (s["datums"] <= lidz) & ((s["home_team"] == kom) | (s["away_team"] == kom))]
    return [("W" if x.uzvaretajs == kom else ("OT" if str(x.spele_beidzas) != "REG" else "L")) for x in s.sort_values("datums").itertuples(index=False)]


def xg_viz_komandas(kartes, ids, mm, t, lg_sh, lg_sv, n_laim, bil):
    no, lidz = mm["datums"].min(), mm["datums"].max()
    for i, (c, kom) in enumerate(zip(kartes, ids)):
        lucky = i < n_laim
        r = t.loc[kom]
        f_ = mm[mm["komanda"] == kom].groupby("game_id").agg(datums=("datums", "first"), GF=("varti", "sum"), xGF=("xg", "sum"))
        a_ = mm[mm["pretinieks"] == kom].groupby("game_id").agg(GA=("varti", "sum"), xGA=("xg", "sum"))
        pg = f_.join(a_, how="outer").fillna(0).sort_values("datums")
        pg = pg[pg["datums"] != 0]
        last = pg.tail(7)
        w, l_, o, pts = bil.get(kom, (0, 0, 0, 0))
        rez = _kom_rezultati(kom, no, lidz)[-6:]
        svf = lambda v: f".{round(v * 10):03d}"                         # noqa: E731
        c["viz"] = {
            "spec": [
                ("pair", {"tips": "skaitlis", "lab": "PDO", "val": f"{r['PDO']:.1f}", "sub": "league average 100",
                          "gauge": {"frac": min(1.0, max(0.0, (r["PDO"] - 94) / 12)), "mark": 0.5, "txt": "scale 94–106"}},
                         {"tips": "skaitlis", "lab": "RECORD", "val": f"{w}-{l_}-{o}", "sub": f"{pts} PTS  ·  season"}),
                ("pair", {"tips": "skaitlis", "lab": "SHOOTING %", "val": f"{r['sh']:.1f}%", "sub": f"league {lg_sh:.1f}%"},
                         {"tips": "skaitlis", "lab": "SAVE %", "val": svf(r["sv"]), "sub": f"league {svf(lg_sv)}"}),
                ("full", {"tips": "joslas", "lab": "GOAL DIFF VS EXPECTED", "diverg": True,
                          "rind": [("GOAL DIFF", r["GD"], minus(f"{r['GD']:+.0f}"), "prim"), ("EXPECTED", r["xGD"], minus(f"{r['xGD']:+.1f}"), "pel")],
                          "chip": (minus(f"{r['GD'] - r['xGD']:+.1f}"), c["akc"])}),
                ("full", {"tips": "speles", "lab": f"GAME BY GAME  ·  GOAL DIFF",
                          "speles": [{"aug": _dd(x.datums), "vid": minus(f"{int(x.GF - x.GA):+d}"), "apa": minus(f"{x.xGF - x.xGA:+.1f} xGD"),
                                      "kr": ZALS if x.GF > x.GA else (SARKANS if x.GF < x.GA else None)} for x in last.itertuples(index=False)]}),
                ("full", _teksts_rinda(c, f"{r['sh']:.1f}% shooting + {r['sv']:.1f}% saves = PDO {r['PDO']:.1f}"))],
            "poz": f"{w}-{l_}-{o}", "grupa": "laim" if lucky else "nelaim",
            "zimogs": "LUCKY" if lucky else "UNLUCKY", "tablo_lab": "HIGH PDO" if lucky else "LOW PDO",
            "tablo_txt": str(c.get("augsa", "")).split("·")[-1].strip(),
            "kart": {"liels": f"{r['PDO']:.1f}", "maz": "PDO"},
            "aki": {"liels": f"{w}–{l_}–{o}", "apli": rez, "apli_kr": [ZALS if x == "W" else (SARKANS if x == "L" else NEITRALS) for x in rez],
                    "izcelt": [], "zem": f"PDO {r['PDO']:.1f}  ·  AVERAGE 100",
                    "josla": "...AND IT'S LUCK" if lucky else "...AND IT'S BAD LUCK"},
            "xy": (float(r["sv"]), float(r["sh"]))}
        d_sh, d_sv = r["sh"] - lg_sh, r["sv"] - lg_sv
        sh_avots = (d_sh >= d_sv) if lucky else (d_sh <= d_sv)
        fakts = (_xg_frase(XG_FAKTI["kom_sh"], "komandas", sh=f"{r['sh']:.1f}", lg=f"{lg_sh:.1f}") if sh_avots
                 else _xg_frase(XG_FAKTI["kom_sv"], "komandas", sv=f"{r['sv']:.1f}", lg=f"{lg_sv:.1f}"))
        rz = _kom_rezultati(kom, no, lidz)[-10:]
        n_, uzv = len(rz), sum(1 for x in rz if x == "W")
        otrs = ""
        if n_ >= 4 and lucky and uzv / n_ >= 0.6:
            otrs = _xg_frase(XG_FAKTI["kom_uzv"], "komandas", k=uzv, n=n_)
        elif n_ >= 4 and not lucky and (n_ - uzv) / n_ >= 0.5:
            otrs = _xg_frase(XG_FAKTI["kom_zaud"], "komandas", k=n_ - uzv, n=n_, w=uzv)
        c["viz"].update(runa_fakts=fakts, runa_fant=otrs, runa_pap=(fakts + " " + otrs).strip())
    return {"punkti": [(float(a_), float(b_)) for a_, b_ in zip(t["sv"], t["sh"]) if np.isfinite(a_) and np.isfinite(b_)],
            "veids": "pdo", "x_lab": "SAVE %", "y_lab": "SHOOTING %", "linija": "PDO = 100",
            "augsa": ("LUCKY", ZALS), "apaksa": ("UNLUCKY", SARKANS)}


def xg_atskats_viz(kartes, veids, j, pec, t, bil, lidz0, no2, lidz2):
    """xG atskata kartītes jaunajā izskatā: kas notika pēc mūsu video. Katrs skaitlis – vienreiz; pēdējā rinda – "uz spēli"
    BEFORE → SINCE ar pusceļa līniju (HIT, ja SINCE ir aiz tās – tuvāk normai par pusi)."""
    rindas = [(g_, k_, r_) for g_ in ("laim", "nelaim") for k_, r_ in j["momentuzn"][g_].items()]
    svf = lambda v: f".{round(v * 10):03d}"                             # noqa: E731
    pp = lambda v, n=2: minus(bez_neg_nulles(f"{v:+.{n}f}"))           # noqa: E731
    for c, (grupa, key, r) in zip(kartes, rindas):
        if veids == "speletaji":
            sub = pec[pec["metejs"] == float(key)]
            pg = sub.groupby("game_id").agg(datums=("datums", "first"), G=("varti", "sum"), xG=("xg", "sum"),
                                            sog=("uz_v", "sum")).sort_values("datums")
            G2, xG2, sog2, sp2 = int(sub["varti"].sum()), float(sub["xg"].sum()), int(sub["uz_v"].sum()), int(sub["game_id"].nunique())
            sp1 = max(1, int(r.get("sp") or 1))
            d1pg, d2 = (float(r["G"]) - float(r["xG"])) / sp1, G2 - xG2
            d2pg = d2 / max(1, sp2)
            sh2 = G2 / sog2 * 100 if sog2 else 0.0
            sh1 = float(r["G"]) / float(r["sog"]) * 100 if float(r.get("sog") or 0) else 0.0
            lg = pec["varti"].sum() / max(1, pec["uz_v"].sum()) * 100
            last = pg.tail(7)
            spec = [
                ("pair", {"tips": "skaitlis", "lab": "GOALS SINCE", "val": str(G2), "sub": f"{sp2} GP", "bars": [int(x) for x in last["G"]], "bars_lab": "BY GAME"},
                         {"tips": "skaitlis", "lab": "SHOTS ON GOAL SINCE", "val": str(sog2), "sub": f"{sog2 / max(1, sp2):.1f} per game",
                          "bars": [int(x) for x in last["sog"]], "bars_lab": "BY GAME"}),
                ("pair", {"tips": "ripa", "lab": "SHOT MAP SINCE", "punkti": ripas_punkti(sub, 80), "varti_kr": DZELTENS,
                          "txt": [f"{len(sub)} shots", f"{G2} goal{'' if G2 == 1 else 's'}"]},
                         {"tips": "skaitlis", "lab": "SHOOTING % SINCE", "val": f"{sh2:.0f}%", "sub": f"before {sh1:.0f}% · league {lg:.0f}%"}),
                ("full", {"tips": "joslas", "lab": "SINCE OUR CALL  ·  GOALS VS EXPECTED",
                          "rind": [("GOALS", G2, f"{G2}", "prim"), ("EXPECTED", xG2, f"{xG2:.1f}", "pel")], "chip": (pp(d2, 1), c["akc"])}),
                ("full", {"tips": "speles", "lab": f"GAME BY GAME SINCE  ·  {dat(no2).upper()} – {dat(lidz2).upper()}",
                          "speles": [{"aug": _dd(x.datums), "vid": f"{int(x.G)}G", "apa": f"{x.xG:.1f} xG", "kr": ZALS if x.G > 0 else None}
                                     for x in last.itertuples(index=False)]}),
                ("full", {"tips": "joslas", "lab": "GOALS − xG PER GAME  ·  LINE = HALFWAY TO NORMAL", "diverg": True, "robeza": 0.5 * d1pg,
                          "rind": [("BEFORE", d1pg, pp(d1pg), "pel"), ("SINCE", d2pg, pp(d2pg), c["akc"])]})]
            kart = {"liels": f"{G2} G", "maz": f"{xG2:.1f} xG SINCE"}
            poz = f"{sp2} GP"
        elif veids == "vartsargi":
            sub = pec[pec["vartsargs"] == float(key)]
            pg = sub.groupby("game_id").agg(datums=("datums", "first"), GA=("varti", "sum"), xGA=("xg", "sum"),
                                            SA=("uz_v", "sum")).sort_values("datums")
            pg["gs"] = pg["xGA"] - pg["GA"]
            GA2, xGA2, SA2, gp2 = int(sub["varti"].sum()), float(sub["xg"].sum()), int(sub["uz_v"].sum()), int(sub["game_id"].nunique())
            sv2 = (1 - GA2 / SA2) * 100 if SA2 else 0.0
            x_ = pec[pec["vartsargs"].notna()]
            lg = (1 - x_["varti"].sum() / max(1, x_["uz_v"].sum())) * 100
            r1, r2 = float(r["GSAx_sp"]), ((xGA2 - GA2) / gp2 if gp2 else 0.0)
            last = pg.tail(7)
            spec = [
                ("pair", {"tips": "skaitlis", "lab": "ALLOWED SINCE", "val": str(GA2), "sub": f"{gp2} GP", "bars": [int(x) for x in last["GA"]], "bars_lab": "BY GAME"},
                         {"tips": "skaitlis", "lab": "SHOTS FACED SINCE", "val": str(SA2), "sub": f"{SA2 / max(1, gp2):.0f} per game",
                          "bars": [int(x) for x in last["SA"]], "bars_lab": "BY GAME"}),
                ("pair", {"tips": "ripa", "lab": "GOALS AGAINST SINCE", "punkti": ripas_punkti(sub, 80), "varti_kr": SARKANS,
                          "txt": [f"{len(sub)} shots", f"{GA2} goal{'' if GA2 == 1 else 's'}"]},
                         {"tips": "skaitlis", "lab": "SAVE % SINCE", "val": svf(sv2) if SA2 else "—",
                          "sub": f"before {svf(float(r['sv']))} · league {svf(lg)}"}),
                ("full", {"tips": "joslas", "lab": "SINCE OUR CALL  ·  ALLOWED VS EXPECTED",
                          "rind": [("ALLOWED", GA2, f"{GA2}", "prim"), ("EXPECTED", xGA2, f"{xGA2:.1f}", "pel")],
                          "chip": (pp(xGA2 - GA2, 1), c["akc"])}),
                ("full", {"tips": "speles", "lab": "GAME BY GAME SINCE  ·  SAVED ABOVE EXPECTED",
                          "speles": [{"aug": _dd(x.datums), "vid": pp(x.gs, 1), "apa": f"{int(x.GA)} GA", "kr": ZALS if x.gs >= 0 else SARKANS}
                                     for x in last.itertuples(index=False)]}),
                ("full", {"tips": "joslas", "lab": "GSAx PER GAME  ·  LINE = HALFWAY TO NORMAL", "diverg": True, "robeza": 0.5 * r1,
                          "rind": [("BEFORE", r1, pp(r1), "pel"), ("SINCE", r2, pp(r2), c["akc"])]})]
            kart = {"liels": pp(r2), "maz": "GSAx / GP SINCE"}
            poz = "G"
        else:
            kom = key
            x = t.loc[kom] if kom in t.index else None
            p1 = float(r["PDO"])
            p2 = float(x["PDO"]) if x is not None and np.isfinite(x["PDO"]) else float("nan")
            GD2, xGD2 = (float(x["GD"]), float(x["xGD"])) if x is not None else (0.0, 0.0)
            GF2, GA2 = (int(x["GF"]), int(x["GA"])) if x is not None else (0, 0)
            w, l_, o, _ = bil.get(kom, (0, 0, 0, 0)) if bil else (0, 0, 0, 0)
            f_ = pec[pec["komanda"] == kom].groupby("game_id").agg(datums=("datums", "first"), GF=("varti", "sum"), xGF=("xg", "sum"))
            a_ = pec[pec["pretinieks"] == kom].groupby("game_id").agg(GA=("varti", "sum"), xGA=("xg", "sum"))
            pg = f_.join(a_, how="outer").fillna(0)
            pg = pg[pg["datums"] != 0].sort_values("datums")
            last = pg.tail(7)
            p2t = f"{p2:.1f}" if np.isfinite(p2) else "—"
            lg_sh = t["GF"].sum() / max(1, t["SF"].sum()) * 100
            lg_sv = (1 - t["GA"].sum() / max(1, t["SA"].sum())) * 100
            sh2 = float(x["sh"]) if x is not None and np.isfinite(x["sh"]) else 0.0
            sv2 = float(x["sv"]) if x is not None and np.isfinite(x["sv"]) else 0.0
            spec = [
                ("pair", {"tips": "skaitlis", "lab": "RECORD SINCE", "val": f"{w}-{l_}-{o}", "sub": f"{dat(no2)} – {dat(lidz2)}"},
                         {"tips": "skaitlis", "lab": "GOALS SINCE", "val": f"{GF2}–{GA2}", "sub": f"for – against  ·  {int(x['GP']) if x is not None else 0} GP"}),
                ("pair", {"tips": "skaitlis", "lab": "SHOOTING % SINCE", "val": f"{sh2:.1f}%", "sub": f"before {float(r['sh']):.1f}% · league {lg_sh:.1f}%"},
                         {"tips": "skaitlis", "lab": "SAVE % SINCE", "val": svf(sv2), "sub": f"before {svf(float(r['sv']))} · league {svf(lg_sv)}"}),
                ("full", {"tips": "joslas", "lab": "SINCE OUR CALL  ·  GOAL DIFF VS EXPECTED", "diverg": True,
                          "rind": [("GOAL DIFF", GD2, minus(f"{GD2:+.0f}"), "prim"), ("EXPECTED", xGD2, minus(f"{xGD2:+.1f}"), "pel")]}),
                ("full", {"tips": "speles", "lab": "GAME BY GAME SINCE  ·  GOAL DIFF",
                          "speles": [{"aug": _dd(y.datums), "vid": minus(f"{int(y.GF - y.GA):+d}"), "apa": minus(f"{y.xGF - y.xGA:+.1f} xGD"),
                                      "kr": ZALS if y.GF > y.GA else (SARKANS if y.GF < y.GA else None)} for y in last.itertuples(index=False)]}),
                ("full", {"tips": "joslas", "lab": "PDO VS AVERAGE (100)  ·  LINE = HALFWAY TO NORMAL", "diverg": True,
                          "robeza": 0.5 * (p1 - 100),
                          "rind": [("BEFORE", p1 - 100, f"{p1:.1f}", "pel"),
                                   ("SINCE", (p2 - 100) if np.isfinite(p2) else 0.0, p2t, c["akc"])]})]
            kart = {"liels": p2t, "maz": "PDO SINCE"}
            poz = f"{w}-{l_}-{o}"
        c["viz"] = {"spec": spec, "poz": poz, "grupa": grupa, "zimogs": str(c.get("liels", "")),
                    "tablo_lab": str(c.get("augsa", "")).replace("WE SAID:", "WE SAID").strip(),
                    "tablo_txt": f"SINCE {dat(lidz0).upper()}", "kart": kart}


def xg_viz_drosi(fn, *args):
    try:
        return fn(*args)
    except Exception as ex:                                           # noqa: BLE001
        print(f"  (jaunā izskata xG dati: {type(ex).__name__}: {ex} – izlaisti)")
        for c in args[0]:
            c.pop("viz", None)
    return None


# ================================================================ atskats

def atskats(fails, m, a):
    with open(fails, encoding="utf-8") as f:
        j = json.load(f)
    if j["veids"] == "fantasy":
        return atskats_fantasy(j, m, a)
    veids, lidz0 = j["veids"], j["lidz"]
    pec = m[m["datums"] > lidz0]
    if pec.empty:
        print(f"Pēc {lidz0} vēl nav aizvadītu spēļu – atskatam vēl par agru.")
        return None
    no2, lidz2 = pec["datums"].min(), pec["datums"].max()
    neitr = "DIDN'T PLAY"
    kartes, runa_k, saraksts, ok_skaits, vert_skaits = [], [], [], 0, 0
    F = Frazes()

    if veids == "speletaji":
        t = speletaju_tabula(pec)
        for grupa, lucky in (("laim", True), ("nelaim", False)):
            for nr, (pid, r) in enumerate(j["momentuzn"][grupa].items(), 1):
                x = t.loc[float(pid)] if float(pid) in t.index else None
                G2, xG2, sp2 = (0, 0.0, 0) if x is None else (int(x["G"]), float(x["xG"]), int(x["sp"]))
                if sp2 < 2:
                    ok, verd = None, (neitr if sp2 == 0 else "TOO FEW GAMES")
                else:
                    # PUSCEĻA NOTEIKUMS (kā vārtsargiem): vārti − xG UZ SPĒLI pēc video vismaz uz pusi tuvāk nullei nekā pirms
                    d1pg = (float(r["G"]) - float(r["xG"])) / max(1, int(r.get("sp") or 1))
                    d2, d2pg = G2 - xG2, (G2 - xG2) / sp2
                    if lucky:
                        ok = d2pg <= 0.5 * d1pg if d1pg > 0 else d2pg <= 0.05
                        verd = (("COOLED OFF" if d2 < -0.5 else ("BACK TO NORMAL" if d2 <= 0.5 else "COOLING OFF"))
                                if ok else "STILL HOT")
                    else:
                        ok = d2pg >= 0.5 * d1pg if d1pg < 0 else d2pg >= -0.05
                        verd = (("GOALS CAME" if d2 > 0.5 else ("BACK TO NORMAL" if d2 >= -0.5 else "TURNING AROUND"))
                                if ok else "STILL WAITING")
                v = str(r["vards"]).split(" ", 1)
                kartes.append({"nr": nr, "akc": NEITRALS if ok is None else (ZALS if ok else SARKANS),
                               "augsa": "WE SAID: COOLDOWN" if lucky else "WE SAID: DUE FOR GOALS",
                               "v1": v[0] if len(v) > 1 else "", "v2": v[-1], "badge": r["team"], "bkr": kkrasa(r["team"]),
                               "info": f"On {dat(lidz0)}: {int(r['G'])} G on {xgv(r['xG'])} xG",
                               "bars": [("GOALS SINCE", G2, BALTS, "{:.0f}"), ("EXPECTED (xG) SINCE", xG2, ZILS, "{:.1f}")],
                               "liels": verd, "liels_izm": 120,
                               "apaksa": f"{spelu(sp2)}  ·  {dat(no2)} – {dat(lidz2)}"})
                tail = F("maz") if ok is None else F(("sp_laim" if lucky else "sp_nelaim") + ("_ok" if ok else "_ne"),
                                                     {"COOLED OFF": ["atdzisa"], "GOALS CAME": ["varti"],
                                                      "BACK TO NORMAL": ["normal"]}.get(verd, []))
                kartes[-1]["_frase"] = kartes[-1]["_zim_frase"] = tail
                pusc = ""                                             # paskaidro pusceļa noteikumu, kad kopsummas maldina
                if ok is not None and sp2 >= 2:
                    if verd in ("COOLING OFF", "TURNING AROUND"):
                        pusc = " Per game, that's more than halfway back to normal."
                    elif not ok and abs(d2pg) < abs(d1pg):
                        pusc = " Per game, not even halfway back to normal."
                kartes[-1]["_pirms"] = dict(r)                           # rādītāji mūsu video dienā (ShortsB 2. ainai)
                vg_ = f"{G2} goal{'' if G2 == 1 else 's'} on {xgv(xG2)} expected"
                sec_ = ("He hasn't played since." if sp2 == 0 else
                        (f"Since then, just one game: {vg_}." if sp2 == 1 else f"Since then: {vg_}."))
                runa_k.append(f"{r['vards']} {'was running hot' if lucky else 'was unlucky'}. {sec_}{pusc} {tail}")
                saraksts.append(f"{r['vards']} ({r['team']}): {int(r['G'])} G / {r['xG']:.1f} xG → {G2} G / {xG2:.1f} xG  {verd}")
                if ok is not None:
                    vert_skaits += 1
                    ok_skaits += int(ok)
        tag, rindas = "NHL  ·  xG FOLLOW-UP", [("DID xG", BALTS), ("CALL IT?", DZELTENS)]
        temats, vards_k = "players", "scorers"
        outro_info = "Goals vs xG after the video date"

    elif veids == "komandas":
        t = komandu_tabula(pec)
        bil = bilance(no=no2, lidz=lidz2)
        for grupa, lucky in (("laim", True), ("nelaim", False)):
            for nr, (kom, r) in enumerate(j["momentuzn"][grupa].items(), 1):
                x = t.loc[kom] if kom in t.index else None
                if x is None or x["GP"] < 2 or not np.isfinite(x["PDO"]):
                    ok, verd, p2 = None, "NOT ENOUGH GAMES", np.nan
                else:
                    p2 = float(x["PDO"])
                    # PUSCEĻA NOTEIKUMS: PDO novirze no 100 pēc video vismaz uz pusi mazāka nekā pirms (PDO jau ir "uz spēli")
                    ok = (p2 - 100) <= 0.5 * (float(r["PDO"]) - 100) if lucky else (p2 - 100) >= 0.5 * (float(r["PDO"]) - 100)
                    verd = ("PDO DROPPED" if ok else "STILL LUCKY") if lucky else ("PDO ROSE" if ok else "STILL UNLUCKY")
                pils, nos, kr = KOMANDAS.get(kom, ("", kom, NEITRALS))
                w, l_, o, _ = bil.get(kom, (0, 0, 0, 0))
                bars = [("PDO BEFORE", r["PDO"] - 100, BALTS, "{:.1f}", 100)]
                if np.isfinite(p2):
                    bars.append(("PDO SINCE", p2 - 100, ZILS, "{:.1f}", 100))
                gd_txt = ""
                if x is not None:
                    gd_s, xgd_s = minus(format(x["GD"], "+.0f")), minus(format(x["xGD"], "+.1f"))
                    gd_txt = f"GD {gd_s} vs xGD {xgd_s}  ·  "
                kartes.append({"nr": nr, "akc": NEITRALS if ok is None else (ZALS if ok else SARKANS),
                               "augsa": "WE SAID: PDO WILL DROP" if lucky else "WE SAID: PDO WILL RISE",
                               "v1": pils, "v2": nos, "badge": kom, "bkr": kr,
                               "info": f"Record since {dat(lidz0)}: {w}-{l_}-{o}",
                               "bars": bars, "diverg": True, "nulle": "100",
                               "liels": verd, "liels_izm": 120,
                               "apaksa": f"{gd_txt}{dat(no2)} – {dat(lidz2)}"})
                tail = F("kom_maz") if ok is None else F(("kom_laim" if lucky else "kom_nelaim") + ("_ok" if ok else "_ne"))
                kartes[-1]["_frase"] = kartes[-1]["_zim_frase"] = tail
                kartes[-1]["_pirms"] = dict(r)
                p2_txt = "n/a" if not np.isfinite(p2) else f"{p2:.1f}"
                gp_ = 0 if x is None else int(x["GP"])
                sec_ = (f"Since then: {p2_txt}." if np.isfinite(p2) else
                        ("No games since." if gp_ == 0 else ("Only one game since." if gp_ == 1 else "")))
                runa_k.append(f"The {nos}: PDO was {r['PDO']:.1f}. {sec_} {tail}".replace("  ", " "))
                saraksts.append(f"{pils} {nos}: PDO {r['PDO']:.1f} → {p2_txt}  {verd}")
                if ok is not None:
                    vert_skaits += 1
                    ok_skaits += int(ok)
        tag, rindas = "NHL  ·  TEAM LUCK FOLLOW-UP", [("DID THE LUCK", BALTS), ("RUN OUT?", DZELTENS)]
        temats, vards_k = "teams", "teams"
        outro_info = "PDO after the video date, all situations"

    elif veids == "vartsargi":
        t = vartsargu_tabula(pec)
        for grupa, labs in (("laim", True), ("nelaim", False)):
            for nr, (pid, r) in enumerate(j["momentuzn"][grupa].items(), 1):
                x = t.loc[float(pid)] if float(pid) in t.index else None
                r1 = r["GSAx_sp"]
                if x is None or x["GP"] < 2:
                    ok, verd = None, (neitr if x is None else "TOO FEW GAMES")
                    r2, gp2 = np.nan, (0 if x is None else int(x["GP"]))
                else:
                    r2, gp2 = float(x["GSAx_sp"]), int(x["GP"])
                    ok = r2 < r1 * 0.5 if labs else r2 > r1 * 0.5
                    verd = ("CAME BACK DOWN" if ok else "STILL STEALING") if labs else ("BOUNCED BACK" if ok else "STILL STRUGGLING")
                v = str(r["vards"]).split(" ", 1)
                gsax0 = minus(format(r["GSAx"], "+.1f"))
                bars = [("GSAx PER GAME BEFORE", r1, BALTS, "{:+.2f}")]
                if np.isfinite(r2):
                    bars.append(("GSAx PER GAME SINCE", r2, ZILS, "{:+.2f}"))
                sv_txt = "" if x is None or not np.isfinite(x["sv"]) else f".{round(x['sv'] * 10):03d} SV%  ·  "
                kartes.append({"nr": nr, "akc": NEITRALS if ok is None else (ZALS if ok else SARKANS),
                               "augsa": "WAS STEALING GAMES" if labs else "WAS COSTING GAMES",
                               "v1": v[0] if len(v) > 1 else "", "v2": v[-1], "badge": r["kom"], "bkr": kkrasa(r["kom"]),
                               "info": f"On {dat(lidz0)}: GSAx {gsax0} in {int(r['GP'])} GP",
                               "bars": bars, "diverg": True,
                               "liels": verd, "liels_izm": 120,
                               "apaksa": f"{sv_txt}{spelu(gp2)}  ·  {dat(no2)} – {dat(lidz2)}"})
                tail = F("maz") if ok is None else F(("va_labs" if labs else "va_slikts") + ("_ok" if ok else "_ne"))
                kartes[-1]["_frase"] = kartes[-1]["_zim_frase"] = tail
                kartes[-1]["_pirms"] = dict(r)
                r2_txt = "n/a" if not np.isfinite(r2) else f"{r2:+.2f}"
                stav = "was red hot" if labs else "was ice cold"
                # balsī – kopsummas kā spēlētājiem (kopš 12.11.2026; agrāk "plus 1.02 / n/a / minus 0.00 goals saved above
                # expected per game" – TTS izrunāja dīvaini); "uz spēli" – tikai pusceļa paskaidrojumā
                if x is None or int(x["GP"]) == 0:
                    sec_ = "He hasn't played since."
                else:
                    GA2_, xGA2_ = int(x["GA"]), float(x["xGA"])
                    vg_ = f"{GA2_} goal{'' if GA2_ == 1 else 's'} allowed on {xgv(xGA2_)} expected"
                    sec_ = f"Since then, just one game: {vg_}." if int(x["GP"]) == 1 else f"Since then: {vg_}."
                pusc = ""
                if ok is not None and np.isfinite(r2):
                    if ok and (r2 > 0.005 if labs else r2 < -0.005):
                        pusc = " Per game, that's more than halfway back to normal."
                    elif not ok and abs(r2) < abs(r1):
                        pusc = " Per game, not even halfway back to normal."
                runa_k.append(f"{r['vards']} {stav}. {sec_}{pusc} {tail}")
                saraksts.append(f"{r['vards']} ({r['kom']}): GSAx/GP {r1:+.2f} → {r2_txt}  {verd}")
                if ok is not None:
                    vert_skaits += 1
                    ok_skaits += int(ok)
        tag, rindas = "NHL  ·  GOALIE FOLLOW-UP", [("DID THE STREAKS", BALTS), ("LAST?", DZELTENS)]
        temats, vards_k = "goalies", "goalies"
        outro_info = "GSAx per game after the video date"
    else:
        raise SystemExit(f"Nezināms veids JSON failā: {veids}")

    xg_viz_drosi(xg_atskats_viz, kartes, veids, j, pec, t, (bil if veids == "komandas" else None), lidz0, no2, lidz2)
    for c_ in kartes:                                                 # par maz spēļu → netiek skaitīts rezultātā
        if c_["akc"] == NEITRALS:
            c_["apaksa"] = "NOT COUNTED  ·  " + c_["apaksa"]
    rez = f"{ok_skaits}/{vert_skaits}"
    aki_f, aki_runa = None, ""                                        # jaunais izskats: pirmais ekrāns – rezultāts
    if vert_skaits:
        gad = rez_gadijums(ok_skaits, vert_skaits)
        sec = [c_ for c_ in kartes if c_["akc"] in (ZALS, SARKANS)]
        aki_f = {"liels": rez, "apli": ["✓" if c_["akc"] == ZALS else "✗" for c_ in sec][:6],
                 "apli_kr": [ZALS if c_["akc"] == ZALS else SARKANS for c_ in sec][:6], "izcelt": [],
                 "zem": "CALLS THAT HELD UP", "josla": reta_frase(ATSKATS_XG_JOSLA[gad], veids=f"atskats_{veids}", n=4),
                 "vards": "", "kom": "", "bez_kartes": True}
        aki_runa = f"{ok_skaits} for {vert_skaits} on our xG calls. " + reta_frase(ATSKATS_XG_BALSS[gad], veids=f"atskats_{veids}", n=4)

    def ats_vk(c_, virs):
        fl = [(str(b[0]), bez_neg_nulles(b[3].format(b[1] + (b[4] if len(b) > 4 else 0))) if np.isfinite(b[1]) else "n/a")   # PDO: +100
              for b in c_.get("bars", [])[:2]]
        v_ = vk(virs, f"{c_.get('v1', '')} {c_.get('v2', '')}".strip().upper(), fl, c_.get("info", ""), c_.get("_frase", ""),
                c_["akc"], vizu="badge", badge=c_.get("badge", ""), bkr=c_.get("bkr"))
        if len(fl) > 1:
            v_["izcelt_fl"] = 1                                       # iekrāso SINCE (iznākumu), nevis BEFORE
        return v_
    labakie = [c_ for c_ in kartes if c_["akc"] == ZALS]
    garam = [c_ for c_ in kartes if c_["akc"] == SARKANS]
    neskait_ = len(kartes) - vert_skaits
    verdikts = [vk("THE SCORE", "CALLS THAT HELD UP", [("HELD UP", f"{ok_skaits}"), ("MISSED", f"{vert_skaits - ok_skaits}")],
                   (f"{neskait_} not counted (too few games)" if neskait_ else f"flagged {dat(lidz0)}"),
                   "NO HIDING MISSES.", ZALS if vert_skaits and ok_skaits / vert_skaits >= 0.5 else SARKANS, vizu="skaitlis", liels=rez)]
    if labakie:
        verdikts.append(ats_vk(labakie[0], "THE CALL THAT HELD"))
    if garam:
        verdikts.append(ats_vk(garam[0], "THE MISS"))
    for c_ in kartes:
        if len(verdikts) >= 3:
            break
        if all(str(c_.get("v2", "")).upper() not in v_["vards"] for v_ in verdikts[1:]):
            verdikts.append(ats_vk(c_, "ALSO ON THE LIST"))
    zimogs = f"FLAGGED {dat(lidz0, True).upper()}  ·  RESULTS {dat(no2).upper()} – {dat(lidz2).upper()}"
    runa = [reta_frase(XG_ATS_IEVADS, veids=f"atskats_{veids}", n=2).format(d=dat(lidz0), n=len(kartes), X=vards_k)] + runa_k
    neskait = len(kartes) - vert_skaits
    b1_, b2_ = reta_frase(XG_ATS_BEIGAS, veids=f"atskats_{veids}", n=3)
    nesk_ = (" One call was too early to judge." if neskait == 1 else f" {neskait} calls were too early to judge.") if neskait else ""
    runa.append(b1_.format(r=f"{ok_skaits} for {vert_skaits}") + nesk_ + " " + b2_)
    if aki_f:
        aki_f["tag"] = tag
    return {
        "aki_f": aki_f, "aki_runa": aki_runa,
        "intro": {"tag": tag, "rindas": rindas,
                  "apaksa": [f"Our list from {dat(lidz0, True)}", f"Results: {dat(no2)} – {dat(lidz2, True)}"],
                  "legenda": [("CALLED IT  →  the prediction held", ZALS, MELNS), ("MISSED  →  it didn't happen", SARKANS, BALTS)]},
        "kartes": kartes,
        "outro": {"rindas": [(f"WENT {rez}.", BALTS), ("NO HIDING MISSES.", DZELTENS)],
                  "info": [outro_info, f"{dat(no2)} – {dat(lidz2, True)}"],
                  "komentars": jautajums("atskats"), "komentars2": "Tell us in the comments", "verdikts": verdikts},
        "zimogs": zimogs, "runa": runa, "lidz": lidz2, "periods": f"flagged {dat(lidz0, True)}, results {dat(no2)} – {dat(lidz2, True)}",
        "thumb": {"tag": tag, "hook": ["DID xG", "CALL IT?"], "vards": {"players": "PLAYERS", "teams": "TEAMS", "goalies": "GOALIES"}[temats],
                  "badge": "", "skaitlis": f"{rez}", "kr": ZALS if vert_skaits and ok_skaits / vert_skaits >= 0.5 else SARKANS,
                  "apaksa": f"flagged {dat(lidz0)} · results to {dat(lidz2)}", "datums": lidz2},
        "virsraksts": reta_frase(VIRSR_XG_ATS, veids=f"atskats_{veids}", n=3).format(X=temats, rez=rez),
        "virsr_kandidati": virsr_kandidati(VIRSR_XG_ATS, {"X": temats, "rez": rez}),
        "saraksts": saraksts, "apraksts": f"Follow-up on our xG luck list from {dat(lidz0, True)}: what happened next.",
        "nosaukums": f"xg_atskats_{veids}_{lidz0}_{lidz2}",
    }


# ================================================================ zīmēšana

def ease(t):
    t = min(1.0, max(0.0, t))
    return 1 - (1 - t) ** 3


def fons():
    a = np.linspace(0, 1, H)[:, None, None]
    img = (np.array(BG_TOP) * (1 - a) + np.array(BG_BOT) * a).repeat(W, axis=1).astype(np.uint8)
    im = Image.fromarray(img, "RGB")
    d = ImageDraw.Draw(im, "RGBA")
    d.line([(0, 1250), (W, 1250)], fill=(220, 38, 38, 40), width=6)
    d.ellipse([W / 2 - 330, 1250 - 330, W / 2 + 330, 1250 + 330], outline=(56, 189, 248, 28), width=6)
    for y in (420, 1700):
        d.line([(0, y), (W, y)], fill=(56, 189, 248, 30), width=8)
    return im


def platums(d, txt, f):
    b = d.textbbox((0, 0), txt, font=f)
    return b[2] - b[0]


def teksts_c(d, y, txt, f, krasa=BALTS):
    d.text(((W - platums(d, txt, f)) / 2, y), txt, font=f, fill=krasa)


IETILP_MIN = 16           # zemākais fonta izmērs, līdz kuram teksts tiek samazināts (lai NEKAD neiziet ārpus kartītes)


def ietilpinat(d, txt, veids, izm, max_w):
    """Lielākais fonts ≤ izm, ar kuru teksts ietilpst max_w (līdz 30 px – soļi pa 4, zemāk – pa 2, līdz IETILP_MIN)."""
    while izm > IETILP_MIN and platums(d, txt, fonts(veids, izm)) > max_w:
        izm -= 4 if izm > 30 else 2
    return fonts(veids, izm)


def pill(d, x, y, txt, f, bg, fg=BALTS, pad=(26, 12), center=False):
    b = d.textbbox((0, 0), txt, font=f)
    w, h = b[2] - b[0] + 2 * pad[0], b[3] - b[1] + 2 * pad[1]
    if center:
        x = (W - w) / 2
    d.rounded_rectangle([x, y, x + w, y + h], radius=h / 2, fill=bg)
    d.text((x + pad[0] - b[0], y + pad[1] - b[1]), txt, font=f, fill=fg)
    return w, h


def ar_alfa(kr, a):
    return tuple(kr[:3]) + (int(a),)


def slide(t, ilgums, t_in=0.28, t_out=0.22):
    if t < t_in:
        k = ease(t / t_in)
        return (1 - k) * 140, k
    if t > ilgums - t_out:
        k = ease((t - (ilgums - t_out)) / t_out)
        return -k * 140, 1 - k
    return 0, 1


def aina_intro(t, s):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = ease(t / 0.5)
    pill(d, 0, 300, s["tag"], fonts("semi", 40), ZILS, MELNS, center=True)
    y = 470 if len(s["rindas"]) == 3 else 560
    for i, (rinda, kr) in enumerate(s["rindas"]):
        kk = ease((t - 0.12 * i) / 0.45)
        f = ietilpinat(d, rinda, "black", 150, W - 120)
        d.text(((W - platums(d, rinda, f)) / 2 + (1 - kk) * 200, y), rinda, font=f, fill=ar_alfa(kr, 255 * kk))
        y += 175
    for i, r in enumerate(s["apaksa"]):
        teksts_c(d, 1080 + i * 66, r, ietilpinat(d, r, "reg", 46, W - 120), ar_alfa(PELEKS, 255 * k))
    a = 255 * ease((t - 0.6) / 0.4)
    for i, (txt, bg, fg) in enumerate(s["legenda"]):
        pill(d, 0, 1300 + i * 100, txt, fonts("semi", 40), ar_alfa(bg, a), ar_alfa(fg, a), center=True)
    return im


def aina_karte(t, c):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    akc = c["akc"]
    pill(d, 0, 250, c["augsa"], fonts("semi", 40), akc, MELNS if akc == ZALS else BALTS, center=True)
    x0, y0, x1, y1 = 70, 380, W - 70, 1640
    d.rounded_rectangle([x0, y0, x1, y1], radius=48, fill=(15, 23, 42, 235), outline=(255, 255, 255, 30), width=3)
    d.rounded_rectangle([x0, y0, x1, y0 + 22], radius=11, fill=c["bkr"])
    d.text((x0 + 50, y0 + 60), f"#{c['nr']}", font=fonts("black", 92), fill=akc)
    fb = fonts("bold", 48)
    pill(d, x1 - 50 - platums(d, c["badge"], fb) - 68, y0 + 80, c["badge"], fb, c["bkr"], uz_fona(c["bkr"]), pad=(34, 14))
    d.text((x0 + 50, y0 + 210), c["v1"].upper(), font=fonts("semi", 54), fill=PELEKS)
    f2 = ietilpinat(d, c["v2"].upper(), "black", 120, x1 - x0 - 100)
    d.text((x0 + 50, y0 + 275), c["v2"].upper(), font=f2, fill=BALTS)
    d.text((x0 + 50, y0 + 425), c["info"], font=ietilpinat(d, c["info"], "reg", 44, x1 - x0 - 100), fill=PELEKS)
    # stabiņi
    k = ease((t - 0.35) / 0.9)
    yb = y0 + 560
    bx0, bx1 = x0 + 50, x1 - 50
    div = c.get("diverg", False)
    mx = max([abs(b[1]) for b in c["bars"]] + [1]) * (1.25 if div else 1.08)
    for i, bar in enumerate(c["bars"]):
        nos, v, kr, fmt = bar[:4]
        baze = bar[4] if len(bar) > 4 else 0
        y = yb + i * 190
        d.text((bx0, y), nos, font=fonts("semi", 40), fill=PELEKS)
        d.rounded_rectangle([bx0, y + 62, bx1, y + 142], radius=40, fill=TUMSS)
        vv = v * k
        txt = fmt.format(baze + vv)
        txt = minus(txt) if "+" in fmt or baze + vv < 0 else txt
        if div and c.get("nulle") and i == 0:
            fz = fonts("semi", 32)
            d.text(((bx0 + bx1) / 2 - platums(d, c["nulle"], fz) / 2, y + 8), c["nulle"], font=fz, fill=PELEKS)
        fv = fonts("black", 64)
        tw = platums(d, txt, fv)
        if div:
            cx = (bx0 + bx1) / 2
            d.line([(cx, y + 50), (cx, y + 154)], fill=(255, 255, 255, 90), width=4)
            w = (bx1 - bx0) / 2 * (abs(vv) / mx)
            if w > 6:
                xa, xb = (cx, cx + w) if vv >= 0 else (cx - w, cx)
                d.rounded_rectangle([xa, y + 62, xb, y + 142], radius=min(40, w / 2), fill=kr)
            arpus = (cx + w + 20 + tw <= bx1 - 10) if vv >= 0 else (cx - w - 20 - tw >= bx0 + 10)
            if arpus:
                tx, krt = (cx + w + 20 if vv >= 0 else cx - w - 20 - tw), BALTS
            else:                                                     # neietilpst ārpusē → stabiņa iekšpusē
                tx, krt = (cx + w - tw - 28 if vv >= 0 else cx - w + 28), MELNS
            d.text((tx, y + 64), txt, font=fv, fill=krt)
        else:
            w = (bx1 - bx0) * (max(vv, 0) / mx)
            if w > 80:
                d.rounded_rectangle([bx0, y + 62, bx0 + w, y + 142], radius=40, fill=kr)
            ieksa = w + tw + 60 >= bx1 - bx0
            tx = bx0 + w - tw - 30 if ieksa else bx0 + max(w, 0) + 20
            d.text((tx, y + 64), txt, font=fv, fill=MELNS if ieksa else BALTS)
    k2 = ease((t - 1.2) / 0.45)
    if k2 > 0:
        f = ietilpinat(d, c["liels"], "black", int(c.get("liels_izm", 200) * (0.7 + 0.3 * k2)), x1 - x0 - 80)
        teksts_c(d, yb + 410, c["liels"], f, ar_alfa(akc, 255 * k2))
        teksts_c(d, yb + 640, c["apaksa"], ietilpinat(d, c["apaksa"], "reg", 42, x1 - x0 - 80), ar_alfa(PELEKS, 255 * k2))
    return im


def aina_outro(t, s, kanals):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    a = 255 * ease(t / 0.4)
    for i, (r, kr) in enumerate(s["rindas"]):
        teksts_c(d, 560 + i * 140, r, ietilpinat(d, r, "black", 104, W - 100), ar_alfa(kr, a))
    for i, r in enumerate(s["info"]):
        teksts_c(d, 900 + i * 64, r, ietilpinat(d, r, "reg", 44, W - 120), ar_alfa(PELEKS, a))
    a2 = 255 * ease((t - 0.5) / 0.4)
    pill(d, 0, 1180, s.get("follow", "FOLLOW FOR WEEKLY NHL STATS"), fonts("bold", 50), ar_alfa(ZILS, a2), ar_alfa(MELNS, a2), pad=(44, 24), center=True)
    if kanals:
        teksts_c(d, 1330, kanals, fonts("semi", 52), ar_alfa(BALTS, a2))
    cta = s.get("cta")
    if cta:
        a3 = 255 * ease((t - 0.9) / 0.4)
        x0, y0, x1, y1 = 90, 1420, W - 90, 1670
        d.rounded_rectangle([x0, y0, x1, y1], radius=32, fill=ar_alfa((15, 23, 42), 235 * a3 / 255),
                            outline=ar_alfa(DZELTENS, a3), width=4)
        teksts_c(d, y0 + 30, cta[0], ietilpinat(d, cta[0], "black", 52, x1 - x0 - 60), ar_alfa(DZELTENS, a3))
        for i, rinda in enumerate(cta[1:]):
            teksts_c(d, y0 + 112 + i * 58, rinda, ietilpinat(d, rinda, "semi", 40, x1 - x0 - 60), ar_alfa(BALTS, a3))
    return im


# ================================================================ trešdienas video: fantasy pickups

DIENAS_EN = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]


def _toi_min(s):
    try:
        mm, ss = str(s).split(":")
        return int(mm) + int(ss) / 60
    except (ValueError, AttributeError):
        return np.nan


def _mmss(v):
    sek = int(round(abs(v) * 60))                                     # vispirms noapaļo sekundes (nevis 16:60)
    return f"{sek // 60}:{sek % 60:02d}"


def nakama_nedela(a, lidz):
    """Fantasy nedēļas pirmdiena: nākamā pirmdiena; pirmdien – šodiena (NHL pirmdienas spēles sākas ASV vakarā, t.i.,
    Latvijā naktī uz otrdienu – video, kas taisīts svētdienas vakarā pēc pusnakts, joprojām ir par šo nedēļu).
    Ar --nedela var norādīt pašam."""
    if a.nedela:
        return pd.Timestamp(a.nedela).normalize()
    sod = pd.Timestamp(a.lidz) + timedelta(days=1) if a.lidz else pd.Timestamp.now().normalize()
    if sod.weekday() == 0:
        print(f"NEDĒĻA: šodien pirmdiena – video par šo nedēļu ({dat(sod)} – {dat(sod + timedelta(days=6))}); "
              f"nākamajai: --nedela {(sod + timedelta(days=7)):%Y-%m-%d}")
        return sod
    return sod + timedelta(days=(7 - sod.weekday()) % 7)


def espn_dati():
    """sezonas/fantasy_espn.csv (+ izmaiņa 7 dienās no vēstures) → DataFrame pēc NHL playerId, vai None."""
    p = os.path.join(BASE, "sezonas", "fantasy_espn.csv")
    if not os.path.exists(p):
        return None, None
    e = pd.read_csv(p)
    e = e[pd.to_numeric(e["playerId"], errors="coerce").notna()].copy()
    e["playerId"] = e["playerId"].astype(int)
    e["trauma"] = e["trauma"].fillna("").astype(str) if "trauma" in e else ""
    e["delta7"] = np.nan
    pv = os.path.join(BASE, "sezonas", "fantasy_espn_vesture.csv")
    if os.path.exists(pv):
        v = pd.read_csv(pv)
        mer = (pd.Timestamp(e["datums"].max()) - timedelta(days=7)).strftime("%Y-%m-%d")
        vecs = v[v["datums"] <= mer].sort_values("datums").drop_duplicates("espn_id", keep="last").set_index("espn_id")["rostered"]
        if len(vecs):
            e["delta7"] = e["rostered"] - e["espn_id"].map(vecs).fillna(0)
    return e.drop_duplicates("playerId").set_index("playerId"), e["datums"].max()


def fantasy_csv(g, brivi, nometami, a):
    """Visi novērtētie spēlētāji vienā tabulā (Google Sheets / pašam): forma, /60 rādītāji, grafiks, rostered %."""
    t = g.copy()
    t["grupa_fantasy"] = np.where(t.index.isin(brivi.index), "pickup", np.where(t.index.isin(nometami.index), "drop", ""))
    t["score_pickup"] = brivi["score"].reindex(t.index)
    t["score_drop"] = nometami["dscore"].reindex(t.index)
    t["forma_drop"] = nometami["forma"].reindex(t.index)              # "jauns": drop grupai forma ar sezonu
    t["TOI_gp"] = t["TOI"].map(lambda v: _mmss(v) if np.isfinite(v) else "")
    t["TOI_izmaina"] = t["TOI_d"].map(lambda v: ("+" if v >= 0 else "−") + _mmss(v))
    t["TOI5_gp"] = t["TOI5"].map(lambda v: _mmss(v) if np.isfinite(v) else "")
    kol = {"vards": "Player", "team": "Team", "poz": "Pos", "rostered": "ESPN rostered %", "trauma": "ESPN status",
           "grupa_fantasy": "Pool", "GP": "GP", "G": "G", "A": "A", "P": "PTS", "PPP": "PP PTS", "SOG": "SOG",
           "TOI_gp": "TOI/GP", "TOI_izmaina": "TOI change", "SOG60": "Shots/60", "iFF60": "iFF/60", "iCF60": "iCF/60", "ixG60": "ixG/60",
           "iSC60": "iSCF/60", "iHD60": "iHDCF/60", "HIT": "HIT", "BLK": "BLK",
           "TOI5_gp": "5v5 TOI/GP", "CF60_5": "CF/60 5v5", "CA60_5": "CA/60 5v5", "CFpct_5": "CF% 5v5",
           "xGF60_5": "xGF/60 5v5", "xGA60_5": "xGA/60 5v5", "xGFpct_5": "xGF% 5v5", "SCF60_5": "SCF/60 5v5", "SCA60_5": "SCA/60 5v5", "HDCF60_5": "HDCF/60 5v5",
           "HDCA60_5": "HDCA/60 5v5", "ixG": "ixG", "P_s_gp": "Season PTS/GP", "sp_nak": "Games next week", "vajie": "Soft matchups", "stipras": "Tough matchups",
           "pret": "Matchup score", "b2b": "Opp. back-to-backs", "viegl": "Light-day games",
           "forma": "Form score", "forma_drop": "Drop form score", "score_pickup": "Pickup score", "score_drop": "Drop score"}
    t = t[[k for k in kol if k in t.columns]].rename(columns=kol)
    for c_ in ("Shots/60", "iFF/60", "iCF/60", "iSCF/60", "iHDCF/60", "Form score", "Pickup score", "Drop score", "Season PTS/GP", "Matchup score", "Drop form score", "CF/60 5v5", "CA/60 5v5",
               "CF% 5v5", "xGF/60 5v5", "xGA/60 5v5", "xGF% 5v5", "SCF/60 5v5", "SCA/60 5v5", "HDCF/60 5v5", "HDCA/60 5v5"):
        if c_ in t:
            t[c_] = t[c_].round(2)
    for c_ in ("ixG/60", "ixG"):
        if c_ in t:
            t[c_] = t[c_].round(3)
    return t.sort_values("Pickup score", ascending=False, na_position="last")


# ================================================================ fantasy modelis (pickups / streameri / drop)
# Backtest (fantasy_backtest.py, 20.11.2026, 70 nedēļas – 2023/24, 2024/25, 2025/26 + šī sezona): forma ar sezonu (60 % 14 d. +
# 40 % sezona, laiks uz ledus, sods par veiksmi) – top 10 pickups 2.22 pret 2.10 punktiem nedēļā (labāk 36 : sliktāk 24 nedēļās),
# visas grupas sakārtojums ρ 0.324 pret 0.282 (labāk 62 : 7), labāk visās 3 vēstures sezonās. Pretinieki ar vārtsargiem
# (nepārtraukti) neuzlaboja ne pickups (19 : 28), ne DROP – paliek top/bottom 10 pēc xG pret.
# 2. backtests (variantu salīdzinājums): vairāk sezonas – labāk: 14 d. daļa 80 % → ADD10 2.21, ρ 0.315; 60 % → 2.21, 0.324;
# 40 % → 2.24, 0.331 (labākais visos rādītājos); bez laika uz ledus – sliktāk (2.18, 0.305); veiksmes sods – neitrāls.
# "jauns" = forma 40 % 14 d. + 60 % sezona + pretinieki top/bottom 10 + DROP aizsardzība; "sezona" – 20.11. 1. versija
# (60/40, pretinieki ar vārtsargiem, b2b, vieglās dienas); "vecs" – līdz 20.11.
_FORMA_14D = {"logs": 1.0, "P": 0.30, "ixG": 0.25, "SOG": 0.15, "PPP": 0.10, "TOI": 0.0, "TOI_d": 0.10, "veiksme": 0.0}
_FORMA_SEZONA = {"logs": 0.60,          # 60 % pēdējās N dienas + 40 % visa sezona (mazāk "karstās rokas")
                 "P": 0.20, "ixG": 0.25, "SOG": 0.15, "PPP": 0.10, "TOI": 0.10, "TOI_d": 0.10,
                 "veiksme": 0.10}       # sods: vārti spēlē stipri virs ixG pēdējās N dienās (realizācija parasti atdziest)
_FORMA_JAUNA = dict(_FORMA_SEZONA, logs=0.40)                     # 40 % pēdējās N dienas + 60 % visa sezona
# (17.12.2026) divas pazīmes no lietotnes fantasy lapām, pārbaudītas ar fantasy_backtest.py --visas --ablacija (74 nedēļas):
#   maz_k = 8  – mazas izlases korekcija: sezonas rādītāji "pievilkti" pie grupas vidējā ar svaru 8 spēles; arī 14 d. logs
#                pret sezonu. Pickups: ADD10 2.26 → 2.29, ADD3 2.29 → 2.33, TOP25 69 → 73 %, ρ 0.330 → 0.329 (nemainīgs);
#                streameri (--streameri): ADD10 1.66 → 1.68, ρ 0.302 → 0.298 – praktiski bez izmaiņām.
#   TOI_d5     – laiks uz ledus pēdējās 5 spēlēs pret sezonu pirms tām. Pickups tas PASLIKTINĀJA (ADD10 2.22, ρ 0.321), tāpēc
#                tikai DROP vērtējumā (drop_forma): DROP P̄ 1.33 → 1.23, GOOD 80 → 83 %, KĻŪDA 12 → 9 % (kopā ar maz_k).
_FORMA_JAUNA.update({"TOI_d5": 0.0, "maz_k": 8})
_PRET_TOP10 = {"pret": None, "b2b": 0.0, "viegl": 0.0, "viegl_stream": 0.15}      # +0.15 / −0.15 pret top/bottom 10 (xGA)
_PRET_NEPARTR = {"pret": 0.15,          # katrai spēlei: pretinieka vājums (z, ±1.5; xGA + ielaistie)
                 "b2b": 0.10,           # katrai spēlei, kurā pretinieks spēlē 2. vakaru pēc kārtas
                 "viegl": 0.05, "viegl_stream": 0.15}     # spēle vieglajā dienā (≤ 7 NHL spēles)
FANTASY_MODELI = {
    "jauns": {**_FORMA_JAUNA, **_PRET_TOP10,
              "drop_forma": {"TOI_d5": 0.10},   # DROP grupai – arī lomas kritums pēdējās 5 spēlēs (17.12.2026, backtest)
              "drop_aizs": True,        # DROP aizsardzība: sezonas kvalitāte / metieni un ixG joprojām normā
              "drop_min": 0.0,          # DROP tikai, ja kopvērtējums (dscore) > 0 – ne spēlētājam ar 5 vieglām spēlēm nākamnedēļ
              "stream_min_sp": True},   # streameri: tikai komandas ar ≥ (maks. − 1) un ≥ 2 spēlēm līdz svētdienai
    "sezona": {**_FORMA_SEZONA, **_PRET_NEPARTR, "drop_forma": None, "drop_aizs": True, "drop_min": 0.0, "stream_min_sp": True},
    "vecs": {**_FORMA_14D, **_PRET_TOP10, "drop_forma": None, "drop_aizs": False, "drop_min": None, "stream_min_sp": False},
}
FANTASY_MODELIS = "jauns"
FANTASY_SPELE = 0.40                    # par katru nākamās nedēļas spēli virs 3.5 (spēļu skaits joprojām svarīgākais)
FANTASY_VIEGLA_DIENA = 7                # ≤ 7 NHL spēles dienā = vieglā diena
_FANTASY_KESA = {}


def fantasy_drop_cfg(cfg):
    """Svari DROP grupai: ja modelim ir "drop_forma" – tā forma (pārējais kā pickups)."""
    return {**cfg, **cfg["drop_forma"], "drop_forma": None} if cfg.get("drop_forma") else cfg


def _fz(s_):
    sd = s_.std()
    return (s_ - s_.mean()) / sd if sd and np.isfinite(sd) else s_ * 0


def _fantasy_csv_kesa(p):
    """CSV vienreiz uz failu (backtest katrai nedēļai neielasa onice.csv / bloketi.csv no jauna)."""
    k = (p, os.path.getmtime(p))
    if k not in _FANTASY_KESA:
        _FANTASY_KESA[k] = pd.read_csv(p, encoding="utf-8-sig", low_memory=False)
    return _FANTASY_KESA[k]


def fantasy_pp_varti():
    """varti.csv → tikai vairākuma vārti (strength == pp)."""
    v = pd.read_csv(os.path.join(BASE, "sezonas", "varti.csv"), encoding="utf-8-sig", low_memory=False)
    return v[v["strength"].astype(str).str.lower() == "pp"]


def _pp_punkti(v):
    """Vairākuma punkti spēlētājam (vārti + piespēles) – Series pēc playerId."""
    if v.empty:
        return pd.Series(dtype=float)
    return pd.concat([pd.to_numeric(v[c], errors="coerce") for c in ("scorer_id", "assist1_id", "assist2_id")]).dropna().astype(int).value_counts()


def fantasy_pazimes(sp, m, lidz, dienas, v_pp=None):
    """Laukuma spēlētāju rādītāji pēdējās `dienas` dienās + visa sezona līdz `lidz` (fantasy vērtējumam).
    sp – speletaji.csv (playerId skaitlis, toi_m, līdz lidz); m – metieni ar xg; v_pp – fantasy_pp_varti() (None → nolasa).
    → (g, nesen, mm, no): g – kandidāti (≥ 4 spēles, spēlējis komandas pēdējā spēlē), nesen – sp rindas logā, mm – metieni logā."""
    sp = sp[sp["datums"] <= lidz]
    no = (pd.Timestamp(lidz) - timedelta(days=dienas - 1)).strftime("%Y-%m-%d")
    nesen = sp[sp["datums"] >= no]
    vec = sp[sp["datums"] < no]
    g = nesen.groupby("playerId").agg(GP=("game_id", "nunique"), G=("goals", "sum"), A=("assists", "sum"), P=("points", "sum"),
                                      SOG=("sog", "sum"), TOI=("toi_m", "mean"), pedeja=("datums", "max"),
                                      HIT=("hits", "sum"), BLK=("blockedShots", "sum"),
                                      vards=("vards", "last"), team=("team", "last"), poz=("pozicija", "last"), numurs=("numurs", "last"))
    g = g[(g["poz"] != "G") & (g["GP"] >= 4) & (g["pedeja"] >= (pd.Timestamp(lidz) - timedelta(days=7)).strftime("%Y-%m-%d"))].copy()
    # jāspēlē komandas pēdējā spēlē (citādi, visticamāk, savainots vai izsēdina) – pickup bez spēlēm neko nedod
    kom_ped = sp.groupby("team")["datums"].max()
    g = g[g["pedeja"] >= g["team"].map(kom_ped)]
    g["TOI_vec"] = vec.groupby("playerId")["toi_m"].mean().reindex(g.index)
    g["TOI_d"] = (g["TOI"] - g["TOI_vec"]).fillna(0)
    # (17.12.2026) pēdējās 5 spēles pret sezonu pirms tām (kā lietotnes ΔTOI)
    sps = sp[sp["playerId"].isin(g.index)].sort_values("datums")
    p5 = sps.groupby("playerId").tail(5)
    pirms5 = sps.drop(p5.index)
    g["TOI_d5"] = (p5.groupby("playerId")["toi_m"].mean() - pirms5.groupby("playerId")["toi_m"].mean()).reindex(g.index).fillna(0)
    # ixG (pēdējās N dienas, visas situācijas)
    mm = m[(m["datums"] >= no) & (m["datums"] <= lidz)]
    g["ixG"] = mm.groupby("metejs")["xg"].sum().reindex(g.index).fillna(0)
    g["iFF"] = mm.groupby("metejs").size().reindex(g.index).fillna(0)                       # neblokētie meginājumi
    g["iHD"] = mm[mm["xg"] >= XG_BISTAMI].groupby("metejs").size().reindex(g.index).fillna(0)  # high-danger (xG ≥ 0.09)
    g["iSC"] = mm[mm["xg"] >= XG_IESPEJA].groupby("metejs").size().reindex(g.index).fillna(0)  # scoring chances (xG ≥ 0.045)
    g["TOI_kopa"] = nesen.groupby("playerId")["toi_m"].sum().reindex(g.index)
    # bloķētie metieni (sezonas/bloketi.csv) → iCF = visi meginājumi = neblokētie + bloķētie
    pb = os.path.join(BASE, "sezonas", "bloketi.csv")
    if os.path.exists(pb):
        bl = _fantasy_csv_kesa(pb)
        bl = bl[(bl["datums"] >= no) & (bl["datums"] <= lidz) & (pd.to_numeric(bl["tuksi"], errors="coerce").fillna(0) == 0)]
        bl["metejs"] = pd.to_numeric(bl["metejs"], errors="coerce")
        g["iBLK"] = bl.groupby("metejs").size().reindex(g.index).fillna(0)
        g["iCF"] = g["iFF"] + g["iBLK"]
    else:
        g["iCF"] = np.nan
    # on-ice 5v5 (sezonas/onice.csv no maiņu datiem): kas notiek, kamēr spēlētājs ir laukumā
    po = os.path.join(BASE, "sezonas", "onice.csv")
    oi_kol = ["TOI5", "CF60_5", "CA60_5", "CFpct_5", "xGF60_5", "xGA60_5", "xGFpct_5", "SCF60_5", "SCA60_5", "HDCF60_5", "HDCA60_5"]
    if os.path.exists(po):
        oi = _fantasy_csv_kesa(po)
        oi = oi[(oi["datums"] >= no) & (oi["datums"] <= lidz) & (oi["sit"] == "5v5")]
        if "SCF" not in oi:                                          # vecs onice.csv (pirms scoring chances)
            oi["SCF"], oi["SCA"] = np.nan, np.nan
        o = oi.groupby("playerId")[["toi", "CF", "CA", "xGF", "xGA", "SCF", "SCA", "HDCF", "HDCA"]].sum(min_count=1)
        o["GP5"] = oi.groupby("playerId")["game_id"].nunique()          # spēles AR maiņu datiem (NHL dažām tos nedod)
        st = (o["toi"] / 60).where(o["toi"] > 0)
        o["TOI5"] = o["toi"] / o["GP5"]
        o["CF60_5"], o["CA60_5"] = o["CF"] / st, o["CA"] / st
        o["xGF60_5"], o["xGA60_5"] = o["xGF"] / st, o["xGA"] / st
        o["HDCF60_5"], o["HDCA60_5"] = o["HDCF"] / st, o["HDCA"] / st
        o["SCF60_5"], o["SCA60_5"] = o["SCF"] / st, o["SCA"] / st
        o["CFpct_5"] = o["CF"] / (o["CF"] + o["CA"]).where(o["CF"] + o["CA"] > 0) * 100
        o["xGFpct_5"] = o["xGF"] / (o["xGF"] + o["xGA"]).where(o["xGF"] + o["xGA"] > 0) * 100
        g = g.join(o[oi_kol])                                             # TOI5 = 5v5 minūtes spēlē
    else:
        for k in oi_kol:
            g[k] = np.nan
    for k, k60 in (("SOG", "SOG60"), ("iFF", "iFF60"), ("iCF", "iCF60"), ("ixG", "ixG60"), ("iSC", "iSC60"), ("iHD", "iHD60")):
        g[k60] = (g[k] / g["TOI_kopa"] * 60).where(g["TOI_kopa"] > 0)
    # punkti vairākumā (vārti + piespēles ar strength == pp)
    if v_pp is None:
        v_pp = fantasy_pp_varti()
    vs = v_pp[v_pp["datums"] <= lidz]
    pp = _pp_punkti(vs[vs["datums"] >= no])
    g["PPP"] = pp.reindex(g.index).fillna(0)
    # visa sezona līdz lidz – formas stabilizēšanai (jaunais modelis: 60 % pēdējās N dienas + 40 % sezona)
    sez = sp.groupby("playerId").agg(GP_s=("game_id", "nunique"), P_s=("points", "sum"), SOG_s=("sog", "sum"), TOI_s=("toi_m", "mean"))
    g = g.join(sez)
    g["ixG_s"] = m[m["datums"] <= lidz].groupby("metejs")["xg"].sum().reindex(g.index).fillna(0)
    g["PPP_s"] = _pp_punkti(vs).reindex(g.index).fillna(0)
    for k in ("P", "SOG", "ixG", "PPP"):
        g[k + "_gp"] = g[k] / g["GP"]
        g[k + "_s_gp"] = g[k + "_s"] / g["GP_s"].where(g["GP_s"] > 0)
    g["G_ixG_gp"] = (g["G"] - g["ixG"]) / g["GP"]                     # "veiksme": vārti virs ixG spēlē
    g["grupa"] = np.where(g["poz"] == "D", "D", "F")
    return g, nesen, mm, no


def fantasy_grafiks(kal):
    """Kalendārs (majas_komanda, viesu_komanda, datums) → {komanda: [(datums, 'MON', pretinieks, 'vs'/'@'), ...]}."""
    grafiks = {}
    for r in kal.itertuples(index=False):
        d = DIENAS_EN[pd.Timestamp(r.datums).weekday()]
        grafiks.setdefault(r.majas_komanda, []).append((r.datums, d, r.viesu_komanda, "vs"))
        grafiks.setdefault(r.viesu_komanda, []).append((r.datums, d, r.majas_komanda, "@"))
    for k in grafiks:
        grafiks[k].sort()
    return grafiks


def fantasy_pretinieki(m, lidz, cfg):
    """Komandu vājums kā pretiniekam (augstāks = vieglāka spēle uzbrucējiem) + vājāko / stiprāko 10 kopas (krāsām).
    Jaunais: 0.5·z(xGA/spēlē) + 0.5·z(ielaistie/spēlē bez tukšajiem vārtiem) – aizsardzība UN vārtsargi. Vecais: tikai xGA/spēlē."""
    kt = komandu_tabula(m[m["datums"] <= lidz])
    gp = kt["GP"].where(kt["GP"] > 0)
    ind = _fz(kt["xGA"] / gp) if cfg.get("pret") is None else 0.5 * _fz(kt["xGA"] / gp) + 0.5 * _fz(kt["GA"] / gp)
    ind = ind.dropna().sort_values(ascending=False)
    return ind, set(ind.index[:10]), set(ind.index[-10:])


def fantasy_grafika_pazimes(g, grafiks, kal, ind, vajas, stipras, spelu_dienas):
    """Nedēļas grafiks katram spēlētājam: sp_nak, vajie, stipras, viegl, pret (Σ pretinieku vājums, ±1.5 spēlei),
    b2b (spēles pret pretinieku, kas iepriekšējā vakarā arī spēlēja). spelu_dienas – {(komanda, 'YYYY-MM-DD')}. → (g, vieglās dienas)"""
    g = g.copy()
    sp_d = kal.groupby("datums").size()
    vieglas = {d_ for d_, n_ in sp_d.items() if n_ <= FANTASY_VIEGLA_DIENA}

    def b2b(o, d_):
        return (o, (pd.Timestamp(d_) - timedelta(days=1)).strftime("%Y-%m-%d")) in spelu_dienas

    def gr(k):
        return grafiks.get(k, [])
    g["sp_nak"] = g["team"].map(lambda k: len(gr(k)))
    g["viegl"] = g["team"].map(lambda k: sum(x[0] in vieglas for x in gr(k)))
    g["vajie"] = g["team"].map(lambda k: sum(o in vajas for _, _, o, _ in gr(k)))
    g["stipras"] = g["team"].map(lambda k: sum(o in stipras for _, _, o, _ in gr(k)))
    g["pret"] = g["team"].map(lambda k: float(sum(np.clip(ind.get(o, 0.0), -1.5, 1.5) for _, _, o, _ in gr(k))))
    g["b2b"] = g["team"].map(lambda k: sum(b2b(o, d_) for d_, _, o, _ in gr(k)))
    return g, vieglas


def fantasy_forma(g, cfg):
    """Forma (z pret visiem spēlētājiem savā grupā – uzbrucēji / aizsargi atsevišķi)."""
    w = cfg["logs"]
    K = cfg.get("maz_k") or 0
    grp = np.where(g["poz"] == "D", "D", "F")

    def mix(k):
        x = g[k + "_gp"]
        s_ = g[k + "_s_gp"].fillna(x)
        if K:                                                        # (17.12.2026) mazas izlases korekcija
            vid = s_.groupby(grp).transform("mean")
            n = g["GP_s"].fillna(g["GP"]).astype(float)
            s_ = (s_ * n + vid * K) / (n + K)
            x = (x * g["GP"] + s_ * K) / (g["GP"] + K)               # arī īsais logs – pret (sarauto) sezonu
        return x if w >= 1 else w * x + (1 - w) * s_
    t = pd.DataFrame({"P": mix("P"), "ixG": mix("ixG"), "SOG": mix("SOG"), "PPP": mix("PPP"), "TOI": g["TOI"],
                      "TOI_d": g["TOI_d"].clip(-4, 4), "TOI_d5": g.get("TOI_d5", pd.Series(0.0, index=g.index)).clip(-4, 4),
                      "veiksme": g["G_ixG_gp"]}, index=g.index)
    out = []
    for _, x in t.groupby(grp):
        f = sum(cfg.get(k, 0) * _fz(x[k]) for k in ("P", "ixG", "SOG", "PPP", "TOI", "TOI_d", "TOI_d5") if cfg.get(k, 0))
        if cfg["veiksme"]:
            f = f - cfg["veiksme"] * _fz(x["veiksme"]).clip(lower=0)
        out.append(f)
    return pd.concat(out).reindex(g.index) if out else pd.Series(np.nan, index=g.index, dtype=float)


def _fantasy_pret(df, cfg):
    return 0.15 * df["vajie"] - 0.15 * df["stipras"] if cfg.get("pret") is None else cfg["pret"] * df["pret"]


def fantasy_score(df, cfg, stream=False):
    """Pickup vērtējums: forma + spēles + pretinieki (+ b2b, vieglās dienas) + ESPN tendence."""
    return (df["forma"] + FANTASY_SPELE * (df["sp_nak"] - 3.5) + _fantasy_pret(df, cfg) + cfg["b2b"] * df["b2b"]
            + (cfg["viegl_stream"] if stream else cfg["viegl"]) * df["viegl"] + 0.10 * _fz(df["delta7"].fillna(0)))


def fantasy_dscore(df, cfg):
    """Drop vērtējums: vāja forma + maz / grūtas spēles + krītošs ESPN %."""
    return (-df["forma"] + FANTASY_SPELE * (3.5 - df["sp_nak"]) - _fantasy_pret(df, cfg) - cfg["b2b"] * df["b2b"]
            - cfg["viegl"] * df["viegl"] - 0.10 * _fz(df["delta7"].fillna(0)))


def fantasy_drop_aizsardziba(nometami, cfg):
    """DROP aizsardzība (jaunais modelis) → {playerId: iemesls}. Neiesakām mest ārā, ja loma nav kritusies (TOI ≥ −1:30) un:
    1) sezonā viens no labākajiem līdzīgi paņemto vidū – P/GP ≥ 75. procentile savā grupā (F/D), ≥ 8 spēles;
    2) metieni UN ixG spēlē pēdējās N dienās joprojām ≥ grupas mediānai – punktu trūkums ir neveiksme, ne kritums."""
    if not cfg.get("drop_aizs") or nometami.empty:
        return {}
    out = {}
    for _, x in nometami.groupby("grupa"):
        ref = x if len(x) >= 8 else nometami
        q_p = ref["P_s_gp"].quantile(0.75)
        med_x, med_s = ref["ixG_gp"].median(), ref["SOG_gp"].median()
        for pid, r in x.iterrows():
            if r["TOI_d"] <= -1.5:
                continue
            if r["GP_s"] >= 8 and r["P_s_gp"] >= q_p:
                out[pid] = f"sezonā {r['P_s_gp']:.2f} P/GP – labāko 25 % vidū šajā grupā"
            elif r["ixG_gp"] >= med_x and r["SOG_gp"] >= med_s:
                out[pid] = f"metieni {r['SOG_gp']:.1f} un ixG {r['ixG_gp']:.2f} spēlē joprojām normā – neveiksme, ne kritums"
    return out


def fantasy_drop_kandidati(nometami, cfg, aizs):
    """DROP kandidāti: forma < 0 (pret visiem savā grupā), nav aizsargāti un (jaunais) dscore > drop_min."""
    k = nometami[(nometami["forma"] < 0) & ~nometami.index.isin(list(aizs))]
    return k if cfg.get("drop_min") is None else k[k["dscore"] > cfg["drop_min"]]


FANTASY_IETEIKUMI = "fantasy_ieteikumi.json"   # video\: kurus spēlētājus fantasy / streameru video ieteica (ADD / STREAM)
FANTASY_NEATKARTOT_DIENAS = 8                  # pēdējās N dienās ieteiktos neiesaka vēlreiz (--atkartot – atļaut); 8 –
                                               # lai arī pirmdien taisīts video redz iepriekšējās svētdienas ieteikumus


def _fantasy_ieteikumu_ieraksti(mape):
    """fantasy_ieteikumi.json + fantasy video .json momentuzņēmumi (arī tiem, kas izveidoti pirms šī saraksta)."""
    ieraksti = []
    p = os.path.join(mape, FANTASY_IETEIKUMI)
    if os.path.exists(p):
        try:
            with open(p, encoding="utf-8") as f:
                ieraksti += json.load(f)
        except (OSError, ValueError):
            pass
    mapes = [x for x in os.listdir(mape) if os.path.isdir(os.path.join(mape, x))] if os.path.isdir(mape) else []
    for m_ in mapes:
        for fn in os.listdir(os.path.join(mape, m_)):
            if not (fn.startswith("fantasy_") and fn.endswith(".json")):
                continue
            try:
                with open(os.path.join(mape, m_, fn), encoding="utf-8") as f:
                    j = json.load(f)
            except (OSError, ValueError):
                continue
            mz = (j.get("momentuzn") or {}) if isinstance(j, dict) else {}
            if isinstance(j, dict) and j.get("veids") == "fantasy" and mz.get("add"):
                ieraksti.append({"datums": str(j.get("izveidots", ""))[:10], "izveidots": str(j.get("izveidots", "")),
                                 "_no_json": True, "veids": "fantasy", "nedela": mz.get("nedela"),
                                 "add": {k: (v or {}).get("vards", "") for k, v in mz["add"].items()}})
    return ieraksti


def fantasy_nesen_ieteikti(mape, atsauce, veids, nedela, dienas=FANTASY_NEATKARTOT_DIENAS):
    """{playerId: 'fantasy 2026-11-22'} – pickups no fantasy / streameru video pēdējās `dienas` dienās pirms `atsauce`.
    Tā paša video atkārtota ģenerēšana (tas pats veids, tā pati nedēļas svētdiena) netiek skaitīta."""
    no = (atsauce - timedelta(days=dienas)).strftime("%Y-%m-%d")
    lidz_ = atsauce.strftime("%Y-%m-%d")
    # viens video nedēļā katram veidam: ja ģenerēts vairākas reizes – skaitās tikai pēdējā versija (publicētā)
    pedejie = {}
    for x in _fantasy_ieteikumu_ieraksti(mape):
        k = (x.get("veids"), str((x.get("nedela") or [None])[-1]))
        sec = (str(x.get("izveidots", "")), not x.get("_no_json"))     # tam pašam brīdim – ieraksts no fantasy_ieteikumi.json
        if k not in pedejie or sec >= pedejie[k][0]:
            pedejie[k] = (sec, x)
    out = {}
    for _, x in pedejie.values():
        d = str(x.get("datums", ""))[:10]
        if not (no <= d <= lidz_):
            continue
        if x.get("veids") == veids and list(x.get("nedela") or [None, None])[-1:] == list(nedela)[-1:]:
            continue                                                  # tas pats video ģenerēts vēlreiz (arī citā dienā)
        for pid, v in (x.get("add") or {}).items():
            try:
                out[int(float(pid))] = f"{x.get('veids')} {d}"
            except (TypeError, ValueError):
                pass
    return out


def fantasy_ar_limitu(df, kol, n):
    """Top n pēc kol, bet ne vairāk kā 1 aizsargs (fantasy līgās vairāk vajag uzbrucējus) un 1 spēlētājs no komandas."""
    out, d_, kom_ = [], 0, set()
    for pid_, r_ in df.sort_values(kol, ascending=False).iterrows():
        if (r_["grupa"] == "D" and d_ >= 1) or r_["team"] in kom_:
            continue
        out.append(pid_)
        d_ += r_["grupa"] == "D"
        kom_.add(r_["team"])
        if len(out) >= n:
            break
    return df.loc[out]


def veids_fantasy(m, a):
    dienas = a.dienas or 14
    sp = pd.read_csv(os.path.join(BASE, "sezonas", "speletaji.csv"), encoding="utf-8-sig", low_memory=False)
    sp["playerId"] = pd.to_numeric(sp["playerId"], errors="coerce")
    sp["toi_m"] = sp["toi"].map(_toi_min)
    if a.lidz:
        sp = sp[sp["datums"] <= a.lidz]
    lidz = sp["datums"].max()
    modelis = getattr(a, "fantasy_modelis", None) or FANTASY_MODELIS
    cfg = FANTASY_MODELI[modelis]
    print(f"FANTASY MODELIS: {modelis}" + {"vecs": " (līdz 20.11.2026 – salīdzināšanai)",
                                            "sezona": " (20.11.2026 1. versija – pretinieki ar vārtsargiem, b2b)"}.get(modelis, ""))
    g, nesen, mm, no = fantasy_pazimes(sp, m, lidz, dienas)
    # nākamās nedēļas grafiks
    stream = a.veids == "streameri"            # nedēļas vidus: spēlētāji atlikušajām šīs nedēļas dienām (līdz svētdienai)
    if stream:
        start = (pd.Timestamp(a.lidz) + timedelta(days=1) if a.lidz else pd.Timestamp.now().normalize())
        beigas = start + timedelta(days=6 - start.weekday())
        a.drop = 0
        if (beigas - start).days + 1 < 3:                              # pk/s/sv – nedēļa jau gandrīz beigusies
            print(f"STREAMERI: līdz svētdienai palikušas tikai {(beigas - start).days + 1} dienas ({dat(start)} – {dat(beigas)}) – "
                  "streameru video ir paredzēts nedēļas vidum (pirmdiena–ceturtdiena, ieteicams trešdien).\n"
                  "  Nākamajai nedēļai:  python ShortsB.py --veids fantasy")
            return None
    else:
        start = nakama_nedela(a, lidz)
        beigas = start + timedelta(days=6)
    pirmdiena = start - timedelta(days=start.weekday())              # kalendāra kolonnas vienmēr P–Sv
    NAK_LAB = "THIS WEEK" if stream else "NEXT WEEK"
    kal = pd.read_csv(os.path.join(BASE, "sezonas", "nhl_kalendars.csv"), encoding="utf-8-sig")
    kal = kal[(kal["datums"] >= start.strftime("%Y-%m-%d")) & (kal["datums"] <= beigas.strftime("%Y-%m-%d"))]
    # nedēļas daļa, kas jau aizvadīta (piem. --nedela pagātnē), – no sezonas/speles.csv
    sg_vis = pd.read_csv(os.path.join(BASE, "sezonas", "speles.csv"), encoding="utf-8-sig", low_memory=False)
    sg_ = sg_vis[(sg_vis["datums"] >= start.strftime("%Y-%m-%d")) & (sg_vis["datums"] <= beigas.strftime("%Y-%m-%d"))]
    sg_ = sg_[~sg_["game_id"].isin(kal["game_id"])].rename(columns={"home_team": "majas_komanda", "away_team": "viesu_komanda"})
    kal = pd.concat([kal, sg_[["game_id", "datums", "majas_komanda", "viesu_komanda"]]], ignore_index=True)
    if kal.empty:
        print(f"Kalendārā nav spēļu nedēļai {start:%Y-%m-%d} – {beigas:%Y-%m-%d}.")
        return None
    grafiks = fantasy_grafiks(kal)
    # pretinieki: vājums (jaunais – aizsardzība + vārtsargi, nepārtraukti; vecais – top/bottom 10 pēc xGA spēlē)
    pret_ind, vajas, stipras = fantasy_pretinieki(m, lidz, cfg)
    # b2b: visas zināmās spēles (sezona + kalendārs) – vai pretinieks spēlēja iepriekšējā vakarā
    _sv = sg_vis[["datums", "home_team", "away_team"]].rename(columns={"home_team": "majas_komanda", "away_team": "viesu_komanda"})
    spelu_dienas = {(k_, d_) for x_ in (_sv, kal) for d_, h_, v_ in zip(x_["datums"], x_["majas_komanda"], x_["viesu_komanda"])
                    for k_ in (h_, v_)}
    g, vieglas = fantasy_grafika_pazimes(g, grafiks, kal, pret_ind, vajas, stipras, spelu_dienas)  # vieglās dienas – ≤ 7 NHL spēles
    g = g[g["sp_nak"] >= 1]
    # ESPN % rostered
    e, e_dat = espn_dati()
    if e is not None:
        g = g.join(e[["rostered", "delta7", "trauma"] + (["espn_id"] if "espn_id" in e else [])], how="left")
        rost_txt = f"under {a.max_rostered:.0f}% rostered on ESPN"
    else:
        print("BRĪDINĀJUMS: nav sezonas/fantasy_espn.csv (palaid python fantasy_espn.py) – izslēdzu sezonas top 60 pēc punktiem; drop netiek rādīti.")
        g["rostered"], g["delta7"], g["trauma"] = np.nan, np.nan, ""
        rost_txt = "outside the top 60 scorers"
    g["trauma"] = g["trauma"].fillna("")
    # traumas (ESPN): OUT / INJURY_RESERVE / DAY_TO_DAY – ne pickup, ne drop (video rāda tikai veselus spēlētājus)
    izslegti = []
    for pid_, r_ in g[g["trauma"].isin(["OUT", "INJURY_RESERVE", "DAY_TO_DAY"])].iterrows():
        izslegti.append(f"{r_['vards']} ({r_['team']}) – ESPN: {r_['trauma']}")
    # ar roku: --izslegt "Olofsson, Eklund"
    if a.izslegt:
        for v_ in [x.strip().lower() for x in a.izslegt.split(",") if x.strip()]:
            atr = g[g["vards"].str.lower().str.contains(v_, regex=False)]
            for pid_, r_ in atr.iterrows():
                izslegti.append(f"{r_['vards']} ({r_['team']}) – izslēgts ar --izslegt")
            g.loc[atr.index, "trauma"] = "IZSLEGTS"
            if atr.empty:
                print(f"  --izslegt: '{v_}' neatbilst nevienam kandidātam (pārbaudi rakstību)")

    # forma tiek vērtēta pret VISIEM spēlētājiem (ne tikai brīvajiem), aizsargi – atsevišķi no uzbrucējiem
    g["forma"] = fantasy_forma(g, cfg)
    if e is not None:
        brivi = g[g["rostered"].notna() & (g["rostered"] <= a.max_rostered) & (g["trauma"].isin(["", "ACTIVE"]))].copy()
        nometami = g[g["rostered"].notna() & (g["rostered"] >= a.drop_min_rostered) & (g["rostered"] <= a.drop_max_rostered)
                     & (~g["trauma"].isin(["OUT", "INJURY_RESERVE", "DAY_TO_DAY", "IZSLEGTS"]))].copy()
    else:
        top = sp.groupby("playerId")["points"].sum().sort_values(ascending=False).index[:60]
        brivi, nometami = g[~g.index.isin(top) & (g["trauma"] != "IZSLEGTS")].copy(), g.iloc[0:0].copy()
    # neatkārtot: pickups no fantasy / streameru video pēdējās 8 dienās (svētdienas ADD nav jāiesaka vēlreiz trešdienas streameros)
    atsauce = pd.Timestamp(a.lidz) + timedelta(days=1) if a.lidz else pd.Timestamp.now().normalize()   # "šodiena" (ar --lidz – nākamā diena)
    if not getattr(a, "atkartot", False):
        jau = fantasy_nesen_ieteikti(a.mape, atsauce, a.veids, [start.strftime("%Y-%m-%d"), beigas.strftime("%Y-%m-%d")])
        atk = [p_ for p_ in brivi.index if p_ in jau]
        for p_ in atk:
            print(f"  NEATKĀRTOJAM: {brivi.loc[p_, 'vards']} ({brivi.loc[p_, 'team']}) – jau ieteikts ({jau[p_]}); atļaut: --atkartot")
        brivi = brivi.drop(atk)
    if stream and cfg.get("stream_min_sp"):                          # streamerim ar 1 spēli līdz svētdienai nav jēgas
        min_sp = max(2, max((len(v_) for v_ in grafiks.values()), default=0) - 1)
        if (brivi["sp_nak"] >= min_sp).sum() >= a.top:
            print(f"STREAMERI: tikai spēlētāji ar ≥ {min_sp} spēlēm līdz svētdienai "
                  f"({int((brivi['sp_nak'] < min_sp).sum())} ar mazāk spēļu izlaisti)")
            brivi = brivi[brivi["sp_nak"] >= min_sp]
    if len(brivi) < a.top:
        return None
    # spēļu skaits joprojām svarīgākais (0.40 par spēli); pretinieki, b2b, vieglās dienas – fantasy_score()
    brivi["score"] = fantasy_score(brivi, cfg, stream)
    ar_limitu = fantasy_ar_limitu
    izv = ar_limitu(brivi, "score", a.top)
    # drop: daudzās līgās paņemts, bet vāja forma un/vai mazs/grūts nākamās nedēļas grafiks
    cfg_d = fantasy_drop_cfg(cfg)                                    # "jauns": DROP – forma ar sezonu
    if cfg_d is not cfg:
        nometami["forma"] = fantasy_forma(g, cfg_d).reindex(nometami.index)
    nometami["dscore"] = fantasy_dscore(nometami, cfg_d)
    # DROP aizsardzība (jaunais modelis): sezonā labs spēlētājs ar nelielu kritumu / metieni un ixG joprojām normā – neiesakām
    aizs = fantasy_drop_aizsardziba(nometami, cfg_d)
    if a.drop > 0:
        drop = ar_limitu(fantasy_drop_kandidati(nometami, cfg_d, aizs), "dscore", a.drop)
        for pid_, r_ in ar_limitu(nometami[nometami["forma"] < 0], "dscore", a.drop + 2).iterrows():
            if pid_ in aizs:
                print(f"  DROP aizsardzība: {r_['vards']} ({r_['team']}) netiek ieteikts – {aizs[pid_]}")
            elif pid_ not in drop.index and cfg_d.get("drop_min") is not None and r_["dscore"] <= cfg_d["drop_min"]:
                print(f"  DROP: {r_['vards']} ({r_['team']}) netiek ieteikts – forma vāja, bet {int(r_['sp_nak'])} spēles / "
                      f"pretinieki nākamnedēļ to atsver")
        if len(drop) < a.drop:
            print(f"  DROP: pārliecinošu kandidātu {len(drop)} (prasīti {a.drop}) – video rāda tikai tos")
    else:
        drop = nometami.iloc[0:0]
    drop_veids = {pid_: ("BENCH" if r_["forma"] > -0.4 and r_["sp_nak"] <= 2 else "DROP") for pid_, r_ in drop.iterrows()}

    lidz_ts = pd.Timestamp(lidz)

    def iemesls(r):
        if r["TOI_d"] >= 1.5:
            return f"Bigger role: +{_mmss(r['TOI_d'])} ice time per game"
        grp = g[g["grupa"] == r["grupa"]]
        if r["ixG60"] >= grp["ixG60"].quantile(0.85) and r["TOI"] <= grp["TOI"].median():
            return f"Elite chances in limited minutes: {r['ixG60']:.2f} ixG/60 at {_mmss(r['TOI'])} a night"
        if np.isfinite(r.get("xGFpct_5", np.nan)) and r["xGFpct_5"] >= 60 and r["TOI5"] >= 8:
            return f"His line dominates: {r['xGFpct_5']:.0f}% of 5v5 expected goals"
        if r["PPP"] >= 2:
            return f"Power-play role: {int(r['PPP'])} PP points in {int(r['GP'])} games"
        if r["ixG_gp"] >= g["ixG_gp"].quantile(0.8):
            return f"Real chances: {r['ixG_gp']:.2f} expected goals per game"
        if r["sp_nak"] >= 4:
            return f"{int(r['sp_nak'])} games next week" + (f", {int(r['vajie'])} vs weak defenses" if r["vajie"] else "")
        if r.get("b2b", 0) >= 2 and cfg["b2b"]:
            return f"Tired opponents: {int(r['b2b'])} games vs teams on a back-to-back"
        return f"{r['SOG_gp']:.1f} shots per game – volume drives fantasy points"

    def iemesls_drop(r):
        dalas = []
        if r["TOI_d"] <= -1.5:
            dalas.append(f"−{_mmss(r['TOI_d'])} ice time per game")
        if r["P"] == 0:
            dalas.append(f"no points in {int(r['GP'])} games")
        elif r["P_gp"] < 0.35:
            dalas.append(f"{int(r['P'])} point{'' if r['P'] == 1 else 's'} in {int(r['GP'])} games")
        if r["poz"] != "D" and r["ixG_gp"] <= g.loc[g["grupa"] == "F", "ixG_gp"].quantile(0.3):
            dalas.append(f"only {r['ixG_gp']:.2f} xG per game")
        if r["sp_nak"] <= 2:
            dalas.append(f"only {int(r['sp_nak'])} game{'' if r['sp_nak'] == 1 else 's'} {'left this week' if stream else 'next week'}")
        elif r["stipras"] >= 2:
            dalas.append(f"{int(r['stipras'])} tough matchups next week")
        t_ = ", ".join(dalas[:2]) or "cold form and a tough week ahead"
        return t_[0].upper() + t_[1:]

    poz_nos = {"C": "Center", "L": "Left wing", "R": "Right wing", "D": "Defense"}

    def pretinieku_txt(r):
        v_, s_ = int(r["vajie"]), int(r["stipras"])
        # krāsaini punkti katram pretiniekam (zaļš – vāja aizsardzība, pelēks – vidēja, sarkans – stipra), kā leģendā
        return "dots:" + "".join("s" if o in vajas else ("t" if o in stipras else "a") for _, _, o, _ in grafiks.get(r["team"], []))

    # ---- dati jaunajam kartītes izskatam (ShortsB): pēdējās 5 spēles, procentiles, ESPN tendence, nedēļas kalendārs
    _ped = nesen.sort_values("datums").groupby("playerId")
    _p5 = _ped["points"].apply(lambda x: [int(v) for v in x.tail(5)])
    _s5 = _ped["sog"].apply(lambda x: [int(v) for v in x.tail(5)])
    _r_vest = {}
    _pv = os.path.join(BASE, "sezonas", "fantasy_espn_vesture.csv")
    if os.path.exists(_pv) and e is not None:
        _v = pd.read_csv(_pv).sort_values("datums")
        for eid_, gr_ in _v.groupby("espn_id"):
            _r_vest[int(eid_)] = list(zip(gr_["datums"], gr_["rostered"]))

    def _kartas(n):
        return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"

    def viz_dati(r, veids="ADD"):
        pid = r.name
        grp = g[g["grupa"] == r["grupa"]]
        cand = []
        for kol, lab, fmt in (("iHD60", "HD CHANCES / 60", "{:.1f}"), ("ixG60", "ixG / 60", "{:.2f}"), ("SOG60", "SHOTS / 60", "{:.1f}")):
            v_ = r.get(kol, np.nan)
            if np.isfinite(v_):
                cand.append(((grp[kol] < v_).mean() * 100, kol, lab, fmt.format(v_)))
        # pickup – spēlētāja stiprākais rādītājs; drop / bench – vājākais (lai kartīte atbilst ieteikumam)
        izv_ = (min if veids in ("DROP", "BENCH") else max)
        pct, kol, lab, val = izv_(cand) if cand else (np.nan, "ixG60", "ixG / 60", f"{r['ixG60']:.2f}")
        sub = f"ixG/60 {r['ixG60']:.2f}" if kol != "ixG60" else f"HD {r['iHD60']:.1f}/60"
        rv = []
        eid = r.get("espn_id", np.nan)
        if eid == eid and eid is not None:
            rv = [(d_, float(x_)) for d_, x_ in _r_vest.get(int(eid), [])][-5:]
            if np.isfinite(r["rostered"]) and (not rv or rv[-1][0] < e_dat):
                rv = (rv + [(e_dat, float(r["rostered"]))])[-5:]
        ned = []
        for j in range(7):
            dd = (pirmdiena + timedelta(days=j)).strftime("%Y-%m-%d")
            sp_ = [x for x in grafiks.get(r["team"], []) if x[0] == dd]
            if sp_:
                _, _, o, kur = sp_[0]
                kr = ZALS if o in vajas else (SARKANS if o in stipras else NEITRALS)
                ned.append({"o": f"{'' if kur == 'vs' else '@'}{o}", "kr": kr, "pag": dd < start.strftime("%Y-%m-%d")})
            else:
                ned.append({"o": "", "kr": None, "pag": dd < start.strftime("%Y-%m-%d")})
        return {"p5": _p5.get(pid, []), "s5": _s5.get(pid, []),
                "hd": {"lab": lab, "val": val, "pct": None if not np.isfinite(pct) else int(round(pct)),
                       "pct_txt": "" if not np.isfinite(pct) else f"{_kartas(int(round(pct)))} pct {'D' if r['grupa'] == 'D' else 'F'}", "sub": sub},
                "toi_vec": None if not np.isfinite(r["TOI_vec"]) else float(r["TOI_vec"]), "toi": float(r["TOI"]), "dienas": dienas,
                "ppp": int(r["PPP"]), "pts": int(r["P"]), "ga": f"{int(r['G'])}G {int(r['A'])}A",
                "sog_gp": f"{r['SOG_gp']:.1f}", "sog60": f"{r['SOG60']:.1f}/60",
                "rost": None if not np.isfinite(r["rostered"]) else float(r["rostered"]),
                "rost_vest": [(dat(pd.Timestamp(d_)) if i == 0 else str(pd.Timestamp(d_).day), x_) for i, (d_, x_) in enumerate(rv)],
                "ned": ned, "ned_lab": f"{NAK_LAB}  ·  {int(r['sp_nak'])} GP", "sp_nak": int(r["sp_nak"]),
                "poz": {"C": "C", "L": "LW", "R": "RW", "D": "D"}.get(str(r["poz"]), str(r["poz"]))}

    def _viz_drosi(r, veids):
        try:
            return viz_dati(r, veids)
        except Exception as ex:                                       # noqa: BLE001
            print(f"  (jaunā izskata dati {r['vards']}: {type(ex).__name__} – izlaisti)")
            return None

    def karte(nr, r, veids):
        vv = str(r["vards"]).split(" ", 1)
        rost = "" if not np.isfinite(r["rostered"]) else f"{r['rostered']:.0f}% ROSTERED (ESPN)"
        delta = r["delta7"]
        d_txt = "" if not np.isfinite(delta) or abs(delta) < 0.5 else (f"▲ {delta:.1f}% this week" if delta > 0 else f"▼ {abs(delta):.1f}% this week")
        toi_sub = "" if abs(r["TOI_d"]) < 0.5 else (("▲ " if r["TOI_d"] > 0 else "▼ ") + _mmss(r["TOI_d"]))
        pretinieki = []
        for _, d, o, kur in grafiks.get(r["team"], []):
            kr = ZALS if o in vajas else (SARKANS if o in stipras else NEITRALS)
            pretinieki.append((d, f"{'' if kur == 'vs' else '@'}{o}", kr))
        akc = {"ADD": ZALS, "STREAM": DZELTENS, "DROP": SARKANS, "BENCH": (249, 115, 22)}[veids]
        virs = f"PICKUP #{nr}" if veids in ("ADD", "STREAM") else f"DROP CANDIDATE #{nr}"
        return {
            "tips": "fantasy", "nr": nr, "akc": akc, "augsa": virs + (f"  ·  {rost}" if rost else ""),
            "v1": vv[0] if len(vv) > 1 else "", "v2": vv[-1], "badge": str(r["team"]), "bkr": kkrasa(r["team"]),
            "info": f"{poz_nos.get(str(r['poz']), str(r['poz']))}  ·  last {dienas} days: {int(r['GP'])} GP" + (f"  ·  {d_txt}" if d_txt else ""),
            "flizes": [("PTS", f"{int(r['P'])}", f"{int(r['G'])}G {int(r['A'])}A"),
                       ("SOG / GP", f"{r['SOG_gp']:.1f}", f"{r['SOG60']:.1f}/60"),
                       ("ixG/60", f"{r['ixG60']:.2f}", f"HD {r['iHD60']:.1f}"),
                       ("TOI / GP", _mmss(r["TOI"]), toi_sub),
                       ("PP PTS", f"{int(r['PPP'])}", ""),
                       (NAK_LAB, f"{int(r['sp_nak'])} GP", pretinieku_txt(r))],
            "pretinieki": pretinieki, "liels": veids, "grafika_virs": "REST OF WEEK" if stream else "NEXT WEEK",
            "apaksa": iemesls(r) if veids in ("ADD", "STREAM") else iemesls_drop(r), "viz": _viz_drosi(r, veids)}

    def grafika_runa(r):
        """Balsij: ja VISAS nākamās nedēļas spēles ir pret vāju (vai visas pret stipru) aizsardzību – pasaka to."""
        n_ = int(r["sp_nak"])
        if n_ < 2:
            return ""
        visas = {2: "Both games", 3: "All three games", 4: "All four games", 5: "All five games"}.get(n_, f"All {n_} games")
        if int(r["vajie"]) == n_:
            return f" {visas} against weak defenses."
        if int(r["stipras"]) == n_:
            return f" But {visas.lower()} against tough defenses." if r.name in izv.index else f" {visas} against tough defenses."
        return ""

    kartes = []
    maxg = max((len(v) for v in grafiks.values()), default=0)
    if stream:
        cetri = sorted([k for k, v in grafiks.items() if len(v) == maxg])
        divi = sorted([k for k, v in grafiks.items() if len(v) <= max(0, maxg - 2)])
    else:
        cetri = sorted([k for k, v in grafiks.items() if len(v) >= 4])
        divi = sorted([k for k, v in grafiks.items() if len(v) <= 2])
    sp_dienā = kal.groupby("datums").size()
    dienu_n = [int(sp_dienā.get((pirmdiena + timedelta(days=j)).strftime("%Y-%m-%d"), 0)) for j in range(7)]
    dienas_idx = {k: sorted({(pd.Timestamp(x[0]) - pirmdiena).days for x in v}) for k, v in grafiks.items()}
    kartes.append({"tips": "grafiks", "cetri": cetri, "divi": divi,
                   "nedela": f"{dat(start).upper()} – {dat(beigas).upper()}",
                   **({"pill": "REST OF THE WEEK", "apaksa_txt": f"MOST GAMES BEFORE SUNDAY: {maxg}",
                       "birka1": f"{maxg} GAMES · STREAM THEIR PLAYERS", "birka2": f"ONLY {max(0, maxg - 2)} GAME{'' if maxg - 2 == 1 else 'S'} · SKIP",
                       "virs1": "TARGET", "virs2": "AVOID"} if stream else {}),
                   "dienu_n": dienu_n, "dienas_idx": dienas_idx})
    n_drop = len(drop)
    n_add = len(izv)
    vardiem = {1: "One", 2: "Two", 3: "Three", 4: "Four", 5: "Five"}
    if stream:
        k_ = len(cetri)
        runa = [reta_frase(STREAM_IEVADS, veids="streameri", n=2).format(N=vardiem.get(n_add, n_add), rost=rost_txt),
                reta_frase(STREAM_GRAFIKS, veids="streameri", n=2).format(
                    k=k_, teams="team" if k_ == 1 else "teams", plays="plays" if k_ == 1 else "play",
                    has="has" if k_ == 1 else "have", g=maxg)]
    else:
        _ie = reta_frase(FANTASY_IEVADS, veids="fantasy", n=2)[0 if n_drop else 1]
        _gr = reta_frase(FANTASY_GRAFIKS, veids="fantasy", n=1)[0 if divi else 1]
        runa = [_ie.format(N=vardiem.get(n_add, n_add), n=str(vardiem.get(n_add, n_add)).lower(), rost=rost_txt,
                           pickups="pickup" if n_add == 1 else "pickups", adds="add" if n_add == 1 else "adds",
                           D=str(vardiem.get(n_drop, n_drop)).lower(), players="player" if n_drop == 1 else "players",
                           drops="drop" if n_drop == 1 else "drops"),
                _gr.format(k=len(cetri), d=len(divi))]
    add_veids = {}
    F = Frazes()
    fr_add, fr_drop = [], []
    for nr, (pid, r) in enumerate(izv.iterrows(), 1):
        veids = "STREAM" if stream else "ADD"            # sestdienas video – ADD; STREAM – tikai trešdienas streameru video
        add_veids[pid] = veids
        kartes.append(karte(nr, r, veids))
        _rv = (kartes[-1].get("viz") or {}).get("rost_vest") or []
        _rd = (_rv[-1][1] - _rv[0][1]) if len(_rv) >= 2 else 0
        ros = "" if not np.isfinite(r["rostered"]) else \
            " " + rost_teikums(float(r["rostered"]), 1 if _rd >= 0.5 else (-1 if _rd <= -0.5 else 0),
                               "streameri" if stream else "fantasy")    # nejaušs variants (aug / krīt / līdzīgi)
        fr_add.append(F("f_stream" if veids == "STREAM" else "f_add",
                        (["sched4"] if r["sp_nak"] >= 4 else []) + (["sched"] if r["sp_nak"] >= max(3, maxg) else [])))
        runa.append(f"{r['vards']}, {kom_nos(r['team'])}. {int(r['P'])} points in his last {int(r['GP'])} games, "
                    f"{r['SOG_gp']:.1f} shots a game, and {int(r['sp_nak'])} game{'' if r['sp_nak'] == 1 else 's'} "
                    f"{'left this week' if stream else 'next week'}.{grafika_runa(r)}{ros} " + fr_add[-1])
        kartes[-1]["_zim_frase"] = fr_add[-1]                         # zīmogs krīt, kad balss sāk šo frāzi
    if stream and n_add > 1:                                          # streameri: #3 → #1 (kā citos video; noslēpuma #1 – pēdējais)
        kartes[-n_add:] = kartes[-n_add:][::-1]
        runa[-n_add:] = runa[-n_add:][::-1]
    for nr, (pid, r) in enumerate(drop.iterrows(), 1):
        veids = drop_veids[pid]
        kartes.append(karte(nr, r, veids))
        sakums = reta_frase(FANTASY_DROP_SAK["vairaki" if n_drop > 1 else "viens"], veids="fantasy", n=1).format(
            D=str(vardiem.get(n_drop, n_drop)).lower()) if nr == 1 else ""
        fr_drop.append(F("f_bench" if veids == "BENCH" else "f_drop"))
        ie_ = iemesls_drop(r)
        runa.append(f"{sakums}{r['vards']}, {kom_nos(r['team'])}. Rostered in {r['rostered']:.0f} percent of leagues, but "
                    f"{ie_[0].lower() + ie_[1:]}.{'' if 'tough' in ie_ else grafika_runa(r)} " + fr_drop[-1])
        kartes[-1]["_zim_frase"] = fr_drop[-1]
    if not stream and n_add > 1:                                      # fantasy: #3 → #2 → (drop) → #1 pēdējais (noslēpuma #1)
        ka, kd = kartes[-(n_add + n_drop):-n_drop or None], kartes[len(kartes) - n_drop:] if n_drop else []
        ra, rd = runa[-(n_add + n_drop):len(runa) - n_drop], runa[len(runa) - n_drop:] if n_drop else []
        jaunas_k = ka[1:][::-1] + kd + ka[:1]
        jaunas_r = ra[1:][::-1] + rd + ra[:1]
        jaunas_r[-2] = jaunas_r[-2].rstrip() + " " + reta_frase(FANTASY_PEDEJAIS, veids="fantasy", n=2)
        kartes[-(n_add + n_drop):] = jaunas_k
        runa[-(n_add + n_drop):] = jaunas_r

    def fa_vk(pid, r, virs, frase, kr):
        ros_ = f"rostered {r['rostered']:.0f}%  ·  " if np.isfinite(r["rostered"]) else ""
        return vk(virs, f"{r['vards']}  ·  {r['team']}",
                  [("PTS / GP", f"{r['P'] / max(1, r['GP']):.2f}"), (NAK_LAB, f"{int(r['sp_nak'])} GP")],
                  f"{ros_}{r['SOG_gp']:.1f} shots a game", frase, kr, vizu="rink", badge=str(r["team"]),
                  bkr=kkrasa(r["team"]), punkti=ripas_punkti(mm[mm["metejs"] == pid]))
    verdikts = [fa_vk(izv.index[0], izv.iloc[0], f"THE TOP {add_veids[izv.index[0]]}", fr_add[0], ZALS)]
    if n_drop:
        verdikts.append(fa_vk(drop.index[0], drop.iloc[0], f"THE {drop_veids[drop.index[0]]}", fr_drop[0], SARKANS))
    elif n_add > 1:
        verdikts.append(fa_vk(izv.index[1], izv.iloc[1], f"ALSO {add_veids[izv.index[1]]}", fr_add[1], ZALS))
    if stream:
        verdikts.append(vk("THE SCHEDULE", f"{dat(start).upper()} – {dat(beigas).upper()}",
                           [(f"{maxg}-GAME TEAMS", f"{len(cetri)}"), ("LIGHT DAYS", f"{len(vieglas)}")],
                           f"{maxg} game{'' if maxg == 1 else 's'}: " + " · ".join(cetri[:6]) + (f" +{len(cetri) - 6}" if len(cetri) > 6 else ""),
                           reta_frase([x for x in GRAFIKA_BIRKAS if x + "." not in fr_add] or GRAFIKA_BIRKAS, veids="streameri", n=1),
                           DZELTENS, vizu="skaitlis",
                           liels=f"{len(cetri)}×{maxg}"))
    else:
        verdikts.append(vk("THE SCHEDULE", f"WEEK OF {dat(start).upper()} – {dat(beigas).upper()}",
                           [("4-GAME TEAMS", f"{len(cetri)}"), ("2-GAME TEAMS", f"{len(divi)}")],
                           ("4 games: " + " · ".join(cetri[:6]) + (f" +{len(cetri) - 6}" if len(cetri) > 6 else "")) if cetri
                           else "No team plays four games",
                           reta_frase([x for x in GRAFIKA_BIRKAS if x + "." not in fr_add] or GRAFIKA_BIRKAS, veids="fantasy", n=1), DZELTENS, vizu="skaitlis", liels=f"{len(cetri)}×4"))
    runa.append(reta_frase(FANTASY_BEIGAS, a.mape, a.veids))
    zimogs = f"STATS THROUGH {dat(lidz_ts, True).upper()}" + (f"  ·  ESPN ROSTERED % {dat(e_dat).upper()}" if e is not None else "")
    # pagājušās nedēļas un sezonas rezultāts (no fantasy atskatiem)
    rezultats_txt = ""
    rez = fantasy_rezultati(a.mape)
    if rez:
        pd_ = rez[-1]
        H, T = sum(x["trapijumi"] for x in rez), sum(x["kopa"] for x in rez)
        rezultats_txt = f"Last week: {pd_['trapijumi']}/{pd_['kopa']}  ·  Season: {H}/{T} ({H / max(T, 1) * 100:.0f}%)"
        if not stream:
            runa[0] += f" Last week our picks went {pd_['trapijumi']} for {pd_['kopa']}."
    legenda = ([("STREAM  →  use him, then move on", DZELTENS, MELNS)] if stream else
               [("ADD  →  pick him up", ZALS, MELNS)])
    if n_drop:
        legenda.append(("DROP / BENCH  →  cut or sit", SARKANS, BALTS))
    saraksts = [f"ADD {r['vards']} ({r['team']}): {int(r['P'])} P in {int(r['GP'])} GP, {r['SOG60']:.1f} Shots/60, "
                f"{r['ixG60']:.2f} ixG/60, {_mmss(r['TOI'])} TOI/GP, {int(r['sp_nak'])} game{'' if r['sp_nak'] == 1 else 's'} "
                f"{'left this week' if stream else 'next week'}"
                + ("" if not np.isfinite(r["rostered"]) else f", {r['rostered']:.1f}% rostered") for _, r in izv.iterrows()]
    saraksts += [f"{drop_veids[pid_]} {r['vards']} ({r['team']}): {r['rostered']:.0f}% rostered – {iemesls_drop(r)}" for pid_, r in drop.iterrows()]
    # āķis (ShortsB jaunais izskats): #1 izvēles spilgtākais fakts – punkti / spēles / metieni pēdējās 5 spēlēs
    _k1 = next((c for c in kartes if c.get("tips") == "fantasy" and c.get("nr") == 1 and c.get("liels") in ("ADD", "STREAM")), None)
    _hv = _k1["viz"] if _k1 and _k1.get("viz") else None              # #1 kartīte (streameriem tā ir pēdējā)
    aki_f, aki_runa = None, ""
    def _aki():
        aki_f, aki_runa = None, ""
        if not _hv:
            return aki_f, aki_runa
        _h = izv.iloc[0]
        _n = len(_hv["p5"])
        _p5, _s5 = sum(_hv["p5"]), sum(_hv["s5"])
        _dn = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
        if _p5 >= 4:
            aki_f = {"liels": f"{_p5} POINTS", "apli": [f"+{x}" if x else "0" for x in _hv["p5"]],
                     "izcelt": [i for i, x in enumerate(_hv["p5"]) if x == max(_hv["p5"]) and x > 0], "zem": f"IN HIS LAST {_n} GAMES"}
            aki_runa = f"{_p5} points in his last {_n} games. And he's still on waivers."
        elif int(_h["sp_nak"]) >= 4:
            aki_f = {"liels": f"{int(_h['sp_nak'])} GAMES", "apli": [_dn[j][:1] for j, x in enumerate(_hv["ned"]) if x["o"] and not x["pag"]],
                     "izcelt": [], "zem": "LEFT THIS WEEK" if stream else "NEXT WEEK"}
            aki_runa = f"{int(_h['sp_nak'])} games {'left this week' if stream else 'next week'}. And he's still on waivers."
        else:
            aki_f = {"liels": f"{_s5} SHOTS", "apli": [str(x) for x in _hv["s5"]],
                     "izcelt": [i for i, x in enumerate(_hv["s5"]) if x == max(_hv["s5"])], "zem": f"IN HIS LAST {_n} GAMES"}
            aki_runa = f"{_s5} shots in his last {_n} games. And he's still on waivers."
        aki_f.update({"josla": "...AND HE'S STILL ON WAIVERS", "vards": str(_h["vards"]).split(" ", 1)[-1].upper(),
                      "kom": str(_h["team"]), "tag": "NHL  ·  FANTASY STREAMERS" if stream else "NHL  ·  FANTASY WAIVER WIRE"})
        return aki_f, aki_runa
    try:
        aki_f, aki_runa = _aki()
    except Exception as ex:                                           # noqa: BLE001
        print(f"  (jaunā āķa dati: {type(ex).__name__} – izlaisti)")
        aki_f, aki_runa = None, ""
    rez_ = {
        "aki_f": aki_f, "aki_runa": aki_runa,
        "intro": {"tag": "NHL  ·  FANTASY WAIVER WIRE", "rindas": [(f"{n_add} PICKUP{'' if n_add == 1 else 'S'}", BALTS), (f"+ {n_drop} DROP{'' if n_drop == 1 else 'S'}" if n_drop else "FOR NEXT", BALTS),
                                                                  ("NEXT WEEK" if n_drop else "WEEK", DZELTENS)],
                  "apaksa": [f"Week of {dat(start)} – {dat(beigas, True)}", "Pickups " + rost_txt] + ([rezultats_txt] if rezultats_txt else []),
                  "legenda": legenda},
        "kartes": kartes,
        "outro": {"rindas": [("GRAB THEM", BALTS), ("BEFORE THEY'RE GONE.", DZELTENS)],
                  "info": ["Rostered % from ESPN  ·  stats from NHL", "Green = soft matchup (high xG against)" if cfg.get("pret") is None else "Green = soft matchup (high xG & goals against)"],
                  "komentars": jautajums("streameri" if stream else "fantasy"), "verdikts": verdikts},
        "zimogs": zimogs, "runa": runa, "lidz": lidz, "periods": f"{dat(no)} – {dat(lidz, True)}; week of {dat(start)} – {dat(beigas, True)}",
        "thumb": {"tag": "NHL  ·  FANTASY WAIVER WIRE", "hook": [f"{n_add} PICKUP{'' if n_add == 1 else 'S'}", f"+ {n_drop} DROP{'' if n_drop == 1 else 'S'}" if n_drop else "NEXT WEEK"],
                  "vards": str(izv.iloc[0]["vards"]).split(" ")[-1], "badge": str(izv.iloc[0]["team"]),
                  "skaitlis": (f"{izv.iloc[0]['rostered']:.0f}%" if np.isfinite(izv.iloc[0]["rostered"]) else f"{int(izv.iloc[0]['P'])} PTS"),
                  "kr": ZALS, "apaksa": ("rostered on ESPN" if np.isfinite(izv.iloc[0]["rostered"]) else f"in {int(izv.iloc[0]['GP'])} games"),
                  "datums": None, "nedela": f"WEEK OF {dat(start).upper()}"},
        "virsraksts": f"{n_add} fantasy hockey pickup{'' if n_add == 1 else 's'}" + (f" & {n_drop} drop{'' if n_drop == 1 else 's'}" if n_drop else "") + f" for next week – {izv.iloc[0]['vards']} is a must-add 🏒",
        "saraksts": saraksts,
        "apraksts": f"Fantasy hockey waiver wire for the week of {dat(start)} – {dat(beigas, True)}.",
        "nosaukums": f"fantasy_{start:%Y-%m-%d}",
        "csv": fantasy_csv(g, brivi, nometami, a),
        "parbaudei": ([f"  PICK  {r_['vards']} ({r_['team']})" + (f" – ESPN: {r_['trauma']}" if r_['trauma'] not in ('', 'ACTIVE') else "")
                       for _, r_ in izv.iterrows()]
                      + [f"  {drop_veids[p_]:<5} {r_['vards']} ({r_['team']})" + (f" – ESPN: {r_['trauma']}" if r_['trauma'] not in ('', 'ACTIVE') else "")
                         for p_, r_ in drop.iterrows()]
                      + ([f"  Izlaisti – ne pick, ne drop (trauma / ar roku): {len(izslegti)}"] + [f"    {x}" for x in izslegti[:12]] if izslegti else [])),
        "momentuzn": {"nedela": [start.strftime("%Y-%m-%d"), beigas.strftime("%Y-%m-%d")], "max_rostered": a.max_rostered,
                      "modelis": modelis,
                      "drop_rostered": [a.drop_min_rostered, a.drop_max_rostered],
                      "add": {str(int(p_)): {"vards": r_["vards"], "team": r_["team"], "poz": r_["poz"], "veids": add_veids[p_],
                                             "rostered": sk(r_["rostered"])} for p_, r_ in izv.iterrows()},
                      "drop": {str(int(p_)): {"vards": r_["vards"], "team": r_["team"], "poz": r_["poz"], "veids": drop_veids[p_],
                                              "rostered": sk(r_["rostered"])} for p_, r_ in drop.iterrows()}},
        "atskats_datumi": (beigas + timedelta(days=1), beigas + timedelta(days=2), "otrdiena pēc fantasy nedēļas"),
        # main() pieraksta video\fantasy_ieteikumi.json – nākamie fantasy / streameru video šos spēlētājus 7 dienas neatkārto
        "fantasy_ieteikumi": {"veids": a.veids, "datums": atsauce.strftime("%Y-%m-%d"),
                              "nedela": [start.strftime("%Y-%m-%d"), beigas.strftime("%Y-%m-%d")],
                              "add": {str(int(p_)): str(r_["vards"]) for p_, r_ in izv.iterrows()}},
    }
    if stream:                                                        # nedēļas vidus "streameri" – citi teksti, bez atskata
        d1 = f"{DIENAS_EN[start.weekday()].title()} {dat(start)}"
        rez_["intro"].update({"tag": "NHL  ·  FANTASY STREAMERS",
                              "rindas": [(f"{n_add} STREAMER{'' if n_add == 1 else 'S'}", BALTS), ("FOR THE", BALTS), ("REST OF THE WEEK", DZELTENS)],
                              "apaksa": [f"{d1} – Sun {dat(beigas, True)}", "Pickups " + rost_txt]})
        rez_["outro"]["rindas"] = [("STREAM THEM", BALTS), ("BEFORE SUNDAY.", DZELTENS)]
        rez_["thumb"].update({"tag": "NHL  ·  FANTASY STREAMERS", "hook": [f"{n_add} STREAMERS", "REST OF THE WEEK"],
                              "nedela": f"{dat(start).upper()} – {dat(beigas).upper()}"})
        rez_["virsraksts"] = (f"{n_add} fantasy hockey streamers for the rest of the week – {izv.iloc[0]['vards']} has "
                              f"{int(izv.iloc[0]['sp_nak'])} games left 🏒")
        rez_["apraksts"] = f"Fantasy hockey streamers for {dat(start)} – {dat(beigas, True)}: most games, light days, soft defenses."
        rez_["nosaukums"] = f"streameri_{start:%Y-%m-%d}"
        rez_["periods"] = f"{dat(no)} – {dat(lidz, True)}; games {dat(start)} – {dat(beigas, True)}"
        rez_.pop("momentuzn", None)
        rez_.pop("atskats_datumi", None)
    return rez_


VEIDI["fantasy"] = veids_fantasy
VEIDI["streameri"] = veids_fantasy          # nedēļas vidū: atlikušās šīs nedēļas dienas


# ================================================================ VĀRTSARGU STREAMERI (kopš 09.12.2026) – dati
# Nākamās nedēļas vārtsargi straumēšanai: paredzamie starti (startu daļa komandas pēdējās spēlēs, back-to-back otrajā spēlē –
# biežāk rezerves vārtsargs, savainotie – 0), pretinieku uzbrukums (xGF spēlē), vārtsarga GSAx. Video – ShortsB.py.
VS_MAX_ROSTERED = 50          # STREAM – vārtsargi, kas ESPN līgās paņemti ≤ 50 %
VS_SIT_MIN_ROSTERED = 60      # SIT – populāri vārtsargi (≥ 60 %) ar maz startiem / grūtiem pretiniekiem
VS_LOGS = 10                  # startu daļa – komandas pēdējās 10 spēlēs
VS_PRET_DIENAS = 30           # pretinieku uzbrukums – pēdējās 30 dienas
VS_TOP = 3


def _vs_bool(x):
    return str(x).strip().lower() in ("true", "1", "yes")


def vartsargu_streameri_dati(m, a):
    """→ dict ar STREAM (līdz VS_TOP) un SIT sarakstiem, nedēļas grafiku un rādītājiem katram vārtsargam; vai None."""
    p = os.path.join(BASE, "sezonas", "vartsargi.csv")
    if not os.path.exists(p):
        print("Nav sezonas/vartsargi.csv")
        return None
    vg = pd.read_csv(p, encoding="utf-8-sig", low_memory=False)
    vg["playerId"] = pd.to_numeric(vg["playerId"], errors="coerce")
    vg = vg[vg["playerId"].notna()].copy()
    vg["playerId"] = vg["playerId"].astype(int)
    vg["st"] = vg["starter"].map(_vs_bool)
    if a.lidz:
        vg = vg[vg["datums"] <= a.lidz]
        m = m[m["datums"] <= a.lidz]
    lidz = str(vg["datums"].max())
    start = nakama_nedela(a, lidz)
    beigas = start + timedelta(days=6)
    s0, s1 = start.strftime("%Y-%m-%d"), beigas.strftime("%Y-%m-%d")
    kal = pd.read_csv(os.path.join(BASE, "sezonas", "nhl_kalendars.csv"), encoding="utf-8-sig")
    kal = kal[(kal["datums"] >= s0) & (kal["datums"] <= s1)]
    sg_vis = pd.read_csv(os.path.join(BASE, "sezonas", "speles.csv"), encoding="utf-8-sig", low_memory=False)
    sg_ = sg_vis[(sg_vis["datums"] >= s0) & (sg_vis["datums"] <= s1) & (~sg_vis["game_id"].isin(kal["game_id"]))]
    kal = pd.concat([kal, sg_.rename(columns={"home_team": "majas_komanda", "away_team": "viesu_komanda"})[
        ["game_id", "datums", "majas_komanda", "viesu_komanda"]]], ignore_index=True)
    if kal.empty:
        print(f"Kalendārā nav spēļu nedēļai {s0} – {s1}.")
        return None
    grafiks = fantasy_grafiks(kal)
    visas_d = {(k_, d_) for d_, h_, v_ in zip(sg_vis["datums"], sg_vis["home_team"], sg_vis["away_team"]) for k_ in (h_, v_)} | \
              {(k_, d_) for d_, h_, v_ in zip(kal["datums"], kal["majas_komanda"], kal["viesu_komanda"]) for k_ in (h_, v_)}
    # startu daļa: komandas pēdējās VS_LOGS spēlēs (kurš vārtsargs sāka)
    st = vg[vg["st"]].sort_values("datums")
    dalas, starti, komanda_vg = {}, {}, {}
    for k, gr in st.groupby("team"):
        pedejas = gr.drop_duplicates("game_id", keep="last").tail(VS_LOGS)
        c = pedejas["playerId"].value_counts()
        dalas[k] = (c / c.sum()).to_dict()
        starti[k] = (c.to_dict(), len(pedejas))
    for pid_, gr in vg.sort_values("datums").groupby("playerId"):
        komanda_vg[pid_] = (str(gr["team"].iloc[-1]), str(gr["vards"].iloc[-1]), gr["numurs"].iloc[-1])
    e, e_dat = espn_dati()
    if e is None:
        print("BRĪDINĀJUMS: nav sezonas/fantasy_espn.csv – vārtsargu streameriem vajag ESPN % rostered.")
        return None
    savainoti = {int(p_) for p_, r_ in e.iterrows() if str(r_.get("trauma", "")) in ("OUT", "INJURY_RESERVE", "DAY_TO_DAY")}
    for k, d in dalas.items():                                        # savainotais – 0, pārējiem daļas pārrēķina
        d2 = {p_: (0.0 if p_ in savainoti else v_) for p_, v_ in d.items() if komanda_vg.get(p_, ("",))[0] == k}
        s_ = sum(d2.values())
        dalas[k] = {p_: v_ / s_ for p_, v_ in d2.items()} if s_ > 0 else {}
    # pretinieku uzbrukums (xGF spēlē) pēdējās VS_PRET_DIENAS dienās; vājākie 10 – zaļi, stiprākie 10 – sarkani
    kt = komandu_tabula(logs(m, VS_PRET_DIENAS))
    xgf = (kt["xGF"] / kt["GP"].where(kt["GP"] > 0)).dropna()
    z_off = _fz(xgf)
    vajie = set(xgf.sort_values().index[:10])
    stipri = set(xgf.sort_values().index[-10:])
    xga_kom = (kt["xGA"] / kt["GP"].where(kt["GP"] > 0))
    xga_rank = xga_kom.dropna().rank(method="min").astype(int).to_dict()   # 1 – komanda, kas ļauj vismazāk xG
    lg_xgf = float(xgf.mean()) if len(xgf) else 0.0
    vt = vartsargu_tabula(m)                                          # sezona: GSAx, SV%
    lg_sv = float((1 - vt["GA"].sum() / max(1, vt["SA"].sum())) * 100) if len(vt) else 90.0
    pirmdiena = start - timedelta(days=start.weekday())
    rindas = []
    for pid_, (kom, vards, num) in komanda_vg.items():
        d = dalas.get(kom, {})
        if pid_ not in d or kom not in grafiks:
            continue
        sh = d.get(pid_, 0.0)
        top2 = [p_ for _, p_ in sorted(((v_, p_) for p_, v_ in d.items()), reverse=True)[:2]]
        sh_b2b = d.get(next((p_ for p_ in top2 if p_ != pid_), None), 0.0) if pid_ in top2 and len(top2) == 2 else sh
        dienas, exp_, matchup = [], 0.0, []
        for d_, dn_, o, kur in grafiks[kom]:
            b2b2 = (kom, (pd.Timestamp(d_) - timedelta(days=1)).strftime("%Y-%m-%d")) in visas_d
            pr = sh_b2b if b2b2 else sh                               # b2b otrajā spēlē – parasti otrs vārtsargs
            pr = float(min(1.0, max(0.0, pr)))
            exp_ += pr
            matchup.append((pr, float(z_off.get(o, 0.0))))
            dienas.append({"datums": d_, "dn": dn_, "o": o, "kur": kur, "p": pr, "b2b2": b2b2,
                           "kr": "vajs" if o in vajie else ("stiprs" if o in stipri else "vid")})
        er = e.loc[pid_] if pid_ in e.index else None
        ros = float(er["rostered"]) if er is not None and pd.notna(er["rostered"]) else np.nan
        tr = str(er.get("trauma", "")) if er is not None else ""
        gsx = vt.loc[pid_] if pid_ in vt.index else None
        sw = sum(p_ for p_, _ in matchup)
        rindas.append({"pid": int(pid_), "vards": vards, "team": kom, "numurs": num, "dala": sh, "exp": exp_,
                       "n_kom": len(grafiks[kom]), "dienas": dienas,
                       "match": (sum(p_ * z_ for p_, z_ in matchup) / sw) if sw > 0 else 0.0,
                       "n_vaji": sum(1 for x in dienas if x["p"] >= 0.5 and x["kr"] == "vajs"),
                       "n_stipri": sum(1 for x in dienas if x["p"] >= 0.5 and x["kr"] == "stiprs"),
                       "opp_xgf": (sum(p_ * float(xgf.get(x["o"], lg_xgf)) for p_, x in zip([q for q, _ in matchup], dienas)) / sw)
                       if sw > 0 else lg_xgf,
                       "rost": ros, "trauma": tr, "GP": int(gsx["GP"]) if gsx is not None else 0,
                       "GSAx": float(gsx["GSAx"]) if gsx is not None else 0.0, "GSAx_sp": float(gsx["GSAx_sp"]) if gsx is not None else 0.0,
                       "sv": float(gsx["sv"]) if gsx is not None and pd.notna(gsx["sv"]) else np.nan,
                       "kom_xga": float(xga_kom.get(kom, np.nan)), "xga_rank": xga_rank.get(kom),
                       "starti": starti.get(kom, ({}, 0)), "komanda_vg": komanda_vg})
    t = pd.DataFrame(rindas)
    if t.empty:
        return None
    t = t.set_index("pid")
    t["z_gsax"] = _fz(t["GSAx_sp"].where(t["GP"] >= 3)).fillna(0)
    t["z_xga"] = _fz(t["kom_xga"]).fillna(0)
    t["score"] = t["exp"] + 0.5 * (-t["match"]) + 0.35 * t["z_gsax"] - 0.25 * t["z_xga"]
    vesels = t["trauma"].isin(["", "ACTIVE"])
    atsauce = pd.Timestamp(a.lidz) + timedelta(days=1) if a.lidz else pd.Timestamp.now().normalize()
    brivi = t[vesels & t["rost"].notna() & (t["rost"] <= VS_MAX_ROSTERED) & (t["exp"] >= 1.5) & (t["GP"] >= 3)].copy()
    izslegti = [f"{r_['vards']} ({r_['team']}) – ESPN: {r_['trauma']}" for _, r_ in t[~vesels & (t["rost"] >= 20)].iterrows()]
    for v_ in [x.strip().lower() for x in (getattr(a, "izslegt", "") or "").split(",") if x.strip()]:   # --izslegt "Saros"
        tr_ = [p_ for p_ in t.index if v_ in str(t.loc[p_, "vards"]).lower()]
        if not tr_:
            print(f"  --izslegt: '{v_}' neatbilst nevienam vārtsargam (pārbaudi rakstību)")
        for p_ in tr_:
            izslegti.append(f"{t.loc[p_, 'vards']} ({t.loc[p_, 'team']}) – izslēgts ar --izslegt")
        brivi = brivi.drop([p_ for p_ in tr_ if p_ in brivi.index])
        t = t.drop(tr_)
        vesels = vesels.drop([p_ for p_ in tr_ if p_ in vesels.index])
    if not getattr(a, "atkartot", False):
        jau = fantasy_nesen_ieteikti(a.mape, atsauce, "vartsargu_streameri", [s0, s1])
        for p_ in [x for x in brivi.index if x in jau]:
            print(f"  NEATKĀRTOJAM: {brivi.loc[p_, 'vards']} ({brivi.loc[p_, 'team']}) – jau ieteikts ({jau[p_]}); atļaut: --atkartot")
        brivi = brivi.drop([x for x in brivi.index if x in jau])
    izv, kom_ = [], set()
    for p_, r_ in brivi.sort_values("score", ascending=False).iterrows():
        if r_["team"] in kom_:
            continue
        izv.append(p_)
        kom_.add(r_["team"])
        if len(izv) >= VS_TOP:
            break
    if len(izv) < 2:
        print(f"Vārtsargu streameri: par maz kandidātu (≤ {VS_MAX_ROSTERED}% rostered, ≥ 1,5 paredzami starti) – {len(izv)}.")
        return None
    sit = t[vesels & t["rost"].notna() & (t["rost"] >= VS_SIT_MIN_ROSTERED) & ((t["exp"] <= 1.6) | (t["match"] >= 0.6))].copy()
    sit["s_sit"] = (2.5 - sit["exp"]) + 0.6 * sit["match"] - 0.3 * sit["z_gsax"]
    sit = sit.sort_values("s_sit", ascending=False).head(4)
    if len(sit) < 2:
        sit = sit.iloc[0:0]
    return {"t": t, "izv": izv, "sit": list(sit.index), "start": start, "beigas": beigas, "pirmdiena": pirmdiena, "lidz": lidz,
            "atsauce": atsauce, "vajie": vajie, "stipri": stipri, "lg_xgf": lg_xgf, "lg_sv": lg_sv, "e_dat": e_dat,
            "xgf": xgf.to_dict(), "kal_n": len(kal), "izslegti": izslegti, "n_lig": len(xga_rank),
            "no": (pd.Timestamp(lidz) - timedelta(days=VS_PRET_DIENAS - 1)).strftime("%Y-%m-%d")}


# ================================================================ PIRKT LĒTI / PĀRDOT DĀRGI (--veids pirkt_pardot, kopš 09.12.2026)
# Pirmdienas fantasy video: populāri spēlētāji (ESPN ≥ 40 % rostered), kuru vārti stipri atšķiras no xG visā sezonā.
# SELL HIGH – vārti krietni virs xG ar neilgtspējīgu metienu % (≤ 95 % rostered – zvaigznes netirgo); BUY LOW – daudz
# iespēju (xG spēlē), bet maz vārtu. Video – ShortsB.py (xG kartītes, zīmogi SELL HIGH / BUY LOW).
PP_MIN_ROSTERED = 40          # abām grupām – spēlētājs ir kādā komandā (tirgošanai)
PP_SELL_MAX_ROSTERED = 95     # zvaigznes (> 95 %) "sell high" neder
PP_MIN_SOG = 25
PP_TOP = 2
PP_NEATKARTOT_DIENAS = 13     # pēdējās 2 nedēļās ieteiktos neatkārto (--atkartot – atļaut)


def pp_nesen_ieteikti(mape, atsauce, nedela, dienas=PP_NEATKARTOT_DIENAS):
    """{playerId: '2026-11-30'} – spēlētāji no iepriekšējiem pirkt_pardot video (tā paša video atkārtota ģenerēšana neskaitās)."""
    no = (atsauce - timedelta(days=dienas)).strftime("%Y-%m-%d")
    lidz_ = atsauce.strftime("%Y-%m-%d")
    out = {}
    for x in _fantasy_ieteikumu_ieraksti(mape):
        if x.get("veids") != "pirkt_pardot" or not (no <= str(x.get("datums", ""))[:10] <= lidz_):
            continue
        if list(x.get("nedela") or [None])[-1:] == list(nedela)[-1:]:
            continue
        for pid in (x.get("pp") or {}):
            try:
                out[int(float(pid))] = str(x.get("datums", ""))[:10]
            except (TypeError, ValueError):
                pass
    return out


def pirkt_pardot_dati(m, a):
    """→ {"mm", "g", "sell", "buy", "lg_sh", ...} vai None. Sezonas dati (vai --dienas), ESPN rostered."""
    if a.lidz:
        m = m[m["datums"] <= a.lidz]
    mm = logs(m, a.dienas)
    if mm.empty:
        return None
    g = speletaju_tabula(mm, a.min_metieni).join(speletaju_vardi())
    g = g[g["vards"].notna() & (g["pozicija"].astype(str) != "G")].copy()
    e, e_dat = espn_dati()
    if e is None:
        print("BRĪDINĀJUMS: nav sezonas/fantasy_espn.csv – pirkt/pārdot video vajag ESPN % rostered.")
        return None
    g["rost"] = pd.to_numeric(e["rostered"].reindex(g.index), errors="coerce")
    g["trauma"] = e["trauma"].reindex(g.index).fillna("").astype(str)
    lg_sh = mm["varti"].sum() / max(1, mm["uz_v"].sum()) * 100
    g["sh"] = g["G"] / g["sog"].where(g["sog"] > 0) * 100
    g["xg_gp"] = g["xG"] / g["sp"].where(g["sp"] > 0)
    lidz = str(mm["datums"].max())
    atsauce = pd.Timestamp(a.lidz) + timedelta(days=1) if a.lidz else pd.Timestamp.now().normalize()
    start = atsauce - timedelta(days=atsauce.weekday())                # šīs nedēļas pirmdiena (video – pirmdienās)
    nedela = [start.strftime("%Y-%m-%d"), (start + timedelta(days=6)).strftime("%Y-%m-%d")]
    izslegti = []
    der = g[g["rost"].notna() & (g["rost"] >= PP_MIN_ROSTERED) & (g["sog"] >= PP_MIN_SOG)].copy()
    sl_ = der[~der["trauma"].isin(["", "ACTIVE", "DAY_TO_DAY"])]   # DTD tirgošanai der (tikai OUT / IR – ne)
    izslegti += [f"{r_['vards']} ({r_['team']}) – ESPN: {r_['trauma']}" for _, r_ in sl_.iterrows()]
    der = der.drop(sl_.index)
    for v_ in [x.strip().lower() for x in (getattr(a, "izslegt", "") or "").split(",") if x.strip()]:
        tr_ = [p_ for p_ in der.index if v_ in str(der.loc[p_, "vards"]).lower()]
        if not tr_:
            print(f"  --izslegt: '{v_}' neatbilst nevienam kandidātam (pārbaudi rakstību)")
        izslegti += [f"{der.loc[p_, 'vards']} ({der.loc[p_, 'team']}) – izslēgts ar --izslegt" for p_ in tr_]
        der = der.drop(tr_)
    if not getattr(a, "atkartot", False):
        jau = pp_nesen_ieteikti(a.mape, atsauce, nedela)
        for p_ in [x for x in der.index if x in jau]:
            print(f"  NEATKĀRTOJAM: {der.loc[p_, 'vards']} ({der.loc[p_, 'team']}) – jau bija {jau[p_]}; atļaut: --atkartot")
        der = der.drop([x for x in der.index if x in jau])
    sell = der[(der["rost"] <= PP_SELL_MAX_ROSTERED) & (der["d"] >= 2.0) & (der["sh"] >= lg_sh * 1.3)].copy()
    sell["score"] = sell["d"] + 0.05 * (sell["sh"] - lg_sh)
    buy = der[(der["d"] <= -2.0) & (der["xg_gp"] >= 0.2)].copy()
    buy["score"] = -buy["d"] + 2.0 * buy["xg_gp"]

    def top(df):
        out, kom_ = [], set()
        for p_, r_ in df.sort_values("score", ascending=False).iterrows():
            if r_["team"] in kom_:
                continue
            out.append(p_)
            kom_.add(r_["team"])
            if len(out) >= PP_TOP:
                break
        return out
    s_, b_ = top(sell), top(buy)
    if not s_ or not b_:
        print(f"Pirkt/pārdot: par maz kandidātu (sell {len(s_)}, buy {len(b_)}; ≥ {PP_MIN_ROSTERED}% rostered, ≥ {PP_MIN_SOG} SOG).")
        return None
    return {"mm": mm, "g": g, "sell": s_, "buy": b_, "lg_sh": lg_sh, "no": str(mm["datums"].min()), "lidz": lidz,
            "atsauce": atsauce, "nedela": nedela, "e_dat": e_dat, "izslegti": izslegti,
            "kand": pd.concat([sell.assign(grupa="sell"), buy.assign(grupa="buy")])}


def aina_grafiks(t, c):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pill(d, 0, 250, "NEXT WEEK'S SCHEDULE", fonts("semi", 40), ZILS, MELNS, center=True)
    teksts_c(d, 360, c["nedela"], fonts("black", 92), BALTS)
    y = 540
    for nos, saraksts, kr in (("4 GAMES  →  TARGET THEIR PLAYERS", c["cetri"], ZALS), ("2 GAMES  →  BENCH OR DROP", c["divi"], SARKANS)):
        if not saraksts:
            continue
        teksts_c(d, y, nos, ietilpinat(d, nos, "bold", 48, W - 120), kr)
        y += 90
        f = fonts("bold", 46)
        rinda, pw, gap = 5, 176, 18
        for i, kom in enumerate(saraksts):
            k = ease((t - 0.25 - 0.05 * i) / 0.35)
            if k <= 0:
                continue
            ri, ci = divmod(i, rinda)
            n_rinda = min(rinda, len(saraksts) - ri * rinda)
            x0 = (W - (n_rinda * pw + (n_rinda - 1) * gap)) / 2 + ci * (pw + gap)
            yy = y + ri * 108 + (1 - k) * 30
            d.rounded_rectangle([x0, yy, x0 + pw, yy + 88], radius=44, fill=ar_alfa(kkrasa(kom), 255 * k))
            d.text((x0 + (pw - platums(d, kom, f)) / 2, yy + 14), kom, font=f, fill=ar_alfa(uz_fona(kkrasa(kom)), 255 * k))
        y += ((len(saraksts) - 1) // rinda + 1) * 108 + 70
    teksts_c(d, max(y, 1500), "Everyone else plays 3", fonts("reg", 42), PELEKS)
    return im


def aina_fantasy(t, c):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    akc = c["akc"]
    pill(d, 0, 250, c["augsa"], ietilpinat(d, c["augsa"], "semi", 40, W - 160), akc, MELNS, center=True)
    x0, y0, x1, y1 = 70, 380, W - 70, 1640
    d.rounded_rectangle([x0, y0, x1, y1], radius=48, fill=(15, 23, 42, 235), outline=(255, 255, 255, 30), width=3)
    d.rounded_rectangle([x0, y0, x1, y0 + 22], radius=11, fill=c["bkr"])
    d.text((x0 + 50, y0 + 60), f"#{c['nr']}", font=fonts("black", 92), fill=akc)
    fb = fonts("bold", 48)
    pill(d, x1 - 50 - platums(d, c["badge"], fb) - 68, y0 + 80, c["badge"], fb, c["bkr"], uz_fona(c["bkr"]), pad=(34, 14))
    d.text((x0 + 50, y0 + 200), c["v1"].upper(), font=fonts("semi", 50), fill=PELEKS)
    d.text((x0 + 50, y0 + 258), c["v2"].upper(), font=ietilpinat(d, c["v2"].upper(), "black", 112, x1 - x0 - 100), fill=BALTS)
    d.text((x0 + 50, y0 + 400), c["info"], font=ietilpinat(d, c["info"], "reg", 40, x1 - x0 - 100), fill=PELEKS)
    # statistikas flīzes 3 × 2
    tw_, th_, gap = (x1 - x0 - 100 - 2 * 22) / 3, 150, 22
    for i, (lab, val, sub) in enumerate(c["flizes"]):
        k = ease((t - 0.3 - 0.08 * i) / 0.35)
        if k <= 0:
            continue
        ri, ci = divmod(i, 3)
        fx, fy = x0 + 50 + ci * (tw_ + gap), y0 + 480 + ri * (th_ + gap) + (1 - k) * 24
        d.rounded_rectangle([fx, fy, fx + tw_, fy + th_], radius=24, fill=ar_alfa(TUMSS, 255 * k))
        d.text((fx + 22, fy + 16), lab, font=fonts("semi", 28), fill=ar_alfa(PELEKS, 255 * k))
        sw = flizes_sub(d, fx + tw_ - 18, fy + th_ - 44, sub, k, tikai_platums=True) + 14 if sub else 0
        d.text((fx + 22, fy + 52), val, font=ietilpinat(d, val, "black", 62, tw_ - 40 - sw), fill=ar_alfa(BALTS, 255 * k))
        if sub:
            flizes_sub(d, fx + tw_ - 18, fy + th_ - 44, sub, k)
    # nākamās nedēļas pretinieki
    yg = y0 + 850
    d.text((x0 + 50, yg), c.get("grafika_virs", "NEXT WEEK"), font=fonts("semi", 36), fill=PELEKS)
    pr = c["pretinieki"]
    if pr:
        n = len(pr)
        pw = min(200, (x1 - x0 - 100 - (n - 1) * 16) / n)
        for i, (dn, o, kr) in enumerate(pr):
            k = ease((t - 0.8 - 0.07 * i) / 0.3)
            if k <= 0:
                continue
            px = x0 + 50 + i * (pw + 16)
            d.rounded_rectangle([px, yg + 52, px + pw, yg + 172], radius=22, fill=ar_alfa(kr, 200 * k))
            fd, fo = fonts("semi", 28), ietilpinat(d, o, "black", 44, pw - 20)
            d.text((px + (pw - platums(d, dn, fd)) / 2, yg + 64), dn, font=fd, fill=ar_alfa(BALTS, 230 * k))
            d.text((px + (pw - platums(d, o, fo)) / 2, yg + 102), o, font=fo, fill=ar_alfa(BALTS, 255 * k))
    k2 = ease((t - 1.3) / 0.4)
    if k2 > 0:
        teksts_c(d, y0 + 1040, c["liels"], fonts("black", int(150 * (0.75 + 0.25 * k2))), ar_alfa(akc, 255 * k2))
        teksts_c(d, y0 + 1200, c["apaksa"], ietilpinat(d, c["apaksa"], "reg", 40, x1 - x0 - 80), ar_alfa(PELEKS, 255 * k2))
    return im


def flizes_sub(d, x_lab, y, sub, k, tikai_platums=False):
    """Flīzes apakšteksts labajā apakšējā stūrī (x_lab = labā mala): teksts (▲ zaļš / ▼ sarkans) vai "dots:ssat" – punkti."""
    if str(sub).startswith("dots:"):
        kodi = str(sub)[5:]
        r_, solis = 9, 24
        w = len(kodi) * solis - (solis - 2 * r_) if kodi else 0
        if not tikai_platums:
            kr = {"s": ZALS, "t": SARKANS, "a": NEITRALS}
            for j, c_ in enumerate(kodi):
                cx = x_lab - w + r_ + j * solis
                d.ellipse([cx - r_, y + 14 - r_, cx + r_, y + 14 + r_], fill=ar_alfa(kr.get(c_, NEITRALS), 255 * k))
        return w
    fs = fonts("semi", 26)
    w = platums(d, sub, fs)
    if not tikai_platums:
        krs = ZALS if sub.startswith("▲") else (SARKANS if sub.startswith("▼") else PELEKS)
        d.text((x_lab - w, y), sub, font=fs, fill=ar_alfa(krs, 255 * k))
    return w


def zimet_thumbnail(th, fails):
    """YouTube Shorts / TikTok vāks 1080×1920. Viss svarīgais – centrā (y 420–1500), jo dažās vietās attēls tiek apgriezts."""
    im = fons().convert("RGBA")
    d = ImageDraw.Draw(im)
    bk = kkrasa(th["badge"]) if th.get("badge") else ZILS
    # komandas krāsas "mirdzums" aiz skaitļa
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(glow).ellipse([W / 2 - 420, 900, W / 2 + 420, 1440], fill=ar_alfa(bk, 70))
    from PIL import ImageFilter
    im = Image.alpha_composite(im, glow.filter(ImageFilter.GaussianBlur(90)))
    d = ImageDraw.Draw(im)
    pill(d, 0, 300, th["tag"], fonts("semi", 40), ZILS, MELNS, center=True)
    y = 430
    for i, r in enumerate(th["hook"]):
        teksts_c(d, y, r, ietilpinat(d, r, "black", 140, W - 100), DZELTENS if i == len(th["hook"]) - 1 else BALTS)
        y += 158
    if th.get("badge"):
        pill(d, 0, y + 36, th["badge"], fonts("bold", 60), bk, uz_fona(bk), pad=(40, 14), center=True)
        y += 130
    else:
        y += 40
    v = str(th["vards"]).upper()
    teksts_c(d, y, v, ietilpinat(d, v, "black", 150, W - 100), BALTS)
    y += 200
    teksts_c(d, y, th["skaitlis"], ietilpinat(d, th["skaitlis"], "black", 260, W - 100), th["kr"])
    y += 300
    teksts_c(d, y, th["apaksa"], ietilpinat(d, th["apaksa"], "semi", 54, W - 120), PELEKS)
    apaksa2 = th.get("nedela") or (f"STATS THROUGH {dat(th['datums'], True).upper()}" if th.get("datums") else "")
    if apaksa2:
        teksts_c(d, 1640, apaksa2, fonts("semi", 40), ar_alfa(PELEKS, 220))
    im.convert("RGB").save(fails, "PNG")


# ================================================================ otrdienas video: fantasy atskats

FANTASY_REZULTATI = "fantasy_rezultati.json"


def fantasy_rezultati(mape):
    p = os.path.join(mape, FANTASY_REZULTATI)
    if not os.path.exists(p):
        return []
    with open(p, encoding="utf-8") as f:
        return sorted(json.load(f), key=lambda x: x["nedela"])


def _rostered_nedelas_sakuma(datums):
    """ESPN % rostered nedēļas sākumā (no 15 dienu vēstures), citādi – pašreizējais."""
    pv = os.path.join(BASE, "sezonas", "fantasy_espn_vesture.csv")
    pe = os.path.join(BASE, "sezonas", "fantasy_espn.csv")
    if not os.path.exists(pe):
        return None
    e = pd.read_csv(pe)
    e = e[pd.to_numeric(e["playerId"], errors="coerce").notna()].copy()
    e["playerId"] = e["playerId"].astype(int)
    if os.path.exists(pv):
        v = pd.read_csv(pv)
        v = v[v["datums"] <= datums]
        if len(v):
            v = v[v["datums"] == v["datums"].max()].set_index("espn_id")["rostered"]
            e["rostered"] = e["espn_id"].map(v).fillna(0)
    return e.drop_duplicates("playerId").set_index("playerId")["rostered"]


def atskats_fantasy(j, m, a):
    F = Frazes()
    no, lidz = j["momentuzn"]["nedela"]
    sp = _lasit("speletaji.csv")
    sp["playerId"] = pd.to_numeric(sp["playerId"], errors="coerce")
    if sp["datums"].max() < lidz:
        print(f"Fantasy nedēļa {no} – {lidz} vēl nav beigusies (dati līdz {sp['datums'].max()}). Atskatu taisi pēc {lidz}.")
        return None
    w = sp[(sp["datums"] >= no) & (sp["datums"] <= lidz)]
    t = w.groupby("playerId").agg(GP=("game_id", "nunique"), G=("goals", "sum"), A=("assists", "sum"), P=("points", "sum"),
                                  SOG=("sog", "sum"), poz=("pozicija", "last"))
    va = _lasit("varti.csv")
    va = va[(va["datums"] >= no) & (va["datums"] <= lidz) & (va["strength"].astype(str).str.lower() == "pp")]
    pp = pd.concat([pd.to_numeric(va[c], errors="coerce") for c in ("scorer_id", "assist1_id", "assist2_id")]).dropna().astype(int).value_counts()
    t["PPP"] = pp.reindex(t.index).fillna(0)
    t = t[t["poz"] != "G"]
    ros = _rostered_nedelas_sakuma(no)
    if ros is not None:
        t["rostered"] = ros.reindex(t.index)
    else:
        t["rostered"] = np.nan
    gp2 = t[t["GP"] >= 2]
    mx = j["momentuzn"].get("max_rostered", 40)
    dmin, dmax = j["momentuzn"].get("drop_rostered", [50, 90])
    med_add = float(gp2[gp2["rostered"] <= mx]["P"].median()) if gp2["rostered"].notna().any() else float(gp2["P"].median())
    med_drop = float(gp2[(gp2["rostered"] >= dmin) & (gp2["rostered"] <= dmax)]["P"].median()) if gp2["rostered"].notna().any() else float(gp2["P"].median())
    # spēļu info (pretinieks) nedēļas spēlēm
    sg = _lasit("speles.csv")
    sg = sg[(sg["datums"] >= no) & (sg["datums"] <= lidz) & sg["home_total"].notna()]
    info = {}
    for r in sg.itertuples(index=False):
        info[(r.game_id, r.home_team)] = ("vs", r.away_team)
        info[(r.game_id, r.away_team)] = ("@", r.home_team)
    kartes, runa, saraksts, trap, kopa, vien = [], [], [], 0, 0, 0
    nr_add = nr_drop = 0
    try:                                                              # rādītāji ieteikuma brīdī: 14 dienas pirms nedēļas, spēles nedēļā
        no14 = (pd.Timestamp(no) - timedelta(days=14)).strftime("%Y-%m-%d")
        pre14 = sp[(sp["datums"] >= no14) & (sp["datums"] < no)].groupby("playerId").agg(GP=("game_id", "nunique"), P=("points", "sum"))
        ned_sp = pd.concat([sg["home_team"], sg["away_team"]]).value_counts()
    except Exception:                                                 # noqa: BLE001
        pre14, ned_sp = None, None
    for grupa in ("add", "drop"):
        for pid, r in j["momentuzn"][grupa].items():
            pid = int(pid)
            x = t.loc[pid] if pid in t.index else None
            GP, G, A, P, SOG, PPP = (0, 0, 0, 0, 0, 0) if x is None else (int(x["GP"]), int(x["G"]), int(x["A"]), int(x["P"]), int(x["SOG"]), int(x["PPP"]))
            med = med_add if grupa == "add" else med_drop
            stingri = str(no) >= FANTASY_ATS_STINGRI_NO              # tieši tipisks = NO EDGE (kļūda), nevis EVEN
            if grupa == "add":
                nr_add += 1
                nr = nr_add
                if stingri:
                    ok = P > med
                    verd = "HIT" if ok else ("DIDN'T PLAY" if not GP else ("NO EDGE" if P == med else "MISS"))
                else:
                    ok = None if (GP > 0 and P == med) else (P > med)
                    verd = "EVEN" if ok is None else ("HIT" if ok else ("MISS" if GP else "DIDN'T PLAY"))
                augsa = f"WE SAID: {r['veids']}" + (f"  ·  {r['rostered']:.0f}% ROSTERED" if r.get("rostered") is not None else "")
            else:
                nr_drop += 1
                nr = nr_drop
                if GP < 2:                                            # gandrīz nespēlēja (trauma / sēdēja) – nopelns nav mūsu
                    ok, verd = None, ("NO GAMES" if GP == 0 else "1 GAME ONLY")
                elif stingri:
                    ok = P < med
                    verd = "GOOD CALL" if ok else ("NO EDGE" if P == med else "BAD CALL")
                else:
                    ok = None if P == med else (P < med)
                    verd = "EVEN" if ok is None else ("GOOD CALL" if ok else "BAD CALL")
                augsa = f"WE SAID: {r['veids']}" + (f"  ·  {r['rostered']:.0f}% ROSTERED" if r.get("rostered") is not None else "")
            if ok is not None:
                kopa += 1
                trap += int(ok)
            else:
                vien += 1
            akc = NEITRALS if ok is None else (ZALS if ok else SARKANS)
            spel = []
            for g_ in w[w["playerId"] == pid].sort_values("datums").itertuples(index=False):
                kur, o = info.get((g_.game_id, g_.team), ("vs", "?"))
                spel.append((DIENAS_EN[pd.Timestamp(g_.datums).weekday()], f"{'' if kur == 'vs' else '@'}{o} · {int(g_.points)}P",
                             ZALS if g_.points > 0 else NEITRALS))
            vv = str(r["vards"]).split(" ", 1)
            kartes.append({
                "tips": "fantasy", "nr": nr, "akc": akc, "augsa": augsa,
                "v1": vv[0] if len(vv) > 1 else "", "v2": vv[-1], "badge": r["team"], "bkr": kkrasa(r["team"]),
                "info": f"Week of {dat(no)} – {dat(lidz)}  ·  {spelu(GP)}",
                "flizes": [("GP", f"{GP}", ""), ("G / A", f"{G} / {A}", ""), ("PTS", f"{P}", ""),
                           ("SOG", f"{SOG}", ""), ("PP PTS", f"{PPP}", ""), ("TYPICAL", f"{med:.0f} PT" + ("" if round(med) == 1 else "S"), "")],
                "pretinieki": spel, "grafika_virs": "GAMES THAT WEEK", "liels": verd,
                "apaksa": (f"{P} pt{'' if P == 1 else 's'} vs {med:.0f} for a typical waiver player" if grupa == "add"
                           else f"{P} pt{'' if P == 1 else 's'} vs {med:.0f} for a typical rostered player"),
            })
            fg_ = {"HIT": "fa_hit", "MISS": "fa_miss", "GOOD CALL": "fa_good", "BAD CALL": "fa_bad"}.get(verd)
            frase = F(fg_) if fg_ else {"NO EDGE": reta_frase(FA_NO_EDGE[grupa], veids="atskats_fantasy", n=1),
                                        "DIDN'T PLAY": "That one counts as a miss.",
                                        "EVEN": ("Even with a typical pickup." if grupa == "add" else "Even with a typical rostered player."),
                                        "NO GAMES": "That one doesn't count.", "1 GAME ONLY": "That one doesn't count."}[verd]
            # (līdz 10.11.2026 te tika izsauktas visas 4 grupas katrai kartītei – vēsturē nonāca visas frāzes)
            kartes[-1]["_frase"] = frase if verd not in ("DIDN'T PLAY", "NO GAMES", "1 GAME ONLY", "NO EDGE") else \
                {"DIDN'T PLAY": "He didn't play.", "NO GAMES": "He didn't play.", "1 GAME ONLY": "He played just one game.",
                 "NO EDGE": "No edge – counts as a miss."}[verd]                # īss – THE FINAL VERDICT birkai
            kartes[-1]["_pts"], kartes[-1]["_med"] = P, med
            kartes[-1]["_pirms"] = {"veids": r.get("veids"), "poz": r.get("poz", ""), "rost": r.get("rostered"),
                                    "P": int(pre14.loc[pid, "P"]) if pre14 is not None and pid in pre14.index else None,
                                    "GP": int(pre14.loc[pid, "GP"]) if pre14 is not None and pid in pre14.index else None,
                                    "sp_ned": int(ned_sp.get(r["team"], 0)) if ned_sp is not None else None}
            kartes[-1]["_zim_frase"] = frase
            kartes[-1]["_a"] = {"pid": pid, "grupa": grupa, "G": G, "A": A, "P": P, "SOG": SOG, "PPP": PPP, "GP": GP,
                                "med": med, "verd": verd, "rost0": r.get("rostered"), "poz": r.get("poz", ""),
                                "spel": [(pd.Timestamp(g_.datums).weekday(), info.get((g_.game_id, g_.team), ("vs", "?")), int(g_.points),
                                          int(g_.sog)) for g_ in w[w["playerId"] == pid].sort_values("datums").itertuples(index=False)],
                                "kom_sp": [(pd.Timestamp(g_.datums).weekday(), info.get((g_.game_id, kom_), ("vs", "?")))
                                           for kom_ in [w[w["playerId"] == pid]["team"].iloc[-1] if (w["playerId"] == pid).any() else r["team"]]
                                           for g_ in sg[(sg["home_team"] == kom_) | (sg["away_team"] == kom_)].itertuples(index=False)]}
            kas_ = r["vards"] if grupa == "add" else f"Our {r['veids'].lower()} call, {r['vards']}"
            if GP == 0:
                runa.append(f"{kas_}{'' if grupa == 'add' else ','} didn't play a game last week. {frase}")
            elif grupa == "drop" and GP == 1:
                runa.append(f"{kas_}: {'no points' if P == 0 else f'{P} point' + ('' if P == 1 else 's')}, "
                            f"but he played just one game. {frase}")
            else:
                runa.append(f"{kas_}: {atskata_statistika(G, A, P, GP)}. {frase}")
            saraksts.append(f"{grupa.upper()} {r['vards']} ({r['team']}): {GP} GP, {G}G {A}A, {P} P, {SOG} SOG → {verd}")
    if not kartes:
        return None
    # sezonas rezultāts (fantasy_rezultati.json; tās pašas nedēļas atkārtots atskats aizstāj iepriekšējo)
    rez = [x for x in fantasy_rezultati(a.mape) if x["nedela"] != no] + [{"nedela": no, "trapijumi": trap, "kopa": kopa}]
    os.makedirs(a.mape, exist_ok=True)                                # jauna / tukša --mape (citādi FileNotFoundError)
    with open(os.path.join(a.mape, FANTASY_REZULTATI), "w", encoding="utf-8") as f:
        json.dump(sorted(rez, key=lambda x: x["nedela"]), f, ensure_ascii=False, indent=1)
    H, T = sum(x["trapijumi"] for x in rez), sum(x["kopa"] for x in rez)
    runa = [reta_frase(FAN_ATS_IEVADS, veids="atskats_fantasy", n=2).format(no=dat(no), lidz=dat(lidz))] + runa
    vien_txt = f", with {vien} call{'' if vien == 1 else 's'} not counted" if vien else ""
    runa.append(reta_frase(FAN_ATS_BEIGAS, veids="atskats_fantasy", n=2).format(t=trap, k=kopa, vien=vien_txt, H=H, T=T))
    kr_rez = ZALS if kopa and trap / kopa >= 0.5 else SARKANS

    def far_vk(c_, virs):
        return vk(virs, f"{c_['v1']} {c_['v2']}".strip().upper() + f"  ·  {c_['badge']}",
                  [("POINTS", f"{c_['_pts']}"), ("TYPICAL", f"{c_['_med']:.0f}")], c_["augsa"].replace("WE SAID: ", "We said ").lower().capitalize(),
                  c_.get("_frase", ""), c_["akc"], vizu="badge", badge=c_["badge"], bkr=c_["bkr"])
    verdikts = [vk("THE SCORE", "LAST WEEK'S CALLS", [("LAST WEEK", f"{trap}/{kopa}"), ("SEASON", f"{H}/{T}")],
                   (f"{vien} not counted  ·  " if vien else "") + f"season {H / max(T, 1) * 100:.0f}%",
                   "No hiding misses", kr_rez, vizu="skaitlis", liels=f"{trap}/{kopa}")]
    # cik labs ieteikums: ADD – punkti virs tipiskā; DROP – punkti zem tipiskā (agrāk DROP kļūdas tika kārtotas otrādi)
    starp = lambda c_: (c_["_pts"] - c_["_med"]) * (-1 if c_.get("_a", {}).get("grupa") == "drop" else 1)
    hit_ = sorted([c_ for c_ in kartes if c_["akc"] == ZALS], key=starp, reverse=True)       # labākais pirmais
    miss_ = sorted([c_ for c_ in kartes if c_["akc"] == SARKANS], key=starp)                  # sliktākais pirmais
    if hit_ and miss_:
        verdikts += [far_vk(hit_[0], "THE BEST CALL"), far_vk(miss_[0], "THE MISS")]
    elif hit_:                                                        # visi trāpīti – 2. vieta: tuvākais "gandrīz garām"
        verdikts.append(far_vk(hit_[0], "THE BEST CALL"))
        if len(hit_) > 1:
            verdikts.append(far_vk(hit_[-1], "THE CLOSEST CALL"))
    elif miss_:                                                       # neviens netrāpīja – 2. vieta: tuvākais trāpījumam
        verdikts.append(far_vk(miss_[0], "THE MISS"))
        if len(miss_) > 1:
            verdikts.append(far_vk(miss_[-1], "THE NEAR MISS"))
    # jaunā izskata dati: āķis, kartīšu "viz", kuras 2 kartītes rādīt – aizsargāti (kļūda nesalauž video)
    aki_f, aki_runa, izvele = None, "", []
    try:
        aki_f, aki_runa, izvele = atskats_jauna_dati(kartes, hit_, miss_, trap, kopa, no, lidz, j, vien=vien)
    except Exception as ex:                                           # noqa: BLE001
        print(f"  (atskata jaunā izskata dati: {type(ex).__name__} – izlaisti)")
    for c_ in kartes:
        c_.pop("_a", None)
    return {
        "aki_f": aki_f, "aki_runa": aki_runa, "atskats_izvele": izvele, "atskats_rek": (trap, kopa), "atskats_vien": vien,
        "intro": {"tag": "NHL  ·  FANTASY RECAP", "rindas": [("HOW DID", BALTS), ("WE DO?", DZELTENS)],
                  "apaksa": [f"Our picks for {dat(no)} – {dat(lidz, True)}", "vs a typical player in the same pool"],
                  "legenda": [("GOOD CALL  →  we got it right", ZALS, MELNS), ("BAD CALL  →  we missed", SARKANS, BALTS)]},
        "kartes": kartes,
        "outro": {"rindas": [(f"LAST WEEK: {trap}/{kopa}", BALTS), (f"SEASON: {H}/{T} ({H / max(T, 1) * 100:.0f}%)", DZELTENS)],
                  "info": ([f"{trap} right · {kopa - trap} wrong · {vien} not counted "
                            + ("(barely played)" if str(no) >= FANTASY_ATS_STINGRI_NO else "(even / barely played)")] if vien
                           else [f"{trap} right · {kopa - trap} wrong"])
                          + ["Typical = median points in the same rostered % range"],
                  "komentars": jautajums("atskats"), "komentars2": "Tell us in the comments", "verdikts": verdikts},
        "zimogs": f"WEEK OF {dat(no).upper()} – {dat(lidz).upper()}  ·  RESULTS", "runa": runa, "lidz": lidz,
        "periods": f"week of {dat(no)} – {dat(lidz, True)}",
        "virsraksts": reta_frase((VIRSR_FAN_ATS_KLUSS if vien > kopa else VIRSR_FAN_ATS)[:4], veids="atskats_fantasy", n=3)
                      .format(rez=f"{trap}/{kopa}"),
        "virsr_kandidati": virsr_kandidati(VIRSR_FAN_ATS_KLUSS if vien > kopa else VIRSR_FAN_ATS,
                                           {"rez": f"{trap}/{kopa}", "wk": f"{dat(no)} – {dat(lidz)}"}),
        "saraksts": saraksts + [f"Typical waiver player: {med_add:.0f} pt{'' if round(med_add) == 1 else 's'}; "
                               f"typical rostered player: {med_drop:.0f} pt{'' if round(med_drop) == 1 else 's'}",
                                f"Season record: {H}/{T}"],
        "apraksts": f"Fantasy hockey recap for the week of {dat(no)} – {dat(lidz, True)}: how our pickups and drops performed.",
        "piezime": ("Typical = median points of players in the same ESPN rostered % range that week (2+ games). "
                    + ("A call counts as right only if it beat the typical player; exactly typical (no edge) counts as a miss. "
                       "Drops who played fewer than 2 games are not counted." if str(no) >= FANTASY_ATS_STINGRI_NO
                       else "Even calls and drops who played fewer than 2 games are not counted.")),
        "tagi": "#NHL #hockey #fantasyhockey #NHLstats #Shorts",
        "nosaukums": f"xg_atskats_fantasy_{no}",
        "thumb": {"tag": "NHL  ·  FANTASY RECAP", "hook": ["HOW DID", "WE DO?"], "vards": "FANTASY PICKS", "badge": "",
                  "skaitlis": f"{trap}/{kopa}", "kr": kr_rez, "apaksa": f"season {H}/{T} ({H / max(T, 1) * 100:.0f}%)",
                  "datums": None, "nedela": f"WEEK OF {dat(no).upper()}"},
    }


def atskata_statistika(G, A, P, GP):
    """Balsij: "1 goal and 2 assists in 3 games" / "2 assists in 3 games" / "no points in 4 games"."""
    sp = f"{GP} game{'' if GP == 1 else 's'}"
    if not P:
        return f"no points in {sp}"
    dal = ([f"{G} goal{'' if G == 1 else 's'}"] if G else []) + ([f"{A} assist{'' if A == 1 else 's'}"] if A else [])
    return f"{' and '.join(dal) or f'{P} point' + ('' if P == 1 else 's')} in {sp}"


POZ_GARA = {"L": "LW", "R": "RW", "C": "C", "D": "D", "LW": "LW", "RW": "RW"}

# fantasy atskata pirmais ekrāns: "X for Y last week." + teikums (balss) un dzeltenā josla – pēc trāpījumu daļas.
# Izvēle ar reta_frase: neatkārto variantus, kas bija pēdējos 4 atskatos.
ATSKATS_REZ_BALSS = {
    "perfekti": ["A perfect week.", "Every call landed.", "Clean sweep.", "Not a single miss.", "Perfect on every call."],
    "labi": ["A strong week.", "Most of our calls hit.", "A good week for the list.", "We'll take that.", "Mostly right."],
    "vairak": ["More hits than misses.", "On the right side.", "More right than wrong.", "A winning week, barely.",
               "Positive, not perfect."],
    "puse": ["Half right.", "A split week.", "Right down the middle.", "Half hits, half misses.", "An even split."],
    "slikti": ["Not our best week.", "A tough week for us.", "We missed more than we hit.", "Not good enough.",
               "No hiding this one."],
    "kluss": ["But most calls were too close to count.", "A quiet week: mostly pushes.", "Not much separation this week.",
              "More even than anything.", "A low-key week for the list."],
}
ATSKATS_REZ_JOSLA = {
    "perfekti": ["...A PERFECT WEEK", "...EVERY CALL LANDED", "...CLEAN SWEEP"],
    "labi": ["...A STRONG WEEK", "...MOST CALLS HIT", "...WE'LL TAKE THAT"],
    "vairak": ["...MORE HITS THAN MISSES", "...MORE RIGHT THAN WRONG", "...POSITIVE, NOT PERFECT"],
    "puse": ["...HALF RIGHT", "...A SPLIT WEEK", "...RIGHT DOWN THE MIDDLE"],
    "slikti": ["...NOT OUR BEST WEEK", "...A TOUGH WEEK", "...NO HIDING THIS ONE"],
    "kluss": ["...MOSTLY EVEN", "...A QUIET WEEK", "...NOT MUCH SEPARATION"],
}


def atskats_jauna_dati(kartes, hit_, miss_, trap, kopa, no, lidz, j, vien=0):
    """Fantasy atskats jaunajā izskatā: katrai kartītei "viz" (punkti/metieni pa spēlēm, nedēļas kalendārs,
    TYPICAL, ESPN rostered kopš mūsu ieteikuma) un pirmais ekrāns – nedēļas rezultāts ("1/4" + ✓/✗ + balss teksts)."""
    pe = os.path.join(BASE, "sezonas", "fantasy_espn.csv")
    pv = os.path.join(BASE, "sezonas", "fantasy_espn_vesture.csv")
    e_now = vest = None
    if os.path.exists(pe):
        e_ = pd.read_csv(pe)
        e_ = e_[pd.to_numeric(e_["playerId"], errors="coerce").notna()].copy()
        e_["playerId"] = e_["playerId"].astype(int)
        e_now = e_.drop_duplicates("playerId").set_index("playerId")
    if os.path.exists(pv):
        vest = pd.read_csv(pv)
    pick_d = str(j.get("lidz") or no)                                  # dati līdz – ieteikums nākamajā dienā
    for c in kartes:
        a_ = c.get("_a")
        if not a_:
            continue
        ned = [{"o": "", "p": None} for _ in range(7)]
        for wd, (kur, opp) in a_.get("kom_sp") or []:                  # komandas spēles, kurās viņš nespēlēja – DNP
            ned[wd] = {"o": f"{'' if kur == 'vs' else '@'}{opp}", "p": None, "dnp": True}
        for wd, (kur, opp), p_, _s in a_["spel"]:
            ned[wd] = {"o": f"{'' if kur == 'vs' else '@'}{opp}", "p": p_}
        n_kom = sum(1 for x_ in ned if x_["o"])
        rost, rv = None, []
        if e_now is not None and a_["pid"] in e_now.index:
            x = e_now.loc[a_["pid"]]
            rost = float(x["rostered"]) if pd.notna(x["rostered"]) else None
            if vest is not None and pd.notna(x.get("espn_id")):
                h = vest[(vest["espn_id"] == x["espn_id"]) & (vest["datums"] > pick_d)].sort_values("datums")
                if len(h) > 6:                                         # ≤ 6 punkti (vienmērīgi, pēdējais – jaunākais)
                    h = h.iloc[np.linspace(0, len(h) - 1, 6).round().astype(int)]
                rv = [(dat(d_) if i_ == 0 else str(pd.Timestamp(d_).day), float(v_)) for i_, (d_, v_) in enumerate(zip(h["datums"], h["rostered"]))]
        if a_["rost0"] is not None:
            rv = [("PICK", float(a_["rost0"]))] + rv
            if rost is None and len(rv) == 1:
                rv = []
        c["viz"] = {"atskats": True, "grupa": a_["grupa"], "pts": a_["P"], "ga": f"{a_['G']}G {a_['A']}A", "sog": a_["SOG"],
                    "ppp": a_["PPP"], "gp": a_["GP"], "med": a_["med"], "verd": a_["verd"],
                    "p_sp": [x_[2] for x_ in a_["spel"]], "s_sp": [x_[3] for x_ in a_["spel"]],
                    "ned": ned, "ned_lab": f"WEEK OF {dat(no).upper()} – {dat(lidz).upper()}  ·  "
                                          + (f"{a_['GP']} OF {n_kom} GP" if n_kom > a_["GP"] else f"{a_['GP']} GP"),
                    "rost0": a_["rost0"], "rost": rost if rost is not None else (rv[-1][1] if rv else None),
                    "rost_vest": rv if len(rv) >= 2 else [], "poz": POZ_GARA.get(str(a_["poz"]), str(a_["poz"]))}
    # kuras 2 kartītes (tāpat kā THE FINAL VERDICT): labākais + lielākā kļūda / tuvākais
    idx = {id(c): i for i, c in enumerate(kartes)}
    if hit_ and miss_:
        izvele = [(idx[id(hit_[0])], "THE BEST CALL"), (idx[id(miss_[0])], "THE MISS")]
    elif hit_:
        izvele = [(idx[id(hit_[0])], "THE BEST CALL")] + ([(idx[id(hit_[-1])], "THE CLOSEST CALL")] if len(hit_) > 1 else [])
    elif miss_:
        izvele = [(idx[id(miss_[0])], "THE MISS")] + ([(idx[id(miss_[-1])], "THE NEAR MISS")] if len(miss_) > 1 else [])
    else:
        izvele = [(0, "THE CALL")]
    # pirmais ekrāns: pagājušās nedēļas rezultāts (X/Y + ✓/✗ katram ieteikumam) un tas pats teksts, ko saka balss
    if not kopa:
        return None, "", izvele
    sec = [c for c in kartes if c["akc"] in (ZALS, SARKANS)]
    dala = trap / kopa
    gad = ("perfekti" if dala >= 1 else "labi" if dala >= 0.75 else "vairak" if dala > 0.5 else "puse" if dala == 0.5 else "slikti")
    if vien > kopa and dala >= 0.5:                                   # piem. 1/1 + 4 nesaskaitīti – nav "every call landed"
        gad = "kluss"
    teik = reta_frase(ATSKATS_REZ_BALSS[gad], veids="atskats_fantasy", n=4)          # balss – ≥ 5 varianti
    josla = reta_frase(ATSKATS_REZ_JOSLA[gad], veids="atskats_fantasy", n=4)         # josla ekrānā – 3 varianti
    aki = {"liels": f"{trap}/{kopa}", "apli": ["✓" if x["akc"] == ZALS else "✗" for x in sec][:6],
           "apli_kr": [ZALS if x["akc"] == ZALS else SARKANS for x in sec][:6], "izcelt": [],
           "zem": "OUR CALLS LAST WEEK", "josla": josla, "vards": "", "kom": "", "tag": "NHL  ·  FANTASY RECAP",
           "bez_kartes": True}
    runa_ = f"{trap} for {kopa} last week. {teik}"
    return aki, runa_, izvele


# ================================================================ piektdienas video: nedēļas fakts

DIENAS_GARI = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
DIENAS_PILNAS = {"MON": "Monday", "TUE": "Tuesday", "WED": "Wednesday", "THU": "Thursday", "FRI": "Friday",
                 "SAT": "Saturday", "SUN": "Sunday"}
FAKTU_VESTURE = "fakti_vesture.json"


def sezonas_txt(sez):
    """'20262027' → '2026-27'."""
    s_ = str(sez)
    return f"{s_[:4]}-{s_[6:8]}" if len(s_) == 8 else s_


def xgv(x, uz=None):
    """Sagaidāmie vārti tekstā/balsī: vesels skaitlis (2.4 → 2, 2.6 → 3), bet x.5 paliek (2.5) – citādi noapaļojums maldina.
    uz=<īstais skaits> (video āķim): vienmēr vesels; x.5 noapaļo UZ īsto skaitu, lai starpība nekad netiek pārspīlēta
    (7 vārti, 2.5 xG → "should have 3"; 1 vārti, 6.5 xG → "should have 6")."""
    v = int(round(float(f"{float(x):.1f}") * 10))                     # tas pats, kas ekrānā ar .1f
    if abs(v) < 10:                                                   # zem 1 – desmitdaļas paliek (0.4, nevis 0)
        return f"{v / 10:.1f}"
    if abs(v) % 10 == 5:
        if uz is None:
            return f"{v / 10:.1f}"
        return f"{int(np.ceil(v / 10)) if float(uz) > v / 10 else int(np.floor(v / 10))}"
    return f"{int(np.floor(v / 10 + 0.5))}"


def varti_v(x, uz=None):
    """'10 goals' / '1 goal' / '2.5 goals' / '0.4 goals' – xgv() ar pareizu vienskaitli."""
    v = xgv(x, uz)
    return f"{v} goal" + ("" if v == "1" else "s")


def _kartas(n):
    n = int(n)
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def _sek(laiks):
    try:
        mm, ss = str(laiks).split(":")
        return int(mm) * 60 + int(ss)
    except ValueError:
        return np.nan


def _retums_no_biezuma(per_sezonu):
    """Cik reti notiek (reizes sezonā) → 0..1: 1×/sezonā ≈ 1, 10× ≈ 0.67, 100× ≈ 0.33."""
    return float(np.clip(1 - np.log10(max(per_sezonu, 1)) / 3, 0.15, 1.0))


def _lasit(fails, vesture=False):
    """Aktīvās sezonas fails vai visu vēstures sezonu faili kopā (ar kolonnu 'sez')."""
    if not vesture:
        p = os.path.join(BASE, "sezonas", fails)
        return pd.read_csv(p, encoding="utf-8-sig", low_memory=False) if os.path.exists(p) else pd.DataFrame()
    vd = os.path.join(BASE, "sezonas", "vesture")
    dfs = []
    for s_ in sorted(os.listdir(vd)) if os.path.isdir(vd) else []:
        p = os.path.join(vd, s_, fails)
        if s_.isdigit() and os.path.exists(p):
            x = pd.read_csv(p, encoding="utf-8-sig", low_memory=False)
            x["sez"] = s_
            dfs.append(x)
    return pd.concat(dfs, ignore_index=True) if dfs else pd.DataFrame()


def fakti_dati(lidz=None):
    D = {}
    sg = _lasit("speles.csv")
    sg = sg[sg["home_total"].notna() & sg["speles_tips"].astype(str).isin(["2", "3"])].copy()
    if lidz:
        sg = sg[sg["datums"] <= lidz]
    D["sg"] = sg
    D["lidz"] = sg["datums"].max()
    D["sezona"] = str(sg["sezona"].iloc[0]) if len(sg) else ""
    sp = _lasit("speletaji.csv")
    sp = sp[sp["game_id"].isin(sg["game_id"])].copy()
    sp["playerId"] = pd.to_numeric(sp["playerId"], errors="coerce")
    D["sp"] = sp
    vg = _lasit("vartsargi.csv")
    D["vg"] = vg[vg["game_id"].isin(sg["game_id"])].copy()
    va = _lasit("varti.csv")
    D["va"] = va[va["game_id"].isin(sg["game_id"]) & (va["period_type"].astype(str) != "SO")].copy()
    D["tie"] = _lasit("tiesnesi.csv")
    D["tie"] = D["tie"][D["tie"]["game_id"].isin(sg["game_id"])] if len(D["tie"]) else D["tie"]
    D["kal"] = _lasit("nhl_kalendars.csv")
    hs = _lasit("speles.csv", True)
    D["h_sg"] = hs[hs["home_total"].notna() & (hs["speles_tips"].astype(str) == "2")] if len(hs) else hs
    hv = _lasit("varti.csv", True)
    D["h_va"] = hv[hv["period_type"].astype(str) != "SO"] if len(hv) else hv
    D["h_vg"] = _lasit("vartsargi.csv", True)
    D["h_sez"] = max(1, D["h_sg"]["sez"].nunique()) if len(D["h_sg"]) else 1
    e, _ = espn_dati()
    D["espn"] = e["rostered"] if e is not None else pd.Series(dtype=float)
    # spēles info: pretinieks un rezultāts komandas skatījumā
    info = {}
    for r in sg.itertuples(index=False):
        b = "" if str(r.spele_beidzas) == "REG" else f" {r.spele_beidzas}"
        for k, o, kur, gf, ga in ((r.home_team, r.away_team, "vs", r.home_total, r.away_total),
                                  (r.away_team, r.home_team, "@", r.away_total, r.home_total)):
            info[(r.game_id, k)] = {"o": o, "kur": kur, "gf": int(gf), "ga": int(ga), "w": r.uzvaretajs == k, "beigas": b,
                                    "datums": r.datums}
    D["info"] = info
    return D


def nakama_spele(D, kom):
    k = D["kal"]
    if not len(k):
        return None
    k = k[(k["datums"] > D["lidz"]) & ((k["majas_komanda"] == kom) | (k["viesu_komanda"] == kom))].sort_values("datums")
    if k.empty:
        return None
    r = k.iloc[0]
    d = pd.Timestamp(r["datums"])
    majas = r["majas_komanda"] == kom
    return f"{DIENAS_GARI[d.weekday()]}, {dat(d).upper()}", ("vs " if majas else "@ ") + kom_nos(r["viesu_komanda"] if majas else r["majas_komanda"]).upper()


def _slav(D, pid):
    try:
        return float(D["espn"].get(int(pid), 30)) / 100
    except (TypeError, ValueError):
        return 0.3


def _sv(D, datums):
    """Svaigums: vakar = 1, pirms nedēļas ≈ 0.15."""
    d = (pd.Timestamp(D["lidz"]) - pd.Timestamp(datums)).days
    return float(np.clip(1 - d / 8, 0.1, 1))


def _sp_vards(D, pid):
    x = D["sp"][D["sp"]["playerId"] == pid]
    return (str(x["vards"].iloc[-1]), str(x["team"].iloc[-1])) if len(x) else (str(pid), "")


def _rinda_sp(D, r, vertiba):
    i = D["info"].get((r["game_id"], r["team"]), {})
    pret = f"vs {i.get('o', '')}" if i.get("kur") == "vs" else f"@ {i.get('o', '')}"
    return (dat(r["datums"]), pret, vertiba)


# ---------------------------------------------------------------- detektori

PUNKTU_SERIJA_MIN = 10        # punktu sērija kā atsevišķs fakts un kopsavilkumā – tikai no 10 spēlēm
SAUSA_SERIJA_MIN = 120 * 60   # vārtsarga sērija bez ielaistiem vārtiem (nedēļas kopsavilkumā) – vismaz 120 min


def punktu_serijas_kopsavilkums(D, min_n=PUNKTU_SERIJA_MIN):
    """Aktīvās punktu sērijas ≥ min_n: kopējā, mājās, izbraukumā (mājas / izbraukuma – tikai, ja garāka par kopējo).
    → [{pid, vards, team, veids ("ALL"/"HOME"/"AWAY"), n}] garākās pirmās."""
    out = []
    sp = D["sp"].sort_values(["datums", "game_id"])
    robeza = (pd.Timestamp(D["lidz"]) - timedelta(days=7)).strftime("%Y-%m-%d")
    for pid, g in sp.groupby("playerId"):
        if g["datums"].max() < robeza:                                # nespēlē (savainots) – sērija nav "aktīva"
            continue

        def gar(x):
            n = 0
            for v in (x["points"].fillna(0).to_numpy() > 0)[::-1]:
                if not v:
                    break
                n += 1
            return n
        n_all = gar(g)
        vards, kom = str(g["vards"].iloc[-1]), str(g["team"].iloc[-1])
        if n_all >= min_n:
            out.append({"pid": int(pid), "vards": vards, "team": kom, "veids": "ALL", "n": n_all})
        for v_, k_ in (("home", "HOME"), ("away", "AWAY")):
            n_ = gar(g[g["home_away"] == v_])
            if n_ >= min_n and n_ > n_all:
                out.append({"pid": int(pid), "vards": vards, "team": kom, "veids": k_, "n": n_})
    return sorted(out, key=lambda x: (-x["n"], x["veids"] != "ALL"))


def _toi_sek(x):
    try:
        m_, s_ = str(x).split(":")
        return int(m_) * 60 + int(s_)
    except (TypeError, ValueError):
        return 0


def _tuksi_varti(r, home, away):
    """Vārti tukšos vārtos (ielaidušās komandas vārtsargs nebija laukumā) – vārtsargam netiek pieskaitīti."""
    if "empty" in str(getattr(r, "goal_modifier", "")).lower():
        return True
    kods = str(getattr(r, "situacijas_kods", "") or "").split(".")[0]
    if kods.isdigit() and len(kods) <= 4:
        kods = kods.zfill(4)                                          # "0651" CSV failā kļūst par 651
        return (kods[0] if str(r.komanda) == str(home) else kods[3]) == "0"
    return False


def sausas_serijas_nedela(D, m, min_sek=SAUSA_SERIJA_MIN):
    """Vārtsargu sērijas bez ielaistiem vārtiem (laukumā pavadītais laiks), kas daļēji vai pilnībā bija pēdējās 7 dienās
    – arī pārtrauktās. → [{pid, vards, team, sek, atvairiti, aktiva}].
    Labots 12.11.2026: metieni.csv "sek" jau ir laiks no spēles sākuma, bet te tam vēlreiz tika pieskaitīts (periods − 1) × 20 min
    → 3. perioda un papildlaika vārti palika ārpus vārtsarga laika un sēriju NEPĀRTRAUCA (sērijas bija par garām, arī
    "aktīvas", kuras patiesībā beidzās). Tagad vārti – no varti.csv (periods + laiks periodā; bez tukšiem vārtiem), skaits
    pārbaudīts pret vartsargi.csv goalsAgainst: sākuma vārtsargam – spēles pirmie N pretinieku vārti, maiņas vārtsargam –
    pēdējie N. Ja kāda vārtu laiks nav zināms – sērija pārtrūkst gan spēles sākumā, gan beigās (nekad nepārspīlē)."""
    if D.get("vg") is None or not len(D["vg"]):
        return []
    no = (pd.Timestamp(D["lidz"]) - timedelta(days=6)).strftime("%Y-%m-%d")
    sg = D["sg"].set_index("game_id")
    vv = {}                                                           # (spēle, ielaidusī komanda) → [vārtu laiki no spēles sākuma]
    va = D.get("va")
    if va is not None and len(va):
        for r in va.itertuples(index=False):
            if str(getattr(r, "period_type", "")) == "SO" or r.game_id not in sg.index:
                continue
            home, away = sg.loc[r.game_id, "home_team"], sg.loc[r.game_id, "away_team"]
            if _tuksi_varti(r, home, away):
                continue
            ielaida = away if str(r.komanda) == str(home) else home
            vv.setdefault((r.game_id, str(ielaida)), []).append((int(r.period) - 1) * 1200 + _sek(r.laiks))
    ot_beigas = {}                                                    # papildlaikā uzvarēta spēle beidzas ar uzvaras vārtiem
    if va is not None and len(va):
        for r in va.itertuples(index=False):
            if int(r.period) == 4 and str(getattr(r, "period_type", "")) != "SO":
                ot_beigas[r.game_id] = max(ot_beigas.get(r.game_id, 0), 3600 + _sek(r.laiks))

    def speles_garums(gid_):
        b_ = str(sg.loc[gid_, "spele_beidzas"]) if gid_ in sg.index else "REG"
        return 3600 if b_ == "REG" else (ot_beigas.get(gid_, 3900) if b_ == "OT" else 3900)
    sog = {}                                                          # (spēle, vārtsargs) → [atvairīto metienu laiki]
    if m is not None and len(m) and "vartsargs" in m:
        mm = m[(m["tips"] == "sog") & m["vartsargs"].notna()].copy()
        per0 = (pd.to_numeric(mm["period"], errors="coerce").fillna(1) - 1) * 1200
        sk_ = pd.to_numeric(mm["sek"], errors="coerce").fillna(0)
        mm["t_abs"] = sk_.where(sk_ >= per0, per0 + sk_)                # "sek" – no spēles sākuma (vecos failos – periodā)
        mm["vartsargs"] = pd.to_numeric(mm["vartsargs"], errors="coerce")
        for (gid, pid), x in mm.groupby(["game_id", "vartsargs"]):
            sog[(gid, float(pid))] = list(x["t_abs"])
    vg = D["vg"].copy()
    vg["toi_s"] = vg["toi"].map(_toi_sek)
    vg = vg[vg["toi_s"] > 0].sort_values(["datums", "game_id"])
    out = []
    for pid, g in vg.groupby("playerId"):
        if g["datums"].max() < no:
            continue
        serijas, cur = [], {"sek": 0, "atv": 0, "no": None, "lidz": None}
        for r in g.itertuples(index=False):
            garums = speles_garums(r.game_id)
            sakuma = str(r.starter) == "True"
            a0, a1 = (0, min(r.toi_s, garums)) if sakuma else (max(0, garums - r.toi_s), garums)
            gl = sorted(vv.get((r.game_id, str(r.team)), []))
            ga = pd.to_numeric(getattr(r, "goalsAgainst", None), errors="coerce")
            if not np.isfinite(ga):                                   # nav oficiālā skaita – vārti viņa laikā
                mani = [x for x in gl if a0 <= x <= a1 + 1]
            else:
                ga = int(ga)
                mani = (gl[:ga] if sakuma else gl[len(gl) - ga:]) if ga else []
                if len(gl) < ga:                                      # ne visiem vārtiem zināms laiks → pārtrūkst sākumā un beigās
                    mani = sorted(set(mani + [a0, a1]))
            ev = [(x, 1) for x in mani] + [(x, 0) for x in sog.get((r.game_id, float(pid)), [])]
            t = a0
            if cur["no"] is None:
                cur["no"] = r.datums
            for te, ir_varti in sorted(ev):
                te = min(max(te, a0), a1)
                if ir_varti:
                    cur["sek"] += max(0, te - t)
                    cur["lidz"] = r.datums
                    serijas.append(dict(cur, aktiva=False))
                    cur = {"sek": 0, "atv": 0, "no": r.datums, "lidz": None}
                    t = te
                elif te >= t:
                    cur["atv"] += 1
            cur["sek"] += max(0, a1 - t)
            cur["lidz"] = r.datums
        serijas.append(dict(cur, aktiva=True))
        der = [x for x in serijas if x["sek"] >= min_sek and str(x["lidz"]) >= no]
        if der:
            b_ = max(der, key=lambda x: x["sek"])
            out.append({"pid": int(pid), "vards": str(g["vards"].iloc[-1]), "team": str(g["team"].iloc[-1]),
                        "sek": int(b_["sek"]), "atvairiti": int(b_["atv"]), "aktiva": bool(b_["aktiva"])})
    def atv_pedejas(pid_, sek_):
        """Atvairītie metieni aktīvās sērijas laikā: vārtsarga pēdējās sek_ sekundes laukumā (no jaunākās spēles atpakaļ)."""
        n_, atl = 0, int(sek_)
        for r in vg[vg["playerId"] == pid_].sort_values(["datums", "game_id"], ascending=False).itertuples(index=False):
            if atl <= 0:
                break
            garums = speles_garums(r.game_id)
            a0, a1 = (0, min(r.toi_s, garums)) if str(r.starter) == "True" else (max(0, garums - r.toi_s), garums)
            no_t = max(a0, a1 - atl)
            n_ += sum(1 for x in sog.get((r.game_id, float(pid_)), []) if no_t <= x <= a1 + 1)
            atl -= a1 - a0
        return n_
    out = _sausas_ka_nhl_stats(D, out, min_sek, atv_pedejas)
    return sorted(out, key=lambda x: -x["sek"])


def _atv_drosi(fn, pid_, sek_):
    try:
        return int(fn(pid_, sek_)) if fn else None
    except Exception:                                                 # noqa: BLE001
        return None


def _sausas_ka_nhl_stats(D, out, min_sek, atv_fn=None):
    """Aktīvās sausās sērijas – tieši kā nhl-stats lapā (fakti.py sausas_serijas – to pašu varti.csv + vartsargi.csv):
    aktīvā, kuras lapā nav, tiek izņemta; lapas minūtes aizstāj šejienes; lapas aktīvā, kuras te nav, tiek pievienota.
    Tikai, ja video dati ir līdz jaunākajai spēlei (ar --lidz pagātnē lapa rādītu šodienu). Bez fakti.py – kā aprēķināts."""
    try:
        import fakti as _fk                                           # nhl-stats lietotnes modulis (tā pati mape)
    except Exception:                                                 # noqa: BLE001
        return out
    try:
        vg_v, va_v = _lasit("vartsargi.csv"), _lasit("varti.csv")
        if vg_v.empty or va_v.empty or str(vg_v["datums"].max()) > str(D["lidz"]):
            return out
        ref = {int(x["playerId"]): x for x in (_fk.sausas_serijas(vg_v, va_v) or []) if x.get("aktiva") and int(x["sek"]) >= min_sek}
    except Exception as ex:                                           # noqa: BLE001
        print(f"  (sausās sērijas: salīdzinājums ar nhl-stats izlaists – {type(ex).__name__}: {ex})")
        return out
    jauns, starp = [], []
    for x in out:
        if not x["aktiva"]:
            jauns.append(x)
        elif x["pid"] in ref:
            r = ref.pop(x["pid"])
            if abs(int(r["sek"]) - x["sek"]) > 60:
                starp.append(f"{x['vards']}: {x['sek'] // 60} → {int(r['sek']) // 60} min")
                x = dict(x, atvairiti=_atv_drosi(atv_fn, x["pid"], int(r["sek"])))   # atvairītie – lapas sērijas garumam
            jauns.append(dict(x, sek=int(r["sek"])))
        else:
            starp.append(f"{x['vards']}: izņemta (nhl-stats lapā aktīvas sērijas nav)")
    for pid_, r in ref.items():
        starp.append(f"{r.get('vards')}: pievienota no nhl-stats ({int(r['sek']) // 60} min)")
        jauns.append({"pid": pid_, "vards": str(r.get("vards", "")), "team": str(r.get("komanda", "")), "sek": int(r["sek"]),
                      "atvairiti": _atv_drosi(atv_fn, pid_, int(r["sek"])), "aktiva": True})
    print("SAUSĀS SĒRIJAS: aktīvās salīdzinātas ar nhl-stats lapu (fakti.py) – " + ("sakrīt" if not starp else
          "laboju: " + "; ".join(starp)))
    return jauns


def f_serijas(D):
    """A/B: aktīvās punktu un vārtu sērijas."""
    out = []
    sp = D["sp"].sort_values(["playerId", "datums"])
    for kol, min_n, nos, nos_lv in (("points", 5, "POINT", "punkts"), ("goals", 4, "GOAL", "vārti")):
        aktivas, labakas = {}, {}
        for pid, g in sp.groupby("playerId"):
            v = (g[kol].fillna(0).to_numpy() > 0).astype(int)
            n = 0
            for x in v[::-1]:
                if x:
                    n += 1
                else:
                    break
            garakas = 0
            c_ = 0
            for x in v:
                c_ = c_ + 1 if x else 0
                garakas = max(garakas, c_)
            labakas[pid] = garakas
            if n >= min_n and g["datums"].max() >= (pd.Timestamp(D["lidz"]) - timedelta(days=5)).strftime("%Y-%m-%d"):
                aktivas[pid] = (n, g.tail(n))
        if not aktivas:
            continue
        akt_sar = sorted(((v[0], p) for p, v in aktivas.items()), reverse=True)
        sez_best = max(labakas.values())
        sez_best_pid = max(labakas, key=labakas.get)
        for pid, (n, g) in aktivas.items():
            if kol == "points" and n < PUNKTU_SERIJA_MIN:               # īsākas punktu sērijas – tikai kopsavilkuma ainā (≥ 10)
                continue
            vards, kom = _sp_vards(D, pid)
            rank = 1 + sum(1 for x, _ in akt_sar if x > n)
            vienadi = sum(1 for x, _ in akt_sar if x == n) > 1
            G, A, P = int(g["goals"].sum()), int(g["assists"].sum()), int(g["points"].sum())
            if rank == 1:
                galv = f"{'TIED FOR THE ' if vienadi else 'THE '}LONGEST ACTIVE {nos} STREAK IN THE NHL"
            else:
                galv = f"{_kartas(rank).upper()}-LONGEST ACTIVE {nos} STREAK IN THE NHL"
            if n >= sez_best:
                otra = "Longest of the season so far"
            else:
                otra = f"Season best: {sez_best} games ({_sp_vards(D, sez_best_pid)[0]})"
            rindas = [_rinda_sp(D, r, f"{int(r['goals'])}G {int(r['assists'])}A" if kol == "points" else f"{int(r['goals'])} G")
                      for _, r in g.iterrows()]
            nak = nakama_spele(D, kom)
            retums = min(1.0, (n - min_n + 1) / (8 if kol == "points" else 4)) + (0.15 if rank == 1 else 0)
            vv = vards.split(" ", 1)
            out.append({
                "atsl": f"{kol}_serija:{int(pid)}", "garums": n, "aktiva": True, "datums": g["datums"].max(),
                "retums": min(1.0, retums), "slav": _slav(D, pid), "sv": 1.0,
                "teksts": f"{vards} ({kom}) – {'punkts' if kol == 'points' else 'vārti'} {n} spēlēs pēc kārtas"
                          + (" (garākā aktīvā NHL)" if rank == 1 else f" ({rank}. garākā aktīvā)"),
                "hook": [f"{n} STRAIGHT", f"GAMES WITH", f"A {nos}"], "v1": vv[0] if len(vv) > 1 else "", "vards": vv[-1], "badge": kom,
                "th_hook": [f"{n}-GAME", f"{nos} STREAK"],
                "skaitlis": f"{n} GAMES",                              # (līdz 09.11. #1 sērijai – "#1 IN NHL", nesaskanēja ar citiem)
                "skaitlis_apaksa": f"in a row with a {nos.lower()}" + (" · longest active" if rank == 1 else ""),
                "saraksts_virs": "THE STREAK", "rindas": rindas,
                "kopsavilkums": f"{G} G  ·  {A} A  ·  {P} PTS" if kol == "points" else f"{G} GOALS IN {n} GAMES",
                "k_skaitlis": str(n), "konteksts": [galv, otra],
                "nakamais": (nak[0], nak[1], f"CAN HE MAKE IT {n + 1}?") if nak else None,
                "runa": [f"{vards} has {'a point' if kol == 'points' else 'scored'} in {n} straight games.",
                         (f"That's {G} goals and {A} assists, {P} points in {n} games." if kol == "points"
                          else f"That's {G} goals in {n} games."),
                         galv.capitalize().replace("nhl", "NHL") + ".",
                         (f"Next up: {DIENAS_PILNAS.get(nak[0].split(',')[0], nak[0].split(',')[0].title())}, {nak[1].title().replace('Vs ', 'against the ').replace('@ ', 'at the ')}. "
                          f"Can he make it {n + 1}?") if nak else ""],
                "yt": f"{vards} has a {nos.lower()} in {n} straight games 🔥",
                "yt_var": [f"{vards} has a {nos.lower()} in {n} straight games",
                           f"{n} games in a row with a {nos.lower()} – {vards} is on fire",
                           f"{vards} just made it {n} straight games with a {nos.lower()}",
                           f"{vards} keeps going: a {nos.lower()} in {n} straight"],
            })
            _ip_pielikt(out[-1], *_ip_serija(D, pid, n, g, kol, out[-1]["atsl"]))
    return out


def f_komandu_serijas(D):
    """C: komandu uzvaru un bezuzvaru sērijas (retums – no vēstures; ekrānā un balsī – salīdzinājums tikai šajā sezonā)."""
    out = []

    def serijas(sg, kom):
        g = sg[(sg["home_team"] == kom) | (sg["away_team"] == kom)].sort_values("datums")
        return g, (g["uzvaretajs"] == kom).to_numpy()

    def max_ser(v, val):
        b = c_ = 0
        for x in v:
            c_ = c_ + 1 if x == val else 0
            b = max(b, c_)
        return b
    hist = []                                    # (sezona, komanda, max uzvaru sērija, max bezuzvaru sērija)
    if len(D["h_sg"]):
        for (sez, kom), _ in D["h_sg"].groupby(["sez", "home_team"]):
            g, v = serijas(D["h_sg"][D["h_sg"]["sez"] == sez], kom)
            hist.append((sez, kom, max_ser(v, True), max_ser(v, False)))
    sg = D["sg"]
    sez_max = {True: 0, False: 0}
    sez_kom = {True: [], False: []}                  # katras komandas garākā sērija šajā sezonā
    akt = []
    for kom in sorted(set(sg["home_team"]) | set(sg["away_team"])):
        g, v = serijas(sg, kom)
        for val in (True, False):
            sez_kom[val].append(max_ser(v, val))
            sez_max[val] = max(sez_max[val], sez_kom[val][-1])
        for val, min_n in ((True, 4), (False, 5)):
            n = 0
            for x in v[::-1]:
                if x == val:
                    n += 1
                else:
                    break
            if n >= min_n:
                akt.append((kom, val, n, g.tail(n)))
    for kom, val, n, g in akt:
        h = [x[2 if val else 3] for x in hist]
        h_kom = [x[2 if val else 3] for x in hist if x[1] == kom]
        pct = float(np.mean([x < n for x in h])) if h else 0.5
        rindas = []
        for r in g.itertuples(index=False):
            i = D["info"][(r.game_id, kom)]
            rindas.append((dat(r.datums), f"{'vs' if i['kur'] == 'vs' else '@'} {i['o']}", f"{'W' if i['w'] else 'L'} {i['gf']}:{i['ga']}{i['beigas']}"))
        gf = sum(D["info"][(r.game_id, kom)]["gf"] for r in g.itertuples(index=False))
        ga = sum(D["info"][(r.game_id, kom)]["ga"] for r in g.itertuples(index=False))
        nos = kom_nos(kom)
        vards_v = "WIN" if val else "WINLESS"
        if n >= sez_max[val]:
            galv = f"THE LONGEST {'WIN' if val else 'WINLESS'} STREAK IN THE NHL THIS SEASON"
        else:
            galv = f"Season high: {sez_max[val]} games"
        citas = sum(x >= n for x in sez_kom[val]) - 1
        otra = (f"No other team has reached {n} this season" if citas <= 0
                else f"{citas} other team{'s' if citas > 1 else ''} reached {n}+ this season")
        nak = nakama_spele(D, kom)
        out.append({
            "atsl": f"kom_{'uzv' if val else 'zaud'}:{kom}", "garums": n, "aktiva": True, "datums": g["datums"].max(),
            "retums": float(np.clip(pct, 0.2, 1)), "slav": 0.6, "sv": 1.0,
            "teksts": f"{KOMANDAS.get(kom, ('', kom))[0]} {nos} – {n} {'uzvaras' if val else 'spēles bez uzvaras'} pēc kārtas",
            "hook": [f"{n} STRAIGHT", "WINS" if val else "GAMES", "" if val else "WITHOUT A WIN"],
            "th_hook": [f"{n} STRAIGHT", "WINS"] if val else [f"{n} GAMES", "WITHOUT A WIN"],
            "v1": KOMANDAS.get(kom, ("", kom))[0], "vards": nos, "badge": kom,
            "skaitlis": f"{n} WINS" if val else f"{n} GAMES", "skaitlis_apaksa": "in a row" if val else "without a win",
            "saraksts_virs": "THE STREAK", "rindas": rindas, "kopsavilkums": f"GOALS {gf}–{ga}",
            "k_skaitlis": str(n), "konteksts": [galv, otra],
            "nakamais": (nak[0], nak[1], f"CAN THEY MAKE IT {n + 1}?" if val else "WILL IT END?") if nak else None,
            "runa": [f"The {nos} have {'won' if val else 'gone without a win in'} {n} straight games.",
                     f"Goals in the streak: {gf} for, {ga} against.",
                     galv.capitalize().replace("nhl", "NHL") + ".",
                     (f"Next up: {DIENAS_PILNAS.get(nak[0].split(',')[0], nak[0].split(',')[0].title())}, {nak[1].title().replace('Vs ', 'against the ').replace('@ ', 'at the ')}. "
                      + (f"Can they make it {n + 1}?" if val else "Will it end?")) if nak else ""],
            "yt": f"The {nos} have {'won' if val else 'gone winless in'} {n} straight 🏒",
            "yt_var": ([f"The {nos} have won {n} straight", f"{n} wins in a row – the {nos} are rolling",
                        f"The {nos} can't stop winning: {n} straight"] if val else
                       [f"The {nos} have gone winless in {n} straight", f"{n} games without a win – the {nos} are in trouble",
                        f"The {nos} can't buy a win: {n} straight"]),
        })
        out[-1]["hook"] = [x for x in out[-1]["hook"] if x]
        _ip_pielikt(out[-1], *_ip_kom_serija(D, kom, val, g, out[-1]["atsl"]))
    return out


def f_lielas_speles(D):
    """D: hat trick, 4+ vārti, 4+ / 5+ punkti vienā spēlē pēdējās 7 dienās (retums – no vēstures; ekrānā – šī sezona)."""
    out = []
    no = (pd.Timestamp(D["lidz"]) - timedelta(days=6)).strftime("%Y-%m-%d")
    sp = D["sp"][(D["sp"]["datums"] >= no) & ((D["sp"]["goals"] >= 3) | (D["sp"]["points"] >= 4))]
    hv = D["h_va"]
    if len(hv):
        sc = hv.groupby(["game_id", "scorer_id"]).size()
        asi = pd.concat([hv[["game_id", "assist1_id"]].rename(columns={"assist1_id": "p"}),
                         hv[["game_id", "assist2_id"]].rename(columns={"assist2_id": "p"})]).dropna()
        pts = pd.concat([hv[["game_id", "scorer_id"]].rename(columns={"scorer_id": "p"}), asi]).groupby(["game_id", "p"]).size()
    else:
        sc = pts = pd.Series(dtype=int)
    sez_g = D["sp"].groupby(["game_id", "playerId"]).agg(goals=("goals", "sum"), points=("points", "sum"), datums=("datums", "first"))
    for _, r in sp.iterrows():
        G, A, P = int(r["goals"]), int(r["assists"]), int(r["points"])
        if G >= 3:
            biez = (sc >= G).sum() / D["h_sez"]
            sez_k = int(((sez_g["goals"] >= G) & (sez_g["datums"] <= r["datums"])).sum())
            nos = "HAT TRICK" if G == 3 else f"{G}-GOAL GAME"
            hook = ["HAT TRICK" if G == 3 else f"{G} GOALS", f"+ {A} ASSIST{'S' if A > 1 else ''}" if A else "IN ONE GAME"]
        else:
            biez = (pts >= P).sum() / D["h_sez"]
            sez_k = int(((sez_g["points"] >= P) & (sez_g["datums"] <= r["datums"])).sum())
            nos = f"{P}-POINT GAME"
            hook = [f"{P} POINTS", "IN ONE GAME"]
        vards, kom = str(r["vards"]), str(r["team"])
        try:                                                          # cik no tām – šim spēlētājam (kopš 20.11.2026)
            sv_ = sez_g.xs(r["playerId"], level="playerId")
            sv_ = sv_[sv_["datums"] <= r["datums"]]
            own_k = int((sv_["goals"] >= G).sum()) if G >= 3 else int((sv_["points"] >= P).sum())
        except Exception:                                             # noqa: BLE001
            own_k = 1
        i = D["info"].get((r["game_id"], kom), {})
        va = D["va"][(D["va"]["game_id"] == r["game_id"])]
        rindas = []
        for g_ in va.itertuples(index=False):
            loma = "GOAL" if g_.scorer_id == r["playerId"] else ("ASSIST" if r["playerId"] in (g_.assist1_id, g_.assist2_id) else None)
            if loma:
                st_ = {"pp": " · PP", "sh": " · SH"}.get(str(g_.strength), "") + (" · EN" if "empty" in str(g_.goal_modifier) else "")
                rindas.append((f"P{g_.period}" if g_.period <= 3 else "OT", str(g_.laiks), f"{loma}{st_}"))
        vv = vards.split(" ", 1)
        out.append({
            "atsl": f"liela:{int(r['playerId'])}:{r['game_id']}", "garums": P, "aktiva": False, "datums": r["datums"],
            "retums": _retums_no_biezuma(biez) + (0.1 if G >= 3 else 0), "slav": _slav(D, r["playerId"]), "sv": _sv(D, r["datums"]),
            "teksts": f"{vards} ({kom}) – {G}G {A}A pret {i.get('o', '')} ({dat(r['datums'])})",
            "hook": hook, "v1": vv[0] if len(vv) > 1 else "", "vards": vv[-1], "badge": kom,
            "skaitlis": f"{G} GOALS" if A == 0 else f"{G}G {A}A", "skaitlis_apaksa": f"vs {kom_nos(i.get('o', ''))}, {dat(r['datums'])}",
            "saraksts_virs": "HOW IT HAPPENED", "rindas": rindas,
            "kopsavilkums": f"FINAL: {kom} {i.get('gf', '')}:{i.get('ga', '')} {i.get('o', '')}{i.get('beigas', '')}",
            "k_skaitlis": _kartas(max(sez_k, 1)),
            "konteksts": [f"{nos} OF THE SEASON", f"NHL total so far this season: {sez_k}"],
            "nakamais": None,
            "runa": [f"{vards}: {G} goal{'s' if G != 1 else ''} and {A} assist{'s' if A != 1 else ''} against the {kom_nos(i.get('o', ''))}.",
                     f"The {kom_nos(kom)} won {i.get('gf', '')} to {i.get('ga', '')}." if i.get("w") else
                     f"The {kom_nos(kom)} still lost {i.get('gf', '')} to {i.get('ga', '')}.",
                     f"That's the {_kartas(max(sez_k, 1))} {nos.lower()} of the season" + _vina_reize(sez_k, own_k) + ".", ""],
            "yt": f"{vards} goes off: {G} goals, {A} assists 🔥" if G >= 3 else f"{vards} drops {P} points in one game 🔥",
            "yt_var": ([f"{vards} goes off: {G} goals, {A} assists", f"{G} goals in one night – {vards} was unstoppable",
                        f"{vards} scores {G} in one game"] if G >= 3 else
                       [f"{vards} drops {P} points in one game", f"{P} points in one night – {vards} did it all",
                        f"{vards} had a {P}-point night"]),
            "_d": {"pid": int(r["playerId"]), "gid": r["game_id"], "G": G, "A": A, "P": P, "vards": vards, "kom": kom, "nos": nos,
                   "sez_k": sez_k, "i": i},
        })
        try:
            _ip_pielikt(out[-1], *_ip_liela(D, va, int(r["playerId"]), kom, _majas(D, r["game_id"]), i, G, out[-1]["atsl"]))
        except Exception:                                             # noqa: BLE001
            pass
    return _apvienot_lielas(D, out)


def _apvienot_lielas(D, out):
    """Divi (vai vairāki) vienas komandas spēlētāji ar lielu spēli TAJĀ PAŠĀ spēlē → viens kopīgs fakts (nevis #1 un #2 ar vieniem datiem)."""
    grupas = {}
    for c in out:
        grupas.setdefault((c["_d"]["gid"], c["_d"]["kom"]), []).append(c)
    rez = []
    for (gid, kom), cc in grupas.items():
        if len(cc) == 1:
            rez.append(cc[0])
            continue
        cc = sorted(cc, key=lambda c: (-c["_d"]["P"], -c["_d"]["G"]))
        dd = [c["_d"] for c in cc]
        i = dd[0]["i"]
        uzv = [d_["vards"].split(" ", 1)[-1] for d_ in dd]
        vardi_txt = " and ".join([", ".join(d_["vards"] for d_ in dd[:-1]), dd[-1]["vards"]])
        vienadi = len({(d_["G"], d_["A"]) for d_ in dd}) == 1
        P0 = dd[0]["P"]
        if vienadi:
            hook = [f"{len(dd)}× {dd[0]['nos']}", "SAME GAME"]
            sk = f"{len(dd)} {dd[0]['nos']}S"
        else:
            hook = [f"{' + '.join(str(d_['P']) for d_ in dd)} POINTS", "SAME GAME"]
            sk = " + ".join(str(d_["P"]) for d_ in dd)
        # vārti pa kārtai ar uzvārdu
        va = D["va"][D["va"]["game_id"] == gid]
        rindas = []
        for g_ in va.sort_values(["period", "laiks"]).itertuples(index=False):
            lomas = []
            for d_, u in zip(dd, uzv):
                if g_.scorer_id == d_["pid"]:
                    lomas.append(f"{u.upper()} G")
                elif d_["pid"] in (g_.assist1_id, g_.assist2_id):
                    lomas.append(f"{u.upper()} A")
            if lomas:
                rindas.append((f"P{g_.period}" if g_.period <= 3 else "OT", str(g_.laiks), " · ".join(lomas)))
        varti = all(d_["G"] >= 3 for d_ in dd)                         # hat trick → rāda vārtus, citādi punktus
        stat_txt = " / ".join(str(d_["G"]) + "G " + str(d_["A"]) + "A" for d_ in dd)
        skaits_v = {2: "Two", 3: "Three", 4: "Four"}.get(len(dd), str(len(dd)))
        nos_v = dd[0]["nos"] if len({d_["nos"] for d_ in dd}) == 1 else "BIG GAME"
        sez_k = max(d_["sez_k"] for d_ in dd)
        rez.append({
            "atsl": f"liela_duo:{'-'.join(str(d_['pid']) for d_ in dd)}:{gid}", "garums": sum(d_["P"] for d_ in dd), "aktiva": False,
            "datums": cc[0]["datums"], "retums": min(1.0, max(c["retums"] for c in cc) + 0.15),
            "slav": max(c["slav"] for c in cc), "sv": cc[0]["sv"],
            "teksts": f"{vardi_txt} ({kom}) – {stat_txt} vienā spēlē pret {i.get('o', '')} ({dat(cc[0]['datums'])})",
            "hook": hook, "v1": "", "vards": " & ".join(u.upper() for u in uzv), "badge": kom,
            "skaitlis": sk, "skaitlis_apaksa": f"vs {kom_nos(i.get('o', ''))}, {dat(cc[0]['datums'])}",
            "saraksts_virs": "HOW IT HAPPENED", "rindas": rindas[-9:],
            "kopsavilkums": cc[0]["kopsavilkums"],
            "k_skaitlis": str(len(dd)),
            "konteksts": [f"TEAMMATES WITH A {nos_v} – SAME NIGHT", f"NHL total so far this season: {sez_k}"],
            "nakamais": None,
            "runa": [f"{vardi_txt}: " + (f"a {dd[0]['nos'].lower()} each" if vienadi else _punkti_txt([d_["P"] for d_ in dd]))
                     + f" against the {kom_nos(i.get('o', ''))}.",
                     cc[0]["runa"][1],
                     f"{skaits_v} teammates with a {nos_v.lower()} in the same night. That's rare.", ""],
            "yt": f"{vardi_txt}: " + (f"a {dd[0]['nos'].lower()} EACH in one game 🔥" if vienadi else "a combined "
                                       + f"{sum(d_['P'] for d_ in dd)} points in one game 🔥"),
            "pids": [d_["pid"] for d_ in dd],
            # āķim: balss teikums, jautājums daudzskaitlī, kartītē – punkti
            "aki_runa": (f"{skaits_v} teammates, a {nos_v.lower()} each, in the same game" if vienadi
                         else f"{skaits_v} teammates, {_punkti_txt([d_['P'] for d_ in dd])}, in the same game"),
            "aki_jaut": "Who are they?",
            "aki_skaitlis": " + ".join(str(d_["G"] if varti else d_["P"]) for d_ in dd),
            "aki_apaksa": f"{'goals' if varti else 'points'}  ·  vs {kom_nos(i.get('o', ''))}, {dat(cc[0]['datums'])}",
        })
        try:                                                          # nestandarta: cik vārtos abi piedalījās kopā
            ids = [d_["pid"] for d_ in dd]
            kopa_ = sum(1 for g_ in va.itertuples(index=False)
                        if sum(1 for p_ in ids if p_ in (_pid(g_.scorer_id), _pid(g_.assist1_id), _pid(g_.assist2_id))) >= 2)
            if kopa_ >= 2:
                _ip_pielikt(rez[-1], [_variants(rez[-1]["atsl"], [f"They combined on {kopa_} goals."]
                                                + ([f"{kopa_} goals had both of their names on them."] if len(ids) == 2 else []))],
                            f"COMBINED ON {kopa_} GOALS")
        except Exception:                                             # noqa: BLE001
            pass
    for c in rez:
        c.pop("_d", None)
    return rez


def f_vartsargi(D):
    """E: sausās spēles un 45+ atvairīti metieni pēdējās 7 dienās."""
    out = []
    no = (pd.Timestamp(D["lidz"]) - timedelta(days=6)).strftime("%Y-%m-%d")
    vg = D["vg"]
    vg = vg[(vg["datums"] >= no) & (vg["starter"].astype(str) == "True")].copy()
    h = D["h_vg"]
    h = h[h["starter"].astype(str) == "True"] if len(h) else h
    sez_st = D["vg"][D["vg"]["starter"].astype(str) == "True"].copy()
    for c_ in ("saves", "goalsAgainst"):
        sez_st[c_] = pd.to_numeric(sez_st[c_], errors="coerce")
    for _, r in vg.iterrows():
        sv_, ga = int(r["saves"]), int(r["goalsAgainst"])
        sausa = ga == 0 and sv_ >= 20
        if not (sausa or sv_ >= 45):
            continue
        if sausa:
            hs = h[h["goalsAgainst"] == 0] if len(h) else h
            pct = float(np.mean(hs["saves"] < sv_)) if len(hs) else 0.5
            retums = 0.35 + 0.5 * pct
            sez_s = sez_st[(sez_st["goalsAgainst"] == 0) & ((sez_st["datums"] < r["datums"]) | ((sez_st["datums"] == r["datums"]) & (sez_st["game_id"] <= r["game_id"])))]
            own_s = int((pd.to_numeric(sez_s["playerId"], errors="coerce") == float(r["playerId"])).sum())
            sez_k = len(sez_s)
            hook = [f"{sv_} SAVES", "SHUTOUT"]
            galv = f"{_kartas(sez_k).upper()} SHUTOUT OF THE SEASON"
            p_s = float(np.mean(sez_s["saves"] < sv_)) if sez_k >= 4 else None
            otra = (f"More saves than {p_s * 100:.0f}% of shutouts this season" if p_s is not None
                    else f"Shutouts this season: {sez_k}")
        else:
            pct_h = float(np.mean(h["saves"] < sv_)) if len(h) else 0.9
            retums = float(np.clip((pct_h - 0.95) * 20, 0.3, 1))
            pct = float(np.mean(sez_st["saves"] < sv_)) if len(sez_st) else pct_h
            hook = [f"{sv_} SAVES", "IN ONE GAME"]
            galv = f"MORE SAVES THAN {pct * 100:.1f}% OF STARTS THIS SEASON"
            otra = f"{r['saveShotsAgainst']} shots saved"
        vards, kom = str(r["vards"]), str(r["team"])
        i = D["info"].get((r["game_id"], kom), {})
        rindas = [("Even strength", "", str(r["evenStrengthShotsAgainst"])), ("Power play", "", str(r["powerPlayShotsAgainst"])),
                  ("Shorthanded", "", str(r["shorthandedShotsAgainst"])), ("Time on ice", "", str(r["toi"]))]
        vv = vards.split(" ", 1)
        out.append({
            "atsl": f"vartsargs:{int(r['playerId'])}:{r['game_id']}", "garums": sv_, "aktiva": False, "datums": r["datums"],
            "retums": retums, "slav": _slav(D, r["playerId"]), "sv": _sv(D, r["datums"]),
            "teksts": f"{vards} ({kom}) – {sv_} atvairīti{', sausā spēle' if sausa else ''} pret {i.get('o', '')} ({dat(r['datums'])})",
            "hook": hook, "v1": vv[0] if len(vv) > 1 else "", "vards": vv[-1], "badge": kom,
            "skaitlis": f"{sv_} SAVES", "skaitlis_apaksa": "shutout" if sausa else f"vs {kom_nos(i.get('o', ''))}",
            "saraksts_virs": "SAVES BY SITUATION", "rindas": rindas,
            "kopsavilkums": f"FINAL: {kom} {i.get('gf', '')}:{i.get('ga', '')} {i.get('o', '')}{i.get('beigas', '')}",
            "k_skaitlis": f"{sv_}", "konteksts": [galv, otra], "nakamais": None,
            "runa": [f"{vards} stopped all {sv_} shots against the {kom_nos(i.get('o', ''))}." if sausa
                     else f"{vards} made {sv_} saves against the {kom_nos(i.get('o', ''))}.",
                     f"Final score: {i.get('gf', '')} to {i.get('ga', '')}.",
                     (f"That's the {_kartas(max(sez_k, 1))} shutout of the season" + _vina_reize(sez_k, own_s) + ".") if sausa
                     else f"That's more saves than {pct * 100:.1f} percent of starts this season.", ""],
            "yt": f"{vards} stops all {sv_} shots 🥅" if sausa else f"{vards} makes {sv_} saves 🥅",
            "yt_var": ([f"{vards} stops all {sv_} shots", f"{sv_} saves, zero goals – {vards} was perfect",
                        f"{vards} turned away all {sv_} shots"] if sausa else
                       [f"{vards} makes {sv_} saves", f"{sv_} saves in one night – {vards} stood on his head",
                        f"{vards} faced a barrage and made {sv_} saves"]),
        })
        try:
            _ip_pielikt(out[-1], *_ip_vartsargs(D, r, sausa, i, out[-1]["atsl"]))
        except Exception:                                             # noqa: BLE001
            pass
    return out


def _punkti_txt(pp):
    """[5, 4] → "5 and 4 points"; [5, 4, 4] → "5, 4 and 4 points"; [4, 4] → "4 points each" (balsij)."""
    pp = [int(x) for x in pp]
    if len(set(pp)) == 1:
        return f"{pp[0]} point{'' if pp[0] == 1 else 's'} each"
    t_ = ", ".join(str(x) for x in pp[:-1]) + f" and {pp[-1]}"
    return f"{t_} points"


def _gaita(va):
    """Vārtu secība spēlē → [(periods, laiks, komanda, home, away)]."""
    return [(int(r.period), str(r.laiks), str(r.komanda), int(r.home_score), int(r.away_score))
            for r in va.sort_values(["period", "laiks"]).itertuples(index=False)]


def _spele_sek(periods, laiks):
    """Spēles laiks sekundēs (periods 1–3 pa 20 min, OT pēc tam)."""
    return (int(periods) - 1) * 1200 + _sek(laiks)


def laiks_vardiem(sek):
    """126 → "2 minutes and 6 seconds" (balsij)."""
    sek = int(round(sek))
    m_, s_ = divmod(sek, 60)
    st_ = f"{s_} second{'' if s_ == 1 else 's'}"
    if m_ == 0:
        return st_
    mt = f"{m_} minute{'' if m_ == 1 else 's'}"
    return mt if s_ == 0 else f"{mt} and {st_}"


def _laiks_mmss(sek):
    sek = int(round(sek))
    return f"{sek // 60}:{sek % 60:02d}"


def _atspelesanas(gaita, uzv, home):
    """Atspēlēšanās: no (pēdējā) lielākā deficīta līdz izlīdzinājumam → {"n": uzvarētāja vārti, "sek": cik ilgā laikā,
    "per": periods (ja visi vienā periodā) vai None, "rindas": [(P3, "17:21"), ...]} vai None."""
    defs = [((a_ - h_) if uzv == home else (h_ - a_)) for _, _, _, h_, a_ in gaita]
    if not defs or max(defs) <= 0:
        return None
    mx = max(defs)
    i0 = max(i for i, v in enumerate(defs) if v == mx)
    i1 = next((i for i in range(i0 + 1, len(defs)) if defs[i] == 0), None)
    if i1 is None:
        return None
    run = gaita[i0 + 1:i1 + 1]
    sek = _spele_sek(run[-1][0], run[-1][1]) - _spele_sek(run[0][0], run[0][1])
    per = run[0][0] if all(g[0] == run[0][0] for g in run) else None
    return {"n": sum(1 for g in run if g[2] == uzv), "sek": sek, "per": per,
            "rindas": [(f"P{g[0]}" if g[0] <= 3 else "OT", str(g[1])) for g in run]}


# ---- NESTANDARTA SITUĀCIJAS faktos (kopš 04.11.2026): ja kaut kas sakrīt neparasti (abi vārti vienam spēlētājam,
#      izlīdzināja pēdējā minūtē, "natural hat trick", katra sezonas spēle sērijā …) – papildu teikums balsī (fakta 1. teikumam)
#      un īss uzraksts kartītē (izcelt_txt). Variants – pēc fakta atslēgas (tas pats fakts skan vienādi, blakus fakti – dažādi).
def _variants(atsl, saraksts):
    import zlib
    return saraksts[zlib.crc32(str(atsl).encode("utf-8")) % len(saraksts)]


def _uzv(vards):
    return str(vards).split(" ", 1)[-1]


def _majas(D, gid):
    x = D["sg"][D["sg"]["game_id"] == gid]
    return str(x["home_team"].iloc[0]) if len(x) else ""


def _rez_pec(g, kom, home):
    """Rezultāts pēc šiem vārtiem komandas skatījumā → (savi, pretinieka)."""
    h_, a_ = int(g.home_score), int(g.away_score)
    return (h_, a_) if kom == home else (a_, h_)


def _uzvaras_varti(va_g, kom, home, i):
    """Uzvaras vārtu rinda (namedtuple) vai None (zaudējums / uzvara pēcspēles metienos)."""
    if not i.get("w"):
        return None
    for g in va_g.sort_values(["period", "laiks"]).itertuples(index=False):
        if g.komanda == kom and _rez_pec(g, kom, home)[0] == int(i.get("ga", -9)) + 1:
            return g
    return None


def _pid(x):
    try:
        return int(float(x)) if x == x and x is not None and str(x).strip() != "" else None
    except (TypeError, ValueError):
        return None


def _ip_atri(D, va_g, divi, kom, home, i, sek, atsl):
    """2 vārti ≤ 15 s: abi vienam / viens spēlētājs abos, no zaudējuma uz vadību, uzvaras vārti, perioda pirmā/pēdējā minūte."""
    tk, ekr = [], ""
    g1, g2 = list(divi.itertuples(index=False))[:1] + list(divi.itertuples(index=False))[-1:]
    s1, s2 = _pid(g1.scorer_id), _pid(g2.scorer_id)
    if s1 and s1 == s2:
        n = _sp_vards(D, s1)[0]
        tk.append(_variants(atsl + "a", [f"Both by {n}.", f"{n} scored both.", f"And both goals were {n}'s."]))
        ekr = f"BOTH BY {_uzv(n).upper()}"
    else:
        p1 = {_pid(x) for x in (g1.scorer_id, g1.assist1_id, g1.assist2_id)} - {None}
        p2 = {_pid(x) for x in (g2.scorer_id, g2.assist1_id, g2.assist2_id)} - {None}
        kop = sorted(p1 & p2, key=lambda p: 0 if p in (s1, s2) else 1)
        if kop:
            n = _sp_vards(D, kop[0])[0]
            tk.append(_variants(atsl + "b", [f"{n} had a point on both.", f"{n} was in on both.", f"{n} had a hand in both."]))
            ekr = f"{_uzv(n).upper()} ON BOTH"
    m1, o1 = _rez_pec(g1, kom, home)
    m2, o2 = _rez_pec(g2, kom, home)
    pirms, pec = (m1 - 1) - o1, m2 - o2
    uzv_g = _uzvaras_varti(va_g, kom, home, i)
    per = int(g2.period)
    if pirms < 0 < pec:
        tk.append(_variants(atsl + "c", [f"From trailing to leading in {sek} seconds.", f"Behind, then ahead, {sek} seconds later."]))
        ekr = ekr or "FROM BEHIND TO AHEAD"
    elif pirms == -2 and pec == 0:
        tk.append(f"A two-goal deficit, gone in {sek} seconds.")
        ekr = ekr or "2 DOWN → TIED"
    elif pirms == 0 and pec == 2:
        tk.append("A tie game became a two-goal lead.")
        ekr = ekr or "TIE → 2-GOAL LEAD"
    elif uzv_g is not None and (str(uzv_g.laiks), int(uzv_g.period)) in ((str(g1.laiks), int(g1.period)), (str(g2.laiks), int(g2.period))):
        tk.append("The second one was the game-winner." if str(uzv_g.laiks) == str(g2.laiks) else "The first one was the game-winner.")
        ekr = ekr or "INCLUDING THE WINNER"
    elif per <= 3 and _sek(g1.laiks) >= 19 * 60:
        tk.append(f"Both in the final minute of the {_kartas(per)} period.")
        ekr = ekr or "FINAL MINUTE OF THE PERIOD"
    elif per <= 3 and _sek(g2.laiks) <= 60:
        tk.append(f"Both in the first minute of the {_kartas(per)} period.")
        ekr = ekr or "FIRST MINUTE OF THE PERIOD"
    if "empty" in str(g2.goal_modifier).lower():                    # godīgi: otrie – tukšos vārtos (svarīgāk par pārējo)
        tk = tk[:1] + ["The second one went into an empty net."]
    return tk[:2], ekr


def _ip_comeback(D, va_g, cb, uzv, home, i, atsl):
    """Atspēlēšanās: kurš guva vairākus, izlīdzināja pēdējās minūtēs, uzvara papildlaikā."""
    tk, ekr = [], ""
    if not cb:
        return tk, ekr
    keys = set(cb["rindas"])
    run = [g for g in va_g.itertuples(index=False) if g.komanda == uzv and ((f"P{int(g.period)}" if int(g.period) <= 3 else "OT"), str(g.laiks)) in keys]
    cnt = {}
    for g in run:
        p = _pid(g.scorer_id)
        if p:
            cnt[p] = cnt.get(p, 0) + 1
    b = str(i.get("beigas", "")).strip().upper()
    ot = [g for g in va_g.itertuples(index=False) if int(g.period) >= 4 and g.komanda == uzv] if b == "OT" else []
    ot_p = _pid(ot[-1].scorer_id) if ot else None
    if cnt:
        p, k = max(cnt.items(), key=lambda x: x[1])
        if k >= 2:
            n = _sp_vards(D, p)[0]
            if p == ot_p:                                             # tas pats arī uzvarēja papildlaikā – viens teikums
                tk.append(f"{n} scored {k} of them, then won it in overtime.")
                ot_p = None
            else:
                tk.append(_variants(atsl + "a", [f"{n} scored {k} of them.", f"{k} of them from {n}."]))
            ekr = f"{k} BY {_uzv(n).upper()}"
    if run:
        last = max(run, key=lambda g: _spele_sek(g.period, g.laiks))
        if int(last.period) == 3 and _sek(last.laiks) >= 18 * 60:
            atl = 1200 - _sek(last.laiks)
            tk.append(f"They tied it with {laiks_vardiem(atl)} left.")
            ekr = ekr or f"TIED WITH {_laiks_mmss(atl)} LEFT"
    if ot_p:
        tk.append(f"{_sp_vards(D, ot_p)[0]} won it in overtime.")
    elif b == "SO":
        tk.append("Then they won it in a shootout.")
    return tk[:2], ekr


def _ip_periods(D, rindas_va, g_, atsl):
    """4+ vārti periodā: hat trick periodā, visi dažādi vārtu guvēji, vairākums vairākumā."""
    tk, ekr = [], ""
    cnt = {}
    for g in rindas_va:
        p = _pid(g.scorer_id)
        if p:
            cnt[p] = cnt.get(p, 0) + 1
    pp = sum(1 for g in rindas_va if str(g.strength).lower() == "pp")
    if cnt and max(cnt.values()) >= 3:
        p, k = max(cnt.items(), key=lambda x: x[1])
        n = _sp_vards(D, p)[0]
        tk.append(_variants(atsl + "a", [f"{n} scored {k} of them.", f"{k} of them by {n}."]))
        ekr = f"{k} BY {_uzv(n).upper()}"
    elif len(cnt) == g_ >= 4:
        tk.append(f"{g_} different goal scorers.")
        ekr = f"{g_} DIFFERENT SCORERS"
    if pp >= 3:
        tk.append(f"{pp} of them on the power play.")
        ekr = ekr or f"{pp} ON THE POWER PLAY"
    return tk[:2], ekr


def _ip_liela(D, va_g, pid, kom, home, i, G, atsl):
    """Liela spēle: "natural hat trick", visi vārti vienā periodā, uzvaras / papildlaika vārti, visi vairākumā."""
    tk, ekr = [], ""
    sec = list(va_g.sort_values(["period", "laiks"]).itertuples(index=False))
    savi = [g for g in sec if _pid(g.scorer_id) == pid]
    if G >= 3:
        for j in range(len(sec) - 2):
            if all(_pid(g.scorer_id) == pid for g in sec[j:j + 3]):
                tk.append(_variants(atsl + "a", ["A natural hat trick: three straight goals.", "Three goals in a row – a natural hat trick."]))
                ekr = "NATURAL HAT TRICK"
                break
        if not tk and len({int(g.period) for g in savi}) == 1 and int(savi[0].period) <= 3:
            per = int(savi[0].period)
            tk.append(f"All {G} in the {_kartas(per)} period.")
            ekr = f"ALL IN THE {_kartas(per).upper()} PERIOD"
    uzv_g = _uzvaras_varti(va_g, kom, home, i)
    if uzv_g is not None and _pid(uzv_g.scorer_id) == pid:
        ot = int(uzv_g.period) >= 4
        tk.append("Including the overtime winner." if ot else "Including the game-winner.")
        ekr = ekr or ("+ THE OVERTIME WINNER" if ot else "+ THE GAME-WINNER")
    if G >= 2 and savi and all(str(g.strength).lower() == "pp" for g in savi):
        tk.append("All on the power play.")
        ekr = ekr or "ALL ON THE POWER PLAY"
    return tk[:2], ekr


def _ip_serija(D, pid, n, g, kol, atsl):
    """Spēlētāja sērija: katra sezonas spēle, daudz vairāku punktu / vārtu spēļu."""
    gp = D["sp"][D["sp"]["playerId"] == pid]["game_id"].nunique()
    if gp and n >= gp and n >= 8:                                     # agri sezonā (5 spēles) – nav nekas īpašs
        return ["That's every game he's played this season."], "EVERY GAME THIS SEASON"
    if kol == "points":
        k = int((g["points"] >= 2).sum())
        if k >= 3:
            return [_variants(atsl, [f"{k} of them multi-point games.", f"With {k} multi-point games along the way."])], f"{k} MULTI-POINT GAMES"
    else:
        k = int((g["goals"] >= 2).sum())
        if k >= 2:
            return [f"{k} of them with two goals or more."], f"{k} MULTI-GOAL GAMES"
    return [], ""


def _ip_kom_serija(D, kom, val, g, atsl):
    """Komandas sērija: visas uzvaras ar 2+ vārtiem, papildlaiki, vienu vārtu zaudējumi, sausās spēles."""
    ii = [D["info"][(r.game_id, kom)] for r in g.itertuples(index=False)]
    if val:
        if all(x["gf"] - x["ga"] >= 2 for x in ii):
            return ["Every win by two goals or more."], "EVERY WIN BY 2+"
        k = sum(1 for x in ii if str(x["beigas"]).strip())
        if k >= 2:
            return [f"{k} of them needed overtime or a shootout."], f"{k} WENT TO OT / SO"
    else:
        k0 = sum(1 for x in ii if x["gf"] == 0)
        if k0 >= 2:
            return [f"Shut out {k0} times along the way."], f"SHUT OUT {k0} TIMES"
        k = sum(1 for x in ii if x["ga"] - x["gf"] == 1)
        if k >= 3:
            return [f"{k} of them were one-goal games."], f"{k} ONE-GOAL LOSSES"
    return [], ""


def _ip_vartsargs(D, r, sausa, i, atsl):
    """Vārtsargs: vairākas sausās spēles pēc kārtas; daudz atvairītu, bet zaudēja."""
    if sausa:
        st = D["vg"][(D["vg"]["playerId"] == r["playerId"]) & (D["vg"]["starter"].astype(str) == "True")].sort_values(["datums", "game_id"])
        st = st[(st["datums"] < r["datums"]) | ((st["datums"] == r["datums"]) & (st["game_id"] <= r["game_id"]))]
        k = 0
        for x in pd.to_numeric(st["goalsAgainst"], errors="coerce").to_numpy()[::-1]:
            if x == 0:
                k += 1
            else:
                break
        if k >= 2:
            vv = {2: "second", 3: "third", 4: "fourth"}.get(k, _kartas(k))
            return [f"That's his {vv} straight shutout."], f"{k} STRAIGHT SHUTOUTS"
    elif not i.get("w"):
        return ["And his team still lost."], "IN A LOSS"
    return [], ""


def _ip_metieni(D, gid, uzv, atsl):
    """Uzvara, esot pārspētiem metienos: kurš vārtsargs to izturēja."""
    v = D["vg"][(D["vg"]["game_id"] == gid) & (D["vg"]["team"].astype(str) == uzv)]
    if not len(v):
        return [], ""
    v = v.assign(_s=pd.to_numeric(v["saves"], errors="coerce")).sort_values("_s").iloc[-1]
    n, sv_ = str(v["vards"]), int(v["_s"])
    if sv_ < 30:
        return [], ""
    return [_variants(atsl, [f"{n} made {sv_} saves.", f"{n} stopped {sv_} shots."])], f"{_uzv(n).upper()}: {sv_} SAVES"


def _ip_pielikt(c, tk, ekr):
    """Pievieno faktam papildu teikumus (1. teikumā) un uzrakstu kartītē (ja tāda vēl nav)."""
    if tk:
        c["runa"][0] = (c["runa"][0].rstrip() + " " + " ".join(tk)).strip()
    if ekr and not c.get("izcelt_txt"):
        c["izcelt_txt"] = ekr
    if ekr:
        c["teksts"] = f"{c.get('teksts', '')}  [{ekr}]"
    return c


_VARDI_SK = {2: "both", 3: "all three", 4: "all four", 5: "all five"}


def _atkartojums(sar_k, dat_, nosac, kom, gid, no7):
    """Tas pats retais notikums šosezon (līdz šai spēlei ieskaitot): cik kopā, cik no tiem – šī komanda, iepriekšējā šīs
    komandas reize (ja pirms šīs nedēļas – citādi to jau stāsta "Earlier this week" apvienojums). sar_k: [(datums, vērtība,
    komanda, pretinieks, game_id)]. → dict vai None (ja komanda šosezon to nav darījusi vēl)."""
    visi = [x for x in sar_k if x[0] is not None and x[0] <= dat_ and nosac(x[1])]
    sava = [x for x in visi if x[2] == kom]
    if len(sava) < 2:
        return None
    iepr = sorted([x for x in sava if x[4] != gid], key=lambda x: x[0])
    pedeja = iepr[-1] if iepr and str(iepr[-1][0]) < str(no7) else None
    return {"k": len(visi), "k_kom": len(sava), "kom": kom, "pedeja": (pedeja[0], pedeja[3]) if pedeja else None}


def _vina_reize(k, own):
    """", and his 2nd" / ". He has both of them" – ja spēlētājam šosezon tas nav pirmais (kopš 20.11.2026)."""
    if own < 2:
        return ""
    if own >= k:
        return f". He has {_VARDI_SK.get(k, f'all {k}')} of them"
    return f", and his {_kartas(own)}"


def _atkartojums_teik(a, kas, ko_dara="did it"):
    """Balsij: "…, and the Jets have both of them. The first was on November 2 against the Blues." """
    if not a:
        return ""
    k, kk = a["k"], a["k_kom"]
    if k == kk:
        t_ = f" The {kas} have {_VARDI_SK.get(k, f'all {k}')} of them."
    else:
        vv_ = {2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten"}
        t_ = f" The {kas} have {vv_.get(kk, kk)} of the {vv_.get(k, k)}."
    if a.get("pedeja"):
        d0, o0 = a["pedeja"]
        d0 = pd.Timestamp(d0)
        t_ += f" {'The first' if kk == 2 else 'The last one'} was on {d0:%B} {d0.day} against the {kom_nos(o0)}."
    return t_


def _atkartojums_marka(a):
    """Kartītei / histogrammai: "BOTH WPG" / "ALL WPG" / "WPG ×2"."""
    if not a:
        return ""
    k, kk, kom = a["k"], a["k_kom"], a["kom"]
    return f"BOTH {kom}" if k == kk == 2 else (f"ALL {kom}" if k == kk else f"{kom} ×{kk}")


def f_speles(D):
    """F/G/H/I: comebacks, 4+ vārti periodā, 2 vārti ātri pēc kārtas, uzvara ar lielu metienu deficītu."""
    out = []
    no = (pd.Timestamp(D["lidz"]) - timedelta(days=6)).strftime("%Y-%m-%d")
    sg = D["sg"][D["sg"]["datums"] >= no]

    def deficits(va, home, away, uzv):
        m_ = 0
        for _, _, _, h_, a_ in _gaita(va):
            m_ = max(m_, (a_ - h_) if uzv == home else (h_ - a_))
        return m_
    # vēsture
    h_def, h_per, h_atri, h_met = [], [], [], []
    if len(D["h_sg"]) and len(D["h_va"]):
        hv = D["h_va"].groupby("game_id")
        for r in D["h_sg"].itertuples(index=False):
            if r.game_id in hv.groups:
                h_def.append(deficits(hv.get_group(r.game_id), r.home_team, r.away_team, r.uzvaretajs))
            for k_ in ("home", "away"):
                for p_ in (1, 2, 3):
                    h_per.append(getattr(r, f"{k_}_p{p_}"))
            try:
                hm, am = int(r.home_sog_total), int(r.away_sog_total)
                h_met.append((am - hm) if r.uzvaretajs == r.home_team else (hm - am))
            except (TypeError, ValueError):
                pass
        x = D["h_va"].copy()
        x["s"] = x["laiks"].map(_sek) + (x["period"] - 1) * 1200
        x = x.sort_values(["game_id", "s"])
        x["d"] = x.groupby(["game_id", "komanda"])["s"].diff()
        h_atri = x["d"].dropna().tolist()
    nh = D["h_sez"]
    # šī sezona (salīdzinājumi ekrānā un balsī)
    s_def, s_per, s_atri, s_met = [], [], [], []
    k_def, k_per, k_atri, k_met = [], [], [], []                       # tie paši ar komandu (kopš 20.11.2026 – "atkal tie paši")
    sv_g = D["va"].groupby("game_id")
    for r in D["sg"].itertuples(index=False):
        zaud_ = r.away_team if r.uzvaretajs == r.home_team else r.home_team
        if r.game_id in sv_g.groups:
            s_def.append((r.datums, deficits(sv_g.get_group(r.game_id), r.home_team, r.away_team, r.uzvaretajs)))
            k_def.append(s_def[-1] + (r.uzvaretajs, zaud_, r.game_id))
        for k_, kom_, o_ in (("home", r.home_team, r.away_team), ("away", r.away_team, r.home_team)):
            for p_ in (1, 2, 3):
                s_per.append((r.datums, _n(getattr(r, f"{k_}_p{p_}"))))
                k_per.append(s_per[-1] + (kom_, o_, r.game_id))
        try:
            hm, am = int(r.home_sog_total), int(r.away_sog_total)
            s_met.append((r.datums, (am - hm) if r.uzvaretajs == r.home_team else (hm - am)))
            k_met.append(s_met[-1] + (r.uzvaretajs, zaud_, r.game_id))
        except (TypeError, ValueError):
            pass
    if len(D["va"]):
        x = D["va"].copy()
        x["s"] = x["laiks"].map(_sek) + (x["period"] - 1) * 1200
        x = x.sort_values(["game_id", "s"])
        x["d"] = x.groupby(["game_id", "komanda"])["s"].diff()
        dd_ = dict(zip(D["sg"]["game_id"], D["sg"]["datums"]))
        s_atri = [(dd_.get(g_), v_) for g_, v_ in x.dropna(subset=["d"]).groupby("game_id")["d"].min().items()]   # ātrākais pāris spēlē
        try:
            xa_ = x.dropna(subset=["d"])
            xa_ = xa_.loc[xa_.groupby("game_id")["d"].idxmin()]
            pr_ = {g_: (h_, a_) for g_, h_, a_ in zip(D["sg"]["game_id"], D["sg"]["home_team"], D["sg"]["away_team"])}
            k_atri = [(dd_.get(g_), v_, kk_, (pr_.get(g_, ("", ""))[1] if kk_ == pr_.get(g_, ("", ""))[0] else pr_.get(g_, ("", ""))[0]), g_)
                      for g_, v_, kk_ in zip(xa_["game_id"], xa_["d"], xa_["komanda"])]
        except Exception:                                             # noqa: BLE001
            k_atri = []

    def lidz_sim(sar, dat_, nosac):                  # cik reizes šajā sezonā līdz šai spēlei (ieskaitot)
        return max(1, sum(1 for d0, v in sar if d0 is not None and d0 <= dat_ and nosac(v)))
    n_sp = len(D["sg"])
    for r in sg.itertuples(index=False):
        va = D["va"][D["va"]["game_id"] == r.game_id]
        uzv, zaud = r.uzvaretajs, (r.away_team if r.uzvaretajs == r.home_team else r.home_team)
        i = D["info"].get((r.game_id, uzv), {})
        gaita = _gaita(va)
        rez = f"{i.get('gf')}:{i.get('ga')}{i.get('beigas', '')}"
        # F – comeback
        d_ = deficits(va, r.home_team, r.away_team, uzv)
        if d_ >= 3:
            biez = sum(x >= d_ for x in h_def) / nh
            rindas = [(f"P{p}" if p <= 3 else "OT", l, f"{k}  {h}:{a}") for p, l, k, h, a in gaita][-9:]
            cb_v = _atspelesanas(gaita, uzv, r.home_team)              # cik ātri atspēlējās (ja vienā periodā / īsā laikā)
            cb = cb_v if (cb_v and cb_v["n"] >= 2 and ((cb_v["per"] and cb_v["per"] <= 3 and cb_v["sek"] <= 15 * 60)
                                                       or cb_v["sek"] <= 10 * 60)) else None
            if cb:
                cb_runa = (f" They scored {cb['n']} goals in {'just ' if cb['sek'] <= 5 * 60 else ''}{laiks_vardiem(cb['sek'])}"
                           + (f" of the {_kartas(cb['per'])} period." if cb["per"] and cb["per"] <= 3 else "."))
                cb_txt = f"{cb['n']} GOALS IN {_laiks_mmss(cb['sek'])}"
                atl0 = 1200 - _sek(cb["rindas"][0][1]) if cb["per"] == 3 else None       # cik palika, kad sāka atspēlēties
                if atl0 is not None and atl0 <= 300:                  # pašās beigās – to jāpasaka skaidri
                    cb_runa = (f" They scored {cb['n']} goals in just {laiks_vardiem(cb['sek'])}, "
                               f"all in the final {laiks_vardiem(atl0)} of the third period.")
                    cb_txt = f"{cb['n']} GOALS IN THE LAST {_laiks_mmss(atl0)}"
            else:
                cb_runa, cb_txt = "", ""
            out.append({
                "atsl": f"comeback:{r.game_id}", "garums": d_, "aktiva": False, "datums": r.datums,
                "retums": _retums_no_biezuma(biez) + 0.1, "slav": 0.6, "sv": _sv(D, r.datums),
                "teksts": f"{kom_nos(uzv)} atspēlējās no −{d_} un uzvarēja {rez} pret {kom_nos(zaud)} ({dat(r.datums)})",
                "hook": [f"DOWN {d_} GOALS", f"WON {rez}"], "v1": KOMANDAS.get(uzv, ("", uzv))[0], "vards": kom_nos(uzv), "badge": uzv,
                "skaitlis": f"−{d_} → W", "skaitlis_apaksa": f"vs {kom_nos(zaud)}, {dat(r.datums)}",
                "saraksts_virs": f"{r.home_team} vs {r.away_team} · GOAL BY GOAL", "rindas": rindas,
                "kopsavilkums": f"FINAL: {uzv} {rez} {zaud}",
                "k_skaitlis": _kartas(lidz_sim(s_def, r.datums, lambda v: v >= d_)),
                "konteksts": [f"{d_}+ GOAL COMEBACK WIN OF THE SEASON", f"League-wide: {n_sp} games played this season"],
                "nakamais": None,
                "runa": [f"The {kom_nos(uzv)} were down {d_} goals against the {kom_nos(zaud)}, and won.{cb_runa}",
                         f"Final score: {i.get('gf')} to {i.get('ga')}.",
                         f"That's the {_kartas(lidz_sim(s_def, r.datums, lambda v: v >= d_))} comeback from {d_} down this season."
                         + _atkartojums_teik(atk_ := _atkartojums(k_def, r.datums, lambda v: v >= d_, uzv, r.game_id, no),
                                             kom_nos(uzv)), ""],
                "atkartojums": atk_,
                "yt": f"Down {d_} goals… the {kom_nos(uzv)} came back and won 🤯",
                "yt_var": [f"Down {d_} goals… the {kom_nos(uzv)} came back and won",
                           f"The {kom_nos(uzv)} trailed by {d_} goals – and still won",
                           f"A {d_}-goal comeback: the {kom_nos(uzv)} refused to lose",
                           f"From {d_} goals down, the {kom_nos(uzv)} won it"],
                "izcelt_rindas": cb_v["rindas"] if cb_v else None, "izcelt_txt": cb_txt,
            })
            try:                                                      # vēla atspēlēšanās (izlīdzināja 3. perioda beigās) – bonuss
                if cb_v and cb_v.get("rindas"):
                    pp_, ll_ = cb_v["rindas"][-1]
                    atl_ = 1200 - _sek(ll_) if pp_ == "P3" else None
                    if atl_ is not None and atl_ <= 600:
                        vel_ = 1.0 if atl_ <= 120 else (0.6 if atl_ <= 300 else 0.3)
                        out[-1]["bonuss"] = round(vel_ * (30 + 15 * (d_ - 3)))
                        out[-1]["teksts"] += f"  [IZLĪDZINĀJA {_laiks_mmss(atl_)} PIRMS BEIGĀM: +{out[-1]['bonuss']}]"
            except Exception:                                         # noqa: BLE001
                pass
            try:
                tk_, ekr_ = _ip_comeback(D, va, cb_v, uzv, r.home_team, i, out[-1]["atsl"])
                _ip_pielikt(out[-1], tk_[:1] if cb else tk_, ekr_)       # kopā ar laika teikumu – ne vairāk par 2 papildu teikumiem
            except Exception:                                         # noqa: BLE001
                pass
        # G – 4+ vārti vienā periodā
        for k_, kom in (("home", r.home_team), ("away", r.away_team)):
            for p_ in (1, 2, 3):
                g_ = int(getattr(r, f"{k_}_p{p_}"))
                if g_ >= 4:
                    biez = sum(x >= g_ for x in h_per) / nh
                    io = D["info"].get((r.game_id, kom), {})
                    rindas = [(f"P{p}", l, f"{kk}  {h}:{a}") for p, l, kk, h, a in gaita if p == p_ and kk == kom]
                    sek_p = (_sek(rindas[-1][1]) - _sek(rindas[0][1])) if len(rindas) >= 2 else None
                    per_runa, per_txt = "", ""
                    if sek_p is not None and sek_p <= 10 * 60:                # visi īsā laikā – piemin
                        per_runa = f" All {len(rindas)} in {'just ' if sek_p <= 5 * 60 else ''}{laiks_vardiem(sek_p)}."
                        per_txt = f"{len(rindas)} GOALS IN {_laiks_mmss(sek_p)}"
                    out.append({
                        "atsl": f"periods:{r.game_id}:{kom}:{p_}", "garums": g_, "aktiva": False, "datums": r.datums,
                        "retums": _retums_no_biezuma(biez), "slav": 0.6, "sv": _sv(D, r.datums),
                        "teksts": f"{kom_nos(kom)} – {g_} vārti {p_}. periodā pret {kom_nos(io.get('o', ''))} ({dat(r.datums)})",
                        "hook": [f"{g_} GOALS", "IN ONE PERIOD"], "v1": KOMANDAS.get(kom, ("", kom))[0], "vards": kom_nos(kom), "badge": kom,
                        "skaitlis": f"{g_} GOALS", "skaitlis_apaksa": f"{_kartas(p_)} period vs {kom_nos(io.get('o', ''))}",
                        "saraksts_virs": f"{_kartas(p_).upper()} PERIOD", "rindas": rindas,
                        "kopsavilkums": f"FINAL: {kom} {io.get('gf')}:{io.get('ga')}{io.get('beigas', '')} {io.get('o', '')}",
                        "k_skaitlis": _kartas(lidz_sim(s_per, r.datums, lambda v: v >= g_)),
                        "konteksts": [f"{g_}+ GOAL PERIOD OF THE SEASON", f"By one team · {n_sp} games played"],
                        "nakamais": None,
                        "runa": [f"The {kom_nos(kom)} scored {g_} goals in the {_kartas(p_)} period against the {kom_nos(io.get('o', ''))}.{per_runa}",
                                 f"Final score: {io.get('gf')} to {io.get('ga')}.",
                                 f"That's the {_kartas(lidz_sim(s_per, r.datums, lambda v: v >= g_))} time this season."
                                 + _atkartojums_teik(atk_ := _atkartojums(k_per, r.datums, lambda v: v >= g_, kom, r.game_id, no),
                                                     kom_nos(kom)), ""],
                        "atkartojums": atk_,
                        "yt": f"{g_} goals in ONE period – the {kom_nos(kom)} exploded 🔥",
                        "yt_var": [f"{g_} goals in ONE period – the {kom_nos(kom)} exploded",
                                   f"The {kom_nos(kom)} scored {g_} goals in a single period",
                                   f"One period, {g_} goals: the {kom_nos(kom)} went off"],
                        "izcelt_txt": per_txt,
                    })
                    try:
                        rv = [g for g in va.itertuples(index=False) if int(g.period) == p_ and g.komanda == kom]
                        tk_, ekr_ = _ip_periods(D, rv, g_, out[-1]["atsl"])
                        _ip_pielikt(out[-1], tk_[:1] if per_runa else tk_, ekr_)
                    except Exception:                                 # noqa: BLE001
                        pass
        # H – 2 vārti ≤ 15 s
        x = va.copy()
        x["s"] = x["laiks"].map(_sek) + (x["period"] - 1) * 1200
        x = x.sort_values("s")
        x["d"] = x.groupby("komanda")["s"].diff()
        atri = x[x["d"] <= 15]
        if len(atri):
            a_ = atri.sort_values("d").iloc[0]
            sek = int(a_["d"])
            biez = sum(v <= sek for v in h_atri) / nh
            kom = a_["komanda"]
            io = D["info"].get((r.game_id, kom), {})
            divi = x[(x["komanda"] == kom) & (x["s"] >= a_["s"] - sek) & (x["s"] <= a_["s"])]
            rindas = [(f"P{int(g.period)}", str(g.laiks), f"{str(g.scorer)}") for g in divi.itertuples(index=False)]
            out.append({
                "atsl": f"atri:{r.game_id}", "garums": -sek, "aktiva": False, "datums": r.datums,
                "retums": _retums_no_biezuma(biez), "slav": 0.6, "sv": _sv(D, r.datums),
                "teksts": f"{kom_nos(kom)} – 2 vārti {sek} sekunžu laikā pret {kom_nos(io.get('o', ''))} ({dat(r.datums)})",
                "hook": ["2 GOALS", f"IN {sek} SECONDS"], "v1": KOMANDAS.get(kom, ("", kom))[0], "vards": kom_nos(kom), "badge": kom,
                "skaitlis": f"{sek} SEC", "skaitlis_apaksa": f"vs {kom_nos(io.get('o', ''))}, {dat(r.datums)}",
                "saraksts_virs": "THE TWO GOALS", "rindas": rindas,
                "kopsavilkums": f"FINAL: {kom} {io.get('gf')}:{io.get('ga')}{io.get('beigas', '')} {io.get('o', '')}",
                "k_skaitlis": _kartas(lidz_sim(s_atri, r.datums, lambda v: v <= sek)),
                "konteksts": [f"TIME THIS SEASON: TWO GOALS IN ≤ {sek} SECONDS", f"Same team · {n_sp} games played"], "nakamais": None,
                "runa": [f"The {kom_nos(kom)} scored twice in {sek} seconds against the {kom_nos(io.get('o', ''))}.",
                         f"Final score: {io.get('gf')} to {io.get('ga')}.",
                         f"That's the {_kartas(lidz_sim(s_atri, r.datums, lambda v: v <= sek))} time this season."
                         + _atkartojums_teik(atk_ := _atkartojums(k_atri, r.datums, lambda v: v <= sek, kom, r.game_id, no),
                                             kom_nos(kom)), ""],
                "atkartojums": atk_,
                "yt": f"2 goals in {sek} seconds 😳 {kom_nos(kom)}",
                "yt_var": [f"The {kom_nos(kom)} scored twice in {sek} seconds",
                           f"{sek} seconds, 2 goals – the {kom_nos(kom)} struck fast",
                           f"2 goals in {sek} seconds: the {kom_nos(kom)} didn't wait"],
            })
            try:
                _ip_pielikt(out[-1], *_ip_atri(D, va, divi, kom, r.home_team, io, sek, out[-1]["atsl"]))
            except Exception:                                         # noqa: BLE001
                pass
        # I – uzvara, esot pārspētiem metienos par 15+
        try:
            hm, am = int(r.home_sog_total), int(r.away_sog_total)
        except (TypeError, ValueError):
            continue
        u_met, z_met = (hm, am) if uzv == r.home_team else (am, hm)
        if z_met - u_met >= 15:
            starp = z_met - u_met
            biez = sum(v >= starp for v in h_met) / nh if h_met else 50
            pct = float(np.mean([v < starp for _, v in s_met])) if s_met else 0.9
            n_met = max(1, sum(v >= starp for _, v in s_met))
            rindas = []
            for p_ in (1, 2, 3):
                hk, ak = getattr(r, f"home_sog_p{p_}"), getattr(r, f"away_sog_p{p_}")
                hg_, ag_ = getattr(r, f"home_p{p_}"), getattr(r, f"away_p{p_}")
                us, zs = (hk, ak) if uzv == r.home_team else (ak, hk)
                ug, zg = (hg_, ag_) if uzv == r.home_team else (ag_, hg_)
                rindas.append((f"P{p_}", f"shots {int(us)}–{int(zs)}", f"goals {int(ug)}–{int(zg)}"))
            out.append({
                "atsl": f"metieni:{r.game_id}", "garums": starp, "aktiva": False, "datums": r.datums,
                "retums": _retums_no_biezuma(biez), "slav": 0.6, "sv": _sv(D, r.datums),
                "teksts": f"{kom_nos(uzv)} uzvarēja {rez}, lai gan metieni {u_met}–{z_met} ({dat(r.datums)})",
                "hook": [f"OUTSHOT {z_met}–{u_met}", "AND WON"], "v1": KOMANDAS.get(uzv, ("", uzv))[0], "vards": kom_nos(uzv), "badge": uzv,
                "skaitlis": f"{u_met} vs {z_met}", "skaitlis_apaksa": f"shots, but won {rez}",
                "saraksts_virs": "SHOTS & GOALS BY PERIOD", "rindas": rindas,
                "kopsavilkums": f"FINAL: {uzv} {rez} {zaud}",
                "k_skaitlis": f"−{starp}", "konteksts": ["THE BIGGEST SHOT GAP IN ANY WIN THIS SEASON" if pct >= 0.995 else
                                                          f"BIGGER SHOT GAP THAN {pct * 100:.0f}% OF WINS THIS SEASON",
                                                          f"Wins outshot by {starp}+ this season: {n_met}"],
                "nakamais": None,
                "runa": [f"The {kom_nos(uzv)} were outshot {z_met} to {u_met}, and still beat the {kom_nos(zaud)}.",
                         f"Final score: {i.get('gf')} to {i.get('ga')}.",
                         ("The biggest shot gap in any win this season." if pct >= 0.995 else
                          f"That's a bigger shot gap than {pct * 100:.0f} percent of wins this season.")
                         + _atkartojums_teik(atk_ := _atkartojums(k_met, r.datums, lambda v: v >= starp, uzv, r.game_id, no),
                                             kom_nos(uzv)), ""],
                "atkartojums": atk_,
                "yt": f"Outshot {z_met}–{u_met}… and WON 🤯",
                "yt_var": [f"Outshot {z_met}–{u_met}… and WON", f"Outshot {z_met}–{u_met} and still won – how?",
                           f"The {kom_nos(uzv)} got outshot {z_met}–{u_met}… and won anyway"],
            })
            try:
                _ip_pielikt(out[-1], *_ip_metieni(D, r.game_id, uzv, out[-1]["atsl"]))
            except Exception:                                         # noqa: BLE001
                pass
    for c in out:                                                     # komanda to jau darījusi agrāk šosezon → "· 2ND TIME"
        a = c.get("atkartojums")
        if a and a.get("pedeja") and c.get("hook"):
            c["hook"] = list(c["hook"][:-1]) + [f"{c['hook'][-1]}  ·  {_kartas(a['k_kom']).upper()} TIME"]
            c["teksts"] += f"  [{_atkartojums_marka(a)} šosezon]"
    return out


def f_tiesnesi(D):
    """J: stingrākais tiesnesis sezonā (sodi spēlē) – vislabāk mēneša pēdējā piektdienā."""
    t = D["tie"]
    if not len(t) or "loma" not in t:
        return []
    t = t[t["loma"].astype(str) == "referee"]
    g = t.groupby("vards").agg(sp=("game_id", "nunique"), pen=("pen_total", "sum"))
    g = g[g["sp"] >= 5]
    if len(g) < 5:
        return []
    g["pg"] = g["pen"] / g["sp"]
    g = g.sort_values("pg", ascending=False)
    vid = t.drop_duplicates("game_id")["pen_total"].mean()
    top = g.index[0]
    lidz = pd.Timestamp(D["lidz"])
    menesa_beigas = (lidz + pd.offsets.MonthEnd(0) - lidz).days <= 8
    vv = top.split(" ", 1)
    return [{
        "atsl": f"tiesnesis:{top}:{lidz:%Y-%m}", "garums": round(float(g["pg"].iloc[0]), 1), "aktiva": False, "datums": D["lidz"],
        "retums": 0.55, "slav": 0.45, "sv": 1.0 if menesa_beigas else 0.25,
        "teksts": f"Stingrākais tiesnesis: {top} – {g['pg'].iloc[0]:.1f} sodi spēlē (vid. {vid:.1f})" + (" ← mēneša beigas" if menesa_beigas else ""),
        "hook": ["THE STRICTEST", "REFEREE"], "v1": vv[0] if len(vv) > 1 else "", "vards": vv[-1], "badge": "",
        "skaitlis": f"{g['pg'].iloc[0]:.1f}", "skaitlis_apaksa": "penalties per game",
        "saraksts_virs": "MOST PENALTIES PER GAME", "rindas": [(str(k), f"{int(r_['sp'])} GP", f"{r_['pg']:.1f}") for k, r_ in g.head(6).iterrows()],
        "kopsavilkums": f"LEAGUE AVERAGE: {vid:.1f} PER GAME",
        "k_skaitlis": f"+{(g['pg'].iloc[0] / vid - 1) * 100:.0f}%", "konteksts": ["MORE PENALTIES THAN THE LEAGUE AVERAGE", f"Season to date · min. 5 games"],
        "nakamais": None,
        "runa": [f"The strictest referee in the NHL this season: {top}.",
                 f"{g['pg'].iloc[0]:.1f} penalties per game. League average: {vid:.1f}.",
                 f"That's {(g['pg'].iloc[0] / vid - 1) * 100:.0f} percent more than average.", ""],
        "yt": f"The strictest referee in the NHL this season 🦓",
        "yt_var": ["The strictest referee in the NHL this season", "Which NHL ref calls the most penalties this season?"],
    }]


RETUMS_MIN = 0.45          # zem šī – notiek bieži (vairāk nekā ~20× sezonā vai īsa sērija) → "(bieži)" un saraksta beigās
SPELU_KOMANDU_FAKTI = ("kom_uzv", "kom_zaud", "comeback", "periods", "atri", "metieni")


FAKTI_SERIJAS = True             # False – sēriju detektori netiek palaisti (ShortsB: sērijas – Streak watch video; jāizslēdz
                                 # PIRMS "viens spēlētājs – viens fakts", citādi sērija izspiež spēlētāja lielo spēli un pēc tam
                                 # pati tiek izmesta)
FAKTI_LIDZIGI_BONUSS = 5         # +vērtējums par katru līdzīgo faktu tai pašai komandai / spēlētājam nedēļā (apvienots)


def _fakta_kat(c):
    k_ = str(c["atsl"]).split(":")[0]
    return "liela" if k_ == "liela_duo" else k_


def _fakta_gid(c):
    a_ = str(c["atsl"]).split(":")
    return a_[2] if a_[0] in ("liela", "liela_duo", "vartsargs") and len(a_) > 2 else (a_[1] if len(a_) > 1 else "")


def _lidzigs_teik(c, x):
    """Līdzīgā fakta teikums galvenā fakta stāstam: "Earlier this week, he had 2 goals and 2 assists against the Flames." """
    s_ = re.split(r"(?<=[.!?])\s+", str(x["runa"][0]).strip())[0].rstrip(".!? ")
    k_ = _fakta_kat(c)
    if _fakta_gid(c) == _fakta_gid(x):
        kur = "In the same game"
    else:
        kur = "Earlier this week" if str(x["datums"]) < str(c["datums"]) else "Later in the week"
    if k_ == "liela" and ":" in s_:                                  # "Adrian Kempe: 3 goals and 1 assist against …"
        pre, rest = s_.split(":", 1)
        c_pre = str(c["runa"][0]).split(":", 1)[0].strip()
        subj = ("they" if " and " in pre else "he") if pre.strip() == c_pre else pre.strip()
        s_ = f"{subj} had {rest.strip()}"
    elif k_ == "vartsargs":
        pilns = f"{x.get('v1') or ''} {x.get('vards') or ''}".strip()
        if pilns and s_.startswith(pilns):
            s_ = "he" + s_[len(pilns):]
    else:
        nos = f"The {kom_nos(x.get('badge'))} "
        if s_.startswith(nos):
            s_ = "they " + s_[len(nos):]
    return f"{kur}, {s_}."


def _lidzigi_apvienot(c):
    """Tā paša veida fakti tai pašai komandai / spēlētājam nedēļā → viens fakts: kartītē "TWICE THIS WEEK" / "ONE MORE
    THIS WEEK", balsī pēc galvenā teikuma – arī pārējie (kopš 11.11.2026)."""
    ll = sorted(c["lidzigi"], key=lambda x: str(x["datums"]))
    n = 1 + len(ll)
    h = [str(x) for x in (c.get("hook") or [""])]
    vienadi = all(str((x.get("hook") or [""])[0]) == h[0] for x in ll) or \
        (_fakta_kat(c) == "vartsargs" and all(list(x.get("hook") or [])[1:] == h[1:] for x in ll))
    piez = ({2: "TWICE", 3: "3 TIMES"}.get(n, f"{n} TIMES") if vienadi else
            {2: "ONE MORE", 3: "TWO MORE"}.get(n, f"{n - 1} MORE")) + " THIS WEEK"
    c["hook"] = h[:-1] + [f"{h[-1]}  ·  {piez}"] if len(h) > 1 else h + [piez]
    c["lidz_txt"] = piez
    c["runa"] = list(c["runa"])
    c["runa"][0] = (str(c["runa"][0]).rstrip() + " " + " ".join(_lidzigs_teik(c, x) for x in ll)).strip()
    c["teksts"] = str(c["teksts"]) + f"  (+ šonedēļ vēl: " + "; ".join(str(x["teksts"]).split("  (")[0] for x in ll) + ")"
    c["vert"] = c["vert"] + FAKTI_LIDZIGI_BONUSS * len(ll)


def fakti_kandidati(D, mape_video):
    kand = []
    det = (f_serijas, f_komandu_serijas) if FAKTI_SERIJAS else ()
    for f in det + (f_lielas_speles, f_vartsargi, f_speles):          # tiesneši – atsevišķs mēneša video
        try:
            kand += f(D)
        except Exception as ex:                                       # noqa: BLE001
            print(f"  (detektors {f.__name__} izlaists: {type(ex).__name__}: {ex})")
    # atkārtojumu sods: tas pats temats pēdējās 28 dienās (sērijām – ja nav kļuvusi ≥ 3 garāka)
    vest = []
    p = os.path.join(mape_video, FAKTU_VESTURE)
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            vest = json.load(f)
    robeza = (pd.Timestamp.now() - timedelta(days=28)).strftime("%Y-%m-%d")
    for c in kand:
        # komandu / spēļu faktiem "slavenība" ne lielāka par 0,5 (citādi bieži notikumi izlec augšā)
        slav = min(c["slav"], 0.5) if c["atsl"].split(":")[0] in SPELU_KOMANDU_FAKTI else c["slav"]
        r_ = min(1, c["retums"])
        c["biezi"] = r_ < RETUMS_MIN
        # retums svarīgāks: 55 % retums + 25 % slavenība + 20 % svaigums; aktīva sērija +8 (ja nav ikdienišķa)
        c["vert"] = 100 * (0.55 * r_ + 0.25 * min(1, slav) + 0.2 * c["sv"]) + (8 if c["aktiva"] and not c["biezi"] else 0)
        if c["biezi"]:
            c["vert"] -= 25                                           # notiek bieži – nav video vērts
            c["teksts"] += "  (bieži)"
        for v in vest:
            if v["atsl"] == c["atsl"] and v["datums"] >= robeza and c["garums"] < v["garums"] + 3:
                c["vert"] -= 40
                c["teksts"] += "  (jau bija)"
        # sērijām – garums atšķir (citādi visas garās sērijas "100"); vēla atspēlēšanās – bonuss. Augšējās robežas nav.
        if c["atsl"].split(":")[0] in ("points_serija", "goals_serija", "kom_uzv", "kom_zaud") and not c["biezi"]:
            c["vert"] += min(12.0, 0.6 * float(c.get("garums") or 0)) + (3 if "EVERY GAME THIS SEASON" in str(c.get("izcelt_txt", "")) else 0)
        c["vert"] = round(max(0.0, float(c["vert"])) + c.get("bonuss", 0))
    kand.sort(key=lambda c: (c["biezi"], -c["vert"]))                # ikdienišķie vienmēr saraksta beigās
    # viens spēlētājs / komanda – tikai viens (labākais) fakts; nākamie no saraksta paceļas augstāk
    def vienumi(c):
        a_ = str(c["atsl"]).split(":")
        if a_[0] == "liela_duo":
            return {"sp:" + x for x in a_[1].split("-")}
        if a_[0].endswith("_serija") or a_[0] in ("liela", "vartsargs"):
            return {"sp:" + a_[1]}
        if a_[0] in ("kom_uzv", "kom_zaud"):
            return {"kom:" + a_[1]}
        return {str(c["atsl"])}
    # Kopš 11.11.2026: TĀ PAŠA VEIDA fakts tam pašam spēlētājam / komandai (piem. divi hat tricki, divreiz 4 vārti periodā)
    # netiek izmests, bet apvienots ar labāko – kartītē "TWICE THIS WEEK", balsī abi (_lidzigi_apvienot)
    redz, kom_kat, uniq = {}, {}, []
    for c in kand:
        v_ = vienumi(c)
        k_ = _fakta_kat(c)
        cits = next((redz[x] for x in v_ if x in redz), None)
        if cits is None and k_ in SPELU_KOMANDU_FAKTI:
            cits = kom_kat.get((c.get("badge"), k_))
        if cits is not None:
            if _fakta_kat(cits) == k_:
                cits.setdefault("lidzigi", []).append(c)
            continue
        for x in v_:
            redz[x] = c
        if k_ in SPELU_KOMANDU_FAKTI:
            kom_kat[(c.get("badge"), k_)] = c
        uniq.append(c)
    for c in uniq:
        if c.get("lidzigi"):
            _lidzigi_apvienot(c)
    kand = sorted(uniq, key=lambda c: (c["biezi"], -c["vert"]))
    # dažādībai: no katras kategorijas (atsl sākums) ne vairāk kā 3 kandidāti
    skaits, out = {}, []
    for c in kand:
        k_ = c["atsl"].split(":")[0]
        skaits[k_] = skaits.get(k_, 0) + 1
        if skaits[k_] <= 3:
            out.append(c)
    return out


def fakti_saraksts(kand, n=12):
    print(f"\n {'#':>2}  VĒRT.  FAKTS")
    for i, c in enumerate(kand[:n], 1):
        print(f" {i:>2}   {c['vert']:>3}   {c['teksts']}" + ("  ▶ AKTĪVA" if c["aktiva"] else ""))
    print(f"\nVideo: python {skripts()} --veids fakts --fakts <numurs>   (vai --fakts auto)")


def veids_fakts(m, a):
    D = fakti_dati(a.lidz)
    kand = fakti_kandidati(D, a.mape)
    if not kand:
        print("Šonedēļ nav atrasts neviens fakts.")
        return None
    if a.fakts in (None, "", "auto"):
        izv = kand[0]
        if a.fakts is None:
            fakti_saraksts(kand)
            print(f"\n(--fakts nav norādīts → izmantoju #1)")
    else:
        try:
            izv = kand[int(a.fakts) - 1]
        except (ValueError, IndexError):
            fakti_saraksts(kand)
            print(f"\nNav fakta ar numuru {a.fakts}.")
            return None
    c = izv
    lidz = D["lidz"]
    kartes = [{"tips": "fakts_hook", "ilgums": 3.4, **c},
              {"tips": "fakts_saraksts", "ilgums": 2.6 + 0.22 * min(9, len(c["rindas"])), **c},
              {"tips": "fakts_konteksts", "ilgums": 4.0, **c}]
    runa = [c["runa"][0], c["runa"][1], c["runa"][2]]
    if c.get("nakamais"):
        kartes.append({"tips": "fakts_nakamais", "ilgums": 3.6, **c})
        runa.append(c["runa"][3])
    runa.append("Follow for weekly NHL stats.")
    kr = kkrasa(c["badge"]) if c.get("badge") else ZILS
    return {
        "intro": None, "kartes": kartes,
        "outro": {"rindas": [("THE NHL WEEK", BALTS), ("IN NUMBERS.", DZELTENS)],
                  "info": [f"Stats through {dat(lidz, True)}", f"Season {sezonas_txt(D['sezona'])}"]},
        "zimogs": f"STATS THROUGH {dat(lidz, True).upper()}", "runa": runa, "lidz": lidz,
        "periods": f"through {dat(lidz, True)} (fact date {dat(c['datums'], True)})",
        "virsraksts": c["yt"],
        "saraksts": [c["teksts"]] + [f"{x[0]}  {x[1]}  {x[2]}" for x in c["rindas"]] + [c["kopsavilkums"]],
        "apraksts": " ".join(x for x in c["runa"] if x),
        "nosaukums": f"fakts_{lidz}",
        "thumb": {"tag": "NHL  ·  THE WEEK IN NUMBERS", "hook": c.get("th_hook") or c["hook"][:2], "vards": c["vards"], "badge": c["badge"],
                  "skaitlis": c["skaitlis"], "kr": DZELTENS if c["aktiva"] else ZALS, "apaksa": c["skaitlis_apaksa"], "datums": lidz},
        "fakts_atsl": {"atsl": c["atsl"], "garums": c["garums"], "teksts": c["teksts"]},
        "_kr": kr,
    }


VEIDI["fakts"] = veids_fakts


# ================================================================ mēneša pēdējā piektdiena: tiesnešu mēneša pārskats

REF_VESTURE = "tiesnesi_vesture.json"
MENESI_EN = ["", "JANUARY", "FEBRUARY", "MARCH", "APRIL", "MAY", "JUNE", "JULY", "AUGUST", "SEPTEMBER", "OCTOBER",
             "NOVEMBER", "DECEMBER"]


def _ref_speles(t):
    """Viena rinda katrai spēlei (tikai regulārā sezona un izslēgšanas spēles) + tās divi tiesneši."""
    t = t[t["loma"].astype(str) == "referee"].copy()
    t = t[t["game_id"].astype(str).str[4:6].isin(["02", "03"])]
    for k in ("pen_home", "pen_away", "pen_total", "pen_p1", "pen_p2", "pen_p3"):
        t[k] = pd.to_numeric(t[k], errors="coerce").fillna(0)
    refs = t.groupby("game_id")["vards"].apply(lambda x: " & ".join(sorted(x.astype(str))))
    g = t.drop_duplicates("game_id").set_index("game_id")
    g["tiesnesi"] = refs
    return t, g.reset_index()


def _n(x):
    v = pd.to_numeric(x, errors="coerce")
    return 0 if pd.isna(v) else int(v)


# beigu teksti (nejauši; iepriekšējā mēneša variants neatkārtojas). {top} {TOPS} {NEXT} {Next} {low}
# maigākais tiesnesis: (saraksta josla, balss teikums, verdikta birka)
REF_MAIGS = [
    ("LET THEM PLAY", "Let them play.", "Let them play"),
    ("WHISTLE IN THE POCKET", "The whistle stays in his pocket.", "Whistle in the pocket"),
    ("FEWER WHISTLES", "Fewer whistles, more hockey.", "Fewer whistles, more hockey"),
    ("PLAY ON", "He lets the game flow.", "Play on"),
    ("NO CHEAP CALLS", "No cheap calls on his watch.", "No cheap calls"),
    ("KEEPS IT MOVING", "He keeps the game moving.", "Keeps it moving"),
]

REF_OUTRO = [
    {"id": "fair", "r": ("STRICT REFS:", "FAIR OR TOO MUCH?"), "k": "FAIR OR TOO MUCH?", "k2": "Tell us in the comments",
     "v": "Strict refs: fair, or too much? Tell us in the comments."},
    {"id": "crazy", "r": ("WHICH REF", "DRIVES YOU CRAZY?"), "k": "NAME THE REF", "k2": "Who frustrates you the most?",
     "v": "Which ref drives you crazy? Name him in the comments."},
    {"id": "play", "r": ("SHOULD REFS", "LET THEM PLAY?"), "k": "YES OR NO?", "k2": "Comment below",
     "v": "Should refs put the whistle away and let them play? Yes or no, comment below."},
    {"id": "worst", "r": ("WORST CALL", "OF THE MONTH?"), "k": "WORST CALL?", "k2": "Drop it in the comments",
     "v": "What was the worst call you saw this month? Drop it in the comments."},
    {"id": "again", "r": ("{TOPS} ON TOP", "AGAIN IN {NEXT}?"), "k": "YES OR NO?", "k2": "Predict it in the comments",
     "v": "Will {top} top the list again in {Next}? Predict it in the comments."},
    {"id": "playoff", "r": ("STRICT OR LENIENT", "IN A PLAYOFF GAME?"), "k": "STRICT OR LENIENT?", "k2": "Comment below",
     "v": "Strict ref or let-them-play ref: who do you want in a playoff game? Comment below."},
    {"id": "lenient", "r": ("IS {LOWS}", "TOO LENIENT?"), "k": "YES OR NO?", "k2": "Comment below",
     "v": "Is {low} too lenient, or just right? Comment below."},
]


def _ref_nakama_spele(refs, lidz_arg):
    """Tuvākā plānotā spēle kādam no tiesnešiem (tiesnesi_planotie.csv) – tikai, ja video veido 'tagad' (bez --lidz)."""
    if lidz_arg:
        return None
    try:
        pl = _lasit("tiesnesi_planotie.csv")
        if not len(pl):
            return None
        pl = pl[pl["loma"].astype(str) == "referee"].copy()
        pl["t"] = pd.to_datetime(pl["sakums_utc"], utc=True, errors="coerce")
        tagad_ = pd.Timestamp.now(tz="UTC")
        pl = pl[(pl["t"] >= tagad_) & (pl["t"] <= tagad_ + timedelta(days=8))]
        for ref in refs:
            x = pl[pl["vards"].astype(str) == ref].sort_values("t")
            if len(x):
                r_ = x.iloc[0]
                return ref, r_["away_team"], r_["home_team"], r_["t"].tz_convert("America/New_York")
    except Exception:                                                 # noqa: BLE001
        return None
    return None


REF_SARAKSTS = 8          # tiesnešu video sarakstu garums (8 rindas = pilns ekrāns; citi saraksti – 2 rindas īsāki)


def veids_tiesnesi(m, a):
    import random
    t_all = _lasit("tiesnesi.csv")
    if not len(t_all):
        print("Nav sezonas/tiesnesi.csv")
        return None
    if a.lidz:
        t_all = t_all[t_all["datums"] <= a.lidz]
    lidz = pd.Timestamp(t_all["datums"].max())
    if a.menesis:
        men = pd.Period(a.menesis, "M")
    else:
        men = pd.Period(lidz, "M") if lidz.day >= 20 else pd.Period(lidz, "M") - 1
    no_, lidz_m = men.start_time.strftime("%Y-%m-%d"), men.end_time.strftime("%Y-%m-%d")
    t = t_all[(t_all["datums"] >= no_) & (t_all["datums"] <= lidz_m)]
    rows, g = _ref_speles(t)
    if len(g) < 25:
        print(f"{men}: tikai {len(g)} spēles ar tiesnešu datiem – par maz mēneša pārskatam.")
        return None
    beigas = min(pd.Timestamp(g["datums"].max()), men.end_time)
    pilns = beigas.normalize() >= men.end_time.normalize() - timedelta(days=1)
    MEN = MENESI_EN[men.month]
    NEXT = MENESI_EN[(men + 1).month]
    vid = g["pen_total"].mean()
    gid_m = set(g["game_id"].astype(str))
    sp_all = _lasit("speles.csv")
    sp_m = sp_all[sp_all["game_id"].astype(str).isin(gid_m)].copy() if len(sp_all) else pd.DataFrame()
    pl_all = _lasit("speletaji.csv")
    pl_m = pl_all[pl_all["game_id"].astype(str).isin(gid_m)].copy() if len(pl_all) else pd.DataFrame()

    # tiesneši: spēles un sodi spēlē
    r = rows.groupby("vards").agg(sp=("game_id", "nunique"), pen=("pen_total", "sum"))
    min_sp = int(max(3, np.ceil(0.5 * r["sp"].median())))
    r = r[r["sp"] >= min_sp].copy()
    if len(r) < 8:
        print(f"{men}: par maz tiesnešu ar ≥ {min_sp} spēlēm.")
        return None
    r["pg"] = r["pen"] / r["sp"]
    strict = r.sort_values(["pg", "sp"], ascending=[False, False]).head(REF_SARAKSTS)
    lenient = r.sort_values(["pg", "sp"], ascending=[True, False]).head(REF_SARAKSTS - 2)
    top, low = strict.index[0], lenient.index[0]
    top_pg, low_pg = strict["pg"].iloc[0], lenient["pg"].iloc[0]
    rind = lambda df: [(str(k), f"{int(x['sp'])} GP", f"{x['pg']:.1f}") for k, x in df.iterrows()]          # noqa: E731

    # salīdzinājumi – tikai šīs sezonas ietvaros (sezona sākas septembrī)
    sez_sak = pd.Timestamp(year=men.year if men.month >= 9 else men.year - 1, month=9, day=1).strftime("%Y-%m-%d")
    t_sez = t_all[(t_all["datums"] >= sez_sak) & (t_all["datums"] < no_)]
    hg = _ref_speles(t_sez)[1] if len(t_sez) else pd.DataFrame()
    sez_txt = f"{int(sez_sak[:4])}-{str(int(sez_sak[:4]) + 1)[2:]}"

    kopa = {"pill_hook": f"NHL  ·  MONTHLY REFEREE REPORT", "badge": "", "aktiva": False}
    maigs = random.choice(REF_MAIGS)         # (josla, balss teikums, verdikta birka) – viens variants visam video
    kartes = [
        {"tips": "fakts_hook", "ilgums": 3.4, **kopa, "hook": [MEN, "REFEREE REPORT"], "v1": "WHO CALLED THE MOST", "vards": "PENALTIES?"},
        {"tips": "fakts_saraksts", "ilgums": 3.9, **kopa, "saraksts_virs": "STRICTEST · PENALTIES PER GAME", "pill_kr": SARKANS,
         "vards_w": 430, "vards_kr": BALTS, "rindas": rind(strict), "kopsavilkums": f"LEAGUE AVERAGE: {vid:.1f} PER GAME"},
        {"tips": "fakts_saraksts", "ilgums": 3.3, **kopa, "saraksts_virs": f"MOST LENIENT · {maigs[0]}", "pill_kr": ZALS,
         "vards_w": 430, "vards_kr": BALTS, "rindas": rind(lenient), "kopsavilkums": f"LEAGUE AVERAGE: {vid:.1f} PER GAME"},
    ]
    runa = [f"{MEN.capitalize()} referee report. Who called the most penalties in the NHL this month?",
            f"The strictest: {top}, {top_pg:.1f} penalties per game. League average: {vid:.1f}.",
            f"The most lenient: {low}, only {low_pg:.1f} per game. {maigs[1]}"]
    ri = {"stingr": 1, "maigs": 2}                                    # runa indeksi jaunajam izskatam (ShortsB, kopš 09.12.2026)

    # ---- 1) stingrākais pret vidējo
    pct = (top_pg / vid - 1) * 100
    kartes.append({"tips": "fakts_konteksts", "ilgums": 4.0, **kopa, "pill_k": "STRICTEST VS AVERAGE", "k_skaitlis": f"+{pct:.0f}%",
                   "konteksts": [f"MORE PENALTIES WITH {top.upper()} ON THE ICE", f"{top_pg:.1f} per game vs league average {vid:.1f}"]})
    runa.append(f"With {top} on the ice, teams took {pct:.0f} percent more penalties than average.")
    ri["pct"] = len(runa) - 1

    # ---- 2) stingrākā tiesneša mēnesis pa spēlēm
    rt = rows[rows["vards"] == top].sort_values("datums")
    if len(rt) >= 3:
        virs = int((rt["pen_total"] > vid).sum())
        mx = rt.loc[rt["pen_total"].idxmax()]
        uzv_txt = top.split()[-1].upper()
        kartes.append({"tips": "fakts_saraksts", "ilgums": 3.8, **kopa, "saraksts_virs": f"{uzv_txt} · GAME BY GAME",
                       "pill_kr": SARKANS, "vards_w": 240, "vards_kr": PELEKS, "nav_reitings": True,
                       "rindas": [(dat(x["datums"]), f"{x['away_team']} @ {x['home_team']}", f"{int(x['pen_total'])}")
                                  for _, x in rt.tail(REF_SARAKSTS).iterrows()],
                       "kopsavilkums": f"{virs} OF {len(rt)} GAMES ABOVE AVERAGE"})
        vel_txt = (f"His busiest night was the wildest game of the month. More on that next."
                   if str(mx["game_id"]) == str(g.sort_values("pen_total", ascending=False).iloc[0]["game_id"]) else
                   f"His busiest night: {int(mx['pen_total'])} penalties, {kom_nos(mx['away_team'])} at {kom_nos(mx['home_team'])}.")
        runa.append(reta_frase(REF_GAME_BY_GAME, veids="tiesnesi", n=2).format(n=virs, m=len(rt)) + " " + vel_txt)
        ri["gbg"] = len(runa) - 1

    # ---- 3) trakākā spēle + padziļināti (periodi, vairākums, rezultāts)
    w = g.sort_values("pen_total", ascending=False).iloc[0]
    H_, A_ = str(w["home_team"]), str(w["away_team"])
    ws = sp_m[sp_m["game_id"].astype(str) == str(w["game_id"])]
    ws = ws.iloc[0] if len(ws) else None
    rez_txt, rez_runa, uzv = "", "", None
    if ws is not None:
        hg_, ag_ = _n(ws["home_total"]), _n(ws["away_total"])
        if hg_ != ag_:
            uzv = H_ if hg_ > ag_ else A_
            pap = {"OT": " in overtime", "SO": " in a shootout"}.get(str(ws.get("spele_beidzas", "")), "")
            rez_txt = f"Final: {kom_nos(uzv)} won {max(hg_, ag_)}–{min(hg_, ag_)}" + (f" ({ws['spele_beidzas']})" if pap else "")
            rez_runa = f"The {kom_nos(uzv)} won {max(hg_, ag_)} to {min(hg_, ag_)}{pap}."
    kartes.append({"tips": "fakts_konteksts", "ilgums": 4.0, **kopa, "pill_k": "THE WILDEST GAME", "k_skaitlis": f"{int(w['pen_total'])}",
                   "konteksts": ["PENALTIES IN ONE GAME", f"Game: {kom_nos(A_)} @ {kom_nos(H_)} · {dat(w['datums'])}",
                                 f"Referees: {w['tiesnesi'].replace(' & ', ' · ')}"]})
    runa.append(f"The wildest game of the month: {int(w['pen_total'])} penalties, {kom_nos(A_)} at {kom_nos(H_)}. "
                f"Referees: {w['tiesnesi'].replace(' & ', ' and ')}.")
    ri["wild"] = len(runa) - 1
    if ws is not None:
        per_r, per_ah = [], []
        for i, nos in enumerate(("1ST PERIOD", "2ND PERIOD", "3RD PERIOD", "OVERTIME")):
            sfx = f"p{i + 1}" if i < 3 else "ot"
            a_, h_ = _n(ws.get(f"away_pen_{sfx}")), _n(ws.get(f"home_pen_{sfx}"))
            if i < 3 or a_ + h_:
                per_r.append((nos, f"{A_} {a_}  ·  {H_} {h_}", f"{a_ + h_}"))
                per_ah.append((["1ST", "2ND", "3RD", "OT"][i], a_, h_))
        pim_a, pim_h = _n(ws.get("away_pim_total")), _n(ws.get("home_pim_total"))
        ip_ = int(np.argmax([_n(x[2]) for x in per_r]))
        kartes.append({"tips": "fakts_saraksts", "ilgums": 3.8, **kopa, "saraksts_virs": "THE WILDEST GAME · PERIOD BY PERIOD",
                       "pill_kr": ZILS, "vards_w": 300, "vards_kr": PELEKS, "nav_reitings": True, "rindas": per_r,
                       "kopsavilkums": f"PIM: {A_} {pim_a}  ·  {H_} {pim_h}"})
        runa.append(reta_frase(REF_PERIODI, veids="tiesnesi", n=2).format(
            per=["first", "second", "third", "overtime"][ip_] + ("" if ip_ == 3 else " period"), k=per_r[ip_][2])
            + f" {pim_a + pim_h} penalty minutes in total.")
        ri["per"] = len(runa) - 1
        ppg_a, ppo_a, ppg_h, ppo_h = (_n(ws.get(k)) for k in ("away_ppg", "away_pp_opp", "home_ppg", "home_pp_opp"))
        kont = ["POWER-PLAY GOALS", f"Power play: {A_} {ppg_a}/{ppo_a} · {H_} {ppg_h}/{ppo_h}"]
        if rez_txt:
            kont.append(rez_txt)
        if len(pl_m):
            px = pl_m[pl_m["game_id"].astype(str) == str(w["game_id"])].copy()
            px["pim"] = pd.to_numeric(px["pim"], errors="coerce").fillna(0)
            if len(px) and px["pim"].max() >= 4:
                p0 = px.loc[px["pim"].idxmax()]
                kont.append(f"Most PIM: {p0['vards']} ({p0['team']}) · {int(p0['pim'])} min")
        kont = kont[:4]
        if ppg_a + ppg_h == 0:
            vr = "And yet: zero power-play goals. Nobody cashed in."
        else:
            lab = A_ if (ppg_a / max(1, ppo_a), ppg_a) >= (ppg_h / max(1, ppo_h), ppg_h) else H_
            g_, o_ = (ppg_a, ppo_a) if lab == A_ else (ppg_h, ppo_h)
            vr = f"{ppg_a + ppg_h} power-play goals. The {kom_nos(lab)} went {g_} for {o_}."
            if uzv:
                marza = abs(_n(ws["home_total"]) - _n(ws["away_total"]))
                pp_starp = (ppg_h - ppg_a) if uzv == H_ else (ppg_a - ppg_h)
                if pp_starp >= marza > 0:
                    vr += " The power play decided it."
        kartes.append({"tips": "fakts_konteksts", "ilgums": 4.2, **kopa, "pill_k": "DID THE WHISTLES DECIDE IT?",
                       "k_skaitlis": f"{ppg_a + ppg_h}", "konteksts": kont})
        if rez_runa and ppg_a + ppg_h and uzv == lab and "decided" not in vr:
            vr = vr.rstrip(".") + rez_runa.replace(f"The {kom_nos(uzv)} won", " and won")
            rez_runa = ""
        runa.append(vr + (" " + rez_runa if rez_runa else ""))
        ri["pp"] = len(runa) - 1

    # ---- 4) periodi visā līgā
    per = (g[["pen_p1", "pen_p2", "pen_p3"]].sum() / max(1, g["pen_total"].sum())).values
    per_n = g[["pen_p1", "pen_p2", "pen_p3"]].sum().values
    ip = int(np.argmax(per))
    kartes.append({"tips": "fakts_saraksts", "ilgums": 3.6, **kopa, "saraksts_virs": "WHEN DO THE WHISTLES COME?",
                   "pill_kr": ZILS, "vards_w": 330, "vards_kr": PELEKS, "nav_reitings": True,
                   "rindas": [(f"{p} PERIOD", f"{int(n_)} calls", f"{v * 100:.0f}%") for p, n_, v in zip(("1ST", "2ND", "3RD"), per_n, per)],
                   "kopsavilkums": f"TOTAL: {int(per_n.sum())} CALLS IN {len(g)} GAMES"})
    runa.append(reta_frase(REF_LIGA, veids="tiesnesi", n=2).format(per=["first", "second", "third"][ip], pct=f"{per[ip] * 100:.0f}"))
    ri["liga"] = len(runa) - 1

    # ---- papildainu kandidāti: (atslēga, interesantums, ainas dati, runa, teksts INFO)
    kand = []
    maj = g["pen_home"].sum() / max(1, g["pen_total"].sum())
    puse, sh = ("ROAD", 1 - maj) if maj < 0.5 else ("HOME", maj)
    kand.append(("majas", abs(maj - 0.5) / 0.05, {
        "pill_k": "HOME VS ROAD", "k_skaitlis": f"{sh * 100:.0f}%",
        "konteksts": [f"OF ALL PENALTIES WENT TO THE {puse} TEAM",
                      f"Home teams: {int(g['pen_home'].sum())} penalties · road teams: {int(g['pen_total'].sum() - g['pen_home'].sum())}",
                      f"{len(g)} games in {MEN.capitalize()}"]},
        f"{puse.capitalize()} teams took {sh * 100:.0f} percent of all penalties this month.", f"majas: {puse} {sh * 100:.0f}%"))
    km = pd.concat([g[["home_team", "pen_home"]].set_axis(["kom", "pen"], axis=1), g[["away_team", "pen_away"]].set_axis(["kom", "pen"], axis=1)])
    kg = km.groupby("kom")["pen"].agg(["mean", "count"])
    kg = kg[kg["count"] >= 4].sort_values("mean", ascending=False)
    knos = lambda k: kom_nos(k).upper() if len(kom_nos(k)) <= 14 else str(k)
    if len(kg) >= 10:
        k_vid = km["pen"].mean()
        kt, kc = kg.index[0], kg.index[-1]
        kand.append(("komanda", (kg["mean"].iloc[0] / k_vid - 1) / 0.35, {
            "tips2": "saraksts", "saraksts_virs": "MOST PENALIZED TEAMS", "pill_kr": SARKANS, "vards_w": 330, "vards_kr": BALTS,
            "rindas": [(knos(k), f"{int(x['count'])} GP", f"{x['mean']:.1f}") for k, x in kg.head(REF_SARAKSTS - 2).iterrows()],
            "kodi": [str(k) for k in kg.head(REF_SARAKSTS - 2).index],
            "kopsavilkums": f"TEAM AVERAGE: {k_vid:.1f} PER GAME"},
            f"The most penalized team this month: the {kom_nos(kt)}, {kg['mean'].iloc[0]:.1f} penalties per game.",
            f"komanda: {kt} {kg['mean'].iloc[0]:.1f}"))
        kand.append(("tirakie", (1 - kg["mean"].iloc[-1] / k_vid) / 0.35, {
            "tips2": "saraksts", "saraksts_virs": "MOST DISCIPLINED TEAMS", "pill_kr": ZALS, "vards_w": 330, "vards_kr": BALTS,
            "rindas": [(knos(k), f"{int(x['count'])} GP", f"{x['mean']:.1f}") for k, x in kg.tail(REF_SARAKSTS - 2).iloc[::-1].iterrows()],
            "kodi": [str(k) for k in kg.tail(REF_SARAKSTS - 2).iloc[::-1].index],
            "kopsavilkums": f"TEAM AVERAGE: {k_vid:.1f} PER GAME"},
            f"The most disciplined team: the {kom_nos(kc)}, only {kg['mean'].iloc[-1]:.1f} penalties per game.",
            f"tirakie: {kc} {kg['mean'].iloc[-1]:.1f}"))
    if len(sp_m) and "home_pp_opp" in sp_m:
        pp = pd.concat([sp_m[["home_team", "home_ppg", "home_pp_opp"]].set_axis(["kom", "g", "o"], axis=1),
                        sp_m[["away_team", "away_ppg", "away_pp_opp"]].set_axis(["kom", "g", "o"], axis=1)])
        pp[["g", "o"]] = pp[["g", "o"]].apply(pd.to_numeric, errors="coerce").fillna(0)
        pk = pp.groupby("kom")[["g", "o"]].sum()
        pk = pk[pk["o"] >= 12]
        if len(pk) >= 10:
            pk["pct"] = pk["g"] / pk["o"]
            pk = pk.sort_values(["pct", "g"], ascending=False)
            lg = pp["g"].sum() / max(1, pp["o"].sum())
            kt = pk.index[0]
            kand.append(("pp", (pk["pct"].iloc[0] / max(0.01, lg) - 1) / 0.6, {
                "tips2": "saraksts", "saraksts_virs": "WHO MADE THEM PAY? · POWER PLAY", "pill_kr": DZELTENS, "vards_w": 330, "vards_kr": BALTS,
                "rindas": [(knos(k), f"{int(x['g'])}/{int(x['o'])}", f"{x['pct'] * 100:.0f}%") for k, x in pk.head(REF_SARAKSTS - 2).iterrows()],
                "kodi": [str(k) for k in pk.head(REF_SARAKSTS - 2).index],
                "kopsavilkums": f"LEAGUE POWER PLAY: {lg * 100:.0f}%"},
                f"Who made them pay? The {kom_nos(kt)} scored on {pk['pct'].iloc[0] * 100:.0f} percent of their power plays.",
                f"pp: {kt} {pk['pct'].iloc[0] * 100:.0f}%"))
            # mazākums (PK): pretinieka vairākuma vārti / reizes mazākumā – sliktākie (kopš 09.11.2026)
            pkd = pd.concat([sp_m[["home_team", "away_ppg", "away_pp_opp"]].set_axis(["kom", "g", "o"], axis=1),
                             sp_m[["away_team", "home_ppg", "home_pp_opp"]].set_axis(["kom", "g", "o"], axis=1)])
            pkd[["g", "o"]] = pkd[["g", "o"]].apply(pd.to_numeric, errors="coerce").fillna(0)
            pkk = pkd.groupby("kom")[["g", "o"]].sum()
            pkk = pkk[pkk["o"] >= 12]
            if len(pkk) >= 10:
                pkk["pct"] = 1 - pkk["g"] / pkk["o"]
                pkk = pkk.sort_values(["pct", "g"], ascending=[True, False])
                lgk = 1 - lg
                kw = pkk.index[0]
                kand.append(("pk", (lgk - pkk["pct"].iloc[0]) / 0.08, {
                    "tips2": "saraksts", "saraksts_virs": "WHO COULDN'T KILL IT? · PENALTY KILL", "pill_kr": SARKANS, "vards_w": 330, "vards_kr": BALTS,
                    "rindas": [(knos(k), f"{int(x['o'] - x['g'])}/{int(x['o'])}", f"{x['pct'] * 100:.0f}%") for k, x in pkk.head(REF_SARAKSTS - 2).iterrows()],
                    "kodi": [str(k) for k in pkk.head(REF_SARAKSTS - 2).index],
                    "kopsavilkums": f"LEAGUE PENALTY KILL: {lgk * 100:.0f}%"},
                    f"And the worst penalty kill: the {kom_nos(kw)}, only {pkk['pct'].iloc[0] * 100:.0f} percent.",
                    f"pk: {kw} {pkk['pct'].iloc[0] * 100:.0f}%"))
    if len(pl_m) and "noraid" in pl_m:
        pl_m["noraid"] = pd.to_numeric(pl_m["noraid"], errors="coerce").fillna(0)
        pl_m["pim"] = pd.to_numeric(pl_m["pim"], errors="coerce").fillna(0)
        ps = pl_m.groupby("playerId").agg(vards=("vards", "last"), kom=("team", "last"), gp=("game_id", "nunique"),
                                          n=("noraid", "sum"), pim=("pim", "sum"))
        ps = ps[ps["n"] > 0].sort_values(["n", "pim"], ascending=False)
        if len(ps) >= 3:
            p0 = ps.iloc[0]
            kand.append(("speletajs", 0.6 + 0.15 * (p0["n"] - ps["n"].iloc[2]), {
                "tips2": "saraksts", "saraksts_virs": "MOST PENALIZED PLAYERS", "pill_kr": SARKANS, "vards_w": 470, "vards_kr": BALTS,
                "rindas": [(str(x["vards"]), f"{x['kom']} · {int(x['gp'])} GP", f"{int(x['n'])}") for _, x in ps.head(REF_SARAKSTS - 2).iterrows()],
                "kodi": [str(x["kom"]) for _, x in ps.head(REF_SARAKSTS - 2).iterrows()],
                "kopsavilkums": f"MINOR PENALTIES TAKEN IN {MEN}"},
                f"The most penalized player: {p0['vards']}, {int(p0['n'])} minor penalties in {int(p0['gp'])} games.",
                f"speletajs: {p0['vards']} {int(p0['n'])}"))
    if len(hg) >= 50:                                                  # šis mēnesis pret iepriekšējiem šīs sezonas mēnešiem
        hv = hg["pen_total"].mean()
        dz = (vid / hv - 1) * 100
        kand.append(("tendence", abs(dz) / 12, {
            "pill_k": f"{MEN} VS EARLIER THIS SEASON", "k_skaitlis": f"{'+' if dz >= 0 else '−'}{abs(dz):.0f}%",
            "konteksts": [f"{'MORE' if dz >= 0 else 'FEWER'} PENALTIES THAN EARLIER THIS SEASON",
                          f"{MEN.capitalize()}: {vid:.1f} per game · before: {hv:.1f}"]},
            f"Overall, {abs(dz):.0f} percent {'more' if dz >= 0 else 'fewer'} penalties than earlier this season.",
            f"tendence: {dz:+.0f}%"))

    # izvēle: 3 interesantākās (iepriekšējā mēnesī rādītās −0.5), vai --ref-ainas
    vest_p = os.path.join(a.mape, REF_VESTURE)
    vest = json.load(open(vest_p, encoding="utf-8")) if os.path.exists(vest_p) else []
    pag = set(vest[-1]["ainas"]) if vest else set()
    vert = {k: v - (0.5 if k in pag else 0) for k, v, *_ in kand}
    if a.ref_ainas:
        izv_k = [x.strip() for x in a.ref_ainas.split(",") if x.strip() in vert][:3]
    else:                                                             # PP un PK – vienmēr (kopš 09.11.2026) + 3 interesantākās citas
        izv_k = sorted((k for k in vert if k not in ("pp", "pk")), key=lambda k: -vert[k])[:3] + [k for k in ("pp", "pk") if k in vert]
    izv = [x for k in izv_k for x in kand if x[0] == k]
    for k, _, dati, rr, _ in izv:
        if dati.get("tips2") == "saraksts":
            kartes.append({"tips": "fakts_saraksts", "ilgums": 3.4, **kopa, **dati})
        else:
            kartes.append({"tips": "fakts_konteksts", "ilgums": 4.0, **kopa, **dati})
        runa.append(rr)

    # ---- beigas: tiesneša nākamā spēle (ja zināma), citādi nejaušs jautājums (ne tas pats, kas pagājušajā mēnesī)
    nak = _ref_nakama_spele([top, low] + list(strict.index[1:3]), a.lidz)
    if nak:
        ref, na, nh, nt = nak
        pg_ = r.loc[ref, "pg"]
        sur = ref.split()[-1].upper()
        diena = f"{nt:%a}".upper() + f" {dat(nt).upper()}"
        outro_id = "next"
        rindas_o = [(f"NEXT FOR {sur}:", BALTS), (f"{na} @ {nh} · {diena}", DZELTENS)]
        kom1, kom2 = f"OVER OR UNDER {pg_:.1f}?", "Penalties in that game – comment below"
        runa_o = (f"{ref} is back on the ice on {nt:%A}: {kom_nos(na)} at {kom_nos(nh)}. "
                  f"Over or under {pg_:.1f} penalties? Comment below.")
    else:
        pag_o = vest[-1].get("outro") if vest else None
        izv_o = random.choice([x for x in REF_OUTRO if x["id"] != pag_o])
        fmt = dict(top=top, TOPS=top.split()[-1].upper(), low=low, LOWS=low.split()[-1].upper(), NEXT=NEXT, Next=NEXT.capitalize())
        outro_id = izv_o["id"]
        rindas_o = [(izv_o["r"][0].format(**fmt), BALTS), (izv_o["r"][1].format(**fmt), DZELTENS)]
        kom1, kom2 = izv_o["k"].format(**fmt), izv_o["k2"].format(**fmt)
        runa_o = izv_o["v"].format(**fmt)
    runa.append(runa_o + " Follow for the monthly referee report.")

    # THE FINAL VERDICT
    verdikts = [vk("THE STRICTEST", top.upper(), [("PEN / GAME", f"{top_pg:.1f}"), ("GAMES", f"{int(strict['sp'].iloc[0])}")],
                   f"league average {vid:.1f}", random.choice(["Expect the whistle", "No free passes", "The box stays busy", "Keep your stick down",
                                                    "Power plays incoming", "Discipline wins tonight"]),
                   SARKANS, vizu="skaitlis", liels=f"+{pct:.0f}%")]
    if ws is not None:
        pp_tot = ppg_a + ppg_h
        birka_w = ("The power play decided it" if "decided it" in vr else
                   ("Nobody cashed in" if pp_tot == 0 else
                    random.choice(["Whistles everywhere", "A parade to the box", "Special teams night", "Nobody kept it clean"])))
        verdikts.append(vk("THE WILDEST GAME", f"{A_} @ {H_}  ·  {dat(w['datums']).upper()}",
                           [("PP GOALS", f"{pp_tot}/{ppo_a + ppo_h}"), ("PIM", f"{pim_a + pim_h}")],
                           rez_txt or f"Referees: {w['tiesnesi']}", birka_w, DZELTENS, vizu="skaitlis", liels=f"{int(w['pen_total'])}"))
    if nak:
        verdikts.append(vk("NEXT UP", ref.upper(), [("GAME", f"{na} @ {nh}"), ("HIS AVERAGE", f"{pg_:.1f}")],
                           diena, f"Over or under {pg_:.1f}?", ZILS, vizu="badge",
                           badge=nh, bkr=kkrasa(nh)))
    else:
        verdikts.append(vk("THE MOST LENIENT", low.upper(), [("PEN / GAME", f"{low_pg:.1f}"), ("GAMES", f"{int(lenient['sp'].iloc[0])}")],
                           f"league average {vid:.1f}", maigs[2], ZALS, vizu="skaitlis", liels=f"{low_pg:.1f}"))

    per_txt = f"{MEN.capitalize()} {men.year}" + ("" if pilns else f" (through {dat(beigas, True)})")
    zim = f"{MEN} {men.year}" + ("" if pilns else f" · THROUGH {dat(beigas).upper()}")
    # strukturēti dati ShortsB jaunajam izskatam (kopš 09.12.2026): saraksti, trakākā spēle, papildainu kandidāti, runa
    ref_r = lambda df: [{"vards": str(k), "sp": int(x["sp"]), "pen": int(x["pen"]), "pg": float(x["pg"])}   # noqa: E731
                        for k, x in df.iterrows()]
    _ref = {"men": str(men), "MEN": MEN, "gads": men.year, "NEXT": NEXT, "vid": float(vid), "top": top, "low": low,
            "top_pg": float(top_pg), "low_pg": float(low_pg), "pct": float(pct), "min_sp": min_sp, "n_speles": len(g),
            "pilns": bool(pilns), "beigas": beigas.strftime("%Y-%m-%d"), "strict": ref_r(strict), "lenient": ref_r(lenient),
            "maigs": list(maigs), "runa": list(runa), "ri": dict(ri), "kand": [{"k": k, "vert": float(vert[k]), "dati": d_, "runa": r_}
                                                                      for k, _, d_, r_, _ in kand],
            "pag": sorted(pag), "izv_k": list(izv_k), "outro": {"id": outro_id, "runa": runa_o, "komentars": kom1, "komentars2": kom2},
            "liga_per": {"pct": [float(x) for x in per], "n": [int(x) for x in per_n], "spele": len(g)}}
    if len(rt) >= 3:
        _ref["gbg"] = {"rindas": [{"datums": str(x["datums"]), "away": str(x["away_team"]), "home": str(x["home_team"]),
                                   "pen": int(x["pen_total"])} for _, x in rt.tail(REF_SARAKSTS).iterrows()],
                       "virs": int((rt["pen_total"] > vid).sum()), "m": len(rt), "max_gid": str(rt.loc[rt["pen_total"].idxmax(), "game_id"])}
    _ref["wild"] = {"A": A_, "H": H_, "datums": str(w["datums"]), "pen": int(w["pen_total"]), "gid": str(w["game_id"]),
                    "refs": [x.strip() for x in str(w["tiesnesi"]).split("&")]}
    if ws is not None:
        _ref["wild"].update({"per": per_ah,
                             "pim": [int(pim_a), int(pim_h)], "pp": [int(ppg_a), int(ppo_a), int(ppg_h), int(ppo_h)],
                             "rezultats": [_n(ws["away_total"]), _n(ws["home_total"])], "beidzas": str(ws.get("spele_beidzas", "") or ""),
                             "uzv": uzv, "konteksts": list(kont), "birka": birka_w if "birka_w" in locals() else ""})
    if nak:
        _ref["nak"] = {"ref": ref, "away": na, "home": nh, "laiks": nt.isoformat(), "pg": float(pg_)}
    return {
        "intro": None, "kartes": kartes,
        "outro": {"rindas": rindas_o,
                  "info": [f"{len(g)} games · {per_txt}", f"Penalties called per game · min. {min_sp} games"],
                  "follow": "FOLLOW FOR MONTHLY REF REPORTS", "komentars": kom1, "komentars2": kom2, "verdikts": verdikts},
        "zimogs": zim, "runa": runa, "lidz": beigas.strftime("%Y-%m-%d"),
        "periods": per_txt + f", {len(g)} games",
        "virsraksts": reta_frase(VIRSR_TIESNESI[:4], veids="tiesnesi", n=3).format(Men=MEN.capitalize(), gads=men.year),
        "virsr_kandidati": virsr_kandidati(VIRSR_TIESNESI, {"Men": MEN.capitalize(), "gads": men.year}),
        "saraksts": ["Strictest (penalties per game):"] + [f"{a_}  {b_}  {c_}" for a_, b_, c_ in rind(strict)]
                    + ["Most lenient:"] + [f"{a_}  {b_}  {c_}" for a_, b_, c_ in rind(lenient)]
                    + [f"League average: {vid:.1f} penalties per game",
                       f"Wildest game: {kom_nos(A_)} @ {kom_nos(H_)}, {dat(w['datums'])} – {int(w['pen_total'])} penalties"],
        "apraksts": " ".join(runa[:-1]),
        "piezime": f"Penalties = all penalties called in the game (both referees credited). Season {sez_txt}.",
        "tagi": "#NHL #hockey #NHLrefs #referees #NHLstats #Shorts",
        "nosaukums": f"tiesnesi_{men}",
        "thumb": {"tag": "NHL  ·  REFEREE REPORT", "hook": [MEN, "STRICTEST REF"], "vards": top, "badge": "",
                  "skaitlis": f"{top_pg:.1f}", "kr": DZELTENS, "apaksa": "penalties per game", "nedela": f"{MEN} {men.year}"},
        "ref_vesture": {"menesis": str(men), "ainas": izv_k, "stingrakais": top, "outro": outro_id}, "_ref": _ref,
        "ref_kandidati": [f"{k} {vert[k]:.2f}" + (" ✓" if k in izv_k else "") for k in sorted(vert, key=lambda k: -vert[k])],
    }


VEIDI["tiesnesi"] = veids_tiesnesi


def rindas_ietilpinat(d, txt, veids, izm, max_w, max_r=3):
    """Teksta aplaušana rindās; samazina fontu, ja neietilpst max_r rindās."""
    while True:
        f = fonts(veids, izm)
        vardi, rindas, cur = str(txt).split(), [], ""
        for v in vardi:
            t_ = (cur + " " + v).strip()
            if platums(d, t_, f) <= max_w:
                cur = t_
            else:
                rindas.append(cur)
                cur = v
        rindas.append(cur)                                   # pēdējā rinda (bez šīs pazuda "IT 12?", "NHL")
        rindas = [r for r in rindas if r] or [""]
        if (len(rindas) <= max_r and all(platums(d, r, f) <= max_w for r in rindas)) or izm <= IETILP_MIN:
            return f, rindas
        izm -= 4 if izm > 30 else 2


def aina_fakts_hook(t, c):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pill(d, 0, 250, c.get("pill_hook", "NHL  ·  STAT OF THE WEEK"), fonts("semi", 40), DZELTENS, MELNS, center=True)
    y = 420
    for i, r in enumerate(c["hook"]):
        k = ease((t - 0.1 * i) / 0.45)
        f = ietilpinat(d, r, "black", 150, W - 100)
        d.text(((W - platums(d, r, f)) / 2 + (1 - k) * 160, y), r, font=f, fill=ar_alfa(DZELTENS if i == len(c["hook"]) - 1 else BALTS, 255 * k))
        y += 170
    k2 = ease((t - 0.6) / 0.45)
    if c.get("badge"):
        bk = kkrasa(c["badge"])
        pill(d, 0, y + 50, c["badge"], fonts("bold", 56), ar_alfa(bk, 255 * k2), ar_alfa(uz_fona(bk), 255 * k2), pad=(38, 14), center=True)
    if c.get("v1"):
        teksts_c(d, y + 180, c["v1"].upper(), fonts("semi", 56), ar_alfa(PELEKS, 255 * k2))
    v = c["vards"].upper()
    teksts_c(d, y + 250, v, ietilpinat(d, v, "black", 140, W - 100), ar_alfa(BALTS, 255 * k2))
    return im


def aina_fakts_saraksts(t, c):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pill(d, 0, 250, c["saraksts_virs"], ietilpinat(d, c["saraksts_virs"], "semi", 40, W - 160), c.get("pill_kr", ZILS), MELNS, center=True)
    x0, x1 = 70, W - 70
    rindas = c["rindas"][-9:]
    rh = 112
    y0 = 400
    d.rounded_rectangle([x0, y0, x1, y0 + 40 + rh * max(1, len(rindas))], radius=40, fill=(15, 23, 42, 235),
                        outline=(255, 255, 255, 30), width=3)
    for i, (a_, b_, c_) in enumerate(rindas):
        k = ease((t - 0.25 - 0.18 * i) / 0.3)
        if k <= 0:
            continue
        y = y0 + 30 + i * rh + (1 - k) * 20
        vw = c.get("vards_w", 300)                                    # vārda kolonnas platums
        d.text((x0 + 44, y + 22), str(a_), font=ietilpinat(d, str(a_), "semi", 40, vw - 20), fill=ar_alfa(c.get("vards_kr", PELEKS), 255 * k))
        d.text((x0 + 30 + vw, y + 18), str(b_), font=ietilpinat(d, str(b_), "bold", 46, 300), fill=ar_alfa(BALTS, 255 * k))
        fv = ietilpinat(d, str(c_), "black", 50, 330)
        d.text((x1 - 44 - platums(d, str(c_), fv), y + 16), str(c_), font=fv, fill=ar_alfa(DZELTENS, 255 * k))
        if i < len(rindas) - 1:
            d.line([(x0 + 40, y + rh - 6), (x1 - 40, y + rh - 6)], fill=ar_alfa((255, 255, 255), 25 * k), width=2)
    k2 = ease((t - 0.3 - 0.18 * len(rindas)) / 0.4)
    if k2 > 0:
        yk = y0 + 80 + rh * max(1, len(rindas))
        teksts_c(d, yk, c["kopsavilkums"], ietilpinat(d, c["kopsavilkums"], "black", 64, W - 140), ar_alfa(BALTS, 255 * k2))
    return im


def aina_fakts_konteksts(t, c):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pill(d, 0, 250, c.get("pill_k", "HOW RARE IS IT?"), fonts("semi", 40), ZILS, MELNS, center=True)
    k = ease(t / 0.5)
    f = ietilpinat(d, c["k_skaitlis"], "black", int(300 * (0.8 + 0.2 * k)), W - 120)
    teksts_c(d, 470, c["k_skaitlis"], f, ar_alfa(DZELTENS, 255 * k))
    k2 = ease((t - 0.5) / 0.45)
    f, rindas = rindas_ietilpinat(d, c["konteksts"][0], "black", 76, W - 140, 3)
    y = 860
    for r in rindas:
        teksts_c(d, y, r, f, ar_alfa(BALTS, 255 * k2))
        y += int(f.size * 1.2)
    k3 = ease((t - 0.9) / 0.45)
    for r in c["konteksts"][1:]:
        f2, rr = rindas_ietilpinat(d, r, "reg", 48, W - 160, 2)
        for x in rr:
            teksts_c(d, y + 40, x, f2, ar_alfa(PELEKS, 255 * k3))
            y += int(f2.size * 1.3)
    return im


def aina_fakts_nakamais(t, c):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pill(d, 0, 250, "NEXT UP", fonts("semi", 40), ZILS, MELNS, center=True)
    d1, d2, jaut = c["nakamais"]
    k = ease(t / 0.45)
    teksts_c(d, 520, d1, ietilpinat(d, d1, "black", 110, W - 120), ar_alfa(BALTS, 255 * k))
    teksts_c(d, 680, d2, ietilpinat(d, d2, "bold", 70, W - 120), ar_alfa(PELEKS, 255 * k))
    k2 = ease((t - 0.6) / 0.45)
    f, rr = rindas_ietilpinat(d, jaut, "black", 130, W - 120, 2)
    y = 950
    for r in rr:
        teksts_c(d, y, r, f, ar_alfa(DZELTENS, 255 * k2))
        y += int(f.size * 1.15)
    return im


# ================================================================ balss un video

# ---------------------------------------------------------------- balss: teksts ekrānam ≠ teksts balsij
# Ekrānā (birkās) paliek īsās frāzes; balss saka pilnu teikumu – edge-tts īsām frāzēm un jautājumiem liek dīvainu intonāciju.
BALSIJ = {
    "Sell high?": "Is it time to sell high?",
    "Regression risk: elevated.": "The regression risk is high.",
    "Great results. Let's see the shot quality.": "Great results, but let's look at the shot quality.",
    "Bad results. Promising process.": "The results are bad, but the process looks promising.",
    "A buy-low candidate?": "Is he a buy-low candidate?",
    "Good team. Unsustainably good results?": "A good team, but are these results sustainable?",
    "Below expected. But for how long?": "He's below expected, but for how long?",
    "Called it.": "We called it.",
    "Right on cue.": "Right on schedule.",                            # "cue" balss izrunā dīvaini
    "Still hot.": "He's still hot.",
    "Still snakebitten.": "He's still snakebitten.",
    "Back to earth.": "Back down to earth.",
    "Still riding the bounces.": "They're still riding the bounces.",
    "Still waiting on the bounces.": "They're still waiting on the bounces.",
    "Still stealing games.": "He's still stealing games.",
    "Found his game.": "He found his game.",
    "Still searching for saves.": "He's still searching for saves.",
    "Small sample.": "It's a small sample.",
    "Check back later.": "We'll check back later.",
    "Worth a pickup.": "He's worth a pickup.",
    "Good short-term play.": "He's a good short-term play.",
    "A matchup play.": "It's a matchup play.",
    "Better options this week.": "There are better options this week.",
    "Time to move on?": "Is it time to move on?",
    "Pickup paid off.": "That pickup paid off.",
    "Good read.": "That was a good read.",
    "Good call. Good result.": "Good call, and a good result.",
}
BALSS_ATRUMS = "+8%"           # parastais runas ātrums
FRAZES_ATRUMS = "+0%"          # noslēguma frāzei (lēnāk, ar īsu pauzi pirms tās)


# ---------------------------------------------------------------- vārdu izruna balsij (tikai balsij – ekrānā paliek īstais vārds)
# Atslēga = vārds/uzvārds tieši tā, kā tas ir datos; vērtība = kā to rakstīt, lai edge-tts izrunā pareizi.
# Ja kāds vārds skan nepareizi: python balsu_paraugi.py --vardi  → noklausies, tad pieliec / izlabo šeit.
VARDI_BALSIJ = {
    # tiesneši (franču, poļu, somu, čehu u.c. izcelsme)
    "L'Ecuyer": "Lay-kwee-yay",
    "St-Laurent": "Saint Laurent",
    "Francois": "Fran-swah",
    "Jean Hebert": "Zhahn Ay-bear",
    "Chmielewski": "Shmeh-leff-skee",
    "Syvret": "Sih-vret",
    "Hautamaeki": "How-tah-mah-kee",
    "Suchanek": "Soo-khah-neck",
    "Deschamps": "Day-shawn",
    "Faucher": "Foe-shay",
    "Fournier": "Foor-nyay",
    "Brisebois": "Breez-bwah",
    "Pierre Lambert": "Pee-air Lom-bear",
    "Charron": "Sha-rohn",
    "Marquis": "Mar-kee",
    "Lapointe": "La-pwant",
    "Shewchyk": "Shoe-chick",
    "Blujus": "Bloo-jus",
    "Maaskant": "Mahs-kant",
    "Halkidis": "Hal-kee-dis",
    "Justin Kea": "Justin Kee",
    "Knorr": "Nor",
    "Kiel Murchison": "Keel Murchison",
    "Cherrey": "Cherry",
    "Furlatt": "Fur-lat",
    # spēlētāji
    "Svechnikov": "Svetch-nih-kov",
}


def vardi_balsij(t):
    for k in sorted(VARDI_BALSIJ, key=len, reverse=True):
        t = t.replace(k, VARDI_BALSIJ[k])
    return t


_VIENI = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve", "thirteen",
          "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen"]
_DESMITI = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]
_KARTAS_IZN = {"one": "first", "two": "second", "three": "third", "five": "fifth", "eight": "eighth", "nine": "ninth", "twelve": "twelfth"}


def kartas_vardiem(n):
    """7 → 'seventh', 23 → 'twenty-third', 100 → 'one hundredth' (balsij: edge-tts '7th' reizēm izrunā savādi)."""
    if n < 20:
        v = _VIENI[n]
    elif n < 100:
        v = _DESMITI[n // 10] + ("-" + _VIENI[n % 10] if n % 10 else "")
    else:
        v = _VIENI[n // 100] + " hundred" + (" " + (_VIENI[n % 100] if n % 100 < 20 else
                                                   _DESMITI[n % 100 // 10] + ("-" + _VIENI[n % 10] if n % 10 else "")) if n % 100 else "")
    ped = v.replace("-", " ").split()[-1]
    if ped in _KARTAS_IZN:
        jauns = _KARTAS_IZN[ped]
    elif ped.endswith("y"):
        jauns = ped[:-1] + "ieth"
    else:
        jauns = ped + "th"
    return v[: len(v) - len(ped)] + jauns


def balsij(txt):
    """Teksts balsij: pilni teikumi īso frāžu vietā, saīsinājumi un simboli – vārdos."""
    t = vardi_balsij(str(txt))
    for k in sorted(BALSIJ, key=len, reverse=True):
        t = t.replace(k, BALSIJ[k])
    t = t.replace("GSAx", "goals saved above expected")
    t = re.sub(r"\bxGA\b", "expected goals against", t)
    t = re.sub(r"\bxG\b", "expected goals", t)
    t = re.sub(r"\bPDO\b", "P-D-O", t)
    t = t.replace("SV%", "save percentage").replace("SH%", "shooting percentage")
    t = re.sub(r"(\d+)G (\d+)A\b", lambda m: f"{m.group(1)} goal{'' if m.group(1) == '1' else 's'}, "
               f"{m.group(2)} assist{'' if m.group(2) == '1' else 's'}", t)
    t = re.sub(r"(\d+):(\d+)\s*(so|SO)\b", r"\1 to \2 in a shootout", t)
    t = re.sub(r"(\d+):(\d+)\s*(ot|OT)\b", r"\1 to \2 in overtime", t)
    t = re.sub(r"(\d+):(\d+)", r"\1 to \2", t)
    t = re.sub(r"\s*→\s*", ", then ", t).replace("−", "minus ").replace(" @ ", " at ")
    t = re.sub(r"#(\d+)", r"number \1", t)
    t = re.sub(r"\b(\d{1,3})(st|nd|rd|th)\b", lambda m: kartas_vardiem(int(m.group(1))), t, flags=re.I)
    t = re.sub(r"\b[Cc]an (he|they) make it (\d+)\?", r"Can \1 make it \2 in a row?", t)
    return re.sub(r"\s+", " ", t).strip()


def _frazu_balsij():
    v = set()
    for grupa in FRAZES.values():
        for f in grupa:
            v.add(BALSIJ.get(f[0], f[0]))
    return sorted(v, key=len, reverse=True)


VARDU_LAIKI = {}     # audio fails → [(sākums s, beigas s, vārds)] no edge-tts
VARDI_AINAS = []     # ierunat(): katrai ainai vārdu laiki (relatīvi pret ainas audio sākumu) – subtitriem


def ierunat(teksti, balss, mape):
    try:
        import edge_tts
    except ImportError:
        print("BALSS: nav edge-tts šim Python → palaid:  python -m pip install edge-tts   (video tiks bez skaņas)")
        return None
    if not shutil.which("ffprobe"):
        print("BALSS: nav ffprobe (nāk kopā ar ffmpeg) – pārinstalē ffmpeg (video tiks bez skaņas)")
        return None

    async def viens(txt, fails, atrums):
        """Audio + katra vārda laiks (WordBoundary) subtitriem. edge-tts 7.x – boundary jānorāda, vecākām – pēc noklusējuma."""
        try:
            c = edge_tts.Communicate(txt, balss, rate=atrums, boundary="WordBoundary")
        except TypeError:
            c = edge_tts.Communicate(txt, balss, rate=atrums)
        vardi = []
        with open(fails, "wb") as fh:
            async for ch in c.stream():
                if ch.get("type") == "audio":
                    fh.write(ch["data"])
                elif ch.get("type") == "WordBoundary":
                    vardi.append((ch["offset"] / 1e7, (ch["offset"] + ch["duration"]) / 1e7, str(ch.get("text", ""))))
        VARDU_LAIKI[fails] = vardi

    def ilgums(f):
        d_ = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f],
                            capture_output=True, text=True).stdout.strip()
        return float(d_ or 0)

    def laiki(f, txt, dur):
        """Vārdu laiki no edge-tts; ja nav – vienmērīgi pa vārdu garumu (rezerve)."""
        v = VARDU_LAIKI.get(f) or []
        if v:
            return v
        vardi = str(txt).split()
        sv = [len(x) + 2 for x in vardi]
        kopa_, t_, out_ = sum(sv) or 1, 0.05, []
        for x, w in zip(vardi, sv):
            d_ = (max(0.1, dur - 0.1)) * w / kopa_
            out_.append((t_, t_ + d_, x))
            t_ += d_
        return out_

    def tirs(txt):
        """Rezerves teksts: tikai ASCII burti, cipari un pamata pieturzīmes (ja Microsoft balss kādu simbolu neņem pretī)."""
        import unicodedata
        t = unicodedata.normalize("NFKD", str(txt)).encode("ascii", "ignore").decode()
        t = re.sub(r"[^A-Za-z0-9 .,!?'%:-]", " ", t)
        return re.sub(r"\s+", " ", t).strip() or "."

    def sint(txt, f, atrums):
        """Ierunā vienu tekstu (2 mēģinājumi + vienkāršots teksts). Atgriež kļūdu vai None."""
        kluda = None
        for meg, teksts in enumerate([txt, txt, tirs(txt)]):
            try:
                if meg:
                    time.sleep(2 * meg)
                asyncio.run(viens(teksts, f, atrums))
                if os.path.exists(f) and os.path.getsize(f) > 0:
                    if meg == 2:
                        print(f"BALSS: ierunāts ar vienkāršotu tekstu: {teksts!r}")
                    return None
                kluda = "tukšs audio fails"
            except Exception as ex:                                   # noqa: BLE001
                kluda = f"{type(ex).__name__}: {ex}"
        return kluda

    frazes = _frazu_balsij()
    out = []
    VARDI_AINAS.clear()
    for i, txt in enumerate(teksti):
        tb = balsij(txt)
        f = os.path.join(mape, f"a{i}.mp3")
        # noslēguma frāze (piem. "Is it time to sell high?") – atsevišķi, lēnāk, ar īsu pauzi
        beigu = next((p_ for p_ in frazes if tb.endswith(p_) and len(tb) > len(p_) + 8), None)
        if not beigu:                                                 # īss noslēguma jautājums ("Will it end?")
            m_ = re.search(r"(?:^|(?<=[.!?]) )([^.!?]{3,60}\?)$", tb)
            if m_ and len(m_.group(1).split()) <= 8 and len(tb) > len(m_.group(1)) + 8:
                beigu = m_.group(1)
        kluda = None
        if beigu:
            f1, f2, fw = os.path.join(mape, f"a{i}_1.mp3"), os.path.join(mape, f"a{i}_2.mp3"), os.path.join(mape, f"a{i}.wav")
            kluda = sint(tb[:-len(beigu)].strip(), f1, BALSS_ATRUMS) or sint(beigu, f2, FRAZES_ATRUMS)
            vl_ = None
            if not kluda:
                d1 = ilgums(f1)
                vl_ = laiki(f1, tb[:-len(beigu)].strip(), d1) + [(a + d1 + 0.22, b + d1 + 0.22, x)
                                                                 for a, b, x in laiki(f2, beigu, ilgums(f2))]
                r_ = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f1, "-i", f2, "-filter_complex",
                                     "[1:a]adelay=220|220[b];[0:a][b]concat=n=2:v=0:a=1[o]", "-map", "[o]", fw],
                                    capture_output=True)
                if r_.returncode == 0 and os.path.exists(fw):
                    f = fw
                else:
                    beigu = None                                      # neizdevās salikt → viss teksts vienā gabalā
        if not beigu:
            kluda = sint(tb, f, BALSS_ATRUMS)
            vl_ = None
        if kluda:
            print(f"BALSS neizdevās ainai {i + 1}: {kluda}\n  teksts: {tb!r}\n  – video bez skaņas "
                  f"(pamegini vēlreiz pēc brīža vai ar citu balsi, piem. --balss en-US-GuyNeural)")
            return None
        dur = ilgums(f)
        out.append((f, dur))
        VARDI_AINAS.append(vl_ if vl_ is not None else laiki(f, tb, dur))
    return out


def renderet(s, izvade, kanals="", balss=None):
    if not shutil.which("ffmpeg"):
        raise SystemExit("Nav ffmpeg (Windows: winget install ffmpeg, tad jauns terminālis).")
    ainas = ([("intro", None, 3.2)] if s.get("intro") else []) + [("karte", c, c.get("ilgums", 3.6)) for c in s["kartes"]] + [("outro", None, 4.5 if s["outro"].get("cta") else 3.2)]
    tmp = tempfile.mkdtemp(prefix="shorts_")
    audio = ierunat(s["runa"], balss, tmp) if balss else None
    if audio and len(audio) == len(ainas) and all(dur > 0 for _, dur in audio):
        ainas = [(v, c, max(ilg, dur + 0.45)) for (v, c, ilg), (_, dur) in zip(ainas, audio)]
    else:
        if audio:
            print("BALSS: audio faili tukši vai nepilnīgi – video bez skaņas.")
        audio = None
    kopa = sum(a[2] for a in ainas)
    bg = fons()
    video_tmp = os.path.join(tmp, "v.mp4")
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                          video_tmp], stdin=subprocess.PIPE)
    t0 = 0.0
    for veids, c, ilg in ainas:
        for fr in range(int(round(ilg * FPS))):
            t = fr / FPS
            if veids == "intro":
                sl, (dx, alfa) = aina_intro(t, s["intro"]), (0, min(1, t / 0.25))
            elif veids == "outro":
                sl, (dx, alfa) = aina_outro(t, s["outro"], kanals), (0, min(1, t / 0.25))
            else:
                fn = {"fantasy": aina_fantasy, "grafiks": aina_grafiks, "fakts_hook": aina_fakts_hook, "fakts_saraksts": aina_fakts_saraksts,
                      "fakts_konteksts": aina_fakts_konteksts, "fakts_nakamais": aina_fakts_nakamais}.get(c.get("tips"), aina_karte)
                sl, (dx, alfa) = fn(t, c), slide(t, ilg)
            kadrs = bg.copy()
            if alfa < 1:
                sl.putalpha(sl.getchannel("A").point(lambda v: int(v * alfa)))
            kadrs.paste(sl, (int(dx), 0), sl)
            dd = ImageDraw.Draw(kadrs, "RGBA")
            fz = ietilpinat(dd, s["zimogs"], "semi", 34, W - 100)
            teksts_c(dd, 170, s["zimogs"], fz, ar_alfa(PELEKS, 235))
            dd.rectangle([0, 0, W, 10], fill=(255, 255, 255, 30))
            dd.rectangle([0, 0, W * min(1, (t0 + t) / kopa), 10], fill=DZELTENS)
            p.stdin.write(kadrs.tobytes())
        t0 += ilg
    p.stdin.close()
    p.wait()
    if audio:
        ievades, filtri, sak = [], [], 0.0
        for i, ((f, _), a) in enumerate(zip(audio, ainas)):
            ievades += ["-i", f]
            ms = int((sak + 0.15) * 1000)
            filtri.append(f"[{i + 1}:a]adelay={ms}|{ms}[a{i}]")
            sak += a[2]
        filtri.append("".join(f"[a{i}]" for i in range(len(audio))) + f"amix=inputs={len(audio)}:normalize=0[aout]")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video_tmp, *ievades, "-filter_complex", ";".join(filtri),
                        "-map", "0:v", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", izvade], check=True)
    else:
        shutil.move(video_tmp, izvade)
    shutil.rmtree(tmp, ignore_errors=True)
    return kopa, bool(audio)


YT_MAX = 100                       # YouTube nosaukuma limits (zīmes)


_EMOJI = "[\U0001F000-\U0001FAFF\u2600-\u26FF\u2B50\u2B55\uFE0F\u200D]"


def bez_emoji(t):
    """Izņem emocijzīmes (🏒 📊 🔥 …) no .txt teksta (kopš 04.11.2026) – kopā ar atstarpi pirms tām / aiz tām rindas sākumā."""
    t = re.sub(r"(?m)^([ \t]*)" + _EMOJI + r"+[ \t]*", r"\1", str(t))
    return re.sub(r"[ \t]?" + _EMOJI + r"+", "", t)


def yt_virsraksts(v):
    """Virsraksts + " #NHL #Shorts", bet ≤ 100 zīmes: vispirms atmet #Shorts, tad #NHL, tad saīsina pie vārda."""
    v = bez_emoji(v).strip()
    for beigas in (" #NHL #Shorts", " #NHL", ""):
        if len(v) + len(beigas) <= YT_MAX:
            return v + beigas
    v = v[:YT_MAX - 1].rsplit(" ", 1)[0].rstrip(" –,:+")
    return v + "…"


# ================================================================ VIRSRAKSTI – NEKAD NEATKĀRTOJAS, DAŽĀDI (kopš 09.12.2026)
# Katrs video veids iedod virsrakstu kandidātus s["virsr_kandidati"] = [(šablons, teksts)] (+ s["virsraksts"]).
# virsraksts_galigais() izvēlas: (1) nekad tieši tāds pats kā kāds agrāk (normalizēts – bez reģistra, emocijzīmēm, #tagiem,
# pieturzīmēm); (2) ne tas pats "skelets" (cipari → #, piem. "Down 3 goals…" = "Down 4 goals…") pēdējās VIRSR_SKELETS_DIENAS;
# (3) šablons, kas kanālā nav lietots visilgāk (atpazīst arī vecos virsrakstus, kas nav vēsturē); (4) cits sākums nekā
# pēdējiem VIRSR_SAKUMS_N kanāla video ("Guess who…" pēc "Guess which…" – nē). Ja der nekas – pievieno datumu.
# Vēsture: video\virsrakstu_vesture.json + visu video mapju .txt + jau publicētie (PUBLICETIE_VIRSRAKSTI).
VIRSR_VESTURE = "virsrakstu_vesture.json"
VIRSR_SKELETS_DIENAS = 60
VIRSR_SAKUMS_N = 3
PUBLICETIE_VIRSRAKSTI = [   # YouTube Studio eksports 09.12.2026 (līdz tam publicētie)
    ("2026-10-26", "Leon Draisaitl is running HOT… but xG says it won't last"),
    ("2026-10-28", "3 fantasy hockey streamers for the rest of the week – Joel Farabee has 3 games left"),
    ("2026-10-30", "Connor McDavid has a point in 13 straight games + 4 more stats of the week"),
    ("2026-10-31", "3 fantasy hockey pickups & 2 drops for next week – Matvei Gridin is a must-add"),
    ("2026-11-01", "NHL referee report: October 2026 - Who called the most penalties?"),
    ("2026-11-02", "Jacob Fowler is STEALING games – the numbers"),
    ("2026-11-04", "3 fantasy hockey streamers for the rest of the week – guess who has 3 games left"),
    ("2026-11-06", "Down 4 goals… guess which team came back and won + 4 more NHL stats that stood out this week"),
    ("2026-11-07", "3 fantasy hockey pickups & 2 drops for next week – guess who's a must-add"),
    ("2026-11-09", "Guess which team is winning on LUCK – here's the proof"),
    ("2026-11-10", "Did our fantasy pickups pay off? 2/3 last week"),
    ("2026-11-11", "Tristan Luneau is just 30% rostered with 3 games left – fantasy hockey streamers"),
    ("2026-11-13", "Down 3 goals… guess which team came back and won + 4 more stats of the week"),
    ("2026-11-14", "Guess who has the longest active point streak in the NHL"),
    ("2026-11-15", "Guess who's still on waivers – 3 fantasy pickups for next week"),
    ("2026-11-16", "Guess who's the luckiest scorer in the NHL right now"),
    ("2026-11-17", "2/4: every fantasy hockey pick from last week, checked"),
    ("2026-11-19", "Need games before Sunday? 3 fantasy hockey streamers, led by Sam Rinzel"),
    ("2026-11-19", "5/6 on our xG calls – all the NHL players we flagged, checked"),
    ("2026-11-20", "Down 4 goals… guess which team came back and won + 4 more NHL stats that stood out this week"),
    ("2026-11-22", "Guess who's rostered in just 25% of leagues – next week's fantasy pickups"),
    ("2026-11-23", "Brick wall or luck? Guess which goalie the numbers love"),
    ("2026-11-24", "Fantasy waiver recap: we went 2/4 – no edits"),
    ("2026-11-25", "3 fantasy hockey streamers for the rest of the week – Logan Mailloux has 3 games left"),
    ("2026-11-26", "Hit or miss? We checked our xG calls on NHL goalies (6/6)"),
    ("2026-11-29", "Next week's fantasy hockey moves: 3 adds, 2 drops – guess who"),
    ("2026-11-30", "Guess which team is winning on LUCK – here's the proof"),
    ("2026-12-01", "Every fantasy hockey pick from last week, checked"),
    ("2026-12-02", "Stream Sam Rinzel? 3 fantasy hockey streamers before Sunday"),
    ("2026-12-04", "Down 3 goals… guess which team came back and won + 4 more stats of the week"),
    ("2026-12-04", "4/6 on our xG calls – all the NHL teams we flagged, checked"),
    ("2026-12-05", "Streak watch: who's still rolling? Guess the leader"),
    ("2026-12-06", "Fantasy hockey waiver wire: 3 adds, 2 drops – guess the steal of the week"),
    ("2026-12-07", "0 goals on 3.5 expected – guess who's due"),
    ("2026-12-08", "Did our fantasy pickups pay off? 2/5 last week"),
]
# faktu video ietvars ap galveno faktu ({k} – fakts, {n} – vēl cik, {N} – kopā)
FAKTI_VIRSR_IETVARI = ["{k} + {n} more NHL stats that stood out this week",
                       "{k} + {n} more stats of the week",
                       "{k} (+{n} more from this NHL week)",
                       "This week in the NHL: {k}",
                       "The NHL week in numbers: {k}",
                       "{k} – plus {n} more numbers you missed this week",
                       "{N} NHL stats from this week, starting with: {k}",
                       "NHL stats of the week: {k}"]
FAKTI_VIRSR_VIENS = ["{k}", "This week in the NHL: {k}", "NHL stat of the week: {k}", "{k} – the numbers"]


def _v_norm(t):
    t = bez_emoji(str(t or "")).lower()
    t = re.sub(r"#\w+", " ", t)
    t = re.sub(r"[^\w%/]+", " ", t)
    return re.sub(r"\s+", " ", t).strip()


def _v_skelets(t):
    return re.sub(r"\d+(?:[.,/]\d+)*", "#", _v_norm(t))


def _v_sakums(t):
    return " ".join(_v_skelets(t).split()[:2])


def _v_sablona_re(tmpl):
    """Šablons → regulārā izteiksme normalizētam virsrakstam (lauki – jebkas), lai atpazītu arī vecos virsrakstus."""
    t = re.sub(r"\{[^{}]*\}", " qqlaukqq ", str(tmpl))
    t = _v_norm(t)
    if not t.replace("qqlaukqq", "").strip():
        return None
    parts = [re.escape(x) if x != "qqlaukqq" else "(?:.*?)" for x in t.split(" ")]
    return re.compile(r"^\s*" + r"\s*".join(parts) + r"\s*$")


def virsr_kandidati(saraksts, lauki):
    """[(šablons, teksts)] – visi šabloni, kuriem ir visi lauki (tukšie lauki neder)."""
    lauki = {k: v for k, v in (lauki or {}).items() if v not in (None, "")}
    out = []
    for x in saraksts:
        try:
            out.append((x, re.sub(r"\s+", " ", x.format(**lauki)).strip()))
        except (KeyError, IndexError, ValueError):
            pass
    return out


def _txt_virsraksts(p):
    """Virsraksts no video .txt (rinda pēc "===== VIRSRAKSTS")."""
    try:
        with open(p, encoding="utf-8") as f:
            rr = f.read().splitlines()
        for i, r in enumerate(rr):
            if r.startswith("===== VIRSRAKSTS"):
                return next((x.strip() for x in rr[i + 1:i + 4] if x.strip()), None)
    except OSError:
        pass
    return None


def virsrakstu_vesture(mape):
    """[{datums, veids, virsraksts, sablons, mape}] – json + video mapju .txt (arī vecie) + PUBLICETIE_VIRSRAKSTI.
    Testa mapē (video_test) – arī īstā video\\ vēsture (tikai lasīšanai)."""
    out, mapes = [], [mape]
    galv = os.path.join(BASE, "video")
    if os.path.abspath(galv) != os.path.abspath(mape):
        mapes.append(galv)
    redz = set()
    for mp in mapes:
        p = os.path.join(mp, VIRSR_VESTURE)
        try:
            for x in (json.load(open(p, encoding="utf-8")) if os.path.exists(p) else []):
                out.append(x)
                redz.add((mp, x.get("mape")))
        except (OSError, ValueError):
            pass
        for d in sorted(os.listdir(mp)) if os.path.isdir(mp) else []:
            dd = os.path.join(mp, d)
            if (mp, d) in redz or not os.path.isdir(dd) or not re.match(r"\d{4}-\d{2}-\d{2}_", d):
                continue
            info = os.path.join(dd, "INFO.txt")
            try:
                if os.path.exists(info) and "NEIZMANTOTS:" in open(info, encoding="utf-8").read():
                    continue
            except OSError:
                pass
            for fn in os.listdir(dd):
                if fn.endswith(".txt") and fn != "INFO.txt":
                    v = _txt_virsraksts(os.path.join(dd, fn))
                    if v:
                        out.append({"datums": d[:10], "veids": re.sub(r"_\d+$", "", d[11:]), "virsraksts": v, "mape": d})
    out += [{"datums": d_, "veids": None, "virsraksts": v_, "mape": None} for d_, v_ in PUBLICETIE_VIRSRAKSTI]
    return sorted(out, key=lambda x: str(x.get("datums", "")))


def virsraksts_galigais(s, veids, mape, sodien=None):
    """Izvēlas galīgo YouTube virsrakstu (sk. sadaļas aprakstu) → s["virsraksts"], s["_virsr_sablons"]."""
    import random
    sodien = pd.Timestamp(sodien or pd.Timestamp.now()).normalize()
    if s.get("_virsr_fakti"):                                         # faktu video – ietvari ap galveno faktu
        vf = s["_virsr_fakti"]
        n = int(vf.get("n") or 1)
        kand = []
        for k_ in vf.get("kodoli") or []:
            k_ = re.sub(r"\s+", " ", bez_emoji(k_)).strip().rstrip(" –-")
            for t_ in (FAKTI_VIRSR_IETVARI if n > 1 else FAKTI_VIRSR_VIENS):
                if ":" in k_ and ": {k}" in t_:                       # bez divām kolām vienā virsrakstā
                    continue
                kand.append((t_, t_.format(k=k_, n=n - 1, N=n), k_))
        s["virsr_kandidati"] = kand + list(s.get("virsr_kandidati") or [])
    kand = [(str(x[0]), re.sub(r"\s+", " ", bez_emoji(x[1])).strip(), x[2] if len(x) > 2 else None)
            for x in (s.get("virsr_kandidati") or []) if x[1]]
    orig = re.sub(r"\s+", " ", bez_emoji(s.get("virsraksts") or "")).strip()
    if orig and all(_v_norm(x[1]) != _v_norm(orig) for x in kand):
        kand.append(("orig:" + str(veids), orig, None))
    if not kand:
        return s
    vest = virsrakstu_vesture(mape)
    normi = {_v_norm(x["virsraksts"]) for x in vest}
    robeza = (sodien - timedelta(days=VIRSR_SKELETS_DIENAS)).strftime("%Y-%m-%d")
    skeleti = {_v_skelets(x["virsraksts"]) for x in vest if str(x.get("datums", "")) >= robeza}
    pedejie = [x for x in vest if x.get("virsraksts")][-VIRSR_SAKUMS_N:]
    sakumi = {_v_sakums(x["virsraksts"]) for x in pedejie}
    vn = [(str(x.get("datums", "")), _v_norm(x["virsraksts"]), x.get("sablons")) for x in vest]
    rnd = random.Random()

    def pedeja_reize(tmpl):
        r_ = _v_sablona_re(tmpl) if not str(tmpl).startswith("orig:") else None
        d_ = ""
        for dat_, nrm, sab in vn:
            if sab == tmpl or (r_ is not None and r_.match(nrm)):
                d_ = max(d_, dat_)
        return d_

    def garums(t):
        return len(bez_emoji(t).strip()) + len(" #NHL #Shorts") > YT_MAX

    vsk = [(str(x.get("datums", "")), _v_skelets(x["virsraksts"])) for x in vest]

    def kodola_reize(k_):                                             # faktu video: galvenā fakta formulējums – kad pēdējo reizi
        if not k_:
            return ""
        ks = _v_skelets(k_)
        return max((d_ for d_, x in vsk if ks in x), default="")

    der = [x for x in kand if _v_norm(x[1]) not in normi and _v_skelets(x[1]) not in skeleti]
    if der:
        izv = min(der, key=lambda x: (max(pedeja_reize(x[0]), kodola_reize(x[2])), _v_sakums(x[1]) in sakumi, garums(x[1]),
                                      rnd.random()))
    else:                                                             # viss jau bijis – datums padara unikālu
        x = min(kand, key=lambda x: (pedeja_reize(x[0]), garums(x[1]), rnd.random()))
        izv = (x[0], f"{x[1]} ({sodien:%b} {sodien.day})")
        print("VIRSRAKSTS: visi varianti jau bijuši – pievienots datums")
    if _v_norm(izv[1]) != _v_norm(orig):
        print(f"VIRSRAKSTS: \"{izv[1]}\"" + (f"   (bija: \"{orig}\")" if orig else ""))
    s["virsraksts"], s["_virsr_sablons"] = izv[1], izv[0]
    return s


def virsrakstu_pierakstit(mape, s, veids, mapes_nos, sodien=None):
    p = os.path.join(mape, VIRSR_VESTURE)
    try:
        vest = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else []
    except (OSError, ValueError):
        vest = []
    vest.append({"datums": f"{pd.Timestamp(sodien or pd.Timestamp.now()):%Y-%m-%d}", "veids": veids,
                 "virsraksts": bez_emoji(s.get("virsraksts") or "").strip(), "sablons": s.get("_virsr_sablons"),
                 "mape": mapes_nos})
    try:
        with open(p, "w", encoding="utf-8") as f:
            json.dump(vest[-1500:], f, ensure_ascii=False, indent=1)
    except OSError:
        pass


def cta_epasts(kontakts=""):
    """E-pasts Google Sheets piedāvājumam: --kontakts (ja tas ir e-pasts), citādi KONTAKTS_EPASTS ("" – nav)."""
    k = str(kontakts or "").strip()
    if "@" in k and not k.startswith("@") and "." in k.split("@")[-1]:
        return k
    return KONTAKTS_EPASTS


def _cta_kur(kontakts=""):
    if SHEET_SAITE:
        return f"Get it here: {SHEET_SAITE}  (or tap the link in the channel)"
    e = cta_epasts(kontakts)
    if e:
        return f"For more info, email {e} with the subject \"SHEET\"."
    return "Comment \"SHEET\" below and we'll reply with access & pricing."


def cta_apraksts(kontakts=""):
    return ("WANT THE FULL FANTASY SHEET?\n"
            "Google Sheets planner with every skater's form, shots, xG, ice time, power-play points, next week's schedule "
            "and ESPN rostered % – updated automatically every day.\n" + _cta_kur(kontakts) + "\n")


def cta_komentars(kontakts="", izv=None):
    if izv:
        return izv
    if SHEET_SAITE:
        return "Want the full fantasy hockey sheet (Google Sheets, updated daily)? The link is in the channel."
    if cta_epasts(kontakts):
        return ("Want the full fantasy hockey sheet (Google Sheets, updated daily)? Our email is in the description. "
                "Send us a message with the subject \"SHEET\" and we'll get back to you with all the info!")
    return "Want the full fantasy hockey sheet (Google Sheets, updated daily)? Comment \"SHEET\" and we'll reply!"


def neizmantots_video(mape, cels):
    """Video netika publicēts: izņem to no faktu vēstures (fakti_vesture.json), fantasy / streameru ieteikumiem
    (fantasy_ieteikumi.json – šie spēlētāji atkal var tikt ieteikti) un atskatu gaidīšanas (.json → .json.neizmantots,
    INFO.txt atzīme – --gaida to vairs nerāda)."""
    nos = os.path.basename(os.path.normpath(cels))
    dirs = os.path.join(mape, nos)
    darits = []
    for fv, ko in ((FAKTU_VESTURE, "faktu vēstures"), (FANTASY_IETEIKUMI, "fantasy / streameru ieteikumiem"),
                   (VIRSR_VESTURE, "virsrakstu vēstures – virsrakstu var izmantot vēlreiz")):
        p_ = os.path.join(mape, fv)
        try:
            vest = json.load(open(p_, encoding="utf-8")) if os.path.exists(p_) else []
        except (OSError, ValueError):
            vest = []
        palika = [v for v in vest if v.get("mape") != nos]
        if len(palika) != len(vest):
            with open(p_, "w", encoding="utf-8") as f:
                json.dump(palika, f, ensure_ascii=False, indent=1)
            darits.append(f"izņemts no {ko} ({fv})")
    if os.path.isdir(dirs):
        for fn in sorted(os.listdir(dirs)):
            if fn.endswith(".json") and fn != "video_info.json":
                os.replace(os.path.join(dirs, fn), os.path.join(dirs, fn + ".neizmantots"))
                darits.append(f"{fn} → {fn}.neizmantots (atskats un neatkārtošana to vairs neņem vērā)")
    if not darits:
        print(f"{nos}: nekas nav atrasts (mape {dirs} nav vai jau izņemts).")
        return 1
    oi = os.path.join(dirs, "INFO.txt")
    if os.path.exists(oi):
        with open(oi, "a", encoding="utf-8") as f:
            f.write(f"\nNEIZMANTOTS: {pd.Timestamp.now():%Y-%m-%d %H:%M} – video nav publicēts; izņemts no vēsturēm, atskats nav vajadzīgs\n")
    print(f"NEIZMANTOTS {nos}:\n  " + "\n  ".join(darits) + "\n  Mapi var izdzēst (vai atstāt – tā vairs netiek skaitīta).")
    return 0


XG_ATSKATI = False             # kopš 09.12.2026 xG video (speletaji / vartsargi / komandas) atskatus vairs netaisām
XG_VEIDI_ATSK = ("speletaji", "vartsargi", "komandas")


def gaidosie_atskati(mape):
    """Saraksts ar video mapēm, kurām INFO.txt prasa atskatu, bet tas vēl nav izveidots."""
    sod = pd.Timestamp.now().normalize()
    rindas, xg_izl = [], 0
    for d in sorted(os.listdir(mape)) if os.path.isdir(mape) else []:
        p = os.path.join(mape, d, "INFO.txt")
        if not os.path.exists(p):
            continue
        t = open(p, encoding="utf-8").read()
        if "ATSKATS:      vajadzīgs" not in t or "ATSKATS IZVEIDOTS" in t or "NEIZMANTOTS:" in t:
            continue
        vd_ = next((r.split(":", 1)[1].strip() for r in t.splitlines() if r.startswith("VEIDS:")), "")
        if not XG_ATSKATI and vd_ in XG_VEIDI_ATSK:
            xg_izl += 1
            continue
        ieteic = next((r.split(":", 1)[1].strip()[:10] for r in t.splitlines() if r.strip().startswith("ieteicamais")), "")
        agr = next((r.split(":", 1)[1].strip()[:10] for r in t.splitlines() if r.strip().startswith("agrākais")), "")
        if agr and sod < pd.Timestamp(agr):
            stav = f"vēl par agru (no {agr})"
        elif ieteic and sod <= pd.Timestamp(ieteic):
            stav = f"var taisīt – ieteicams {ieteic}"
        else:
            stav = f"JĀTAISA (ieteicamais datums {ieteic} pagājis)"
        rindas.append(f"  {d:<34} {stav}\n      python {skripts()} --atskats {os.path.relpath(os.path.join(mape, d), BASE)}")
    print("Gaidošie atskati:" if rindas else "Gaidošu atskatu nav.")
    print("\n".join(rindas))
    if xg_izl:
        print(f"  (xG atskati vairs netiek taisīti – izlaisti {xg_izl}; atkal ieslēgt: XG_ATSKATI = True shorts.py)")
    return 0


def main():
    ap = argparse.ArgumentParser(description="NHL xG Shorts → MP4")
    ap.add_argument("--veids", choices=list(VEIDI), default="speletaji")
    ap.add_argument("--atskats", default=None, help="atskats par agrāk izveidotu video: tā mape (video/2026-10-26_speletaji) vai .json fails")
    ap.add_argument("--dienas", type=int, default=None, help="tikai pēdējās N dienas (noklusējums: visa sezona)")
    ap.add_argument("--lidz", default=None, help="izmantot datus tikai līdz šim datumam (YYYY-MM-DD)")
    ap.add_argument("--nedela", default=None, help="fantasy: nedēļas pirmdiena YYYY-MM-DD (noklusējums: nākamā pirmdiena)")
    ap.add_argument("--max-rostered", type=float, default=40, help="fantasy: maks. %% rostered ESPN (noklusējums 40)")
    ap.add_argument("--izslegt", default="", help='fantasy: spēlētāji, kurus neiekļaut (piem. "Olofsson, Eklund") – savainoti u.c.')
    ap.add_argument("--atkartot", action="store_true", help="fantasy / streameri: atļaut ieteikt spēlētājus, kas jau ieteikti "
                                                            "fantasy / streameru video pēdējās 8 dienās")
    ap.add_argument("--drop", type=int, default=2, help="fantasy: cik 'drop' spēlētājus rādīt (0 = nerādīt)")
    ap.add_argument("--drop-min-rostered", type=float, default=50, help="fantasy drop: min. %% rostered (noklusējums 50)")
    ap.add_argument("--drop-max-rostered", type=float, default=90, help="fantasy drop: maks. %% rostered – zvaigznes neiesakām mest ārā (90)")
    ap.add_argument("--top", type=int, default=3)
    ap.add_argument("--fantasy-modelis", choices=list(FANTASY_MODELI), default=None,
                    help="fantasy / streameri: 'jauns' (noklusējums; forma 40 %% 14 d. + 60 %% sezona, pretinieki top/bottom 10), "
                         "'sezona' (20.11. 1. versija – + pretinieki ar vārtsargiem, b2b, vieglās dienas) vai 'vecs' (līdz 20.11.)")
    ap.add_argument("--min-metieni", type=int, default=15)
    ap.add_argument("--balss", default="en-CA-LiamNeural", help="edge-tts balss (piem. en-US-AndrewNeural, en-US-GuyNeural)")
    ap.add_argument("--bez-balss", action="store_true")
    ap.add_argument("--kanals", default="", help="kanāla nosaukums beigu kadram, piem. @nhlxg")
    ap.add_argument("--mape", default=os.path.join(BASE, "video"))
    ap.add_argument("--kontakts", default="", help="e-pasts Google Sheets piedāvājumam (aprakstā, balss un komentārs to piemin); "
                                                    "noklusējums – KONTAKTS_EPASTS")
    ap.add_argument("--cta", action="store_true", help="piedāvājums par Google Sheets tabulu arī xG video (fantasy video – vienmēr)")
    ap.add_argument("--bez-cta", action="store_true", help="bez piedāvājuma par Google Sheets tabulu")
    ap.add_argument("--gaida", action="store_true", help="parādīt video, kuriem vēl jāizveido atskats (un kad)")
    ap.add_argument("--fakti", action="store_true", help="piektdiena: parādīt nedēļas faktu kandidātus (bez video)")
    ap.add_argument("--neizmantots", default=None, help="video mape, kas netika publicēta (fakts, fantasy, streameri, xG) – izņem "
                                                         "to no vēsturēm un atskatu gaidīšanas")
    ap.add_argument("--fakts", default=None, help="piektdiena: kandidāta numurs no --fakti saraksta vai 'auto' (= #1)")
    ap.add_argument("--menesis", default=None, help="tiesnesi: mēnesis YYYY-MM (noklusējums: šis mēnesis, ja dati ir līdz 20. datumam vai vēlāk, citādi iepriekšējais)")
    ap.add_argument("--ref-ainas", default=None, help="tiesnesi: kuras papildu ainas rādīt, piem. 'majas,komanda,pp' (īsajā versijā – "
                                                      "tikai pirmā; varianti: majas, komanda, tirakie, pp, pk, speletajs, tendence, "
                                                      "periodi – tikai īsajai; noklusējums – automātiski)")
    a = ap.parse_args()
    if a.gaida:
        return gaidosie_atskati(a.mape)
    if a.neizmantots:                                                 # video netika publicēts (fakts, fantasy, streameri, xG …)
        return neizmantots_video(a.mape, a.neizmantots)
    if a.fakti:
        D = fakti_dati(a.lidz)
        _no = (pd.Timestamp(D['lidz']) - pd.Timedelta(days=6)).strftime('%Y-%m-%d')
        print(f"Nedēļas faktu kandidāti: spēles {_no} … {D['lidz']} + šobrīd aktīvās sērijas")
        print("vērtējums = retums 55% + slavenība 25% + svaigums 20% + aktīva sērija +8; bieži notikumi −25 (bieži)")
        fakti_saraksts(fakti_kandidati(D, a.mape))
        return 0
    if a.atskats and os.path.isdir(a.atskats):                     # var norādīt arī mapi – tad ņem tās .json failu
        js = sorted(f for f in os.listdir(a.atskats) if f.endswith(".json") and f != "video_info.json")
        if not js:
            print(f"Mapē {a.atskats} nav .json faila (atskats iespējams tikai speletaji / komandas / vartsargi video).")
            return 1
        a.atskats = os.path.join(a.atskats, js[0])
    if a.atskats and not os.path.exists(a.atskats):
        print(f"Nav faila {a.atskats}")
        return 1
    m = ielasit(a.lidz)
    if not a.lidz:                                                    # vai dati svaigi? (aizmirsts git pull)
        try:
            ped_ = pd.Timestamp(m["datums"].max())
            vecums = (pd.Timestamp.now().normalize() - ped_).days
            if vecums >= 3:
                print(f"BRĪDINĀJUMS: jaunākā spēle datos ir {dat(ped_, True)} ({vecums} dienas atpakaļ). "
                      "Vai izdarīji git pull? (Pārtraukumā – piem., All-Star – tas ir normāli.)")
        except Exception:                                             # noqa: BLE001
            pass
    fv_p = os.path.join(a.mape, FRAZU_VESTURE)                       # frāzes no pēdējiem 3 video – neatkārtot
    try:
        fv = json.load(open(fv_p, encoding="utf-8")) if os.path.exists(fv_p) else []
    except Exception:                                                 # noqa: BLE001
        fv = []
    veids_pre = a.veids                                               # šī video veids (atskatam – no .json), vēsturei
    if a.atskats:
        try:
            veids_pre = "atskats_" + json.load(open(a.atskats, encoding="utf-8"))["veids"]
        except Exception:                                             # noqa: BLE001
            veids_pre = None
    Frazes.vesture = ({x for v in fv[-3:] for x in v.get("frazes", [])}              # pēdējie 3 video (jebkura veida)
                      | {x for v in [v_ for v_ in fv if v_.get("veids") == veids_pre][-FRAZU_VEIDA_N:]
                         for x in v.get("frazes", [])})                              # + šī paša veida pēdējie 3
    Frazes.veids = veids_pre
    AKT_MAPE["mape"] = a.mape
    Frazes.jaunas = []
    if a.atskats:
        s = atskats(a.atskats, m, a)
        with open(a.atskats, encoding="utf-8") as f:
            veids_txt = "atskats_" + json.load(f)["veids"]
    else:
        s = VEIDI[a.veids](m, a)
        veids_txt = a.veids
    if s is None:
        print("Nepietiek datu (samazini --min-metieni, palielini --dienas vai pagaidi vēl dažas spēles).")
        return 1
    kontakts = a.kontakts
    ar_cta = not a.bez_cta and (a.veids in ("fantasy", "streameri", "vartsargu_streameri", "pirkt_pardot") and not a.atskats
                                or a.cta)
    if ar_cta:
        em_ = cta_epasts(kontakts)
        s["outro"]["cta"] = ("WANT THE FULL FANTASY SHEET?", "Google Sheets · updated daily",
                             "Link in the channel" if SHEET_SAITE else
                             ("Email in the description · subject \"SHEET\"" if em_ else "Comment \"SHEET\" below"))
        if not ISS:
            s["runa"][-1] += " " + reta_frase(FANTASY_CTA_SAITE if SHEET_SAITE else (FANTASY_CTA_EPASTS if em_ else FANTASY_CTA),
                                              veids=a.veids, n=2)
        if em_ and not SHEET_SAITE:
            s["_pin_komentars"] = reta_frase(PIN_KOMENTARS_EPASTS, veids=a.veids, n=2)

    try:                                                              # virsraksts: nekad neatkārtojas, dažādi šabloni
        virsraksts_galigais(s, veids_txt, a.mape)
    except Exception as ex:                                           # noqa: BLE001
        print(f"  (virsraksta izvēle: {type(ex).__name__}: {ex} – paliek sākotnējais)")

    # katrai ģenerācijai sava mape: video/<šodienas datums>_<veids>/ (ja jau ir – _2, _3 ...)
    tagad = pd.Timestamp.now()
    mape = os.path.join(a.mape, f"{tagad:%Y-%m-%d}_{veids_txt}")
    n = 2
    while os.path.exists(mape):
        mape = os.path.join(a.mape, f"{tagad:%Y-%m-%d}_{veids_txt}_{n}")
        n += 1
    os.makedirs(mape)
    izv = os.path.join(mape, (s.get("nosaukums") or f"xg_{a.veids}_{s['lidz']}") + ".mp4")
    kopa, ar_balsi = renderet(s, izv, a.kanals, None if a.bez_balss else a.balss)
    try:
        os.makedirs(a.mape, exist_ok=True)
        fv.append({"datums": f"{tagad:%Y-%m-%d}", "veids": veids_txt, "frazes": Frazes.jaunas})
        with open(fv_p, "w", encoding="utf-8") as f:
            json.dump(fv[-FRAZU_VESTURE_N:], f, ensure_ascii=False, indent=1)
    except Exception:                                                 # noqa: BLE001
        pass
    if s.get("thumb"):
        zimet_thumbnail(s["thumb"], os.path.join(mape, "thumbnail.png"))
    if s.get("csv") is not None:
        s["csv"].to_csv(os.path.join(mape, "fantasy_kandidati.csv"), index=False, encoding="utf-8-sig")
    with open(izv[:-4] + ".txt", "w", encoding="utf-8") as f:
        tagi = " ".join(t_ for t_ in s.get("tagi", "#NHL #hockey #NHLstats #xG #fantasyhockey #Shorts").split()
                        if t_.lower() not in YT_NOKL_TAGI | {"#shorts"})
        f.write(bez_emoji("===== VIRSRAKSTS → YouTube \"Title\" =====\n"
                f"{yt_virsraksts(s['virsraksts'])}\n\n"
                "===== APRAKSTS → \"Description\" (kopē visu bloku; kanāla teksts un #NHL #hockey #fantasyhockey #nhlstats "
                "pievienojas paši no Upload defaults) =====\n"
                f"{s['apraksts']}\nData: {s['periods']}\n"
                + "\n".join(s["saraksts"])
                + "\n" + s.get("piezime", "xG from our own model (unblocked shots, empty-net goals excluded).") + "\n"
                + ("\n" + cta_apraksts(kontakts) if ar_cta else "")
                + (f"\n{tagi}\n" if tagi else "") + "\n"
                + ("===== KOMENTĀRS → pēc publicēšanas ieraksti zem video → ⋮ → Pin (NAV aprakstā) =====\n"
                   f"{cta_komentars(kontakts, s.get('_pin_komentars'))}\n\n" if ar_cta else "")
                + "===== RUNAS TEKSTS – tikai tev, nekopē =====\n"
                + "\n".join(f"{i}. {t}" for i, t in enumerate(s["runa"])) + "\n"))   # bez emocijzīmēm (kopš 04.11.)
    virsrakstu_pierakstit(a.mape, s, veids_txt, os.path.basename(mape), tagad)
    json_fails = None
    if "momentuzn" in s and not a.atskats and a.veids in XG_VEIDI_ATSK and not XG_ATSKATI:
        s.pop("momentuzn")                                            # xG atskati izslēgti (kopš 09.12.2026)
        print("ATSKATS: xG atskati vairs netiek taisīti – .json netiek saglabāts")
    if "momentuzn" in s:
        json_fails = izv[:-4] + ".json"
        with open(json_fails, "w", encoding="utf-8") as f:
            json.dump({"veids": a.veids, "lidz": s["lidz"], "dienas": a.dienas, "periods": s["periods"],
                       "izveidots": tagad.strftime("%Y-%m-%d %H:%M"), "momentuzn": s["momentuzn"]},
                      f, ensure_ascii=False, indent=1)

    # INFO.txt: kad un kā ģenerēts, kādi dati, vai un kad jātaisa atskats
    komanda = f"python {skripts()} " + " ".join(f'"{x}"' if " " in x else x for x in sys.argv[1:])
    info = [f"VEIDS:        {veids_txt}",
            f"ĢENERĒTS:     {tagad:%Y-%m-%d %H:%M} ({['pirmdiena', 'otrdiena', 'trešdiena', 'ceturtdiena', 'piektdiena', 'sestdiena', 'svētdiena'][tagad.weekday()]})",
            f"DATI:         {s['periods']}",
            f"VIDEO:        {os.path.basename(izv)} ({kopa:.0f} s, {'ar balsi' if ar_balsi else 'bez skaņas'})",
            "SĪKTĒLS:      thumbnail.png (YouTube: Shorts → Edit → Thumbnail; TikTok: Edit cover → Upload)",
            f"KOMANDA:      {komanda}", ""]
    if json_fails:
        if s.get("atskats_datumi"):
            agrakais, ieteicamais, kad_txt = s["atskats_datumi"]
            agr_txt = "pēc fantasy nedēļas beigām"
        else:
            agrakais = tagad.normalize() + timedelta(days=ATSKATS_DIENAS)
            ieteicamais = agrakais + timedelta(days=(3 - agrakais.weekday()) % 7)        # pirmā ceturtdiena pēc 21 dienas
            kad_txt, agr_txt = "ceturtdiena pēc grafika", f"pēc {ATSKATS_DIENAS} dienām"
        info += ["ATSKATS:      vajadzīgs",
                 f"  agrākais:    {agrakais:%Y-%m-%d} ({agr_txt})",
                 f"  ieteicamais: {ieteicamais:%Y-%m-%d} ({kad_txt})",
                 f"  komanda:     python {skripts()} --atskats {os.path.relpath(mape, BASE)} --kanals {a.kanals or '@tavskanals'}"]
    elif a.atskats:
        orig = os.path.dirname(os.path.abspath(a.atskats))
        info += [f"ATSKATS PAR:  {os.path.relpath(orig, BASE)}", "Šis ir atskats – jauns atskats nav vajadzīgs."]
        # oriģinālajā INFO.txt atzīmē, ka atskats ir izveidots (tests citā mapē, piem. video_bt\ – neatzīmē, lai --gaida
        # joprojām rāda īsto atskatu kā vajadzīgu)
        oi = os.path.join(orig, "INFO.txt")
        if os.path.abspath(os.path.dirname(orig)) != os.path.abspath(a.mape):
            print("  (tests citā mapē – oriģinālā INFO.txt netiek atzīmēts kā atskatīts)")
        elif os.path.exists(oi):
            with open(oi, "a", encoding="utf-8") as f:
                f.write(f"\nATSKATS IZVEIDOTS: {tagad:%Y-%m-%d %H:%M} → {os.path.relpath(mape, BASE)}\n")
    elif s.get("ref_vesture"):
        info += [f"MĒNESIS:      {s['ref_vesture']['menesis']}",
                 f"PAPILDAINAS:  {', '.join(s['ref_vesture']['ainas'])}   (citas: --ref-ainas)",
                 "KANDIDĀTI:    " + ";  ".join(s.get("ref_kandidati", [])),
                 "ATSKATS:      nav vajadzīgs"]
        p_ = os.path.join(a.mape, REF_VESTURE)
        vest = json.load(open(p_, encoding="utf-8")) if os.path.exists(p_) else []
        vest.append({**s["ref_vesture"], "datums": tagad.strftime("%Y-%m-%d"), "mape": os.path.basename(mape)})
        with open(p_, "w", encoding="utf-8") as f:
            json.dump(vest, f, ensure_ascii=False, indent=1)
    elif s.get("fakts_atsl"):
        info += [f"FAKTS:        {s['fakts_atsl']['teksts']}", "ATSKATS:      nav vajadzīgs"]
        p_ = os.path.join(a.mape, FAKTU_VESTURE)
        vest = json.load(open(p_, encoding="utf-8")) if os.path.exists(p_) else []
        vest.append({**s["fakts_atsl"], "datums": tagad.strftime("%Y-%m-%d"), "mape": os.path.basename(mape)})
        with open(p_, "w", encoding="utf-8") as f:
            json.dump(vest, f, ensure_ascii=False, indent=1)
    else:
        info += ["ATSKATS:      nav vajadzīgs"]
    if s.get("fantasy_ieteikumi"):                                     # fantasy / streameri: ko ieteicām (neatkārtot 7 dienas)
        p_ = os.path.join(a.mape, FANTASY_IETEIKUMI)
        try:
            vest = json.load(open(p_, encoding="utf-8")) if os.path.exists(p_) else []
        except (OSError, ValueError):
            vest = []
        vest.append({"datums": tagad.strftime("%Y-%m-%d"), **s["fantasy_ieteikumi"], "izveidots": tagad.strftime("%Y-%m-%d %H:%M"),
                     "mape": os.path.basename(mape)})
        with open(p_, "w", encoding="utf-8") as f:
            json.dump(vest[-80:], f, ensure_ascii=False, indent=1)
    if s.get("parbaudei"):
        info += ["", "IETEIKUMI (pirms publicēšanas pārbaudi traumas!):"] + s["parbaudei"] + [
            ("  Ja kāds savainots: papildini --izslegt sarakstu un ģenerē vēlreiz" if a.izslegt
             else "  Ja kāds savainots: ģenerē vēlreiz ar to pašu komandu + --izslegt \"Uzvārds\" (vairākus – ar komatu)")]
    with open(os.path.join(mape, "INFO.txt"), "w", encoding="utf-8") as f:
        f.write(bez_emoji("\n".join(info) + "\n"))
    print(f"Gatavs: {os.path.relpath(mape, BASE)}/ ({kopa:.0f} s, {'ar balsi' if ar_balsi else 'bez skaņas'})")
    for r in info[7:]:
        print(r)
    return 0


if __name__ == "__main__":
    sys.exit(main())
