"""
NHL analītika – Streamlit lietotne (nhl-stats-lv.streamlit.app, repozitorijs barakarmy/nhl-stats).

KĀ DATI NONĀK LIETOTNĒ
----------------------
Lietotne pati NHL datus nevāc: tā tikai nolasa CSV failus no repozitorija mapes sezonas/ (aktīvā sezona; iepriekšējās – sezonas/vesture/<sezona>/).
Šos failus atjaunina divas GitHub Actions darbplūsmas (.github/workflows/), un katru no tām palaiž divi grafiki:

1) NHL Daily Update (.github/workflows/daily.yml → python kalendars.py, pēc tam python nhl_dati.py --vieglais)
   - Avots: NHL oficiālā statistika (api-web.nhle.com: score, landing, boxscore, play-by-play, right-rail).
   - Raksta: sezonas/speles.csv (spēles, periodi, metieni, minor sodi, vairākums), sezonas/speletaji.csv, sezonas/vartsargi.csv,
     sezonas/varti.csv, sezonas/tiesnesi.csv (faktiskie tiesneši) un sezonas/nhl_kalendars.csv (nākamās RS un PO spēles 60 dienas uz priekšu).
   - Palaišana:
       a) cron-job.org katru dienu 08:40 pēc Rīgas laika (workflow_dispatch caur GitHub API) – galvenais, precīzs grafiks;
       b) GitHub paša grafiks '15 8 * * *' (UTC) = 11:15 Rīgā vasaras laikā / 10:15 ziemas laikā – rezerve (var kavēties).
   - Ar roku (Actions → Run workflow): datumu intervāls, "atjaunot" (pārrakstīt) vai "pēdējās 8h / 4h / 2h".
   - Veiksmīgas palaišanas laiku raksta sezonas/pedeja_atjaunosana.json (lietotnē: "Pēdējā atjaunošana").
   - Statistika lietotnē = tikai pamatlaiks; papildlaiks un metienu sērijas tiek krāti atsevišķi (sadaļa OT / SO).

2) NHL Referees (.github/workflows/referees.yml → python tiesnesi_planotie.py)
   - Avots: Scouting The Refs (dienas ieraksts "Tonight's NHL Referees and Linespersons"), rezerve: NHL right-rail.
   - Raksta: sezonas/tiesnesi_planotie.csv (pirms spēlēm paziņotie tiesneši).
   - Palaišana:
       a) cron-job.org ik 30 minūtes 14:00–23:30 pēc Rīgas laika (workflow_dispatch) – galvenais;
       b) GitHub grafiks '7,22,37,52 12-23 * * *' (UTC) – rezerve.
   - Katra palaišana vispirms ātri pārbauda (~10 s), vai kādai spēlei tuvāko 6 stundu laikā trūkst tiesnešu;
     pilna ielāde notiek tikai tad (taupa GitHub Actions minūtes). Piespiedu ielāde: Run workflow → "Ielādēt tiesnešus vienmēr".
   - Lietotne papildus pati (tiešsaistē, ik 10 min, ar 8 s laika limitu) pārbauda Scouting The Refs spēlēm, kurām failā tiesnešu vēl nav.

!!! cron-job.org darbi izmanto GitHub "fine-grained" žetonu (tikai Actions: Read and write repozitorijam nhl-stats),
!!! kura derīgums beidzas 2027-07-30. Līdz tam jāizveido jauns žetons (github.com/settings/personal-access-tokens/new)
!!! un jānomaina abu cron-job.org darbu galvenē "Authorization: Bearer ...". Citādi automātiskā atjaunināšana apstāsies.

CITI SVARĪGI FAKTI
------------------
- Parole: Streamlit Secrets → APP_PASSWORD. Pieteikšanās tiek atcerēta pārlūkā 3 dienas (localStorage paraksts, termiņš netiek pagarināts);
  saitēm uz jaunām cilnēm tiek pievienots īslaicīgs paraksts ?t=...
- Motīvs (kopš v1.1.57): pēc noklusējuma tumšais (zīmola zilais ar ledus + NHL logo fonu); gaišais – ar saules/mēness pogu joslā,
  izvēle glabājas pārlūkā (localStorage "nhl_motivs"). CSS: tumšais = html:not(.gaiss), gaišais = html.gaiss.
  Streamlit pamata motīvs paliek "light" (.streamlit/config.toml) – tumšās krāsas uzliek CSS.
- Navigācija (kopš v1.1.57): fiksēta josla augšā (NAV_CSS, augseja_josla); planšetē / telefonā ☰ izvēlne, telefonā arī apakšējā josla.
- Jaunais dizains (kopš v1.1.58, DIZAINS_CSS): lapas galva (lapas_galva), KPI kartītes (kpi_kartite), kartītes (konteiners karte_*),
  segmentu pogas (visas izvele / sledzis grupas). Kopš v1.1.59 visas lapas: lapu galvas (LAPU_GALVAS, lapas_virsraksts),
  tabulas kartītēs, Streamlit logrīki jaunajā stilā (DIZAINS3_CSS). Kopš v1.1.60 (DIZAINS4_CSS): tabulas kā maketā – komandas šūna
  (komandas_suna: logo + nosaukums), forma burtiem W/L/O, līgas tabula ar sezonas kartīti, Rezultātos spēļu kartītes ar statistikas joslām.
- Noraidījumi = tikai minor sodi (dubultais minor = 2); bez major, 10 min disciplinārajiem un kautiņiem.
- Regulārā sezona (RS) un play-off (PO) vienmēr tiek skaitīti atsevišķi (speles.csv: speles_tips 2 = RS, 3 = PO; sezona, piem., 20262027).
  Statistikas lapās pārslēdzējs "Regulārā sezona · Play-off" parādās tikai tad, kad datos ir PO spēles; Līgas pārskats vienmēr RS;
  Rezultāti, Kalendārs, Prognozes, Karstākie spēlētāji un Tiesneši izmanto visas šīs sezonas spēles. Play-off zaudējums papildlaikā = loss.
- Koeficienti: koeficienti.py (.github/workflows/odds.yml, 3× dienā; The Odds API, atslēga – GitHub noslēpums ODDS_API_KEY)
  → sezonas/koeficienti.csv; salīdzinājumā zem komandām, Prognozēs – modelis pret tirgu.
- Sākuma vārtsargi: sakuma_vartsargi.py (.github/workflows/goalies.yml, ik 30 min vakarā; Daily Faceoff) → sezonas/vartsargi_sakuma.csv.
- xG: metieni.py (metienu dati) + xg.py (xG modelis, apmāca lokāli: python xg.py --apmacit → sezonas/vesture/xg_modelis.json).
- Modelis: modelis.py (Puasona regresija ar DB kā sākuma pieņēmumu); parametrus kalibrē lokāli ar
  python modelis.py --kalibret → sezonas/vesture/modelis_parametri.json (Prognožu lapa to nolasa).
- Vēsture: vesture.py (palaiž lokāli) lejupielādē iepriekšējās sezonas uz sezonas/vesture/<sezona>/; --arhivet pārvieto aktīvo sezonu uz arhīvu.
- Moduļi: datu_apstrade.py (aprēķini), lokacijas.py (attālumi, laika joslas), modelis.py (Puasona prognozes),
  rulli.py (komandu izvēle ar rullīšiem), fons.py (fona attēls), tiesnesi_planotie.py (tiesneši), nhl_dati.py (datu vākšana).
- APP_VERSIJA (zemāk) redzama katras lapas apakšā – palielini to pēc katras izmaiņas, lai pārbaudītu, vai Streamlit rāda jauno failu.
"""
import datetime
import hashlib
import hmac
import html as _html
import json
import os
import re
import tempfile
import time
import zlib
from datetime import timedelta

import numpy as np
import pandas as pd
import streamlit as st

import datu_apstrade as da
import i18n  # valodas (EN / LV): tulkošana tieši pirms parādīšanas, tulkojumi – tulkojumi_en.py
import modelis  # Puasona prognožu modelis

# Neobligātie moduļi: ja fails nav augšupielādēts repozitorijā, lietotne darbojas bez attiecīgās funkcijas (nevis apstājas ar kļūdu)
try:
    import fakti         # "Interesanti fakti": comebacks un 3. perioda statistika (fakti.py)
except ImportError:
    fakti = None
try:
    import lokacijas     # ceļojuma un atpūtas faktori
except ImportError:
    lokacijas = None
try:
    from fons import FONS_DATA_URI      # lapas fona attēls (ledus ar NHL logo)
except ImportError:
    FONS_DATA_URI = None
try:
    import picks                        # Picks: likmju atlase pēc vērtības (EV, Kelly) un vēsture (picks.py)
except ImportError:
    picks = None
try:
    import rulli                        # komandu izvēle ar rullīšiem (salīdzināšanas lapā); bez tā tiek rādītas parastas izvēlnes
except ImportError:
    rulli = None


# Streamlit Cloud pēc augšupielādes ne vienmēr pārlādē mūsu pašu moduļus (tie paliek atmiņā vecajā versijā, un jaunais app.py
# tad nevar atrast jaunās funkcijas). Tāpēc katrā palaišanā: ja moduļa fails ir mainījies, tas tiek pārlādēts.
def _parladet_mainitos_modulus():
    import importlib
    import sys as _sys
    for _nos in ("datu_apstrade", "lokacijas", "xg", "modelis", "fakti", "rulli", "fons", "picks", "i18n"):
        _m = _sys.modules.get(_nos)
        _f = getattr(_m, "__file__", None) if _m is not None else None
        if not _f or not os.path.exists(_f):
            continue
        _mt = os.path.getmtime(_f)
        if getattr(_m, "_nhl_mtime", None) != _mt:       # pirmo reizi šajā procesā vai fails mainījies → pārlādē
            try:
                importlib.reload(_m)
            except Exception:
                pass
        _m._nhl_mtime = _mt


_parladet_mainitos_modulus()

st.set_page_config(page_title="NHL stats", page_icon=":material/sports_hockey:", layout="wide",
                   initial_sidebar_state="collapsed")
VALODA = i18n.sakt()          # vienmēr "en" (kopš 11.12.2026 lietotne tikai angliski; i18n.FIKSETA_VALODA)
T = i18n.T


# ============================================================================
# PAROLE (ieteicams: Streamlit Cloud → Settings → Secrets → APP_PASSWORD = "...")
# ============================================================================
def _parole():
    """Parole tiek ņemta tikai no Streamlit Secrets (kodā tās nav). Atgriež None, ja nav iestatīta."""
    try:
        v = str(st.secrets["APP_PASSWORD"])
        return v or None
    except Exception:
        return None


# Saites uz citām cilnēm: katra jauna cilne ir jauna sesija un prasītu paroli. Tāpēc saitēs, ko lietotne pati izveido (piem., burbuļos), tiek pievienots
# īslaicīgs paraksts t=... (HMAC no derīguma laika ar paroli kā atslēgu; pati parole tajā nav). Jaunā cilne to pārbauda un paraksts tiek noņemts no adreses.
SAITES_ZETONA_STUNDAS = 8


def _auth_zetons(parole, lidz):
    return f"{lidz}.{hmac.new(parole.encode(), f'nhl-saite:{lidz}'.encode(), hashlib.sha256).hexdigest()}"


def _auth_zetons_derigs(zetons, parole):
    try:
        lidz, paraksts = str(zetons).split(".", 1)
        if int(lidz) < time.time():
            return False
        return hmac.compare_digest(paraksts, _auth_zetons(parole, int(lidz)).split(".", 1)[1])
    except Exception:
        return False


def saites_zetons():
    """Derīgs 8-9 stundas (laiks noapaļots uz stundu, lai HTML nemainās katrā izpildē). None, ja parole nav iestatīta."""
    p = _parole()
    return _auth_zetons(p, (int(time.time()) // 3600 + SAITES_ZETONA_STUNDAS + 1) * 3600) if p else None


# Pieteikšanās atcerēšanās pēc lapas atsvaidzināšanas: pēc paroles ievades pārlūka localStorage tiek saglabāts paraksts (HMAC no derīguma
# laika ar paroli kā atslēgu; pati parole tajā nav). Jaunā sesijā (refresh, jauna cilne) mazs komponents to nolasa un nodod Python, kas to pārbauda.
# localStorage nav atkarīgs no sīkdatnēm un Streamlit Cloud starpniekservera; paraksts nav redzams adresē. Paroles maiņa visus parakstus anulē.
ATCERETIES_DIENAS = 3          # pēc paroles ievades pārlūks to atceras 3 dienas (termiņš netiek pagarināts, lietojot lapu)
_AUTH_HTML = """<!doctype html><html><head><meta charset="utf-8"></head><body style="margin:0"><script>
(function () {
  var NOS = 'nhl_auth', atbildets = false;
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
def _auth_komponents():
    """Komponents deklarēts vienreiz uz procesu; mapes nosaukums satur satura jaucējkodu (pārlūks neizmanto veco versiju)."""
    import streamlit.components.v1 as components
    h = hashlib.md5(_AUTH_HTML.encode("utf-8")).hexdigest()[:10]
    mape = os.path.join(tempfile.gettempdir(), f"nhl_auth_{h}")
    os.makedirs(mape, exist_ok=True)
    fails = os.path.join(mape, "index.html")
    if not os.path.exists(fails):
        with open(fails, "w", encoding="utf-8") as f:
            f.write(_AUTH_HTML)
    return components.declare_component(f"nhl_auth_{h}", path=mape)


# Pieteikšanās ekrāns (kopš 11.12.2026 – dizains "C2 · viss centrā"): zīmola zils fons ar režģi, centra aplis un sarkanā centra līnija,
# "ICE MATH / NHL stats" ar sadaļām, paroles lauks ar apakšlīniju (iedegas ciānā), acs poga (Streamlit iebūvētā "Show password",
# agrāk paslēpta), xG līkne apakšā. Lauks un kļūda – Streamlit elementi ar position: fixed; dekors – LOGIN_DEKORS (neklikšķināms).
LOGIN_CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');
header[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"], footer { display: none !important; }
.stApp .stMainBlockContainer, .stApp [data-testid="stMainBlockContainer"] { padding: 0 !important; max-width: none !important; }
.stApp [data-testid="stTextInput"] { position: fixed !important; z-index: 1000; margin: 0 !important; }
.stApp [data-testid="stTextInput"] label, .stApp [data-testid="InputInstructions"],
.stApp [data-testid="stTextInput"] button[aria-label="Clear entry"] { display: none !important; }
/* iekšējie Streamlit slāņi caurspīdīgi – redzams tikai mūsu lauks */
.stApp [data-testid="stTextInput"] div, .stApp [data-testid="stTextInput"] input {
  background: transparent !important; background-color: transparent !important; border: none !important; box-shadow: none !important; outline: none !important; }
.stApp [data-testid="stTextInput"] input { text-align: center; padding-left: 2.7rem !important; padding-right: .3rem !important; }
/* acs: Streamlit poga "Show password" / "Hide password" */
.stApp [data-testid="stTextInput"] button[aria-label="Show password"], .stApp [data-testid="stTextInput"] button[aria-label="Hide password"] {
  display: flex !important; align-items: center; justify-content: center; width: 2.7rem; min-width: 2.7rem; height: 2.4rem; margin: 0 .2rem 0 0;
  background: transparent !important; border: 0 !important; border-radius: 10px; cursor: pointer; padding: 0 !important;
  transition: color .15s ease, background .15s ease, transform .15s ease; }
.stApp [data-testid="stTextInput"] button[aria-label="Show password"] *, .stApp [data-testid="stTextInput"] button[aria-label="Hide password"] * { color: inherit !important; }
.stApp [data-testid="stTextInput"] button[aria-label="Show password"] [data-testid="stIconMaterial"],
.stApp [data-testid="stTextInput"] button[aria-label="Hide password"] [data-testid="stIconMaterial"] { font-size: 1.3rem !important; }
.stApp [data-testid="stTextInput"] button[aria-label="Hide password"] { transform: scale(1.06); }
.login-dekors, .login-dekors * { pointer-events: none; box-sizing: border-box; }
.st-key-auth_lasit, .st-key-auth_krat { position: absolute !important; width: 0; height: 0; overflow: hidden; margin: 0 !important; }   /* pārlūka atmiņas komponents – neredzams */
.stApp:has(.login-err) .login-mez { visibility: hidden; }
@keyframes login-iebid { from { opacity: 0; transform: translate(-50%, calc(-50% + 14px)); } to { opacity: 1; transform: translate(-50%, -50%); } }

.stApp { background: radial-gradient(ellipse 60% 70% at 78% 50%, rgba(34,211,238,.10), transparent 65%),
  linear-gradient(135deg, #000066 0%, #000039 52%, #000024 100%) !important; }
.lc-rezgis { position: fixed; inset: 0; z-index: 1;
  background-image: linear-gradient(rgba(255,255,255,.045) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,.045) 1px, transparent 1px);
  background-size: 44px 44px; -webkit-mask-image: radial-gradient(ellipse 85% 75% at 50% 50%, #000 40%, transparent 100%);
  mask-image: radial-gradient(ellipse 85% 75% at 50% 50%, #000 40%, transparent 100%); }
.lc-likne { position: fixed; left: 0; right: 0; bottom: 0; height: 38vh; z-index: 2; opacity: .9; }
.lc-likne svg { width: 100%; height: 100%; }
.lc-zimols { position: fixed; top: 50%; left: 31%; transform: translate(-50%, -50%); z-index: 900; width: min(460px, 44vw);
  font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif; color: #fff; animation: login-iebid .55s cubic-bezier(.2,.8,.2,1) both; }
.lc-zimols .lc-mazs { font-size: .78rem; letter-spacing: .34em; color: #67e8f9; font-weight: 700; text-transform: uppercase; }
.lc-zimols .lc-liels { font-size: clamp(3rem, 7.2vw, 5.6rem); line-height: .95; font-weight: 800; letter-spacing: -.035em; margin: .35rem 0 .7rem; }
.lc-zimols .lc-liels span { font-weight: 300; color: rgba(255,255,255,.72); }
.lc-zimols .lc-cipi { display: flex; flex-wrap: wrap; gap: .45rem; }
.lc-zimols .lc-cipi span { font-size: .74rem; color: rgba(255,255,255,.78); border: 1px solid rgba(255,255,255,.18); border-radius: 999px;
  padding: .28rem .7rem; background: rgba(255,255,255,.04); }
.lc-forma { position: fixed; top: 50%; left: 72%; transform: translate(-50%, -50%); width: min(330px, 40vw); height: 190px; z-index: 900;
  font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif; animation: login-iebid .55s .06s cubic-bezier(.2,.8,.2,1) both; }
.lc-forma .lc-lbl { position: absolute; top: 34px; left: 0; font-size: .72rem; letter-spacing: .3em; color: #67e8f9; font-weight: 700; }
.lc-forma .lc-mez { position: absolute; bottom: 30px; left: 0; font-size: .76rem; color: rgba(255,255,255,.55); }
.lc-forma .lc-mez b { color: #fff; font-weight: 600; }
.stApp [data-testid="stTextInput"] { top: calc(50% + 2px); left: 72%; transform: translate(-50%, -50%); width: min(330px, 40vw) !important;
  border-bottom: 2px solid rgba(255,255,255,.32); transition: border-color .2s ease; animation: login-iebid .55s .1s cubic-bezier(.2,.8,.2,1) both; }
.stApp [data-testid="stTextInput"]::after { content: ""; position: absolute; left: 0; bottom: -2px; height: 2px; width: 0; background: #22d3ee;
  box-shadow: 0 0 12px rgba(34,211,238,.8); transition: width .3s ease; }
.stApp [data-testid="stTextInput"]:focus-within::after { width: 100%; }
.stApp [data-testid="stTextInput"] input { height: 3.1rem; text-align: left; padding-left: .1rem !important; color: #fff !important; -webkit-text-fill-color: #fff;
  caret-color: #22d3ee; font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif; font-size: 1.25rem; font-weight: 600; letter-spacing: .18em; }
.stApp [data-testid="stTextInput"] input::placeholder { color: rgba(255,255,255,.35) !important; -webkit-text-fill-color: rgba(255,255,255,.35);
  letter-spacing: .06em; font-weight: 400; }
.stApp [data-testid="stTextInput"] button[aria-label="Show password"], .stApp [data-testid="stTextInput"] button[aria-label="Hide password"] { color: rgba(255,255,255,.55) !important; }
.stApp [data-testid="stTextInput"] button[aria-label="Show password"]:hover, .stApp [data-testid="stTextInput"] button[aria-label="Hide password"] {
  color: #22d3ee !important; background: rgba(34,211,238,.10) !important; }
.login-err { position: fixed; top: calc(50% + 46px); left: 72%; transform: translateX(-50%); width: min(330px, 40vw); z-index: 1000;
  color: #fca5a5; font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif; font-size: .8rem; font-weight: 600; letter-spacing: .03em; }
@media (max-width: 760px) {
  .lc-zimols { top: 27%; left: 50%; width: 86vw; text-align: center; }
  .lc-zimols .lc-cipi { justify-content: center; }
  .lc-forma { top: 64%; left: 50%; width: 82vw; }
  .stApp [data-testid="stTextInput"] { top: calc(64% + 2px); left: 50%; width: 82vw !important; }
  .login-err { top: calc(64% + 46px); left: 50%; width: 82vw; }
  .lc-likne { height: 20vh; opacity: .7; }
}

.lc2-aplis { position: fixed; top: 44%; left: 50%; width: min(560px, 92vw); aspect-ratio: 1; transform: translate(-50%, -50%); z-index: 3;
  border-radius: 50%; border: 2px solid rgba(103,232,249,.10); box-shadow: inset 0 0 80px rgba(34,211,238,.05); }
.lc2-aplis::after { content: ""; position: absolute; left: 50%; top: 50%; width: 10px; height: 10px; margin: -5px 0 0 -5px; border-radius: 50%;
  background: rgba(103,232,249,.35); box-shadow: 0 0 18px rgba(103,232,249,.6); }
.lc2-linija { position: fixed; left: 0; right: 0; top: 44%; height: 2px; z-index: 3;
  background: linear-gradient(90deg, transparent, rgba(239,68,68,.16) 25%, rgba(239,68,68,.16) 75%, transparent); }
.lc-zimols { top: 33%; left: 50%; width: min(620px, 90vw); text-align: center; }
.lc-zimols .lc-liels { font-size: clamp(3.2rem, 8vw, 6.4rem); }
.lc-zimols .lc-cipi { justify-content: center; }
.lc-forma { top: 63%; left: 50%; width: min(360px, 82vw); height: 170px; text-align: center; }
.lc-forma .lc-lbl { left: 0; right: 0; top: 26px; }
.lc-forma .lc-mez { left: 0; right: 0; bottom: 24px; }
.stApp [data-testid="stTextInput"] { top: calc(63% + 2px); left: 50%; width: min(360px, 82vw) !important; }
.stApp [data-testid="stTextInput"]::after { left: 50%; transform: translateX(-50%); }
.stApp [data-testid="stTextInput"] input { text-align: center; padding-left: 2.7rem !important; }
.login-err { top: calc(63% + 46px); left: 50%; width: min(360px, 82vw); text-align: center; }
@media (max-width: 760px) {
  .lc-zimols { top: 30%; }
  .lc-forma { top: 62%; left: 50%; width: 82vw; }
  .stApp [data-testid="stTextInput"] { top: calc(62% + 2px); left: 50%; width: 82vw !important; }
  .login-err { top: calc(62% + 46px); left: 50%; width: 82vw; }
  .lc2-aplis, .lc2-linija { top: 30%; }
}
</style>"""
LOGIN_DEKORS = """<div class="login-dekors"><div class="lc-rezgis"></div><div class="lc2-linija"></div><div class="lc2-aplis"></div><div class="lc-likne"><svg viewBox="0 0 1200 300" preserveAspectRatio="none">
<defs><linearGradient id="lcg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#22d3ee" stop-opacity=".22"/><stop offset="1" stop-color="#22d3ee" stop-opacity="0"/></linearGradient></defs>
<path d="M0,230 C90,210 140,170 220,182 C300,194 340,120 430,128 C520,136 560,200 650,170 C740,140 780,70 880,86 C980,102 1030,40 1200,52 L1200,300 L0,300 Z" fill="url(#lcg)"/>
<path d="M0,230 C90,210 140,170 220,182 C300,194 340,120 430,128 C520,136 560,200 650,170 C740,140 780,70 880,86 C980,102 1030,40 1200,52" fill="none" stroke="#22d3ee" stroke-width="2.2" stroke-opacity=".75"/>
<path d="M0,260 C120,250 200,238 300,240 C420,242 500,214 600,220 C720,227 800,196 900,190 C1000,184 1100,170 1200,160" fill="none" stroke="#a78bfa" stroke-width="1.6" stroke-opacity=".45" stroke-dasharray="5 7"/>
<g fill="#22d3ee"><circle cx="220" cy="182" r="4"/><circle cx="430" cy="128" r="4"/><circle cx="650" cy="170" r="4"/><circle cx="880" cy="86" r="4"/></g></svg></div>
<div class="lc-zimols"><div class="lc-mazs">Ice Math</div><div class="lc-liels">NHL <span>stats</span></div>
<div class="lc-cipi"><span>Predictions</span><span>xG</span><span>Fantasy</span><span>Referees</span></div></div>

<div class="lc-forma"><div class="lc-lbl">PASSWORD</div><div class="lc-mez login-mez">Press <b>Enter ↵</b> to sign in</div></div></div>"""


def check_password():
    if st.session_state.get("password_correct"):
        return True
    parole = _parole()
    if parole is None:
        st.error("Parole nav iestatīta. Streamlit Cloud → App settings → Secrets pievieno rindu: APP_PASSWORD = \"tava_parole\" "
                 "un spied Save changes (izmaiņas stājas spēkā aptuveni minūtes laikā).")
        return False

    zet = st.query_params.get("t")                       # saite no citas cilnes (burbulis u.c.): derīgs paraksts aizstāj paroles ievadi
    if zet and _auth_zetons_derigs(zet, parole):
        st.session_state["password_correct"] = True          # saite uz jaunu cilni: saglabāto pieteikšanos nepagarina
        try:
            del st.query_params["t"]                     # paraksts nepaliek adreses joslā
        except Exception:
            pass
        return True

    saglabats = None                                     # atcerētā pieteikšanās no pārlūka (localStorage); None = pārlūks vēl nav atbildējis
    try:
        with st.container(key="auth_lasit"):
            saglabats = _auth_komponents()(lasit=True, key="nhl_auth_lasit", default=None)
    except Exception:
        saglabats = ""
    if isinstance(saglabats, str) and saglabats and _auth_zetons_derigs(saglabats, parole):
        st.session_state["password_correct"] = True          # termiņš netiek pagarināts: parole jāievada vismaz reizi 3 dienās
        return True

    def entered():
        ievade = str(st.session_state.get("password", ""))
        st.session_state["password_correct"] = hmac.compare_digest(ievade.encode(), parole.encode())
        if st.session_state["password_correct"]:
            st.session_state["_auth_zetons"] = _auth_zetons(parole, int(time.time()) + ATCERETIES_DIENAS * 86400)
        st.session_state.pop("password", None)

    if saglabats is None and st.query_params.get("ievade") != "1":
        # Pārlūks vēl nav atbildējis, vai pieteikšanās ir saglabāta: paroles lauks netiek veidots vispār
        # (citādi pēc atbildes tas uz mirkli paliek redzams, kamēr lapa pārzīmējas).
        # Rezerve vienā elementā (pats sevi slēpj): ja atbilde nepienāk 4 s laikā, parādās saite uz paroles ievadi.
        st.markdown('<div style="visibility:hidden;animation:login-rezerve 0s linear 4s forwards;text-align:center;margin-top:35vh;font-size:.9rem">'
                    '<style>@keyframes login-rezerve { to { visibility: visible; } }</style>'
                    '<a href="?ievade=1" target="_top">Ievadīt paroli</a></div>', unsafe_allow_html=True)
        return False
    st.markdown(LOGIN_CSS + LOGIN_DEKORS, unsafe_allow_html=True)
    st.text_input("Password", type="password", placeholder="Password", label_visibility="collapsed", on_change=entered, key="password")
    if st.session_state.get("password_correct") is False:
        st.markdown('<div class="login-err">Incorrect password</div>', unsafe_allow_html=True)
    return False


APP_VERSIJA = "v1.1.70"   # formāts v1.1.N: N palielina par 1 ar katru izmaiņu      # palielini, kad augšupielādē jaunu app.py; redzama lapas apakšā
NAV_REZIMS = "pielagots"   # "pielagots" = augšējā josla ar hover izvēlnēm; "standarta" = Streamlit iebūvētā augšējā navigācija

NAV = [
    # zīmols "NHL stats" ved uz Fakti (atsevišķas pogas joslā tiem nav); sākumlapa vienmēr ir Karstākie spēlētāji
    {"zimols": ("lapa_fakti", "Fakti", "facts", "lightbulb")},
    # atsevišķas pogas joslā (bez izvēlnes); pirmā no tām (Karstākie spēlētāji) ir sākumlapa
    {"lapa": ("lapa_karstie", "Karstākie spēlētāji", "hot-players", "local_fire_department")},
    {"lapa": ("lapa_prognozes", "Prognozes", "predictions", "insights")},
    # grupas ar izvēlni (funkcija, nosaukums, url, Material ikona)
    {"grupa": "Komandas", "lapas": [
        ("lapa_parskats", "Līgas pārskats", "standings", "leaderboard"),
        ("lapa_salidzinat", "Salīdzināt komandas", "compare", "compare_arrows"),
        ("lapa_komanda", "Komandas statistika", "team", "groups"),
    ]},
    {"grupa": "Statistika", "lapas": [
        ("lapa_periodi", "Periodi", "periods", "view_timeline"),
        ("lapa_forma", "Forma un vārti", "form", "trending_up"),
        ("lapa_xg", "xG", "xg", "scatter_plot"),
        ("lapa_over_under", "Vairāk / Mazāk", "over-under", "swap_vert"),
        ("lapa_powerplay", "Vairākums", "powerplay", "bolt"),
        ("lapa_mazakums", "Mazākums", "penalty-kill", "shield"),
        ("lapa_otso", "OT / SO", "ot-so", "timer"),
        ("lapa_noraidijumi", "Noraidījumi", "penalties", "gavel"),
        ("lapa_b2b", "Back to Back", "back-to-back", "event_repeat"),
    ]},
    {"grupa": "Spēlētāji un tiesneši", "lapas": [
        ("lapa_speletaji", "Spēlētāji", "players", "person"),
        ("lapa_tiesnesi", "Tiesneši", "referees", "sports"),
    ]},
    # beigās atsevišķas sadaļas: Kalendārs (priekšpēdējais), Rezultāti (pēdējais)
    {"lapa": ("lapa_kalendars", "Kalendārs", "schedule", "calendar_month")},
    {"lapa": ("lapa_rezultati", "Rezultāti", "results", "sports_score")},
]


def _lazy(funkcijas_nosaukums):
    """Lapas funkcija tiek atrasta pēc nosaukuma izpildes brīdī (funkcijas ir definētas zemāk failā; izpildās tikai pēc pieteikšanās)."""
    def _izsaukt():
        globals()["_TABULU_SKAITS"][0] = 0                # tabulu numerācija katrā lapas izpildē sākas no jauna (stabilas kārtošanas atslēgas)
        globals()["_TB_KONT"][0] = 0
        globals()[funkcijas_nosaukums]()
    _izsaukt.__name__ = funkcijas_nosaukums
    return _izsaukt


LAPU_LV = {}                 # url → latviskais lapas nosaukums (loģikai; redzamais nosaukums ir tulkots)


def _lapa(rec, noklusejuma):
    f, nos, url, ikona = rec
    LAPU_LV[url] = nos
    return st.Page(_lazy(f), title=T(nos), icon=f":material/{ikona}:", url_path=url, default=noklusejuma)


STRUKTURA, _pirma = [], True            # [(tips, nosaukums, [(ieraksts, st.Page), ...]), ...]
ZIMOLA_LAPA = None
for _ier in NAV:
    if "zimols" in _ier:                                  # lapa zem zīmola (nav sākumlapa)
        ZIMOLA_LAPA = _lapa(_ier["zimols"], False)
        continue
    _recs = _ier["lapas"] if "grupa" in _ier else [_ier["lapa"]]
    _lapas = []
    for _rec in _recs:
        _lapas.append((_rec, _lapa(_rec, _pirma)))
        _pirma = False
    STRUKTURA.append(("grupa", _ier["grupa"], _lapas) if "grupa" in _ier else ("lapa", _recs[0][1], _lapas))
VISAS_LAPAS = [p for _, _, saraksts in STRUKTURA for _, p in saraksts] + ([ZIMOLA_LAPA] if ZIMOLA_LAPA else [])   # [0] = sākumlapa
# profilu lapas (kopš v1.1.67) – nav izvēlnē; atveras no meklētāja un tabulām: /player?id=8478402, /referee?n=Wes McCauley
PROFILS_SP = _lapa(("lapa_profils", "Player", "player", "person"), False)
PROFILS_TS = _lapa(("lapa_tiesnesis_profils", "Referee", "referee", "sports"), False)



# Navigācija tiek reģistrēta PIRMS paroles pārbaudes: tad adrese (piem., /rezultati?spele=...) tiek saglabāta arī tad, ja vispirms jāievada parole
if NAV_REZIMS == "pielagots":
    lapas = st.navigation(VISAS_LAPAS + [PROFILS_SP, PROFILS_TS], position="hidden")
else:
    lapas = st.navigation({**({"NHL stats": [ZIMOLA_LAPA]} if ZIMOLA_LAPA else {}), **{n: [p for _, p in s] for t, n, s in STRUKTURA}, "Profiles": [PROFILS_SP, PROFILS_TS]}, position="top")

if not check_password():
    st.stop()

if st.session_state.get("_auth_zetons"):
    try:
        with st.container(key="auth_krat"):
            _auth_komponents()(rakstit=st.session_state["_auth_zetons"], key="nhl_auth_rakstit", default=None)
    except Exception:
        pass


# ============================================================================
# STILS
# ============================================================================
st.markdown("""<style>
/* ===== Fonti: virsraksti un sadaļu nosaukumi - Plus Jakarta Sans, teksts - Inter (Google Fonts; ja nav pieejams, tiek lietots sistēmas fonts) ===== */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap');
.stApp, .stApp p, .stApp li, .stApp label, .stApp [data-testid="stMarkdownContainer"],
.stApp [data-testid="stCaptionContainer"] { font-family: 'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif; }
.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp h6, .stApp [data-testid="stHeading"] *,
.stApp button[data-baseweb="tab"] p, .stApp [data-testid="stWidgetLabel"] p, .stApp [data-testid="stExpander"] summary p,
.stApp [data-testid="stMetricLabel"] p {
  font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif !important; letter-spacing: -0.01em; }
.stApp h1 { font-weight: 800; font-size: 2.05rem; letter-spacing: -0.03em; margin: .2rem 0 .8rem 0; }
.stApp h2, .stApp h3 { font-weight: 700; letter-spacing: -0.02em; }
.stApp h5 { font-weight: 700; }
.stApp [data-testid="stWidgetLabel"] p { font-weight: 600; font-size: .8rem; opacity: .85; }
.stApp button[data-baseweb="tab"] p { font-weight: 600; }

/* ===== Vispārējais izskats ===== */
header[data-testid="stHeader"] { display: none; }
.stApp .stMainBlockContainer, .stApp [data-testid="stMainBlockContainer"] { padding-top: 1rem; max-width: 1500px; }
.stApp [data-testid="stMetric"], .stApp [data-testid="stVerticalBlockBorderWrapper"] { border-radius: 14px; }
.stApp [data-testid="stDataFrame"] { border-radius: 12px; overflow: hidden; }
.stApp [data-testid="stSegmentedControl"] button, .stApp button[kind="secondary"] { border-radius: 10px; }
.stApp [data-testid="stExpander"] { border-radius: 12px; }

/* ===== Augšējā josla un navigācija: NAV_CSS (pie funkcijas augseja_josla, kopš v1.1.57) ===== */
/* tukšais konteiners ar skriptu netraucē izkārtojumam */
div[data-testid="stElementContainer"]:has(iframe[height="0"]) { position: absolute; width: 0; height: 0; margin: 0; overflow: hidden; }

/* ===== Spēles kartīte (Rezultāti) ===== */
.mc { display: grid; grid-template-columns: minmax(0,1fr) auto minmax(0,1fr); align-items: center; gap: .9rem; padding: .5rem .2rem 0; }
.mc-team { display: flex; align-items: center; gap: .8rem; min-width: 0; }
.mc-away { justify-content: flex-end; text-align: right; }
.mc-home { justify-content: flex-start; text-align: left; }
.mc-logo { width: 4.6rem; height: 4.6rem; object-fit: contain; flex: 0 0 auto; }
.mc-name { font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif; font-size: 1.15rem; font-weight: 500; line-height: 1.2; }
.mc-name.uzv-nos { font-weight: 800; }
.mc-mid { display: flex; flex-direction: column; align-items: center; gap: .45rem; }
.mc-score { display: flex; align-items: center; justify-content: center; font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif;
  font-weight: 800; font-size: 3.5rem; line-height: 0; padding: .45rem 0; }
/* rezultāta cipari ir SVG teksts: pamatlīnija un krāsu pāreja nav atkarīgas no fonta metrikas, tāpēc apakšas netiek nogrieztas.
   Pamatlaikā izšķirta spēle - zaļš (uzvarētājs) / sarkans (zaudētājs) pa visu ciparu; spēle ar papildlaiku - apakšā līdz vidum oranžs, augšā līdz vidum zaļš/sarkans */
.mc-score svg { display: block; height: 1em; overflow: visible; }
.mc-score text { font-family: inherit; font-weight: inherit; }
.mc-outcome { font-size: .72rem; font-weight: 700; letter-spacing: .07em; text-transform: uppercase; padding: .15rem .7rem;
  border-radius: 999px; border: 1px solid rgba(127,127,127,.45); opacity: .85; }
.mc-lines { margin-top: .45rem; text-align: center; font-size: .88rem; opacity: .72; line-height: 1.75; }

/* ===== Rezultāti: datuma josla (iepriekšējā diena / datums / nākamā diena): vienādi, treknraksts, centrēts teksts ===== */
.st-key-datums_josla { display: flex !important; flex-direction: row !important; flex-wrap: wrap; justify-content: center;
  align-items: center; gap: .6rem !important; margin-bottom: .4rem; }
.st-key-datums_josla > div { width: auto !important; flex: 0 0 auto; }
.st-key-datums_josla button { justify-content: center; padding-left: 1.1rem; padding-right: 1.1rem; }
.st-key-datums_josla button, .st-key-datums_josla button p { font-weight: 700 !important; text-align: center; }
.st-key-datums_josla button p { font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif !important; }
/* Datuma lauks: pats Streamlit lauks ir neredzams (opacity 0), bet aizpilda visu rāmīti un saņem klikšķus, tāpēc kalendārs atveras uzreiz;
   redzamo izskatu (balts fons, apmale, centrēts treknraksts) zīmējam mēs, tāpēc tas izskatās kā blakus pogas un nav atkarīgs no Streamlit iekšējās struktūras.
   Datuma tekstu ieliek ::after satura vērtībā (to uzstāda Python katrā izpildē). */
.st-key-datums_lauks { position: relative !important; width: 10rem !important; height: 2.5rem; flex: 0 0 auto; overflow: hidden; box-sizing: border-box;
  background: linear-gradient(135deg, #0b1466 0%, #000039 100%) !important; border: 1px solid rgba(255,255,255,.12) !important; border-radius: 999px !important;
  color: #ffffff; box-shadow: 0 4px 12px rgba(0,0,57,.22); transition: border-color .15s ease; cursor: pointer; }
.st-key-datums_lauks > * { position: absolute !important; inset: 0; width: 100% !important; height: 100% !important; margin: 0 !important; opacity: 0; }
.st-key-datums_lauks::after { position: absolute; inset: 0; display: flex; align-items: center; justify-content: center; pointer-events: none;
  font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif; font-size: 1rem; font-weight: 700; letter-spacing: .01em; }
.st-key-datums_lauks:hover, .st-key-datums_lauks:focus-within { border-color: #3b82f6; }
.st-key-auth_krat { position: absolute !important; width: 0; height: 0; overflow: hidden; margin: 0 !important; padding: 0 !important; }
.st-key-nav_skripts { position: absolute !important; width: 0; height: 0; overflow: hidden; margin: 0 !important; padding: 0 !important; }

/* ===== HTML tabula ar uznirstošajiem burbuļiem (spēļu saraksts, uzvedot peli uz "Sp.") ===== */
.tb-wrap { width: 100%; }
.tb { width: 100%; border-collapse: collapse; font-size: .9rem; }
.tb th, .tb td { padding: .45rem .65rem; border-bottom: 1px solid rgba(128,128,128,.22); text-align: right; white-space: nowrap; vertical-align: middle; }
.tb th { font-weight: 600; background: transparent; border-bottom: 2px solid rgba(128,128,128,.4); font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif; font-size: .82rem; }
.tb th.l, .tb td.l { text-align: left; }
.tb td.w { white-space: normal; min-width: 20rem; text-align: left; font-size: .85rem; }
.tb tbody tr:hover { background: rgba(59,130,246,.07); }
.tb td.lg { text-align: center; padding: .3rem .5rem; }
.tb img.tb-logo { display: block; margin: 0 auto; width: 38px !important; height: 38px !important; max-width: none !important; object-fit: contain; }
/* procentu kolonnas (kopš v1.1.55): skaitlis + plāna josla, krāsa pēc vietas tabulā (zaļa / zila / dzeltena / sarkana) */
.tb .pb2 { display: inline-flex; align-items: center; justify-content: flex-end; gap: .55rem; }
.tb .pb2 b { font-weight: 700; min-width: 2.7rem; text-align: right; }
.tb .pb2 .tr { flex: 0 0 auto; width: 72px; height: 6px; border-radius: 999px; background: rgba(128,128,128,.22); overflow: hidden; }
.tb .pb2 .tr i { display: block; height: 100%; border-radius: 999px; }
.pb2.k3 .tr i { background: linear-gradient(90deg, #4ade80, #16a34a); } .pb2.k3 b { color: #15803d; }
.pb2.k2 .tr i { background: linear-gradient(90deg, #60a5fa, #2563eb); } .pb2.k2 b { color: #1d4ed8; }
.pb2.k1 .tr i { background: linear-gradient(90deg, #fcd34d, #f59e0b); } .pb2.k1 b { color: #b45309; }
.pb2.k0 .tr i { background: linear-gradient(90deg, #fca5a5, #ef4444); } .pb2.k0 b { color: #b91c1c; }
html:not(.gaiss) .pb2.k3 b { color: #4ade80; } html:not(.gaiss) .pb2.k2 b { color: #93c5fd; }
html:not(.gaiss) .pb2.k1 b { color: #fcd34d; } html:not(.gaiss) .pb2.k0 b { color: #fca5a5; }
/* tabulas ar procentu joslām nav izstieptas: platums pēc satura; "Kārtot" poga paliek pie tabulas labās malas */
.tb.kompakta { width: auto; }
[class*="st-key-tbc_"] { width: fit-content !important; max-width: 100%; }
[class*="st-key-tbc_"] > div { width: 100% !important; }
/* burbuļi: izskats un uzvedība kā Streamlit paskaidrojumiem virsrakstos */
.tb .spw, .tb .tbh { position: relative; display: inline-block; }
.tb .spw { cursor: help; border-bottom: 1px dotted rgba(128,128,128,.8); }
.tb .tbh { cursor: help; }
.tb .bubble { display: none; position: absolute; top: 100%; left: 50%; transform: translateX(-50%); margin-top: 6px; z-index: 1500;
  width: max-content; max-width: 21rem; padding: .5rem .75rem; background: #ffffff; color: #31333f; border: 1px solid rgba(49,51,63,.12);
  border-radius: .5rem; box-shadow: 0 .25rem 1rem rgba(0,0,0,.18); font-size: .85rem; font-weight: 400; line-height: 1.55;
  text-align: left; white-space: normal; font-family: 'Inter', system-ui, sans-serif; letter-spacing: 0; text-transform: none; }
.tb .bubble::before { content: ""; position: absolute; left: 0; right: 0; top: -9px; height: 9px; }
.tb th:nth-last-child(-n+3) .bubble { left: auto; right: 0; transform: none; }
.tb .spw:hover .bubble, .tb .tbh:hover .bubble { display: block; }
.tb .bt { display: block; font-weight: 700; margin-bottom: .2rem; }
.tb .bl { display: block; white-space: nowrap; }
.tb .bubble a { color: #2563eb; text-decoration: underline; font-weight: 600; }
.tb .bubble .bpiez { opacity: .75; }
/* Karstākie spēlētāji (kopš 09.11.2026): statuss zem vārda, forma (stabiņi + zīmīte), divrindu šūnas */
.fb.kv { display: inline-flex; flex-direction: column; align-items: flex-start; gap: 1px; }
.fb.kv .knm { font-weight: 600; }
.fb.kv .kss, .fb.kv .ksm { font-size: .74rem; opacity: .8; }
.fb.kv .kss { display: inline-flex; align-items: center; gap: 7px; opacity: 1; font-weight: 600; }
.kss .kik { display: inline-flex; background: none; border: 0; padding: 0; align-items: center; gap: 2px; line-height: 1; }
.kss .kik svg { width: 13px; height: 13px; flex: 0 0 auto; }
.kss .kik.f3 { color: #ef4444; } .kss .kik.f2 { color: #f59e0b; } .kss .kik.m { color: #3b82f6; } .kss .kik.v { color: #8b5cf6; }
html:not(.gaiss) .kss .kik.m { color: #60a5fa; } html:not(.gaiss) .kss .kik.v { color: #a78bfa; }
.kss { display: inline-flex; align-items: center; gap: 7px; }
.fb.kf { gap: 8px; }
.fb.kf .kst { display: inline-flex; align-items: flex-end; gap: 3px; height: 28px; }
.fb.kf .kst b { display: inline-block; width: 7px; border-radius: 2px; background: #3b82f6; }
.fb.kf .kst b.v { background: #8b5cf6; }
.fb.kf .kst b.n { opacity: .35; }
.fb.kf .kchip { min-width: 2.1rem; padding: .1rem .4rem; border-radius: 999px; font-size: .78rem; font-weight: 700; text-align: center; color: #fff; }
.kchip.k3 { background: #ef4444; } .kchip.k2 { background: #f59e0b; } .kchip.k1 { background: #eab308; color: #1f2937 !important; } .kchip.k0 { background: rgba(128,128,128,.45); }
/* šaurs ekrāns vai ierīce bez peles: tabula ritinās horizontāli, burbulis atveras kā apakšējā lapa (fiksēts, tāpēc netiek nogriezts) un paliek atvērts, kamēr lietotājs tajā klikšķina */
@media (max-width: 900px), (hover: none) {
  .tb-wrap { overflow-x: auto; }
  .tb td.tbsp { cursor: pointer; }
  .tb td.tbsp:focus-within .bubble, .tb th:focus-within .bubble, .tb .spw:focus-within .bubble { display: block; }      /* pieskāriens atver, kamēr fokuss ir burbulī */
  .tb .bubble, .tb th:nth-last-child(-n+3) .bubble { position: fixed; left: .5rem; right: .5rem; top: auto; bottom: calc(4rem + env(safe-area-inset-bottom, 0px)); transform: none; width: auto; max-width: none;
    max-height: 55vh; overflow-y: auto; margin: 0; z-index: 2000; box-shadow: 0 -.25rem 1.5rem rgba(0,0,0,.28); }
  .tb .bubble::before { display: none; }
}

/* ===== Filtru rinda: pogu grupas blakus pa kreisi (bez lielām starpām), pārnesas nākamajā rindā, ja neietilpst ===== */
[class*="st-key-frinda_"] { display: flex !important; flex-direction: row !important; flex-wrap: wrap; align-items: flex-end; gap: .55rem 1.8rem !important; }
[class*="st-key-frinda_"] > div { width: auto !important; flex: 0 0 auto; min-width: 0; }

/* ===== Tabulas: kārtošanas izvēlne (⇅ Kārtot), pielīpošais virsraksts un pirmā kolonna ===== */
[class*="st-key-tbs_"] { display: flex !important; flex-direction: row !important; justify-content: flex-end; margin-bottom: -.35rem; }
[class*="st-key-tbs_"] > div { width: auto !important; flex: 0 0 auto; }
[class*="st-key-tbs_"] button { background: linear-gradient(135deg, #0b1466 0%, #000039 100%) !important; border: 1px solid rgba(255,255,255,.12) !important;
  border-radius: 999px !important; min-height: 2rem; padding: .2rem .95rem !important; box-shadow: 0 4px 12px rgba(0,0,57,.22); }
[class*="st-key-tbs_"] button p { color: #e2e8f0 !important; font-weight: 600 !important; font-size: .84rem; white-space: nowrap;
  font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif !important; }
/* izvēlnes bultiņa (Material ikona) paslēpta: ar citu fontu tā parādās kā teksts "expand_more" */
[class*="st-key-tbs_"] button [data-testid="stIconMaterial"], [class*="st-key-tbs_"] button span[translate="no"], [class*="st-key-tbs_"] button svg,
[class*="st-key-tbs_"] button > span:not(:has(p)), [class*="st-key-tbs_"] button > div > span:not(:has(p)) { display: none !important; }
.tbm-lab { font-size: .72rem; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; opacity: .6; margin: .1rem 0 -.2rem .1rem; }
[class*="st-key-tbm_"] [data-testid="stMarkdownContainer"] { margin-bottom: 0 !important; }
[class*="st-key-tbmk_"], [class*="st-key-tbmd_"] { display: flex !important; flex-direction: row !important; flex-wrap: wrap; gap: .35rem !important; max-width: 22rem; }
[class*="st-key-tbmk_"] > div, [class*="st-key-tbmd_"] > div { width: auto !important; flex: 0 0 auto; }
[class*="st-key-tbmk_"] button, [class*="st-key-tbmd_"] button { border-radius: 999px !important; min-height: 1.9rem; padding: .1rem .75rem !important;
  border: 1px solid rgba(128,128,128,.3) !important; background: transparent !important; }
[class*="st-key-tbmk_"] button p, [class*="st-key-tbmd_"] button p { font-size: .8rem; font-weight: 600 !important; }
[class*="st-key-tbmk_"] button[data-testid="stBaseButton-primary"], [class*="st-key-tbmk_"] button[kind="primary"],
[class*="st-key-tbmd_"] button[data-testid="stBaseButton-primary"], [class*="st-key-tbmd_"] button[kind="primary"] {
  background: linear-gradient(135deg, #2563eb 0%, #1e3a8a 100%) !important; border-color: rgba(147,197,253,.5) !important; }
[class*="st-key-tbmk_"] button[data-testid="stBaseButton-primary"] p, [class*="st-key-tbmk_"] button[kind="primary"] p,
[class*="st-key-tbmd_"] button[data-testid="stBaseButton-primary"] p, [class*="st-key-tbmd_"] button[kind="primary"] p { color: #fff !important; }
/* virsraksta rinda pielīp: datorā lapas augšā (zem pielipušās joslas), garām tabulām telefonā - tabulas lodziņa augšā */
.tb thead th { position: sticky; top: var(--tb-top, 0px); z-index: 3; background: #eef3f9; }          /* necaurspīdīgs, lai zem tā ritinātais saturs neparādās */
.tb td.c0, .tb th.c0, .tb td.c1, .tb th.c1 { position: sticky; z-index: 2; background: #eef3f9; }
.tb th.c0, .tb th.c1 { z-index: 4; }
.tb td.c0, .tb th.c0 { left: 0; }
.tb td.c0:has(+ td.c1), .tb th.c0:has(+ th.c1) { width: 2.3rem; min-width: 2.3rem; max-width: 2.3rem; box-sizing: border-box; padding-left: .3rem; padding-right: .3rem; }
.tb td.c1, .tb th.c1 { left: 2.3rem; box-shadow: 1px 0 0 rgba(128,128,128,.25); }
.tb td.c0:not(:has(+ td.c1)), .tb th.c0:not(:has(+ th.c1)) { box-shadow: 1px 0 0 rgba(128,128,128,.25); }
@media (max-width: 900px), (hover: none) {
  .tb-wrap.garsa { max-height: 72vh; overflow: auto; overscroll-behavior: contain; border-bottom: 1px solid rgba(128,128,128,.25); }
  .tb thead th { top: 0; }
  .tb td.c0:not(:has(+ td.c1)), .tb th.c0:not(:has(+ th.c1)) { max-width: 8.5rem; white-space: normal; }
}

/* ===== Komandu logo režģis (Komandu statistika): bez rāmjiem, logo centrēti; katrs logo ir klikšķināms pa visu savu laukumu (neredzama poga virsū) ===== */
.st-key-kom_registis { display: grid !important; grid-template-columns: repeat(8, 4.9rem); justify-content: center; justify-items: center; align-items: center;
  gap: .45rem !important; margin: 0 auto 1rem; width: 100%; }
.st-key-kom_registis > div { width: 4.9rem !important; min-width: 0; }
[class*="st-key-kt_"] { position: relative !important; width: 4.9rem; height: 4.9rem; display: flex !important; align-items: center; justify-content: center;
  padding: 0 !important; border: none !important; background: none !important; box-shadow: none !important; cursor: pointer; }
[class*="st-key-kt_"] .kt-logo { opacity: .8; transition: filter .2s ease, transform .2s ease, opacity .2s ease; }       /* blur katram logo uzstādās no Python (attālums līdz izvēlētajam) */
@media (hover: hover) {      /* hover efekti tikai ierīcēs ar peli (uz telefona hover "pielīp" un iOS prasa dubultu pieskārienu) */
  [class*="st-key-kt_"]:hover { z-index: 5; }
  [class*="st-key-kt_"]:hover .kt-logo { filter: none !important; transform: scale(1.15); opacity: 1; }
}
.kt-logo { width: 3.4rem !important; height: 3.4rem !important; max-width: none !important; object-fit: contain; display: block; margin: 0 auto;
  pointer-events: none; -webkit-user-drag: none; }          /* palielinātais logo nedrīkst nosegt blakus esošo komandu pogas */
[class*="st-key-kt_"] button { touch-action: manipulation; -webkit-tap-highlight-color: transparent; }
[class*="st-key-kt_"][class*="_akt"] { z-index: 4; }
[class*="st-key-kt_"][class*="_akt"] .kt-logo, [class*="st-key-kt_"][class*="_akt"]:hover .kt-logo { transform: scale(1.7); opacity: 1; filter: drop-shadow(0 6px 10px rgba(0,0,0,.32)) !important;
  animation: kt-pulss 5.2s ease-in-out infinite; }
@keyframes kt-pulss { 0%, 100% { transform: scale(1.64); } 50% { transform: scale(1.78); } }          /* minimāla pulsēšana ap 1.7x */
@media (prefers-reduced-motion: reduce) { [class*="st-key-kt_"][class*="_akt"] .kt-logo { animation: none; } }
[class*="st-key-kt_"] > div:first-child { width: 100% !important; line-height: 0; display: flex; justify-content: center; }
[class*="st-key-kt_"] p { margin: 0 !important; }
.st-key-komreg_stils { position: absolute !important; width: 0; height: 0; overflow: hidden; margin: 0 !important; padding: 0 !important; }
/* neredzamā poga aizpilda visu laukumu: visi tās ietinumi (jebkura tipa elementi) tiek izstiepti 100% */
[class*="st-key-kt_"] > div:last-child { position: absolute !important; inset: 0; width: 100% !important; height: 100% !important; margin: 0 !important; opacity: 0; }
[class*="st-key-kt_"] > div:last-child * { width: 100% !important; height: 100% !important; min-height: 0 !important; margin: 0 !important; padding: 0 !important;
  display: block !important; box-sizing: border-box; }
@media (max-width: 640px) {
  .st-key-kom_registis { grid-template-columns: repeat(4, 4.4rem); }
  .st-key-kom_registis > div, [class*="st-key-kt_"] { width: 4.4rem !important; height: 4.4rem; }
  .kt-logo { width: 3rem !important; height: 3rem !important; }
}
/* izvēlētās komandas nosaukums virs statistikas: centrēts, liels */
.kom-nos { text-align: center; font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif; font-weight: 800; font-size: 2.7rem; line-height: 1.15;
  letter-spacing: -.01em; margin: 1.1rem 0 1.2rem; }
@media (max-width: 640px) { .kom-nos { font-size: 1.9rem; margin-top: .9rem; } }
/* pēdējā spēle: rezultāts kā saite uz Rezultātu sadaļu */

/* rezultātu kartīte: iznākuma poga (Pamatlaiks / OT / SO) atver detaļas; tad statistikas rindas pazūd */
.mc-box { position: relative; }
.mc-tg { position: absolute; opacity: 0; width: 0; height: 0; pointer-events: none; }
.mc-btn { cursor: pointer; position: relative; z-index: 5; user-select: none; transition: background .15s ease, color .15s ease, border-color .15s ease; }
.mc-btn:hover { border-color: #3b82f6 !important; color: #1d4ed8; }
.mc-tg:checked ~ .mc .mc-btn { background: linear-gradient(135deg, #0b1466 0%, #000039 100%); color: #ffffff; border-color: transparent !important; }
.mc-det { display: none; margin-top: .4rem; }
.mc-tg:checked ~ .mc-det { display: block; }
.mc-tg:checked ~ .mc-lines { display: none; }
.mc-det p { margin: .45rem 0; }
.mc-det .mc-dh { font-weight: 700; margin: .9rem 0 .3rem; }
@media (hover: hover) {
  .mc-btn::after { content: attr(data-tip); position: absolute; left: 50%; bottom: calc(100% + 6px); top: auto; transform: translateX(-50%); padding: .25rem .6rem;
    border-radius: .45rem; background: #262730; color: #fff; font-size: .75rem; font-weight: 600; letter-spacing: 0; text-transform: none; white-space: nowrap;
    opacity: 0; pointer-events: none; transition: opacity .12s ease; z-index: 30; box-shadow: 0 4px 12px rgba(0,0,0,.25); }
  .mc-btn:hover::after { opacity: 1; }
  .mc-tg:checked ~ .mc .mc-btn::after { content: "Aizvērt detaļas"; }
}
.st-key-rez_fokuss_kartite { border: 2px solid #3b82f6 !important; box-shadow: 0 0 0 3px rgba(59,130,246,.18); }

/* ===== Visas filtru / kārtošanas pogas: tumšas noapaļotas pogas (kā "Salīdzināt"), aktīvā zilā ===== */
[class*="st-key-pg_"] { gap: .35rem !important; }
[class*="st-key-pg_"] [data-testid="stMarkdownContainer"] { margin-bottom: 0 !important; }      /* Streamlit noklusējums -1rem lika uzrakstam uzbraukt pogām */
.pg-lab { font-size: .78rem; font-weight: 600; opacity: .7; margin: 0 0 .05rem .15rem; }
[class*="st-key-pgr_"], .st-key-sl_per, .st-key-cmp_vh, .st-key-cmp_va { display: flex !important; flex-direction: row !important; flex-wrap: wrap; gap: .4rem !important; }
[class*="st-key-pgr_"] > div, .st-key-sl_per > div, .st-key-cmp_vh > div, .st-key-cmp_va > div { width: auto !important; flex: 0 0 auto; }
[class*="st-key-pgr_"] button, .st-key-datums_josla button, .st-key-sl_per button, .st-key-cmp_vh button, .st-key-cmp_va button {
  background: linear-gradient(135deg, #0b1466 0%, #000039 100%) !important; border: 1px solid rgba(255,255,255,.12) !important; border-radius: 999px !important;
  min-height: 2.1rem; padding: .25rem .9rem !important; box-shadow: 0 4px 12px rgba(0,0,57,.22); transition: transform .15s ease, box-shadow .15s ease; }
[class*="st-key-pgr_"] button p, .st-key-datums_josla button p, .st-key-sl_per button p, .st-key-cmp_vh button p, .st-key-cmp_va button p {
  color: #cbd5e1 !important; font-weight: 600 !important; font-size: .88rem; font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif !important; }
[class*="st-key-pgr_"] button:hover, .st-key-datums_josla button:hover, .st-key-sl_per button:hover, .st-key-cmp_vh button:hover, .st-key-cmp_va button:hover {
  transform: translateY(-1px); box-shadow: 0 8px 18px rgba(10,15,28,.32); }
[class*="st-key-pgr_"] button:hover p, .st-key-sl_per button:hover p, .st-key-cmp_vh button:hover p, .st-key-cmp_va button:hover p, .st-key-datums_josla button:hover p { color: #ffffff !important; }
[class*="st-key-pgr_"] button[data-testid="stBaseButton-primary"], [class*="st-key-pgr_"] button[kind="primary"],
.st-key-sl_per button[data-testid="stBaseButton-primary"], .st-key-sl_per button[kind="primary"],
.st-key-cmp_vh button[data-testid="stBaseButton-primary"], .st-key-cmp_vh button[kind="primary"],
.st-key-cmp_va button[data-testid="stBaseButton-primary"], .st-key-cmp_va button[kind="primary"] {
  background: linear-gradient(135deg, #2563eb 0%, #1e3a8a 100%) !important; border-color: rgba(147,197,253,.5) !important;
  box-shadow: 0 0 0 2px rgba(59,130,246,.3), 0 6px 16px rgba(37,99,235,.32); }
[class*="st-key-pgr_"] button[data-testid="stBaseButton-primary"] p, [class*="st-key-pgr_"] button[kind="primary"] p,
.st-key-sl_per button[data-testid="stBaseButton-primary"] p, .st-key-sl_per button[kind="primary"] p,
.st-key-cmp_vh button[data-testid="stBaseButton-primary"] p, .st-key-cmp_vh button[kind="primary"] p,
.st-key-cmp_va button[data-testid="stBaseButton-primary"] p, .st-key-cmp_va button[kind="primary"] p { color: #ffffff !important; }

/* ===== Salīdzinājuma virsraksts: [mājinieki] [VS + maiņas poga] [viesi], zem nosaukumiem katras komandas Mājās/Izbraukumā ===== */
.st-key-cmp_head { display: flex !important; flex-direction: row !important; flex-wrap: nowrap; justify-content: center; align-items: flex-start;
  gap: 1.1rem !important; max-width: 900px; margin: .3rem auto .2rem; }
.st-key-cmp_head > div { width: auto !important; flex: 0 0 auto; min-width: 0; }
.st-key-cmp_ch, .st-key-cmp_ca { width: 15rem !important; align-items: center; gap: .6rem !important; }
.st-key-cmp_head [data-testid="stMarkdownContainer"] { margin-bottom: 0 !important; }      /* Streamlit noklusējums -1rem lika pogām uzbraukt nosaukumam */
.st-key-cmp_head .cmp-nos { margin-bottom: .15rem; }
.st-key-cmp_cm { width: 4.5rem !important; align-items: center; gap: .55rem !important; }
.st-key-cmp_vh, .st-key-cmp_va { justify-content: center; gap: .35rem !important; }
.st-key-cmp_vh button, .st-key-cmp_va button { min-height: 1.95rem; padding: .15rem .8rem !important; }
.st-key-cmp_vh button p, .st-key-cmp_va button p { font-size: .8rem; }
.st-key-sl_per { justify-content: center; margin: .5rem 0 .3rem; }
.cmp-nos .tip { font-weight: 800; }
.st-key-cmp_ch .cmp-col, .st-key-cmp_ca .cmp-col { width: 100%; }
/* maiņas poga (ikona) ar paskaidrojumu, uzejot ar peli */
.st-key-sl_maina { position: relative !important; width: 2.7rem !important; height: 2.7rem; cursor: pointer; flex: 0 0 auto; }
.st-key-sl_maina > div:first-child { width: 100% !important; line-height: 0; }
.st-key-sl_maina p { margin: 0 !important; }
.maina-ik { width: 2.7rem !important; height: 2.7rem !important; max-width: none !important; display: block; pointer-events: none; transition: transform .35s ease; }
.st-key-sl_maina > div:last-child { position: absolute !important; inset: 0; width: 100% !important; height: 100% !important; margin: 0 !important; opacity: 0; }
.st-key-sl_maina > div:last-child * { width: 100% !important; height: 100% !important; min-height: 0 !important; margin: 0 !important; padding: 0 !important; display: block !important; }
.st-key-sl_maina::after { content: "Salīdzināt citas komandas"; position: absolute; top: 100%; left: 50%; transform: translate(-50%, 6px); z-index: 30;
  padding: .3rem .65rem; border-radius: .45rem; background: #262730; color: #fff; font-size: .78rem; font-weight: 600; white-space: nowrap;
  opacity: 0; pointer-events: none; transition: opacity .12s ease; font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif; }
@media (hover: hover) { .st-key-sl_maina:hover::after { opacity: 1; } .st-key-sl_maina:hover .maina-ik { transform: rotate(180deg); } }
/* paskaidrojums, uzejot ar peli (vai pieskaroties) uz pasvītrota teksta */
.tip { position: relative; display: inline-block; cursor: help; text-decoration: underline dotted rgba(128,128,128,.8); text-underline-offset: 3px; outline: none; }
.tip .bubble { display: none; position: absolute; bottom: 100%; left: 50%; transform: translateX(-50%); margin-bottom: 6px; z-index: 40; width: max-content; max-width: 17rem;
  padding: .45rem .7rem; background: #ffffff; color: #31333f; border: 1px solid rgba(49,51,63,.12); border-radius: .5rem; box-shadow: 0 .25rem 1rem rgba(0,0,0,.18);
  font-size: .8rem; font-weight: 400; line-height: 1.45; text-align: left; white-space: normal; letter-spacing: 0; text-transform: none; }
.tip:hover .bubble, .tip:focus .bubble, .tip:focus-within .bubble { display: block; }
.kpi-l .tip .bubble { text-transform: none; letter-spacing: 0; font-weight: 400; font-size: .8rem; opacity: 1; line-height: 1.35; }
@media (max-width: 900px), (hover: none) {
  .tip .bubble { position: fixed; left: .5rem; right: .5rem; top: auto; bottom: calc(4rem + env(safe-area-inset-bottom, 0px)); transform: none; margin: 0;
    width: auto; max-width: none; max-height: 50vh; overflow-y: auto; z-index: 2000; font-size: .9rem; box-shadow: 0 -.25rem 1.5rem rgba(0,0,0,.28); }
}
/* peldošie logo: kad virsraksta logo vairs nav redzami, mazi logo "brauc līdzi" ekrāna augšā virs attiecīgās puses (ieslēdz skripts) */
.cmp-float { position: fixed; left: 50%; top: var(--cf-top, .5rem); width: min(900px, calc(100vw - 2rem)); display: flex; z-index: 900; pointer-events: none;
  opacity: 0; transform: translate(-50%, -16px); transition: opacity .22s ease, transform .22s ease; }
.cmp-float.on { opacity: 1; transform: translate(-50%, 0); }
.cf-k { width: 50%; display: flex; justify-content: center; }
.cf-c { display: flex; flex-direction: column; align-items: center; gap: 3px; padding: 5px 8px 5px; border-radius: 14px; background: rgba(255,255,255,.66);
  -webkit-backdrop-filter: blur(8px); backdrop-filter: blur(8px); box-shadow: 0 4px 14px rgba(0,0,0,.12); }
.cf-c img { width: 2.6rem !important; height: 2.6rem !important; max-width: none !important; object-fit: contain; display: block; }
.cf-c i { display: block; width: 2.2rem; height: 3px; border-radius: 2px; }
.cf-c i.a { background: #dc2626; }
.cf-c i.b { background: #111827; }
.st-key-cmp_skripts { position: absolute !important; width: 0; height: 0; overflow: hidden; margin: 0 !important; padding: 0 !important; }
@media (max-width: 640px) { .cf-c { padding: 4px 6px; } .cf-c img { width: 2.1rem !important; height: 2.1rem !important; } .cf-c i { width: 1.8rem; } }
/* (GP. N) atsevišķā rindā zem nosaukuma; logo ir saite uz komandas lapu */
.cmp-gp { font-size: .82rem; font-weight: 700; line-height: 1.2; margin-top: -.25rem; }
.cmp-logo-a { display: block; line-height: 0; border-radius: 50%; transition: transform .15s ease; }
.cmp-logo-a:hover { transform: scale(1.05); }
/* taimeris kopš iepriekšējās spēles (back-to-back): lēni un minimāli pulsē */
.cel-taim { margin-top: .45rem; font-size: .78rem; font-weight: 600; color: #b91c1c; }          /* tāda pati krāsa kā "Kritiski" */
.cel-pared { margin-top: .45rem; font-size: .78rem; font-weight: 700; color: #b91c1c; }
.cel-taim .tk { display: inline-block; font-variant-numeric: tabular-nums; font-size: .95rem; margin-left: .2rem; }
/* rezultātu kartīte: sākuma laiks un vieta zem iznākuma pogas */
.mc-info { text-align: center; font-size: .82rem; opacity: .75; margin: .15rem 0 .1rem; }
/* komandas lapa: galvenie rādītāji, forma, informācija, aizvadītās spēles */
.kpi-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: .7rem; margin: .4rem 0 .8rem; align-items: start; }
.kpi, .kn { border: 1px solid rgba(128,128,128,.22); border-radius: 14px; padding: .75rem .9rem; background: rgba(255,255,255,.6); }
.kpi-l { font-size: .72rem; font-weight: 700; letter-spacing: .06em; text-transform: uppercase; opacity: .6; }
.kpi-v { font-size: 1.65rem; font-weight: 800; line-height: 1.2; margin-top: .15rem; font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif; }
.kpi-s { font-size: .8rem; opacity: .72; }
.kpi-r { display: inline-block; margin-top: .35rem; font-size: .72rem; font-weight: 700; padding: .1rem .45rem; border-radius: .35rem; background: rgba(128,128,128,.12); }
.kpi-r.ok { background: rgba(22,163,74,.14); color: #15803d; }
.kpi-r.slikti { background: rgba(220,38,38,.12); color: #b91c1c; }
.kpi-row { display: grid; grid-template-columns: 1fr 1fr; gap: .7rem; }
.fm { display: flex; gap: .35rem; margin-top: .45rem; flex-wrap: wrap; }
.fm-b { display: inline-flex; flex-direction: column; align-items: center; min-width: 2.6rem; padding: .25rem .4rem; border-radius: .5rem; font-weight: 800;
  font-size: .85rem; text-decoration: none !important; line-height: 1.15; }
.kn-r { display: flex; align-items: center; gap: .6rem; margin-top: .4rem; }
.kn-r img { width: 2.4rem; height: 2.4rem; object-fit: contain; }
.ki { border: 1px solid rgba(128,128,128,.22); border-radius: 14px; background: rgba(255,255,255,.6); padding: .3rem .9rem; max-width: 640px; }
.ki-r { display: flex; justify-content: space-between; gap: 1rem; padding: .5rem 0; border-bottom: 1px solid rgba(128,128,128,.15); font-size: .92rem; }
.ki-r:last-child { border-bottom: 0; }
.ki-r span { opacity: .65; }
.ks { max-width: 760px; }
.ks-r { display: flex; align-items: center; gap: .7rem; padding: .5rem 0; border-bottom: 1px solid rgba(128,128,128,.18); font-size: .92rem; }
.ks-d { min-width: 3.4rem; font-size: .82rem; opacity: .7; line-height: 1.15; }
.ks-o { flex: 1; min-width: 0; display: inline-flex; align-items: center; gap: .35rem; font-weight: 600; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.ks-o img { width: 1.6rem; height: 1.6rem; object-fit: contain; flex: none; }
.ks-v { display: inline-block; width: 1.5rem; text-align: center; flex: none; opacity: .8; }
.ks-s { font-weight: 800; color: inherit !important; text-decoration: underline; text-underline-offset: 3px; white-space: nowrap; min-width: 4.4rem; text-align: right; }
.ks-m { font-size: .78rem; opacity: .6; white-space: nowrap; min-width: 5.6rem; text-align: right; }
.ks-c { font-size: .78rem; opacity: .6; margin: .5rem 0 .2rem; }
@media (max-width: 640px) {
  .kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .5rem; }
  .kpi, .kn { padding: .6rem .7rem; }
  .kpi-v { font-size: 1.35rem; }
  .kpi-row { grid-template-columns: 1fr; }
  .ks-r { gap: .45rem; font-size: .82rem; }
  .ks-m { display: none; }
}
/* datums ar laiku: datorā 02.10(05:00), telefonā laiks centrēts zem datuma */
.dt { display: inline-flex; align-items: baseline; white-space: nowrap; }
@media (max-width: 640px) { .dt { flex-direction: column; align-items: center; line-height: 1.1; } .dt-t { font-size: .9em; } }
/* U / Z / ZPL paskaidrojumi */
.l5u, .fm-b { position: relative; cursor: help; }
@media (hover: hover) {
  .l5u[data-tip]:hover::after, .fm-b[data-tip]:hover::after, .kn-r a.kn-a[data-tip]:hover::after {
    content: attr(data-tip); position: absolute; left: 50%; bottom: calc(100% + 6px); transform: translateX(-50%); padding: .25rem .6rem;
    border-radius: .45rem; background: #262730; color: #fff; font-size: .74rem; font-weight: 600; white-space: nowrap; z-index: 30;
    box-shadow: 0 4px 12px rgba(0,0,0,.25); pointer-events: none; text-transform: none; letter-spacing: 0; }
}
.l5u:focus::after { content: attr(data-tip); position: absolute; left: 50%; bottom: calc(100% + 6px); transform: translateX(-50%); padding: .25rem .6rem;
  border-radius: .45rem; background: #262730; color: #fff; font-size: .72rem; font-weight: 600; white-space: nowrap; z-index: 30; }
.kn-a { color: inherit !important; text-decoration: none; }
.kn-r a.kn-a { position: relative; line-height: 0; }
.kn-r b a.kn-a { text-decoration: underline; text-underline-offset: 3px; line-height: inherit; }
.ks-o.kn-a { text-decoration: none; }
.ks-o.kn-a:hover { text-decoration: underline; }
.tb a.tb-logo-a { display: inline-block; line-height: 0; border-radius: 50%; transition: transform .15s ease; }
.tb a.tb-logo-a:hover { transform: scale(1.12); }
/* komandas līderi: spēlētāja foto kartītes augšējā labajā stūrī (datorā lielāks) */
.kpi.ld-k { position: relative; }
.ld-top { position: relative; min-height: 5.9rem; padding-right: 6.2rem; }           /* vieta foto: nākamās rindas sākas zem tā */
.ld-foto { position: absolute; top: 0; right: 0; width: 5.6rem; height: 5.6rem; border-radius: 50%; background-color: #e8eef6;
  background-size: 150% auto; background-position: 50% 12%; background-repeat: no-repeat; box-shadow: 0 2px 8px rgba(0,0,0,.12); }
@media (max-width: 640px) {
  .ld-top { min-height: 0; padding-right: 0; }
  .ld-foto { width: 2.5rem; height: 2.5rem; top: -.1rem; right: -.1rem; }
  .ld-top .kpi-l { padding-right: 2.6rem; }
}
/* komandas līderi */
.ld-foto.ld-logo { display: flex; align-items: center; justify-content: center; background-image: none; background-color: #ffffff; }
.ld-logo-img { width: 72%; height: 72%; object-fit: contain; }
.ld-h { font-weight: 800; font-size: 1.05rem; margin: 1rem 0 .4rem; }
.ld-x { margin-top: .35rem; }
.ld-x summary { list-style: none; cursor: pointer; font-size: .76rem; font-weight: 700; color: #1d4ed8; padding-top: .3rem; user-select: none; }
.ld-x summary::-webkit-details-marker { display: none; }
.ld-x .ld-z { display: none; }
.ld-x[open] .ld-a { display: none; }
.ld-x[open] .ld-z { display: inline; }
.ld-v { font-weight: 700; font-size: .9rem; margin-top: .1rem; }
.ld-v span { font-weight: 400; opacity: .6; font-size: .78rem; }
.ld-c { display: flex; justify-content: space-between; gap: .5rem; font-size: .8rem; opacity: .75; margin-top: .3rem; padding-top: .3rem;
  border-top: 1px solid rgba(128,128,128,.15); }
.ld-c span { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
/* forma kā bumbiņas */
.fb { display: inline-flex; gap: 5px; align-items: center; }
.fb i { position: relative; display: inline-block; width: 14px; height: 14px; border-radius: 50%; cursor: help; outline: none;
  box-shadow: inset 0 0 0 1px rgba(0,0,0,.10); }
/* Flashscore formas krāsas: uzvara #00a83f, zaudējums #dc0000, papildlaiks/metieni #f3a000 (30 % oranžs, 70 % iznākuma krāsa) */
.fb i.u { background: #00a83f; }
.fb i.z { background: #dc0000; }
.fb i.uo { background: linear-gradient(90deg, #f3a000 0 30%, #00a83f 30% 100%); }
.fb i.zo { background: linear-gradient(90deg, #f3a000 0 30%, #dc0000 30% 100%); }
.fb i:hover::after, .fb i:focus::after { content: attr(data-tip); position: absolute; right: 50%; bottom: calc(100% + 7px); transform: translateX(50%);
  padding: .3rem .6rem; border-radius: .45rem; background: #262730; color: #fff; font-size: .75rem; font-weight: 600; font-style: normal;
  white-space: nowrap; z-index: 40; box-shadow: 0 4px 12px rgba(0,0,0,.25); pointer-events: none; }
.fb i:last-child:hover::after, .fb i:last-child:focus::after { right: 0; transform: none; }
/* aizvadīto spēļu rezultāts un zīme fiksētās kolonnās; nākamo spēļu vieta */
.ks-z { width: 2.9rem; display: inline-flex; justify-content: center; flex: none; }
.ks-vieta { font-size: .8rem; opacity: .65; text-align: right; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 45%; }
/* padziļinātā statistika: tēmu kartītes */
.dz-leg { font-size: .8rem; opacity: .75; margin: .4rem 0 .6rem; }
.dz-g { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .8rem; }
.dz-k { border: 1px solid rgba(128,128,128,.22); border-radius: 14px; background: rgba(255,255,255,.6); padding: .6rem .9rem .4rem; }
.dz-h { font-weight: 800; font-size: .82rem; letter-spacing: .06em; text-transform: uppercase; opacity: .7; margin-bottom: .3rem; }
.dz-r { display: grid; grid-template-columns: minmax(0, 1fr) 4.2rem 5.6rem 3rem; align-items: center; gap: .4rem; padding: .38rem 0;
  border-top: 1px solid rgba(128,128,128,.13); font-size: .9rem; }
.dz-l { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.dz-v { text-align: right; font-size: 1rem; }
.dz-a { text-align: right; font-size: .78rem; opacity: .6; }
.dz-p { text-align: right; }
.dz-p .kpi-r { margin-top: 0; }
@media (max-width: 900px) { .dz-g { grid-template-columns: 1fr; } }
@media (max-width: 640px) {
  .dz-r { grid-template-columns: minmax(0, 1fr) 3.4rem 4.4rem 2.4rem; font-size: .82rem; gap: .3rem; }
  .ks-s { min-width: 3.6rem; }
  .ks-z { width: 2.4rem; }
  .ks-r { flex-wrap: wrap; row-gap: .1rem; }
  .ks-vieta { flex-basis: 100%; max-width: none; text-align: left; padding-left: 4.1rem; font-size: .74rem; }
}
/* rezultātu kvadrāti (W / L) visur vienādi: krāsas kā formas bumbiņām; OT/SO = kreisie 30 % oranži */
.l5u.rw, .l5u.rwo, .l5u.rl, .l5u.rlo, .fm-b.rw, .fm-b.rwo, .fm-b.rl, .fm-b.rlo {
  display: inline-flex; align-items: center; justify-content: center; width: 1.6rem; height: 1.6rem; min-width: 1.6rem; padding: 0 !important;
  border-radius: .3rem; color: #ffffff !important; font-weight: 800; font-size: .8rem; line-height: 1; text-decoration: none !important;
  text-shadow: 0 1px 1px rgba(0,0,0,.25); box-shadow: inset 0 0 0 1px rgba(0,0,0,.08); }
.l5u.rw, .fm-b.rw { background: #00a83f; }
.l5u.rl, .fm-b.rl { background: #dc0000; }
.l5u.rwo, .fm-b.rwo { background: linear-gradient(90deg, #f3a000 0 30%, #00a83f 30% 100%); }
.l5u.rlo, .fm-b.rlo { background: linear-gradient(90deg, #f3a000 0 30%, #dc0000 30% 100%); }
/* topu vērtības ar paskaidrojumu (uzvedot / pieskaroties) */
.ld-tip { position: relative; cursor: help; text-decoration: underline dotted rgba(128,128,128,.7); text-underline-offset: 3px; outline: none; }
.ld-tip:hover::after, .ld-tip:focus::after { content: attr(data-tip); position: absolute; right: 0; bottom: calc(100% + 6px); padding: .28rem .6rem;
  border-radius: .45rem; background: #262730; color: #fff; font-size: .74rem; font-weight: 600; white-space: nowrap; z-index: 40;
  box-shadow: 0 4px 12px rgba(0,0,0,.25); pointer-events: none; }
/* logo kājenē */
.st-key-kaj_logo { display: flex !important; justify-content: center; align-items: center; margin-top: 3.2rem; margin-bottom: -1.7rem; }   /* kopējā atstarpe no teksta līdz versijai saglabāta, logo tuvāk versijai */
.st-key-kaj_logo [data-testid="stMarkdownContainer"] { text-align: center; margin-bottom: 0 !important; }
.st-key-kaj_logo [data-testid="stIconMaterial"], .st-key-kaj_logo span[translate="no"] { font-size: 2.8rem !important; opacity: .55; line-height: 1; }
/* interesanti fakti: comeback saraksts */
.fk-liga { font-size: .85rem; opacity: .8; margin: .2rem 0 .5rem; }
.fk-izl { color: #b45309; background: rgba(245,158,11,.14); }
.fk-izc { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .6rem; }
.fk-iz { display: flex; gap: .6rem; align-items: center; border: 1px solid rgba(128,128,128,.22); border-left: 4px solid #00a83f; border-radius: 12px;
  padding: .55rem .8rem; background: rgba(255,255,255,.6); font-size: .86rem; }
.fk-iz.zem { border-left-color: #dc0000; }
.fk-iz img { width: 2rem; height: 2rem; object-fit: contain; flex: none; }
.fk-iz span { display: block; opacity: .8; }
@media (max-width: 640px) { .fk-izc { grid-template-columns: 1fr; } }
.fk-r { display: flex; align-items: center; gap: .7rem; padding: .5rem 0; border-bottom: 1px solid rgba(128,128,128,.18); font-size: .92rem; max-width: 760px; }
.fk-r .ks-o img { width: 1.6rem; height: 1.6rem; object-fit: contain; }
.fk-def { min-width: 2.6rem; text-align: center; font-weight: 800; color: #b91c1c; background: rgba(220,38,38,.10); border-radius: .35rem; padding: .1rem .35rem; cursor: help; }
@media (max-width: 640px) { .fk-r { gap: .4rem; font-size: .8rem; } }
.fm-dir { display: flex; justify-content: space-between; max-width: calc(5 * 1.6rem + 4 * .35rem); font-size: .68rem; opacity: .6; margin-top: .3rem; }
/* fakti: sausās sērijas */
.fk-foto { position: static !important; width: 1.9rem; height: 1.9rem; border-radius: 50%; flex: none; background-color: #e8eef6;
  background-size: 150% auto; background-position: 50% 12%; background-repeat: no-repeat; }
.fk-pie { font-size: .78rem; opacity: .7; white-space: nowrap; }
.fk-ser { min-width: 5.4rem; text-align: center; font-weight: 800; border-radius: .35rem; padding: .12rem .4rem; background: rgba(128,128,128,.14); }
.fk-ser.akt { background: rgba(0,168,63,.14); color: #15803d; }
@media (max-width: 640px) { .fk-pie { display: none; } .fk-ser { min-width: 4.4rem; } }
/* savstarpējās spēles (H2H) salīdzinājumā */
.st-key-pgr_h2hv, .st-key-pgr_h2hsez { justify-content: center; margin: -.1rem 0 .4rem; }
.h2h-sez { font-size: .76rem; font-weight: 800; letter-spacing: .05em; opacity: .6; margin: .7rem 0 .1rem; padding-bottom: .2rem;
  border-bottom: 1px solid rgba(128,128,128,.25); }
.h2h-nak { font-size: .85rem; opacity: .8; }
.st-key-sl_per button:disabled { opacity: .45; cursor: not-allowed; }
.h2h-nav { text-align: center; font-size: .8rem; opacity: .65; margin: -.2rem 0 .4rem; }
.h2h-sum { text-align: center; margin: .2rem auto .9rem; max-width: 760px; }
.h2h-ser { font-size: .95rem; }
.h2h-piez { font-size: .76rem; opacity: .65; margin-top: .25rem; }
.h2h-l { margin-top: 1.2rem; }
.h2h-l .ks { max-width: none; }
.h2h-k img { width: 1.5rem; height: 1.5rem; object-fit: contain; }
/* regulārā sezona / play-off */
.st-key-pgr_sez_dala { justify-content: center; margin: -.4rem 0 .6rem; }
.sez-piez { text-align: center; font-size: .78rem; opacity: .65; margin: -.4rem 0 .5rem; }
/* prognožu kartītes */
.pk { border: 1px solid rgba(128,128,128,.22); border-radius: 14px; background: rgba(255,255,255,.6); padding: .8rem 1rem; margin: 0 0 .9rem; }
.pk-g { display: flex; justify-content: space-between; align-items: center; gap: .6rem; flex-wrap: wrap; }
.pk-kom { display: flex; align-items: center; gap: .4rem; font-size: .98rem; }
.pk-kom img { width: 1.7rem; height: 1.7rem; object-fit: contain; }
.pk-at { opacity: .6; margin: 0 .2rem; }
.pk-laiks { font-size: .82rem; opacity: .85; }
.pk-s { display: grid; grid-template-columns: 1.5fr 1fr 1fr 1fr; gap: .6rem .9rem; margin-top: .7rem; }
.pk-s > div { display: flex; flex-direction: column; gap: .2rem; }
.pk-l { font-size: .7rem; font-weight: 700; letter-spacing: .05em; text-transform: uppercase; opacity: .6; }
.pk-v { display: flex; gap: .3rem .8rem; flex-wrap: wrap; align-items: flex-end; font-size: .95rem; }
.pk-x { display: inline-flex; flex-direction: column; white-space: nowrap; line-height: 1.15; }
.pk-x b { font-size: 1.05rem; }
.pk-u { font-size: .68rem; opacity: .6; font-weight: 700; }
.pk-k { font-size: .74rem; opacity: .6; }
.pk-t .pk-x { flex-direction: row; gap: .3rem; align-items: baseline; }
.pk-t .pk-x b { font-size: .86rem; }
.pk-f { font-size: .78rem; opacity: .8; margin-top: .55rem; }
.pk-d { margin-top: .5rem; }
.pk-d summary { list-style: none; cursor: pointer; font-size: .8rem; font-weight: 700; color: #1d4ed8; }
.pk-d summary::-webkit-details-marker { display: none; }
.pk-d .ld-z { display: none; }
.pk-d[open] .ld-a { display: none; }
.pk-d[open] .ld-z { display: inline; }
.pk-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: .9rem; margin-top: .5rem; }
.pk-h { font-size: .72rem; font-weight: 800; letter-spacing: .05em; text-transform: uppercase; opacity: .65; margin-bottom: .3rem; }
.pk-t { width: 100%; border-collapse: collapse; font-size: .84rem; margin-bottom: .4rem; }
.pk-t th { text-align: left; font-size: .72rem; opacity: .6; font-weight: 700; padding: .15rem .3rem; }
.pk-t td { padding: .22rem .3rem; border-top: 1px solid rgba(128,128,128,.15); white-space: nowrap; }
.pk-piez { font-size: .8rem; opacity: .85; margin: .2rem 0 .4rem; }
.pk-top { display: inline-flex; gap: .25rem; align-items: baseline; padding: .1rem .45rem; border-radius: .4rem; background: rgba(128,128,128,.12); font-weight: 700; margin-right: .25rem; }
.pk-top small { font-weight: 500; opacity: .7; }
@media (max-width: 900px) { .pk-s { grid-template-columns: repeat(2, minmax(0, 1fr)); } .pk-1x2 { grid-column: 1 / -1; } .pk-grid { grid-template-columns: 1fr; } }
html:not(.gaiss) .pk { background: var(--t-karte); border-color: var(--t-mala); }
html:not(.gaiss) .pk-d summary { color: var(--t-zils); }
/* koeficienti */
.kf { max-width: 760px; margin: .2rem auto .8rem; text-align: center; }
.kf-g { font-size: .72rem; font-weight: 700; letter-spacing: .04em; text-transform: uppercase; opacity: .6; margin-bottom: .3rem; }
.kf-r { display: flex; justify-content: center; gap: .6rem; flex-wrap: wrap; }
.kf-s { display: inline-flex; align-items: baseline; gap: .35rem; padding: .35rem .8rem; border-radius: 999px;
  border: 1px solid rgba(128,128,128,.25); background: rgba(255,255,255,.55); }
.kf-n { font-size: .78rem; font-weight: 700; opacity: .7; }
.kf-s b { font-size: 1.05rem; }
.kf-p { font-size: .74rem; opacity: .6; }
.kf-b { font-size: .7rem; } .kf-b.aug { color: #16a34a; } .kf-b.kr { color: #dc2626; }
.kf-nav { font-size: .8rem; opacity: .6; }
.kf-d { margin-top: .4rem; text-align: left; }
.kf-d summary { list-style: none; cursor: pointer; font-size: .8rem; font-weight: 700; color: #1d4ed8; text-align: center; }
.kf-d summary::-webkit-details-marker { display: none; }
.kf-d .ld-z { display: none; } .kf-d[open] .ld-a { display: none; } .kf-d[open] .ld-z { display: inline; }
.pk-m { font-size: .8rem; margin-top: .55rem; padding: .35rem .6rem; border-radius: .5rem; background: rgba(128,128,128,.08); }
.pk-pl { color: #15803d; font-weight: 700; } .pk-mn { color: #b91c1c; font-weight: 700; }
/* Picks */
.pc-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(290px, 1fr)); gap: .7rem; margin: .4rem 0 .9rem; }
.pc { position: relative; }
.pc-h { display: flex; align-items: flex-start; gap: .5rem; }
.pc-t { display: flex; flex-wrap: wrap; align-items: center; gap: .45rem; font-size: .8rem; opacity: .75; flex: 1 1 auto; min-width: 0; }
.pc-t img { width: 1.55rem; height: 1.55rem; object-fit: contain; }
.pc-d { white-space: nowrap; }
.pc-iz { font-size: 1.15rem; font-weight: 800; margin-top: .35rem; font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif; }
.pc-k { font-size: .82rem; opacity: .75; }
.pc-r { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: .3rem; margin-top: .55rem; text-align: center; }
.pc-r div { background: rgba(128,128,128,.09); border-radius: .5rem; padding: .3rem .2rem; }
.pc-r small { display: block; font-size: .64rem; font-weight: 700; letter-spacing: .04em; text-transform: uppercase; opacity: .6; }
.pc-r b { font-size: .95rem; }
.pc-ev { flex: none; margin-left: auto; white-space: nowrap; font-weight: 800; font-size: .85rem; color: #15803d; background: rgba(22,163,74,.12);
  padding: .12rem .5rem; border-radius: .4rem; }
.pc-s { margin-top: .45rem; font-size: .74rem; opacity: .65; }
.pr-w { color: #15803d; font-weight: 800; } .pr-l { color: #b91c1c; font-weight: 800; } .pr-p { opacity: .7; font-weight: 700; }
.pc-spark { width: 100%; height: 70px; display: block; margin: .2rem 0 .6rem; }
/* bankrola līkne: uzejot ar peli (vai pieskaroties) – informācija par konkrēto likmi */
.bk { position: relative; height: 130px; margin: .4rem 0 .8rem; padding-left: 2.6rem; }
.bk-g { position: relative; height: 100%; }
.bk-g svg { position: absolute; inset: 0; width: 100%; height: 100%; display: block; overflow: visible; }
.bk-y { position: absolute; left: 0; font-size: .68rem; opacity: .55; transform: translateY(-50%); font-variant-numeric: tabular-nums; }
.bk-s { position: absolute; top: 0; bottom: 0; cursor: crosshair; outline: none; z-index: 2; }
.bk-s > i { position: absolute; top: 0; bottom: 0; left: 50%; border-left: 1px dashed rgba(128,128,128,.6); display: none; }
.bk-s > b { position: absolute; left: 50%; width: 10px; height: 10px; margin: -5px 0 0 -5px; border-radius: 50%; background: var(--bk-k);
  border: 2px solid #fff; box-shadow: 0 0 0 1px rgba(0,0,0,.25); display: none; }
.bk-t { display: none; position: absolute; bottom: calc(100% + 8px); left: 50%; transform: translateX(-50%); z-index: 40; width: max-content; max-width: 17rem;
  padding: .45rem .7rem; background: #ffffff; color: #31333f; border: 1px solid rgba(49,51,63,.12); border-radius: .5rem;
  box-shadow: 0 .25rem 1rem rgba(0,0,0,.18); font-size: .78rem; line-height: 1.45; text-align: left; white-space: nowrap; pointer-events: none; }
.bk-t.pa-k { left: 0; transform: none; } .bk-t.pa-l { left: auto; right: 0; transform: none; }
.bk-t .bk-h { font-weight: 700; opacity: .65; font-size: .7rem; letter-spacing: .03em; }
.bk-t .bk-b { font-weight: 800; font-size: .95rem; }
.bk-s:hover > i, .bk-s:hover > b, .bk-s:hover > .bk-t, .bk-s:focus > i, .bk-s:focus > b, .bk-s:focus > .bk-t { display: block; }
html:not(.gaiss) .bk-t { background: #05093a; color: var(--t-teksts); border-color: rgba(255,255,255,.14); }
html:not(.gaiss) .bk-s > b { border-color: #1a2433; }
html:not(.gaiss) .pc-ev, html:not(.gaiss) .pr-w { color: #4ade80; } html:not(.gaiss) .pr-l { color: #f87171; }
html:not(.gaiss) .pc-r div { background: rgba(255,255,255,.06); }
@media (max-width: 640px) { .kf-r { gap: .35rem; flex-wrap: nowrap; } .kf-s { padding: .3rem .5rem; gap: .25rem; } .kf-s b { font-size: .95rem; } .kf-p { display: none; } }
html:not(.gaiss) .kf-s { background: var(--t-karte); border-color: var(--t-mala); }
html:not(.gaiss) .kf-d summary { color: var(--t-zils); }
html:not(.gaiss) .kf-b.aug, html:not(.gaiss) .pk-pl { color: #4ade80; } html:not(.gaiss) .kf-b.kr, html:not(.gaiss) .pk-mn { color: #f87171; }
/* kājene: paskaidrojums par lapu */
.kaj { max-width: 900px; margin: 3rem auto 0; padding-top: 1rem; border-top: 1px solid rgba(128,128,128,.25); font-size: .8rem; line-height: 1.55; opacity: .75; }
.kaj p { margin: 0 0 .7rem; }
.kaj-pied { font-style: italic; opacity: .85; }
/* ceļojuma faktors salīdzinājumā */
.cel { margin: 1.7rem 0 .2rem; }
.cel-h { text-align: center; font-weight: 800; font-size: .88rem; letter-spacing: .07em; opacity: .9; margin-bottom: .2rem; }
.cel-sub { text-align: center; font-size: .82rem; opacity: .65; margin-bottom: .6rem; }
.cel-row { display: flex; gap: .8rem; }
.cel-c, .cel-one { flex: 1 1 0; min-width: 0; border: 1px solid rgba(128,128,128,.25); border-radius: 12px; padding: .6rem .85rem; background: rgba(255,255,255,.5); }
.cel-c.l { border-top: 3px solid #dc2626; }
.cel-c.r { border-top: 3px solid #111827; text-align: right; }
.cel-one { text-align: center; }
.cel-k { font-size: .72rem; font-weight: 700; letter-spacing: .06em; text-transform: uppercase; opacity: .6; }
.cel-km { font-size: 1.35rem; font-weight: 800; line-height: 1.25; }
.cel-t { font-size: .85rem; opacity: .8; }
.cel-piez { font-size: .75rem; opacity: .55; margin-top: .25rem; }
.cel-b { display: inline-block; margin-top: .45rem; font-size: .75rem; font-weight: 700; padding: .15rem .5rem; border-radius: .4rem; }
.cel-c.krit { border-color: rgba(220,38,38,.6); box-shadow: inset 0 0 0 1px rgba(220,38,38,.25); background: rgba(254,226,226,.45); }
.cel-b.krit { background: rgba(220,38,38,.12); color: #b91c1c; }
.cel-b.brid { background: rgba(245,158,11,.16); color: #b45309; }
@media (max-width: 640px) { .cel-row { gap: .45rem; } .cel-c { padding: .5rem .55rem; } .cel-km { font-size: 1.1rem; } .cel-t { font-size: .76rem; } .cel-b { font-size: .68rem; } }
/* pēdējās 5 spēles abām komandām */
.cmp-l5 { display: flex; justify-content: space-between; gap: 1.2rem; margin: 1.8rem 0 .5rem; }
.l5c { flex: 1 1 0; min-width: 0; max-width: 26rem; }
.l5h { font-weight: 800; font-size: .9rem; margin-bottom: .35rem; }
.l5c.r .l5h { text-align: right; }
.l5r { display: grid; grid-template-columns: 5.4rem 1.5rem 1.8rem 4rem 2.8rem; align-items: center; justify-items: center; column-gap: .4rem;
  padding: .38rem 0; border-bottom: 1px solid rgba(128,128,128,.2); font-size: .9rem; justify-content: start; }
.l5c.r .l5r { direction: rtl; justify-content: start; }
.l5c.r .l5r > * { direction: ltr; }
.l5r .l5d { justify-self: start; }
.l5c.r .l5r .l5d { justify-self: end; }
.l5v { font-weight: 600; opacity: .75; }
.l5d { opacity: .65; font-size: .8rem; white-space: nowrap; }
.l5lg { width: 1.7rem !important; height: 1.7rem !important; max-width: none !important; object-fit: contain; }
.l5s { font-weight: 800; color: inherit !important; text-decoration: underline; text-underline-offset: 3px; }
.l5u { font-size: .68rem; font-weight: 800; padding: .08rem .38rem; border-radius: .3rem; }
@media (max-width: 640px) {
  .st-key-cmp_head { gap: .3rem !important; }
  .st-key-cmp_ch, .st-key-cmp_ca { width: 9.3rem !important; }
  .st-key-cmp_cm { width: 2.8rem !important; }
  .st-key-cmp_vh, .st-key-cmp_va { gap: .25rem !important; flex-wrap: nowrap; }
  .st-key-cmp_vh button, .st-key-cmp_va button { padding: .1rem .45rem !important; min-height: 1.8rem; }
  .st-key-cmp_vh button p, .st-key-cmp_va button p { font-size: .7rem; }
  .cmp-l5 { gap: .6rem; }
  .l5r { font-size: .76rem; grid-template-columns: 2.4rem 1rem 1.4rem 2.7rem 2.3rem; column-gap: .22rem; }
  .l5d { font-size: .68rem; }
}

/* ===== Mobilā versija ===== */
@media (max-width: 768px) {
  .stApp .stMainBlockContainer, .stApp [data-testid="stMainBlockContainer"] { padding: .6rem .8rem 3rem .8rem; }
  .stApp h1 { font-size: 1.55rem; margin-bottom: .5rem; }
  .mc { gap: .4rem; }
  .mc-team { flex-direction: column; gap: .3rem; justify-content: center; text-align: center !important; }
  .mc-away { flex-direction: column-reverse; }
  .mc-logo { width: 3.4rem; height: 3.4rem; }
  .mc-name { font-size: .8rem; }
  .mc-score { font-size: 2.6rem; gap: .35rem; }
  .mc-lines { font-size: .78rem; }
}

/* ===== Komandu salīdzināšana: virsraksts (logo VS logo vienā rindā), krāsas sarkana/melna pie logo, rādītāju rindas ===== */
.cmp-wrap { width: 100%; max-width: 900px; margin: 0 auto; }
.cmp-head { display: flex; align-items: flex-start; justify-content: center; gap: 1.4rem; margin: .4rem 0 1rem; }
.cmp-col { width: 10.5rem; display: flex; flex-direction: column; align-items: center; text-align: center; gap: .5rem; }
.cmp-logo { width: 7rem !important; height: 7rem !important; max-width: none !important; object-fit: contain; display: block; }
.cmp-krasa { width: 7rem; height: .4rem; border-radius: .25rem; }
.cmp-krasa.a, .cmp-bar i.a { background: #dc2626; }
.cmp-krasa.b, .cmp-bar i.b { background: #111827; }
.cmp-nos { font-weight: 700; font-size: 1rem; line-height: 1.2; }
.cmp-vs { height: 7rem; display: flex; align-items: center; font-weight: 800; font-size: 2rem; opacity: .55; font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif; }
.cmp-group { margin: 1.5rem 0 .2rem; font-weight: 800; font-size: .88rem; letter-spacing: .07em; opacity: .9; text-align: center; }
.cmp-row { margin: .8rem 0; }
.cmp-top { display: flex; align-items: baseline; justify-content: space-between; gap: .6rem; }
.cmp-v { font-weight: 600; font-size: 1.15rem; min-width: 3.2rem; opacity: .7; }
.cmp-v.r { text-align: right; }
.cmp-v.win { opacity: 1; font-weight: 800; }
.cmp-lab { flex: 1; text-align: center; font-size: .88rem; opacity: .85; }
.cmp-bar { display: flex; gap: .25rem; height: .5rem; margin-top: .35rem; }
.cmp-bar i { display: block; height: 100%; }
.cmp-bar i.a { border-radius: .3rem 0 0 .3rem; }
.cmp-bar i.b { border-radius: 0 .3rem .3rem 0; }
/* filtru pogas: augšējie (laika posms) un apakšējie (mājās / izbraukumā), centrēti */
.st-key-sl_per { display: flex !important; flex-direction: row !important; flex-wrap: wrap; justify-content: center; gap: .5rem !important; margin-bottom: .4rem; }
.st-key-sl_per > div { width: auto !important; flex: 0 0 auto; }
.st-key-sl_poga_josla { display: flex !important; flex-direction: row !important; justify-content: center; margin: .3rem 0 .8rem; }
.st-key-sl_poga_josla > div { width: auto !important; flex: 0 0 auto; }
.st-key-sl_poga_josla button { background: linear-gradient(135deg, #0b1466 0%, #000039 100%) !important; border: 1px solid rgba(255,255,255,.14) !important;
  border-radius: 999px !important; min-height: 3rem; padding: .55rem 2.6rem !important; box-shadow: 0 10px 24px rgba(0,0,57,.35);
  transition: transform .15s ease, box-shadow .15s ease, background .15s ease; }
.st-key-sl_poga_josla button p { color: #ffffff !important; font-weight: 700 !important; letter-spacing: .06em; font-size: 1rem;
  font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif !important; }
.st-key-sl_poga_josla button:hover:not(:disabled) { transform: translateY(-1px) scale(1.03); box-shadow: 0 14px 30px rgba(0,0,57,.45);
  background: linear-gradient(135deg, #121d80 0%, #00004a 100%) !important; }
.st-key-sl_poga_josla button:disabled { opacity: .45; box-shadow: none; }
.st-key-sl_citas { display: flex !important; flex-direction: row !important; justify-content: center; margin: .2rem 0 .6rem; }
.st-key-sl_citas > div { width: auto !important; flex: 0 0 auto; }
@media (max-width: 640px) {
  .cmp-head { gap: .5rem; }
  .cmp-col { width: 7.4rem; }
  .cmp-logo { width: 4.9rem !important; height: 4.9rem !important; }
  .cmp-krasa { width: 4.9rem; }
  .cmp-vs { height: 4.9rem; font-size: 1.5rem; }
  .cmp-nos { font-size: .85rem; }
  .cmp-v { font-size: 1.05rem; min-width: 2.6rem; }
  .cmp-lab { font-size: .8rem; }
}
</style>""", unsafe_allow_html=True)

# Lapas fons (kopš v1.1.57): ledus ar NHL logo abos motīvos (fons.py).
#   Tumšais: zīmola zilā krāsu pāreja; ledus attēls apgriezts (invert) un "screen" režīmā – skrāpējumi un logo vāji mirdz cauri.
#   Gaišais: oriģinālais ledus attēls. Virs tā – maiga vinjete un smalks režģis (.stApp::after).
#   Kopš v1.1.61 fons ir maigāks (lietotāja izvēle "A"): mazāka redzamība un viegla izpludināšana (blur 1.5px), lai teksts labi lasāms.
# Pielāgošana: FONA_REDZAMIBA_TUMSS / FONA_REDZAMIBA_GAISS (0 = nav redzams, 1 = pilna redzamība).
FONA_REDZAMIBA_TUMSS = 0.20
FONA_REDZAMIBA_GAISS = 0.22
_FONS_ATTELS = f'url("{FONS_DATA_URI}") center / cover no-repeat' if FONS_DATA_URI else "none"
st.markdown(f"""<style>
.stApp {{ isolation: isolate; background: linear-gradient(135deg, #000066 0%, #000039 52%, #000024 100%) !important; }}
html.gaiss .stApp {{ background: #eef3fa !important; }}
.stApp::before {{ content: ""; position: fixed; inset: 0; z-index: -1; pointer-events: none;
  background: {_FONS_ATTELS};
  filter: invert(1) hue-rotate(180deg) contrast(1.1) brightness(1) blur(1.5px); mix-blend-mode: screen; opacity: {FONA_REDZAMIBA_TUMSS}; }}
html.gaiss .stApp::before {{ filter: contrast(1) blur(1.5px); mix-blend-mode: normal; opacity: {FONA_REDZAMIBA_GAISS}; }}
.stApp::after {{ content: ""; position: fixed; inset: 0; z-index: -1; pointer-events: none;
  background: radial-gradient(ellipse 70% 60% at 50% 45%, transparent 40%, rgba(0,0,30,.40) 100%),
    linear-gradient(rgba(255,255,255,.022) 1px, transparent 1px) 0 0 / 44px 44px,
    linear-gradient(90deg, rgba(255,255,255,.022) 1px, transparent 1px) 0 0 / 44px 44px; }}
html.gaiss .stApp::after {{ background: radial-gradient(ellipse 70% 60% at 50% 45%, transparent 35%, rgba(238,243,250,.65) 100%),
    linear-gradient(rgba(11,31,74,.03) 1px, transparent 1px) 0 0 / 44px 44px,
    linear-gradient(90deg, rgba(11,31,74,.03) 1px, transparent 1px) 0 0 / 44px 44px; }}
.stApp [data-testid="stAppViewContainer"], .stApp [data-testid="stMain"], .stApp section.stMain, .stApp [data-testid="stBottomBlockContainer"] {{ background: transparent !important; }}
</style>""", unsafe_allow_html=True)

st.markdown(r"""<style>
/* ============================================================================
   TUMŠAIS MOTĪVS (kopš v1.1.57 – pēc noklusējuma): html:not(.gaiss). Gaišais – html.gaiss (poga saule/mēness joslā).
   Krāsas: zīmola zilais (#000066 → #000024) ar ledus fonu, gaišs teksts, kartītes – caurspīdīgi tumši zilas, akcents – ciāns.
   ============================================================================ */
html:not(.gaiss) { --t-fons: #00003d; --t-karte: rgba(9,14,66,.62); --t-karte2: #0d1456; --t-mala: rgba(255,255,255,.12);
  --t-teksts: #e8edf7; --t-blavs: #a9b3cf; --t-zils: #67e8f9; --t-zals: #4ade80; --t-sarkans: #f87171; --t-oranzs: #fbbf24; --t-viesi: #cbd5e1; }
html:not(.gaiss), html:not(.gaiss) body { background-color: var(--t-fons) !important; }
html:not(.gaiss), html:not(.gaiss) body, html:not(.gaiss) .stApp { color: var(--t-teksts); color-scheme: dark; }
html:not(.gaiss) .stApp :is(h1, h2, h3, h4, h5, h6, [data-testid="stMarkdownContainer"], [data-testid="stWidgetLabel"] p, [data-testid="stWidgetLabel"] label,
  [data-testid="stCaptionContainer"], [data-testid="stText"], [data-testid="stMetricLabel"], [data-testid="stMetricValue"], .stMarkdown) { color: var(--t-teksts); }
html:not(.gaiss) .stApp [data-testid="stCaptionContainer"], html:not(.gaiss) .stApp .kpi-s, html:not(.gaiss) .stApp .kpi-l { color: var(--t-blavs); }
html:not(.gaiss) .stApp a { color: var(--t-zils); }
/* kartītes un bloki */
html:not(.gaiss) :is(.kpi, .kn, .ki, .dz-k, .fk-iz, .cel-c, .cel-one, .cf-c) { background: var(--t-karte) !important; border-color: var(--t-mala) !important; }
html:not(.gaiss) :is(.ki-r, .ks-r, .fk-r, .l5r, .dz-r, .ld-c, .kaj) { border-color: rgba(255,255,255,.10) !important; }
html:not(.gaiss) .kpi-r { background: rgba(255,255,255,.10); color: var(--t-teksts); }
html:not(.gaiss) .kpi-r.ok { background: rgba(74,222,128,.16); color: var(--t-zals); }
html:not(.gaiss) .kpi-r.slikti { background: rgba(248,113,113,.16); color: var(--t-sarkans); }
html:not(.gaiss) :is(.cel-taim, .cel-pared, .fk-def, .cel-b.krit) { color: var(--t-sarkans) !important; }
html:not(.gaiss) .cel-b.krit, html:not(.gaiss) .fk-def { background: rgba(248,113,113,.14) !important; }
html:not(.gaiss) .cel-b.brid, html:not(.gaiss) .fk-izl { color: var(--t-oranzs) !important; background: rgba(251,191,36,.14) !important; }
html:not(.gaiss) .fk-ser.akt { color: var(--t-zals); background: rgba(74,222,128,.15); }
html:not(.gaiss) .ld-x summary { color: var(--t-zils); }
html:not(.gaiss) :is(.fm-b, .l5u) { box-shadow: inset 0 0 0 1px rgba(255,255,255,.12); }
/* viesu komandas krāsa (bija gandrīz melna) */
html:not(.gaiss) :is(.cf-c i.b, .cmp-krasa.b, .cmp-bar i.b) { background: var(--t-viesi) !important; }
html:not(.gaiss) .cel-c.r { border-top-color: var(--t-viesi) !important; }
/* tabulas */
html:not(.gaiss) .tb, html:not(.gaiss) .tb :is(th, td) { color: var(--t-teksts); border-color: rgba(255,255,255,.09) !important; }
html:not(.gaiss) .tb thead th, html:not(.gaiss) .tb :is(td.c0, th.c0, td.c1, th.c1) { background: #0a0f4c !important; }
html:not(.gaiss) .tb tbody tr:hover, html:not(.gaiss) .tb tbody tr:hover td { background: rgba(147,197,253,.08) !important; }
html:not(.gaiss) .tb .bubble a, html:not(.gaiss) .mc-det a { color: var(--t-zils) !important; }
/* paskaidrojumi */
html:not(.gaiss) :is(.ld-tip, .fb i, .l5u, .fm-b, .kn-r a.kn-a)[data-tip]:hover::after,
html:not(.gaiss) :is(.ld-tip, .fb i):focus::after { background: #05093a !important; border: 1px solid rgba(255,255,255,.14); }
html:not(.gaiss) :is(.tip .bubble, .tb .bubble) { background: #05093a !important; color: var(--t-teksts) !important; border-color: rgba(255,255,255,.14) !important; }
/* rezultātu kartītes */
html:not(.gaiss) .mc-btn { color: var(--t-zils); border-color: rgba(147,197,253,.45) !important; }
html:not(.gaiss) :is(.mc-lines, .mc-info, .mc-det) { color: var(--t-teksts); }
/* Streamlit logrīki */
html:not(.gaiss) [data-baseweb="select"] > div, html:not(.gaiss) [data-baseweb="input"], html:not(.gaiss) [data-baseweb="base-input"],
html:not(.gaiss) [data-baseweb="textarea"], html:not(.gaiss) .stDateInput [data-baseweb="input"] { background-color: var(--t-karte2) !important; border-color: var(--t-mala) !important; }
html:not(.gaiss) [data-baseweb="select"] *, html:not(.gaiss) [data-baseweb="input"] input, html:not(.gaiss) [data-baseweb="base-input"] input { color: var(--t-teksts) !important; }
html:not(.gaiss) [data-baseweb="popover"] :is(ul, [role="listbox"], [data-baseweb="menu"], [data-baseweb="calendar"]),
html:not(.gaiss) [data-testid="stPopoverBody"] { background-color: var(--t-karte2) !important; color: var(--t-teksts) !important; }
html:not(.gaiss) [data-baseweb="popover"] [role="option"] { color: var(--t-teksts) !important; }
html:not(.gaiss) [data-baseweb="popover"] [role="option"]:hover, html:not(.gaiss) [data-baseweb="popover"] [aria-selected="true"] { background-color: #1a2370 !important; }
html:not(.gaiss) [data-baseweb="calendar"] * { color: var(--t-teksts); }
html:not(.gaiss) [data-testid="stExpander"] details { background: rgba(9,14,66,.55); border-color: var(--t-mala) !important; }
html:not(.gaiss) [data-testid="stExpander"] summary, html:not(.gaiss) [data-testid="stExpander"] summary * { color: var(--t-teksts) !important; }
html:not(.gaiss) [data-baseweb="tab-list"] { border-color: rgba(255,255,255,.12) !important; }
html:not(.gaiss) [data-baseweb="tab"] p { color: var(--t-blavs) !important; }
html:not(.gaiss) [data-baseweb="tab"][aria-selected="true"] p { color: var(--t-zils) !important; }
html:not(.gaiss) [data-testid="stAlertContainer"] { background-color: rgba(147,197,253,.12) !important; color: var(--t-teksts) !important; }
html:not(.gaiss) [data-testid="stAlertContainer"] * { color: var(--t-teksts) !important; }
html:not(.gaiss) :is([data-testid="stVerticalBlockBorderWrapper"], [data-testid="stVerticalBlock"][style*="border"], [data-testid="stMetric"]) { border-color: var(--t-mala) !important; }
html:not(.gaiss) [data-testid="stMetric"] { background: rgba(9,14,66,.55); }
html:not(.gaiss) :is([data-testid="stTickBar"] *, [data-testid="stThumbValue"], [data-testid="stSliderTickBarMin"], [data-testid="stSliderTickBarMax"]) { color: var(--t-blavs) !important; }
html:not(.gaiss) :is(.stDownloadButton, .stButton) button:not([kind="primary"]) { background: #0d1456; color: var(--t-teksts); border-color: var(--t-mala); }
html:not(.gaiss) .kaj { color: var(--t-blavs); }
/* izvēlnes (selectbox): lauks, izvēlētā vērtība un nolaižamais saraksts tumšajā motīvā */
html:not(.gaiss) [data-baseweb="select"] > div { background-color: var(--t-karte2) !important; border-color: var(--t-mala) !important; }
html:not(.gaiss) [data-baseweb="select"] :is(div, span, input) { color: var(--t-teksts) !important; -webkit-text-fill-color: var(--t-teksts) !important; opacity: 1 !important; }
html:not(.gaiss) [data-baseweb="select"] svg { color: var(--t-zils) !important; }
html:not(.gaiss) [data-baseweb="popover"] > div, html:not(.gaiss) [data-baseweb="popover"] :is([data-baseweb="menu"], [role="listbox"], ul),
html:not(.gaiss) [data-testid="stSelectboxVirtualDropdown"] { background-color: var(--t-karte2) !important; }
html:not(.gaiss) [data-baseweb="popover"] :is(li, [role="option"]) { background-color: transparent !important; color: var(--t-teksts) !important; }
html:not(.gaiss) [data-baseweb="popover"] :is(li, [role="option"]) * { color: var(--t-teksts) !important; -webkit-text-fill-color: var(--t-teksts) !important; }
html:not(.gaiss) [data-baseweb="popover"] :is(li, [role="option"]):hover, html:not(.gaiss) [data-baseweb="popover"] :is(li, [role="option"])[aria-selected="true"] { background-color: #1a2370 !important; }
/* izvēršamie bloki (Comebacks, SHUTOUT): virsraksta josla tumša, teksts labi salasāms */
html:not(.gaiss) [data-testid="stExpander"] details > summary { background-color: rgba(10,16,76,.95) !important; }
html:not(.gaiss) [data-testid="stExpander"] details > summary:hover { background-color: #1a2370 !important; }
html:not(.gaiss) [data-testid="stExpander"] summary :is(p, span, div) { color: var(--t-teksts) !important; -webkit-text-fill-color: var(--t-teksts) !important; opacity: 1 !important; }
html:not(.gaiss) [data-testid="stExpander"] summary svg { color: var(--t-zils) !important; }
html:not(.gaiss) :is([class*="st-key-rmb_"], .st-key-rez_fokuss_kartite) { border: 1px solid rgba(255,255,255,.16) !important; }   /* rezultātu, kalendāra, prognožu rāmji */
html:not(.gaiss) .stTabs *:has(> [data-baseweb="tab-list"]) > :not([data-baseweb="tab-list"]) {     /* cilņu ritināšanas bultiņas: tumši zilas, nevis baltas */
  background: #0d1456 !important; background-image: none !important; color: var(--t-zils) !important; border-color: var(--t-mala) !important; }
html:not(.gaiss) .stTabs *:has(> [data-baseweb="tab-list"]) > :not([data-baseweb="tab-list"]) :is(button, span) { background: transparent !important; color: var(--t-zils) !important; }
html:not(.gaiss) .stTabs *:has(> [data-baseweb="tab-list"]) > :not([data-baseweb="tab-list"]) svg { color: var(--t-zils) !important; }
html:not(.gaiss) :is(.ld-foto, .fk-foto) { background-color: #141c66 !important; }   /* spēlētāju foto un komandu logo aplis tumšajā motīvā */
html:not(.gaiss) :is(.tb-logo, .ks-o img, .l5lg, .cmp-logo, .cf-c img, .kn-r img, .fk-iz img, .mc img, .ld-logo-img) { filter: drop-shadow(0 0 1px rgba(255,255,255,.55)) drop-shadow(0 0 3px rgba(255,255,255,.18)); }   /* tumšas krāsas logo (melni elementi) ir saskatāmi uz tumšā fona */
</style>""", unsafe_allow_html=True)

# ============================================================================
# DATI
# ============================================================================
VERSIJA = da.datu_versija()


@st.cache_data(show_spinner=False)
def ielasit_visu(versija):
    raw = da.ielasit_speles()
    return raw, da.sagatavot_vienoto_tabulu(raw), da.ielasit_kalendaru()


@st.cache_data(show_spinner=False)
def ielasit_koef(versija):
    return da.ielasit_koeficientus()


BUKMEIKERU_NOS = {"pinnacle": "Pinnacle", "betfair_ex_eu": "Betfair", "betsson": "Betsson", "nordicbet": "NordicBet", "unibet_eu": "Unibet",
                  "unibet_se": "Unibet", "unibet_nl": "Unibet", "unibet_fr": "Unibet", "williamhill": "William Hill", "sport888": "888sport",
                  "coolbet": "Coolbet", "onexbet": "1xBet", "matchbook": "Matchbook", "marathonbet": "Marathonbet", "leovegas_se": "LeoVegas",
                  "winamax_fr": "Winamax", "winamax_de": "Winamax", "tipico_de": "Tipico", "pmu_fr": "PMU", "everygame": "Everygame",
                  "gtbets": "GTbets", "betonlineag": "BetOnline", "betanysports": "BetAnything"}


def speles_koeficienti(a_kom, b_kom):
    """Tuvākās vēl nesāktās spēles koeficienti starp abām komandām (jebkurā mājas/viesu secībā): DataFrame vai None."""
    k, _ = ielasit_koef(VERSIJA)
    if k is None:
        return None
    x = k[(((k["majas"] == a_kom) & (k["viesi"] == b_kom)) | ((k["majas"] == b_kom) & (k["viesi"] == a_kom)))
          & (k["sakums_lv"] > pd.Timestamp.now(tz=da.LV_TZ))]
    if x.empty:
        return None
    gid = x.sort_values("sakums_lv")["game_id"].iloc[0]
    return x[x["game_id"] == gid]


def _pinnacle_vai_vid(x, tirgus, izn, linija=None):
    """Pinnacle koeficients (vai vidējais, ja Pinnacle nav) un iepriekšējā vērtība: (koef, iepr, avots)."""
    y = x[(x["tirgus"] == tirgus) & (x["iznakums"] == izn)]
    if linija is not None:
        y = y[(y["linija"] - linija).abs() < 1e-9]
    if y.empty:
        return None, None, None
    p = y[y["bukmeikers"] == "pinnacle"]
    if not p.empty:
        r = p.iloc[0]
        return float(r["koef"]), (float(r["koef_iepr"]) if pd.notna(r["koef_iepr"]) and str(r["koef_iepr"]) != "" else None), "Pinnacle"
    return float(y["koef"].mean()), None, f"vidējais ({y['bukmeikers'].nunique()})"


def _labakais(x, tirgus, izn, linija=None):
    y = x[(x["tirgus"] == tirgus) & (x["iznakums"] == izn)]
    if linija is not None:
        y = y[(y["linija"] - linija).abs() < 1e-9]
    if y.empty:
        return None, None
    r = y.loc[y["koef"].idxmax()]
    return float(r["koef"]), BUKMEIKERU_NOS.get(r["bukmeikers"], str(r["bukmeikers"]))


def _bulta(k, iepr):
    if iepr is None or k is None or abs(k - iepr) < 1e-9:
        return ""
    return (f'<span class="kf-b {"aug" if k > iepr else "kr"}" title="Iepriekšējā ielādē: {iepr:.2f}">{"▲" if k > iepr else "▼"}</span>')


def koef_bloks_html(x, meta):
    """Salīdzinājumā: 1 · X · 2 (pamatlaiks) ar izmaiņu bultiņām un varbūtībām; izvēršot – vairāk līniju un labākie koeficienti."""
    e = _html.escape
    h, v = x["majas"].iloc[0], x["viesi"].iloc[0]
    k1, i1, avots = _pinnacle_vai_vid(x, "1x2", "1")
    kx, ix, _ = _pinnacle_vai_vid(x, "1x2", "X")
    k2, i2, _ = _pinnacle_vai_vid(x, "1x2", "2")
    laiks = ""
    if meta and meta.get("ielade"):
        laiks = i18n.datums(pd.Timestamp(meta["ielade"]).tz_convert(da.LV_TZ), "%d.%m. %H:%M")
    av_ = T(avots) if avots else "–"                                   # kopš v1.1.65 tulko kodā – agrāk "atjaunoti" palika latviski
    galva_t = (T("Koeficienti · {} · pamatlaiks · atjaunoti {}", av_, laiks) if laiks else T("Koeficienti · {} · pamatlaiks{}", av_, ""))
    galva = f'<div class="kf-g">{e(galva_t)}</div>'
    if k1 and kx and k2:
        tv = modelis.tirgus_varbutibas({"1": k1, "X": kx, "2": k2}) or {}
        sk = lambda nos, k, i, izn: (f'<div class="kf-s"><span class="kf-n">{e(nos)}</span><b>{k:.2f}</b>{_bulta(k, i)}'   # noqa: E731
                                     f'<span class="kf-p">{tv.get(izn, 0) * 100:.0f}%</span></div>')
        rinda = f'<div class="kf-r">{sk(h, k1, i1, "1")}{sk("X", kx, ix, "X")}{sk(v, k2, i2, "2")}</div>'
    else:
        rinda = '<div class="kf-r kf-nav">Pamatlaika 1X2 koeficientu vēl nav</div>'
    # vairāk līniju
    rind = []

    def r_(nos, tirgus, izn, lin=None):
        kp, ip, av = _pinnacle_vai_vid(x, tirgus, izn, lin)
        kb, bn = _labakais(x, tirgus, izn, lin)
        if kp is None:
            return
        avz = "" if av == "Pinnacle" else ' <small title="Pinnacle šai līnijai nav – vidējais no bukmeikeriem">vid.</small>'
        rind.append(f'<tr><td>{e(nos)}</td><td><b>{kp:.2f}</b>{_bulta(kp, ip)}{avz}</td>'
                    f'<td>{f"{kb:.2f} <small>{e(bn)}</small>" if kb else "–"}</td></tr>')
    for izn, nos in (("1", f"{h} pamatlaikā"), ("X", "Neizšķirts"), ("2", f"{v} pamatlaikā")):
        r_(nos, "1x2", izn)
    for izn, nos in (("1", f"{h} ar OT"), ("2", f"{v} ar OT")):
        r_(nos, "ml", izn)
    for lin_h in sorted(x[(x["tirgus"] == "pm") & (x["iznakums"] == "1")]["linija"].dropna().unique()):
        r_(f"{h} {lin_h:+.1f}", "pm", "1", lin_h)
        r_(f"{v} {-lin_h:+.1f}", "pm", "2", -lin_h)
    for lin in sorted(x[x["tirgus"] == "tot"]["linija"].dropna().unique()):
        r_(f"Over {lin:g}", "tot", "over", lin)
        r_(f"Under {lin:g}", "tot", "under", lin)
    sikak = ""
    if rind:
        sikak = (f'<details class="kf-d"><summary><span class="ld-a">Vairāk līniju ▾</span><span class="ld-z">Paslēpt ▴</span></summary>'
                 f'<table class="pk-t"><tr><th></th><th>Pinnacle</th><th>Labākais</th></tr>{"".join(rind)}</table>'
                 f'<div class="pk-piez">±1.5 un totāli parasti ietver papildlaiku. Taisnīgās varbūtības – bez bukmeikera uzcenojuma.</div></details>')
    return f'<div class="kf">{galva}{rinda}{sikak}</div>'


@st.cache_data(show_spinner=False)
def ielasit_db_visu(versija):
    """DB: iepriekšējās sezonas (sezonas/vesture) – spēles un komandu rindas. Lapās netiek rādīts; izmanto modelis un H2H."""
    return da.ielasit_db()


@st.cache_data(show_spinner=False)
def _ielasit_papildu_visu(nos, versija):
    return da.ielasit_tabulu(nos)


def ielasit_papildu(nos, versija):
    """Spēlētāji / vārtsargi / vārti / tiesneši: tikai spēles, kas ietilpst pašreizējā atlasē (šī sezona un RS vai PO)."""
    t = _ielasit_papildu_visu(nos, versija)
    if t is None or t.empty or SPELU_ID is None or "game_id" not in t.columns:
        return t
    return t[t["game_id"].isin(SPELU_ID)]


@st.cache_data(show_spinner=False)
def ielasit_tiesnesus(versija):
    cur = da.ielasit_tabulu("tiesnesi")
    prev, info = da.ielasit_pagajuso_tiesnesus()
    return cur, prev, info


TIESSAISTES_LIMITS_S = 8          # tiešsaistes tiesnešu pārbaude nekad nebloķē lapu ilgāk


def ielasit_planotos(versija):
    return _planotie_ar_statusu(versija)[0]


@st.cache_data(show_spinner=False, ttl=600)
def _planotie_ar_statusu(versija):
    """
    Paziņotie tiesneši: fails sezonas/tiesnesi_planotie.csv (to papildina GitHub Actions) + spēlēm, kurām tur tiesnešu vēl nav, tiešā ielāde no Scouting The Refs.
    GitHub plānotie darbi bieži kavējas vai tiek izlaisti, tāpēc lietotne tiesnešus meklē arī pati (rezultāts tiek turēts 10 minūtes, lai neslogotu portālu).
    """
    plan = da.ielasit_planotos_tiesnesus()
    kal = ielasit_visu(versija)[2]
    n_fails = int(plan.loc[plan["loma"] == "referee", "game_id"].nunique()) if plan is not None and not plan.empty else 0
    tagad = datetime.datetime.now(datetime.timezone.utc)
    lv = lambda t: t.astimezone(da.LV_TZ)                                                        # noqa: E731
    # pārbaudītais logs: spēles, kas sākušās pēdējo 4 h laikā (vēl notiek), un nākamās 30 h
    statuss = {"fails": n_fails, "tiessaiste": 0, "kluda": None, "laiks": lv(tagad).strftime("%H:%M"),
               "no": lv(tagad - timedelta(hours=4)), "lidz": lv(tagad + timedelta(hours=30)), "nakama": lv(tagad + timedelta(minutes=10)).strftime("%H:%M")}
    if kal is None or kal.empty:
        return plan, statuss
    kludas = []
    try:
        import tiesnesi_planotie as tp
        if not hasattr(tp, "dzivie_tiesnesi") or not hasattr(tp, "_lejupieladet"):
            statuss["kluda"] = "repozitorijā ir vecs tiesnesi_planotie.py (augšupielādē jauno), tiešsaistes pārbaude nedarbojas"
            return plan, statuss

        def lej(url, meginajumi=2):
            """Lejupielāde statusam: 404 (dienas ieraksts vēl nav publicēts) nav kļūda; kļūda ir tikai, ja vietne neatbild vai atsaka."""
            import requests
            for _ in range(meginajumi):
                try:
                    r = requests.get(url, headers={"User-Agent": getattr(tp, "STR_UA", "Mozilla/5.0"), "Accept-Language": "en"}, timeout=(3, 5))
                    if r.status_code == 200:
                        return r.text
                    if r.status_code == 404:
                        return None
                except requests.RequestException:
                    pass
            kludas.append(url)
            return None
        esosie = set(plan.loc[plan["loma"] == "referee", "game_id"].astype(int)) if plan is not None and not plan.empty else set()
        # dzivie_tiesnesi pārbauda [tagad − 1 h, tagad + stundas]; pārbīdot "tagad" 3 h atpakaļ, logs ir [−4 h, +30 h].
        # Darbojas atsevišķā pavedienā ar laika limitu: ja vietne atbild lēni, lapa neiestrēgst (izmanto failā esošos tiesnešus).
        import threading
        rez_ = {}

        def darbs():
            try:
                rez_["j"] = tp.dzivie_tiesnesi(kal, esosie, stundas=33, tagad=tagad - timedelta(hours=3), lejupieladet=lej)
            except Exception as ex_:
                rez_["ex"] = ex_
        pav = threading.Thread(target=darbs, daemon=True)
        pav.start()
        pav.join(TIESSAISTES_LIMITS_S)
        if pav.is_alive():
            statuss["kluda"] = "Scouting The Refs neatbildēja laikā, rādīti tiesneši no datu faila"
            return plan, statuss
        if "ex" in rez_:
            raise rez_["ex"]
        jaunas = rez_.get("j") or []
    except Exception as ex:               # bez interneta vai ja portāls nav pieejams: paliek tikai tas, kas ir failā
        statuss["kluda"] = f"{type(ex).__name__}: {str(ex)[:80]}"
        return plan, statuss
    if kludas:
        statuss["kluda"] = f"Scouting The Refs nav sasniedzams ({len(kludas)} pieprasījumi neizdevās)"
    if not jaunas:
        return plan, statuss
    jauns = pd.DataFrame(jaunas)
    statuss["tiessaiste"] = int(jauns.loc[jauns["loma"] == "referee", "game_id"].nunique())
    return (jauns if plan is None or plan.empty else pd.concat([plan, jauns], ignore_index=True)), statuss


@st.cache_data(show_spinner=False)
def tiesnesu_tabula(versija):
    cur, prev, _ = ielasit_tiesnesus(versija)
    return da.tiesnesu_apkopojums(cur, prev) if (cur is not None or prev is not None) else (None, None)


def speles_tiesnesi(game_id):
    """(tiesnešu vārdi, gaidāmie noraidījumi pēc tiesnešiem vai None, līgas vidējais vai None)."""
    vardi = da.planotie_vardi(ielasit_planotos(VERSIJA), game_id)
    if not vardi:
        return [], None, None
    tab, liga = tiesnesu_tabula(VERSIJA)
    if tab is None:
        return vardi, None, None
    return vardi, da.tiesnesu_prognoze(tab, liga, vardi), liga["blend"]["kopa"]


with st.spinner(T("Ielādēju datus…")):
    RAW, DF, KAL = ielasit_visu(VERSIJA)
SPELU_ID = None            # spēļu atlase (sezona + RS/PO); tiek iestatīta pirms lapas palaišanas (sk. "SEZONA UN RS / PO")
SEZ_DALA = da.TIPS_RS
if RAW is None or DF.empty:
    st.error("Nav atrasts datu fails 'sezonas/speles.csv' (vai vecais 'nhl_sezona.csv'). "
             "Palaid nhl_dati.py un ieliec CSV failus repozitorijā.")
    st.stop()

LOGI = {"Visa sezona": None, "Pēdējās 5": 5, "Pēdējās 10": 10}


# ============================================================================
# PALĪGFUNKCIJAS
# ============================================================================
def _izv_vertiba(key, opcijas, noklusejums):
    v = st.session_state.get(key)
    return v if v in opcijas else noklusejums


def _izv_set(key, v):
    st.session_state[key] = v


ETIKETES = {"Izbraukumā": "Viesos",          # redzamie nosaukumi pogām (iekšējā vērtība paliek nemainīta)
            **({k: v for k, v in picks.TIRGU_NOS.items()} if picks is not None else {})}    # Picks tirgu kodi (1x2, ml, tot, pm) → nosaukumi


NEITRALAS_ETIK = {"Visa sezona": "Sezona", "Visi periodi": "Visi"}       # sledzis(): neitrālās pogas redzamais nosaukums


def sledzis(label, opcijas, neitrala, default=None, key=None):
    """
    Pārslēdzēju pogas (kā komandu salīdzinājumā): klikšķis ieslēdz opciju, atkārtots klikšķis uz tās pašas to izslēdz.
    Ja nekas nav ieslēgts, tiek rādīts neitrālais skats (neitrala, piem., "Visas" vai "Visa sezona"); kopš v1.1.60 tas ir pirmā poga.
    """
    opcijas = list(opcijas)
    key = key or "sl_" + "".join(ch if ch.isalnum() else "_" for ch in label)
    if key not in st.session_state or (st.session_state[key] is not None and st.session_state[key] not in opcijas):
        st.session_state[key] = default if default in opcijas else None
    cur = _izv_vertiba(key, opcijas, st.session_state.get(key))
    with st.container(key=f"pg_{key}"):
        if label:
            st.markdown(f'<div class="pg-lab">{_html.escape(label)}</div>', unsafe_allow_html=True)
        with st.container(key=f"pgr_{key}"):
            st.button(NEITRALAS_ETIK.get(neitrala, neitrala), key=f"{key}__0", type="secondary" if cur in opcijas else "primary",
                      on_click=_izv_set, args=(key, None))              # neitrālais skats (kopš v1.1.60 – arī kā poga)
            for o in opcijas:
                st.button(ETIKETES.get(o, str(o)), key=f"{key}__{o}", type="primary" if o == cur else "secondary", on_click=_sl_tog, args=(key, o))
    return cur if cur in opcijas else neitrala


def izvele(label, opcijas, default=None, key=None, etiketes=None):
    """Filtru / kārtošanas pogu grupa (kopš v1.1.58 – segmentu josla, aktīvā izcelta ciānā). Atgriež izvēlēto vērtību.
    etiketes: {vērtība: redzamais nosaukums} – ja pogas nosaukums atšķiras no vērtības (piem., datums)."""
    opcijas = list(opcijas)
    key = key or "izv_" + "".join(ch if ch.isalnum() else "_" for ch in label)
    d = default if default in opcijas else opcijas[0]
    cur = _izv_vertiba(key, opcijas, d)
    with st.container(key=f"pg_{key}"):
        if label:
            st.markdown(f'<div class="pg-lab">{_html.escape(label)}</div>', unsafe_allow_html=True)
        with st.container(key=f"pgr_{key}"):
            for o in opcijas:
                st.button((etiketes or {}).get(o) or ETIKETES.get(o, str(o)), key=f"{key}__{o}", type="primary" if o == cur else "secondary",
                          on_click=_izv_set, args=(key, o))
    return cur


def fmt(x, formats="{:.2f}"):
    return "–" if x is None or pd.isna(x) else formats.format(x)


def komandas_etikete(kods):
    return f"{da.pilns_nosaukums(kods)} ({kods})"


POMOC = {
    # līgas / komandu tabulas
    "Sp.": "Nospēlētās spēles",
    "Z": "loss (pamatlaikā)",
    "OTL": "OT loss vai SO loss (komanda saņem 1 punktu)",
    "L": "loss (pamatlaikā)",
    "Punkti": "Tabulas punkti: win 2, OT loss / SO loss 1, loss 0",
    "Punkti %": "Iegūto punktu daļa no iespējamajiem: punkti / (2 × spēles)",
    "Vārti/sp": "Vidēji gūtie vārti spēlē pamatlaikā (bez papildlaika un pēcspēles metieniem)",
    "Ielaisti/sp": "Vidēji ielaistie vārti spēlē pamatlaikā",
    "Starpība": "Gūto un ielaisto vārtu starpība pamatlaikā",
    "Metieni/sp": "Vidēji metieni vārtos (SOG) spēlē pamatlaikā (bez papildlaika)",
    "Metienu daļa %": "Komandas metienu daļa pamatlaikā: SOG par / (SOG par + SOG pret), bez papildlaika",
    "PP %": "Vairākuma (Power Play) efektivitāte pamatlaikā: vārti vairākumā / vairākuma iespējas, bez papildlaika",
    "PK %": "Mazākuma (Penalty Kill) efektivitāte pamatlaikā: neielaisto vārtu daļa, kad komanda spēlē mazākumā, bez papildlaika",
    "Noraid./sp": "Vidēji noraidījumu skaits spēlē (tikai minor sodi pamatlaikā; dubultais minor = 2; bez major, 10 min disciplinārajiem un kautiņiem)",
    "Forma (5)": "Pēdējās 5 spēles (vecākā → jaunākā): W – win (arī OT / SO), L – loss, O – OT vai SO loss. Uzved uz burta, lai redzētu rezultātu un pretinieku",
    "Forma": "Pēdējās spēles (vecākā → jaunākā): W – win (arī OT / SO), L – loss, O – OT vai SO loss. Uzved uz burta, lai redzētu rezultātu un pretinieku",
    "Gūti vārti": "Pēdējās izvēlētajās spēlēs gūtie vārti pamatlaikā (kopā)",
    "Ielaisti vārti": "Pēdējās izvēlētajās spēlēs ielaistie vārti pamatlaikā (kopā)",
    # periodi
    "Gūti": "Šajā periodā gūtie vārti (kopā)",
    "Ielaisti": "Šajā periodā ielaistie vārti (kopā)",
    # over / under, vairākums, noraidījumi
    "Over %": "Spēļu daļa (%), kurās abu komandu vārtu summa pamatlaikā pārsniedza izvēlēto līniju",
    "Under %": "Spēļu daļa (%), kurās abu komandu vārtu summa pamatlaikā bija zemāka par izvēlēto līniju",
    "Vid. vārti spēlē": "Vidējā abu komandu vārtu summa spēlē pamatlaikā",
    "PP vārti": "Vairākumā pamatlaikā gūtie vārti (bez papildlaika)",
    "PP iespējas": "Vairākuma iespējas pamatlaikā (reizes, kad komanda spēlēja vairākumā), bez papildlaika",
    "PP metieni": "Metieni vārtos vairākumā pamatlaikā (bez papildlaika)",
    "Ielaisti PP": "Pretinieka vairākumā pamatlaikā gūtie vārti pret šo komandu",
    "Izcīnīti − saņemti": "Izcīnīto un saņemto noraidījumu starpība spēlē; pozitīvs skaitlis = komanda izcīna vairāk, nekā saņem",
    # komandas lapa
    "Metieni": "Metieni vārtos visā spēlē (arī papildlaikā, tikai informācijai): komanda–pretinieks",
    "Noraidījumi": "Komandas noraidījumu skaits spēlē (tikai minor sodi pamatlaikā; dubultais minor = 2; bez major, 10 min disciplinārajiem un kautiņiem)",
    "PIM min": "Minor sodu minūtes spēlē (pamatlaikā; bez major, 10 min disciplinārajiem un kautiņiem)",
    "Mājās": "Vārtu starpība šajā periodā mājas spēlēs",
    "Viesos": "Vārtu starpība šajā periodā viesu spēlēs",
    "Pēdējās 10": "Vārtu starpība šajā periodā pēdējās 10 spēlēs",
    # ceļojums un atpūta
    # karstie spēlētāji
    "Statuss": "🔥🔥 = ļoti karsts (indekss ≥ 3), 🔥 = karsts (indekss ≥ 2)",
    "Sp. logā": "Spēļu skaits izvēlētajā logā (pēdējās N spēles; ja spēlētājs nospēlējis mazāk, visas viņa spēles)",
    "Sērija": "Spēles pēc kārtas (skaitot no jaunākās), kurās spēlētājs guvis vismaz vienu izvēlēto rādītāju",
    "Sezona īsumā": "Sezonas kopsavilkums: spēles, vārti (G), piespēles (A), punkti (P), metieni vārtos",
    "Kāpēc karsts": "Automātisks īss paskaidrojums: rezultāts logā, sērija, metieni un šaušanas %, laiks laukumā",
    # kalendārs
    "Laiks (Rīga)": "Spēles sākuma laiks pēc Rīgas laika. Uzspied uz laika (⇄), lai salīdzinātu abas komandas",
    "Galvenie tiesneši": "Spēlei piešķirtie galvenie tiesneši (NHL tos paziņo dažas stundas pirms spēles)",
    # tiesneši
    "Spēles šosezon": "Spēles, kurās tiesnesis šosezon ir strādājis",
    "Kombinētais": "Kombinētais rādītājs: 60% iepriekšējās sezonas (DB) + 40% šī sezona (svarus var mainīt iestatījumos); katra daļa tiek pievilkta pie līgas vidējā, ja spēļu ir maz",
    "Pret līgu": "Kombinētā rādītāja starpība pret kombinēto līgas vidējo; pozitīvs = tiesnesis soda vairāk par vidējo",
    "Mājas komanda": "Kombinētie noraidījumi mājas komandai spēlē",
    "Viesu komanda": "Kombinētie noraidījumi viesu komandai spēlē",
    "Noraid. mājas": "Mājas komandas noraidījumi spēlē",
    "Noraid. viesi": "Viesu komandas noraidījumi spēlē",
    "Kopā": "Abu komandu noraidījumi kopā spēles pamatlaikā",
    # spēles detaļas
    "Per.": "Periods (OT = papildlaiks, SO = pēcspēles metieni)",
    "Laiks": "Laiks periodā, kad gūti vārti",
    "Piespēles": "Piespēļu autori",
    "Situācija": "EV = vienāds sastāvs, PP = vairākums, SH = mazākums",
    "Rez. pēc vārtiem": "Rezultāts pēc šiem vārtiem (viesi–mājinieki)",
    "G": "Vārti",
    "A": "Piespēles",
    "P": "Punkti (vārti + piespēles)",
    "TOI spēlē": "Laiks laukumā šajā spēlē (mm:ss)",
    "Atvairīti": "Atvairītie metieni",
    "Metieni pret": "Metieni pret vārtsargu šajā spēlē",
    "SV %": "Atvairīto metienu procents: atvairītie / metieni pret",
    "Iznākums": "W = win, L = loss, O = OT loss / SO loss",
    # spēlētāju tabulas (kolonnu nosaukumi no datu moduļa)
    "Poz": "Pozīcija: C centrs, L/R spārni, D aizsargs",
    "GP": "Nospēlētās spēles",
    "PM": "Plus/mīnus: komandas gūtie mīnus ielaistie vārti, kamēr spēlētājs bija laukumā vienāda sastāva spēlē",
    "PIM": "Sodu minūtes",
    "SOG": "Metieni vārtos",
    "HIT": "Sitieni pretiniekam (hits)",
    "BLK": "Bloķētie pretinieka metieni",
    "PPG": "Vārti vairākumā",
    "TOI": "Vidējais laiks laukumā spēlē (minūtes)",
    "TOI_kopa": "Kopējais laiks laukumā (minūtes)",
    "P_sp": "Punkti spēlē",
    "GS": "Spēles sākuma sastāvā",
    "W": "win (arī OT win un SO win)",
    "SA": "Metieni pret vārtsargu",
    "SV": "Atvairītie metieni",
    "GA": "Ielaistie vārti",
    "SVpct": "Atvairīto metienu procents: atvairītie / metieni pret",
    "GAA": "Ielaisto vārtu vidējais skaits 60 minūtēs",
}


def palidziba(label):
    """Paskaidrojums kolonnas virsrakstam (parādās, uzbraucot ar peli)."""
    if label in POMOC:
        return POMOC[label]
    for tips, apraksts in (("Over", "lielāka"), ("Under", "mazāka")):
        if str(label).startswith(tips + " "):
            return f"Spēles, kurās abu komandu vārtu summa pamatlaikā bija {apraksts} par {str(label)[len(tips) + 1:]}"
    return None


def cfg_ar_help(kolonnas, config=None, paskaidr=None):
    """column_config visām kolonnām ar paskaidrojumiem (help), saglabājot jau norādīto formatējumu.
    paskaidr: konkrētas tabulas paskaidrojumi, kas aizstāj vispārīgos (piem., periodu lapām)."""
    config = config or {}
    paskaidr = paskaidr or {}
    out = {}
    for k in kolonnas:
        h = paskaidr.get(k) or palidziba(k)
        spec = config.get(k)
        if spec is None:
            if h and k not in config:
                out[k] = st.column_config.Column(k, help=h)
        elif h:
            out[k] = {**spec, "help": h}
        else:
            out[k] = spec
    for k, v in config.items():        # arī kolonnas, kas paslēptas (None) vai nav tabulā
        out.setdefault(k, v)
    return out


def rtabula_html(df, column_config=None, paskaidr=None):
    """Tabula kā HTML virkne (bez kārtošanas), ievietošanai citā HTML (piem., spēles detaļās)."""
    return df_html(df, config=cfg_ar_help(list(df.columns), column_config, paskaidr), kartot=False, atgriezt=True)


def rtabula_bez_kartosanas(df, column_config=None, paskaidr=None, **kw):
    """Tabula bez kārtošanas izvēlnes (spēļu protokoli Rezultātos)."""
    kw["kartot"] = False
    rtabula(df, column_config=column_config, paskaidr=paskaidr, **kw)


def rtabula(df, column_config=None, paskaidr=None, **kw):
    """Tabula (caurspīdīga HTML) ar paskaidrojumiem kolonnu virsrakstos. Citi Streamlit st.dataframe parametri (width, height) netiek lietoti."""
    df_html(df, config=cfg_ar_help(list(df.columns), column_config, paskaidr),
            indekss=(kw.get("hide_index") is False and not isinstance(df.index, pd.RangeIndex)), kartot=kw.get("kartot", True))


def tabula(res, kolonnas, sort_col, ascending=False, config=None, grafiks=False, paskaidr=None, burbuli=None, formati=None, prog=None, numurs_no=1,
           vienadiem=None):
    """Komandu rangu tabula ar logotipiem. res: DataFrame ar indeksu 'komanda'; kolonnas: {iekšējais: virsraksts}.
    sort_col / ascending: noklusējuma secība – viena kolonna vai saraksts (piem., ["PTS", "W"] un [False, False]); vienādām vērtībām
    secību nosaka nākamās kolonnas, pēc tām – komandas kods.
    vienadiem: {iekšējā kolonna: [(cita kolonna, tajā pašā virzienā?)]} – kā sakārtot vienādās vērtības, kad lietotājs izvēlnē "Kārtot"
    izvēlas šo kolonnu (piem., Over vienādiem – vairāk vidēji vārtu augstāk, Under vienādiem – mazāk). Teksta kolonnām (piem., "3-1")
    kārto tikai pēc šīm kolonnām.
    burbuli: {komanda: HTML} spēļu saraksts burbulī uz kolonnas "Sp."; formati/prog: {iekšējais: formāts / (min, max)}. (Grafiki lietotnē vairs netiek rādīti.)"""
    if res is None or res.empty:
        st.info("Nav datu šim skatam.")
        return
    sk = list(sort_col) if isinstance(sort_col, (list, tuple)) else [sort_col]
    asc = list(ascending) if isinstance(ascending, (list, tuple)) else [ascending] * len(sk)
    t = res.sort_index().sort_values(sk, ascending=asc, kind="stable").reset_index()
    bur = [burbuli.get(k) for k in t["komanda"]] if burbuli else None
    sek, sek_dati = None, None
    if vienadiem:
        sek = {kolonnas[k]: v for k, v in vienadiem.items() if k in kolonnas}
        kol_ = sorted({c for v in vienadiem.values() for c, _ in v if c in t.columns})
        sek_dati = t[kol_].reset_index(drop=True) if kol_ else None
    t.insert(0, "Komanda", [komandas_suna(k) for k in t["komanda"]])           # logo + nosaukums; klikšķis atver komandas statistiku
    t.insert(0, "#", range(numurs_no, numurs_no + len(t)))
    t = t[["#", "Komanda"] + list(kolonnas)].rename(columns=kolonnas)
    cfg = {"#": st.column_config.NumberColumn("#", width="small")}
    cfg.update(config or {})
    fm = {kolonnas[k]: v for k, v in (formati or {}).items() if k in kolonnas}
    pg = {kolonnas[k]: v for k, v in (prog or {}).items() if k in kolonnas}
    df_html(t, config=cfg_ar_help(list(t.columns), cfg, paskaidr), formati=fm, prog=pg, burbuli=bur, bur_kol=kolonnas.get("GP"),
            numurs_no=numurs_no, vienadiem=sek, vienadiem_dati=sek_dati, pielip_kol=2)


# ============================================================================
# LAPA: PROGNOZES
# ============================================================================
@st.cache_data(show_spinner=False)
def modela_dati(versija):
    """Modeļa spēļu tabula (DB + šī sezona), parametri un reitingi uz šodienu (kešots pēc datu versijas)."""
    raw_db, df_db = ielasit_db_visu(versija)
    raw_t, df_t, _ = ielasit_visu(versija)
    dalas = [x for x in (raw_db, raw_t) if x is not None and not x.empty]
    if not dalas:
        return None, None, None, None, None, None
    vg_d = [x for x in (da.ielasit_db_tabulu("vartsargi"), da.ielasit_tabulu("vartsargi")) if x is not None and not x.empty]
    p, meta = modelis.ielasit_parametrus()
    metieni, xmod = None, None
    if modelis.vajag_metienus(p):                          # metienus (xG) ielādē tikai, ja kalibrētais modelis tos izmanto
        import xg as xgm
        m_d = [x for x in (da.ielasit_db_tabulu("metieni"), da.ielasit_tabulu("metieni")) if x is not None and not x.empty]
        metieni = pd.concat(m_d, ignore_index=True) if m_d else None
        xmod = xgm.ielasit_modeli()
    raw_all = pd.concat(dalas, ignore_index=True)
    sez = int(raw_t["sezona"].max()) if raw_t is not None and not raw_t.empty else int(raw_all["sezona"].max())
    sp_d = [x for x in (da.ielasit_db_tabulu("speletaji"), da.ielasit_tabulu("speletaji")) if x is not None and not x.empty]
    g, mod, vr, vu, p = modelis.sagatavot(raw_all, pd.concat(vg_d, ignore_index=True) if vg_d else None, metieni, p,
                                          pd.Timestamp.now(tz=da.LV_TZ).tz_localize(None).normalize(), sez, xmod,
                                          speletaji=pd.concat(sp_d, ignore_index=True) if sp_d else None,   # sastāvs (kopš 10.12.2026)
                                          traumas=da.ielasit_tabulu("fantasy_espn"))
    rindas = pd.concat([x for x in (df_db, df_t) if x is not None and not x.empty], ignore_index=True).sort_values(["datums", "game_id"])
    return g, mod, (p, meta), rindas, vr, vu


def _speles_faktori(home, away, sakums):
    """Atpūta un ceļš katrai komandai pirms šīs spēles (aizvadītās + kalendārā ieplānotās spēles)."""
    out = {}
    for puse, kods in (("h", home), ("a", away)):
        pirms = komandas_speles_pirms(kods, pd.Timestamp(sakums))
        b2b = cels = 0
        if pirms:
            iepr = pirms[-1]
            dienas = (_et_datums(sakums) - _et_datums(iepr[0])).days
            b2b = int(dienas == 1)
            if dienas <= 2 and lokacijas is not None and lokacijas.attalums_km(iepr[1], home) >= modelis.GARS_CELS_KM:
                cels = 1
        out[f"b2b_{puse}"], out[f"cels_{puse}"] = b2b, cels
    return out


def _pk(x, uzr=""):
    """Procenti un taisnīgais koeficients vienā nedalāmā vienībā (uzr – īss apzīmējums virs, piem., 1 / X / 2)."""
    u = f'<small class="pk-u">{_html.escape(uzr)}</small>' if uzr else ""
    return f'<span class="pk-x">{u}<b>{x * 100:.0f}%</b><span class="pk-k">{modelis.koeficients(x):.2f}</span></span>'


PROGN_CSS = """<style>
/* ===== Prognozes (kopš v1.1.58): spēļu kartītes divās kolonnās ===== */
.gk-r { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; margin: 0 0 16px; align-items: start; }
@media (max-width: 1100px) { .gk-r { grid-template-columns: minmax(0, 1fr); } }
.gk { background: var(--d-kart); border: 1px solid var(--d-b); border-radius: 20px; padding: 16px 20px 14px; box-shadow: var(--d-kart-ena); min-width: 0; color: var(--d-m); }
.gk-h { display: flex; justify-content: space-between; align-items: center; gap: 10px; font-size: 13px; color: var(--d-d); }
.gk-h b { color: var(--d-t); font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif; font-size: 14px; font-weight: 800; }
.gk-tic { display: inline-flex; align-items: center; gap: 6px; white-space: nowrap; color: var(--d-m); }
.gk-tic i { width: 7px; height: 7px; border-radius: 50%; background: var(--d-zals); box-shadow: 0 0 6px var(--d-zals); }
.gk-tic.vid i { background: var(--d-dzelt); box-shadow: 0 0 6px var(--d-dzelt); } .gk-tic.zem i { background: var(--d-sark); box-shadow: 0 0 6px var(--d-sark); }
.gk-t { display: grid; grid-template-columns: minmax(0, 1fr) auto minmax(0, 1fr); align-items: center; gap: 12px; margin-top: 12px; }
.gk-k { display: flex; align-items: center; gap: 10px; min-width: 0; }
.gk-k.m { flex-direction: row-reverse; text-align: right; }
.gk-k img { width: 42px !important; height: 42px !important; max-width: none !important; object-fit: contain; flex: none; }
.gk-k b { display: block; font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif; font-weight: 700; font-size: 15.5px; color: var(--d-t); line-height: 1.2; }
.gk-k small { display: block; font-size: 12.5px; color: var(--d-d); }
.gk-k .gs { display: none; }
.gk-x { text-align: center; white-space: nowrap; }
.gk-x b { font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif; font-size: 26px; font-weight: 800; letter-spacing: -.02em; color: var(--d-t); }
.gk-x b span { color: var(--d-d); font-weight: 400; margin: 0 4px; }
.gk-x small { display: block; font-size: 9.5px; font-weight: 700; letter-spacing: .16em; text-transform: uppercase; color: var(--d-d); margin-top: 2px; }
.gk-p { display: flex; justify-content: space-between; gap: 8px; margin-top: 14px; font-size: 12.5px; color: var(--d-m); }
.gk-p b { color: var(--d-t); } .gk-p small { color: var(--d-d); margin-left: 3px; }
.gk-j { display: flex; gap: 3px; height: 8px; margin-top: 6px; }
.gk-j i { display: block; height: 100%; border-radius: 4px; }
.gk-j .a { background: var(--d-v); } .gk-j .x { background: var(--d-x); } .gk-j .h { background: var(--d-c); }
.gk-tm { font-size: 11.5px; color: var(--d-d); margin-top: 7px; }
.gk-tm .pl, .gk-fl .d.pl { color: var(--d-zals); font-weight: 700; } .gk-tm .mn, .gk-fl .d.mn { color: var(--d-sark); font-weight: 700; }
.gk-f { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 12px; }
.gk-fl { border: 1px solid var(--d-b); border-radius: 14px; padding: 10px 12px; background: var(--d-flise); min-width: 0; }
.gk-fl .u { font-size: 10px; font-weight: 800; letter-spacing: .14em; text-transform: uppercase; color: var(--d-d); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.gk-fl .v { display: flex; align-items: baseline; gap: 4px 8px; margin-top: 4px; flex-wrap: wrap; }
.gk-fl .v b { font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif; font-size: 20px; font-weight: 800; color: var(--d-t); }
.gk-fl .v span { font-size: 12.5px; color: var(--d-d); }
.gk-fl .v .d { margin-left: auto; font-size: 11.5px; font-weight: 700; padding: 2px 7px; border-radius: 6px; background: var(--d-seg-h); color: var(--d-m); }
.gk-fl .v .d.pl { background: rgba(52,211,153,.14); } .gk-fl .v .d.mn { background: rgba(248,113,113,.14); }
.gk-c { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 12px; }
.gk-ch { display: inline-flex; align-items: center; gap: 6px; padding: 4px 10px; border-radius: 999px; border: 1px solid var(--d-b); font-size: 12px;
  color: var(--d-m); background: var(--d-flise); line-height: 1.35; }
.gk-ch svg { width: 13px; height: 13px; flex: none; }
.gk-ch.br { border-color: rgba(251,191,36,.42); background: rgba(251,191,36,.10); color: var(--d-dzelt-t); }
.gk-ch.info { border-color: rgba(34,211,238,.42); background: rgba(34,211,238,.10); color: var(--d-c2); }
.gk-ch.ok { border-color: rgba(52,211,153,.40); background: rgba(52,211,153,.10); color: var(--d-zals); }
.gk .pk-d { margin-top: 12px; padding-top: 10px; border-top: 1px solid var(--d-b2); }
.gk .pk-d summary { color: var(--d-c2) !important; font-size: 12.5px; }
.gk .pk-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
.gk .pk-t td { border-top-color: var(--d-b2); }
@media (max-width: 560px) {
  .gk { padding: 14px 14px 12px; } .gk-k img { width: 34px !important; height: 34px !important; } .gk-k b { font-size: 15px; }
  .gk-k .gl { display: none; } .gk-k .gs { display: inline; }
  .gk-x b { font-size: 21px; } .gk-t { gap: 8px; } .gk-f { grid-template-columns: 1fr; } .gk .pk-grid { grid-template-columns: 1fr; }
  .gk-p { font-size: 11.5px; }
}
</style>"""

GK_IK = {
    "vartsargs": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" aria-hidden="true"><rect x="3.5" y="6" width="17" height="12" rx="2"/><path d="M3.5 10h17M9 6v12M15 6v12"/></svg>',
    "ok": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>',
    "br": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linejoin="round" aria-hidden="true"><path d="M12 4l9 16H3L12 4z"/><path d="M12 10v4.2M12 17v.4" stroke-linecap="round"/></svg>',
    "sastavs": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0M15.5 4.6a3.5 3.5 0 0 1 0 6.8M18 14.3a6.5 6.5 0 0 1 3.5 5.7"/></svg>',
    "info": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="8.5"/><path d="M12 11v5M12 8v.4"/></svg>',
}


def _gk_cips(teksts, veids="", ikona=None):
    ik = GK_IK.get(ikona or veids or "info", "")
    return f'<span class="gk-ch{(" " + veids) if veids else ""}">{ik}{_html.escape(teksts)}</span>'


def _tirgus_dati(home, away, pr):
    """Tirgus (Pinnacle bez uzcenojuma vai vidējais) šai spēlei: {"1x2": {...}, "ml": {...}, "tot": (līnija, tirgus over, modelis over)} vai None."""
    x = speles_koeficienti(home, away)
    if x is None or x["majas"].iloc[0] != home:          # kalendārā mājinieki ir pirmā komanda; drošībai pārbaude
        return None
    out = {}
    k = {izn: _pinnacle_vai_vid(x, "1x2", izn)[0] for izn in ("1", "X", "2")}
    if all(k.values()):
        out["1x2"] = modelis.tirgus_varbutibas(k)
    km = {izn: _pinnacle_vai_vid(x, "ml", izn)[0] for izn in ("1", "2")}
    if all(km.values()):
        out["ml"] = modelis.tirgus_varbutibas(km)
    tot = x[(x["tirgus"] == "tot") & (x["bukmeikers"] == "pinnacle")]
    if tot.empty:
        tot = x[x["tirgus"] == "tot"]
    if not tot.empty:
        lin = float(tot["linija"].mode().iloc[0])
        ko = {i: _pinnacle_vai_vid(x, "tot", i, lin)[0] for i in ("over", "under")}
        tvo = modelis.tirgus_varbutibas(ko) if all(ko.values()) else None
        mo = modelis.pilnas_speles_over(pr, lin)
        if tvo and mo is not None:
            out["tot"] = (lin, tvo["over"], mo)
    return {k_: v_ for k_, v_ in out.items() if v_} or None


def _starpiba_html(d):
    kl = " pl" if d >= 5 else (" mn" if d <= -5 else "")
    return f'<span class="d{kl}">{d:+.0f} pp</span>'


def prognozes_karte_html(home, away, sakums, tiesn_txt, pr, nor, mod, vartsargi=None, tirgus=None):
    """Spēles prognozes kartīte (jaunais dizains kopš v1.1.58): viesi pa kreisi, mājinieki pa labi; 1X2 josla; uzvarētājs ar OT un
    kopējie vārti pret tirgu; čipi – vārtsargi, sastāvs, atpūta, ceļš, H2H, tiesneši; "Visi tirgi" – visas līnijas un periodi."""
    e = _html.escape
    f = pr["faktori"]
    cipi = []
    if vartsargi:
        for kom, sar, stat in vartsargi:
            if sar:
                pid, vards, pv, _ = max(sar, key=lambda z: z[2])
                uzv = vards.split(" ")[-1] if vards else "?"
                if stat == "Confirmed":
                    cipi.append(_gk_cips(T(f"{kom} {uzv} ✓ apstiprināts"), "ok", "vartsargs"))
                else:
                    cipi.append(_gk_cips(T(f"{kom} {uzv} (gaidāms)" if stat else f"{kom} {uzv} ~{pv * 100:.0f}% pēc rotācijas"), "", "vartsargs"))
    fv_h, fv_a = f.get("vartsargi", (1.0, 1.0))
    if abs(fv_h - 1) >= 0.02 or abs(fv_a - 1) >= 0.02:
        cipi.append(_gk_cips(T(f"vārtsargu ietekme: {home} vārti {fv_h - 1:+.0%}, {away} vārti {fv_a - 1:+.0%}"), "", "vartsargs"))
    sk_h, sk_a, sd_h, sd_a, inf_h, inf_a = f.get("sastavs") or (1.0, 1.0, 0.0, 0.0, None, None)
    if abs(sk_h - 1) >= 0.02 or abs(sk_a - 1) >= 0.02:
        cipi.append(_gk_cips(T(f"sastāvs: {home} vārti {sk_h - 1:+.0%}, {away} vārti {sk_a - 1:+.0%}"),
                             "info" if max(sk_h, sk_a) > 1.02 and min(sk_h, sk_a) >= 0.98 else "", "sastavs"))
    for kom, inf, sd in ((home, inf_h, sd_h), (away, inf_a, sd_a)):
        if inf and inf["trukst"] and sd <= -5:                  # svarīgākie trūkstošie (pēc ierastā laika laukumā)
            iss = {"INJURY_RESERVE": "IR", "SUSPENSION": "SUSP", "DAY_TO_DAY": "DTD"}          # ESPN statuss īsi
            cipi.append(_gk_cips(T(f"{kom} trūkst: " + ", ".join(v + (f" ({iss.get(st_, st_)})" if st_ else "") for v, _, st_ in inf["trukst"][:3])), "br"))
    for kom, atsl in ((home, "b2b_h"), (away, "b2b_a")):
        if f[atsl]:
            cipi.append(_gk_cips(T(f"{kom}: otrā spēle pēc kārtas"), "br"))
    for kom, atsl in ((home, "cels_h"), (away, "cels_a")):
        if f[atsl]:
            cipi.append(_gk_cips(T(f"{kom}: garš ceļš")))
    if f["po"]:
        cipi.append(_gk_cips(T("play-off")))
    kh, ka, n_h2h = f["h2h"]
    if n_h2h and (abs(kh - 1) > 0.005 or abs(ka - 1) > 0.005):
        cipi.append(_gk_cips(T(f"H2H ({n_h2h} sp.): {home} {kh - 1:+.0%}, {away} {ka - 1:+.0%}")))
    if nor and abs(nor["tiesnesu_koef"] - 1) > 0.005:
        cipi.append(_gk_cips(T(f"tiesneši: noraidījumi {nor['tiesnesu_koef'] - 1:+.0%}")))

    tic = {"Augsta": ("", "Augsta ticamība"), "Vidēja": ("vid", "Vidēja ticamība"), "Zema": ("zem", "Zema ticamība")}[pr["ticamiba"]]
    sak = pd.Timestamp(sakums)
    galva = (f'<div class="gk-h"><span><b>{sak:%H:%M}</b> · {e(i18n.datums(sak, "%d.%m."))}</span>'
             f'<span class="gk-tic {tic[0]}" title="{e(T("Mazākais šīs sezonas spēļu skaits abām komandām: {}", pr["n_min"]))}"><i></i>{e(T(tic[1]))}</span></div>')
    kom = (f'<div class="gk-t"><div class="gk-k"><img src="{e(da.logo_url(away))}" alt=""><span><b><span class="gl">{e(da.pilns_nosaukums(away))}</span>'
           f'<span class="gs">{e(away)}</span></b>'
           f'<small>{e(T("Viesi"))}</small></span></div>'
           f'<div class="gk-x"><b>{pr["la"]:.2f}<span>:</span>{pr["lh"]:.2f}</b><small>{e(T("Gaidāmie vārti"))}</small></div>'
           f'<div class="gk-k m"><img src="{e(da.logo_url(home))}" alt=""><span><b><span class="gl">{e(da.pilns_nosaukums(home))}</span>'
           f'<span class="gs">{e(home)}</span></b>'
           f'<small>{e(T("Mājās"))}</small></span></div></div>')
    x = pr["1x2"]
    kf = modelis.koeficients
    josla = (f'<div class="gk-p"><span>{e(T("{} uzvara", away))} <b>{x["2"] * 100:.0f}%</b><small>{kf(x["2"]):.2f}</small></span>'
             f'<span>{e(T("Neizšķirts"))} <b>{x["X"] * 100:.0f}%</b><small>{kf(x["X"]):.2f}</small></span>'
             f'<span>{e(T("{} uzvara", home))} <b>{x["1"] * 100:.0f}%</b><small>{kf(x["1"]):.2f}</small></span></div>'
             f'<div class="gk-j" title="{e(T("Pamatlaikā"))}"><i class="a" style="flex:{x["2"]:.4f}"></i><i class="x" style="flex:{x["X"]:.4f}"></i>'
             f'<i class="h" style="flex:{x["1"]:.4f}"></i></div>')
    tm = ""
    if tirgus and tirgus.get("1x2"):
        tv = tirgus["1x2"]
        dal = []
        for izn, nos in (("2", away), ("X", "X"), ("1", home)):
            d = (x[izn] - tv[izn]) * 100
            kl = "pl" if d >= 5 else ("mn" if d <= -5 else "")
            dal.append(f'{e(nos)} {tv[izn] * 100:.0f}% <span class="{kl}">({d:+.0f})</span>')
        tm = (f'<div class="gk-tm" title="{e(T("Tirgus varbūtības no Pinnacle koeficientiem bez uzcenojuma; iekavās – modelis mīnus tirgus, procentpunktos"))}">'
              f'{e(T("Tirgus pamatlaikā"))}: ' + " · ".join(dal) + "</div>")
    # flīzes: uzvarētājs ar OT (favorīts) un kopējie vārti
    o = pr["ar_ot"]
    fav, fk = (home, "1") if o["1"] >= o["2"] else (away, "2")
    if tirgus and tirgus.get("ml"):
        tml = tirgus["ml"][fk]
        v1 = (f'<b>{o[fk] * 100:.0f}%</b><span>{e(T("tirgus"))} {tml * 100:.0f}%</span>' + _starpiba_html((o[fk] - tml) * 100))
    else:
        v1 = f'<b>{o[fk] * 100:.0f}%</b><span>{e(T("taisnīgais koef."))} {kf(o[fk]):.2f}</span>'
    fl1 = f'<div class="gk-fl"><div class="u">{e(T("{} uzvara ar OT", fav))}</div><div class="v">{v1}</div></div>'
    if tirgus and tirgus.get("tot"):
        lin, tvo, mo = tirgus["tot"]
        v2 = (f'<b>{mo * 100:.0f}%</b><span>over {lin:g} · {e(T("tirgus"))} {tvo * 100:.0f}%</span>' + _starpiba_html((mo - tvo) * 100))
        u2 = T("Kopā vārti (ar OT)")
    else:
        t55 = pr["totali"][5.5]
        v2 = f'<b>{pr["lh"] + pr["la"]:.2f}</b><span>{e(T("gaidāmie vārti"))} · over 5.5 {t55["over"] * 100:.0f}%</span>'
        u2 = T("Kopā vārti")
    fl2 = f'<div class="gk-fl"><div class="u">{e(u2)}</div><div class="v">{v2}</div></div>'
    flizes = f'<div class="gk-f">{fl1}{fl2}</div>'
    # visi tirgi (kā līdz šim)
    rinda = lambda nos, *v: f'<tr><td>{e(nos)}</td>' + "".join(f"<td>{_pk(z)}</td>" for z in v) + "</tr>"   # noqa: E731
    tot = "".join(rinda(f"Totāls {lin}", pr["totali"][lin]["over"], pr["totali"][lin]["under"]) for lin in (4.5, 5.5, 6.5))
    pm = pr["plus_minus"]
    pml = (rinda(f"{home} −1.5 / {away} +1.5", pm["1 −1.5"], pm["2 +1.5"]) + rinda(f"{away} −1.5 / {home} +1.5", pm["2 −1.5"], pm["1 +1.5"]))
    otl = rinda("Papildlaiks (jā / nē)", pr["papildlaiks"]["ja"], pr["papildlaiks"]["ne"]) if "papildlaiks" in pr else ""
    top = " ".join(f'<span class="pk-top">{s_}<small>{pv * 100:.0f}%</small></span>' for pv, s_ in pr["top"])
    per = "".join(f'<tr><td>{nr}. periods <small>({v["gaidami"]:.2f})</small></td>'
                  + "".join(f'<td>{_pk(v[lin]["over"])}</td>' for lin in (0.5, 1.5, 2.5)) + "</tr>" for nr, v in pr["periodi"].items())
    o_ = pr["ar_ot"]
    ar_ot = (f'<table class="pk-t"><tr><th>{e(T("Uzvarētājs ar OT"))}</th><th></th><th></th></tr>'
             f'<tr><td>{e(home)} / {e(away)}</td><td>{_pk(o_["1"])}</td><td>{_pk(o_["2"])}</td></tr></table>')
    nor_html = ""
    if nor:
        nor_html = (f'<div class="pk-sek"><div class="pk-h">Noraidījumi (minor, pamatlaiks)</div>'
                    f'<div class="pk-piez">Gaidāmie: <b>{nor["kopa"]:.1f}</b> ({home} {nor["majas"]:.1f} · {away} {nor["viesi"]:.1f}; '
                    f'līgā šosezon vidēji {2 * nor.get("liga", 0):.1f} spēlē)'
                    f'{" · " + e(tiesn_txt) if tiesn_txt else ""}</div>'
                    f'<table class="pk-t"><tr><th></th><th>Over</th><th>Under</th></tr>'
                    + "".join(rinda(f"Noraidījumi {lin}", v["over"], v["under"]) for lin, v in nor["totali"].items())
                    + "</table></div>")
    sikak = (f'<details class="pk-d"><summary><span class="ld-a">Visi tirgi ▾</span><span class="ld-z">Paslēpt ▴</span></summary>'
             f'<div class="pk-grid"><div class="pk-sek"><div class="pk-h">Vārti (pamatlaiks)</div>'
             f'<table class="pk-t"><tr><th></th><th>Over</th><th>Under</th></tr>{tot}</table>'
             f'<table class="pk-t"><tr><th>±1.5</th><th></th><th></th></tr>{pml}</table>'
             f'<table class="pk-t"><tr><th>Neizšķirts pamatlaikā</th><th></th><th></th></tr>{otl}</table>{ar_ot}'
             f'<div class="pk-piez">Ticamākie rezultāti: {top}</div></div>'
             f'<div class="pk-sek"><div class="pk-h">Periodi: over (gaidāmie vārti)</div>'
             f'<table class="pk-t"><tr><th></th><th>0.5</th><th>1.5</th><th>2.5</th></tr>{per}</table></div>{nor_html}</div></details>')
    c = f'<div class="gk-c">{"".join(cipi)}</div>' if cipi else ""
    return f'<div class="gk">{galva}{kom}{josla}{tm}{flizes}{c}{sikak}</div>'


@st.cache_data(show_spinner=False, ttl=900)
def _mpt_dati(versija):
    """Modelis pret tirgu uz aizvadītām spēlēm (prognozes_arhivs.csv): (arhīvs, vērtējums) vai (None, None)."""
    prog = da.ielasit_prognozu_arhivu()
    if prog is None:
        return None, None
    r = RAW_VISS if globals().get("RAW_VISS") is not None else RAW
    rez = pd.DataFrame({"game_id": r["game_id"].astype("int64"),
                        "hg": r[["home_p1", "home_p2", "home_p3"]].fillna(0).sum(axis=1), "ag": r[["away_p1", "away_p2", "away_p3"]].fillna(0).sum(axis=1),
                        "h_tot": r["home_total"], "a_tot": r["away_total"]})
    return prog, modelis.vertet_pret_tirgu(prog, rez)


def modelis_pret_tirgu_bloks():
    """Pārbaude uz aizvadītām spēlēm: prognozes un koeficienti, kas saglabāti PIRMS spēles (prognozes_arhivs.csv)."""
    prog, v = _mpt_dati(VERSIJA)
    if prog is None:
        st.caption("Arhīvs vēl ir tukšs. Tas sāks krāties pēc koeficientu ielādēm (3× dienā): katrā ielādē tiek saglabātas modeļa "
                   "prognozes un tā brīža koeficienti, lai vēlāk godīgi salīdzinātu ar rezultātiem.")
        return
    n = v.get("speles", 0)
    st.caption(f"Arhīvā: {prog['game_id'].nunique()} spēles ar prognozēm, no tām aizvadītas un novērtējamas: {n}.")
    if n == 0:
        return
    if n < 200:
        st.warning(f"Tikai {n} spēles – rezultāti vēl ir ļoti nejauši. Ticamus secinājumus var izdarīt pēc ~200–300 spēlēm.")
    lg = v["logloss"]
    st.markdown(
        f"**Precizitāte 1X2 pamatlaikā** (log loss, mazāk = labāk): modelis **{lg['modelis']:.4f}** · tirgus rītā (Pinnacle vai labākie ES koef.) "
        f"**{lg['tirgus_rits']:.4f}** · tirgus pirms spēles **{lg['tirgus_nosl']:.4f}** · modelis un tirgus uz pusēm **{lg['apvienots']:.4f}**.")
    rindas = [x for x in v["likmes"] if x.get("likmes")]
    if rindas:
        rtabula(pd.DataFrame({
            "Tirgus": [x["tirgus"] for x in rindas], "Starpība ≥": [f"{x['slieksnis'] * 100:.0f}%" for x in rindas],
            "Likmes": [x["likmes"] for x in rindas], "Uzvaras %": [x["uzvaras"] / x["likmes"] * 100 for x in rindas],
            "ROI Pinnacle %": [x["roi_pin"] * 100 for x in rindas], "ROI labākais %": [x["roi_lab"] * 100 for x in rindas],
            "CLV %": [x["clv"] * 100 for x in rindas], "Pārspēj noslēgumu %": [x["parspeja_noslegumu"] * 100 for x in rindas]}),
            hide_index=True, kartot=False,
            column_config={k: st.column_config.NumberColumn(format="%.1f") for k in ("Uzvaras %", "ROI Pinnacle %", "ROI labākais %", "CLV %", "Pārspēj noslēgumu %")},
            paskaidr={"Starpība ≥": "Simulētā likme tiek “likta”, ja modeļa varbūtība × rīta koeficients − 1 ir vismaz tik liela",
                      "ROI Pinnacle %": "Peļņa uz likmi (vienādas likmes) ar Pinnacle rīta koeficientiem (1X2 – labākie ES koeficienti, jo Pinnacle 1X2 nedod)",
                      "ROI labākais %": "Tas pats ar labāko rīta koeficientu starp ES bukmeikeriem",
                      "CLV %": "Cik rīta koeficients bija labāks par pēdējo zināmo pirms spēles: + nozīmē, ka tirgus pēc tam pagājās modeļa virzienā",
                      "Pārspēj noslēgumu %": "Cik % likmju rīta koeficients bija augstāks par pēdējo pirms spēles"})
    st.caption("Svarīgākais rādītājs ir CLV: ja tas ilgtermiņā ir pozitīvs, modelis atrod informāciju, ko tirgus vēl nav ievērtējis. "
               "ROI uz maziem paraugiem ir ļoti nejaušs. Tā ir simulācija, nevis ieteikums likt likmes.")


def _modela_skaidrojums(p, meta):
    st.markdown(
        "- **Komandu stiprums:** uzbrukums un aizsardzība no visām spēlēm, ņemot vērā pretinieku (svērta Puasona regresija). "
        "Šīs sezonas spēles sver vairāk, iepriekšējās sezonas (DB) – mazāk; sezonas sākumā prognoze balstās galvenokārt uz DB.\n"
        "- **Korekcijas:** mājas priekšrocība, otrā spēle pēc kārtas, garš ceļš, play-off, H2H (ja pārbaude rāda, ka tā uzlabo), "
        "tiesneši – noraidījumiem.\n"
        "- **xG (paredzamie vārti):** ja kalibrēšana to izvēlas, komandu stiprums tiek rēķināts no vārtu un paredzamo vārtu sajaukuma "
        "(metienu vieta, leņķis, veids, atlēcieni), un vārtsarga kvalitāte – kā ielaistie vārti pret paredzamajiem (GSAx).\n"
        "- **Sākuma vārtsargs:** kad komanda paziņo vārtsargu (✓ apstiprināts, “gaidāms” – ļoti ticams; pārbaude ik 30 min vakarā), "
        "modelis izmanto viņu; līdz tam – ticamo vārtsargu pēc rotācijas (komandas pēdējās 10 spēles; otrajā spēlē pēc kārtas biežāk sāk otrs vārtsargs) "
        "un viņa glābšanas % vienādos sastāvos (pievilkts pie līgas vidējā) salīdzinājumā ar komandas parasto vārtsargu sajaukumu. "
        "Ietekmes stiprumu nosaka kalibrēšana.\n"
        "- **Neizšķirti:** neizšķirtu iespēja pamatlaikā tiek pielāgota šīs sezonas līdzšinējam līmenim (ja kalibrēšana to izvēlas); "
        "no tās izriet arī tirgus “Papildlaiks jā/nē”.\n"
        "- **Visi tirgi** ir no vienas pamatlaika rezultātu matricas (ar neizšķirtu korekciju; gaidāmo vārtu kopsumma piesardzīgi pievilkta "
        "pie līgas vidējā, ja pārbaude to rāda); “ar OT” – neizšķirta gadījumā pēc vēstures. "
        "Koeficients = 1 / varbūtība (taisnīgais, bez bukmeikera uzcenojuma).")
    if p.get("sastavs_savi") or p.get("sastavs_pret"):
        st.markdown(
            "- **Sastāvs:** gaidāmais sastāvs ir komandas iepriekšējās spēles sastāvs bez spēlētājiem, kurus ESPN atzīmējis kā OUT / IR "
            "(viņu vietā – aizvietotājs). Spēlētāja vērtība – viņa ierastais laiks laukumā (trenera vērtējums). Ja trūkst spēlētāju, kuri "
            "parasti spēlē daudz, komandas gaidāmie vārti samazinās un pretinieka – nedaudz palielinās; stiprumu nosaka pārbaude pret vēsturi.")
    if meta:
        mt, bz = meta.get("parbaude", {}), meta.get("baze", {})
        st.markdown(
            f"**Pārbaude pret vēsturi** ({str(meta.get('parbaudes_sezona'))[:4]}/{str(meta.get('parbaudes_sezona'))[6:]}, "
            f"{mt.get('speles', 0)} spēles, katra prognozēta tikai no datiem pirms tās): log loss 1X2 **{mt.get('logloss_1x2', float('nan')):.4f}** "
            f"(bāze no iepriekšējo sezonu biežumiem {bz.get('logloss_1x2', float('nan')):.4f}; mazāk = labāk), totāls 5.5 "
            f"**{mt.get('logloss_o55', float('nan')):.4f}** (bāze {bz.get('logloss_o55', float('nan')):.4f}); neizšķirti pamatlaikā "
            f"{mt.get('neizskirti_prog', 0):.1%} prognoze / {mt.get('neizskirti_fakt', 0):.1%} fakts; vidēji vārti "
            f"{mt.get('videji_varti_prog', 0):.2f} / {mt.get('videji_varti_fakt', 0):.2f}. "
            f"H2H korekcija: {'tiek lietota' if p.get('h2h_lietot') else 'netiek lietota (neuzlaboja prognozes)'}. Kalibrēts: {meta.get('izveidots', '')}.")
        kal = meta.get("kalibracija_1") or []
        if kal:
            rtabula(pd.DataFrame({"Mājinieku uzvara (prognoze)": [f"{k['no'] * 100:.0f}–{k['lidz'] * 100:.0f}%" for k in kal],
                                  "Spēles": [k["speles"] for k in kal], "Vidēji prognoze": [k["prognoze"] * 100 for k in kal],
                                  "Notika": [k["fakts"] * 100 for k in kal]}), hide_index=True, kartot=False,
                    column_config={"Vidēji prognoze": st.column_config.NumberColumn(format="%.0f"), "Notika": st.column_config.NumberColumn(format="%.0f")},
                    paskaidr={"Notika": "Cik % no šīm spēlēm mājinieki tiešām uzvarēja pamatlaikā – jo tuvāk prognozei, jo labāk kalibrēts modelis"})
    else:
        st.caption("Modelis vēl nav kalibrēts pret vēsturi (python modelis.py --kalibret), tiek lietoti noklusējuma iestatījumi.")


def _prognozu_dienas():
    """Nākamās spēļu dienas (NHL datums, kā kalendārā) ar vēl nesāktām spēlēm: [(datums, etiķete, spēles DataFrame)], līdz 3 dienām."""
    if KAL is None or KAL.empty:
        return []
    nak = KAL[KAL["sakums_lv"] > pd.Timestamp.now(tz=da.LV_TZ)].sort_values("sakums_lv")
    nak = nak[nak["majas_komanda"].isin(modelis.NHL_KOMANDAS_SARAKSTS) & nak["viesu_komanda"].isin(modelis.NHL_KOMANDAS_SARAKSTS)]
    if nak.empty:
        return []
    d_ = pd.to_datetime(nak["datums"], errors="coerce").dt.date if "datums" in nak.columns else nak["sakums_lv"].dt.date
    sodien = datetime.datetime.now(da.LV_TZ).date()
    out = []
    for dat in sorted(d_.dropna().unique())[:3]:
        g = nak[d_ == dat]
        if dat == sodien:
            et = T("Šovakar · {}", len(g))
        elif dat == sodien + timedelta(days=1):
            et = T("Rītvakar · {}", len(g))
        else:
            et = f"{i18n.datums(pd.Timestamp(dat), '%d.%m.')} · {len(g)}"
        out.append((str(dat), et, g))
    return out


# ============================================================================
# PROGNOZES → PICKS: likmes ar vērtību (picks.py) un vēsture "picks pret realitāti"
# ============================================================================
BK_NOS_PICKS = {"labakais": "labākais (ES)"}


def _bk_nos(bk):
    return BK_NOS_PICKS.get(bk) or BUKMEIKERU_NOS.get(bk, str(bk))


def picks_iestatijumi():
    """Lietotāja iestatījumi aktuālajiem picks (vēsturē vienmēr tiek lietoti standarta iestatījumi no picks.NOKLUSETIE
    un vēsturiskās pārbaudes faila). Min. EV un modeļa svars tiek mainīti tikai, ja lietotājs tos pārvieto."""
    n = picks.NOKLUSETIE
    mev0 = n["min_ev"] if not isinstance(n["min_ev"], dict) else float(n["min_ev"].get("ml", 0.04))
    w0 = float(n["modela_svars"].get("ml", 0.5))
    ml0 = max(n["max_likme"].values()) if isinstance(n["max_likme"], dict) else float(n["max_likme"])
    with st.expander("Algoritma iestatījumi (tikai šim skatam)", expanded=False):
        c1, c2, c3 = st.columns(3)
        min_ev = c1.slider("Min. EV %", 1.0, 15.0, round(mev0 * 100, 1), 0.5, key="pk_min_ev",
                           help="Likme tiek ieteikta tikai, ja sagaidāmā vērtība ir vismaz tik liela (p × koef − 1). "
                                "Ja nepārvieto – katram tirgum tiek lietots vēsturiskajā pārbaudē izvēlētais slieksnis")
        min_p = c2.slider("Min. varbūtība %", 5, 50, int(n["min_p"] * 100), 1, key="pk_min_p",
                          help="Izslēdz “brīnumus”: izvēles ar mazu modeļa varbūtību (liela dispersija)")
        max_nov = c3.slider("Max. atšķirība no tirgus (pp)", 4, 25, int(n["max_novirze"] * 100), 1, key="pk_nov",
                            help="Ja modelis ļoti nesaskan ar asāko tirgu (Pinnacle bez uzcenojuma), visticamāk modelis kaut ko nezina")
        c4, c5, c6 = st.columns(3)
        kd = c4.slider("Kelly daļa", 0.1, 1.0, n["kelly_dala"], 0.05, key="pk_kelly",
                       help="Daļa no pilnā Kelly (¼ = 0.25 – profesionāļu standarts, mazina svārstības un modeļa kļūdu ietekmi)")
        max_l = c5.slider("Max. likme % bankrola", 1.0, 5.0, round(ml0 * 100, 1), 0.5, key="pk_maxl",
                          help="Ja nepārvieto – katram tirgum tiek lietots vēsturiskās pārbaudes limits (novērošanas režīmā 2 %)")
        uz_sp = c6.slider("Max. picks vienā spēlē", 1, 3, int(n["max_uz_speli"]), 1, key="pk_uzsp",
                          help="1X2, ar OT un ±1.5 uz to pašu komandu ir korelētas likmes – parasti tikai viena katrā spēlē")
        c7, c8 = st.columns([1, 2])
        w_1x2 = c7.slider("Modeļa svars (uzvarētājs)", 0.0, 1.0, w0, 0.05, key="pk_w1x2",
                          help="1X2, uzvarētājs ar OT un ±1.5: lēmuma varbūtība = svars × modelis + (1 − svars) × tirgus. 1.0 = tikai modelis, "
                               "0.5 = puse modelis, puse tirgus. Ja nepārvieto – tiek lietots vēsturiskajā pārbaudē izvēlētais svars katram tirgum")
        tirgi = c8.multiselect("Tirgi", list(picks.TIRGU_NOS), default=list(n["tirgi"]), key="pk_tirgi",
                               format_func=lambda t: picks.TIRGU_NOS[t],
                               help="Noklusējumā – tirgi, kas vēsturiskajā pārbaudē bija pelnoši (ja pārbaude veikta)")
        vg_ = st.checkbox("Tikai ar paziņotiem sākuma vārtsargiem", value=bool(n.get("prasit_vartsargus", True)), key="pk_vg",
                          help="Pick tiek atlasīts tikai, kad abu komandu vārtsargi ir Confirmed / Expected (tā strādā arī vēsture)")
    cfg = {"min_p": min_p / 100, "max_novirze": max_nov / 100, "kelly_dala": kd,
           "max_uz_speli": uz_sp, "tirgi": tuple(tirgi), "prasit_vartsargus": vg_}
    if abs(max_l / 100 - ml0) > 1e-9:
        cfg["max_likme"] = max_l / 100
    if abs(min_ev / 100 - mev0) > 1e-9:
        cfg["min_ev"] = min_ev / 100
    if abs(w_1x2 - w0) > 1e-9:
        cfg["modela_svars"] = {**n["modela_svars"], "1x2": w_1x2, "ml": w_1x2, "pm": w_1x2}
    return cfg


def _vartsarga_txt(kom, vs, statuss):
    """'BOS: Jeremy Swayman ✓' – ticamākais sākuma vārtsargs un paziņojuma statuss."""
    vards = max(vs, key=lambda z: z[2])[1]
    zime = {"Confirmed": " ✓", "Expected": " " + i18n.T("(gaidāms)")}.get(statuss, " " + i18n.T("(nav paziņots)"))   # EN: (expected)
    return f"{kom}: {vards}{zime}"


def aktualie_kandidati(md, cfg):
    """Visas izvēles nākamajām spēlēm ar koeficientiem (pašreizējais modelis + pašreizējie koeficienti)."""
    k, meta = ielasit_koef(VERSIJA)
    if k is None or k.empty:
        return [], meta, 0
    k = k[k["sakums_lv"] > pd.Timestamp.now(tz=da.LV_TZ)]
    if k.empty:
        return [], meta, 0
    po_ids = set(KAL.loc[KAL.get("speles_tips", pd.Series("RS", index=KAL.index)).astype(str) == "PO", "game_id"]) if KAL is not None else set()
    visi = []
    for gid, x in k.groupby("game_id"):
        home, away, sak = x["majas"].iloc[0], x["viesi"].iloc[0], x["sakums_lv"].iloc[0]
        if home not in modelis.NHL_KOMANDAS_SARAKSTS or away not in modelis.NHL_KOMANDAS_SARAKSTS:
            continue
        try:
            pr, vs_h, st_h, vs_a, st_a = speles_prognoze(home, away, sak, int(gid in po_ids), md)
            spele = {"game_id": int(gid), "sakums_utc": str(x["sakums_utc"].iloc[0]), "majas": home, "viesi": away, "ticamiba": pr["ticamiba"],
                     "vartsargi": (st_h, st_a)}
            vtxt = " · ".join(_vartsarga_txt(kom, vs, s_) for kom, vs, s_ in ((away, vs_a, st_a), (home, vs_h, st_h)) if vs)
            visi += [dict(k_, vartsargi_txt=vtxt) for k_ in picks.kandidati(spele, picks.modela_varbutibas(pr, x), x, cfg)]
        except Exception:
            continue
    return visi, meta, k["game_id"].nunique()


def pick_karte_html(r, arh_atsl):
    e = _html.escape
    sak = pd.Timestamp(r["sakums_utc"]).tz_convert(da.LV_TZ)
    lin = None if pd.isna(r["linija"]) else r["linija"]
    saglabats = (int(r["game_id"]), r["tirgus"], str(r["iznakums"]), lin) in arh_atsl
    likme_v = r["likme_pct"] * picks.BANKROLLS
    p_t = "–" if pd.isna(r["p_tirgus"]) else f"{r['p_tirgus'] * 100:.0f}%"
    pin_t = "" if pd.isna(r["koef_pin"]) else f" · Pinnacle {r['koef_pin']:.2f}"
    vg_html = f'<div class="pc-s">Vārtsargi: {e(str(r["vartsargi_txt"]))}</div>' if r.get("vartsargi_txt") else ""
    w_ = r.get("modela_svars", 1.0)
    lem_t = ("Varbūtība, pēc kuras rēķināts EV un likme: " + ("tikai modelis" if w_ >= 1 else
             f"{w_ * 100:.0f}% modelis + {(1 - w_) * 100:.0f}% tirgus"))
    # EV zīmīte – vienā rindā ar spēles nosaukumu (agrāk absolūti augšējā labajā stūrī → šaurā kartītē pārklāja laiku)
    return (f'<div class="kpi pc"><div class="pc-h">'
            f'<div class="pc-t"><img src="{e(da.logo_url(r["viesi"]))}" alt="">{e(r["viesi"])} @ {e(r["majas"])}'
            f'<img src="{e(da.logo_url(r["majas"]))}" alt=""><span class="pc-d">{i18n.datums(sak, "%d.%m %H:%M")}</span></div>'
            f'<span class="pc-ev" title="Expected Value: p × (koef − 1) − (1 − p)">EV {r["ev"] * 100:+.1f}%</span></div>'
            f'<div class="pc-iz">{e(r["izvele"])}</div>'
            f'<div class="pc-k">{e(picks.TIRGU_NOS.get(r["tirgus"], r["tirgus"]))} · <b>{r["koef"]:.2f}</b> ({e(_bk_nos(r["bukmeikers"]))})'
            f'{pin_t}</div>'
            f'<div class="pc-r"><div title="Puasona modeļa varbūtība"><small>Modelis</small><b>{r["p_modelis"] * 100:.0f}%</b></div>'
            f'<div title="{e(lem_t)}"><small>Lēmums</small><b>{r["p_lemums"] * 100:.0f}%</b></div>'
            f'<div title="Tirgus taisnīgā varbūtība ({e(r["tirgus_avots"])} bez uzcenojuma)"><small>Tirgus</small><b>{p_t}</b></div>'
            f'<div title="¼ Kelly × ticamība, robežās 1–5 % bankrola"><small>Likme</small><b>{r["likme_pct"] * 100:.1f}%</b></div></div>'
            f'{vg_html}<div class="pc-s">Implied {r["implied"] * 100:.0f}% · ticamība: {e(str(r["ticamiba"]))} · Kelly (pilns) {r["kelly"] * 100:.1f}% · '
            f'{likme_v:.0f} no {picks.BANKROLLS:.0f} vien.'
            f'{" · ✓ saglabāts vēsturē" if saglabats else ""}</div></div>')


def picks_aktualie(md):
    cfg = picks_iestatijumi()
    if picks.PARBAUDE and not picks.NOKLUSETIE["tirgi"]:
        st.warning("Vēsturiskajā pārbaudē neviens tirgus nebija pelnošs – algoritms šobrīd picks neiesaka (skat. Vēsture → Vēsturiskā pārbaude).")
    visi, meta, n_sp = aktualie_kandidati(md, cfg)
    if not n_sp:
        st.info("Šobrīd nav nesāktu spēļu ar koeficientiem. Koeficienti tiek ielādēti 3× dienā (~09:00, ~16:30, ~23:00) 3 dienas uz priekšu.")
        return
    pk = picks.atlasit(visi, cfg)
    der = sum(1 for x in visi if x["der"])
    gaida_vg = sum(1 for x in visi if str(x.get("iemesls", "")).startswith("der, bet gaida"))
    kopa = float(pk["likme_pct"].sum()) if not pk.empty else 0.0
    ielade = ""
    if meta and meta.get("ielade"):
        try:
            ielade = f" · koeficienti: {pd.Timestamp(meta['ielade']).tz_convert(da.LV_TZ):%d.%m %H:%M}"
        except Exception:
            pass
    st.markdown('<div class="kpi-grid">' + "".join(
        f'<div class="kpi"><div class="kpi-l">{l}</div><div class="kpi-v">{v}</div><div class="kpi-s">{s_}</div></div>' for l, v, s_ in (
            ("Spēles ar koeficientiem", n_sp, f"novērtētas {len(visi)} izvēles{ielade}"),
            ("Ar pietiekamu vērtību", der, "izturēja visus filtrus" + (f" · vēl {gaida_vg} gaida vārtsargus" if gaida_vg else "")),
            ("Picks", len(pk), "pēc korelācijas filtra (spēlē)"),
            ("Kopējā likme", f"{kopa * 100:.1f}%", f"bankrola · {kopa * picks.BANKROLLS:.0f} no {picks.BANKROLLS:.0f} vien.")))
        + "</div>", unsafe_allow_html=True)
    arh = picks.ielasit_arhivu(str(da.DATU_MAPE / "picks_arhivs.csv"))
    arh_atsl = {(int(r.game_id), str(r.tirgus), str(r.iznakums), None if pd.isna(r.linija) else round(float(r.linija), 2)) for r in arh.itertuples()}
    if pk.empty:
        st.markdown('<div class="fk-liga">Šobrīd neviena izvēle neiztur filtrus – tas ir normāli: profesionāls spēlētājs liek likmes tikai tad, '
                    'kad ir vērtība. Iemeslus var redzēt zemāk.</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="pc-grid">' + "".join(pick_karte_html(r, arh_atsl) for _, r in pk.sort_values("sakums_utc").iterrows())
                    + "</div>", unsafe_allow_html=True)
    with st.expander(f"Visas novērtētās izvēles ({len(visi)}) un kāpēc tās netika izvēlētas"):
        if visi:
            d = pd.DataFrame(visi).sort_values("ev", ascending=False)
            atl = set(zip(pk["game_id"], pk["tirgus"], pk["iznakums"], pk["linija"].map(picks._lin))) if not pk.empty else set()
            d["Statuss"] = [("✓ pick" if (g_, t_, i_, picks._lin(l_)) in atl else ("der (cits pick šajā spēlē)" if d_ else iem))
                            for g_, t_, i_, l_, d_, iem in zip(d["game_id"], d["tirgus"], d["iznakums"], d["linija"], d["der"], d["iemesls"])]
            rtabula(pd.DataFrame({
                "Spēle": d["viesi"] + " @ " + d["majas"], "Izvēle": d["izvele"], "Koef.": d["koef"], "Bukmeikers": d["bukmeikers"].map(_bk_nos),
                "Modelis %": d["p_modelis"] * 100, "Lēmums %": d["p_lemums"] * 100, "Tirgus %": d["p_tirgus"] * 100, "EV %": d["ev"] * 100,
                "Statuss": d["Statuss"]}),
                hide_index=True, column_config={"Koef.": st.column_config.NumberColumn(format="%.2f"),
                                                **{k_: st.column_config.NumberColumn(format="%.1f") for k_ in ("Modelis %", "Lēmums %", "Tirgus %", "EV %")}},
                paskaidr={"Tirgus %": "Taisnīgā varbūtība no Pinnacle (vai vidējiem) koeficientiem bez uzcenojuma",
                          "Statuss": "✓ pick – ieteiktā likme; citādi – kāpēc izvēle netika ieteikta",
                          "Lēmums %": "Varbūtība, pēc kuras rēķināts EV: 1X2, ar OT un ±1.5 – modelis pievilkts pie tirgus (svars iestatījumos), totāliem – modelis",
                          "EV %": "Sagaidāmā vērtība ar labāko derīgo koeficientu: p × (koef − 1) − (1 − p), p – lēmuma varbūtība"})
    with st.expander("Kā tiek atlasīti picks"):
        n = picks.NOKLUSETIE
        ml_txt = f"{(max(n['max_likme'].values()) if isinstance(n['max_likme'], dict) else n['max_likme']) * 100:.0f}"
        ev_txt = (" / ".join(f"{T(picks.TIRGU_NOS.get(t_, t_))} {v_ * 100:.0f}%" for t_, v_ in n["min_ev"].items())
                  if isinstance(n["min_ev"], dict) else f"{n['min_ev'] * 100:.0f}%")
        st.markdown(
            "1. **Implied probability** = 1 / koeficients – ko paredz bukmeikers (ar uzcenojumu). **Tirgus taisnīgā varbūtība** – Pinnacle "
            "(asākais tirgus) koeficienti bez uzcenojuma; ja Pinnacle nav – vidējais.\n"
            "2. **Koeficients likmei** – labākais ES bukmeikeru koeficients, bet ne vairāk kā +10 % virs Pinnacle (lielāka atšķirība parasti ir novecojis koeficients).\n"
            "3. **Lēmuma varbūtība** p = svars × modelis + (1 − svars) × tirgus: uzvarētāja tirgiem (1X2, ar OT, ±1.5) svars "
            f"{n['modela_svars']['1x2']:g} (modelis sistemātiski vērtē autsaiderus augstāk par tirgu; visi trīs nāk no tā paša vārtu sadalījuma), "
            "totāliem – tikai modelis. "
            "**EV** = p × (koef − 1) − (1 − p).\n"
            f"4. **Filtri:** EV ≥ {ev_txt}, varbūtība ≥ {n['min_p'] * 100:.0f}%, koeficients ≤ {n['max_koef']:g}, "
            f"modelis nedrīkst atšķirties no tirgus vairāk par {n['max_novirze'] * 100:.0f} pp (tad visticamāk modelis kaut ko nezina – traumas, sastāvs) "
            "un tam jābūt optimistiskākam par taisnīgo tirgu.\n"
            "5. **Vārtsargi:** pick tiek atlasīts tikai, kad abu komandu sākuma vārtsargi ir paziņoti (Confirmed / Expected). "
            "Kad vārtsargi tiek paziņoti, darbplūsma ielādē jaunus koeficientus un picks tiek pārrēķināti.\n"
            "6. **Korelācija:** vienā spēlē tikai viena izvēle (ar lielāko EV).\n"
            f"7. **Likme:** Kelly f* = (p × koef − 1) / (koef − 1); tiek likts ¼ Kelly × ticamība (Augsta 1 / Vidēja 0.75 / Zema 0.5), "
            f"robežās {n['min_likme'] * 100:.0f}–{ml_txt}% bankrola (novērošanas režīmā esošam tirgum max {picks.NOVEROSANAS_MAX_LIKME * 100:.0f}%); vienā dienā kopā ne vairāk par {n['max_dienas_risks'] * 100:.0f}%.\n\n"
            "Vēsture tiek krāta automātiski (darbplūsma “NHL Odds”, 3× dienā) ar standarta iestatījumiem; iestatījumi augstāk maina tikai šo skatu.")
    st.caption("Picks ir matemātisks novērtējums, nevis garantija vai ieteikums likt likmes. Ticamus secinājumus par algoritmu var izdarīt tikai pēc "
               "vairākiem simtiem likmju (skat. Vēsture – īpaši CLV).")


@st.cache_data(show_spinner=False)
def picks_vesture_dati(versija):
    arh = picks.ielasit_arhivu(str(da.DATU_MAPE / "picks_arhivs.csv"))
    raw_ = globals().get("RAW_VISS")
    raw_ = RAW if raw_ is None else raw_
    return picks.rezultati(arh, raw_)


def _bankrola_svg(a):
    """Virtuālā bankrola līkne (Kelly likmes) pa izšķirtajām likmēm laika secībā.
    Uzejot ar peli (telefonā – pieskaroties) uz jebkuru vietu līknē, redzama attiecīgā likme un bankrols pēc tās."""
    x = a[a["rezultats"].isin(["W", "L", "P"])].sort_values(["sakums_utc", "game_id"])
    if len(x) < 2:
        return ""
    e = _html.escape
    B = picks.BANKROLLS
    y = np.concatenate([[B], B + x["pelna_bank"].cumsum().to_numpy()])
    n = len(y)
    lo, hi = min(y.min(), B), max(y.max(), B)
    pad = (hi - lo) * 0.08 or 1.0
    lo, hi = lo - pad, hi + pad
    w, h = 600, 130
    ypc = lambda v: (hi - v) / (hi - lo) * 100                                              # noqa: E731
    xs = [i / (n - 1) * w for i in range(n)]
    pts = " ".join(f"{xs[i]:.1f},{ypc(v) * h / 100:.1f}" for i, v in enumerate(y))
    y0 = ypc(B) * h / 100
    kr = "#16a34a" if y[-1] >= B else "#dc2626"
    svg = (f'<svg viewBox="0 0 {w} {h}" preserveAspectRatio="none" role="img" aria-label="Bankrola līkne">'
           f'<polygon points="0,{y0:.1f} {pts} {w},{y0:.1f}" fill="{kr}" fill-opacity=".08"/>'
           f'<line x1="0" y1="{y0:.1f}" x2="{w}" y2="{y0:.1f}" stroke="currentColor" stroke-opacity=".3" stroke-dasharray="4 4" vector-effect="non-scaling-stroke"/>'
           f'<polyline points="{pts}" fill="none" stroke="{kr}" stroke-width="2" stroke-linejoin="round" vector-effect="non-scaling-stroke"/></svg>')
    # ass: maksimums, sākuma bankrols, minimums (bez pārklāšanās)
    ass = [(y.max(), f"{y.max():.0f}"), (B, f"{B:.0f}"), (y.min(), f"{y.min():.0f}")]
    ylab, bij = "", []
    for v, t in ass:
        if all(abs(ypc(v) - p_) > 12 for p_ in bij):
            bij.append(ypc(v))
            ylab += f'<span class="bk-y" style="top:{ypc(v):.1f}%">{t}</span>'
    sak = pd.to_datetime(x["sakums_utc"], utc=True).dt.tz_convert(da.LV_TZ).to_list()
    rk = {"W": ("#16a34a", "Uzvara"), "L": ("#dc2626", "Zaudējums"), "P": ("#64748b", "Atgriezta")}
    solis = 100 / (n - 1)
    joslas = []
    for i in range(n):
        if i == 0:
            saturs = f'<div class="bk-h">SĀKUMS</div><div class="bk-b">Bankrols {B:.0f}</div>'
        else:
            r = x.iloc[i - 1]
            k_, rt = rk.get(r["rezultats"], ("#64748b", ""))
            gala = f' · {e(str(r["gala"]))}' if isinstance(r.get("gala"), str) and r["gala"] else ""
            saturs = (f'<div class="bk-h">#{i} · {sak[i - 1]:%d.%m %H:%M}</div>'
                      f'<div>{e(str(r["viesi"]))} @ {e(str(r["majas"]))}</div>'
                      f'<div><b>{e(str(r["izvele"]))}</b> @ {float(r["koef"]):.2f} · likme {float(r["likme_pct"]) * 100:.1f}%</div>'
                      f'<div><b style="color:{k_}">{rt}</b>{gala} · {float(r["pelna_bank"]):+.1f} vien.</div>'
                      f'<div class="bk-b">Bankrols {y[i]:.0f} <small style="opacity:.6;font-weight:600">({y[i] - B:+.0f})</small></div>')
        poz = "pa-k" if i < n * 0.2 else "pa-l" if i > n * 0.8 else ""
        kr_i = rk.get(x.iloc[i - 1]["rezultats"], (kr,))[0] if i else kr
        joslas.append(f'<div class="bk-s" tabindex="0" style="left:{i * solis - solis / 2:.3f}%;width:{solis:.3f}%;--bk-k:{kr_i}">'
                      f'<i></i><b style="top:{ypc(y[i]):.1f}%"></b><div class="bk-t {poz}">{saturs}</div></div>')
    return f'<div class="bk">{ylab}<div class="bk-g">{svg}{"".join(joslas)}</div></div>'


def picks_vesture():
    a = picks_vesture_dati(VERSIJA)
    if a is None or a.empty:
        st.info("Vēsture vēl ir tukša. Picks tiek saglabāti automātiski pēc katras koeficientu ielādes (3× dienā), un rezultāti "
                "tiem tiek pievienoti, tiklīdz spēle ir aizvadīta.")
        return
    with st.container(key="frinda_pkv"):
        tirgus_f = sledzis("Tirgus", list(picks.TIRGU_NOS), "Visi", key="pkv_t")
        stat_f = sledzis("Statuss", ["Izšķirti", "Gaida"], "Visi", key="pkv_s")
    x = a if tirgus_f == "Visi" else a[a["tirgus"] == tirgus_f]
    k = picks.kopsavilkums(x)
    e = _html.escape
    if k.get("likmes", 0):
        bank = picks.BANKROLLS + k["pelna_bank"]
        kartes = [
            ("Picks (izšķirti)", f"{k['likmes']}", f"{k['uzvaras']}-{k['zaud']}-{k['atgriezti']} (W-L-P) · gaida {k['gaida']}"),
            ("Trāpījumi", f"{k['uzvaras'] / max(1, k['uzvaras'] + k['zaud']) * 100:.0f}%", f"vidēji lēmuma varbūtība {k['vid_p'] * 100:.0f}% · koef. {k['vid_koef']:.2f}"),
            ("ROI (vienādas likmes)", f"{k['roi_vien'] * 100:+.1f}%", f"{k['pelna_vien']:+.2f} vien. · vidējais EV {k['vid_ev'] * 100:+.1f}%"),
            ("Bankrols (Kelly)", f"{bank:.0f}", f"no {picks.BANKROLLS:.0f} · {k['pelna_bank']:+.0f} vien. ({k['roi_bank'] * 100:+.1f}% no likmēm)"),
            ("CLV", "–" if pd.isna(k["clv"]) else f"{k['clv'] * 100:+.1f}%",
             "–" if pd.isna(k["clv_poz"]) else f"pozitīvs {k['clv_poz'] * 100:.0f}% picks · koef. pret tirgu pirms spēles"),
        ]
        st.markdown('<div class="kpi-grid">' + "".join(
            f'<div class="kpi"><div class="kpi-l">{e(l)}</div><div class="kpi-v">{e(v)}</div><div class="kpi-s">{e(s_)}</div></div>' for l, v, s_ in kartes)
            + "</div>" + _bankrola_svg(x), unsafe_allow_html=True)
        if k["likmes"] < 200:
            st.caption(f"Tikai {k['likmes']} izšķirtas likmes – ROI vēl ir ļoti nejaušs (svārstības ±{100 / max(1, k['likmes']) ** 0.5:.0f}%). "
                       "Ticamākais agrīnais rādītājs ir CLV: vai mūsu koeficients bija labāks par tirgus taisnīgo koeficientu tieši pirms spēles.")
    else:
        st.markdown(f'<div class="fk-liga">Izšķirtu picks vēl nav · gaida rezultātu: {k.get("gaida", 0)}</div>', unsafe_allow_html=True)
    # pa tirgiem
    iz = a[a["rezultats"].isin(["W", "L", "P"])]
    if not iz.empty and tirgus_f == "Visi" and iz["tirgus"].nunique() > 1:
        t = iz.groupby("tirgus").agg(n=("rezultats", "size"), w=("rezultats", lambda s_: (s_ == "W").sum()), roi=("pelna_vien", "mean"),
                                     ev=("ev", "mean"), clv=("clv", "mean"))
        rtabula(pd.DataFrame({"Tirgus": [picks.TIRGU_NOS.get(i, i) for i in t.index], "Picks": t["n"].to_numpy(),
                              "Uzvaras %": (t["w"] / t["n"] * 100).to_numpy(), "ROI %": (t["roi"] * 100).to_numpy(),
                              "Vid. EV %": (t["ev"] * 100).to_numpy(), "CLV %": (t["clv"] * 100).to_numpy()}),
                hide_index=True, kartot=False,
                column_config={k_: st.column_config.NumberColumn(format="%.1f") for k_ in ("Uzvaras %", "ROI %", "Vid. EV %", "CLV %")})
    # saraksts: jaunākās augšā
    y = x.copy()
    if stat_f == "Izšķirti":
        y = y[y["rezultats"].isin(["W", "L", "P"])]
    elif stat_f == "Gaida":
        y = y[y["rezultats"].isna()]
    if y.empty:
        st.info("Šajā atlasē picks nav.")
        return
    y = y.sort_values(["sakums_utc", "game_id"], ascending=False)
    sak = pd.to_datetime(y["sakums_utc"], utc=True).dt.tz_convert(da.LV_TZ)
    rez_html = {"W": '<span class="pr-w">W</span>', "L": '<span class="pr-l">L</span>', "P": '<span class="pr-p">P</span>'}

    def gala_html(gid, gala):
        if not gala:
            return HtmlSuna('<span class="fb"></span>–')
        return HtmlSuna(f'<span class="fb"></span><a href="{e(speles_saite(gid))}" target="_blank" rel="noopener">{e(gala)}</a>')
    tab = pd.DataFrame({
        "Datums": [i18n.datums(s_, "%d.%m %H:%M") for s_ in sak], "Spēle": (y["viesi"] + " @ " + y["majas"]).to_numpy(), "Izvēle": y["izvele"].to_numpy(),
        "Koef.": pd.to_numeric(y["koef"]).to_numpy(), "Modelis %": (y["p_modelis"] * 100).to_numpy(),
        "Lēmums %": (pd.to_numeric(y["p_lemums"], errors="coerce").fillna(y["p_modelis"]) * 100).to_numpy(), "EV %": (y["ev"] * 100).to_numpy(),
        "Likme %": (y["likme_pct"] * 100).to_numpy(),
        "Rezultāts": [HtmlSuna('<span class="fb"></span>' + rez_html.get(r_, "–")) if isinstance(r_, str) else HtmlSuna('<span class="fb"></span>gaida')
                      for r_ in y["rezultats"]],
        "Gala": [gala_html(g_, gl) for g_, gl in zip(y["game_id"], y["gala"])],
        "Peļņa (vien.)": y["pelna_bank"].to_numpy(), "CLV %": (y["clv"] * 100).to_numpy()})
    rtabula(tab, hide_index=True,
            column_config={"Koef.": st.column_config.NumberColumn(format="%.2f"), "Modelis %": st.column_config.NumberColumn(format="%.0f"),
                           "Lēmums %": st.column_config.NumberColumn(format="%.0f"), "EV %": st.column_config.NumberColumn(format="%+.1f"), "Likme %": st.column_config.NumberColumn(format="%.1f"),
                           "Peļņa (vien.)": st.column_config.NumberColumn(format="%+.1f"), "CLV %": st.column_config.NumberColumn(format="%+.1f")},
            paskaidr={"Izvēle": "Likme, ko algoritms atlasīja (saglabāta pirms spēles, vēlāk netiek mainīta)",
                      "Koef.": "Koeficients atlases brīdī (labākais derīgais ES bukmeikeru koeficients)",
                      "Lēmums %": "Varbūtība, pēc kuras tika rēķināts EV un likme (1X2, ar OT, ±1.5 – modelis pievilkts pie tirgus)",
                      "EV %": "Sagaidāmā vērtība atlases brīdī", "Likme %": "Bankrola daļa (¼ Kelly × ticamība, 1–5 %)",
                      "Rezultāts": "W – uzvara, L – zaudējums, P – naudas atgriešana; totāli un ±1.5 – pilnā spēle ar OT/SO, 1X2 – pamatlaiks",
                      "Gala": "Spēles gala rezultāts (mājinieki:viesi); saite uz protokolu",
                      "Peļņa (vien.)": f"Peļņa vienībās ar Kelly likmi (bankrols {picks.BANKROLLS:.0f})",
                      "CLV %": "Mūsu koeficients pret tirgus taisnīgo koeficientu pēdējā ielādē pirms spēles: + = pārspējām noslēguma līniju"})
    st.download_button("Lejupielādēt vēsturi (CSV)", data=a.to_csv(index=False).encode("utf-8"), file_name="nhl_picks_vesture.csv",
                       mime="text/csv", key="picks_csv")


def picks_parbaudes_bloks():
    """Vēsturiskās pārbaudes rezultāts (picks.py --parbaude → sezonas/vesture/picks_parametri.json)."""
    d = picks.PARBAUDE
    if not d:
        st.caption("Vēsturiskā pārbaude vēl nav veikta. Lokāli: `python vesturiskie_koef.py` (iepriekšējo sezonu koeficienti), tad "
                   "`python picks.py --parbaude` → `sezonas/vesture/picks_parametri.json` (augšupielādē GitHub). Līdz tam tiek lietoti "
                   "noklusējuma iestatījumi, kas nav pārbaudīti pret vēsturi.")
        return
    sez = lambda x: f"{str(x)[:4]}/{str(x)[6:]}"                                                    # noqa: E731
    st.markdown(f"Parametri izvēlēti uz **{', '.join(sez(x) for x in d.get('apmacibas_sezonas', []))}**, godīgi pārbaudīti uz "
                f"**{sez(d.get('parbaudes_sezona'))}** (katra spēle prognozēta tikai no datiem pirms tās). Koeficienti: {d.get('avots', '')}. "
                f"Izveidots: {d.get('izveidots', '')}.")
    if d.get("bez_nopludes"):
        st.caption(f"Bez noplūdes: modeļa iestatījumi – {d.get('modela_parametri')}; xG modelis – {d.get('xg_modelis')}. "
                   "Pārbaudes sezona netika izmantota ne parametru izvēlē, ne modeļa kalibrēšanā.")
    elif d.get("modela_parametri"):
        st.caption(f"⚠ Pārbaudes sezona var būt daļēji izmantota modeļa kalibrēšanā ({d.get('modela_parametri')}; xG – {d.get('xg_modelis')}).")
    rindas = []
    for t, x in (d.get("tirgi") or {}).items():
        a_, b_ = x.get("apmaciba") or {}, x.get("parbaude") or {}
        lim = x.get("limenis") or ("pilns" if x.get("iesl") else "izslēgts")
        statuss = {"pilns": "✓ ieslēgts", "novērošana": "◐ novērošana (max 2 % likme)"}.get(lim, f"izslēgts – {x.get('iemesls', '')}")
        k_ = x.get("kopa") or {}
        rindas.append({"Tirgus": picks.TIRGU_NOS.get(t, t), "Statuss": statuss,
                       "Modeļa svars": x.get("svars"), "Min. EV %": (x["min_ev"] * 100) if x.get("min_ev") is not None else None,
                       "Apmācība: likmes": a_.get("likmes"), "Apmācība: ROI %": a_["roi"] * 100 if a_.get("likmes") else None,
                       "Pārbaude: likmes": b_.get("likmes"), "Pārbaude: ROI %": b_["roi"] * 100 if b_.get("likmes") else None,
                       "± (1 SE) %": b_["se"] * 100 if b_.get("likmes") else None,
                       "Kopā: ROI %": k_["roi"] * 100 if k_.get("likmes") else None})
    if rindas:
        rtabula(pd.DataFrame(rindas), hide_index=True, kartot=False,
                column_config={k_: st.column_config.NumberColumn(format="%.1f") for k_ in ("Min. EV %", "Apmācība: ROI %", "Pārbaude: ROI %", "± (1 SE) %", "Kopā: ROI %")},
                paskaidr={"Modeļa svars": "Lēmuma varbūtība = svars × modelis + (1 − svars) × tirgus",
                          "Apmācība: ROI %": "Vienādas likmes ar noslēguma koeficientiem sezonās, uz kurām izvēlēti parametri",
                          "Pārbaude: ROI %": "Tas pats jaunākajā sezonā, kas parametru izvēlē netika izmantota (godīgais rezultāts)",
                          "± (1 SE) %": "Standartkļūda: ROI nejaušības robeža – ja ROI ir mazāks par to, rezultāts var būt nejaušs",
                          "Kopā: ROI %": "Visas sezonas kopā (informācijai; optimistisks, jo apmācības daļā iestatījumi izvēlēti kā labākie)",
                          "Statuss": "✓ ieslēgts – pelnošs abos posmos un pārbaudes sezonā ROI > 1 standartkļūda; ◐ novērošana – pelnošs abos posmos, bet vēl ne drošs, likmes max 2 %"})
    b = d.get("bankrols_parbaudes_sezona") or {}
    tirgi = (d.get("parametri") or {}).get("tirgi") or []
    if tirgi:
        st.caption(f"Pilns algoritms pārbaudes sezonā (1 pick spēlē, ¼ Kelly): bankrols {picks.BANKROLLS:.0f} → {b.get('bankrols', 0):.0f}, "
                   f"{b.get('likmes', 0)} likmes, lielākais kritums {b.get('max_kritums', 0) * 100:.0f}%. 1X2 pamatlaikā vēsturē nav "
                   "koeficientu – tas seko tirgum “Uzvarētājs (ar OT)”.")
    else:
        st.warning("Vēsturiskajā pārbaudē neviens tirgus nebija pelnošs pret noslēguma koeficientiem – Picks vēsturē netiek krāti. "
                   "Iestatījumos tirgus var ieslēgt skatam, bet ilgtermiņā tas nozīmē zaudējumu.")


def lapa_picks(md):
    if picks is None:
        st.info("Šai sadaļai vajag failu picks.py.")
        return
    with st.container(key="frinda_pks"):
        skats = izvele("Picks", ["Aktuālie", "Vēsture"], key="pk_skats")
    if skats == "Vēsture":
        picks_vesture()
        with st.expander("Vēsturiskā pārbaude (iepriekšējās sezonas)"):
            picks_parbaudes_bloks()
    else:
        picks_aktualie(md)


def speles_prognoze(home, away, sak, po, md):
    """Modeļa prognoze vienai nākamajai spēlei (ar atpūtu, ceļu un ticamajiem / paziņotajiem vārtsargiem): (pr, vs_h, st_h, vs_a, st_a)."""
    g, mod, (p, _), _, vr, vu = md
    fk = _speles_faktori(home, away, sak)
    vs_h = modelis.ticamie_vartsargi(vr, home, fk["b2b_h"], vu) if vr is not None else []
    vs_a = modelis.ticamie_vartsargi(vr, away, fk["b2b_a"], vu) if vr is not None else []
    svs = da.ielasit_sakuma_vartsargus()                           # paziņotie sākuma vārtsargi aizstāj rotāciju
    vs_h, st_h = modelis.apstiprinatie_vartsargi(vs_h, vr, home, *da.sakuma_vartsargs(svs, home, away, home, sak), vu)
    vs_a, st_a = modelis.apstiprinatie_vartsargi(vs_a, vr, away, *da.sakuma_vartsargs(svs, home, away, away, sak), vu)
    pr = modelis.prognoze(mod, g, home, away, p, po=po, vg_h=modelis.sagaidama_attieciba(vs_h),
                          vg_a=modelis.sagaidama_attieciba(vs_a), **fk)
    return pr, vs_h, st_h, vs_a, st_a


def lapa_prognozes():
    md = modela_dati(da.modela_versija())                # pārrēķina tikai, kad mainās spēles / vārtsargi / metieni / iestatījumi
    SADALAS = ["Spēles", "Picks", "Modelis pret tirgu"]
    dienas = _prognozu_dienas()
    with st.container(key="galva_prog"):
        st.markdown(lapas_galva("Modelis", "Prognozes", "Puasona modelis ar vārtsargiem, atpūtu, ceļu un sastāviem · "
                                "taisnīgais koeficients = 1 / varbūtība · pamatlaiks"), unsafe_allow_html=True)
        with st.container(key="gdala_prog"):
            sadala = _izv_vertiba("prog_sad2", SADALAS, "Spēles")
            if sadala == "Spēles" and dienas:
                etik = {d: et for d, et, _ in dienas}     # pogu redzamie nosaukumi (vērtība – datums)
                diena = izvele("", list(etik), key="prog_diena", etiketes=etik)
            else:
                diena = None
            izvele("", SADALAS, key="prog_sad2")
    if md[1] is None:
        st.info("Modelim vēl nav datu (ne šīs sezonas, ne DB).")
        return
    g, mod, (p, meta), rindas, vr, vu = md
    if sadala == "Picks":
        lapa_picks(md)
        return
    if sadala == "Modelis pret tirgu":
        with st.container(key="karte_mpt"):
            st.markdown(f'<div class="kg-v">{_html.escape(T("Modelis pret tirgu (reālās spēles)"))}</div>', unsafe_allow_html=True)
            modelis_pret_tirgu_bloks()
        return
    if KAL is None or KAL.empty:
        st.warning("Nav atrasts kalendārs (sezonas/nhl_kalendars.csv).")
        return
    if not dienas:
        st.info("Kalendārā šobrīd nav nākamo spēļu.")
        return
    speles = next((gg for d, _, gg in dienas if d == diena), dienas[0][2])

    # ---- prognozes izvēlētajai dienai (vajag jau KPI kartītēm) ----
    kartites, brid_kom, vg_apst, vg_kopa, starpibas = [], 0, 0, 0, []
    for _, r in speles.iterrows():
        home, away, sak = r["majas_komanda"], r["viesu_komanda"], r["sakums_lv"]
        po = int(str(r.get("speles_tips", "RS")) == "PO")
        pr, vs_h, st_h, vs_a, st_a = speles_prognoze(home, away, sak, po, md)
        vardi, ref_pr, liga_kopa = speles_tiesnesi(r["game_id"])
        tk = (ref_pr["kopa"] / liga_kopa) if (vardi and ref_pr is not None and liga_kopa and pd.notna(ref_pr["kopa"])) else 1.0
        nor = modelis.noraidijumi(rindas, home, away, p=p, tiesnesu_koef=tk, tips="PO" if po else "RS")
        tiesn_txt = ("Tiesneši: " + ", ".join(vardi)) if vardi else "tiesneši vēl nav paziņoti"
        tirg = _tirgus_dati(home, away, pr)
        kartites.append(prognozes_karte_html(home, away, sak, tiesn_txt, pr, nor, mod, [(away, vs_a, st_a), (home, vs_h, st_h)], tirg))
        sast = pr["faktori"].get("sastavs") or (1.0, 1.0, 0.0, 0.0, None, None)
        brid_kom += sum(1 for inf, sd in ((sast[4], sast[2]), (sast[5], sast[3])) if inf and inf.get("trukst") and sd <= -5)
        for vs, st_ in ((vs_h, st_h), (vs_a, st_a)):
            if vs:
                vg_kopa += 1
                vg_apst += int(st_ == "Confirmed")
        if tirg and tirg.get("ml"):
            for izn, kom_, pret in (("1", home, away), ("2", away, home)):
                starpibas.append(((pr["ar_ot"][izn] - tirg["ml"][izn]) * 100, kom_, pret, pr["ar_ot"][izn], tirg["ml"][izn]))

    # ---- KPI ----
    e = _html.escape
    prog_a, v_mpt = _mpt_dati(VERSIJA)
    kk = []
    if v_mpt and v_mpt.get("speles"):
        lg = v_mpt["logloss"]
        kk.append(kpi_kartite(T("Precizitāte šosezon"), f'<span class="s">{lg["modelis"]:.3f}</span>',
                              T("log loss 1X2 · tirgus {} · {} spēles", f'{lg["tirgus_rits"]:.3f}', v_mpt["speles"])))
    else:
        kk.append(kpi_kartite(T("Precizitāte šosezon"), '<span class="s">–</span>', T("arhīvs vēl krājas")))
    if starpibas:
        d, kom_, pret, pm_, pt_ = max(starpibas, key=lambda z: abs(z[0]))
        kk.append(kpi_kartite(T("Lielākā atšķirība no tirgus"), f'<span class="s">{e(kom_)}</span><span class="n">{e(T("pret {}", pret))}</span>',
                              T("ar OT: modelis {}% · tirgus {}% · {} pp", f"{pm_ * 100:.0f}", f"{pt_ * 100:.0f}", f"{d:+.0f}")))
    else:
        kk.append(kpi_kartite(T("Lielākā atšķirība no tirgus"), '<span class="s">–</span>', T("koeficientu šīm spēlēm vēl nav")))
    kk.append(kpi_kartite(T("Sastāva brīdinājumi"), f'<span class="s">{brid_kom}</span>',
                          T("komandām trūkst svarīgu spēlētāju") if brid_kom else T("svarīgi spēlētāji netrūkst")))
    kk.append(kpi_kartite(T("Apstiprināti vārtsargi"), f'<span class="s">{vg_apst} / {vg_kopa}</span>', T("pārbaude ik 30 min vakarā")))
    st.markdown(f'<div class="kk-r">{"".join(kk)}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="gk-r">{"".join(kartites)}</div>', unsafe_allow_html=True)
    st.caption("Prognozes ir matemātisks novērtējums no pieejamajiem datiem (pamatlaiks), nevis garantija.")
    with st.expander("Kā modelis strādā un cik tas precīzs", expanded=False):
        _modela_skaidrojums(p, meta)


# ============================================================================
# LAPA: LĪGAS PĀRSKATS
# ============================================================================
def _liga_pts_suna(v):
    """Punkti % līgas tabulā (kopš v1.1.60, kā maketā): ciāna josla un skaitlis aiz tās."""
    if v is None or pd.isna(v):
        return HtmlSuna('<span class="fb lpb">–</span>')
    return HtmlSuna(f'<span class="fb lpb"><span class="lpb-t"><i style="width:{max(0.0, min(100.0, float(v))):.0f}%"></i></span><b>{float(v):.0f}</b></span>')


def _liga_dif_suna(v):
    """Vārtu starpība ar zīmi: pozitīva – zaļa, negatīva – sarkana."""
    if v is None or pd.isna(v):
        return HtmlSuna('<span class="fb dif z">–</span>')
    v = int(round(float(v)))
    return HtmlSuna(f'<span class="fb dif {"p" if v > 0 else ("m" if v < 0 else "z")}">{v:+d}</span>' if v else '<span class="fb dif z">0</span>')


LIGA_PASK = {
    "Komanda": "Klikšķis uz komandas atver tās statistiku jaunā cilnē",
    "PTS": "Punkti: 2 par uzvaru (arī OT un SO), 1 par OT vai SO zaudējumu",
    "PTS %": "Punkti % – iegūtie punkti no iespējamajiem (2 punkti spēlē)",
    "GF/GP": "Gūtie vārti spēlē (pamatlaikā)",
    "GA/GP": "Ielaistie vārti spēlē (pamatlaikā)",
    "Starp.": "Vārtu starpība (pamatlaikā): gūtie mīnus ielaistie",
    "PP %": "Vairākuma realizācija: vairākumā gūtie vārti / vairākuma iespējas",
    "PK %": "Mazākuma nosargāšana: nosargātās reizes / pretinieka vairākuma iespējas",
    "Pēdējās 5": "Pēdējās 5 spēles (vecākā → jaunākā): W – win, L – loss, O – OT vai SO loss. Uzvedot peli – datums, pretinieks un rezultāts",
}


def lapa_parskats():
    """Līgas tabula (kopš v1.1.60 – kā maketā): galvā spēļu un laika posma izvēle, kartītē sezona un konference."""
    e = _html.escape
    MAK, LOG, KONF = ["Visas", "Mājās", "Izbraukumā"], ["Visa sezona", "Pēdējās 5", "Pēdējās 10"], ["Līga", "Austrumu", "Rietumu"]
    with st.container(key="galva_liga"):
        lapas_virsraksts("standings")
        with st.container(key="gdala_liga"):
            scope = izvele("", MAK, key="pk_sc", etiketes={"Visas": "Visas spēles", "Izbraukumā": "Viesos"})
            logs = izvele("", LOG, key="pk_lg", etiketes={"Visa sezona": "Sezona"})
    konf = _izv_vertiba("pk_konf", KONF, "Līga")
    res = da.kopsavilkums(DF, scope, LOGI[logs])
    if res is not None and not res.empty and konf != "Līga":
        res = res[[KOMANDU_DIVIZIJAS.get(k, ("", ""))[0] == konf for k in res.index]]
    sez = f"{SEZONA // 10000}/{str(SEZONA % 10000)[2:]}" if SEZONA else ""
    dalas = [T("{} komandas", 0 if res is None else len(res))]
    if LOGI[logs]:
        dalas.append(T("pēdējās {} spēles", LOGI[logs]))
    if scope != "Visas":
        dalas.append(T("tikai mājas spēles") if scope == "Mājās" else T("tikai izbraukuma spēles"))
    dalas.append(T("kārtots pēc punktiem"))
    with st.container(key="karte_liga"):
        with st.container(key="kgalva_liga"):
            st.markdown(f'<div class="kg-v">{e(T("{} regulārā sezona", sez))}</div><div class="kg-a">{e(" · ".join(dalas))}</div>',
                        unsafe_allow_html=True)
            kf = st.container(key="kfiltri_liga")
            with kf:
                izvele("", KONF, key="pk_konf", etiketes={"Austrumu": "Austrumi", "Rietumu": "Rietumi"})
        if res is None or res.empty:
            st.info("Nav datu šim skatam.")
            return
        t = res.sort_index().sort_values(["PTS", "GP", "W", "Starpiba", "G"], ascending=[False, True, False, False, False], kind="stable")
        forma = forma_bumbas(DF, 5)
        kom = list(t.index)
        n_ = lambda c: pd.to_numeric(t[c], errors="coerce").fillna(0).astype(int).values      # noqa: E731
        vis = pd.DataFrame({
            "#": range(1, len(t) + 1),
            "Komanda": [komandas_suna(k) for k in kom],
            "Sp.": n_("GP"), "W": n_("W"), "L": n_("L"), "OTL": n_("OTL"), "PTS": n_("PTS"),
            "PTS %": [_liga_pts_suna(v) for v in t["PTS_pct"]],
            "GF/GP": t["G_sp"].values, "GA/GP": t["Z_sp"].values,
            "Starp.": [_liga_dif_suna(v) for v in t["Starpiba"]],
            "PP %": t["PP_pct"].values, "PK %": t["PK_pct"].values,
            "Pēdējās 5": [forma.get(k, HtmlSuna('<span class="fb f5r"></span>')) for k in kom],
            "_pp": t["PTS_pct"].values, "_dif": t["Starpiba"].values,
        })
        vd = t[[c for c in ("GP", "W", "Starpiba", "PTS", "G", "PPG", "PPG_pret") if c in t.columns]].reset_index(drop=True)
        vien = {"PTS": [("GP", False), ("W", True), ("Starpiba", True)], "_pp": [("PTS", True), ("W", True)], "W": [("PTS", True)],
                "L": [("PTS", False)], "Sp.": [("PTS", True)], "GF/GP": [("Starpiba", True)], "GA/GP": [("Starpiba", False)],
                "_dif": [("G", True)], "PP %": [("PPG", True)], "PK %": [("PPG_pret", False)]}
        df_html(vis, config=cfg_ar_help(list(vis.columns), {"_pp": None, "_dif": None}, LIGA_PASK),
                formati={"GF/GP": "{:.2f}", "GA/GP": "{:.2f}", "PP %": "{:.1f}", "PK %": "{:.1f}"},
                kart_papildus={"_pp": "PTS %", "_dif": "Starp."}, kart_bez=("#",), pielip_kol=2,
                vienadiem=vien, vienadiem_dati=vd, kart_vieta=kf)
    st.caption("W = win (arī OT win un SO win), L = loss, OTL = OT loss vai SO loss. "
               "Visi statistikas rādītāji (vārti, vairākums, mazākums) ir pamatlaika, bez papildlaika un pēcspēles metieniem. "
               "Win, loss un punkti ir oficiālie rezultāti. Metieni un noraidījumi – lapās Statistika → xG un Noraidījumi.")


# ============================================================================
# LAPA: SALĪDZINĀT KOMANDAS
# ============================================================================
SALIDZ_METRIKAS = [      # (nosaukums, paskaidrojums uzejot ar peli, kolonna, kam labāk ("augsts"/"zems"/"neitrals"), zīmes aiz komata)
    ("Rezultativitāte", [
        ("Vārti spēlē", "Vidēji spēlē (pamatlaikā)", "G_sp", "augsts", 2),
        ("Ielaisti spēlē", "Vidēji spēlē (pamatlaikā)", "Z_sp", "zems", 2),
        ("Over 6.5", "% – spēļu daļa, kurās abu komandu vārtu summa pamatlaikā ir lielāka par 6.5", "Over65", "neitrals", 0),
        ("Over 5.5", "% – spēļu daļa, kurās abu komandu vārtu summa pamatlaikā ir lielāka par 5.5", "Over55", "neitrals", 0),
    ]),
    ("Metieni", [
        ("Metieni vārtos spēlē", "Vidēji spēlē (pamatlaikā)", "SOG_sp", "augsts", 1),
        ("Pretinieka metieni spēlē", "Vidēji spēlē (pamatlaikā)", "SA_sp", "zems", 1),
    ]),
    ("Vairākums un noraidījumi", [
        ("Vairākums PP", "% – kopā izvēlētajās spēlēs: vairākumā gūtie vārti / vairākuma iespējas", "PP_pct", "augsts", 1),
        ("Mazākums PK", "% – kopā izvēlētajās spēlēs: mazākumā nosargātās reizes", "PK_pct", "augsts", 1),
        ("Noraidījumi spēlē", "Vidēji spēlē (saņemtie, pamatlaikā)", "PEN_sp", "zems", 1),
        ("Izcīnītie noraidījumi spēlē", "Vidēji spēlē (pretinieka noraidījumi)", "DRAW_sp", "augsts", 1),
    ]),
    ("Gūtie vārti pa periodiem", [
        ("1. periods", "Vidēji spēlē", "G_p1", "augsts", 2),
        ("2. periods", "Vidēji spēlē", "G_p2", "augsts", 2),
        ("3. periods", "Vidēji spēlē", "G_p3", "augsts", 2),
    ]),
    ("Ielaistie vārti pa periodiem", [
        ("1. periods", "Vidēji spēlē", "Z_p1", "zems", 2),
        ("2. periods", "Vidēji spēlē", "Z_p2", "zems", 2),
        ("3. periods", "Vidēji spēlē", "Z_p3", "zems", 2),
    ]),
]
SL_LOGI = {"Pēdējās 5": 5, "Pēdējās 10": 10}          # ja neviens nav izvēlēts: visas sezonas spēles
SL_H2H = "Savstarpējās"                                # tajā pašā pogu grupā: tikai šīs sezonas savstarpējās spēles
MAINA_IKONA = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAGAAAABgCAYAAADimHc4AAARZElEQVR42u1dW2wUR9b+TvWMPcYGzGJMsCFczIYFRjKEQEJEFEiUzUMIQshZEoGQolir/TdE0YpEechDnshKBK0REBI2InlA5AaBsNhAohUBJEIQIIPt/bmYcBEbLuYWj+fel7MPdPX29MzYY5ieHlhKank8Hk9XfV+dc6rOOXWa4G0jAML8qWX4ezWAMUKIR4QQY3VdH8XMNQDKAfzG8dmbACJEdElRlIuGYZwzDOM0gPMAujJ8tw8AAzDMn54B4NV9lQyg/xbATABPENE0AGMBVMl+MueGE5E1LAZwHcA5AEeZ+ScABwF0ZiBD94KIQhMgZ7tue+8JIpoH4PcA6gH4MgDtnKXZ+s0ZpMtJjAbgOIDvmfkfAH6yfUSxScV91YQ5ONlqhRDLiOgwETERsTlwNgFSTZIM2/t3ehnmd6nmdzMAlvclosNCiGUAah1EiPsBeHIAP5WI1hPRLRvoRp4B7w8hho2MW0S0HsBUBxF0r4Lvs72eQkRfEJFmA0K16V0vL0mGlAyNiL4AMCXLWO4JdSPFt4aI1hJRwjbjtQLN9DuRDM0mEQkiWgugJsO4irbZ1c0fieiqA3i+Ry47EVcB/DHLGItK10sxHUdEu23Aq0U643ORCNVGxG4A42wqiYoJfNmZPxDR9Xsc+N6IuA7gDxnG7am+BwBBRH+7R9XNnailv9nH7rW+H2JTOdp9Mut7NdQ2lTTEK7sgb/gwER03O5e8j4F3XklTGo4DeLjQJMgbTSKiTpu+5/+xS9qFTgCTCkWCvMHviKjrfxh8JwldAH7nNgnCpnbOeAW+EIIVRXH6j4qBhDM2dSTcAJ8AVBJRu1crHSfoRUSCXCG1A6jM5InNxyZLENH3Xsx8O9CzZ8/mxYsXc1VVVbGRICXhexP8vG3WfKYvvckcbLLQ4AshGACvWrWKdV1nZuYTJ07wpEmTLLVULKsjc4nalC8nnjQoDSb4qlfgr1mzhpmZo9Eod3d3MzPz+vXrGQArilJUhtnEquFujbIAQIFA4GEiulVAf31W8Ht6ejgajXI4HGZd13nr1q3FJgFWvIGIbgUCgYfvxh4opur5Z6GNrh381atXMzNzOBzmWCzGsViMw+EwMzNv2bKFiajYVkV2o/zPO5UCBQCEEI2FVj2ZZr4dfDsBmzdvzrpMFUJ4TYpqjqWxvyTIwEM1Ed0opOrJBXw7Ac3NzTxixAgePXo0V1ZWZlRFkgwPVdEN3E6vyRjQoSyzXyeidcz8f6Y4uR6Sk6kkzIzVq1fjjTfeQCQSgaIoWT+fSCTQ09MDIQR6enpw7do1XLx4EceOHcO+fftw4sQJdHd3W58nIhhGQRMeNAA+IvqImf8sse3T8Pr9/slElCjU7JczXwjBa9eutQyuc+Y7r3g8zqqqsqqq1vJUtlgsxqdPn+aVK1fy9OnTU1RUAVWTlIKE3++fnItBloZ3cyE3XFJFvPfeezmDL69oNMrRaJQjkQhHIhEOh8PW/0tSYrEYb9++nWfPnp2imgq8QducyRaQA3zD9HIeZ+a8bqd7Uz3MjGHDhuHw4cOora1FMpmEEHd/a8MwYBgGfD4fAoEANE3Dxo0b8e677+Ly5ctQFAW6rhdCFRlExMxcD+D/TVz1TE4jJqK/MLMkozAxTVOfh0IhKIqScwqitBlZ9akQ8Plum69IJAJVVfHqq6/i4MGDmDt3LnRdhxDCnsroGgHMrBDRX+BIf1RskmAAGE5Efwfgtzng3I9rCoF4PI4bN26goaHBmrm5AKMoCgzDADNbP6XBdd6DiBCPx1FVVYWFCxdC13Xs378/L9KWgz8NRPQIgE8B9Mj3FJvPwhBC/AnAXFM8ChbhYWYIIdDR0YFffvkF8+bNs1RINhLkiiaRSCAQCKC0tBQlJSUoKSkBM0PTtJTVlZ0IVVVhGAaef/55DB06FDt37nSbBDKNcUAIcYWZD0rMJchsfuhDZn7I/L2gwWZmhqIoOHr0KC5cuID58+dnJcEwDJSVleHAgQNoaGjAl19+iW+//Rbnz59HOBxGVVUVKisr4fP5kEwm0yRCvk4mk5g1axYqKyuxe/furEvefA1R7q8A/N2uiuRdp5vLM0+D6j6fjwHw4sWLOZFIcCKR4EgkknEjtmPHjozfMX78eH7zzTe5vb2dmZmTyWTGDZ30KzEzL1u2rBCrI8PEeLode785K/7qhcezNxIWLVrEiUSC4/F4CgkStJaWFhZCsM/nY0VR0nxCFRUV/NZbb/H169ezLm+j0ai1p3j22Wfddu6pprv6ryYBfivBiIiOFVNOjyThpZde4ng8niIJdldEJsCkP0j+HgwGef/+/VldG5FIhHVd559//pmHDRvGGVLm8+2kO+ZM7KojIpnJ5ooKkl5L5+veLvmZhoYGjsVilirp6elhTdP4u+++63XGEpFF5IABA3jTpk1ZSejp6WFm5rVr17opBYaphlQAdXYDscSWWOVqSLG/A5MALliwgCORiBWUYWZuamrKSW/LvwsheiVBXjNmzHCTBM3EY4l9VfCRW64HCf6IESN4xYoV/MMPP/DOnTv5tddeyzm4Lkl48cUX+eTJk3zlyhVubm7m4cOH56wupA9owIABfODAgV7d3F999ZWbBEjXxEc2/Okw/ntYIa/gExHX1tZyR0cHO1tTU5PlhMvVX1RRUcGjRo26o/5ISQgGg3zjxg1OJBKWEbY7+EKhEAeDQbdI0E1sDksbUGXLaM6r/pcD/uCDD5iZ+ddff7UcZlKdPPXUUzkv/+xg3KmhlPd55513MkqBtAXvv/++W8tSeSzqOm6fAMUMIsq721mCM2jQIO7s7GRVVdOWkoZh8Ntvv92vgd7tCkX+/+DBg/nUqVOsaVpKv+SKqKOjg8vLy91KfTFMzGcIABPMHVpez8jK3WYwGMTIkSOhaVradp+IkEwm+71j7o+zLpvbo7u7G5988kma80/2ady4cZg4cWJGd0Yed8UThM/nG2t7M+8EPPPMM5Yr2OlESyaTOHToUJ9eTTfcHgDQ3NyMUCgEv99vvUdE0DQNZWVlePrpp90kAD6fb6zQdX2kG4OXob/6+vq0QRiGgdLSUrS1teH48eMFJ0D6lzo7O3HkyBGUlJSkhCplX6dOnepa35gZuq6PFMw83K0gi9/vx5gxY9IIkC7jtrY2xGKxfscA8uUC13UdHR0dWaV39OjRrsaRmXm4ADDIrUEOGTIEw4YNg67rGcX4yJEj8Lpl64NhGBg+fDgGDx7slhoCgEFCLoXyGXyRna2oqEBZWVnaDJJ/P3XqlOcEXLx4MQ1gOesrKiowcOBA1wI0AKqEm6HHQYMGZSVA13VrBVRo9WO/p6qq0DQt4wwnImvl5pIEGO6GgXrp9N0uJ/PZx1zAdauvrh6/D4VCiMfjaet/Gf2SEagCBMWzTg6/3591ESDjzK6uBXC7oFFe9wFyMOFwGLFYLCMBRISamhrPJWDChAlpM1xOkFAohFAo5FZ4EgCuCwAhtwZ38+ZNXLt2LesMe/zxxz0n4LHHHssqIV1dXRYBLqmgkDCLUeTdwBERVFXF+fPnsw4gGAxCCFHofE1rEVBaWopgMGj11ynB586ds1wXLvXjqlAU5d9u6GDZ6ba2tjQChBBIJpOYNm0a6urqXB1kb/q/vr4eU6ZMQSKRSLm/7Gtra6trNoqIoCjKv4WmaefyvQ+wD2LPnj2Ix+NWhpq8uaqqGDJkCF544YWCG2J5r5kzZ6K0tDQlPVHu4KPRKPbu3euW+rldvE7TzgkAp8y9gCsEtLe349KlSykOL/tmp7GxEeXl5Tlnwt3tctLeysvL08BlZvh8Ppw5cwanT592kwADwCkB4CyAW+abeV0JKYqC7u5u7NixIy0RVgiBWCyGyZMno7Gx8Y7VkARe7iv68x0//vijRZqu6zAMA6qqQlEUbN26FdFo1A0/lUyCu2Vi715IUkawZsyYkTW1PJlM8tWrV3n8+PF3FQIcOXIkDxw4MOfvkKkr69atSwuVtre380MPPeRWekpaSNLVoLwMhu/YsaPXQPiePXs4EAikHFNCDpGtoUOH8jfffMNXrlzhzs5OXrBgQUogH31E7IQQvHTpUt63bx8fOnSIm5qauLa21s1D4GlBecDFtBQZapwzZw6rqpoWBLeT8Omnn+Z8gEL+ffny5SmpKolEgl9++eWcSHAS4vf7C1EGIT0tBS4nZskZ/dlnn2VNEZQkbNiwgUtKSiwAswEhv3Pbtm2saRr39PRwOBy2UhlfeeWVnCXBTrbLR14zJma5npoo1dCIESP4woULaYFwJwm7du2ybAKynHSUv2/evDlFtUUiESupd+HChf2ShAKcHcuYmliQ5FwJ2Ny5c60MiUzqSKaFXLp0iZcuXcplZWVps1VRFPb5fCyE4C1btqTZlkgkYuWTLlq0qN/qyMUrY3JuwdLTpaj3dRgvHA6zqqrMzNza2spLly7lurq6jN/59ddfZzTudkm4E5uAAqan29VQK1zMkLaXFfjwww8t4DJJgj13n5m5q6uLW1paePny5Txv3jyeNWsWT548mXfv3s3MnFGlSUlIJpOWOvKwsIdUP63IUPLSZ26Olrl9RsC+tpYkyGOmmaRBZtIlk8mUtbqqqtzd3c3hcJjj8XjWRFtJgt0we3RyXpYuWGbH3H5ECcx8loj+BKDUDf+Qc/fa0tICZsacOXPg9/vTnGL2sKBhGEgmk1YI0TAMlJSUQAjR605VujwURcH8+fPR1taGkydP9vl/Lvj/BRFFmLkRQERibj8UpQDoIaI6AI+aOzbXXJQS2L1796K1tRWzZs1CdXW1dYAuGxHytGN/0kXsyVaTJk3Cpk2brLNjBWo6AIWINgL4Av89k50GMDFzk5m36Kp/WIb7FEVBc3MzZs6ciQ0bNsDv96O8vBymt7BXkPsDoN0DGwgECh2PFkSkM3OTU6sIB0sCwL8AbDNfa65PDV2Hoii4fPkyGhsb8dxzz2H79u1gZlRUVCAQCFhkSIeZdLz1B0TDMOD3+7Fx40Zcu3atkCpIM7HcZmJrnZLPFqQveLEOOErVAOBp06bxypUrubOzk+PxeIoB1jSNk8mktevtq56E3Ft8/PHHha4l1GexjqIpV2N3U9tn9+DBgxEMBjFnzhzU19dj9OjRqK6uRllZGfx+P0pLS3t1Geu6jvLycqxbtw6vv/56SlmcAs3+fpWrkVLgScEm9HLSEbbjStXV1VxXV8cTJ07kvXv3smEYvRZ2sh+886BUTa8Fm7I1z0qWZVNN2Zxkfbm516xZk5eDHXex7u93ybIUErwo2pfLRk76glpaWlIIsO+gV69e7cXMz0vRPssge1W2Mlfn3q5du1jXdculUQTg561spZ25hmIpY+Ak4PPPP2dm5u7ubisos2rVKq/Az2vh1hQ/kVeli/si4NFHH+WzZ89aRTlWrFjhJfh5L10sl6qeFu/uK4BSU1PDS5Ys4SeffNIrg+tq8W7LHsDj8vW5RLE88nS6Wr7e6bbw9AEOvcUZvHIzowAPcHAa5QePMPHgESZOEh48xMeDh/g4SXjwGCsPHmPlJOHBg9w8fMDng0cZFsEjbh88zLMI2oPH2RZJe/BA5yJoDx5pXiTN7oiaQkRfEJHmWEfrRQC8bt/HEJFGRF8AmJJlLPdUI4fITiWi9UR0yyYRho0Mo0AzXbfbJnPG3yKi9QCmOtQN4T5owkFErZkGeTiD51LLMyF2wDVnZI2IDpvpgrUO4EWhZmihiSBHZsATRDQPwO8B1APwZchYkET01W/nZ1JTQG5nRGgAjgP4npn/AeAnB/CSNNyPBDhVkzPx67cAZpqkTAMwFrfrGRGQeyqJLWOOcbsWxjlmPmqCfRBAZwZ7pSPPdfOKmQDnLCVkzsKrBjBGCPGIEGKsruujmLkGQDmA3zg+exNAhIguKYpy0TCMc4ZhnAZwHkBXlkUCZ5Cugrb/ACpG4ME7R0cnAAAAAElFTkSuQmCC"


def _sk(v, dec):
    """Skaitlis bez liekiem punktiem un nullēm: 3.00 → 3, 5.50 → 5.5, 26.0 → 26."""
    s = f"{v:.{dec}f}"
    return s.rstrip("0").rstrip(".") if "." in s else s


def tip_html(teksts, paskaidrojums):
    """Teksts ar paskaidrojumu, kas parādās, uzejot ar peli (vai pieskaroties)."""
    e = _html.escape
    return f'<span class="tip" tabindex="0">{e(str(teksts))}<span class="bubble">{e(paskaidrojums)}</span></span>'


def sl_rinda_html(nos, paskaidr, a, b, labak, dec):
    """Viena rinda: vērtība | nosaukums (paskaidrojums uzejot ar peli) | vērtība, un ciāna / violeta josla (kopš v1.1.64, kā Rezultātos). Labākais cipars treknrakstā."""
    if a is None or b is None or pd.isna(a) or pd.isna(b):
        fa = "–" if a is None or pd.isna(a) else _sk(a, dec)
        fb = "–" if b is None or pd.isna(b) else _sk(b, dec)
        sa, wa, wb = 50.0, False, False
    else:
        fa, fb = _sk(a, dec), _sk(b, dec)
        kopa = abs(a) + abs(b)
        sa = 50.0 if kopa == 0 else abs(a) / kopa * 100
        wa, wb = ((a > b, b > a) if labak == "augsts" else (a < b, b < a) if labak == "zems" else (False, False))
    return (f'<div class="cmp-row"><div class="cmp-top"><span class="cmp-v l{" win" if wa else ""}">{fa}</span>'
            f'<span class="cmp-lab">{tip_html(nos, paskaidr)}</span><span class="cmp-v r{" win" if wb else ""}">{fb}</span></div>'
            f'<div class="cmp-bar"><i class="a" style="width:{sa:.1f}%"></i><i class="b" style="width:{100 - sa:.1f}%"></i></div></div>')


def sl_komanda_html(kods, kl, gp_kopa, gp_skata, majas_puse):
    """Logo, komandas krāsa (zem logo, tā platumā) un nosaukums; nospēlēto spēļu skaits mājiniekiem pirms nosaukuma, viesiem aiz tā."""
    sk = tip_html(f"(GP. {gp_kopa})", f"Nospēlētās spēles kopā: {gp_kopa}" + (f" · šajā skatā: {gp_skata}" if gp_skata is not None and gp_skata != gp_kopa else ""))
    nos = _html.escape(da.pilns_nosaukums(kods))
    href = _html.escape(iekseja_saite("team", team=kods))
    return (f'<div class="cmp-col"><a class="cmp-logo-a" href="{href}" target="_blank" rel="noopener" title="Atvērt komandas statistiku">'
            f'<img class="cmp-logo" src="{_html.escape(da.logo_url(kods))}" alt="{_html.escape(kods)}"></a>'
            f'<div class="cmp-krasa {kl}"></div><div class="cmp-nos">{nos}</div><div class="cmp-gp">{sk}</div></div>')


SAKUMI = {}           # game_id -> sākuma laiks (Rīga), aizpildās pirmajā izsaukumā
REZ_NOZIME = {"W": "win", "L": "loss", "OTW": "OT win", "SOW": "SO win", "OTL": "OT loss", "SOL": "SO loss"}
REZ_KRASA = {"W": "rw", "OTW": "rwo", "SOW": "rwo", "L": "rl", "OTL": "rlo", "SOL": "rlo"}   # CSS: zaļš, sarkans, 30 % oranžs + zaļš/sarkans
REZ_BURTS = {"W": "W", "OTW": "W", "SOW": "W", "L": "L", "OTL": "L", "SOL": "L"}          # kvadrātā tikai W vai L


def rez_kods(rez, beigas):
    """Spēles iznākums: W, L, OTW, SOW, OTL, SOL (pēc oficiālā rezultāta un tā, kā spēle beidzās)."""
    b = str(beigas).upper()
    if rez == "W":
        return {"OT": "OTW", "SO": "SOW"}.get(b, "W")
    if rez == "OTL":
        return "SOL" if b == "SO" else "OTL"
    return "L" if rez == "L" else ""


def dt_html(ts, datums=None):
    """Datums ar laiku: datorā 02.10(05:00), telefonā laiks precīzi centrēts zem datuma."""
    if ts is not None and pd.notna(ts):
        return f'<span class="dt"><span class="dt-d">{i18n.datums(ts, "%d.%m")}</span><span class="dt-t">({ts:%H:%M})</span></span>'
    return f'<span class="dt"><span class="dt-d">{i18n.datums(pd.Timestamp(datums), "%d.%m")}</span></span>' if datums is not None else ""


def rez_zime(u, kl="l5u"):
    """W / L / OTW / SOW / OTL / SOL zīme ar paskaidrojumu (uzvedot peli vai pieskaroties)."""
    if not u:
        return ""
    return f'<span class="{kl} {REZ_KRASA.get(u, "")}" data-tip="{REZ_NOZIME.get(u, "")}" title="{REZ_NOZIME.get(u, "")}" tabindex="0">{REZ_BURTS.get(u, "")}</span>'


def sl_h2h_speles(kreisa, laba, df=None):
    """Savstarpējās spēles (kreisās komandas rindas pret labo), jaunākā augšā. Pēc noklusējuma – šī sezona (pašreizējā RS/PO atlase)."""
    df = DF if df is None else df
    if df is None or df.empty:
        return pd.DataFrame(columns=DF.columns)
    return df[(df["komanda"] == kreisa) & (df["pretinieks"] == laba)].sort_values(["datums", "game_id"], ascending=False)


def sl_db_rindas():
    """DB (iepriekšējo sezonu) komandu rindas ar to pašu RS/PO atlasi kā pašreizējā skatā; None, ja vēstures nav."""
    _, df_db = ielasit_db_visu(VERSIJA)
    if df_db is None or df_db.empty:
        return None
    return df_db if SEZ_DALA is None else df_db[df_db["tips"] == SEZ_DALA]


def sez_nos(s):
    s = str(int(s))
    return f"{s[:4]}/{s[6:]}"


SL_H2H_APJOMI = {"sezona": "Šī sezona", "visas": "Visas sezonas"}


def sl_kopsavilkums_no(sub_df):
    """Kopsavilkums tikai no dotajām spēlēm (abām komandām), ar Over 5.5, tāpat kā sl_kopsavilkums."""
    k = da.kopsavilkums(sub_df, "Visas", None)
    if not k.empty and "Over55" not in k.columns:
        k["Over55"] = (sub_df["tot_reg_goals"] > 5.5).groupby(sub_df["komanda"]).mean() * 100
    return k


def sl_nakama_savstarpeja(kreisa, laba):
    """Nākamā savstarpējā spēle no kalendāra: (sākums, mājinieki) vai None."""
    if KAL is None or KAL.empty:
        return None
    x = KAL[(((KAL["majas_komanda"] == kreisa) & (KAL["viesu_komanda"] == laba)) | ((KAL["majas_komanda"] == laba) & (KAL["viesu_komanda"] == kreisa)))
            & (KAL["sakums_lv"] > pd.Timestamp.now(tz=da.LV_TZ))].sort_values("sakums_lv")
    return (x.iloc[0]["sakums_lv"], x.iloc[0]["majas_komanda"]) if not x.empty else None


def _nakama_txt(nak):
    if not nak:
        return ""
    pils = T(lokacijas.LOKACIJAS.get(nak[1], {}).get("pilseta", nak[1])) if lokacijas is not None else nak[1]
    return f"nākamā spēle {nak[0]:%d.%m(%H:%M)} · {pils}"


def _serijas_txt(kreisa, laba, x):
    w = int((x["rez"] == "W").sum())
    ot = int(x["beigas"].astype(str).str.upper().isin(["OT", "SO"]).sum())
    return (f'<b>{_html.escape(kreisa)} {w}–{len(x) - w} {_html.escape(laba)}</b>{f" ({ot} OT/SO)" if ot else ""} · '
            f'vārti {int(x["g_tot"].sum())}:{int(x["z_tot"].sum())}')


def sl_h2h_kopsavilkums_html(kreisa, laba, sezona_r, visas_r, filtretas, apjoms):
    """
    Sērija (oficiālais rezultāts ar OT/SO) šajā sezonā un, ja izvēlētas visas sezonas, arī kopā; nākamā savstarpējā spēle;
    brīdinājums par mazo izlasi (un par sastāvu maiņu starp sezonām).
    """
    e = _html.escape
    nak = _nakama_txt(sl_nakama_savstarpeja(kreisa, laba))
    rindas = [f"Šī sezona: {_serijas_txt(kreisa, laba, sezona_r)}" if not sezona_r.empty else "Šī sezona: vēl nav spēlējušas"]
    if apjoms == "visas" and not visas_r.empty:
        sez = sorted(visas_r["sezona"].dropna().astype(int).unique())
        diap = sez_nos(sez[0]) if sez[0] == sez[-1] else f"{sez_nos(sez[0])}–{sez_nos(sez[-1])}"
        rindas.append(f"Visas sezonas ({diap}): {_serijas_txt(kreisa, laba, visas_r)}")
    n = len(filtretas)
    if not n:
        piez = "Ar šo vietas izvēli savstarpējo spēļu nav – izvēlies otru komandu mājās vai noņem izvēli."
    else:
        piez = (f"Statistika pēc {n} savstarpēj{'ās spēles' if n == 1 else 'ām spēlēm'} – izlase ir maza, procenti un vidējie ir mazāk droši nekā sezonas dati."
                + (" Iepriekšējās sezonās komandu sastāvi bija citādi." if apjoms == "visas" else ""))
    return ('<div class="h2h-sum">' + "".join(f'<div class="h2h-ser">{r}</div>' for r in rindas)
            + (f'<div class="h2h-ser h2h-nak">{e(nak)}</div>' if nak else "")
            + f'<div class="h2h-piez">{e(piez)}</div></div>')


def sl_h2h_saraksts_html(kreisa, rindas):
    """Viens kopīgs savstarpējo spēļu saraksts: datums, mājinieki – viesi, rezultāts (saite uz protokolu), W/L no kreisās komandas skatpunkta."""
    e = _html.escape
    global SAKUMI
    if not SAKUMI and "sakums_lv" in RAW.columns:
        SAKUMI = dict(zip(RAW["game_id"], RAW["sakums_lv"]))
    raw_db, _ = ielasit_db_visu(VERSIJA)
    sak_db = dict(zip(raw_db["game_id"], raw_db["sakums_lv"])) if raw_db is not None and "sakums_lv" in raw_db.columns else {}
    sez_tagad = globals().get("SEZONA")
    rn, pedeja_sez = "", None
    for r in rindas.itertuples():
        sez = int(r.sezona) if pd.notna(getattr(r, "sezona", None)) else sez_tagad
        if sez != pedeja_sez:                              # sezonas atdalītājs
            rn += f'<div class="h2h-sez">{sez_nos(sez)}{" · šī sezona" if sez == sez_tagad else ""}</div>'
            pedeja_sez = sez
        maj, vie = (kreisa, r.pretinieks) if r.majas == 1 else (r.pretinieks, kreisa)
        gm, gv = (int(r.g_tot), int(r.z_tot)) if r.majas == 1 else (int(r.z_tot), int(r.g_tot))
        bg = da.beigu_etikete(r.beigas)
        tagad = sez == sez_tagad
        saite = speles_saite(r.game_id) if tagad else f"https://www.nhl.com/gamecenter/{int(r.game_id)}"   # vēsturei – NHL protokols
        rn += (f'<div class="ks-r h2h-r"><span class="ks-d">{dt_html(SAKUMI.get(r.game_id) if tagad else sak_db.get(r.game_id), r.datums)}</span>'
               f'<span class="ks-o h2h-k"><img src="{e(da.logo_url(maj))}" alt="">{e(maj)}<span class="ks-v">–</span>'
               f'<img src="{e(da.logo_url(vie))}" alt="">{e(vie)}</span>'
               f'<a class="ks-s" href="{e(saite)}" target="_blank" rel="noopener">{gm}:{gv}{(" " + bg) if bg else ""}</a>'
               f'<span class="ks-z">{rez_zime(rez_kods(r.rez, r.beigas))}</span></div>')
    virsr = "Savstarpējās spēles" + (" (play-off)" if SEZ_DALA == da.TIPS_PO else "")
    return (f'<div class="h2h-l"><div class="l5h">{virsr}</div>'
            f'<div class="ks">{rn or "<div class=ks-r>Ar šādu atlasi spēļu nav</div>"}</div></div>')


def sl_pedejas5_html(kods, puse):
    """Komandas pēdējās 5 spēles (jaunākā augšā). Rezultāts ir saite uz spēles protokolu sadaļā Rezultāti (jaunā cilnē)."""
    g = DF[DF["komanda"] == kods].sort_values(["datums", "game_id"]).tail(5).iloc[::-1]
    global SAKUMI
    if not SAKUMI and "sakums_lv" in RAW.columns:
        SAKUMI = dict(zip(RAW["game_id"], RAW["sakums_lv"]))
    rindas = ""
    for r in g.itertuples():
        bg = da.beigu_etikete(r.beigas)
        rez = f"{int(r.g_tot)}:{int(r.z_tot)}" + (f" {bg}" if bg else "")
        u = rez_kods(r.rez, r.beigas)
        rindas += (f'<div class="l5r"><span class="l5d">{dt_html(SAKUMI.get(r.game_id), r.datums)}</span>'
                   f'<span class="l5v">{"vs" if r.majas == 1 else "@"}</span>'
                   f'<img class="l5lg" src="{_html.escape(da.logo_url(r.pretinieks))}" alt="{_html.escape(r.pretinieks)}" title="{_html.escape(da.pilns_nosaukums(r.pretinieks))}">'
                   f'<a class="l5s" href="{_html.escape(speles_saite(r.game_id))}" target="_blank" rel="noopener noreferrer">{rez}</a>'
                   f'<span class="l5z">{rez_zime(u)}</span></div>')
    return f'<div class="l5c {puse}"><div class="l5h">Pēdējās 5 spēles</div>{rindas or "<div class=l5r>Nav spēļu</div>"}</div>'


def _sl_salidzinat(a, b):
    # noklusējums jaunam salīdzinājumam: mājiniekiem mājas spēles, viesiem izbraukuma spēles, visa sezona
    st.session_state.update(sl_a=a, sl_b=b, sl_rezims="salidzinajums", sl_vh="Mājās", sl_va="Izbraukumā", sl_logs=None, sl_h2h_vieta=None,
                            sl_h2h_apjoms=None)


def _sl_citas():
    st.session_state["sl_rezims"] = "izvele"


CMP_PELD_SKRIPTS = """
<script>
(function () {
  var w = window.parent, d = w.document;
  var vecais = w.__cmpPeld; if (vecais) { try { vecais.stop(); } catch (e) {} }      // iepriekšējā kadra klausītāji tiek noņemti
  var raf = 0;
  function noteikt() {
    raf = 0;
    var fl = d.querySelectorAll('.cmp-float'); if (!fl.length) return;
    var logo = d.querySelector('.st-key-cmp_head .cmp-logo') || d.querySelector('.cmp-head .cmp-logo');
    var josla = d.querySelector('.st-key-topbar'), augsa = 8;
    if (josla) {                                   // ja augšējā josla ir "pielipusi" ekrāna augšā, logo novieto zem tās
      var jr = josla.getBoundingClientRect();
      if (/^(sticky|fixed)$/.test(getComputedStyle(josla).position) && jr.top >= -1 && jr.top < 40 && jr.bottom > 0) augsa = Math.max(augsa, jr.bottom + 8);
    }
    var redzams = true;
    if (logo) { var r = logo.getBoundingClientRect(); redzams = r.bottom > augsa + 2; }   // redzama kaut daļa no virsraksta logo
    fl.forEach(function (f) { f.style.setProperty('--cf-top', augsa + 'px'); f.classList.toggle('on', !redzams); });
  }
  function plan() { if (!raf) raf = w.requestAnimationFrame(noteikt); }
  function tikski() {                       // taimeri "kopš iepriekšējās spēles": skaitās uz priekšu līdz spēles sākumam
    d.querySelectorAll('.tk[data-no]').forEach(function (el) {
      var rinda = el.closest('.cel-taim');
      if (Date.now() < +el.dataset.no) { if (rinda) rinda.style.display = 'none'; return; }
      if (rinda && rinda.style.display === 'none') rinda.style.display = '';
      var s = Math.max(0, Math.floor((Math.min(Date.now(), +el.dataset.lidz) - (+el.dataset.no)) / 1000));
      el.classList.toggle('stop', Date.now() >= +el.dataset.lidz);          // spēle sākusies: taimeris apstājas un vairs nepulsē
      var p = function (n) { return (n < 10 ? '0' : '') + n; };
      el.textContent = p(Math.floor(s / 3600)) + ':' + p(Math.floor(s % 3600 / 60)) + ':' + p(s % 60);
    });
  }
  var tid = w.setInterval(tikski, 1000); tikski();
  d.addEventListener('scroll', plan, true);
  w.addEventListener('resize', plan);
  var mo = new w.MutationObserver(plan); mo.observe(d.body, { childList: true, subtree: true });
  w.__cmpPeld = { stop: function () { w.clearInterval(tid); d.removeEventListener('scroll', plan, true); w.removeEventListener('resize', plan); mo.disconnect();
    d.querySelectorAll('.cmp-float.on').forEach(function (f) { f.classList.remove('on'); }); } };
  window.addEventListener('pagehide', function () { try { if (w.__cmpPeld) w.__cmpPeld.stop(); } catch (e) {} });
  plan();
})();
</script>
"""


def sl_peldosie_html(home, away):
    """Mazie logo, kas parādās ekrāna augšā virs attiecīgās puses, kad virsraksta logo ir aizritināti prom (ar komandas krāsu zem logo)."""
    e = _html.escape
    k = lambda kods, kl: (f'<div class="cf-k"><span class="cf-c"><img src="{e(da.logo_url(kods))}" alt="{e(kods)}" title="{e(da.pilns_nosaukums(kods))}">'   # noqa: E731
                          f'<i class="{kl}"></i></span></div>')
    return f'<div class="cmp-float" aria-hidden="true">{k(home, "a")}{k(away, "b")}</div>'


SPELES_ILGUMS_APTUVENI_H = 2.5   # taimerim: iepriekšējās spēles aptuvenās beigas = sākums + 2,5 h
MAJAS_PEC_DIENAM = 3      # ja kopš pēdējās spēles pagājušas tik dienas vai vairāk, ceļš tiek skaitīts no komandas mājām


def _cel_laiks(h):
    """Ceļojuma laiks tekstā: ~1 h 50 min / ~45 min."""
    if not h or h <= 0:
        return ""
    m = int(round(h * 60 / 5.0)) * 5
    return f"~{m // 60} h {m % 60:02d} min" if m >= 60 else f"~{m} min"


def _cel_pilseta(k):
    return T(lokacijas.LOKACIJAS.get(k, {}).get("pilseta", k)) if lokacijas is not None else k


def komandas_speles_pirms(kods, lidz):
    """Komandas spēles pirms brīža `lidz`: aizvadītās (dati) un kalendārā plānotās. Atgriež [(sākums, mājinieki, game_id)] laika secībā."""
    rindas = {}
    raw_ = globals().get("RAW_VISS")                       # ceļojumam vienmēr visas spēles (RS un PO), neatkarīgi no atlases
    raw_ = RAW if raw_ is None else raw_
    if raw_ is not None and not raw_.empty and "sakums_lv" in raw_.columns:
        x = raw_[((raw_["home_team"] == kods) | (raw_["away_team"] == kods)) & (raw_["sakums_lv"] < lidz)]
        for r in x.itertuples():
            rindas[r.game_id] = (r.sakums_lv, r.home_team, r.game_id)
    if KAL is not None and not KAL.empty:
        x = KAL[((KAL["majas_komanda"] == kods) | (KAL["viesu_komanda"] == kods)) & (KAL["sakums_lv"] < lidz)]
        for r in x.itertuples():
            rindas.setdefault(r.game_id, (r.sakums_lv, r.majas_komanda, r.game_id))
    return sorted((v for v in rindas.values() if pd.notna(v[0])), key=lambda v: v[0])


def _et_datums(ts):
    return pd.Timestamp(ts).tz_convert("America/New_York").date()


def sl_celojums_html(kreisa, laba):
    """
    Ceļojuma faktors salīdzinājumā (virs pēdējām 5 spēlēm).
    - Ja šīs komandas savā starpā spēlē tuvāko 2 dienu laikā: katrai komandai, cik jāceļo no pēdējās spēles vietas uz spēles vietu,
      ar kādu transportu un cik ilgi, atpūta un laika joslas; kritiski apstākļi tiek izcelti.
    - Citādi: attālums starp pilsētām, iespējamais pārvietošanās veids un laiks.
    """
    if lokacijas is None or kreisa not in lokacijas.LOKACIJAS or laba not in lokacijas.LOKACIJAS:
        return ""
    e = _html.escape
    sod = da.sodien_lv()
    spele = None
    if KAL is not None and not KAL.empty:
        d = KAL["datums_lv"].dt.date
        x = KAL[(d >= sod - timedelta(days=1)) & (d <= sod + timedelta(days=2)) & (KAL["sakums_lv"] > pd.Timestamp.now(tz=da.LV_TZ) - pd.Timedelta(hours=2))
                & (((KAL["majas_komanda"] == kreisa) & (KAL["viesu_komanda"] == laba)) | ((KAL["majas_komanda"] == laba) & (KAL["viesu_komanda"] == kreisa)))]
        if not x.empty:
            spele = x.sort_values("sakums_lv").iloc[0]
    if spele is None:                                      # nav savstarpējas spēles tuvākajās 2 dienās: tikai attālums starp pilsētām
        c = lokacijas.celojums(kreisa, laba)
        ikona = "🚌 autobuss" if c["veids"] == "autobuss" else "✈️ lidojums"
        tz = c["laika_joslu_starpiba_h"]
        tz_t = f" · laika joslu starpība {abs(tz):g} h" if tz else ""
        return (f'<div class="cel"><div class="cel-h">CEĻOJUMS</div>'
                f'<div class="cel-one"><div class="cel-km">{int(c["km"]):,} km</div>'.replace(",", " ")
                + f'<div class="cel-t">{e(_cel_pilseta(kreisa))} ↔ {e(_cel_pilseta(laba))} · {ikona} {_cel_laiks(c["laiks_h"])}{tz_t}</div>'
                f'<div class="cel-piez">Savstarpējas spēles tuvāko 2 dienu kalendārā nav</div></div></div>')
    majas, viesi = spele["majas_komanda"], spele["viesu_komanda"]
    sak = spele["sakums_lv"] if pd.notna(spele["sakums_lv"]) else pd.Timestamp(spele["datums_lv"]).tz_localize(da.LV_TZ) + pd.Timedelta(hours=2)
    f = lokacijas.speles_faktori(DF, majas, viesi, sak)

    def kolonna(kods, puse):
        # iepriekšējā spēle: aizvadītā vai jau kalendārā ieplānotā (piem., spēle iepriekšējā vakarā, kas vēl nav notikusi)
        sak_ts = pd.Timestamp(sak)
        pirms = komandas_speles_pirms(kods, sak_ts)
        iepr = pirms[-1] if pirms else None
        iepr_vieta = iepr[1] if iepr else None
        dienas = (_et_datums(sak_ts) - _et_datums(iepr[0])).days if iepr else None
        b2b = dienas == 1
        st_h = (sak_ts - pd.Timestamp(iepr[0])).total_seconds() / 3600 if iepr else None
        sp7 = sum(1 for s_ in pirms if (sak_ts - pd.Timestamp(s_[0])).total_seconds() <= 7 * 86400)
        fk = {"iepriekspeja_vieta": iepr_vieta}
        # sākumpunkts: pēdējās spēles pilsēta; ja kopš tās pagājušas 3+ dienas (vai spēles nav), komanda ceļo no mājām
        no_majam = not iepr_vieta or (dienas is not None and dienas >= MAJAS_PEC_DIENAM)
        no = kods if no_majam else iepr_vieta
        km = int(round(lokacijas.attalums_km(no, majas)))
        laiks = lokacijas.celojuma_laiks_h(km)
        tz = lokacijas.laika_joslu_starpiba_h(no, majas, pd.Timestamp(sak).to_pydatetime())
        krit, brid = [], []
        if b2b and km > 0:
            krit.append(f"otrā spēle pēc kārtas un ceļš {km:,} km".replace(",", " "))
        elif b2b:
            brid.append("otrā spēle pēc kārtas")
        if km >= 1500 and st_h is not None and st_h < 48 and not b2b:
            krit.append("garš ceļš īsā laikā")
        if tz and abs(tz) >= 2:
            brid.append(f"laika joslu maiņa {abs(tz):g} h")
        if sp7 >= 3:
            brid.append(f"{sp7 + 1}. spēle 7 dienās")
        if km == 0:
            galv, apaksa = "Nav jāceļo", ("mājās" if no_majam else "pēdējā spēle šeit pat")
        else:
            ikona = "🚌" if km <= lokacijas.AUTOBUSA_LIMITS_KM else "✈️"
            galv, apaksa = f"{km:,} km".replace(",", " "), (f"{ikona} {_cel_laiks(laiks)} · {e(_cel_pilseta(no))} → {e(_cel_pilseta(majas))}"
                                                             + (" (no mājām)" if no_majam and fk.get("iepriekspeja_vieta") else ""))
        atp = ("spēle otro dienu pēc kārtas" if b2b else (f"atpūta {dienas - 1} d." if dienas else "pirmā spēle"))
        tz_t = f" · laika josla {'+' if tz > 0 else '−'}{abs(tz):g} h" if tz else ""
        cls = "krit" if krit else ("brid" if brid else "")
        pared = ""
        if iepr and b2b and pd.Timestamp(iepr[0]) > pd.Timestamp.now(tz=da.LV_TZ):    # iepriekšējā spēle vēl tikai paredzēta
            gm, gv = iepr[1], None
            if KAL is not None and not KAL.empty:
                rr_ = KAL[KAL["game_id"] == iepr[2]]
                if not rr_.empty:
                    gv = rr_.iloc[0]["viesu_komanda"]
            pret_ = gv if gm == kods else gm
            pared = (f'<div class="cel-pared">Paredzēta spēle {pd.Timestamp(iepr[0]).tz_convert(da.LV_TZ):%d.%m(%H:%M)} · '
                     f'{"vs" if gm == kods else "@"} {e(da.pilns_nosaukums(pret_)) if pret_ else ""} ({e(_cel_pilseta(gm))})</div>')
        nozime = pared + (f'<div class="cel-b krit">Kritiski: {e("; ".join(krit))}</div>' if krit else
                  (f'<div class="cel-b brid">Jāņem vērā: {e("; ".join(brid))}</div>' if brid else ""))
        loma = "mājās" if kods == majas else "viesos"
        taim = ""
        if b2b and iepr:                                   # otrā spēle pēc kārtas: dzīvs laiks kopš iepriekšējās spēles aptuvenām beigām līdz šīs spēles sākumam
            if True:
                beigas_ = pd.Timestamp(iepr[0]) + pd.Timedelta(hours=SPELES_ILGUMS_APTUVENI_H)       # aptuvenas beigas = sākums + 2,5 h
                no_ms, lidz_ms = int(beigas_.timestamp() * 1000), int(pd.Timestamp(sak).timestamp() * 1000)
                pag = max(0, min(int(datetime.datetime.now(datetime.timezone.utc).timestamp() * 1000), lidz_ms) - no_ms) // 1000
                apst = " stop" if int(datetime.datetime.now(datetime.timezone.utc).timestamp() * 1000) >= lidz_ms else ""
                tagad_ms = int(datetime.datetime.now(datetime.timezone.utc).timestamp() * 1000)
                slept = ' style="display:none"' if tagad_ms < no_ms else ""          # taimeris parādās tikai tad, kad iepriekšējā spēle (aptuveni) beigusies
                taim = (f'<div class="cel-taim"{slept}>Kopš iepriekšējās spēles beigām (~) <b class="tk{apst}" data-no="{no_ms}" data-lidz="{lidz_ms}">'
                        f'{pag // 3600:02d}:{pag % 3600 // 60:02d}:{pag % 60:02d}</b></div>')
        return (f'<div class="cel-c {puse} {cls}"><div class="cel-k">{e(kods)} · {loma}</div><div class="cel-km">{galv}</div>'
                f'<div class="cel-t">{apaksa}</div><div class="cel-t">{atp}{tz_t}</div>{nozime}{taim}</div>')

    sak_t = pd.Timestamp(sak).tz_convert(da.LV_TZ) if pd.Timestamp(sak).tzinfo else pd.Timestamp(sak)
    return (f'<div class="cel"><div class="cel-h">CEĻOJUMS</div>'
            f'<div class="cel-sub">Spēle {sak_t:%d.%m.} plkst. {sak_t:%H:%M} · {e(_cel_pilseta(majas))} ({e(majas)} mājās)</div>'
            f'<div class="cel-row">{kolonna(kreisa, "l")}{kolonna(laba, "r")}</div></div>')


def sl_kopsavilkums(scope, n):
    """Komandu kopsavilkums salīdzinājumam. Over 5.5 tiek aprēķināts šeit, ja datu_apstrade.py vēl ir vecā versija bez tā."""
    k = da.kopsavilkums(DF, scope, n)
    if not k.empty and "Over55" not in k.columns:
        sub_ = da.filtret(DF, scope, n)
        k["Over55"] = (sub_["tot_reg_goals"] > 5.5).groupby(sub_["komanda"]).mean() * 100
    return k


def _sl_tog(atslega, v):          # pārslēdzējs: klikšķis ieslēdz, atkārtots klikšķis uz tā paša izslēdz (tad - visas spēles)
    st.session_state[atslega] = None if st.session_state.get(atslega) == v else v


def lapa_salidzinat():
    lapas_virsraksts("compare")
    qa, qb = st.query_params.get("a"), st.query_params.get("b")    # vecās saites: ?a=DET&b=WPG; kopš v1.1.69 – ?teams=DET-WPG
    qt = str(st.query_params.get("teams") or "")
    if qt.count("-") == 1:
        qa, qb = qt.split("-")
    if qa in da.KOMANDAS and qb in da.KOMANDAS and qa != qb and st.session_state.get("sl_qp_apstradats") != (qa, qb):
        st.session_state["sl_qp_apstradats"] = (qa, qb)
        _sl_salidzinat(qa, qb)
    kodi = sorted(da.KOMANDAS, key=lambda k: da.KOMANDAS[k])
    if "sl_a" not in st.session_state:                       # noklusējums: pirmā kalendāra spēle, kas vēl nav sākusies (mājinieki kreisajā pusē)
        nak = None
        if KAL is not None and not KAL.empty:
            nak = KAL[KAL["sakums_lv"] > pd.Timestamp.now(tz=da.LV_TZ)].sort_values("sakums_lv").head(1)
        if nak is not None and not nak.empty:
            st.session_state["sl_a"], st.session_state["sl_b"] = nak.iloc[0]["majas_komanda"], nak.iloc[0]["viesu_komanda"]
        else:
            st.session_state["sl_a"], st.session_state["sl_b"] = kodi[0], kodi[1]

    # 1) komandu izvēle: rullīši, "VS" un poga "Salīdzināt"
    if st.session_state.get("sl_rezims", "izvele") == "izvele":
        a0, b0 = st.session_state["sl_a"], st.session_state["sl_b"]
        if rulli is not None:
            komandas = [{"kods": k, "nos": da.pilns_nosaukums(k), "logo": da.logo_url(k)} for k in kodi]
            try:
                kom_a, kom_b = rulli.izvele(komandas, (a0, b0), key="sl_rulli", etiketes=(T("Mājas"), T("Viesi")))
            except TypeError:
                kom_a, kom_b = rulli.izvele(komandas, (a0, b0), key="sl_rulli")
        else:                                                # rezerves variants, ja rulli.py nav augšupielādēts
            c1, c2 = st.columns(2)
            kom_a = c1.selectbox("Pirmā komanda", kodi, index=kodi.index(a0), format_func=komandas_etikete, key="sl_sel_a")
            kom_b = c2.selectbox("Otrā komanda", kodi, index=kodi.index(b0), format_func=komandas_etikete, key="sl_sel_b")
        if kom_a == kom_b:
            st.caption("Izvēlies divas dažādas komandas.")
        for k_ in ("teams", "a", "b"):                      # izvēles skatā adresē komandu nav: /compare
            if k_ in st.query_params:
                del st.query_params[k_]
        with st.container(key="sl_poga_josla"):          # moderna tumša poga lapas vidū (nevis pa visu platumu)
            st.button("Salīdzināt", disabled=(kom_a == kom_b), on_click=_sl_salidzinat, args=(kom_a, kom_b), key="sl_poga")
        return

    # 2) salīdzinājums: rullīši pazūd; virsraksts [mājinieki] [VS + maiņas poga] [viesi], zem nosaukumiem katrai komandai Mājās/Izbraukumā
    home, away = st.session_state["sl_a"], st.session_state["sl_b"]
    st.session_state["sl_qp_apstradats"] = (home, away)               # adrese seko salīdzinājumam (arī pēc maiņas pogas)
    for k_ in ("a", "b"):
        if k_ in st.query_params:
            del st.query_params[k_]
    if st.query_params.get("teams") != f"{home}-{away}":
        st.query_params["teams"] = f"{home}-{away}"
    vh = st.session_state.setdefault("sl_vh", "Mājās")
    va = st.session_state.setdefault("sl_va", "Izbraukumā")
    logs = st.session_state.get("sl_logs")
    h2h_visas = sl_h2h_speles(home, away)                 # šīs sezonas savstarpējās spēles (kreisās komandas skatpunktā)
    df_db = sl_db_rindas()                                # iepriekšējās sezonas (tā pati RS/PO atlase)
    h2h_db = sl_h2h_speles(home, away, df_db) if df_db is not None else h2h_visas.iloc[0:0]
    n_t, n_db = len(h2h_visas), len(h2h_db)
    if logs == SL_H2H and n_t + n_db == 0:                # citam pārim varēja palikt ieslēgts
        st.session_state["sl_logs"] = logs = None
    h2h = logs == SL_H2H
    n = SL_LOGI.get(logs)
    kopa = da.kopsavilkums(DF, "Visas", None)
    apjoms = "sezona"
    if h2h:                                               # statistika tikai no savstarpējām spēlēm; vieta – viena kopīga izvēle
        hv = st.session_state.get("sl_h2h_vieta")
        if hv not in (home, away):
            hv = st.session_state["sl_h2h_vieta"] = None
        apjoms = st.session_state.get("sl_h2h_apjoms")
        if apjoms not in SL_H2H_APJOMI or (apjoms == "sezona" and n_t == 0) or (apjoms == "visas" and n_db == 0):
            apjoms = st.session_state["sl_h2h_apjoms"] = "sezona" if n_t else "visas"
        h2h_kopa = pd.concat([h2h_visas, h2h_db], ignore_index=True) if apjoms == "visas" else h2h_visas
        h2h_kopa = h2h_kopa.sort_values(["datums", "game_id"], ascending=False)
        h2h_rindas = h2h_kopa if hv is None else h2h_kopa[h2h_kopa["majas"] == (1 if hv == home else 0)]
        avots = pd.concat([x for x in (DF, df_db if apjoms == "visas" else None) if x is not None], ignore_index=True)
        kh = ka = sl_kopsavilkums_no(avots[avots["game_id"].isin(set(h2h_rindas["game_id"]))])
    else:
        kh, ka = sl_kopsavilkums(vh or "Visas", n), sl_kopsavilkums(va or "Visas", n)
    a = kh.loc[home] if home in kh.index else None
    b = ka.loc[away] if away in ka.index else None
    gp = lambda k: int(kopa.loc[k, "GP"]) if k in kopa.index else 0                    # noqa: E731

    with st.container(key="cmp_head"):
        with st.container(key="cmp_ch"):
            st.markdown(sl_komanda_html(home, "a", gp(home), int(a["GP"]) if a is not None else 0, True), unsafe_allow_html=True)
            if not h2h:                                   # savstarpējās spēlēs vieta ir viena kopīga izvēle (zemāk)
                with st.container(key="cmp_vh"):
                    for v in ("Mājās", "Izbraukumā"):
                        st.button(ETIKETES.get(v, v), key=f"slvh_{v}", type="primary" if v == vh else "secondary", on_click=_sl_tog, args=("sl_vh", v))
        with st.container(key="cmp_cm"):
            st.markdown('<div class="cmp-vs">VS</div>', unsafe_allow_html=True)
            with st.container(key="sl_maina"):
                st.markdown(f'<img class="maina-ik" src="{MAINA_IKONA}" alt="Salīdzināt citas komandas">', unsafe_allow_html=True)
                st.button("Salīdzināt citas komandas", key="sl_maina_poga", on_click=_sl_citas)
        with st.container(key="cmp_ca"):
            st.markdown(sl_komanda_html(away, "b", gp(away), int(b["GP"]) if b is not None else 0, False), unsafe_allow_html=True)
            if not h2h:
                with st.container(key="cmp_va"):
                    for v in ("Mājās", "Izbraukumā"):
                        st.button(ETIKETES.get(v, v), key=f"slva_{v}", type="primary" if v == va else "secondary", on_click=_sl_tog, args=("sl_va", v))
    kx_ = speles_koeficienti(home, away)                  # koeficienti nākamajai spēlei starp šīm komandām (ja ir)
    if kx_ is not None:
        st.markdown(koef_bloks_html(kx_, ielasit_koef(VERSIJA)[1]), unsafe_allow_html=True)
    with st.container(key="sl_per"):                       # pēdējās 5 / 10 / savstarpējās: vienlaikus ieslēgta viena; neviena = visa sezona
        for p in SL_LOGI:
            st.button(p, key=f"slp_{p}", type="primary" if p == logs else "secondary", on_click=_sl_tog, args=("sl_logs", p))
        nak_txt = _nakama_txt(sl_nakama_savstarpeja(home, away)) if n_t == 0 else ""
        nav_nevienas = n_t + n_db == 0
        st.button(f"{SL_H2H} ({n_t})" if not n_db else f"{SL_H2H} ({n_t} · kopā {n_t + n_db})", key="slp_h2h",
                  type="primary" if h2h else "secondary", disabled=nav_nevienas,
                  help=("Nav spēlējušas ne šosezon, ne iepriekšējās sezonās" + (f" · {nak_txt}" if nak_txt else "")) if nav_nevienas else
                       (f"Šosezon {n_t}, iepriekšējās sezonās {n_db} savstarpējās spēles" if n_db else None),
                  on_click=_sl_tog, args=("sl_logs", SL_H2H))
    if n_t == 0:
        st.markdown(f'<div class="h2h-nav">Savstarpējās: šosezon vēl nav spēlējušas{f" · {_html.escape(nak_txt)}" if nak_txt else ""}'
                    f'{f" · iepriekšējās sezonās {n_db} spēles" if n_db else ""}</div>', unsafe_allow_html=True)
    if h2h:
        with st.container(key="pgr_h2hv"):                # viena kopīga vietas izvēle: neviena = visas savstarpējās spēles
            for kods in (home, away):
                st.button(f"{kods} mājās", key=f"slh2h_{kods}", type="primary" if hv == kods else "secondary",
                          on_click=_sl_tog, args=("sl_h2h_vieta", kods))
        if n_db:
            with st.container(key="pgr_h2hsez"):          # šī sezona / visas sezonas (DB)
                for k_, nos_ in SL_H2H_APJOMI.items():
                    st.button(nos_, key=f"slh2hs_{k_}", type="primary" if apjoms == k_ else "secondary",
                              disabled=(k_ == "sezona" and n_t == 0),
                              on_click=lambda v_=k_: st.session_state.__setitem__("sl_h2h_apjoms", v_))

    rindas = sl_peldosie_html(home, away)
    if h2h:
        rindas += sl_h2h_kopsavilkums_html(home, away, h2h_visas, pd.concat([h2h_visas, h2h_db], ignore_index=True), h2h_rindas, apjoms)
    for grupa, metrikas in SALIDZ_METRIKAS:
        rindas += f'<div class="cmp-group">{_html.escape(T(grupa).upper())}</div>'
        for nos, pask, k, labak, dec in metrikas:
            rindas += sl_rinda_html(nos, pask, a.get(k) if a is not None else None, b.get(k) if b is not None else None, labak, dec)
    try:
        rindas += sl_celojums_html(home, away)              # ceļojuma faktors (virs pēdējām 5 spēlēm)
    except Exception:
        pass
    if h2h:                                               # savstarpējās: viens kopīgs saraksts (abām komandām tās ir tās pašas spēles)
        rindas += sl_h2h_saraksts_html(home, h2h_rindas)
    else:
        rindas += f'<div class="cmp-l5">{sl_pedejas5_html(home, "l")}{sl_pedejas5_html(away, "r")}</div>'
    st.markdown(f'<div class="cmp-wrap">{rindas}</div>', unsafe_allow_html=True)
    with st.container(key="cmp_skripts"):                 # peldošo logo skripts (neredzams; stabila vieta)
        try:
            import streamlit.components.v1 as components
            components.html(CMP_PELD_SKRIPTS, height=0)
        except Exception:
            pass


# ============================================================================
# LAPAS: PERIODI
# ============================================================================
def iekseja_saite(cels, **param):
    """Saite uz citu lietotnes sadaļu ar parametriem un īslaicīgu parakstu (jaunā cilnē nav jāievada parole)."""
    from urllib.parse import urlencode
    zet = saites_zetons()
    if zet:
        param["t"] = zet
    return f"/{cels}" + (f"?{urlencode(param)}" if param else "")


class HtmlSuna(str):
    """Gatavs HTML tabulas šūnai (df_html to neaizvieto ar escape)."""


HTML_ZIME = '<span class="fb">'      # pandas 3 pārvērš str apakšklases par parastu str, tāpēc HTML šūnas atpazīst arī pēc sākuma


def ir_html_suna(v):
    return isinstance(v, HtmlSuna) or (isinstance(v, str) and (v.startswith(HTML_ZIME) or v.startswith('<span class="fb ')))


def forma_bumbas(df, n=5):
    """
    Pēdējo n spēļu forma (vecākā → jaunākā; kopš v1.1.60 – burti kā maketā): W zaļš = win (arī OT / SO), L sarkans = loss,
    O dzeltens = OT loss / SO loss. Uzvedot (vai pieskaroties) burtam: datums, pretinieks, rezultāts un iznākums.
    """
    e = _html.escape
    sak = dict(zip(RAW["game_id"], RAW["sakums_lv"])) if "sakums_lv" in RAW.columns else {}
    out = {}
    for kom, g in df.sort_values(["datums", "game_id"]).groupby("komanda"):
        bumbas = ""
        for r in g.tail(n).itertuples():
            ot = str(r.beigas).upper() in ("OT", "SO")
            kl = "w" if r.rez == "W" else ("o" if r.rez == "OTL" or ot else "l")
            bg = da.beigu_etikete(r.beigas)
            s_ = sak.get(r.game_id)
            dat = f"{s_:%d.%m}" if s_ is not None and pd.notna(s_) else f"{pd.Timestamp(r.datums):%d.%m}"
            iz = REZ_NOZIME.get(rez_kods(r.rez, r.beigas), "")
            tip = f"{dat} · {'vs' if r.majas == 1 else '@'} {da.pilns_nosaukums(r.pretinieks)} {int(r.g_tot)}:{int(r.z_tot)}{(' ' + bg) if bg else ''} · {iz}"
            bumbas += f'<b class="f5 {kl}" data-tip="{e(tip)}" tabindex="0">{kl.upper()}</b>'
        out[kom] = HtmlSuna(f'<span class="fb f5r">{bumbas}</span>')
    return pd.Series(out)


def speles_saite(game_id):
    """Saite uz šīs spēles protokolu lietotnes sadaļā Rezultāti (atveras jaunā cilnē; saitē ir īslaicīgs paraksts, lai nebūtu jāievada parole)."""
    zet = saites_zetons()
    return f"/results?spele={int(game_id)}" + (f"&t={zet}" if zet else "")


def burbula_html(virsraksts, ieraksti):
    """Burbuļa saturs: virsraksts + rindas. ieraksti: [{'teksts', 'saite' (rezultāts), 'url', 'piez'}]."""
    e = _html.escape
    rindas = ""
    for it in ieraksti:
        if it.get("url"):
            saite = f' – <a href="{e(it["url"])}" target="_blank" rel="noopener noreferrer">{e(it["saite"])}</a>'
        else:
            saite = f' – {e(it["saite"])}' if it.get("saite") else ""
        piez = f' <span class="bpiez">{e(it["piez"])}</span>' if it.get("piez") else ""
        rindas += f'<span class="bl">{e(it["teksts"])}{saite}{piez}</span>'
    return f'<span class="bt">{e(virsraksts)}</span>{rindas}'


def spelu_burbuli(scope, n, rez_fn, virsraksts, komandas):
    """
    Katrai komandai burbulis ar pēdējām n spēlēm (jaunākā pirmā): 'vs Pretinieks – (komandas vārti:pretinieka vārti)', rezultāts ir
    pasvītrota saite uz spēles protokolu jaunā cilnē. rez_fn(rinda) atgriež (komandas, pretinieka) skaitļus.
    """
    sub_ = da.filtret(DF, scope, n).sort_values(["komanda", "datums", "game_id"], ascending=[True, False, False])
    out = {}
    for kods, g in sub_.groupby("komanda"):
        if kods not in komandas:
            continue
        ier = []
        for r in g.itertuples():
            x, y = rez_fn(r)
            ier.append({"teksts": f"vs {da.pilns_nosaukums(r.pretinieks)}", "saite": f"({fmt(x, '{:.0f}')}:{fmt(y, '{:.0f}')})",
                        "url": speles_saite(r.game_id)})
        out[kods] = burbula_html(virsraksts, ier)
    return out


def vietas_teksts(scope):
    return {"Mājās": " · mājās", "Izbraukumā": " · viesos"}.get(scope, "")


def _tips(spec):
    """(vārdnīca, type_config, tips) no Streamlit column_config objekta (der gan jaunajam, gan vecajam formātam): 'image', 'progress', 'number', 'text'..."""
    d = spec if isinstance(spec, dict) else {}
    tc = d.get("type_config") or {}
    return d, tc, str(tc.get("type") or d.get("type") or "").lower().replace("column", "")


def _fmt_v(v, f=None):
    """Vērtība tekstā. f: '{:.2f}' vai printf stils '%.2f' (kā Streamlit column_config). Bez formāta: veseli skaitļi bez komata, citādi līdz 2 zīmēm bez liekām nullēm."""
    if v is None or (not isinstance(v, (str, bool)) and pd.isna(v)):
        return "–"
    if f:
        try:
            return f.format(v) if "{" in f else (f % v)
        except Exception:
            pass
    if isinstance(v, (int, np.integer)):
        return str(int(v))
    if isinstance(v, (float, np.floating)):
        return f"{v:.2f}".rstrip("0").rstrip(".")
    return str(v)


_TABULU_SKAITS = [0]          # tabulu numurs šajā izpildē (stabila atslēga katras tabulas kārtošanas izvēlei)
_TB_KONT = [0]                # kompakto tabulu (ar procentu joslām) konteineru numurs šajā izpildē
PB_KRASU_PASK = ("Krāsa – vieta šajā tabulā: zaļa – labākā ceturtdaļa, zila – virs vidējā, dzeltena – zem vidējā, "
                 "sarkana – sliktākā ceturtdaļa.")


def _pb_limenis(v, sliekšņi):
    """Procentu joslas krāsa (A + B): k3 zaļa – labākā ceturtdaļa tabulā, k2 zila, k1 dzeltena, k0 sarkana."""
    if v is None or pd.isna(v) or sliekšņi is None:
        return "k2"
    q75, q50, q25 = sliekšņi
    return "k3" if v >= q75 else ("k2" if v >= q50 else ("k1" if v >= q25 else "k0"))


def _tk_set(key, k, dilst, atslegt=False):
    st.session_state[key] = None if (k is None or atslegt) else (k, dilst)


def _kartosanas_izvele(key, opcijas, izv):
    """Moderna kārtošanas izvēlne virs tabulas: neliela tumša poga "⇅ Kārtot: Kolonna ↓", kas atver izvēlni ar kolonnām un virzienu."""
    k0, d0 = izv if izv else (None, True)
    etik = f"⇅  {opcijas[k0]}  {'↓' if d0 else '↑'}" if k0 in opcijas else "⇅  Kārtot"
    with st.container(key=f"tbs_{key}"):
        try:
            pop = st.popover(etik)
        except Exception:
            return
        with pop:
            with st.container(key=f"tbm_{key}"):
                st.markdown('<div class="tbm-lab">Kārtot pēc</div>', unsafe_allow_html=True)
                with st.container(key=f"tbmk_{key}"):
                    for i, (k, lbl) in enumerate(opcijas.items()):
                        st.button(lbl, key=f"{key}__k{i}", type="primary" if k == k0 else "secondary", on_click=_tk_set,
                                  args=(key, k, d0, k == k0))              # atkārtots klikšķis uz aktīvās kolonnas – atpakaļ uz noklusējumu
                st.markdown('<div class="tbm-lab">Secība</div>', unsafe_allow_html=True)
                with st.container(key=f"tbmd_{key}"):
                    st.button("↓ No lielākā", key=f"{key}__dl", type="primary" if (k0 and d0) else "secondary", on_click=_tk_set, args=(key, k0 or next(iter(opcijas)), True))
                    st.button("↑ No mazākā", key=f"{key}__dm", type="primary" if (k0 and not d0) else "secondary", on_click=_tk_set, args=(key, k0 or next(iter(opcijas)), False))
                    if k0:
                        st.button("✕ Noklusējums", key=f"{key}__dr", on_click=_tk_set, args=(key, None, True))


def df_html(df, config=None, formati=None, prog=None, paskaidr=None, logo_kol=(), burbuli=None, bur_kol=None, platas=(), indekss=False, kartot=True,
            atgriezt=False, logo_saites=None, numurs_no=1, vienadiem=None, vienadiem_dati=None, kart_papildus=None, kart_bez=(),
            pielip_kol=None, kart_vieta=None, rindu_detalas=None):
    """
    Visas lietotnes tabulas: DataFrame kā caurspīdīga HTML tabula ar paskaidrojumiem virsrakstos (uzvedot peli).
    config: Streamlit column_config (None = kolonna paslēpta; image = logotips; progress = josla; format = skaitļa formāts; width='large' = plata teksta kolonna);
    formati/prog/logo_kol/platas: tas pats tieši; burbuli: saraksts (pa vienam katrai rindai) ar HTML burbuli kolonnai bur_kol (spēļu saraksts uz "Sp.").
    vienadiem: {kolonnas virsraksts: [(atslēga, tajā pašā virzienā?)]} – vienādu vērtību secība, kārtojot pēc šīs kolonnas; atslēgas ņem no
    vienadiem_dati (DataFrame ar tādu pašu rindu secību kā df). Bez tā vienādās vērtības paliek noklusējuma secībā (stabila kārtošana).
    kart_papildus: {kolonna: nosaukums} – papildu kārtošanas izvēles (kolonnai jābūt df, to var paslēpt ar config None), izvēlnē pirmās;
    kart_bez: kolonnas, kuras izvēlnē nerāda.
    pielip_kol: cik pirmās kolonnas pielīp, ritinot pa labi (noklusējums: "#" + logo = 2, citādi 1).
    kart_vieta: konteiners, kurā likt pogu "Kārtot" (piem., kartītes galvā blakus filtriem); citādi – virs tabulas.
    rindu_detalas: HTML katrai rindai – paslēpta detaļu rinda zem tās; klikšķis / pieskāriens rindai to atver (kopš v1.1.62).
    """
    if df is None or df.empty:
        if atgriezt:
            return ""
        st.info("Nav datu šim skatam.")
        return
    e = _html.escape
    config, formati, prog, paskaidr = config or {}, formati or {}, prog or {}, paskaidr or {}
    if atgriezt:
        kartot = False
    if indekss:
        df = df.reset_index()
    df = df.reset_index(drop=True)
    kol = []
    for k in df.columns:
        spec = config.get(k, False)
        if spec is None:                                   # paslēpta kolonna
            continue
        d, tc, t = _tips(None if spec is False else spec)
        label = k if d.get("label") is None else d.get("label")
        nonnull = df[k].dropna()
        teksts = (not nonnull.empty) and isinstance(nonnull.iloc[0], str)
        kol.append({"k": k, "label": label, "logo": k in logo_kol or t == "image", "prog": prog.get(k) or ((tc.get("min_value", d.get("min_value", 0)), tc.get("max_value", d.get("max_value", 100))) if t == "progress" else None),
                    "fmt": formati.get(k) or tc.get("format") or d.get("format"), "wide": k in platas or d.get("width") == "large",
                    "help": d.get("help") or paskaidr.get(k) or palidziba(k), "teksts": teksts})
    # tabulas ar procentu joslām ir kompaktas: platums pēc satura, "Kārtot" poga – pie tabulas labās malas (kopīgs konteiners)
    kompakta = any(c["prog"] is not None for c in kol)
    konteiners = None
    if kompakta and not atgriezt:
        _TB_KONT[0] += 1
        konteiners = st.container(key=f"tbc_{_TB_KONT[0]}")
    for c in kol:                                          # paskaidrojumā – ko nozīmē joslas krāsa
        if c["prog"] is not None and c["help"]:
            c["help"] = T(c["help"]) + " " + T(PB_KRASU_PASK)
    # kārtošanas izvēlne (tabulām ar vismaz 4 rindām); izvēle tiek saglabāta sesijā katrai tabulai atsevišķi
    if kartot and len(df) >= 4:
        _TABULU_SKAITS[0] += 1
        key = f"tbk{_TABULU_SKAITS[0]}_{zlib.crc32('|'.join(map(str, df.columns)).encode()) % 100000}"
        kp = {k_: str(l_) for k_, l_ in (kart_papildus or {}).items() if k_ in df.columns}
        kp_lbl = {l_: k_ for k_, l_ in kp.items()}
        redz = {str(c["label"]) for c in kol}
        opcijas = {k_: l_ for k_, l_ in kp.items() if l_ not in redz}         # bez atbilstošas redzamās kolonnas – izvēlnes sākumā
        for c in kol:                                                          # pārējās – tabulas kolonnu secībā
            lbl_ = str(c["label"])
            if lbl_ in kp_lbl:
                opcijas[kp_lbl[lbl_]] = lbl_
            elif (not c["logo"] and lbl_ not in ("#", "") and not c["wide"] and c["k"] not in kart_bez
                  and not (len(df) and ir_html_suna(df[c["k"]].iloc[0]))):
                opcijas[c["k"]] = lbl_
        izv = st.session_state.get(key)
        if izv and izv[0] not in opcijas:
            izv = None
        if len(opcijas) >= 2:
            if kart_vieta is not None:
                with kart_vieta:
                    _kartosanas_izvele(key, opcijas, izv)
            elif konteiners is not None:
                with konteiners:
                    _kartosanas_izvele(key, opcijas, izv)
            else:
                _kartosanas_izvele(key, opcijas, izv)
        if izv:
            k, dilst = izv
            s = df[k]
            sek = [(c_, v_) for c_, v_ in (vienadiem or {}).get(k, []) if vienadiem_dati is not None and c_ in vienadiem_dati.columns]
            atsl, virz = pd.DataFrame(index=df.index), []
            if pd.api.types.is_numeric_dtype(s):
                atsl["_0"] = pd.to_numeric(s, errors="coerce")
                virz.append(not dilst)
            elif not sek:                                      # teksts (piem., "3-1") bez skaitliskām atslēgām – alfabētiski
                atsl["_0"] = s.astype(str).str.lower()
                virz.append(not dilst)
            for j_, (c_, vienads) in enumerate(sek):
                atsl[f"_{j_ + 1}"] = pd.to_numeric(vienadiem_dati[c_], errors="coerce").to_numpy()
                virz.append((not dilst) if vienads else dilst)
            seciba = atsl.sort_values(list(atsl.columns), ascending=virz, na_position="last", kind="stable").index
            df = df.loc[seciba].reset_index(drop=True)
            if burbuli is not None:
                burbuli = [burbuli[i] for i in seciba]
            if logo_saites is not None:
                logo_saites = [logo_saites[i] for i in seciba]
            if rindu_detalas is not None:
                rindu_detalas = [rindu_detalas[i] for i in seciba]
            if "#" in df.columns:
                df["#"] = range(numurs_no, numurs_no + len(df))
    # pielīpošās pirmās kolonnas (redzams, kurai komandai / spēlētājam pieder cipari, ritinot pa labi): "#" + logo vai pirmā kolonna
    pielip = pielip_kol or (2 if (len(kol) > 1 and str(kol[0]["label"]) == "#" and kol[1]["logo"]) else 1)
    for n_, c in enumerate(kol):
        c["pl"] = f" c{n_}" if n_ < pielip else ""
    galva = ""
    for c in kol:
        sad = f'<span class="tbh" tabindex="0">{e(str(c["label"]))}<span class="bubble">{e(c["help"])}</span></span>' if c["help"] and c["label"] != "" else e(str(c["label"]))
        galva += f'<th class="{("l" if (c["teksts"] and not c["logo"]) else "") + c["pl"]}">{sad}</th>'
    sliek = {}                                             # procentu joslu krāsu sliekšņi (kvartiles šajā tabulā)
    for c in kol:
        if c["prog"] is not None:
            x_ = pd.to_numeric(df[c["k"]], errors="coerce").dropna()
            sliek[c["k"]] = (x_.quantile(.75), x_.quantile(.5), x_.quantile(.25)) if len(x_) >= 4 and x_.nunique() > 1 else None
    rindas = ""
    for i, (_, r) in enumerate(df.iterrows()):
        rinda = ""
        for c in kol:
            v, k = r[c["k"]], c["k"]
            ns = len(rinda)
            if c["logo"]:
                img_ = f'<img class="tb-logo" width="38" height="38" src="{e(str(v))}" alt="">' if isinstance(v, str) and v else ""
                if img_ and logo_saites is not None and logo_saites[i]:
                    img_ = f'<a class="tb-logo-a" href="{e(logo_saites[i])}" target="_blank" rel="noopener" title="Atvērt komandas statistiku">{img_}</a>'
                rinda += f'<td class="lg">{img_}</td>'
            elif k == bur_kol and burbuli is not None and burbuli[i]:
                rinda += f'<td class="tbsp" tabindex="0"><span class="spw">{_fmt_v(v, "{:.0f}")}<span class="bubble">{burbuli[i]}</span></span></td>'
            elif c["prog"] is not None:
                lo, hi = c["prog"]
                platums = 0 if pd.isna(v) else max(0, min(100, (v - lo) / (hi - lo) * 100))
                txt_ = _fmt_v(v, c["fmt"]) + ("%" if "%" in str(c["label"]) and not pd.isna(v) else "")
                rinda += (f'<td><div class="pb2 {_pb_limenis(v, sliek.get(k))}"><b>{txt_}</b>'
                          f'<span class="tr"><i style="width:{platums:.0f}%"></i></span></div></td>')
            elif ir_html_suna(v):
                rinda += f'<td class="l">{v}</td>'
            elif isinstance(v, bool):
                rinda += f'<td class="l">{"✓" if v else ""}</td>'
            elif isinstance(v, (pd.Timestamp, datetime.date)):
                rinda += f'<td class="l">{v:%d.%m.%Y}</td>'
            elif isinstance(v, str):
                rinda += f'<td class="{"w" if c["wide"] else "l"}">{e(v)}</td>'
            elif isinstance(v, (int, float, np.integer, np.floating)) or v is None:
                rinda += (f'<td class="rk">' if str(c["label"]) == "#" else "<td>") + f'{_fmt_v(v, c["fmt"])}</td>'
            else:
                rinda += f'<td class="l">{e(str(v))}</td>'
            if c["pl"]:                                       # pielīpošā kolonna: klase pirmajā <td>
                sun = rinda[ns:]
                sun = sun.replace('<td class="', f'<td class="{c["pl"].strip()} ', 1) if sun.startswith('<td class="') else sun.replace("<td", f'<td class="{c["pl"].strip()}"', 1)
                rinda = rinda[:ns] + sun
        rindas += f"<tr>{rinda}</tr>"
        if rindu_detalas is not None:
            rindas += f'<tr class="tb-det"><td colspan="{len(kol)}"><div class="tbd">{rindu_detalas[i]}</div></td></tr>'
    garsa = " garsa" if len(df) > 12 else ""
    html_ = (f'<div class="tb-wrap{garsa}"><table class="tb{" kompakta" if kompakta else ""}{" tb-izv" if rindu_detalas is not None else ""}">'
             f'<thead><tr>{galva}</tr></thead>'
             f'<tbody>{rindas}</tbody></table></div>')
    if atgriezt:
        return html_
    if konteiners is not None:
        with konteiners:
            st.markdown(html_, unsafe_allow_html=True)
    else:
        st.markdown(html_, unsafe_allow_html=True)


def lapa_periodi():
    lapas_virsraksts("periods")
    augsa = st.container()
    with st.container(key="frinda_per"):
        p = int(izvele("Hokeja periods", ["1. periods", "2. periods", "3. periods"], key="per_p")[0])
        scope = sledzis("Spēles", ["Mājās", "Izbraukumā"], "Visas", key="per_scope")
        logs = sledzis("Laika posms", ["Pēdējās 5", "Pēdējās 10"], "Visa sezona", key="per_logs")
    kolonna = ["Starpiba", "G"]                            # noklusējuma secība (vienādai starpībai – vairāk gūto); citu – tabulas izvēlnē "Kārtot"
    kartes_p = []
    for pp in (1, 2, 3):                                   # labākās komandas katrā periodā pēc vidēji gūtajiem vārtiem
        tp_ = da.periodu_tabula(DF, pp, scope, LOGI[logs])
        kartes_p.append(kom_kartes(tp_, "G_sp", f"{pp}. periods – vidēji gūti", lambda v: _sk(v, 2), seciba=[("Starpiba", True)]))
    kp_ = da.kopsavilkums(DF, scope, LOGI[logs])
    kartes_p.append(kom_kartes(kp_, "G_sp", "Pamatlaikā kopā – vidēji gūti", lambda v: _sk(v, 2), seciba=[("Starpiba", True)]))
    with augsa:
        st.markdown('<p class="ld-h">Topi</p>' + top_kartes_html(kartes_p), unsafe_allow_html=True)
    res = da.periodu_tabula(DF, p, scope, LOGI[logs])
    pask = {
        "Gūti": f"{p}. periodā gūtie vārti (kopā izvēlētajās spēlēs)",
        "Ielaisti": f"{p}. periodā ielaistie vārti (kopā izvēlētajās spēlēs)",
        "Starpība": f"Gūto un ielaisto vārtu starpība {p}. periodā (kopā izvēlētajās spēlēs)",
        "Gūti/v.": f"Vidēji gūtie vārti {p}. periodā vienā spēlē",
        "Ielaisti/v.": f"Vidēji ielaistie vārti {p}. periodā vienā spēlē",
        "Metieni/v.": f"Vidēji metieni vārtos {p}. periodā vienā spēlē",
        "Metieni pret/v.": f"Pretinieka vidējie metieni vārtos pret šo komandu {p}. periodā vienā spēlē",
    }
    n_ = LOGI[logs]
    burbuli = None
    if n_ in (5, 10) and not res.empty:        # "Visa sezona": spēļu saraksta burbuļus nerāda
        burbuli = spelu_burbuli(scope, n_, lambda r: (getattr(r, f"g_p{p}"), getattr(r, f"z_p{p}")),
                                f"{p}. periods · pēdējās {n_} spēles{vietas_teksts(scope)} (komanda:pretinieks)", set(res.index))
    tabula(res, {"G": "Gūti", "Z": "Ielaisti", "Starpiba": "Starpība",
                 "G_sp": "Gūti/v.", "Z_sp": "Ielaisti/v.", "SOG_sp": "Metieni/v.", "SA_sp": "Metieni pret/v."},
           sort_col=kolonna, paskaidr=pask, burbuli=burbuli,
           vienadiem={"Starpiba": [("G", True)], "G": [("Starpiba", True)], "Z": [("Starpiba", False)], "G_sp": [("Starpiba", True)],
                      "Z_sp": [("Starpiba", False)], "SOG_sp": [("G_sp", True)], "SA_sp": [("Z_sp", True)]},
           formati={"G_sp": "{:.2f}", "Z_sp": "{:.2f}", "SOG_sp": "{:.1f}", "SA_sp": "{:.1f}"},
           config={"Gūti/v.": st.column_config.NumberColumn(format="%.2f"),
                   "Ielaisti/v.": st.column_config.NumberColumn(format="%.2f"),
                   "Metieni/v.": st.column_config.NumberColumn(format="%.1f"),
                   "Metieni pret/v.": st.column_config.NumberColumn(format="%.1f")})


# ============================================================================
# LAPA: FORMA UN VĀRTI
# ============================================================================
def lapa_forma():
    lapas_virsraksts("form")
    with st.container(key="frinda_fm"):
        n = int(izvele("Pēdējās spēles", ["5", "10"], key="fm_n"))

    res = da.kopsavilkums(DF, "Visas", n)
    res["Forma"] = forma_bumbas(DF, n)
    kol, asc = ["PTS", "W", "Starpiba", "G"], False       # noklusējums: punkti (vienādiem – uzvaras, starpība, gūtie); citu – izvēlnē "Kārtot"
    burbuli = spelu_burbuli("Visas", n, lambda r: (r.g_reg, r.z_reg), f"Pēdējās {n} spēles · pamatlaika vārti (komanda:pretinieks)", set(res.index))
    tabula(res, {"W": "W", "L": "L", "OTL": "OTL", "PTS": "Punkti",
                 "G": "Gūti vārti", "Z": "Ielaisti vārti", "Starpiba": "Starpība", "Forma": "Forma"},
           sort_col=kol, ascending=asc, burbuli=burbuli,
           vienadiem={"PTS": [("W", True), ("Starpiba", True), ("G", True)], "W": [("PTS", True), ("Starpiba", True)],
                      "L": [("PTS", False)], "OTL": [("PTS", False)], "G": [("Starpiba", True)], "Z": [("Starpiba", False)],
                      "Starpiba": [("G", True)]})


# ============================================================================
# LAPA: OVER / UNDER
# ============================================================================
def lapa_over_under():
    lapas_virsraksts("over-under")
    with st.container(key="frinda_ou"):
        linija = float(izvele("Līnija", ["5.5", "6.5", "7.5"], default="6.5", key="ou_l"))
        scope = sledzis("Spēles", ["Mājās", "Izbraukumā"], "Visas", key="ou_s")
        logs = sledzis("Laika posms", ["Pēdējās 5", "Pēdējās 10"], "Visa sezona", default="Pēdējās 10", key="ou_n")
    res = da.over_under(DF, linija, scope, LOGI[logs])
    kol = ["Over_pct", "Over", "Vid_kopa"]                 # noklusējums: Over % (vienādiem – vairāk vidēji vārtu spēlē augstāk); citu – izvēlnē "Kārtot"
    n_ = LOGI[logs]
    burbuli = None
    if n_ in (5, 10) and not res.empty:
        burbuli = spelu_burbuli(scope, n_, lambda r: (r.g_reg, r.z_reg),
                                f"Pēdējās {n_} spēles{vietas_teksts(scope)} · pamatlaika vārti (komanda:pretinieks)", set(res.index))
    tabula(res, {"Over": f"Over {linija}", "Over_pct": "Over %",
                 "Under": f"Under {linija}", "Under_pct": "Under %", "Vid_kopa": "Vid. vārti spēlē"},
           sort_col=kol, burbuli=burbuli, formati={"Vid_kopa": "{:.2f}"}, prog={"Over_pct": (0, 100), "Under_pct": (0, 100)},
           vienadiem={"Over": [("Over_pct", True), ("Vid_kopa", True)], "Over_pct": [("Over", True), ("Vid_kopa", True)],
                      "Under": [("Under_pct", True), ("Vid_kopa", False)], "Under_pct": [("Under", True), ("Vid_kopa", False)],
                      "Vid_kopa": [("Over_pct", True)]},
           config={"Over %": st.column_config.ProgressColumn("Over %", min_value=0, max_value=100, format="%.0f"),
                   "Under %": st.column_config.ProgressColumn("Under %", min_value=0, max_value=100, format="%.0f"),
                   "Vid. vārti spēlē": st.column_config.NumberColumn(format="%.2f")})


# ============================================================================
# LAPA: POWERPLAY
# ============================================================================
def lapa_powerplay():
    lapas_virsraksts("powerplay")
    augsa = st.container()
    with st.container(key="frinda_pp"):
        scope = sledzis("Spēles", ["Mājās", "Izbraukumā"], "Visas", key="pp_s")
        logs = sledzis("Laika posms", ["Pēdējās 5", "Pēdējās 10"], "Visa sezona", key="pp_n")
    kol = ["PP_pct", "PPG"]                                # noklusējums: PP % (vienādiem – vairāk vārtu); citu secību – izvēlnē "Kārtot"
    n_ = LOGI[logs]
    res = da.kopsavilkums(DF, scope, n_)
    if res.empty:
        st.info("Šim skatam datu nav.")
        return
    pari, _ = _apakskopa_pari(scope, n_)
    tp = spelētaju_situacijas_topi("pp", pari)
    kartes = [spel_kartes(tp, "P", "Punkti vairākumā", lambda r: f" · {int(r.G)} v. + {int(r.A)} p."),
              spel_kartes(tp, "G", "Vārti vairākumā"), spel_kartes(tp, "A", "Piespēles vairākumā"),
              kom_kartes(res, "PP_pct", "PP % (komandas)", lambda v: f"{v:.1f}%", lambda k: f" · {int(res.loc[k, 'PPG'])}/{int(res.loc[k, 'PP_opp'])}",
                         filtrs=lambda x: x["PP_opp"] > 0, seciba=[("PPG", True)],
                         tip_f=lambda k: f"{int(res.loc[k, 'PPG'])} vārti no {int(res.loc[k, 'PP_opp'])} vairākumiem"),
              kom_kartes(res, "PPG", "PP vārti (komandas)", lambda v: f"{int(v)}", seciba=[("PP_pct", True)])]
    with augsa:
        st.markdown('<p class="ld-h">Topi</p>' + top_kartes_html(kartes), unsafe_allow_html=True)
    burbuli = None
    if n_ in (5, 10):
        burbuli = spelu_burbuli(scope, n_, lambda r: (r.ppg, r.ppg_allowed),
                                f"Pēdējās {n_} spēles{vietas_teksts(scope)} · vairākuma vārti (par:pret)", set(res.index))
    tabula(res, {"PPG": "PP vārti", "PP_opp": "PP iespējas", "PP_pct": "PP %",
                 "PP_sog": "PP metieni", "PPG_pret": "Ielaisti PP"},
           sort_col=kol, burbuli=burbuli, formati={"PP_pct": "{:.1f}"},
           vienadiem={"PP_pct": [("PPG", True)], "PPG": [("PP_pct", True)], "PP_opp": [("PPG", True)], "PP_sog": [("PPG", True)],
                      "PPG_pret": [("PPG", False)]},
           config={"PP %": st.column_config.NumberColumn(format="%.1f")})


# ============================================================================
# LAPA: NORAIDĪJUMI
# ============================================================================
def noraidijumu_topi_html(scope, n):
    """Noraidījumu topi: komandas (vidēji spēlē un pa periodiem) un spēlētāji (vidēji spēlē, kopā, sodu minūtes)."""
    t = da.noraidijumu_tabula(DF, scope, n, "skaits", True)
    kartes = []
    if t is not None and not t.empty:
        f2 = lambda v: _sk(v, 2)                                                                  # noqa: E731
        kartes += [kom_kartes(t, "s_kopa", "Noraidījumi spēlē (komandas)", f2),
                   kom_kartes(t, "s_1", "1. periodā (komandas, vidēji)", f2),
                   kom_kartes(t, "s_2", "2. periodā (komandas, vidēji)", f2),
                   kom_kartes(t, "s_3", "3. periodā (komandas, vidēji)", f2)]
    sk_ = ielasit_papildu("speletaji", VERSIJA)
    if sk_ is not None and not sk_.empty:
        pari, _ = _apakskopa_pari(scope, n)
        x = sk_[pd.Series([(gi, kk) in pari for gi, kk in zip(sk_["game_id"], sk_["team"])], index=sk_.index)]
        if not x.empty:
            agg = {"vards": ("vards", "last"), "GP": ("game_id", "nunique"), "PIM": ("pim", "sum")}
            if "noraid" in x.columns and x["noraid"].notna().any():
                agg["N"] = ("noraid", "sum")
            g = x.groupby(["playerId", "team"]).agg(**agg).reset_index()
            def spl(kol, nos, fmt, filtrs=None, tip=None):
                y = g if filtrs is None else g[filtrs(g)]
                y = y[y[kol] > 0].sort_values([kol, "GP"], ascending=[False, True]).head(10)
                return (nos, [(f"{r.vards} ({r.team})", fmt(getattr(r, kol)), f" · {int(r.GP)} sp.", spel_foto_html(r.playerId, r.team, r.vards) if i_ == 0 else "",
                               tip(r) if tip else "") for i_, r in enumerate(y.itertuples())])
            if "N" in g.columns:
                g["N_sp"] = g["N"] / g["GP"]
                min_gp = 3 if g["GP"].max() >= 5 else 1
                kartes += [spl("N_sp", "Noraidījumi vidēji spēlē (spēlētājs)", lambda v: _sk(v, 2), filtrs=lambda y: y["GP"] >= min_gp,
                               tip=lambda r: f"{int(r.N)} noraidījumi {int(r.GP)} spēlēs"),
                           spl("N", "Visvairāk noraidījumu (spēlētājs)", lambda v: f"{int(v)}")]
            kartes.append(spl("PIM", "Visvairāk sodu minūšu (spēlētājs)", lambda v: f"{int(v)}"))
    return top_kartes_html(kartes)


def lapa_noraidijumi():
    lapas_virsraksts("penalties")
    augsa = st.container()
    with st.container(key="frinda_nr"):
        scope = sledzis("Spēles", ["Mājās", "Izbraukumā"], "Visas", key="nr_s")
        logs = sledzis("Laika posms", ["Pēdējās 5", "Pēdējās 10"], "Visa sezona", key="nr_n")
        perioda = sledzis("Hokeja periods", ["1. periods", "2. periods", "3. periods"], "Visi periodi", key="nr_p")
        metrika = izvele("Rādītājs", ["Noraidījumu skaits", "Sodu minūtes"], key="nr_m")
        vertiba = sledzis("Vērtība", ["Vidēji spēlē"], "Kopā", default="Vidēji spēlē", key="nr_v")
        veids = izvele("Veids", ["Saņemtie", "Izcīnītie"], key="nr_k")

    mkods = "skaits" if metrika == "Noraidījumu skaits" else "minutes"
    videji = vertiba == "Vidēji spēlē"
    vkods = "s" if veids == "Saņemtie" else "i"
    fm = "%.2f" if videji else "%.0f"
    res = da.noraidijumu_tabula(DF, scope, LOGI[logs], mkods, videji)

    mtxt = "noraidījumu skaits" if mkods == "skaits" else "sodu minūtes"
    vtxt = "vidēji vienā spēlē" if videji else "kopā izvēlētajās spēlēs"
    ptxt = {"kopa": "pamatlaikā (1.–3. periods kopā, bez papildlaika)", 1: "1. periodā", 2: "2. periodā", 3: "3. periodā"}
    pkarte = {"Kopā": "kopa", "1. periods": 1, "2. periods": 2, "3. periods": 3}

    def apraksts(k, p):
        v = "komandas saņemtie (paša sodi)" if k == "s" else "komandas izcīnītie (pretinieka sodi pret šo komandu)"
        return f"{T(mtxt[0].upper() + mtxt[1:])} {T(ptxt[p])}: {T(v)}, {T(vtxt)}"

    if perioda == "Visi periodi":
        kolonnas, pask = {}, {}
        for nos, p in [("1. periods", 1), ("2. periods", 2), ("3. periods", 3), ("Kopā", "kopa")]:      # Kopā – pēdējā kolonna
            kolonnas[f"{vkods}_{p}"] = nos
            pask[nos] = apraksts(vkods, p)
        tabula(res, kolonnas, sort_col=f"{vkods}_kopa", paskaidr=pask,
               vienadiem={f"{vkods}_{p}": [(f"{vkods}_kopa", True)] for p in (1, 2, 3)},
               config={nos: st.column_config.NumberColumn(format=fm) for nos in pkarte})
    else:
        p = pkarte[perioda]
        kolonnas = {f"s_{p}": "Saņemtie", f"i_{p}": "Izcīnītie", f"r_{p}": "Izcīnīti − saņemti"}
        pask = {"Saņemtie": apraksts("s", p), "Izcīnītie": apraksts("i", p),
                "Izcīnīti − saņemti": f"Izcīnīto un saņemto starpība ({ptxt[p]}, {mtxt}, {vtxt}); "
                                      "pozitīvs skaitlis = komanda izcīna vairāk, nekā saņem"}
        tabula(res, kolonnas, sort_col=[f"{vkods}_{p}", f"r_{p}"], ascending=[False, vkods == "s"], paskaidr=pask,
               vienadiem={f"s_{p}": [(f"i_{p}", False)], f"i_{p}": [(f"s_{p}", False)], f"r_{p}": [(f"i_{p}", True)]},
               config={"Saņemtie": st.column_config.NumberColumn(format=fm),
                       "Izcīnītie": st.column_config.NumberColumn(format=fm),
                       "Izcīnīti − saņemti": st.column_config.NumberColumn(format=fm.replace("%", "%+"))})
    with augsa:
        st.markdown('<p class="ld-h">Topi</p>' + noraidijumu_topi_html(scope, LOGI[logs]), unsafe_allow_html=True)


# ============================================================================
# LAPA: KOMANDAS STATISTIKA
# ============================================================================
def _izvelet_komandu(atslega, kods):
    st.session_state[atslega] = kods


def kom_blur_css(kodi, izv):
    """
    CSS, kas katram neizvēlētajam logo uzliek blur: jo tuvāk izvēlētajam logo (attālums režģī), jo spēcīgāks blur (3.5 px pie blakus esošā,
    pakāpeniski līdz 0.8 px tālu no tā). Atsevišķi aprēķināts 8 kolonnu (dators) un 4 kolonnu (telefons) izkārtojumam.
    """
    i0 = kodi.index(izv)

    def px(i, kol):
        dr, dc = i // kol - i0 // kol, i % kol - i0 % kol
        d = (dr * dr + dc * dc) ** 0.5
        return 0.8 + 2.7 * max(0.0, 1 - (d - 1) / 6)

    def noteikumi(kol):
        return " ".join(f'[class*="st-key-kt_{k}"] .kt-logo {{ filter: blur({px(i, kol):.2f}px); }}' for i, k in enumerate(kodi) if k != izv)
    return f"<style>{noteikumi(8)} @media (max-width: 640px) {{ {noteikumi(4)} }}</style>"


def mobila_ierice():
    """True, ja lietotne atvērta telefonā/planšetē (pēc User-Agent). Tur nav peles, tāpēc 'help' burbuļi pēc pieskāriena paliek redzami un nosedz citus elementus."""
    try:
        ua = st.context.headers.get("User-Agent", "") or ""
    except Exception:
        return False
    return bool(re.search(r"Mobi|Android|iPhone|iPad|iPod", str(ua)))


def komandu_registis(atslega="kom_izv"):
    """Visu NHL komandu logo režģis (8x4): klikšķis uz logo izvēlas komandu. Atgriež izvēlētās komandas kodu."""
    kodi = sorted(da.KOMANDAS, key=lambda k: da.KOMANDAS[k])
    izv = st.session_state.setdefault(atslega, kodi[0])
    mob = mobila_ierice()
    with st.container(key="komreg_stils"):
        st.markdown(kom_blur_css(kodi, izv), unsafe_allow_html=True)
    with st.container(key="kom_registis"):
        for kods in kodi:
            with st.container(key=f"kt_{kods}" + ("_akt" if kods == izv else "")):
                st.markdown(f'<img class="kt-logo" src="{_html.escape(da.logo_url(kods))}" alt="{kods}">', unsafe_allow_html=True)
                st.button(kods, key=f"ktb_{kods}", help=None if mob else da.pilns_nosaukums(kods), on_click=_izvelet_komandu, args=(atslega, kods))
    return st.session_state[atslega]


def tabs_ar_adresi(skati, atsl, param="tab", aizstat=None):
    """st.tabs, kura izvēlētā cilne ir adresē (?tab=player-stats); atverot adresi ar ?tab=… – atveras tā cilne.
    skati: [(slug, latviskais nosaukums)]. Vecākā Streamlit (bez key / on_change) – parastās cilnes."""
    slugi = [s_ for s_, _ in skati]
    lv = [l_ for _, l_ in skati]
    en = [T(l_) for l_ in lv]
    q_ = st.query_params.get(param)
    q_ = (aizstat or {}).get(q_, q_)                                     # vecās adreses (piem. stats → overview)
    if q_ in slugi and st.session_state.get(f"_{atsl}_qp") != q_:        # adrese mainīta (saite, atpakaļ poga) → tā cilne
        st.session_state[f"_{atsl}_qp"] = q_
        st.session_state[atsl] = en[slugi.index(q_)]
    try:
        cilnes = st.tabs(lv, key=atsl, on_change="rerun")
    except TypeError:
        return st.tabs(lv)
    v_ = st.session_state.get(atsl)
    slug = next((s_ for s_, l_, e_ in zip(slugi, lv, en) if v_ in (l_, e_)), slugi[0])
    st.session_state[f"_{atsl}_qp"] = slug
    if st.query_params.get(param) != slug:
        st.query_params[param] = slug
    return cilnes


KOM_SKATI = [("overview", "Overview"), ("roster", "Roster & TOI"), ("goalies", "Goalies"), ("special-teams", "Special teams"),
             ("luck", "Luck (xG)"), ("games", "Games"), ("advanced", "Advanced"), ("about", "About")]          # kopš v1.1.70
KOM_SKATI_VECIE = {"stats": "overview", "player-stats": "roster", "past-games": "games", "upcoming": "games"}


def _lapa_pec_nosaukuma(nosaukums):
    return next((p for p in VISAS_LAPAS if LAPU_LV.get(p.url_path) == nosaukums), None)


def spel_foto_html(player_id, komanda, vards=""):
    """Spēlētāja oficiālais NHL foto (assets.nhle.com), pietuvināts sejai. Ja foto nav, paliek tukšs gaišs aplis."""
    try:
        pid = int(player_id)
    except (TypeError, ValueError):
        return ""
    sod = da.sodien_lv()
    sez = sod.year if sod.month >= 9 else sod.year - 1
    url = f"https://assets.nhle.com/mugs/nhl/{sez}{sez + 1}/{komanda}/{pid}.png"
    return (f'<div class="ld-foto" role="img" aria-label="{_html.escape(vards)}" '
            f'style="background-image:url(\'{url}\')"></div>')


KOMANDU_DIVIZIJAS = {**{k: ("Austrumu", "Atlantijas") for k in ("BOS", "BUF", "DET", "FLA", "MTL", "OTT", "TBL", "TOR")},
                     **{k: ("Austrumu", "Metropolitēna") for k in ("CAR", "CBJ", "NJD", "NYI", "NYR", "PHI", "PIT", "WSH")},
                     **{k: ("Rietumu", "Centrālā") for k in ("CHI", "COL", "DAL", "MIN", "NSH", "STL", "UTA", "WPG")},
                     **{k: ("Rietumu", "Klusā okeāna") for k in ("ANA", "CGY", "EDM", "LAK", "SJS", "SEA", "VAN", "VGK")}}
KOMANDAS_DZ_GRUPAS = [   # padziļinātā statistika pa tēmām: (nosaukums, kolonna, zīmes aiz komata, vai labāk augsts (None = bez vietas))
    ("Rezultāti", [("Spēles", "GP", 0, None), ("Win", "W", 0, True), ("Loss", "L", 0, False), ("OT loss / SO loss", "OTL", 0, None),
                   ("Punkti", "PTS", 0, True), ("Punkti %", "PTS_pct", 1, True)]),
    ("Vārti", [("Gūtie vārti", "G", 0, True), ("Ielaistie vārti", "Z", 0, False), ("Vārtu starpība", "Starpiba", 0, True),
               ("Vārti spēlē", "G_sp", 2, True), ("Ielaisti spēlē", "Z_sp", 2, False), ("Over 6.5 %", "Over65", 0, None), ("Over 5.5 %", "Over55", 0, None)]),
    ("Vārti pa periodiem (vidēji spēlē)", [("Gūti 1. periodā", "G_p1", 2, True), ("Gūti 2. periodā", "G_p2", 2, True), ("Gūti 3. periodā", "G_p3", 2, True),
                                           ("Ielaisti 1. periodā", "Z_p1", 2, False), ("Ielaisti 2. periodā", "Z_p2", 2, False), ("Ielaisti 3. periodā", "Z_p3", 2, False)]),
    ("Metieni", [("Metieni spēlē", "SOG_sp", 1, True), ("Pretinieka metieni spēlē", "SA_sp", 1, False), ("Metienu daļa %", "SOG_dala", 1, True)]),
    ("xG (paredzamie vārti, vidēji spēlē)", [("xG spēlē", "xGF_sp", 2, True), ("xG pret spēlē", "xGA_sp", 2, False), ("xG daļa %", "xG_pct", 1, True)]),
    ("Vairākums un mazākums", [("Vairākums PP %", "PP_pct", 1, True), ("Vairākuma vārti", "PPG", 0, True), ("Vairākuma iespējas", "PP_opp", 0, None),
                               ("Vairākuma metieni", "PP_sog", 0, True), ("Mazākums PK %", "PK_pct", 1, True), ("Ielaisti mazākumā", "PPG_pret", 0, False),
                               ("Mazākuma reizes", "PP_opp_pret", 0, None)]),
    ("Noraidījumi", [("Noraidījumi spēlē", "PEN_sp", 1, False), ("Sodu minūtes spēlē", "PIM_sp", 1, False),
                     ("Izcīnītie noraidījumi spēlē", "DRAW_sp", 1, True), ("Noraidījumu starpība spēlē", "PEN_starpiba", 2, False)]),
    ("Spēles stils (vidēji spēlē)", [("Sitieni", "hits", 1, None), ("Bloķētie metieni", "blocked", 1, None), ("Ripas zaudējumi", "giveaways", 1, False),
                                    ("Ripas atņemšanas", "takeaways", 1, True), ("Iemetieni %", "fo_pct", 1, True)]),
]


# ============================================================================
# KOMANDAS LAPA – A IZKĀRTOJUMS (kopš v1.1.70; teksti angliski): galva virs cilnēm, Overview, Roster & TOI, Goalies,
# Special teams, Luck (xG); vecās cilnes – Games, Advanced, About
# ============================================================================
DIV_EN = {"Atlantijas": "Atlantic", "Metropolitēna": "Metropolitan", "Centrālā": "Central", "Klusā okeāna": "Pacific"}
KONF_EN = {"Austrumu": "Eastern", "Rietumu": "Western"}


def _kt_ord(n):
    n = int(n)
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def _kt_rk(v, n=32, augsts=None):
    """Vietas čips: #3 (zaļš – labākā ceturtdaļa, sarkans – sliktākā)."""
    if v is None:
        return ""
    kl = "z" if v <= n // 4 else ("s" if v > n - n // 4 else "")
    return f'<span class="kt-rk {kl}">#{int(v)} in the league</span>'


def _kt_rez(r):
    """W / L / O (zaudējums papildlaikā vai metienu sērijā)."""
    if r.g_tot > r.z_tot:
        return "W"
    return "O" if str(r.beigas) in ("OT", "SO") else "L"


def _kt_traumas(kom):
    es = _pf_fails("fantasy_espn.csv", VERSIJA)
    if es is None or es.empty:
        return pd.DataFrame()
    x = es[(es["komanda"] == kom) & es["trauma"].notna() & (es["trauma"] != "ACTIVE")].copy()
    return x.sort_values("rostered", ascending=False)


def _kt_speletaji(kom):
    """Komandas laukuma spēlētāji šosezon (tikai tie, kas spēlējuši šajā komandā): kopsavilkums ar TOI un tendenci."""
    sk = ielasit_papildu("speletaji", VERSIJA)
    if sk is None or sk.empty:
        return pd.DataFrame(), None
    s = sk[sk["team"] == kom].copy()
    if s.empty:
        return pd.DataFrame(), None
    s["tm"] = s["toi"].map(da.toi_minutes)
    s = s.sort_values(["datums", "game_id"])
    pedejas = s["game_id"].drop_duplicates().tail(5)
    g = s.groupby("playerId").agg(vards=("vards", "last"), poz=("pozicija", "last"), GP=("game_id", "nunique"), G=("goals", "sum"),
                                  A=("assists", "sum"), P=("points", "sum"), PM=("plusMinus", "sum"), SOG=("sog", "sum"),
                                  PPG=("powerPlayGoals", "sum"), HIT=("hits", "sum"), BLK=("blockedShots", "sum"), TOI=("tm", "mean"),
                                  pedeja=("game_id", "last"))
    g["TOI5"] = s[s["game_id"].isin(pedejas)].groupby("playerId")["tm"].mean()
    on = _pf_fails("onice.csv", VERSIJA)
    if on is not None and not on.empty:
        o = on[(on["team"] == kom) & on["game_id"].isin(set(s["game_id"]))]
        if not o.empty:
            p_ = o.pivot_table(index=["playerId", "game_id"], columns="sit", values="toi", aggfunc="sum").reset_index()
            if "all" in p_.columns and "5v5" in p_.columns:
                p_["cit"] = (p_["all"] - p_["5v5"]).clip(lower=0)
                gg = p_.groupby("playerId")[["5v5", "cit"]].mean()
                g = g.join(gg.rename(columns={"5v5": "TOI55", "cit": "TOIst"}), how="left")
    return g.reset_index(), s


def _kt_mmss(m):
    return _pf_mmss(m)


def _kt_galva(kom, tdf, kop, liga, vieta):
    """Galva virs cilnēm: logo, divīzija un vieta, nosaukums, bilance, čipi (sērija, traumas, nākamā spēle)."""
    e = _html.escape
    konf, div = KOMANDU_DIVIZIJAS.get(kom, ("", ""))
    div_en = DIV_EN.get(div, div)
    div_kom = [k_ for k_, (_, d_) in KOMANDU_DIVIZIJAS.items() if d_ == div and k_ in liga.index]
    div_v = int(liga.loc[div_kom, "PTS_pct"].rank(ascending=False, method="min").loc[kom]) if kom in div_kom else None
    lv = vieta("PTS_pct")
    t_ = tdf.sort_values(["datums", "game_id"])
    rez = [_kt_rez(r) for r in t_.itertuples()]
    cipi = []
    if rez:
        s0, n_ = rez[-1], 0
        for x in rez[::-1]:
            if x != s0:
                break
            n_ += 1
        pts_ser = 0
        for x in rez[::-1]:
            if x == "L":
                break
            pts_ser += 1
        if s0 == "W" and n_ >= 2:
            cipi.append(f'<span class="kt-c z">{n_}-game win streak</span>')
        elif pts_ser >= 4:
            cipi.append(f'<span class="kt-c z">{pts_ser}-game point streak</span>')
        elif s0 == "L" and n_ >= 2:
            cipi.append(f'<span class="kt-c s">{n_} losses in a row</span>')
    tr = _kt_traumas(kom)
    if not tr.empty:
        cipi.append(f'<span class="kt-c s">{len(tr)} injured</span>')
    nn = _pf_nak(kom, 1)
    if nn:
        t0, o_, maj = nn[0]
        pr_ = f"{kom}-{o_}" if maj else f"{o_}-{kom}"
        cipi.append(f'<a class="nav-a kt-c cy" data-nav="c:{e(pr_)}" href="{e(iekseja_saite("compare", teams=pr_))}" target="_blank" rel="noopener">'
                    f'Next: {"vs" if maj else "@"} {e(o_)} · {e(pd.Timestamp(t0).strftime("%a %b %d, %H:%M"))} ⇄</a>')
    augsa = " · ".join(x for x in (f"{div_en} division" + (f" · {_kt_ord(div_v)}" if div_v else ""),
                                   f"#{lv} in the league" if lv else "") if x)
    bil = f"{int(kop['W'])}–{int(kop['L'])}–{int(kop['OTL'])} · {int(kop['PTS'])} pts · {kop['PTS_pct']:.0f}% · {int(kop['GP'])} games"
    lg = e(da.logo_url(kom))
    return (f'<div class="kt-hero"><img class="kt-bg" src="{lg}" alt=""><img class="kt-hlogo" src="{lg}" alt=""><div class="kt-ti">'
            f'<div class="kt-u">{e(augsa)}</div><div class="kt-v">{e(da.pilns_nosaukums(kom))}</div><div class="kt-a">{e(bil)}</div>'
            f'<div class="kt-cipi">{"".join(cipi)}</div></div></div>')


def _kt_veiksme(kom, kop):
    """Veiksme pēc xG: (vārti pret xG gūti, ielaisti), PDO, verdikts, josla 0–100. None, ja nav xG."""
    try:
        gx = komandu_xg(DF)
    except Exception:
        return None
    if gx is None or gx.empty or kom not in gx.index:
        return None
    x_ = gx.loc[kom]
    gf, ga = float(kop["G_sp"]), float(kop["Z_sp"])
    try:                                                              # tie paši metieni, kas xG: pamatlaiks, bez tukšo vārtu vārtiem
        m_ = metienu_xg_dati(VERSIJA)
        ids_ = set(DF.loc[DF["komanda"] == kom, "game_id"]) & set(m_["game_id"])
        if ids_:
            mm_ = m_[m_["game_id"].isin(ids_)]
            gf = float(mm_.loc[mm_["komanda"] == kom, "varti"].sum()) / len(ids_)
            ga = float(mm_.loc[mm_["pretinieks"] == kom, "varti"].sum()) / len(ids_)
    except Exception:
        pass
    dg, dz = gf - float(x_["xGF_sp"]), float(x_["xGA_sp"]) - ga
    l_ = dg + dz
    sog, sa = float(kop["SOG_sp"]), float(kop["SA_sp"])
    sh = float(kop["G_sp"]) / sog * 100 if sog else None
    sv = (1 - float(kop["Z_sp"]) / sa) * 100 if sa else None
    pdo = (sh + sv) if sh is not None and sv is not None else None
    if l_ >= 0.35:
        verd, kl = "Lucky – results better than the chances", "karsts"
    elif l_ >= 0.15:
        verd, kl = "Slightly lucky", "karsts"
    elif l_ <= -0.35:
        verd, kl = "Unlucky – results worse than the chances", "auksts"
    elif l_ <= -0.15:
        verd, kl = "Slightly unlucky", "auksts"
    else:
        verd, kl = "Results match the chances", "vid"
    poz = max(3.0, min(97.0, 50 + l_ / 0.8 * 50))
    return {"l": l_, "dg": dg, "dz": dz, "pdo": pdo, "sh": sh, "sv": sv, "verd": verd, "kl": kl, "poz": poz,
            "xgf": float(x_["xGF_sp"]), "xga": float(x_["xGA_sp"]), "gf": gf, "ga": ga, "xg_pct": float(x_["xG_pct"]), "gx": gx}


def _kt_veiksme_html(v, liels=False):
    e = _html.escape
    if not v:
        return ""
    return (f'<div class="kt-luck{" liels" if liels else ""}"><div class="kt-lm"><span>Unlucky</span><div class="kt-lb"><b style="left:{v["poz"]:.0f}%"></b></div>'
            f'<span>Lucky</span></div><div class="kt-lt"><div class="pf-verd {v["kl"]}">{e(v["verd"])}</div>'
            f'<div class="kt-la">Scored {v["gf"]:.2f} vs {v["xgf"]:.2f} xG · allowed {v["ga"]:.2f} vs {v["xga"]:.2f} xG per game'
            + (f' · PDO {v["pdo"]:.1f}' if v["pdo"] is not None else "") + "</div></div></div>")


def _kt_parskats(kom, tdf, kop, liga, vieta):  # noqa: C901
    e = _html.escape
    v = _kt_veiksme(kom, kop)
    pp = _pf_sk(kop["PP_pct"], "{:.1f}") if pd.notna(kop["PP_pct"]) else "–"
    pk = _pf_sk(kop["PK_pct"], "{:.1f}") if pd.notna(kop["PK_pct"]) else "–"
    t_ = tdf.sort_values(["datums", "game_id"]).tail(10)
    rez = [_kt_rez(r) for r in t_.itertuples()]
    fm = "".join(f'<i class="kt-{x}">{x}</i>' for x in rez)
    xg_rk = (int(v["gx"]["xG_pct"].rank(ascending=False, method="min").loc[kom]) if v else None)
    xgs = f"{v['xg_pct']:.1f}%" if v else "–"
    lk_ = f"{v['l']:+.2f} goals / game vs xG (luck)" if v else "no xG data"
    kk = [
        f'<div class="kt-k"><div class="kt-ku">Goals for : against</div><div class="kt-kn">{kop["G_sp"]:.2f} : {kop["Z_sp"]:.2f}</div>'
        f'<div class="kt-ka">{int(kop["Starpiba"]):+d} goal difference</div>{_kt_rk(vieta("Starpiba"))}</div>',
        f'<div class="kt-k"><div class="kt-ku">xG share</div><div class="kt-kn">{xgs}</div>'
        f'<div class="kt-ka">{lk_}</div>{_kt_rk(xg_rk)}</div>',
        f'<div class="kt-k"><div class="kt-ku">Power play · Penalty kill</div><div class="kt-kn">{pp}% · {pk}%</div>'
        f'<div class="kt-ka">PP #{vieta("PP_pct") or "–"} · PK #{vieta("PK_pct") or "–"}</div></div>',
        f'<div class="kt-k"><div class="kt-ku">Form · last {len(rez)}</div><div class="kt-f">{fm}</div>'
        f'<div class="kt-ka">{rez.count("W")}–{rez.count("L")}–{rez.count("O")} · {t_["g_tot"].mean():.1f} goals / game</div></div>']
    st.markdown(f'<div class="kt-kk">{"".join(kk)}</div>', unsafe_allow_html=True)
    if v:
        with st.container(key="karte_kt_luck"):
            _pf_sekcija("Luck check (xG)", "are the results real? full breakdown in the Luck (xG) tab")
            st.markdown(_kt_veiksme_html(v), unsafe_allow_html=True)
    g, _s = _kt_speletaji(kom)
    tr = _kt_traumas(kom)
    kol1, kol2 = st.columns([1.3, 1], gap="small")
    with kol1:
        with st.container(key="karte_kt_toi"):
            _pf_sekcija("Who plays the most", "average ice time per game · tap a name for the player card")
            if not g.empty:
                t5 = g[g["GP"] >= max(1, int(g["GP"].max() * 0.3))].sort_values("TOI", ascending=False).head(6)
                mx = float(t5["TOI"].max() or 1)
                st.markdown('<div class="kt-toi">' + "".join(
                    f'<div class="kt-tr"><span class="kt-tn">{nav_saite("p", int(r.playerId), r.vards)}<small>{e(POZ_IS.get(str(r.poz), str(r.poz)))}</small></span>'
                    f'<span class="kt-tv">{_kt_mmss(r.TOI)}</span><span class="kt-tp">{int(r.P)} P</span>'
                    f'<span class="kt-tb"><i style="width:{r.TOI / mx * 100:.0f}%"></i></span></div>' for r in t5.itertuples()) + "</div>",
                    unsafe_allow_html=True)
    with kol2:
        with st.container(key="karte_kt_tr"):
            _pf_sekcija("Injuries", "ESPN")
            if tr.empty:
                st.markdown('<div class="kt-tuks">No injured players listed</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="kt-inj">' + "".join(
                    f'<div><span>{(nav_saite("p", int(r.playerId), r.vards) if pd.notna(r.playerId) else e(r.vards))} · {e(str(r.poz))}</span>'
                    f'<em>{e(TRAUMA_EN.get(str(r.trauma), str(r.trauma).replace("_", " ").capitalize()))}</em></div>'
                    for r in tr.head(6).itertuples()) + "</div>", unsafe_allow_html=True)
        vgs = _kt_vartsargi(kom)
        if vgs is not None and not vgs.empty:
            with st.container(key="karte_kt_vg"):
                n10 = int(vgs["S10"].sum())
                _pf_sekcija("Goalies", f"starts in the last {n10} games")
                kr = ["#22d3ee", "#a78bfa", "#34d399", "#fb923c"]
                josla = "".join(f'<i style="width:{r.S10 / max(n10, 1) * 100:.1f}%;background:{kr[i % 4]}"></i>'
                                for i, r in enumerate(vgs.itertuples()) if r.S10 > 0)
                st.markdown(f'<div class="kt-split">{josla}</div><div class="kt-vgl">' + "".join(
                    f'<span><i style="background:{kr[i % 4]}"></i>{nav_saite("g", int(r.playerId), r.vards)} <b>{int(r.S10)}</b>'
                    f'<small>SV% {_pf_sk(r.SVp, "{:.1f}")}</small></span>' for i, r in enumerate(vgs.itertuples()) if r.GP > 0 and (r.S10 > 0 or i < 2))
                    + "</div>", unsafe_allow_html=True)


def _kt_vartsargi(kom):
    vg = ielasit_papildu("vartsargi", VERSIJA)
    if vg is None or vg.empty:
        return None
    v = vg[vg["team"] == kom].copy()
    v["tm"] = v["toi"].map(da.toi_minutes)
    v = v[v["tm"] > 0].sort_values(["datums", "game_id"])
    if v.empty:
        return None
    v["sak"] = v["starter"].astype(str).str.lower().eq("true")
    ped = v["game_id"].drop_duplicates().tail(10)
    g = v.groupby("playerId").agg(vards=("vards", "last"), GP=("game_id", "nunique"), GS=("sak", "sum"), SA=("shotsAgainst", "sum"),
                                  SV=("saves", "sum"), GA=("goalsAgainst", "sum"), TOI=("tm", "sum"),
                                  W=("decision", lambda x: int((x.astype(str) == "W").sum())),
                                  L=("decision", lambda x: int((x.astype(str) == "L").sum())),
                                  O=("decision", lambda x: int((x.astype(str) == "O").sum())))
    g["S10"] = v[v["game_id"].isin(ped) & v["sak"]].groupby("playerId").size()
    g["S10"] = g["S10"].fillna(0).astype(int)
    g["SVp"] = g["SV"] / g["SA"].where(g["SA"] > 0) * 100
    g["GAA"] = g["GA"] * 60 / g["TOI"].where(g["TOI"] > 0)
    m = metienu_xg_dati(VERSIJA)
    if m is not None and not m.empty:
        mm = m[m["vartsargs"].isin(set(g.index.astype(float)))].groupby("vartsargs").agg(xga=("xg", "sum"), ga=("varti", "sum"))
        g["GSAx"] = [(mm.loc[float(p_), "xga"] - mm.loc[float(p_), "ga"]) if float(p_) in mm.index else np.nan for p_ in g.index]
    return g.sort_values(["S10", "GS"], ascending=False).reset_index()


def _kt_sastavs(kom):
    e = _html.escape
    g, _s = _kt_speletaji(kom)
    tr = _kt_traumas(kom)
    if g.empty:
        st.info("No player data for this team yet.")
        return
    tr_map = {int(p_): t_ for p_, t_ in zip(tr["playerId"], tr["trauma"]) if pd.notna(p_)} if not tr.empty else {}
    g = g.sort_values("TOI", ascending=False)

    def _vards(r):
        z_ = tr_map.get(int(r.playerId))
        return HtmlSuna(f'<span class="fb">{nav_saite("p", int(r.playerId), r.vards)}'
                        + (f' <span class="kt-c s mini">{e(TRAUMA_EN.get(str(z_), str(z_)))}</span>' if z_ else "") + "</span>")

    def _tend(r):
        if pd.isna(r.TOI5) or pd.isna(r.TOI):
            return "–"
        d_ = r.TOI5 - r.TOI
        return "▲ " + _kt_mmss(d_) if d_ >= 0.5 else ("▼ " + _kt_mmss(-d_) if d_ <= -0.5 else "=")
    tab = pd.DataFrame({
        "Player": [_vards(r) for r in g.itertuples()], "Pos": [POZ_IS.get(str(p_), str(p_)) for p_ in g["poz"]],
        "GP": g["GP"].astype(int), "G": g["G"].astype(int), "A": g["A"].astype(int), "P": g["P"].astype(int),
        "+/-": [f"{int(x_):+d}" for x_ in g["PM"]], "TOI": [_kt_mmss(x_) for x_ in g["TOI"]],
        "Last 5": [_kt_mmss(x_) for x_ in g["TOI5"]], "Trend": [_tend(r) for r in g.itertuples()]})
    if "TOI55" in g.columns:
        tab["5v5"] = [_kt_mmss(x_) for x_ in g["TOI55"]]
        tab["PP / PK"] = [_kt_mmss(x_) for x_ in g["TOIst"]]
    tab["PPG"] = g["PPG"].astype(int).values
    tab["SOG"] = g["SOG"].astype(int).values
    tab["HIT"] = g["HIT"].astype(int).values
    tab["BLK"] = g["BLK"].astype(int).values
    with st.container(key="karte_kt_sast"):
        _pf_sekcija("Roster & ice time", f"{len(g)} skaters this season · sorted by average TOI")
        _pf_tabula(tab, paskaidr={"TOI": "Average ice time per game this season", "Last 5": "Average ice time in the team's last 5 games",
                                  "Trend": "Last 5 games vs season average (▲ more ice time, ▼ less)",
                                  "5v5": "Average 5-on-5 ice time per game",
                                  "PP / PK": "Average ice time per game outside 5-on-5 (power play, penalty kill, 4-on-4, 3-on-3)",
                                  "PPG": "Power-play goals"})
    if not tr.empty:
        with st.container(key="karte_kt_trs"):
            _pf_sekcija("Injuries", "ESPN status")
            st.markdown('<div class="kt-inj">' + "".join(
                f'<div><span>{(nav_saite("p", int(r.playerId), r.vards) if pd.notna(r.playerId) else e(r.vards))} · {e(str(r.poz))}</span>'
                f'<em>{e(TRAUMA_EN.get(str(r.trauma), str(r.trauma).replace("_", " ").capitalize()))}</em></div>'
                for r in tr.itertuples()) + "</div>", unsafe_allow_html=True)


def _kt_vartsargi_cilne(kom):
    e = _html.escape
    g = _kt_vartsargi(kom)
    if g is None or g.empty:
        st.info("No goalie data for this team yet.")
        return
    tab = pd.DataFrame({
        "Goalie": [HtmlSuna(f'<span class="fb">{nav_saite("g", int(r.playerId), r.vards)}</span>') for r in g.itertuples()],
        "GP": g["GP"].astype(int), "Starts": g["GS"].astype(int), "Last 10": g["S10"].astype(int),
        "Record": [f"{int(r.W)}-{int(r.L)}-{int(r.O)}" for r in g.itertuples()],
        "SV %": [_pf_sk(x_, "{:.1f}") for x_ in g["SVp"]], "GAA": [_pf_sk(x_, "{:.2f}") for x_ in g["GAA"]],
        "GSAx": [S_minus(_pf_sk(x_, "{:+.1f}")) for x_ in (g["GSAx"] if "GSAx" in g.columns else [np.nan] * len(g))]})
    with st.container(key="karte_kt_vgt"):
        _pf_sekcija("Goalies", "tap a name for the goalie card · GSAx = goals saved above expected")
        _pf_tabula(tab, paskaidr={"Last 10": "Starts in the team's last 10 games"})
    vg = ielasit_papildu("vartsargi", VERSIJA)
    v = vg[vg["team"] == kom].copy()
    v["tm"] = v["toi"].map(da.toi_minutes)
    v = v[(v["tm"] > 0) & v["starter"].astype(str).str.lower().eq("true")].sort_values(["datums", "game_id"], ascending=False).head(10)
    if not v.empty:
        log = pd.DataFrame({
            "Date": [pd.Timestamp(d_).strftime("%b %d") for d_ in v["datums"]],
            "Opponent": [("vs " if ha == "home" else "@ ") + _pf_pretinieks(gid, kom) for gid, ha in zip(v["game_id"], v["home_away"])],
            "Result": [_pf_rezs(gid, kom) for gid in v["game_id"]], "Starter": v["vards"].values,
            "SA": v["shotsAgainst"].astype(int).values, "GA": v["goalsAgainst"].astype(int).values,
            "SV %": [f"{s_ / a_ * 100:.1f}" if a_ else "–" for s_, a_ in zip(v["saves"], v["shotsAgainst"])]})
        with st.container(key="karte_kt_vgl"):
            _pf_sekcija("Last 10 games · who started", "newest first")
            _pf_tabula(log)


def _kt_specialas(kom, tdf, kop, vieta):
    e = _html.escape
    t_ = tdf.sort_values(["datums", "game_id"])
    gp = max(len(t_), 1)

    def _pp(x):
        o_ = x["pp_opp"].sum()
        return (x["ppg"].sum() / o_ * 100) if o_ else None

    def _pk(x):
        o_ = x["pp_opp_pret"].sum()
        return (100 - x["ppg_allowed"].sum() / o_ * 100) if o_ else None
    kk = [("Power play", f'{_pf_sk(kop["PP_pct"], "{:.1f}")}%', f'{int(kop["PPG"])} goals on {int(kop["PP_opp"])} chances', vieta("PP_pct")),
          ("Penalty kill", f'{_pf_sk(kop["PK_pct"], "{:.1f}")}%', f'{int(kop["PPG_pret"])} allowed on {int(kop["PP_opp_pret"])}', vieta("PK_pct")),
          ("Special-teams index", _pf_sk((kop["PP_pct"] or 0) + (kop["PK_pct"] or 0), "{:.1f}"), "PP % + PK % · 100 = average", None),
          ("Penalties / game", _pf_sk(kop["PEN_sp"], "{:.1f}"), f'drawn {_pf_sk(kop["DRAW_sp"], "{:.1f}")} per game', vieta("PEN_sp", False))]
    st.markdown('<div class="kt-kk">' + "".join(
        f'<div class="kt-k"><div class="kt-ku">{e(a_)}</div><div class="kt-kn">{e(b_)}</div><div class="kt-ka">{e(c_)}</div>{_kt_rk(r_)}</div>'
        for a_, b_, c_, r_ in kk) + "</div>", unsafe_allow_html=True)
    rows = []
    for nos, x in (("Season", t_), ("Home", t_[t_["majas"] == 1]), ("Away", t_[t_["majas"] == 0]), ("Last 10", t_.tail(10)), ("Last 5", t_.tail(5))):
        if x.empty:
            continue
        rows.append({"Split": nos, "GP": len(x), "PP %": _pf_sk(_pp(x), "{:.1f}"), "PP goals": int(x["ppg"].sum()),
                     "PP chances / GP": f'{x["pp_opp"].sum() / len(x):.2f}', "PK %": _pf_sk(_pk(x), "{:.1f}"),
                     "Times shorthanded / GP": f'{x["pp_opp_pret"].sum() / len(x):.2f}', "Penalties / GP": f'{x["pim_count"].mean():.2f}',
                     "Drawn / GP": f'{x["pen_draw"].mean():.2f}'})
    with st.container(key="karte_kt_st"):
        _pf_sekcija("Power play & penalty kill by split")
        _pf_tabula(pd.DataFrame(rows))
    per = pd.DataFrame({"Period": ["1st", "2nd", "3rd"],
                        "Penalties taken / GP": [f'{t_[f"pen_p{i}"].mean():.2f}' for i in (1, 2, 3)],
                        "Penalties drawn / GP": [f'{t_[f"draw_p{i}"].mean():.2f}' if f"draw_p{i}" in t_.columns else "–" for i in (1, 2, 3)]})
    g, _s = _kt_speletaji(kom)
    with st.container(key="karte_kt_stp"):
        _pf_sekcija("Penalties by period")
        _pf_tabula(per)
    if not g.empty and g["PPG"].sum() > 0:
        t5 = g[g["PPG"] > 0].sort_values(["PPG", "G"], ascending=False).head(6)
        with st.container(key="karte_kt_ppg"):
            _pf_sekcija("Power-play goal scorers")
            st.markdown('<div class="kt-toi">' + "".join(
                f'<div class="kt-tr"><span class="kt-tn">{nav_saite("p", int(r.playerId), r.vards)}<small>{e(POZ_IS.get(str(r.poz), str(r.poz)))}</small></span>'
                f'<span class="kt-tv">{int(r.PPG)} PPG</span><span class="kt-tp">{int(r.G)} G</span>'
                f'<span class="kt-tb"><i style="width:{r.PPG / t5["PPG"].max() * 100:.0f}%"></i></span></div>' for r in t5.itertuples()) + "</div>",
                unsafe_allow_html=True)


def _kt_veiksme_cilne(kom, tdf, kop):
    e = _html.escape
    v = _kt_veiksme(kom, kop)
    if not v:
        st.info("No xG data available.")
        return
    with st.container(key="karte_kt_lk"):
        _pf_sekcija("Luck check (xG)", "goals vs expected goals (xG) from shot quality · *regulation, no empty-net goals – same shots as xG")
        sif = [("Goals for / game*", f'{v["gf"]:.2f}'), ("xG for / game", f'{v["xgf"]:.2f}'), ("Finishing vs xG", S_minus(f'{v["dg"]:+.2f}')),
               ("Goals against / game*", f'{v["ga"]:.2f}'), ("xG against / game", f'{v["xga"]:.2f}'), ("Goaltending vs xG", S_minus(f'{v["dz"]:+.2f}')),
               ("Shooting %", _pf_sk(v["sh"], "{:.1f}")), ("Save %", _pf_sk(v["sv"], "{:.1f}")), ("PDO", _pf_sk(v["pdo"], "{:.1f}")),
               ("xG share", f'{v["xg_pct"]:.1f}%')]
        st.markdown(_kt_veiksme_html(v, True) + '<div class="pf-grid">' + "".join(f'<div><small>{e(a_)}</small><b>{e(b_)}</b></div>' for a_, b_ in sif)
                    + "</div>", unsafe_allow_html=True)
    # pa spēlēm: vārti pret xG (pēdējās 15)
    x = spelu_xg_dati(VERSIJA, SEZ_DALA)
    if x is not None and not x.empty:
        j = tdf[["game_id", "datums", "pretinieks", "majas", "g_reg", "z_reg"]].merge(x[x["komanda"] == kom], on="game_id", how="inner")
        j = j.sort_values("datums").tail(15)
        if not j.empty:
            mx = float(max(j["xgf"].max(), j["xga"].max(), j["g_reg"].max(), j["z_reg"].max(), 1))
            sv_ = ""
            for i, r in enumerate(j.itertuples()):
                cx = 30 + i * 46
                h1, h2 = r.xgf / mx * 90, r.xga / mx * 90
                sv_ += (f'<rect x="{cx}" y="{100 - h1:.1f}" width="14" height="{h1:.1f}" rx="3" class="xf"/>'
                        f'<rect x="{cx + 16}" y="{100 - h2:.1f}" width="14" height="{h2:.1f}" rx="3" class="xa"/>'
                        f'<circle cx="{cx + 7}" cy="{100 - r.g_reg / mx * 90:.1f}" r="3.4" class="gf"/>'
                        f'<circle cx="{cx + 23}" cy="{100 - r.z_reg / mx * 90:.1f}" r="3.4" class="ga"/>'
                        f'<text x="{cx + 15}" y="116" class="tl">{"" if r.majas == 1 else "@"}{e(str(r.pretinieks))}</text>')
            with st.container(key="karte_kt_lkg"):
                _pf_sekcija("Game by game · last 15", "bars = xG (cyan – for, purple – against) · dots = actual goals (regulation)")
                st.markdown(f'<div class="kt-gr"><svg viewBox="0 0 {40 + len(j) * 46} 122" preserveAspectRatio="xMinYMid meet">'
                            f'<line x1="20" y1="100" x2="{30 + len(j) * 46}" y2="100" class="ax"/>{sv_}</svg></div>', unsafe_allow_html=True)
    # spēlētāji: G pret ixG
    m = metienu_xg_dati(VERSIJA)
    if m is not None and not m.empty:
        mm = m[m["komanda"] == kom].groupby("metejs").agg(G=("varti", "sum"), ixG=("xg", "sum"), Shots=("xg", "size"))
        g, _s = _kt_speletaji(kom)
        if not g.empty:
            vv = dict(zip(g["playerId"].astype(float), g["vards"]))
            mm = mm[mm.index.isin(vv.keys()) & (mm["Shots"] >= 10)].copy()
            mm["d"] = mm["G"] - mm["ixG"]
            mm = mm.sort_values("d", ascending=False)
            tab = pd.DataFrame({
                "Player": [HtmlSuna(f'<span class="fb">{nav_saite("p", int(p_), vv[p_])}</span>') for p_ in mm.index],
                "Shots": mm["Shots"].astype(int).values, "Goals": mm["G"].astype(int).values, "ixG": [f"{x_:.1f}" for x_ in mm["ixG"]],
                "Goals − ixG": [S_minus(f"{x_:+.1f}") for x_ in mm["d"]],
                "Verdict": ["Running hot" if d_ >= 2 else ("Due for goals" if d_ <= -2 else "As expected") for d_ in mm["d"]]})
            with st.container(key="karte_kt_lkp"):
                _pf_sekcija("Players · goals vs expected", "10+ unblocked shots in regulation · top = scoring above chances")
                _pf_tabula(tab)


def lapa_komanda():
    lapas_virsraksts("team")
    qk = st.query_params.get("team") or st.query_params.get("kom")     # adrese: /team?team=BUF&tab=stats (vecās saites – ?kom=BUF)
    if qk in da.KOMANDAS and st.session_state.get("kom_qp_apstradats") != qk:
        st.session_state["kom_qp_apstradats"] = qk
        st.session_state["kom_izv"] = qk
    kom = komandu_registis()
    st.session_state["kom_qp_apstradats"] = kom                    # kopš v1.1.69 adrese seko izvēlētajai komandai
    if "kom" in st.query_params:
        del st.query_params["kom"]
    if st.query_params.get("team") != kom:
        st.query_params["team"] = kom
    tdf = DF[DF["komanda"] == kom]
    if tdf.empty:
        st.warning("Šai komandai vēl nav datu.")
        return
    e = _html.escape
    liga = da.kopsavilkums(DF, "Visas", None)
    kop = liga.loc[kom] if kom in liga.index else da.kopsavilkums(tdf).iloc[0]

    def vieta(k, augsts=True, tab=liga):
        """Komandas vieta līgā pēc rādītāja (1 = labākā)."""
        if tab is None or k not in tab.columns or kom not in tab.index or pd.isna(tab.loc[kom, k]):
            return None
        return int(tab[k].rank(ascending=not augsts, method="min").loc[kom])

    # kopš v1.1.70: galva virs cilnēm; cilnes pa tēmām (vecās saturs – Games / Advanced / Roster / About)
    st.markdown(_kt_galva(kom, tdf, kop, liga, vieta), unsafe_allow_html=True)
    t_ov, t_ros, t_vgc, t_spec, t_luck, t_games, t_dz, t_par = tabs_ar_adresi(KOM_SKATI, "kom_cilne", aizstat=KOM_SKATI_VECIE)
    t_gal, t_lid, t_sp, t_nak = t_dz, t_ros, t_games, t_games
    with t_ov:
        _kt_parskats(kom, tdf, kop, liga, vieta)
    with t_ros:
        _kt_sastavs(kom)
        st.markdown('<div class="kt-h2">Team leaders</div>', unsafe_allow_html=True)
    with t_vgc:
        _kt_vartsargi_cilne(kom)
    with t_spec:
        _kt_specialas(kom, tdf, kop, vieta)
    with t_luck:
        _kt_veiksme_cilne(kom, tdf, kop)
    with t_games:
        st.markdown('<div class="kt-h2">Past games</div>', unsafe_allow_html=True)

    def vieta_html(v, n=None):
        if v is None:
            return ""
        n = n or len(liga)
        kl = "ok" if v <= n // 4 else ("slikti" if v > n - n // 4 else "")
        return f'<span class="kpi-r {kl}">{v}. vieta līgā</span>'

    with t_gal:                                           # svarīgākie rādītāji
        kartes = [
            ("Bilance (W-L-OTL)", f"{int(kop['W'])}-{int(kop['L'])}-{int(kop['OTL'])}", f"{int(kop['PTS'])} punkti · {kop['PTS_pct']:.0f}%", vieta("PTS_pct")),
            ("Vārti spēlē", _sk(kop["G_sp"], 2), f"kopā {int(kop['G'])}", vieta("G_sp")),
            ("Ielaisti spēlē", _sk(kop["Z_sp"], 2), f"kopā {int(kop['Z'])}", vieta("Z_sp", False)),
            ("Vārtu starpība", f"{int(kop['Starpiba']):+d}", f"{int(kop['GP'])} spēlēs", vieta("Starpiba")),
            ("Metieni spēlē", _sk(kop["SOG_sp"], 1), f"pretinieki {_sk(kop['SA_sp'], 1)}", vieta("SOG_sp")),
        ]
        try:                                              # xG (paredzamie vārti) no metienu datiem; bez metieniem / modeļa – kartītes netiek rādītas
            gx = komandu_xg(DF)
            if kom in gx.index:
                x_ = gx.loc[kom]
                vx = lambda kol, aug=True: int(gx[kol].rank(ascending=not aug, method="min").loc[kom])     # noqa: E731
                d_g, d_z = kop["G_sp"] - x_["xGF_sp"], kop["Z_sp"] - x_["xGA_sp"]
                kartes += [("xG spēlē", _sk(x_["xGF_sp"], 2), f"gūti {_sk(kop['G_sp'], 2)} ({d_g:+.2f} pret xG)", vx("xGF_sp"),
                            "Paredzamie vārti (expected goals) vidēji spēlē: cik vārtus komanda “būtu pelnījusi” gūt pēc savu metienu kvalitātes "
                            "(attālums, leņķis, metiena veids, atlēciens). Gūti vairāk nekā xG = laba realizācija vai veiksme"),
                           ("xG pret spēlē", _sk(x_["xGA_sp"], 2), f"ielaisti {_sk(kop['Z_sp'], 2)} ({d_z:+.2f} pret xG)", vx("xGA_sp", False),
                            "Paredzamie vārti, ko komanda pieļauj pretiniekam vidēji spēlē (mazāk = labāka aizsardzība). Ielaisti mazāk nekā xG = labs vārtsargs vai veiksme"),
                           ("xG daļa %", _sk(x_["xG_pct"], 1), f"xG {x_['xGF']:.1f} : {x_['xGA']:.1f} kopā", vx("xG_pct"),
                            "Komandas xG / (komandas xG + pretinieku xG). Virs 50% = komanda rada bīstamākas iespējas nekā pieļauj – labs ilgtermiņa formas rādītājs")]
        except Exception:
            pass
        kartes += [
            ("Vairākums PP %", _sk(kop["PP_pct"], 1) if pd.notna(kop["PP_pct"]) else "–", f"{int(kop['PPG'])}/{int(kop['PP_opp'])} vārti", vieta("PP_pct")),
            ("Mazākums PK %", _sk(kop["PK_pct"], 1) if pd.notna(kop["PK_pct"]) else "–", f"ielaisti {int(kop['PPG_pret'])}", vieta("PK_pct")),
            ("Noraidījumi spēlē", _sk(kop["PEN_sp"], 1), f"izcīnīti {_sk(kop['DRAW_sp'], 1)}", vieta("PEN_sp", False)),
        ]
        try:                                              # papildlaika un metienu sēriju bilances (no sadaļas OT / SO)
            go = otso_kopsavilkums("Visas", None)
            if kom in go.index:
                o = go.loc[kom]
                rot = lambda kol, aug=True: int(go[kol].rank(ascending=not aug, method="min").loc[kom])     # noqa: E731
                kartes += [("OT win – OT loss", o["OT_bil"], f"papildlaikā izšķirtas: {int(o['OT_W'] + o['OT_L'])}", rot("OT_W")),
                           ("SO win – SO loss", o["SO_bil"], f"metienu sērijas: {int(o['SO_W'] + o['SO_L'])}", rot("SO_W"))]
        except Exception:
            pass
        def kpi_html(l, v, s, r, h=""):
            lbl = (f'<span class="tip" tabindex="0">{e(l)} ⓘ<span class="bubble">{e(h)}</span></span>' if h else e(l))
            return f'<div class="kpi"><div class="kpi-l">{lbl}</div><div class="kpi-v">{e(v)}</div><div class="kpi-s">{e(s)}</div>{vieta_html(r)}</div>'
        st.markdown('<div class="kpi-grid">' + "".join(kpi_html(*k_) for k_ in kartes) + "</div>", unsafe_allow_html=True)
        # forma: pēdējās 5 spēles
        l5 = tdf.sort_values(["datums", "game_id"]).tail(5)
        forma = "".join(f'<a class="fm-b {REZ_KRASA.get(rez_kods(r.rez, r.beigas), "")}" href="{e(speles_saite(r.game_id))}" target="_blank" rel="noopener" '
                        f'data-tip="{e(REZ_NOZIME.get(rez_kods(r.rez, r.beigas), ""))} {int(r.g_tot)}:{int(r.z_tot)} · {"vs" if r.majas == 1 else "@"} {e(da.pilns_nosaukums(r.pretinieks))}" '
                        f'title="{e(REZ_NOZIME.get(rez_kods(r.rez, r.beigas), ""))} {int(r.g_tot)}:{int(r.z_tot)} · {e(da.pilns_nosaukums(r.pretinieks))}">{REZ_BURTS.get(rez_kods(r.rez, r.beigas), "")}</a>'
                        for r in l5.itertuples())
        nak = da.nakamas_speles(KAL, 1, komanda=kom) if KAL is not None else None
        nak_html = ""
        if nak is not None and not nak.empty:
            n0 = nak.iloc[0]
            pret = n0["viesu_komanda"] if n0["majas_komanda"] == kom else n0["majas_komanda"]
            href_ = e(iekseja_saite("compare", teams=f'{n0["majas_komanda"]}-{n0["viesu_komanda"]}'))
            nak_html = (f'<div class="kn"><div class="kpi-l">Nākamā spēle</div><div class="kn-r">'
                        f'<a class="kn-a" href="{href_}" target="_blank" rel="noopener" data-tip="Salīdzināt komandas" title="Salīdzināt komandas">'
                        f'<img src="{e(da.logo_url(pret))}" alt=""></a>'
                        f'<div><b>{"vs" if n0["majas_komanda"] == kom else "@"} <a class="kn-a" href="{href_}" target="_blank" rel="noopener" '
                        f'title="Salīdzināt komandas">{e(da.pilns_nosaukums(pret))}</a></b>'
                        f'<div class="kpi-s">{n0["sakums_lv"]:%d.%m(%H:%M)} · {"mājās" if n0["majas_komanda"] == kom else "viesos"} · uzspied, lai salīdzinātu</div></div></div></div>')
        st.markdown(f'<div class="kpi-row"><div class="kn"><div class="kpi-l">Forma (pēdējās 5)</div><div class="fm">{forma}</div>'
                    f'<div class="fm-dir"><span>← vecākā</span><span>jaunākā →</span></div></div>{nak_html}</div>',
                    unsafe_allow_html=True)

    with t_lid:                                           # komandas līderi (kā kartītes cilnē Statistika)
        sk_k = ielasit_papildu("speletaji", VERSIJA)
        vg_k = ielasit_papildu("vartsargi", VERSIJA)
        sk_k = sk_k[sk_k["team"] == kom] if sk_k is not None and not sk_k.empty else None
        vg_k = vg_k[vg_k["team"] == kom] if vg_k is not None and not vg_k.empty else None
        Lp = da.speletaju_lideri(sk_k) if sk_k is not None and not sk_k.empty else pd.DataFrame()
        Lg = da.vartsargu_lideri(vg_k) if vg_k is not None and not vg_k.empty else pd.DataFrame()
        if Lp.empty and Lg.empty:
            st.info("Šai komandai spēlētāju datu vēl nav.")
        else:
            def toi_t(m):
                return f"{int(m)}:{int(round((m - int(m)) * 60)):02d}" if pd.notna(m) else "–"

            def lideru_karte(nos, tab, kol, vards_kol, fmt_f, augsts=True, min_gp=1, piez=""):
                if tab.empty or kol not in tab.columns:
                    return ""
                t_ = tab[(tab["GP"] >= min_gp) & tab[kol].notna()]
                if t_.empty:
                    return ""
                t_ = t_.sort_values([kol, "GP"], ascending=[not augsts, False]).head(7)
                r0 = t_.iloc[0]
                rinda_ = lambda n, r: f'<div class="ld-c"><span>{n}. {e(str(r[vards_kol]))}</span><b>{e(fmt_f(r[kol]))}</b></div>'   # noqa: E731
                citi = "".join(rinda_(n + 2, r) for n, (_, r) in enumerate(t_.iloc[1:3].iterrows()))
                vel = "".join(rinda_(n + 4, r) for n, (_, r) in enumerate(t_.iloc[3:7].iterrows()))
                izvers = (f'<details class="ld-x"><summary><span class="ld-a">Rādīt top 7 ▾</span><span class="ld-z">Paslēpt ▴</span></summary>{vel}</details>'
                          if vel else "")
                foto = spel_foto_html(r0.get("playerId"), kom, str(r0[vards_kol]))
                return (f'<div class="kpi ld-k"><div class="ld-top">{foto}<div class="kpi-l">{e(nos)}</div><div class="kpi-v">{e(fmt_f(r0[kol]))}</div>'
                        f'<div class="ld-v">{e(str(r0[vards_kol]))}<span> · {int(r0["GP"])} sp.{piez}</span></div></div>{citi}{izvers}</div>')
            vesels = lambda v: f"{int(v)}"                                                    # noqa: E731
            ar_zimi = lambda v: f"{int(v):+d}"                                                # noqa: E731
            kartes_p = [lideru_karte("Punkti", Lp, "P", "Speletajs", vesels), lideru_karte("Vārti", Lp, "G", "Speletajs", vesels),
                        lideru_karte("Piespēles", Lp, "A", "Speletajs", vesels), lideru_karte("+/-", Lp, "PM", "Speletajs", ar_zimi),
                        lideru_karte("Metieni vārtos", Lp, "SOG", "Speletajs", vesels), lideru_karte("Vairākuma vārti", Lp, "PPG", "Speletajs", vesels),
                        lideru_karte("Sitieni", Lp, "HIT", "Speletajs", vesels), lideru_karte("Bloķētie metieni", Lp, "BLK", "Speletajs", vesels),
                        lideru_karte("Laiks laukumā (vidēji)", Lp, "TOI", "Speletajs", toi_t), lideru_karte("Sodu minūtes", Lp, "PIM", "Speletajs", vesels)]
            st.markdown('<p class="ld-h">Laukuma spēlētāji</p><div class="kpi-grid">' + "".join(x for x in kartes_p if x) + "</div>", unsafe_allow_html=True)
            if not Lg.empty:
                min_v = 1 if Lg["GP"].max() < 3 else 2                         # atvairīto % un GAA: vārtsargi ar vismaz 2 spēlēm (sezonas sākumā 1)
                kartes_g = [lideru_karte("Atvairīto metienu %", Lg, "SVpct", "Vartsargs", lambda v: f"{v:.1f}%", True, min_v),
                            lideru_karte("Ielaisti vidēji (GAA)", Lg, "GAA", "Vartsargs", lambda v: f"{v:.2f}", False, min_v),
                            lideru_karte("Win", Lg, "W", "Vartsargs", vesels),
                            lideru_karte("Atvairītie metieni", Lg, "SV", "Vartsargs", vesels)]
                st.markdown('<p class="ld-h">Vārtsargi</p><div class="kpi-grid">' + "".join(x for x in kartes_g if x) + "</div>", unsafe_allow_html=True)

    with t_par:                                           # komandas informācija
        lok = (lokacijas.LOKACIJAS.get(kom, {}) if lokacijas is not None else {})
        konf, div = KOMANDU_DIVIZIJAS.get(kom, ("", ""))
        tz_t = ""
        if lok.get("tz"):
            try:
                from zoneinfo import ZoneInfo
                tagad_ = datetime.datetime.now(datetime.timezone.utc)
                st_ = (tagad_.astimezone(ZoneInfo(lok["tz"])).utcoffset() - tagad_.astimezone(da.LV_TZ).utcoffset()).total_seconds() / 3600
                tz_t = f"{st_:+g} h pret Rīgu"
            except Exception:
                pass
        km = da.kopsavilkums(tdf, "Mājās").iloc[0] if not tdf[tdf["majas"] == 1].empty else None
        kv = da.kopsavilkums(tdf, "Izbraukumā").iloc[0] if not tdf[tdf["majas"] == 0].empty else None
        bil = lambda k: f"{int(k['W'])}-{int(k['L'])}-{int(k['OTL'])}" if k is not None else "–"     # noqa: E731
        info = [("Nosaukums", da.pilns_nosaukums(kom)), ("Saīsinājums", kom), ("Konference", konf), ("Divīzija", div),
                ("Pilsēta", ", ".join(T(x) for x in (lok.get("pilseta"), lok.get("valsts")) if x)), ("Arēna", lok.get("arena", "")),
                ("Laika josla", tz_t), ("Sezonā aizvadītas", f"{int(kop['GP'])} spēles"),
                ("Bilance mājās", bil(km)), ("Bilance viesos", bil(kv))]
        st.markdown('<div class="ki">' + "".join(f'<div class="ki-r"><span>{e(l)}</span><b>{e(str(v))}</b></div>' for l, v in info if v) + "</div>",
                    unsafe_allow_html=True)


    with t_sp:                                            # aizvadītās spēles: 5 → "Ielādēt vēl" (+5) → "Visas"
        with st.container(key="frinda_kom_sp"):
            vieta_sp = sledzis("Spēles", ["Mājās", "Izbraukumā"], "Visas", key="kom_sp_vieta")
        sk_key = f"kom_sp_n_{kom}_{vieta_sp}"
        n_rad = st.session_state.get(sk_key, 10)
        visas = tdf.sort_values(["datums", "game_id"]).iloc[::-1]
        if vieta_sp == "Mājās":
            visas = visas[visas["majas"] == 1]
        elif vieta_sp == "Izbraukumā":
            visas = visas[visas["majas"] == 0]
        sak = dict(zip(RAW["game_id"], RAW["sakums_lv"])) if "sakums_lv" in RAW.columns else {}
        rindas = ""
        for r in visas.head(n_rad).itertuples():
            bg = da.beigu_etikete(r.beigas)
            u = rez_kods(r.rez, r.beigas)
            s_ = sak.get(r.game_id)
            dat = dt_html(s_, r.datums)
            rindas += (f'<div class="ks-r"><span class="ks-d">{dat}</span>'
                       f'<span class="ks-o"><span class="ks-v">{"vs" if r.majas == 1 else "@"}</span><img src="{e(da.logo_url(r.pretinieks))}" alt="">{e(da.pilns_nosaukums(r.pretinieks))}</span>'
                       f'<a class="ks-s" href="{e(speles_saite(r.game_id))}" target="_blank" rel="noopener" title="Atvērt spēles protokolu">{int(r.g_tot)}:{int(r.z_tot)}{(" " + bg) if bg else ""}</a>'
                       f'<span class="ks-z">{rez_zime(u)}</span>'
                       f'<span class="ks-m">metieni {int(r.sog_tot) if pd.notna(r.sog_tot) else "–"}:{int(r.sog_pret) if pd.notna(r.sog_pret) else "–"}</span></div>')
        st.markdown(f'<div class="ks">{rindas}</div><div class="ks-c">Parādītas {min(n_rad, len(visas))} no {len(visas)} spēlēm</div>', unsafe_allow_html=True)
        if n_rad < len(visas):
            with st.container(key="pgr_kom_sp"):
                st.button("Ielādēt vēl", key=f"kom_sp_vel_{kom}", on_click=lambda: st.session_state.__setitem__(sk_key, n_rad + 10))
                if n_rad > 10:
                    st.button("Visas", key=f"kom_sp_visas_{kom}", on_click=lambda: st.session_state.__setitem__(sk_key, len(visas)))

    with t_nak:                                           # nākamās spēles: tīrs saraksts (pretinieks = saite uz salīdzinājumu)
        st.markdown('<div class="kt-h2">Upcoming games</div>', unsafe_allow_html=True)
        nak = da.nakamas_speles(KAL, 10, komanda=kom) if KAL is not None else None
        if nak is not None and not nak.empty:
            rn = ""
            for s_ in nak.itertuples():
                maj = s_.majas_komanda == kom
                pret = s_.viesu_komanda if maj else s_.majas_komanda
                href_ = e(iekseja_saite("compare", teams=f"{s_.majas_komanda}-{s_.viesu_komanda}"))
                lok_ = lokacijas.LOKACIJAS.get(s_.majas_komanda, {}) if lokacijas is not None else {}      # spēles vieta = mājinieku arēna
                rn += (f'<div class="ks-r"><span class="ks-d">{dt_html(s_.sakums_lv, s_.datums_lv)}</span>'
                       f'<a class="ks-o kn-a" href="{href_}" target="_blank" rel="noopener" title="Salīdzināt komandas"><span class="ks-v">{"vs" if maj else "@"}</span>'
                       f'<img src="{e(da.logo_url(pret))}" alt="">{e(da.pilns_nosaukums(pret))}</a>'
                       f'<span class="ks-vieta">{e(", ".join(T(x) for x in (lok_.get("arena"), lok_.get("pilseta")) if x))}</span></div>')
            st.markdown(f'<div class="ks">{rn}</div>', unsafe_allow_html=True)
        else:
            st.info("Kalendārā nav atrastu nākamo spēļu.")

    with t_dz:                                            # padziļinātā statistika: visa pieejamā informācija tabulā ar atlasēm
        with st.container(key="frinda_kdz"):
            scope = sledzis("Spēles", ["Mājās", "Izbraukumā"], "Visas", key="kdz_s")
            logs = sledzis("Laika posms", ["Pēdējās 5", "Pēdējās 10"], "Visa sezona", key="kdz_n")
        n = LOGI[logs]
        L = da.kopsavilkums(DF, scope, n)
        sub_ = da.filtret(DF, scope, n)
        extra = sub_.groupby("komanda")[["hits", "blocked", "giveaways", "takeaways", "fo_pct"]].mean() if not sub_.empty else pd.DataFrame()
        L = L.join(extra, how="left") if not L.empty else L
        try:
            gx_ = komandu_xg(sub_)
            if not L.empty and not gx_.empty:
                L = L.join(gx_[["xGF_sp", "xGA_sp", "xG_pct"]], how="left")
        except Exception:
            pass
        if L.empty or kom not in L.index:
            st.info("Šim skatam datu nav.")
        else:
            nL = len(L)
            st.markdown(f'<div class="dz-leg">Komandas vērtība · līgas vidējais · vieta starp {nL} komandām '
                        f'(<span class="kpi-r ok">zaļa</span> = labākā ceturtdaļa, <span class="kpi-r slikti">sarkana</span> = sliktākā)</div>',
                        unsafe_allow_html=True)
            kartes_dz = ""
            for grupa, metr in KOMANDAS_DZ_GRUPAS:
                rr = ""
                for lbl, k, dec, augsts in metr:
                    if k not in L.columns:
                        continue
                    v = L.loc[kom, k]
                    vid = L[k].mean()
                    r_ = vieta(k, augsts, L) if augsts is not None else None
                    kl = "" if r_ is None else ("ok" if r_ <= nL // 4 else ("slikti" if r_ > nL - nL // 4 else ""))
                    rr += (f'<div class="dz-r"><span class="dz-l">{e(lbl)}</span><b class="dz-v">{"–" if pd.isna(v) else _sk(v, dec)}</b>'
                           f'<span class="dz-a">{"" if pd.isna(vid) else "līgā " + _sk(vid, max(dec, 1))}</span>'
                           f'<span class="dz-p">{("<span class=" + chr(34) + "kpi-r " + kl + chr(34) + ">" + str(r_) + ".</span>") if r_ else ""}</span></div>')
                if rr:
                    kartes_dz += f'<div class="dz-k"><div class="dz-h">{e(grupa)}</div>{rr}</div>'
            st.markdown(f'<div class="dz-g">{kartes_dz}</div>', unsafe_allow_html=True)



# ============================================================================
# LAPA: INTERESANTI FAKTI (comebacks, 3. perioda karaļi) – loģika failā fakti.py
# ============================================================================
@st.cache_data(show_spinner=False)
def fakti_dati(versija, dala=None):
    v = ielasit_papildu("varti", versija)
    if fakti is None or v is None or v.empty:
        return None, None, None, None
    sp = RAW[["game_id", "datums", "home_team", "away_team", "home_total", "away_total", "spele_beidzas",
              "home_p1", "home_p2", "home_p3", "away_p1", "away_p2", "away_p3"]].dropna(subset=["home_total", "away_total"])
    gaita = fakti.spelu_gaita(sp, v)
    kops = fakti.komandu_kopsavilkums(gaita, fakti.tresa_perioda_stat(sp))
    ier = fakti.spelu_ieraksti(sp, v)
    return gaita, kops, fakti.fakti_json(sp, v, indent=2), ier


@st.cache_data(show_spinner=False)
def spelu_xg_dati(versija, dala=None):
    """xG katrai komandai katrā spēlē (pamatlaiks, bez tukšajiem vārtiem): game_id, komanda, xgf, xga. None, ja nav metienu datu vai xG modeļa."""
    try:
        import xg as xgm
    except ImportError:
        return None
    m = ielasit_papildu("metieni", versija)
    mod = xgm.ielasit_modeli()
    if m is None or m.empty or not mod:
        return None
    kom, _ = xgm.spelu_xg(m, mod, tikai_pamatlaiks=True)
    if kom is None or kom.empty:
        return None
    kom["game_id"] = pd.to_numeric(kom["game_id"], errors="coerce")
    return kom[["game_id", "komanda", "xgf", "xga"]]


def komandu_xg(sub_df):
    """Komandu xG kopsavilkums dotajām spēlēm (DF rindām): xGF_sp, xGA_sp, xG_pct (xG daļa %), xG_GP (spēles ar xG datiem)."""
    x = spelu_xg_dati(VERSIJA, SEZ_DALA)
    if x is None or sub_df is None or sub_df.empty:
        return pd.DataFrame()
    j = sub_df[["game_id", "komanda"]].merge(x, on=["game_id", "komanda"], how="inner")
    if j.empty:
        return pd.DataFrame()
    g = j.groupby("komanda").agg(xG_GP=("game_id", "nunique"), xGF=("xgf", "sum"), xGA=("xga", "sum"))
    g["xGF_sp"] = g["xGF"] / g["xG_GP"]
    g["xGA_sp"] = g["xGA"] / g["xG_GP"]
    g["xG_pct"] = (g["xGF"] / (g["xGF"] + g["xGA"]).where((g["xGF"] + g["xGA"]) > 0) * 100)
    return g


@st.cache_data(show_spinner=False)
def sausas_serijas_dati(versija, dala=None):
    v = ielasit_papildu("varti", versija)
    vg = ielasit_papildu("vartsargi", versija)
    if fakti is None or v is None or vg is None or v.empty or vg.empty:
        return []
    return fakti.sausas_serijas(vg, v)


def lapa_fakti():
    lapas_virsraksts("facts")
    gaita, kops, js, ier = fakti_dati(VERSIJA, SEZ_DALA)
    if gaita is None:
        st.info("Šai sadaļai vajag failu fakti.py un vārtu datus (sezonas/varti.csv).")
        return
    e = _html.escape
    cb = fakti.comebacks(gaita)
    k = kops.copy()
    pv, lpv = fakti.situaciju_tabula(ier, "pirmie", "vad")
    pi, lpi = fakti.situaciju_tabula(ier, "pirmie", "iedz")
    vel_notik, vel = fakti.velie_izlidzinajumi(ier)
    min_sp = 2 if k["iedz_sp"].max() >= 3 else 1

    def pct_karte(t, nos, kontekts, min_n):
        return kom_kartes(t, "win_pct", nos, lambda v: f"{v:.0f}%", filtrs=lambda x: x["sp"] >= min_n,
                          seciba=[("W", True), ("pts_pct", True), ("L", False)],
                          piez_f=lambda kk: f" · {int(t.loc[kk, 'W'])} no {int(t.loc[kk, 'sp'])}",
                          tip_f=lambda kk: f"{int(t.loc[kk, 'W'])} win, {int(t.loc[kk, 'OTL'])} OT/SO loss, {int(t.loc[kk, 'L'])} loss {kontekts}")
    # --- topi: tikai dominējošās komandas katrā rādītājā ---
    kartes = [
        ("Lielākie comebacks", [(f"{da.pilns_nosaukums(r['komanda'])} pret {r['pretinieks']}", f"−{r['max_deficits']}",
                                f" · {pd.Timestamp(r['datums']):%d.%m.} · {r['gala'].replace(':', '–')}{' ' + r['beigas'] if r['beigas'] != 'REG' else ''}",
                                komandas_logo_foto(r["komanda"]) if i_ == 0 else "",
                                f"Uzvara pēc {r['max_deficits']} vārtu deficīta ({r['deficita_brids'][0]}. periodā {r['deficita_brids'][1]})")
                               for i_, r in enumerate(cb[:10])]),
        pct_karte(pv, "Gūst pirmie → win %", "spēlēs, kurās guva pirmos vārtus", min_sp),
        pct_karte(pi, "Ielaiž pirmie → win %", "spēlēs, kurās ielaida pirmos vārtus", min_sp),
        kom_kartes(k, "iedz_pct", "3. perioda karaļi (win %)", lambda v: f"{v:.0f}%", filtrs=lambda x: x["iedz_sp"] >= min_sp,
                   seciba=[("iedz_W", True), ("iedz_OTL", True)],
                   piez_f=lambda kk: f" · {int(k.loc[kk, 'iedz_W'])} no {int(k.loc[kk, 'iedz_sp'])}",
                   tip_f=lambda kk: f"{int(k.loc[kk, 'iedz_W'])} win no {int(k.loc[kk, 'iedz_sp'])} spēlēm, kurās pēc 2. perioda bija iedzinējos"),
        kom_kartes(k, "vad_pct", "Noturīgākie līderi (win %)", lambda v: f"{v:.0f}%", filtrs=lambda x: x["vad_sp"] >= min_sp,
                   seciba=[("vad_W", True), ("vad_OTL", True)],
                   piez_f=lambda kk: f" · {int(k.loc[kk, 'vad_W'])} no {int(k.loc[kk, 'vad_sp'])}",
                   tip_f=lambda kk: f"{int(k.loc[kk, 'vad_W'])} win no {int(k.loc[kk, 'vad_sp'])} spēlēm, kurās pēc 2. perioda vadīja"),
        kom_kartes(vel, "izlidzinaja", "Izlīdzinājumi beigās", lambda v: f"{int(v)}", filtrs=lambda x: x["izlidzinaja"] > 0,
                   seciba=[("izl_W", True), ("pret_izlidzinaja", False)],
                   piez_f=lambda kk: f" · {int(vel.loc[kk, 'izl_W'])} no tām win"),
        kom_kartes(k, "comebacks", "Visvairāk comebacks", lambda v: f"{int(v)}", filtrs=lambda x: x["comebacks"] > 0,
                   seciba=[("lielakais_cb", True), ("izlaistas_vadibas", False)],
                   piez_f=lambda kk: f" · lielākais −{int(k.loc[kk, 'lielakais_cb'])}"),
        kom_kartes(k, "izlaistas_vadibas", "Izlaistas 2+ vārtu vadības", lambda v: f"{int(v)}", filtrs=lambda x: x["izlaistas_vadibas"] > 0,
                   seciba=[("comebacks", False)]),
    ]
    st.markdown('<p class="ld-h">Topi</p>' + top_kartes_html(kartes), unsafe_allow_html=True)

    # --- situāciju pārlūks: izvēlies, ko tieši skatīties ---
    st.markdown('<p class="ld-h">Situācijas</p>', unsafe_allow_html=True)
    with st.container(key="frinda_fk"):
        brids = izvele("Brīdis", ["Pirmie vārti", "Pēc 1. perioda", "Pēc 2. perioda", "Izlīdzinājumi beigās"], key="fk_br")
        stav, starp = None, None
        if brids == "Pirmie vārti":
            stav = {"Gūst pirmie": "vad", "Ielaiž pirmie": "iedz"}[izvele("Kurš guva pirmos", ["Gūst pirmie", "Ielaiž pirmie"], key="fk_pv")]
        elif brids in ("Pēc 1. perioda", "Pēc 2. perioda"):
            stav = {"Vadībā": "vad", "Iedzinējos": "iedz", "Neizšķirts": "neizs"}[izvele("Stāvoklis", ["Vadībā", "Iedzinējos", "Neizšķirts"], key="fk_st")]
            if stav != "neizs":
                starp = {"1 vārts": 1, "2 vārti": 2, "3+ vārti": 3}.get(
                    sledzis("Starpība", ["1 vārts", "2 vārti", "3+ vārti"], "Jebkura", key="fk_sp"))
    if brids == "Izlīdzinājumi beigās":
        t = vel[vel["izlidzinaja"] + vel["pret_izlidzinaja"] > 0]
        st.markdown(f'<div class="fk-liga">Izlīdzinājumi 3. perioda pēdējās 2 minūtēs: kopā {len(vel_notik)} '
                    f'(no tām {sum(1 for r in vel_notik if r["iznakums"] == "W")} beidzās ar win)</div>', unsafe_allow_html=True)
        if not t.empty:
            tabula(t, {"izlidzinaja": "Izlīdzināja", "izl_W": "No tām win", "pret_izlidzinaja": "Pret to izlīdzināja"},
                   sort_col=["izlidzinaja", "izl_W", "pret_izlidzinaja"], ascending=[False, False, True],
                   vienadiem={"izlidzinaja": [("izl_W", True)], "izl_W": [("izlidzinaja", True)], "pret_izlidzinaja": [("izlidzinaja", False)]},
                   paskaidr={"Izlīdzināja": "Vārti 3. perioda pēdējās 2 minūtēs, kas izlīdzināja rezultātu",
                             "No tām win": "Spēles, kuras pēc izlīdzinājuma komanda arī uzvarēja (OT/SO)",
                             "Pret to izlīdzināja": "Reizes, kad pretinieks izlīdzināja pēdējās 2 minūtēs"})
        rn = "".join(
            f'<div class="fk-r"><span class="ks-d">{dt_html(SAKUMI.get(r["game_id"]) if SAKUMI else None, r["datums"])}</span>'
            f'<span class="ks-o"><img src="{e(da.logo_url(r["komanda"]))}" alt="">{e(da.pilns_nosaukums(r["komanda"]))}'
            f'<span class="ks-v">{"vs" if r["majas"] else "@"}</span><img src="{e(da.logo_url(r["pretinieks"]))}" alt=""></span>'
            f'<span class="fk-def fk-izl" title="Izlīdzinājums 3. periodā">{e(r["laiks"])}</span>'
            f'<a class="ks-s" href="{e(speles_saite(r["game_id"]))}" target="_blank" rel="noopener">{e(r["gala"])}{(" " + r["beigas"]) if r["beigas"] != "REG" else ""}</a>'
            f'<span class="ks-z">{rez_zime(rez_kods(r["iznakums"], r["beigas"]))}</span></div>'
            for r in vel_notik)
        if rn:
            st.markdown(f'<div class="ks">{rn}</div>', unsafe_allow_html=True)
    else:
        br_kods = {"Pirmie vārti": "pirmie", "Pēc 1. perioda": "p1", "Pēc 2. perioda": "p2"}[brids]
        t, liga = fakti.situaciju_tabula(ier, br_kods, stav, starp)
        t = t[t["sp"] > 0]
        starp_t = ""
        if starp:
            starp_t = " ar " + str(starp) + ("+" if starp == 3 else "") + " vārtu"
        if br_kods == "pirmie":
            apr = {"vad": "guva pirmos vārtus", "iedz": "ielaida pirmos vārtus"}
        else:
            apr = {"vad": brids.lower() + " vadīja" + (starp_t + " pārsvaru" if starp_t else ""),
                   "iedz": brids.lower() + " bija iedzinējos" + (starp_t + " deficītu" if starp_t else ""),
                   "neizs": brids.lower() + " bija neizšķirts"}
        apraksts = apr[stav]
        if t.empty:
            st.info("Šādā situācijā vēl nav nevienas spēles.")
        else:
            st.markdown(f'<div class="fk-liga">Spēles, kurās komanda {e(apraksts)}: kopā {int(t["sp"].sum())} · '
                        f'līgā vidēji <b>{liga:.0f}%</b> win</div>', unsafe_allow_html=True)
            tabula(t, {"sp": "Sp.", "W": "W", "L": "L", "OTL": "OTL", "win_pct": "Win %", "pts_pct": "Punkti %"},
                   sort_col=["win_pct", "W", "pts_pct", "L"], ascending=[False, False, False, True],      # win %; vienādiem – vairāk uzvaru augstāk
                   vienadiem={"win_pct": [("W", True), ("pts_pct", True)], "pts_pct": [("win_pct", True), ("W", True)],
                              "W": [("win_pct", True)], "sp": [("W", True)], "L": [("win_pct", False)], "OTL": [("pts_pct", False)]},
                   prog={"win_pct": (0, 100), "pts_pct": (0, 100)}, formati={"win_pct": "{:.0f}", "pts_pct": "{:.0f}"},
                   paskaidr={"Sp.": f"Spēles, kurās komanda {apraksts}", "W": "win (arī OT win un SO win)", "L": "loss",
                             "OTL": "OT loss vai SO loss", "Win %": "Uzvaru daļa šajās spēlēs", "Punkti %": "Izcīnīto punktu daļa (win 2, OT/SO loss 1)"})

    # --- comebacks: atverams saraksts ar visām spēlēm un atlasi pēc komandas ---
    if cb:
        with st.expander(f"Comebacks · {len(cb)} {'spēle' if len(cb) == 1 else 'spēles'} (uzvara pēc ≥ {fakti.MIN_DEFICITS} vārtu deficīta)"):
            skaits = pd.Series([r["komanda"] for r in cb]).value_counts()
            opc = ["Visas komandas"] + sorted(skaits.index, key=lambda kk: da.pilns_nosaukums(kk))
            izv_kom = st.selectbox("Komanda", opc, key="fk_cb_kom",
                                   format_func=lambda kk: kk if kk == "Visas komandas" else f"{da.pilns_nosaukums(kk)} ({int(skaits[kk])})")
            rindas_cb = cb if izv_kom == "Visas komandas" else [r for r in cb if r["komanda"] == izv_kom]
            rindas_cb = sorted(rindas_cb, key=lambda r: (r["datums"], r["game_id"]), reverse=True)    # secīgi pēc notikuma laika (jaunākās vispirms)
            # lapošana pa 10 spēlēm; mainot komandu, sāk no 1. lapas
            if st.session_state.get("fk_cb_pedeja_kom") != izv_kom:
                st.session_state["fk_cb_pedeja_kom"] = izv_kom
                st.session_state["fk_cb_lapa"] = 1
            lapas_n = max(1, -(-len(rindas_cb) // CB_LAPA))
            lapa = min(max(1, st.session_state.get("fk_cb_lapa", 1)), lapas_n)
            rn = ""
            for r in rindas_cb[(lapa - 1) * CB_LAPA: lapa * CB_LAPA]:
                kom, pret = r["komanda"], r["pretinieks"]
                h_, a_ = r["gala"].split(":")
                savi, pretv = (h_, a_) if r["majas"] else (a_, h_)
                db = r["deficita_rezultats"].split(":") if r["deficita_rezultats"] else ["", ""]
                d_savi, d_pret = (db[0], db[1]) if r["majas"] else (db[1], db[0])
                rn += (f'<div class="fk-r"><span class="ks-d">{dt_html(SAKUMI.get(r["game_id"]) if SAKUMI else None, r["datums"])}</span>'
                       f'<span class="ks-o"><img src="{e(da.logo_url(kom))}" alt="">{e(da.pilns_nosaukums(kom))}'
                       f'<span class="ks-v">{"vs" if r["majas"] else "@"}</span><img src="{e(da.logo_url(pret))}" alt="" title="{e(da.pilns_nosaukums(pret))}"></span>'
                       f'<span class="fk-def" title="Lielākais deficīts: {d_savi}:{d_pret}, {r["deficita_brids"][0]}. periodā {r["deficita_brids"][1]}">−{r["max_deficits"]}</span>'
                       f'<a class="ks-s" href="{e(speles_saite(r["game_id"]))}" target="_blank" rel="noopener">{savi}:{pretv}{(" " + r["beigas"]) if r["beigas"] != "REG" else ""}</a>'
                       f'<span class="ks-z">{rez_zime(fakti_rez_kods(r))}</span></div>')
            st.markdown(f'<div class="ks">{rn}</div>', unsafe_allow_html=True)
            if lapas_n > 1:
                st.markdown(f'<div class="fk-liga">Lapa {lapa} no {lapas_n} · spēles {(lapa - 1) * CB_LAPA + 1}–{min(lapa * CB_LAPA, len(rindas_cb))} no {len(rindas_cb)}</div>',
                            unsafe_allow_html=True)
                with st.container(key="pgr_fk_cb"):
                    for nr in range(1, lapas_n + 1):
                        st.button(str(nr), key=f"fk_cb_l{nr}", type="primary" if nr == lapa else "secondary",
                                  on_click=lambda n_=nr: st.session_state.__setitem__("fk_cb_lapa", n_))

    # --- SHUTOUT: vārtsargu sausās sērijas ≥ 120 min (aktīvās; pārtrauktā paliek līdz vārtsarga nākamajai spēlei) ---
    ser = sausas_serijas_dati(VERSIJA, SEZ_DALA)
    akt_n = sum(1 for x in ser if x["aktiva"])
    with st.expander(f"SHUTOUT · {akt_n} {'aktīva sērija' if akt_n == 1 else 'aktīvas sērijas'} (vārtsargs bez ielaistiem vārtiem ≥ 120 min)"):
        if not ser:
            st.markdown('<div class="fk-liga">Pašlaik nevienam vārtsargam nav sausās sērijas, kas ilgāka par 120 minūtēm.</div>', unsafe_allow_html=True)
        else:
            rn = ""
            for x in ser:
                mm = f"{x['sek'] // 60}:{x['sek'] % 60:02d}"
                if x["aktiva"]:
                    stat = f'<span class="fk-ser akt" title="Sērija turpinās kopš {pd.Timestamp(x["sakums"]):%d.%m.}">{mm} min</span>'
                    pie = f"aktīva · kopš {pd.Timestamp(x['sakums']):%d.%m.}" if x.get("sakums") else "aktīva"
                else:
                    stat = f'<span class="fk-ser" title="Sērija pārtraukta">{mm} min</span>'
                    pie = f"pārtraukta {pd.Timestamp(x['partraukta']):%d.%m.} · {x['partraukta_brids']}"
                rn += (f'<div class="fk-r"><span class="ks-d">{dt_html(None, x["pedeja_spele"])}</span>'
                       f'<span class="ks-o">{spel_foto_html(x["playerId"], x["komanda"], x["vards"]).replace("ld-foto", "fk-foto")}'
                       f'{e(x["vards"])}<img src="{e(da.logo_url(x["komanda"]))}" alt="" title="{e(da.pilns_nosaukums(x["komanda"]))}"></span>'
                       f'<span class="fk-pie">{e(pie)}</span>{stat}</div>')
            st.markdown(f'<div class="ks">{rn}</div>', unsafe_allow_html=True)

    # --- signāls (agrāk "Izcēlumi"): komandas, kas kādā rādītājā ļoti atšķiras no līgas ---
    izc = fakti.izcelumi(ier)
    st.markdown('<p class="ld-h">Signāls</p>', unsafe_allow_html=True)
    if izc:
        st.markdown('<div class="fk-izc">' + "".join(
            f'<div class="fk-iz {"aug" if x["augstak"] else "zem"}"><img src="{e(da.logo_url(x["komanda"]))}" alt="">'
            f'<div><b>{e(da.pilns_nosaukums(x["komanda"]))}</b><span>{e(x["teksts"])}</span></div></div>' for x in izc) + "</div>",
            unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="fk-liga">Pagaidām neviena komanda būtiski neizceļas. Signālam vajag vismaz {fakti.IZCELUMA_MIN_SP} spēles situācijā '
                    f'un vismaz {int(fakti.IZCELUMA_MIN_STARP * 100)} procentpunktu atšķirību no līgas vidējā.</div>', unsafe_allow_html=True)
    st.download_button("Lejupielādēt datus (JSON)", data=js, file_name="nhl_fakti.json", mime="application/json", key="fakti_json")


CB_LAPA = 10        # comebacks sarakstā spēles vienā lapā


def fakti_rez_kods(r):
    return {"REG": "W", "OT": "OTW", "SO": "SOW"}.get(r["beigas"], "W")


# ============================================================================
# LAPAS: MAZĀKUMS UN OT / SO
# ============================================================================
def _apakskopa_pari(scope, n):
    """(game_id, komanda) pāri, kas ietilpst izvēlētajā atlasē (mājās/viesos, pēdējās N)."""
    sub_ = da.filtret(DF, scope, n)
    return set(zip(sub_["game_id"], sub_["komanda"])), sub_


def _varti_df():
    v = ielasit_papildu("varti", VERSIJA)
    return v if v is not None and not v.empty else None


def top_kartes_html(kartes, top=10):
    """
    Topu kartītes (kā Spēlētāju statistikā): līderis ar foto/logo, 2.–3. vieta un “Rādīt top 10”.
    kartes: [(nosaukums, [(vārds, vērtība_teksts, piezīme, foto_html)])] – foto_html līderim (var būt "").
    """
    e = _html.escape
    out = ""
    for nos, saraksts in kartes:
        if not saraksts:
            continue
        v0 = saraksts[0]
        def tip_(r):                                     # papildinformācija, uzvedot uz vērtības (piem., 12/13 izturēti)
            return f' class="ld-tip" data-tip="{e(r[4])}" title="{e(r[4])}" tabindex="0"' if len(r) > 4 and r[4] else ""
        rinda_ = lambda n, r: f'<div class="ld-c"><span>{n}. {e(r[0])}</span><b{tip_(r)}>{e(r[1])}</b></div>'   # noqa: E731
        citi = "".join(rinda_(i + 2, r) for i, r in enumerate(saraksts[1:3]))
        vel = "".join(rinda_(i + 4, r) for i, r in enumerate(saraksts[3:top]))
        izv = (f'<details class="ld-x"><summary><span class="ld-a">Rādīt top {top} ▾</span><span class="ld-z">Paslēpt ▴</span></summary>{vel}</details>'
               if vel else "")
        foto = v0[3] if len(v0) > 3 else ""
        out += (f'<div class="kpi ld-k"><div class="ld-top">{foto}<div class="kpi-l">{e(nos)}</div><div class="kpi-v">{e(v0[1])}</div>'
                f'<div class="ld-v">{e(v0[0])}<span>{e(v0[2])}</span></div></div>{citi}{izv}</div>')
    return f'<div class="kpi-grid">{out}</div>' if out else ""


def komandas_logo_foto(kods):
    """Komandas logo apaļajā līdera vietā (komandu topiem)."""
    return (f'<div class="ld-foto ld-logo" role="img" aria-label="{_html.escape(kods)}">'
            f'<img class="ld-logo-img" src="{_html.escape(da.logo_url(kods))}" alt=""></div>')


def spelētaju_situacijas_topi(stiprums, pari, perioda_tips="REG", top=10):
    """
    Spēlētāju topi no vārtu datiem (vārti, piespēles, punkti) noteiktā situācijā: "pp" vairākums, "sh" mazākums, None = jebkura.
    perioda_tips "REG" (pamatlaiks) vai "OT". Atgriež DataFrame: playerId, vards, komanda, G, A, P.
    """
    v = _varti_df()
    if v is None:
        return pd.DataFrame()
    m = (v["period_type"].astype(str).str.upper() == perioda_tips)
    if stiprums:
        m &= v["strength"].astype(str).str.lower() == stiprums
    m &= pd.Series([(gi, kk) in pari for gi, kk in zip(v["game_id"], v["komanda"])], index=v.index)
    x = v[m]
    if x.empty:
        return pd.DataFrame()
    ier = pd.concat([x[["scorer_id", "scorer", "komanda"]].set_axis(["pid", "vards", "komanda"], axis=1).assign(G=1, A=0),
                     x[["assist1_id", "assist1", "komanda"]].set_axis(["pid", "vards", "komanda"], axis=1).assign(G=0, A=1),
                     x[["assist2_id", "assist2", "komanda"]].set_axis(["pid", "vards", "komanda"], axis=1).assign(G=0, A=1)])
    ier = ier[ier["pid"].notna() & (ier["vards"].astype(str) != "")]
    if ier.empty:
        return pd.DataFrame()
    t = ier.groupby(["pid", "komanda"]).agg(vards=("vards", "last"), G=("G", "sum"), A=("A", "sum")).reset_index()
    t["P"] = t["G"] + t["A"]
    sk_ = ielasit_papildu("speletaji", VERSIJA)              # pilni vārdi no spēlētāju datiem
    if sk_ is not None and not sk_.empty:
        pilni = sk_.drop_duplicates("playerId", keep="last").set_index("playerId")["vards"]
        t["vards"] = [pilni.get(int(pid), v_) if pd.notna(pid) else v_ for pid, v_ in zip(t["pid"], t["vards"])]
    return t


def spel_kartes(t, kol, nos, piez_f=lambda r: "", top=10):
    """Viena topa kartīte no spēlētāju tabulas: [(vārds (komanda), vērtība, piezīme, foto)]."""
    if t is None or t.empty or kol not in t.columns:
        return (nos, [])
    t = t[t[kol] > 0].sort_values([kol, "P", "G"], ascending=False, kind="stable").head(top)
    rindas = []
    for n, r in enumerate(t.itertuples()):
        rindas.append((f"{r.vards} ({r.komanda})", f"{int(getattr(r, kol))}", piez_f(r), spel_foto_html(r.pid, r.komanda, r.vards) if n == 0 else ""))
    return (nos, rindas)


def kom_kartes(g, kol, nos, fmt, piez_f=lambda k: "", aug=True, top=10, filtrs=None, tip_f=None, seciba=()):
    """
    Viena topa kartīte no komandu tabulas (līderim logo). tip_f(k): paskaidrojums uz vērtības visām vietām (piem., procentiem).
    seciba: papildu kārtošanas atslēgas vienādām vērtībām [(kolonna, augstāks_labāk)], piem., win % vienādiem – vairāk uzvaru augstāk
    (4 no 4 pirms 1 no 1). Pēc tām – komandas nosaukums (stabili).
    """
    if g is None or g.empty or kol not in g.columns:
        return (nos, [])
    x = g if filtrs is None else g[filtrs(g)]
    x = x[x[kol].notna()]
    atsl = [(kol, aug)] + [(k_, a_) for k_, a_ in seciba if k_ in x.columns]
    x = x.sort_index().sort_values([k_ for k_, _ in atsl], ascending=[not a_ for _, a_ in atsl], kind="stable").head(top)
    return (nos, [(da.pilns_nosaukums(k), fmt(v), piez_f(k), komandas_logo_foto(k) if n == 0 else "", tip_f(k) if tip_f else "")
                  for n, (k, v) in enumerate(x[kol].items())])


def otso_kopsavilkums(scope="Visas", n=None):
    """Papildlaika (OT) un pēcspēles metienu (SO) statistika katrai komandai izvēlētajā atlasē."""
    pari, sub_ = _apakskopa_pari(scope, n)
    if sub_.empty:
        return pd.DataFrame()
    r = RAW.set_index("game_id")
    def no_raw(row, kol):
        if row.game_id not in r.index:
            return np.nan
        g = r.loc[row.game_id]
        if isinstance(g, pd.DataFrame):
            g = g.iloc[0]
        puse, pret = ("home", "away") if row.majas == 1 else ("away", "home")
        return g.get(f"{puse}_{kol}"), g.get(f"{pret}_{kol}")
    x = sub_.copy()
    vals = [no_raw(row, "ot") for row in x.itertuples()]
    x["g_ot"] = [v[0] if isinstance(v, tuple) else np.nan for v in vals]
    x["z_ot"] = [v[1] if isinstance(v, tuple) else np.nan for v in vals]
    vals = [no_raw(row, "sog_ot") for row in x.itertuples()]
    x["s_ot"] = [v[0] if isinstance(v, tuple) else np.nan for v in vals]
    x["sa_ot"] = [v[1] if isinstance(v, tuple) else np.nan for v in vals]
    b = x["beigas"].astype(str).str.upper()
    x = x.assign(otg=b.isin(["OT", "SO"]).astype(int), ot_w=((x["rez"] == "W") & (b == "OT")).astype(int),
                 ot_l=((x["rez"] != "W") & (b == "OT")).astype(int), so_w=((x["rez"] == "W") & (b == "SO")).astype(int),
                 so_l=((x["rez"] != "W") & (b == "SO")).astype(int))
    ot = x[b.isin(["OT", "SO"])]
    g = x.groupby("komanda").agg(GP=("game_id", "count"), OTG=("otg", "sum"), OT_W=("ot_w", "sum"), OT_L=("ot_l", "sum"),
                                 SO_W=("so_w", "sum"), SO_L=("so_l", "sum"))
    g2 = ot.groupby("komanda").agg(G_OT=("g_ot", "sum"), Z_OT=("z_ot", "sum"), S_OT=("s_ot", "sum"), SA_OT=("sa_ot", "sum"))
    g = g.join(g2, how="left").fillna({"G_OT": 0, "Z_OT": 0, "S_OT": 0, "SA_OT": 0})
    g["W_kopa"] = g["OT_W"] + g["SO_W"]
    g["L_kopa"] = g["OT_L"] + g["SO_L"]
    g["OT_pct"] = g["OTG"] / g["GP"] * 100
    g["W_pct"] = (g["W_kopa"] / g["OTG"] * 100).where(g["OTG"] > 0)
    g["OT_bil"] = g["OT_W"].astype(int).astype(str) + "-" + g["OT_L"].astype(int).astype(str)
    g["SO_bil"] = g["SO_W"].astype(int).astype(str) + "-" + g["SO_L"].astype(int).astype(str)
    g["Kopa_bil"] = g["W_kopa"].astype(int).astype(str) + "-" + g["L_kopa"].astype(int).astype(str)
    return g


def lapa_otso():
    lapas_virsraksts("ot-so")
    augsa = st.container()                                 # topi (aizpildās pēc filtru nolasīšanas, bet tiek rādīti virs tiem)
    with st.container(key="frinda_otso"):
        scope = sledzis("Spēles", ["Mājās", "Izbraukumā"], "Visas", key="otso_s")
        logs = sledzis("Laika posms", ["Pēdējās 5", "Pēdējās 10"], "Visa sezona", key="otso_n")
    n = LOGI[logs]
    g = otso_kopsavilkums(scope, n)
    if g.empty:
        st.info("Šim skatam datu nav.")
        return
    # topi (komandas ar logo, spēlētāji ar foto)
    kartes = [kom_kartes(g, "W_kopa", "OT win + SO win", lambda v: f"{int(v)}", lambda k: f" · bilance {g.loc[k, 'Kopa_bil']}",
                         seciba=[("L_kopa", False), ("OT_W", True)]),
              kom_kartes(g, "OTG", "Visbiežāk līdz papildlaikam", lambda v: f"{int(v)}", lambda k: f" · {g.loc[k, 'OT_pct']:.0f}% spēļu",
                         seciba=[("OT_pct", True)]),
              kom_kartes(g, "W_pct", "Win % OT/SO", lambda v: f"{v:.0f}%", lambda k: f" · {int(g.loc[k, 'OTG'])} sp.", filtrs=lambda x: x["OTG"] > 0,
                         seciba=[("W_kopa", True), ("OT_W", True)],
                         tip_f=lambda k: f"{int(g.loc[k, 'W_kopa'])} win no {int(g.loc[k, 'OTG'])} spēlēm līdz papildlaikam")]
    pari, _ = _apakskopa_pari(scope, n)
    to = spelētaju_situacijas_topi(None, pari, "OT")
    kartes += [spel_kartes(to, "G", "Vārti papildlaikā"), spel_kartes(to, "P", "Punkti papildlaikā")]
    with augsa:
        st.markdown('<p class="ld-h">Topi</p>' + top_kartes_html(kartes), unsafe_allow_html=True)
    tabula(g, {"GP": "Sp.", "OTG": "Līdz papildl.", "OT_pct": "Papildl. %", "OT_bil": "OT W-L", "SO_bil": "SO W-L", "Kopa_bil": "Kopā W-L",
               "W_pct": "Win %", "G_OT": "Gūti OT", "Z_OT": "Ielaisti OT", "S_OT": "Metieni OT", "SA_OT": "Pret. metieni OT"},
           sort_col=["W_kopa", "L_kopa", "OT_W"], ascending=[False, True, False],
           vienadiem={"OT_bil": [("OT_W", True), ("OT_L", False)], "SO_bil": [("SO_W", True), ("SO_L", False)],
                      "Kopa_bil": [("W_kopa", True), ("L_kopa", False)], "W_pct": [("W_kopa", True), ("L_kopa", False)],
                      "OTG": [("W_kopa", True)], "OT_pct": [("OTG", True)], "GP": [("W_kopa", True)],
                      "G_OT": [("Z_OT", False)], "Z_OT": [("G_OT", False)], "S_OT": [("G_OT", True)], "SA_OT": [("Z_OT", True)]},
           config={"Papildl. %": st.column_config.NumberColumn(format="%.0f"), "Win %": st.column_config.NumberColumn(format="%.0f")},
           paskaidr={"Līdz papildl.": "Spēles, kas pēc pamatlaika bija neizšķirtas (papildlaiks un/vai metienu sērija)",
                     "Papildl. %": "Cik % spēļu aizgāja līdz papildlaikam", "OT W-L": "OT win – OT loss (spēles, kas izšķīrās papildlaikā)",
                     "SO W-L": "SO win – SO loss (pēcspēles metienu sērijas)", "Kopā W-L": "(OT win + SO win) – (OT loss + SO loss)",
                     "Win %": "OT win un SO win daļa spēlēs, kas aizgāja līdz papildlaikam", "Gūti OT": "Papildlaikā gūtie vārti",
                     "Ielaisti OT": "Papildlaikā ielaistie vārti", "Metieni OT": "Metieni vārtos papildlaikā", "Pret. metieni OT": "Pretinieka metieni papildlaikā"})


# ============================================================================
# LAPA: xG (paredzamie vārti) – komandas, spēlētāji, vārtsargi; tikai pamatlaiks, bez tukšajiem vārtiem
# ============================================================================
XG_BISTAMS = 0.09                 # "bīstams metiens" (high-danger) – xG ≥ 0.09: ~ceturtā daļa metienu, ≈ katrs 7. kļūst par vārtiem
                                  # (tāds pats slieksnis kā onice.py / shorts.py; proporcija atbilst Natural Stat Trick HD iespējām)
XG_SASTAVI = {"Visi": (None, None), "5v5": ("5v5", "5v5"), "Vairākums": ("PP", "SH"), "Mazākums": ("SH", "PP")}   # (savi metieni, pretinieka metieni)

XG_PASKAIDROJUMS = """
**Kas ir xG (expected goals, paredzamie vārti)?** Katram metienam, kas nav bloķēts (vārtos, garām vai vārti), modelis piešķir varbūtību
kļūt par vārtiem – pēc tā, **no kurienes un kā** metiens izdarīts: attālums un leņķis pret vārtiem, metiena veids (plaukstas, uzsitiens,
pārmetiens u.c.), vai tas ir atlēciens, ātrais uzbrukums un sastāvs (5 pret 5, vairākums, mazākums). Piemēram, metiens no zilās līnijas ≈ 0.03,
atlēciens no vārtu priekšas ≈ 0.25–0.35. Saskaitot visus komandas metienus, iegūst, **cik vārtus komanda “būtu pelnījusi” gūt** pēc savu iespēju kvalitātes.
Modelis apmācīts uz iepriekšējo 3 sezonu metieniem (~240 000 metienu). Tukšie vārti un metienu sērijas netiek skaitīti, tikai pamatlaiks.

**Kāpēc tas noder?** Vārti hokejā ir reti un ļoti nejauši (rikošets, vārtsarga kļūda, stabiņš). xG mēra to, kas ir komandas kontrolē – **cik
labas iespējas tā rada un cik daudz pieļauj**. Tāpēc xG ir stabilāks un labāk paredz nākamās spēles nekā vārti: komanda ar labu xG, bet sliktiem
rezultātiem, parasti uzlabojas, un otrādi.

| Rādītājs | Ko nozīmē | Kā lasīt |
|---|---|---|
| **xG/sp** | Radīto iespēju kvalitāte vidēji spēlē | Vairāk = bīstamāks uzbrukums. Līgā ~2.8–3.0 |
| **xG pret/sp** | Pretiniekam pieļauto iespēju kvalitāte vidēji spēlē | Mazāk = labāka aizsardzība |
| **xG %** | Komandas xG / (komandas xG + pretinieku xG) | Virs 50% – komanda kontrolē spēli; viens no labākajiem formas rādītājiem |
| **xG ±/sp** | xG/sp mīnus xG pret/sp | Cik iespēju ziņā komanda ir pārāka par pretiniekiem vidēji spēlē |
| **Vārti − xG** | Gūtie vārti mīnus xG (kopā) | + = realizē labāk nekā “vajadzētu” (labi metēji vai veiksme), − = neveiksme/slikta realizācija; lieli skaitļi parasti izlīdzinās |
| **Vārtsargi (xG − ielaisti)** | Pretinieku xG mīnus ielaistie vārti (kopā) | + = vārtsargi ielaiž mazāk nekā gaidāms (labi vārtsargi vai veiksme) |
| **xG/metiens** | Vidējā viena metiena kvalitāte | Augstāks = komanda met no labākām pozīcijām, nevis “visu pēc kārtas” |
| **Bīstami/sp** | Metieni ar xG ≥ 0.09 vidēji spēlē (un pret) – ~ceturtā daļa metienu, ≈ katrs 7. kļūst par vārtiem | Īstas vārtu iespējas – atlēcieni, metieni no vārtu priekšas ("high-danger") |
| **PDO** | Metienu realizācija % + atvairīto metienu % (vārtos) | Līgā ≈ 100. Virs ~102 – komandai “veicas” (visticamāk kritīsies), zem ~98 – “neveicas” (visticamāk uzlabosies) |

**Spēlētājiem:** *ixG* – spēlētāja paša metienu xG; *Vārti − ixG* – vai viņš realizē vairāk vai mazāk nekā vidējs spēlētājs no tām pašām pozīcijām
(ilgstoši + ir labiem snaiperiem). **Vārtsargiem:** *GSAx* (goals saved above expected) = xG pret viņu − ielaistie vārti: + = atvairījis vairāk
nekā vidējs vārtsargs tādos pašos metienos – labākais vārtsarga kvalitātes rādītājs.

Mazs spēļu skaits (sezonas sākumā) – rādītāji vēl ļoti svārstās. Sastāva filtrs: *Vairākums* – komandas metieni vairākumā un pretinieka metieni
mazākumā tajās pašās situācijās (un otrādi *Mazākumam*).
"""


@st.cache_data(show_spinner=False)
def metienu_xg_dati(versija, dala=None):
    """Katram neblokētam metienam pamatlaikā – xG (bez tukšajiem vārtiem): game_id, komanda, pretinieks, sastavs, xg, varti, uz_vartiem, bistams, metejs, vartsargs."""
    try:
        import xg as xgm
    except ImportError:
        return None
    m = ielasit_papildu("metieni", versija)
    mod = xgm.ielasit_modeli()
    if m is None or m.empty or not mod:
        return None
    m = m[pd.to_numeric(m["period"], errors="coerce") <= 3].copy()
    m["xg"] = xgm.xg_varbutibas(m, mod)
    m = m[m["xg"].notna()].copy()
    m["game_id"] = pd.to_numeric(m["game_id"], errors="coerce")
    m["varti"] = pd.to_numeric(m["varti"], errors="coerce").fillna(0)
    m["uz_vartiem"] = m["tips"].astype(str).isin(["sog", "goal"]).astype(int)
    m["bistams"] = (m["xg"] >= XG_BISTAMS).astype(int)
    m["metejs"] = pd.to_numeric(m["metejs"], errors="coerce")
    m["vartsargs"] = pd.to_numeric(m["vartsargs"], errors="coerce")
    return m[["game_id", "komanda", "pretinieks", "sastavs", "xg", "varti", "uz_vartiem", "bistams", "metejs", "vartsargs", "x", "y"]]


def _xg_atlase(m, scope, n, sastavs):
    """(savi metieni, pretinieku metieni, spēļu pāri) izvēlētajām komandu spēlēm un sastāvam."""
    sub_ = da.filtret(DF, scope, n)
    pdf = sub_[["game_id", "komanda"]].drop_duplicates()
    pdf = pdf[pdf["game_id"].isin(set(m["game_id"]))]
    savi = m.merge(pdf, on=["game_id", "komanda"])
    pret = m.merge(pdf.rename(columns={"komanda": "pretinieks"}), on=["game_id", "pretinieks"])
    a, b = XG_SASTAVI[sastavs]
    if a:
        savi = savi[savi["sastavs"] == a]
        pret = pret[pret["sastavs"] == b]
    return savi, pret, pdf


def xg_komandu_tabula(m, scope, n, sastavs):
    savi, pret, pdf = _xg_atlase(m, scope, n, sastavs)
    if pdf.empty:
        return pd.DataFrame()
    t = pd.DataFrame({"GP": pdf.groupby("komanda").size()})
    gs = savi.groupby("komanda").agg(xGF=("xg", "sum"), GF=("varti", "sum"), SF=("uz_vartiem", "sum"), MF=("xg", "size"), HDF=("bistams", "sum"))
    gp = pret.groupby("pretinieks").agg(xGA=("xg", "sum"), GA=("varti", "sum"), SA=("uz_vartiem", "sum"), MA=("xg", "size"), HDA=("bistams", "sum"))
    t = t.join(gs).join(gp).fillna(0)
    t["xGF_sp"], t["xGA_sp"] = t["xGF"] / t["GP"], t["xGA"] / t["GP"]
    t["xG_pct"] = (t["xGF"] / (t["xGF"] + t["xGA"]).where((t["xGF"] + t["xGA"]) > 0) * 100)
    t["xGd_sp"] = t["xGF_sp"] - t["xGA_sp"]
    t["G_sp"], t["GA_sp"] = t["GF"] / t["GP"], t["GA"] / t["GP"]
    t["real"] = t["GF"] - t["xGF"]
    t["gsax"] = t["xGA"] - t["GA"]
    t["kval"] = (t["xGF"] / t["MF"]).where(t["MF"] > 0)
    t["HD_sp"], t["HDA_sp"] = t["HDF"] / t["GP"], t["HDA"] / t["GP"]
    sh = (t["GF"] / t["SF"]).where(t["SF"] > 0)
    sv = (1 - t["GA"] / t["SA"]).where(t["SA"] > 0)
    t["PDO"] = (sh + sv) * 100
    sez = da.kopsavilkums(DF, "Visas", None)
    t["sez_PTS"] = sez["PTS"].reindex(t.index)
    t.index.name = "komanda"
    return t


def lapa_xg():
    lapas_virsraksts("xg")
    m = metienu_xg_dati(VERSIJA, SEZ_DALA)
    if m is None or m.empty:
        st.info("xG datiem vajag metienu datus (sezonas/metieni.csv) un xG modeli (sezonas/vesture/xg_modelis.json).")
        return
    augsa = st.container()
    with st.expander("Kas ir xG un kā lasīt šo sadaļu", expanded=False):
        st.markdown(XG_PASKAIDROJUMS)
    with st.container(key="frinda_xg"):
        skats = izvele("Skats", ["Komandas", "Spēlētāji", "Vārtsargi"], key="xg_skats")
        sastavs = izvele("Sastāvs", list(XG_SASTAVI), key="xg_sast")
        scope = sledzis("Spēles", ["Mājās", "Izbraukumā"], "Visas", key="xg_s")
        logs = sledzis("Laika posms", ["Pēdējās 5", "Pēdējās 10"], "Visa sezona", key="xg_n")
    n = LOGI[logs]
    t = xg_komandu_tabula(m, scope, n, sastavs)
    if t.empty:
        st.info("Šim skatam datu nav.")
        return
    f2 = lambda v: _sk(v, 2)                                                                       # noqa: E731
    kartes = [kom_kartes(t, "xG_pct", "Labākā xG %", lambda v: f"{v:.1f}%", lambda k: f" · {t.loc[k, 'xGF']:.1f} : {t.loc[k, 'xGA']:.1f}",
                         seciba=[("xGd_sp", True), ("sez_PTS", True)],
                         tip_f=lambda k: f"xG {t.loc[k, 'xGF']:.1f} radīti, {t.loc[k, 'xGA']:.1f} pieļauti {int(t.loc[k, 'GP'])} spēlēs"),
              kom_kartes(t, "xGF_sp", "Bīstamākais uzbrukums (xG/sp)", f2, lambda k: f" · gūti {_sk(t.loc[k, 'G_sp'], 2)}/sp", seciba=[("xG_pct", True)]),
              kom_kartes(t, "xGA_sp", "Labākā aizsardzība (xG pret/sp)", f2, lambda k: f" · ielaisti {_sk(t.loc[k, 'GA_sp'], 2)}/sp", aug=False,
                         seciba=[("xG_pct", True)]),
              kom_kartes(t, "real", "Realizē virs xG", lambda v: f"{v:+.1f}", lambda k: f" · {int(t.loc[k, 'GF'])} vārti no {t.loc[k, 'xGF']:.1f} xG",
                         seciba=[("xG_pct", True)], tip_f=lambda k: "Gūti vairāk nekā paredzēts – labi metēji vai veiksme (bieži izlīdzinās)"),
              kom_kartes(t, "real", "Realizē zem xG (var uzlaboties)", lambda v: f"{v:+.1f}", lambda k: f" · {int(t.loc[k, 'GF'])} vārti no {t.loc[k, 'xGF']:.1f} xG",
                         aug=False, seciba=[("xG_pct", True)], tip_f=lambda k: "Gūti mazāk nekā paredzēts – nākotnē parasti tuvojas xG"),
              kom_kartes(t, "PDO", "Visvairāk “veicas” (PDO)", lambda v: f"{v:.1f}", lambda k: f" · {int(t.loc[k, 'GP'])} sp.", seciba=[("xG_pct", False)],
                         tip_f=lambda k: "Realizācija % + atvairīto metienu %. Virs ~102 – rezultāti labāki par spēli, visticamāk kritīsies")]
    if sastavs == "Vairākums":                 # speciālās situācijas: xG % un PDO nav jēgpilni – tikai uzbrukums vairākumā
        kartes = [kartes[1], kartes[3], kartes[4]]
        kartes[0] = (kartes[0][0].replace("Bīstamākais uzbrukums", "Bīstamākais vairākums"), kartes[0][1])
    elif sastavs == "Mazākums":                # tikai aizsardzība mazākumā
        kartes = [kartes[2]]
        kartes[0] = (kartes[0][0].replace("Labākā aizsardzība", "Labākais mazākums"), kartes[0][1])
    with augsa:
        st.markdown('<p class="ld-h">Topi</p>' + top_kartes_html(kartes), unsafe_allow_html=True)

    if skats == "Komandas":
        tabula(t, {"GP": "Sp.", "xGF_sp": "xG/sp", "xGA_sp": "xG pret/sp", "xG_pct": "xG %", "xGd_sp": "xG ±/sp", "G_sp": "Vārti/sp",
                   "real": "Vārti − xG", "gsax": "Vārtsargi (xG − ielaisti)", "kval": "xG/metiens", "HD_sp": "Bīstami/sp", "HDA_sp": "Bīstami pret/sp",
                   "PDO": "PDO"},
               sort_col=({"Vairākums": ["xGF_sp", "xG_pct", "sez_PTS"], "Mazākums": ["xGA_sp", "xG_pct", "sez_PTS"]}.get(sastavs, ["xG_pct", "xGd_sp", "sez_PTS"])),
               ascending=([True, False, False] if sastavs == "Mazākums" else False),
               prog={"xG_pct": (30, 70)},
               formati={"xGF_sp": "{:.2f}", "xGA_sp": "{:.2f}", "xG_pct": "{:.1f}", "xGd_sp": "{:+.2f}", "G_sp": "{:.2f}", "real": "{:+.1f}",
                        "gsax": "{:+.1f}", "kval": "{:.3f}", "HD_sp": "{:.1f}", "HDA_sp": "{:.1f}", "PDO": "{:.1f}"},
               vienadiem={"xG_pct": [("xGd_sp", True), ("sez_PTS", True)], "xGF_sp": [("xG_pct", True)], "xGA_sp": [("xG_pct", False)],
                          "xGd_sp": [("xG_pct", True)], "real": [("xG_pct", True)], "gsax": [("xG_pct", True)], "PDO": [("xG_pct", False)],
                          "HD_sp": [("xGF_sp", True)], "HDA_sp": [("xGA_sp", True)], "kval": [("xGF_sp", True)], "GP": [("sez_PTS", True)]},
               paskaidr={"Sp.": "Spēles ar metienu datiem izvēlētajā atlasē",
                         "xG/sp": "Paredzamie vārti vidēji spēlē – cik bīstamas iespējas komanda rada (vairāk = labāk)",
                         "xG pret/sp": "Pretinieku paredzamie vārti vidēji spēlē – cik bīstamas iespējas komanda pieļauj (mazāk = labāk)",
                         "xG %": "Komandas xG daļa no visiem xG tās spēlēs. Virs 50% – komanda kontrolē spēli",
                         "xG ±/sp": "xG/sp mīnus xG pret/sp",
                         "Vārti/sp": "Faktiski gūtie vārti vidēji spēlē (no metieniem, bez tukšajiem vārtiem)",
                         "Vārti − xG": "Gūti mīnus paredzētie (kopā): + realizē virs gaidītā (labi metēji vai veiksme), − zem gaidītā",
                         "Vārtsargi (xG − ielaisti)": "Pretinieku xG mīnus ielaistie vārti (kopā): + vārtsargi ielaiž mazāk nekā gaidāms",
                         "xG/metiens": "Vidējā metiena kvalitāte (xG uz vienu neblokētu metienu)",
                         "Bīstami/sp": f"Metieni ar xG ≥ {XG_BISTAMS:.2f} vidēji spēlē – īstas vārtu iespējas",
                         "Bīstami pret/sp": f"Pretinieka metieni ar xG ≥ {XG_BISTAMS:.2f} vidēji spēlē",
                         "PDO": "Realizācija % + atvairīto metienu % (vārtos). Līgā ≈ 100; virs ~102 – veicas, zem ~98 – neveicas"})
        st.caption({"Vairākums": "Secība: xG/sp vairākumā (bīstamākais vairākums augšā). xG % un PDO speciālajās situācijās nav jēgpilni.",
                    "Mazākums": "Secība: xG pret/sp mazākumā (mazāk = labāk). xG % un PDO speciālajās situācijās nav jēgpilni."}.get(
            sastavs, "Secība: xG %; vienādiem – xG ±/sp, tad komandas punkti sezonā.") + " Vairāk paskaidrojumu – “Kas ir xG un kā lasīt šo sadaļu”.")
        return

    savi, pret, pdf = _xg_atlase(m, scope, n, sastavs)
    komandas = ["Visas komandas"] + sorted(da.KOMANDAS)
    kom = st.selectbox("Komanda", komandas, key="xg_kom", format_func=lambda x: x if x == "Visas komandas" else komandas_etikete(x))
    if skats == "Spēlētāji":
        x = savi if kom == "Visas komandas" else savi[savi["komanda"] == kom]
        if x.empty:
            st.info("Šim skatam datu nav.")
            return
        g = x.groupby("metejs").agg(Komanda=("komanda", "last"), Metieni=("xg", "size"), Vartos=("uz_vartiem", "sum"), G=("varti", "sum"),
                                    ixG=("xg", "sum"), Bistami=("bistams", "sum"), GP=("game_id", "nunique"))
        sk_ = ielasit_papildu("speletaji", VERSIJA)
        vardi = sk_.drop_duplicates("playerId", keep="last").set_index("playerId")["vards"] if sk_ is not None and not sk_.empty else pd.Series(dtype=str)
        g["Spēlētājs"] = [vardi.get(int(p), str(int(p))) if pd.notna(p) else "–" for p in g.index]
        g["G_ixG"] = g["G"] - g["ixG"]
        g["ixG_sp"] = g["ixG"] / g["GP"]
        g["kval"] = g["ixG"] / g["Metieni"]
        g = g.sort_values(["ixG", "G", "Metieni"], ascending=False).head(60).reset_index(drop=True)
        g.insert(0, "#", range(1, len(g) + 1))
        g["Komanda"] = g["Komanda"].map(da.logo_url)
        rtabula(g[["#", "Spēlētājs", "Komanda", "GP", "Metieni", "Vartos", "G", "ixG", "G_ixG", "ixG_sp", "kval", "Bistami"]], hide_index=True,
                column_config={"Komanda": st.column_config.ImageColumn("", width="small"), "GP": st.column_config.NumberColumn("Sp."),
                               "Vartos": st.column_config.NumberColumn("Vārtos"), "G": st.column_config.NumberColumn("Vārti"),
                               "ixG": st.column_config.NumberColumn("ixG", format="%.2f"), "G_ixG": st.column_config.NumberColumn("Vārti − ixG", format="%+.2f"),
                               "ixG_sp": st.column_config.NumberColumn("ixG/sp", format="%.2f"), "kval": st.column_config.NumberColumn("xG/metiens", format="%.3f"),
                               "Bistami": st.column_config.NumberColumn("Bīstami")},
                paskaidr={"Sp.": "Spēles, kurās spēlētājs izdarījis vismaz vienu metienu (izvēlētajā atlasē)",
                          "Metieni": "Neblokētie metieni (vārtos, garām un vārti), pamatlaikā", "Vārtos": "Metieni vārtos (ieskaitot vārtus)",
                          "ixG": "Spēlētāja paša metienu paredzamie vārti – cik vārtus viņš “būtu pelnījis” gūt",
                          "Vārti − ixG": "+ realizē labāk nekā vidējs spēlētājs no tām pašām pozīcijām (snaiperis vai veiksme), − sliktāk",
                          "ixG/sp": "ixG vidēji spēlē", "xG/metiens": "Vidējā metiena kvalitāte – augstāks = met no bīstamākām vietām",
                          "Bīstami": f"Metieni ar xG ≥ {XG_BISTAMS:.2f}"})
        st.caption("Top 60 pēc ixG. Kārtot var ar pogu “Kārtot”.")
        return

    # vārtsargi: GSAx
    x = pret[pret["vartsargs"].notna()]
    if kom != "Visas komandas":
        x = x[x["pretinieks"] == kom]
    if x.empty:
        st.info("Šim skatam datu nav.")
        return
    g = x.groupby("vartsargs").agg(Komanda=("pretinieks", "last"), Metieni=("xg", "size"), SA=("uz_vartiem", "sum"), GA=("varti", "sum"),
                                   xGA=("xg", "sum"), Bistami=("bistams", "sum"), GP=("game_id", "nunique"))
    vg_ = ielasit_papildu("vartsargi", VERSIJA)
    vardi = vg_.drop_duplicates("playerId", keep="last").set_index("playerId")["vards"] if vg_ is not None and not vg_.empty else pd.Series(dtype=str)
    g["Vārtsargs"] = [vardi.get(int(p), str(int(p))) for p in g.index]
    g["GSAx"] = g["xGA"] - g["GA"]
    g["GSAx_sp"] = g["GSAx"] / g["GP"]
    g["sv"] = (1 - g["GA"] / g["SA"]).where(g["SA"] > 0) * 100
    g = g.sort_values(["GSAx", "GP"], ascending=[False, True]).reset_index(drop=True)
    g.insert(0, "#", range(1, len(g) + 1))
    g["Komanda"] = g["Komanda"].map(da.logo_url)
    rtabula(g[["#", "Vārtsargs", "Komanda", "GP", "SA", "GA", "xGA", "GSAx", "GSAx_sp", "sv", "Bistami"]], hide_index=True,
            column_config={"Komanda": st.column_config.ImageColumn("", width="small"), "GP": st.column_config.NumberColumn("Sp."),
                           "SA": st.column_config.NumberColumn("Metieni vārtos"), "GA": st.column_config.NumberColumn("Ielaisti"),
                           "xGA": st.column_config.NumberColumn("xG pret", format="%.2f"), "GSAx": st.column_config.NumberColumn("GSAx", format="%+.2f"),
                           "GSAx_sp": st.column_config.NumberColumn("GSAx/sp", format="%+.2f"), "sv": st.column_config.NumberColumn("Atvairīti %", format="%.1f"),
                           "Bistami": st.column_config.NumberColumn("Bīstami pret")},
            paskaidr={"xG pret": "Paredzamie vārti no visiem metieniem pret šo vārtsargu",
                      "GSAx": "Goals saved above expected = xG pret − ielaisti. + atvairījis vairāk nekā vidējs vārtsargs tādos pašos metienos",
                      "GSAx/sp": "GSAx vidēji spēlē", "Atvairīti %": "Faktiskais atvairīto metienu % (metieni vārtos)",
                      "Bīstami pret": f"Metieni pret vārtsargu ar xG ≥ {XG_BISTAMS:.2f}"})
    st.caption("Secība: GSAx (vārtsargs, kas atvairījis visvairāk virs gaidītā, augšā).")


# ============================================================================
# LAPA: BACK TO BACK (spēles divas dienas pēc kārtas)
# B2B = komanda spēlē divās pēc kārtas esošās dienās pēc ASV austrumu laika (kā skaita NHL). "2. spēle" = spēle bez atpūtas dienas,
# "1. spēle" = spēle, pēc kuras nākamajā dienā ir vēl viena (arī kalendārā ieplānota). Statistika – pamatlaiks, bilance – oficiālā.
# ============================================================================
B2B_TZ = "America/New_York"


def _b2b_grafiks():
    """Visas šīs sezonas komandu spēles (aizvadītās + kalendārā plānotās): game_id, komanda, et (spēles datums ASV austrumu laikā)."""
    rindas = []
    dfv = globals().get("DF_VISS")
    dfv = DF if dfv is None else dfv
    if dfv is not None and not dfv.empty:
        et = pd.to_datetime(dfv["sakums"], utc=True, errors="coerce").dt.tz_convert(B2B_TZ).dt.normalize().dt.tz_localize(None)
        et = et.fillna(pd.to_datetime(dfv["datums"]) - pd.Timedelta(days=1))          # bez laika: Rīgas datums − 1 diena (spēles ASV vakarā)
        rindas.append(pd.DataFrame({"game_id": dfv["game_id"].to_numpy(), "komanda": dfv["komanda"].to_numpy(), "et": et.to_numpy()}))
    if KAL is not None and not KAL.empty:
        et = pd.to_datetime(KAL["sakums_lv"], utc=True, errors="coerce").dt.tz_convert(B2B_TZ).dt.normalize().dt.tz_localize(None)
        et = et.fillna(pd.to_datetime(KAL["datums"], errors="coerce"))
        for puse in ("majas_komanda", "viesu_komanda"):
            rindas.append(pd.DataFrame({"game_id": KAL["game_id"].to_numpy(), "komanda": KAL[puse].to_numpy(), "et": et.to_numpy()}))
    if not rindas:
        return pd.DataFrame(columns=["game_id", "komanda", "et"])
    g = pd.concat(rindas, ignore_index=True).dropna(subset=["et"]).drop_duplicates(["game_id", "komanda"], keep="first")
    return g.sort_values(["komanda", "et", "game_id"]).reset_index(drop=True)


def b2b_atputa():
    """
    Katrai komandas spēlei: atputa (dienas kopš iepriekšējās spēles − 1; 0 = B2B 2. spēle), b2b1 (nākamajā dienā vēl spēle), b2b2,
    un pretinieka atpūta tajā pašā spēlē (pret_atputa, pret_b2b2). Indekss: (game_id, komanda).
    """
    g = _b2b_grafiks()
    if g.empty:
        return g
    gr = g.groupby("komanda")["et"]
    g["atputa"] = (g["et"] - gr.shift(1)).dt.days - 1
    g["b2b1"] = (gr.shift(-1) - g["et"]).dt.days == 1
    g["b2b2"] = g["atputa"] == 0
    pret = g[["game_id", "komanda", "atputa", "b2b2"]].rename(columns={"komanda": "_pk", "atputa": "pret_atputa", "b2b2": "pret_b2b2"})
    g = g.merge(pret, on="game_id", how="left")
    g = g[g["_pk"] != g["komanda"]].drop(columns="_pk")
    return g.set_index(["game_id", "komanda"])


def _b2b_bilance(x):
    """Komandu bilance un vārti dotajām spēlēm (DF rindām)."""
    if x.empty:
        return pd.DataFrame()
    s = x.assign(w=(x["rez"] == "W").astype(int), l=(x["rez"] == "L").astype(int), otl=(x["rez"] == "OTL").astype(int))
    g = s.groupby("komanda")
    out = pd.DataFrame({"sp": g.size(), "W": g["w"].sum(), "L": g["l"].sum(), "OTL": g["otl"].sum(), "PTS": g["pts"].sum(),
                        "G_sp": g["g_reg"].mean(), "Z_sp": g["z_reg"].mean(), "SOG_sp": g["sog_reg"].mean(), "SA_sp": g["sog_pret_reg"].mean(),
                        "G": g["g_reg"].sum(), "Z": g["z_reg"].sum()})
    out["pts_pct"] = out["PTS"] / (2 * out["sp"]) * 100
    out["win_pct"] = out["W"] / out["sp"] * 100
    out["Starpiba"] = out["G"] - out["Z"]
    return out


def lapa_b2b():
    lapas_virsraksts("back-to-back")
    augsa = st.container()
    with st.container(key="frinda_b2b"):
        spele = izvele("Spēle", ["2. spēle (bez atpūtas)", "1. spēle"], key="b2b_sp")
        scope = sledzis("Spēles", ["Mājās", "Izbraukumā"], "Visas", key="b2b_s")
        pret_f = sledzis("Pretinieks", ["Atpūties", "Arī B2B"], "Jebkurš", key="b2b_p")
    atp = b2b_atputa()
    if atp.empty or DF.empty:
        st.info("Šim skatam datu nav.")
        return
    x = da.filtret(DF, scope, None)
    x = x.join(atp[["atputa", "b2b1", "b2b2", "pret_atputa", "pret_b2b2"]], on=["game_id", "komanda"])
    kolonna = "b2b2" if spele.startswith("2.") else "b2b1"
    b2b = x[x[kolonna].fillna(False).astype(bool)]
    if pret_f == "Atpūties":
        b2b = b2b[b2b["pret_atputa"].fillna(-1) >= 1]
    elif pret_f == "Arī B2B":
        b2b = b2b[b2b["pret_b2b2"].fillna(False).astype(bool)]
    citas = x[~x[kolonna].fillna(False).astype(bool)]
    t = _b2b_bilance(b2b)
    c = _b2b_bilance(citas)
    sp_txt = "2. spēlē (bez atpūtas dienas)" if kolonna == "b2b2" else "1. spēlē (nākamajā dienā vēl spēle)"
    with augsa:
        if not t.empty:
            vid_b = (2 * t["W"].sum() + t["OTL"].sum()) / (2 * t["sp"].sum()) * 100
            vid_c = (2 * c["W"].sum() + c["OTL"].sum()) / (2 * c["sp"].sum()) * 100 if not c.empty and c["sp"].sum() else float("nan")
            st.markdown(f'<div class="fk-liga">B2B {sp_txt}: kopā {int(t["sp"].sum())} spēles · līgā <b>{vid_b:.0f}%</b> punktu '
                        f'(citās spēlēs {vid_c:.0f}%) · win {t["W"].sum() / t["sp"].sum() * 100:.0f}%</div>', unsafe_allow_html=True)
    if t.empty:
        st.info("Šādu spēļu vēl nav.")
    else:
        t["pts_citas"] = c["pts_pct"].reindex(t.index)
        t["pts_starp"] = t["pts_pct"] - t["pts_citas"]
        sez = da.kopsavilkums(DF, "Visas", None)                  # visas sezonas bilance – vienādu B2B rādītāju secībai
        t["sez_PTS"] = sez["PTS"].reindex(t.index)
        t["sez_W"] = sez["W"].reindex(t.index)
        kartes = [kom_kartes(t, "pts_pct", "Punkti % B2B spēlēs", lambda v: f"{v:.0f}%", lambda k: f" · {int(t.loc[k, 'W'])}-{int(t.loc[k, 'L'])}-{int(t.loc[k, 'OTL'])}",
                             seciba=[("W", True), ("Starpiba", True), ("sez_PTS", True), ("sez_W", True)],
                             tip_f=lambda k: f"{int(t.loc[k, 'W'])} win, {int(t.loc[k, 'L'])} loss, {int(t.loc[k, 'OTL'])} OT/SO loss {int(t.loc[k, 'sp'])} B2B spēlēs"),
                  kom_kartes(t, "sp", "Visvairāk B2B spēļu", lambda v: f"{int(v)}", lambda k: f" · {t.loc[k, 'pts_pct']:.0f}% punktu",
                             seciba=[("pts_pct", True), ("sez_PTS", True)]),
                  kom_kartes(t, "pts_starp", "Vislabāk tiek galā (pret citām spēlēm)", lambda v: f"{v:+.0f}", lambda k: f" · {t.loc[k, 'pts_pct']:.0f}% pret {t.loc[k, 'pts_citas']:.0f}%",
                             seciba=[("sp", True), ("sez_PTS", True)], filtrs=lambda y: y["pts_starp"].notna(),
                             tip_f=lambda k: f"Punkti % B2B spēlēs mīnus punkti % citās spēlēs (procentpunkti)"),
                  kom_kartes(t, "pts_starp", "Lielākais kritums (pret citām spēlēm)", lambda v: f"{v:+.0f}", lambda k: f" · {t.loc[k, 'pts_pct']:.0f}% pret {t.loc[k, 'pts_citas']:.0f}%",
                             aug=False, seciba=[("sp", True), ("sez_PTS", True)], filtrs=lambda y: y["pts_starp"].notna(),
                             tip_f=lambda k: f"Punkti % B2B spēlēs mīnus punkti % citās spēlēs (procentpunkti)")]
        with augsa:
            st.markdown('<p class="ld-h">Topi</p>' + top_kartes_html(kartes), unsafe_allow_html=True)
        # burbulis uz "Sp.": šīs B2B spēles (jaunākā pirmā)
        burbuli = {}
        for kods, g_ in b2b.sort_values(["datums", "game_id"], ascending=False).groupby("komanda"):
            burbuli[kods] = burbula_html(f"B2B {sp_txt}{vietas_teksts(scope)}", [
                {"teksts": f"{pd.Timestamp(r.datums):%d.%m} {'vs' if r.majas == 1 else '@'} {da.pilns_nosaukums(r.pretinieks)}",
                 "saite": f"({int(r.g_tot)}:{int(r.z_tot)})", "url": speles_saite(r.game_id),
                 "piez": REZ_NOZIME.get(rez_kods(r.rez, r.beigas), "")} for r in g_.itertuples()])
        tabula(t, {"sp": "Sp.", "W": "W", "L": "L", "OTL": "OTL", "pts_pct": "Punkti %", "pts_citas": "Punkti % citās", "pts_starp": "B2B pret citām",
                   "G_sp": "Gūti/sp", "Z_sp": "Ielaisti/sp", "Starpiba": "Vārtu ±", "SOG_sp": "Metieni/sp", "SA_sp": "Pret. metieni/sp"},
               # secība: punkti % B2B spēlēs; vienādiem – vairāk uzvaru, labāka vārtu starpība, tad visas sezonas punkti un uzvaras (nevis alfabēts)
               sort_col=["pts_pct", "W", "Starpiba", "sez_PTS", "sez_W"], ascending=False, burbuli=burbuli,
               prog={"pts_pct": (0, 100)}, formati={"pts_pct": "{:.0f}", "pts_citas": "{:.0f}", "pts_starp": "{:+.0f}", "G_sp": "{:.2f}", "Z_sp": "{:.2f}",
                                                    "Starpiba": "{:+.0f}", "SOG_sp": "{:.1f}", "SA_sp": "{:.1f}"},
               vienadiem={"pts_pct": [("W", True), ("Starpiba", True), ("sez_PTS", True)], "W": [("pts_pct", True), ("sez_PTS", True)],
                          "L": [("pts_pct", False)], "OTL": [("pts_pct", False)], "sp": [("pts_pct", True), ("sez_PTS", True)],
                          "pts_citas": [("sez_PTS", True)], "pts_starp": [("sp", True), ("sez_PTS", True)],
                          "G_sp": [("Starpiba", True)], "Z_sp": [("Starpiba", False)], "Starpiba": [("G_sp", True), ("sez_PTS", True)],
                          "SOG_sp": [("G_sp", True)], "SA_sp": [("Z_sp", True)]},
               paskaidr={"Sp.": f"Cik B2B spēles komanda aizvadījusi ({sp_txt}); uzved, lai redzētu spēles",
                         "W": "Uzvaras šajās B2B spēlēs (arī OT win un SO win)", "L": "Zaudējumi pamatlaikā šajās B2B spēlēs",
                         "OTL": "Zaudējumi papildlaikā vai metienu sērijā (dod 1 punktu)",
                         "Punkti %": "Cik % no iespējamajiem punktiem komanda izcīnīja B2B spēlēs (win = 2, OT/SO loss = 1). Piem., 1-1-0 = 50%",
                         "Punkti % citās": "Tas pats rādītājs visās pārējās šīs sezonas spēlēs (ne B2B) – ar ko salīdzināt",
                         "B2B pret citām": "Punkti % B2B spēlēs mīnus Punkti % citās (procentpunkti). +20 = B2B spēlēs komanda spēlē labāk nekā parasti; "
                                           "−30 = B2B spēlēs ievērojami sliktāk (nogurums)",
                         "Gūti/sp": "Vidēji gūtie vārti B2B spēlē (pamatlaikā)", "Ielaisti/sp": "Vidēji ielaistie vārti B2B spēlē (pamatlaikā)",
                         "Vārtu ±": "Gūto un ielaisto vārtu starpība visās šīs B2B spēlēs kopā (pamatlaikā)",
                         "Metieni/sp": "Vidēji metieni vārtos B2B spēlē (pamatlaikā)", "Pret. metieni/sp": "Pretinieka vidējie metieni vārtos B2B spēlē"})
        st.caption("Secība: Punkti % B2B spēlēs; ja vienāds – vairāk uzvaru, labāka vārtu starpība, tad komandas punkti un uzvaras visā sezonā. "
                   "Mazs spēļu skaits (1–2) ir nejaušs – skaties uz “Sp.” un “B2B pret citām”.")

    # --- nākamās B2B (kalendārs, 7 dienas uz priekšu) ---
    st.markdown('<p class="ld-h">Nākamās B2B (7 dienas)</p>', unsafe_allow_html=True)
    nak = []
    if KAL is not None and not KAL.empty:
        tagad = pd.Timestamp.now(tz=da.LV_TZ)
        k_ = KAL[(KAL["sakums_lv"] > tagad - pd.Timedelta(hours=3)) & (KAL["sakums_lv"] <= tagad + pd.Timedelta(days=7))]
        kal_idx = KAL.set_index("game_id")
        for r in k_.itertuples():
            for kods, majas in ((r.majas_komanda, True), (r.viesu_komanda, False)):
                if (r.game_id, kods) not in atp.index:
                    continue
                a_ = atp.loc[(r.game_id, kods)]
                if not bool(a_["b2b2"]):
                    continue
                # iepriekšējā (1.) spēle: tās pašas komandas spēle dienu iepriekš
                g1 = atp.xs(kods, level="komanda")
                g1 = g1[g1["et"] == a_["et"] - pd.Timedelta(days=1)]
                if g1.empty:
                    continue
                gid1 = g1.index[0]
                if gid1 in kal_idx.index:
                    k1 = kal_idx.loc[gid1]
                    k1 = k1.iloc[0] if isinstance(k1, pd.DataFrame) else k1
                    maj1, pret1, sak1 = k1["majas_komanda"] == kods, (k1["viesu_komanda"] if k1["majas_komanda"] == kods else k1["majas_komanda"]), k1["sakums_lv"]
                else:
                    r1 = RAW_VISS[RAW_VISS["game_id"] == gid1] if "RAW_VISS" in globals() else RAW[RAW["game_id"] == gid1]
                    if r1.empty:
                        continue
                    r1 = r1.iloc[0]
                    maj1, pret1, sak1 = r1["home_team"] == kods, (r1["away_team"] if r1["home_team"] == kods else r1["home_team"]), r1["sakums_lv"]
                pret2 = r.viesu_komanda if majas else r.majas_komanda
                pa = a_["pret_atputa"]
                pret_txt = "arī B2B" if pd.notna(pa) and pa == 0 else (f"atpūties {int(pa)} d." if pd.notna(pa) else "–")
                nak.append({"_s": r.sakums_lv, "Logo": da.logo_url(kods), "Komanda": da.pilns_nosaukums(kods),
                            "1. spēle": f"{i18n.datums(pd.Timestamp(sak1), '%d.%m %H:%M')} {'vs' if maj1 else '@'} {da.pilns_nosaukums(pret1)}",
                            "2. spēle": f"{i18n.datums(pd.Timestamp(r.sakums_lv), '%d.%m %H:%M')} {'vs' if majas else '@'} {da.pilns_nosaukums(pret2)}",
                            "Pretinieks 2. spēlē": pret_txt})
    if nak:
        nd = pd.DataFrame(nak).sort_values(["_s", "Komanda"]).drop(columns="_s").reset_index(drop=True)
        df_html(nd, config={"Logo": st.column_config.ImageColumn("", width="small")}, kartot=False,
                paskaidr={"1. spēle": "Pirmā spēle (laiks pēc Rīgas)", "2. spēle": "Otrā spēle nākamajā dienā (pēc ASV laika) – bez atpūtas",
                          "Pretinieks 2. spēlē": "Vai pretinieks pirms šīs spēles ir atpūties (dienas bez spēles) vai arī spēlē B2B"})
    else:
        st.markdown('<div class="fk-liga">Tuvāko 7 dienu kalendārā B2B spēļu nav.</div>', unsafe_allow_html=True)
    st.caption("B2B (back to back) – komanda spēlē divās dienās pēc kārtas (pēc ASV austrumu laika, kā to skaita NHL). "
               "Vārti un metieni ir pamatlaika; win, loss un punkti – oficiālie rezultāti.")


def lapa_mazakums():
    lapas_virsraksts("penalty-kill")
    augsa = st.container()
    with st.container(key="frinda_mz"):
        scope = sledzis("Spēles", ["Mājās", "Izbraukumā"], "Visas", key="mz_s")
        logs = sledzis("Laika posms", ["Pēdējās 5", "Pēdējās 10"], "Visa sezona", key="mz_n")
    n = LOGI[logs]
    res = da.kopsavilkums(DF, scope, n)
    if res.empty:
        st.info("Šim skatam datu nav.")
        return
    pari, _ = _apakskopa_pari(scope, n)
    v = _varti_df()
    sh = pd.DataFrame()
    if v is not None:
        sh = v[(v["strength"].astype(str).str.lower() == "sh") & (v["period_type"].astype(str).str.upper() == "REG")
               & pd.Series([(gi, kk) in pari for gi, kk in zip(v["game_id"], v["komanda"])], index=v.index)]
    res["SHG"] = sh.groupby("komanda").size() if not sh.empty else 0
    res["SHG"] = res["SHG"].fillna(0)
    res["PK_nosargati"] = res["PP_opp_pret"] - res["PPG_pret"]
    kol = {"PP_opp_pret": "Mazākuma reizes", "PK_nosargati": "Nosargāti", "PPG_pret": "Ielaisti",
           "SHG": "Gūti mazākumā", "PEN_sp": "Noraid/v.", "PK_pct": "PK %"}
    cfg = {"PK %": st.column_config.NumberColumn(format="%.1f"), "Noraid/v.": st.column_config.NumberColumn(format="%.1f")}
    pask = {"PK %": "Nosargāto mazākumu daļa (pamatlaikā)", "Mazākuma reizes": "Cik reizes komanda spēlēja mazākumā (pamatlaikā)",
            "Nosargāti": "Mazākumi bez ielaistiem vārtiem", "Ielaisti": "Mazākumā ielaistie vārti", "Gūti mazākumā": "Mazākumā gūtie vārti (pamatlaikā)",
            "Noraid/v.": "Vidēji saņemtie noraidījumi spēlē (pamatlaikā)"}
    tsh = spelētaju_situacijas_topi("sh", pari)
    kartes = [kom_kartes(res, "PK_pct", "PK % (komandas)", lambda v: f"{v:.1f}%", lambda k: f" · {int(res.loc[k, 'PK_nosargati'])}/{int(res.loc[k, 'PP_opp_pret'])}",
                         filtrs=lambda x: x["PP_opp_pret"] > 0, seciba=[("PK_nosargati", True)],
                         tip_f=lambda k: f"{int(res.loc[k, 'PK_nosargati'])} no {int(res.loc[k, 'PP_opp_pret'])} mazākumiem izturēti"),
              kom_kartes(res, "SHG", "Gūti mazākumā (komandas)", lambda v: f"{int(v)}", filtrs=lambda x: x["SHG"] > 0, seciba=[("PK_pct", True)]),
              spel_kartes(tsh, "P", "Punkti mazākumā", lambda r: f" · {int(r.G)} v. + {int(r.A)} p."),
              spel_kartes(tsh, "G", "Vārti mazākumā")]
    with augsa:
        st.markdown('<p class="ld-h">Topi</p>' + top_kartes_html(kartes), unsafe_allow_html=True)
    tabula(res, kol, sort_col=["PK_pct", "PK_nosargati"], config=cfg, paskaidr=pask,
           vienadiem={"PK_pct": [("PK_nosargati", True)], "PK_nosargati": [("PK_pct", True)], "PPG_pret": [("PP_opp_pret", False)],
                      "PP_opp_pret": [("PPG_pret", False)], "SHG": [("PK_pct", True)], "PEN_sp": [("PK_pct", False)]})


# ============================================================================
# LAPA: KALENDĀRS
# ============================================================================
KAL_CMP_IK = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" '
              'aria-hidden="true"><path d="M7 4 3 8l4 4M3 8h14M17 20l4-4-4-4M21 16H7"/></svg>')


def _kal_laiks(t, h, v, gid):
    """
    Kalendāra laika šūna (kopš v1.1.63): saite uz komandu salīdzinājumu (mājinieki pa kreisi) ar mazu ⇄ ikonu.
    Kopš v1.1.65 pieskārienu pārtver skripts (kalCmp) un nospiež slēpto pogu kals_<spēle> – salīdzinājums atveras tajā pašā cilnē
    bez lapas pārlādes. Saite paliek kā rezerve (jaunā cilnē): target="_self" Streamlit Cloud iframe izraisīja pāradresācijas cilpu.
    """
    e = _html.escape
    tit = e(T("Salīdzināt komandas: {} @ {}", da.pilns_nosaukums(v), da.pilns_nosaukums(h)))
    return HtmlSuna(f'<span class="fb kal-t"><a class="kal-cmp" href="{e(iekseja_saite("compare", teams=f"{h}-{v}"))}" target="_blank" rel="noopener" '
                    f'data-kal="{int(gid)}" title="{tit}"><span>{t:%H:%M}</span>{KAL_CMP_IK}</a></span>')


def _kal_komanda(k):
    """Kalendāra komandas šūna: datorā pilns nosaukums ar saīsinājumu, telefonā logo + saīsinājums."""
    e = _html.escape
    return HtmlSuna(f'<span class="fb kal-k"><img class="tb-logo kal-lg" src="{e(da.logo_url(k))}" alt="">'
                    f'<span class="kal-n">{e(komandas_etikete(k))}</span><span class="kal-a">{e(k)}</span></span>')


def lapa_kalendars():
    lapas_virsraksts("schedule")
    if KAL is None:
        st.warning("Kalendāra fails 'sezonas/nhl_kalendars.csv' nav atrasts (palaid kalendars.py).")
        return
    try:
        _ts = _planotie_ar_statusu(VERSIJA)[1]
        _parb = _ts["lidz"] - timedelta(hours=30)                                                # pārbaudes brīdis
        st.caption(f"Tiesneši pārbaudīti {_parb:%d.%m. %H:%M}"
                   + (f" · ⚠️ {_ts['kluda']}" if _ts.get("kluda") else "")
                   + f". Nākamā pārbaude: {_ts['nakama']}.")
    except Exception:
        pass
    c1, _ = st.columns([1, 2])
    dienas = c1.slider("Cik dienas uz priekšu", 1, 14, 5, key="kal_dienas")
    sodien = da.sodien_lv()
    d = KAL["datums_lv"].dt.date
    x = KAL[(d >= sodien) & (d <= sodien + timedelta(days=dienas))]
    x = x[x["sakums_lv"] > pd.Timestamp.now(tz=da.LV_TZ) - pd.Timedelta(hours=2, minutes=30)]      # 2 h 30 min pēc sākuma spēle pazūd
    if x.empty:
        st.info("Šajā periodā spēļu nav.")
        return
    for n_dienas, (dat, grupa) in enumerate(x.groupby(x["datums_lv"].dt.date)):
        with st.container(border=True, key=f"rmb_kal_{dat:%Y%m%d}"):
            st.markdown(f"**{da.DIENAS[dat.weekday()]}, {dat:%d.%m.%Y}** · {len(grupa)} spēles")
            plan = ielasit_planotos(VERSIJA)
            ties_txt = []
            for gid in grupa["game_id"]:
                vardi = da.planotie_vardi(plan, gid)
                ties_txt.append(", ".join(vardi) if vardi else "Tiesneši nav paziņoti")
            tab = pd.DataFrame({                              # kopš v1.1.63: uzspiežot uz laika – salīdzinājums (mājinieki pa kreisi), visām spēlēm
                "Laiks (Rīga)": [_kal_laiks(t, h, v, g_) for t, h, v, g_ in zip(grupa["sakums_lv"], grupa["majas_komanda"], grupa["viesu_komanda"],
                                                                                grupa["game_id"])],
                "Viesi": [_kal_komanda(k) for k in grupa["viesu_komanda"]],
                "Mājinieki": [_kal_komanda(k) for k in grupa["majas_komanda"]],
                "Galvenie tiesneši": [HtmlSuna(f'<span class="fb kal-r"><span class="kal-rl">{_html.escape(T("Tiesneši"))}:</span>'
                                               f'<span>{_html.escape(T(x))}</span></span>') for x in ties_txt]})
            rtabula_bez_kartosanas(tab, hide_index=True, width="stretch")
            salid = None
            with st.container(key=f"kal_slept_{dat:%Y%m%d}"):      # kopš v1.1.65: neredzamas pogas – pieskāriens laikam tās nospiež (kalCmp)
                for h, v, g_ in zip(grupa["majas_komanda"], grupa["viesu_komanda"], grupa["game_id"]):
                    if st.button("⇄", key=f"kals_{int(g_)}"):
                        salid = (h, v)
            if salid and _lapa_pec_nosaukuma("Salīdzināt komandas") is not None:
                _sl_salidzinat(*salid)
                st.switch_page(_lapa_pec_nosaukuma("Salīdzināt komandas"))


# ============================================================================
# LAPA: REZULTĀTI
# ============================================================================
def _rz_josla(nos, a, h, fa=None, fh=None, vairak_labak=True):
    """Viena spoguļjosla spēles kartītē: viesi (ciāns, pa kreisi) pret mājiniekiem (violets, pa labi); labākā vērtība izcelta."""
    if a is None or h is None or pd.isna(a) or pd.isna(h):
        return ""
    a_, h_ = float(a), float(h)
    kopa = a_ + h_
    sa = 50.0 if kopa <= 0 else a_ / kopa * 100
    wa, wh = (a_ > h_, h_ > a_) if vairak_labak else (a_ < h_, h_ < a_)
    fa = f"{a_:.0f}" if fa is None else fa
    fh = f"{h_:.0f}" if fh is None else fh
    return (f'<div class="rzb-j"><span class="v{" w" if wa else ""}">{fa}</span><div class="rzb-m"><div class="rzb-l">{_html.escape(nos)}</div>'
            f'<div class="rzb-b"><i class="a" style="width:{sa:.1f}%"></i><i class="h" style="width:{100 - sa:.1f}%"></i></div></div>'
            f'<span class="v r{" w" if wh else ""}">{fh}</span></div>')


def rez_kartite_html(r, et, uid, detalas_html="", atverts=False, fokuss=False, info=None):
    """
    Spēles kartīte Rezultātos (kopš v1.1.60 – B variants): pa kreisi statuss, komandas, liels rezultāts un periodi; pa labi
    spoguļjoslas (metieni, vairākums, noraidījumi, sitieni, iemetieni, bloķētie metieni – pamatlaikā, viesi–mājinieki);
    apakšā spēles zvaigznes un poga "Detaļas" (vārti, labākie spēlētāji, vārtsargi, tiesneši atveras zem kartītes).
    """
    e = _html.escape
    home, away = r["home_team"], r["away_team"]
    ht, at = int(r["home_total"]), int(r["away_total"])
    ka, kh = ("w" if at > ht else "l"), ("w" if ht > at else "l")

    def sk(nos):
        v = r.get(nos)
        return None if v is None or pd.isna(v) else float(v)

    per = "".join(f'<span class="rzb-pc"><small>{p}P</small>{int(r[f"away_p{p}"])}:{int(r[f"home_p{p}"])}</span>' for p in (1, 2, 3))
    ot_rinda = ""
    if et:
        per += f'<span class="rzb-pc o"><small>{e(et)}</small>{int(r.get("away_ot", 0) or 0)}:{int(r.get("home_ot", 0) or 0)}</span>'
        ot_d = [x for x in ((f"metieni {sk('away_sog_ot'):.0f}–{sk('home_sog_ot'):.0f}" if sk("away_sog_ot") is not None and sk("home_sog_ot") is not None else None),
                            (f"noraidījumi {sk('away_pen_ot'):.0f}–{sk('home_pen_ot'):.0f}" if sk("away_pen_ot") is not None and sk("home_pen_ot") is not None else None)) if x]
        if ot_d:
            ot_rinda = f'<div class="rzb-ot">{e(T("Papildlaiks tikai informācijai"))}: {e(" · ".join(T(x) for x in ot_d))}</div>'
    pen_a, pen_h = sk("away_pen_count"), sk("home_pen_count")
    if pen_a is None or pen_h is None:
        pen_a = None if sk("away_pim_total") is None else round(sk("away_pim_total") / 2)
        pen_h = None if sk("home_pim_total") is None else round(sk("home_pim_total") / 2)
    pp = lambda p: (f"{sk(p + '_ppg'):.0f}/{sk(p + '_pp_opp'):.0f}" if sk(p + "_pp_opp") is not None else None)      # noqa: E731
    joslas = "".join((
        _rz_josla(T("Metieni"), sk("away_sog_total"), sk("home_sog_total")),
        _rz_josla(T("Vairākums"), sk("away_ppg"), sk("home_ppg"), pp("away"), pp("home")),
        _rz_josla(T("Noraidījumi"), pen_a, pen_h, vairak_labak=False),
        _rz_josla(T("Sitieni"), sk("away_hits"), sk("home_hits")),
        _rz_josla(T("Iemetieni %"), sk("away_faceoff_pct"), sk("home_faceoff_pct")),
        _rz_josla(T("Bloķētie metieni"), sk("away_blocked_shots"), sk("home_blocked_shots"))))
    zv = [r.get(f"star{i}") for i in (1, 2, 3)]
    zv = " · ".join(e(z) for z in zv if isinstance(z, str) and z)
    zv_html = (f'<span class="rzb-zv" title="{e(T("Spēles zvaigznes"))}"><svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
               f'<path d="M12 2.8l2.8 5.8 6.3.9-4.6 4.4 1.1 6.3L12 17.2l-5.6 3 1.1-6.3L2.9 9.5l6.3-.9z"/></svg>{zv}</span>') if zv else "<span></span>"

    def komanda(kods, uzv, puse):
        href = e(iekseja_saite("team", team=kods))
        return (f'<a class="rzb-tm {uzv}" href="{href}" target="_blank" rel="noopener" title="{e(T("Atvērt komandas statistiku"))}">'
                f'<img class="rzb-logo" src="{e(da.logo_url(kods))}" alt="{e(kods)}"><b>{e(da.pilns_nosaukums(kods))}</b><small>{e(T(puse))}</small></a>')
    statuss = T("Beigusies") + (f" · {et}" if et else "")
    return (f'<div class="rzb{" fok" if fokuss else ""}" id="spele_{uid}"><input type="checkbox" class="rzb-tg" id="det_{uid}"{" checked data-fok=1" if atverts else ""}>'
            f'<div class="rzb-g"><div class="rzb-k"><div class="rzb-aug"><span class="rzb-st{" ot" if et else ""}">{e(statuss)}</span>'
            f'<span class="rzb-info">{e(info or "")}</span></div>'
            f'<div class="rzb-c"><div class="rzb-mt">{komanda(away, ka, "Viesi")}<div class="rzb-sc"><span class="{ka}">{at}</span><em>:</em><span class="{kh}">{ht}</span></div>'
            f'{komanda(home, kh, "Mājas")}</div><div class="rzb-p">{per}</div>{ot_rinda}</div></div>'
            f'<div class="rzb-s">{joslas}<div class="rzb-ap">{zv_html}<label class="rzb-dp" for="det_{uid}">{e(T("Detaļas"))}'
            f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 9l6 6 6-6"/></svg>'
            f'</label></div></div></div><div class="rzb-det">{detalas_html}</div></div>')


# Ikdienas datu atjaunināšana (NHL Daily Update): cron-job.org 08:40 pēc Rīgas laika un GitHub rezerve 08:15 UTC (11:15 Rīgā vasaras laikā)
DATU_ATJAUNINASANA_LV = [(8, 40)]                 # cron-job.org (darba laika josla Europe/Riga)
DATU_ATJAUNINASANA_UTC = [(8, 15)]                # GitHub grafiks daily.yml: '15 8 * * *' (UTC)


def rezultatu_statuss():
    """Rinda Rezultātu lapā: kad dati atjaunināti, kuras spēles tajos ir, cik pabeigtu spēļu vēl gaida rezultātu un kad nākamā atjaunināšana."""
    f = lambda t: i18n.datums(t, "%d.%m. %H:%M")                                                 # noqa: E731
    atjaun, nak = atjaunosanas_laiki()                 # kopīgs ar joslas čipu "Atjaunots"
    sak = RAW["datums_lv"].dt.date
    teksts = (f"Pēdējā atjaunošana: {f(atjaun)} · " if atjaun else "") + f"Rezultāti līdz {sak.max():%d.%m.} ({len(RAW)} spēles)"
    return teksts + f" · Nākamā atjaunošana: {f(nak)}."


def lapa_rezultati():
    e = _html.escape
    datumi = RAW["datums_lv"].dt.date
    mind, maxd = datumi.min(), max(datumi.max(), da.sodien_lv())
    if "rez_datums" not in st.session_state:
        st.session_state["rez_datums"] = min(da.sodien_lv(), datumi.max())
    qp = st.query_params.get("spele")                              # saite no burbuļa: /rezultati?spele=ID
    if qp and st.session_state.get("rez_qp_apstradats") != qp:
        st.session_state["rez_qp_apstradats"] = qp
        try:
            rinda_ = RAW[RAW["game_id"] == int(qp)]
            if not rinda_.empty:
                st.session_state["rez_datums_pending"] = rinda_.iloc[0]["datums_lv"].date()
                st.session_state["rez_fokuss"] = int(qp)
        except (TypeError, ValueError):
            pass
    if "rez_datums_pending" in st.session_state:                  # pāreja no citas lapas vai saites (piem., komandas pēdējā spēle)
        st.session_state["rez_datums"] = min(max(st.session_state.pop("rez_datums_pending"), mind), maxd)

    def nobide(dienas):
        st.session_state["rez_datums"] = min(max(st.session_state["rez_datums"] + timedelta(days=dienas), mind), maxd)
        st.session_state.pop("rez_fokuss", None)

    with st.container(key="galva_rez"):                             # galva: pa kreisi virsraksts, pa labi dienu josla (kā maketā)
        lapas_virsraksts("results")
        with st.container(key="gdala_rez"):
            with st.container(key="datums_josla"):
                st.button("❮ Iepriekšējā diena", on_click=nobide, args=(-1,))
                # datums: redzamo izskatu zīmē CSS (::after), pats Streamlit lauks ir neredzams un aizpilda rāmīti, tāpēc kalendārs atveras uzreiz
                with st.container(key="datums_lauks"):
                    st.date_input("Datums", min_value=mind, max_value=maxd, key="rez_datums", format="DD.MM.YYYY",
                                  label_visibility="collapsed")
                st.button("Nākamā diena ❯", on_click=nobide, args=(1,))

    dat = st.session_state["rez_datums"]
    st.markdown(f"<style>.st-key-datums_lauks::after {{ content: '{dat:%d.%m.%Y}'; }}</style>", unsafe_allow_html=True)
    dienas_speles = RAW[datumi == dat].sort_values(["sakums_lv", "game_id"])
    try:
        statuss = rezultatu_statuss()
    except Exception:
        statuss = ""
    dv = f"{T(da.DIENAS[dat.weekday()])}, {i18n.datums(pd.Timestamp(dat), '%d.%m.%Y')}"
    st.markdown(f'<div class="rz-dj"><div class="rz-dv">{e(dv)}' + (f'<small>{e(T("{} spēles", len(dienas_speles)))}</small>' if len(dienas_speles) else "")
                + f'</div><div class="rz-ds">{e(T(statuss))}</div></div>', unsafe_allow_html=True)
    if dienas_speles.empty:
        st.info("Šajā datumā nav noslēgušos spēļu.")
        return
    fokuss = st.session_state.get("rez_fokuss")
    if fokuss is not None and (dienas_speles["game_id"] == fokuss).any():        # izvēlētā spēle ir pirmā, izcelta un ar atvērtām detaļām
        dienas_speles = pd.concat([dienas_speles[dienas_speles["game_id"] == fokuss], dienas_speles[dienas_speles["game_id"] != fokuss]])
    else:
        fokuss = None

    varti = ielasit_papildu("varti", VERSIJA)
    sk = ielasit_papildu("speletaji", VERSIJA)
    vg = ielasit_papildu("vartsargi", VERSIJA)
    ties = ielasit_papildu("tiesnesi", VERSIJA)

    kartites = []
    for _, r in dienas_speles.iterrows():
        home = r["home_team"]
        et = da.beigu_etikete(r["spele_beidzas"])
        gid = r["game_id"]
        ir_fokuss = fokuss is not None and gid == fokuss
        # detaļas: atveras ar pogu "Detaļas" kartītes apakšā
        det = []
        if ties is not None:
            tv = ties[(ties["game_id"] == gid) & (ties["loma"] == "referee")]["vards"].tolist()
            if tv:
                det.append("<p><b>Tiesneši:</b> " + _html.escape(", ".join(tv)) + "</p>")
        if varti is not None:
            v = varti[varti["game_id"] == gid]
            if not v.empty:
                det.append('<p class="mc-dh">Vārti</p>' + rtabula_html(pd.DataFrame({
                    "Per.": v["period"].astype(str) + v["period_type"].map(lambda x: "" if x == "REG" else f" {x}"),
                    "Laiks": v["laiks"], "Komanda": v["komanda"], "Autors": v["scorer"],
                    "Piespēles": (v["assist1"].fillna("") + ", " + v["assist2"].fillna("")).str.strip(", "),
                    "Situācija": v["strength"].str.upper(),
                    "Rez. pēc vārtiem": v["away_score"].astype("Int64").astype(str) + "–" + v["home_score"].astype("Int64").astype(str)})))
        if sk is not None:
            s = sk[sk["game_id"] == gid].sort_values(["points", "goals", "sog"], ascending=False).head(6)
            if not s.empty:
                det.append('<p class="mc-dh">Labākie spēlētāji</p>' + rtabula_html(s[["vards", "team", "goals", "assists", "points", "sog", "toi"]].rename(columns={
                    "vards": "Spēlētājs", "team": "Komanda", "goals": "G", "assists": "A",
                    "points": "P", "sog": "Metieni", "toi": "TOI spēlē"})))
        if vg is not None:
            g = vg[(vg["game_id"] == gid) & (vg["shotsAgainst"].fillna(0) > 0)].copy()
            if not g.empty:
                g["SV %"] = (g["saves"] / g["shotsAgainst"] * 100).round(1)
                det.append('<p class="mc-dh">Vārtsargi</p>' + rtabula_html(g[["vards", "team", "saves", "shotsAgainst", "SV %", "decision"]].rename(columns={
                    "vards": "Vārtsargs", "team": "Komanda", "saves": "Atvairīti",
                    "shotsAgainst": "Metieni pret", "decision": "Iznākums"})))
        info = None
        if pd.notna(r.get("sakums_lv")):
            vieta = ", ".join(x for x in (r.get("arena") if isinstance(r.get("arena"), str) else "",
                                           T(lokacijas.LOKACIJAS.get(home, {}).get("pilseta", "")) if lokacijas is not None else "") if x)
            info = f"{r['sakums_lv']:%H:%M}" + (f" · {vieta}" if vieta else "")
        kartites.append(rez_kartite_html(r, et, gid, "".join(det) or "<p>Detaļu vēl nav.</p>", atverts=ir_fokuss, fokuss=ir_fokuss, info=info))
    st.markdown('<div class="rz-r">' + "".join(kartites) + "</div>", unsafe_allow_html=True)


# ============================================================================
# LAPA: SPĒLĒTĀJI
# ============================================================================
def lapa_speletaji():  # noqa: C901
    lapas_virsraksts("players")
    sk = ielasit_papildu("speletaji", VERSIJA)
    vg = ielasit_papildu("vartsargi", VERSIJA)
    if sk is None and vg is None:
        st.info("Spēlētāju dati (sezonas/speletaji.csv un sezonas/vartsargi.csv) vēl nav pieejami.")
        return
    t_lauk, t_vart = st.tabs(["Laukuma spēlētāji", "Vārtsargi"])
    komandas = ["Visas komandas"] + sorted(da.KOMANDAS)
    with t_lauk:
        L = da.speletaju_lideri(sk)
        if L.empty:
            st.info("Nav datu.")
        else:
            c1, c2, c3 = st.columns(3)
            kom = c1.selectbox("Komanda", komandas, key="sp_kom",
                               format_func=lambda x: x if x == "Visas komandas" else komandas_etikete(x))
            kartot = c2.selectbox("Kārtot pēc", ["P", "G", "A", "SOG", "PM", "PIM", "HIT", "BLK", "PPG", "TOI", "P_sp"],
                                  key="sp_kart")
            poz = c3.selectbox("Pozīcija", ["Visas", "Uzbrucēji", "Aizsargi"], key="sp_poz")
            if kom != "Visas komandas":
                L = L[L["Komanda"] == kom]
            if poz == "Uzbrucēji":
                L = L[L["Poz"].isin(["C", "L", "R", "W"])]
            elif poz == "Aizsargi":
                L = L[L["Poz"] == "D"]
            atsl_ = list(dict.fromkeys([kartot, "P", "G", "GP"]))                   # vienādiem: vairāk punktu, vārtu; mazāk spēļu
            L = L.sort_values(atsl_, ascending=[c_ == "GP" and c_ != kartot for c_ in atsl_], kind="stable").head(60).copy()
            L["Speletajs"] = [HtmlSuna(f'<span class="fb">{nav_saite("p", int(p_), n_)}</span>')      # kopš v1.1.67 – saite uz profilu
                              for p_, n_ in zip(L["playerId"], L["Speletajs"])]
            L["Komanda"] = L["Komanda"].map(da.logo_url)                       # komandas saīsinājuma vietā logotips
            L = L[[c for c in ["playerId", "Speletajs", "Komanda", "Poz", "GP", "G", "A", "P", "P_sp", "PM", "PIM", "SOG", "HIT", "BLK", "PPG", "TOI"]
                   if c in L.columns]]
            rtabula(L, hide_index=True, width="stretch", kartot=False,
                         column_config={"playerId": None, "Komanda": st.column_config.ImageColumn("TEAM", width="small"),
                                        "Poz": st.column_config.TextColumn("POS"),
                                        "TOI": st.column_config.NumberColumn("TOI AVG", format="%.1f"),
                                        "P_sp": st.column_config.NumberColumn("P AVG", format="%.2f")})
    with t_vart:
        G = da.vartsargu_lideri(vg)
        if G.empty:
            st.info("Nav datu.")
        else:
            c1, c2 = st.columns(2)
            kom = c1.selectbox("Komanda", komandas, key="vg_kom",
                               format_func=lambda x: x if x == "Visas komandas" else komandas_etikete(x))
            kart_opc = {"SV %": ("SVpct", False), "GAA": ("GAA", True), "W": ("W", False), "SHUTOUT": ("SHUT", False), "GP": ("GP", False),
                        "SA": ("SA", False), "SV": ("SV", False), "GA": ("GA", True), "TOI": ("TOI", False)}
            kart_v = c2.selectbox("Kārtot pēc", list(kart_opc), key="vg_kart")
            if kom != "Visas komandas":
                G = G[G["Komanda"] == kom]
            G = G.copy()
            G["SHUT"] = G["playerId"].map(fakti.shutouts(vg)).fillna(0).astype(int) if fakti is not None else 0
            kol_, aug_ = kart_opc[kart_v]
            G = G.sort_values([kol_, "GP"], ascending=[aug_, False]).rename(columns={"TOI": "TOI_kopa"})
            G["Komanda"] = G["Komanda"].map(da.logo_url)
            G["Vartsargs"] = [HtmlSuna(f'<span class="fb">{nav_saite("g", int(p_), n_)}</span>') for p_, n_ in zip(G["playerId"], G["Vartsargs"])]
            G = G[[c for c in ["playerId", "Vartsargs", "Komanda", "GP", "GS", "W", "SA", "SV", "GA", "GAA", "SVpct", "SHUT", "TOI_kopa"] if c in G.columns]]
            rtabula(G, hide_index=True, width="stretch", kartot=False,
                         paskaidr={"SHUTOUT": "Sausās spēles: uzvaras bez ielaistiem vārtiem, nostāvot visu spēli vienam"},
                         column_config={"playerId": None, "Komanda": st.column_config.ImageColumn("TEAM", width="small"),
                                        "SVpct": st.column_config.NumberColumn("SV %", format="%.1f"),
                                        "GAA": st.column_config.NumberColumn("GAA", format="%.2f"),
                                        "SHUT": st.column_config.NumberColumn("SHUTOUT", format="%d"),
                                        "TOI_kopa": st.column_config.NumberColumn("TOI", format="%.0f")})



# ============================================================================
# PROFILI: SPĒLĒTĀJS / VĀRTSARGS / TIESNESIS + MEKLĒTĀJS (kopš v1.1.67; teksti jau angliski – kods pamazām pāriet uz angļu valodu)
# ============================================================================
POZ_EN = {"C": "Center", "L": "Left wing", "R": "Right wing", "D": "Defenseman", "G": "Goalie"}
TRAUMA_EN = {"INJURY_RESERVE": "Injured reserve", "OUT": "Out", "DAY_TO_DAY": "Day-to-day", "SUSPENSION": "Suspended"}


@st.cache_data(show_spinner=False)
def _pf_fails(nos, versija):
    """Papildu CSV no sezonas mapes (fantasy_espn.csv, fantasy_advanced.csv) vai None."""
    p_ = da.DATU_MAPE / nos
    try:
        return pd.read_csv(p_) if p_.exists() else None
    except Exception:
        return None


def nav_saite(veids, k, teksts, cls=""):
    """Saite uz profilu / komandu. Skripts (navIet) to atver tajā pašā cilnē bez pārlādes; bez skripta – jaunā cilnē."""
    e = _html.escape
    if veids in ("p", "g"):
        href = iekseja_saite("player", id=k)
    elif veids == "r":
        href = iekseja_saite("referee", n=k)
    elif veids == "c":
        href = iekseja_saite("compare", teams=k)
    else:
        href = iekseja_saite("team", team=k)
    return (f'<a class="nav-a {cls}" data-nav="{e(veids)}:{e(str(k))}" href="{e(href)}" target="_blank" rel="noopener">'
            f'{e(teksts)}</a>')


@st.cache_data(show_spinner=False)
def mekl_indekss(versija):
    """Meklētāja saraksts (JSON): [veids, atslēga, vārds, apraksts, komanda, svars] – spēlētāji, vārtsargi, tiesneši, komandas."""
    it, g_ids = [], set()
    vg = _ielasit_papildu_visu("vartsargi", versija)
    if vg is not None and not vg.empty:
        v = vg[vg["toi"].map(da.toi_minutes) > 0].sort_values(["datums", "game_id"])
        for pid, g in v.groupby("playerId"):
            r = g.iloc[-1]
            g_ids.add(int(pid))
            it.append(["g", str(int(pid)), str(r["vards"]), f"Goalie · {r['team']}", str(r["team"]), 50 + int(g["game_id"].nunique()) * 3])
    sk = _ielasit_papildu_visu("speletaji", versija)
    if sk is not None and not sk.empty:
        for pid, g in sk.sort_values(["datums", "game_id"]).groupby("playerId"):
            if int(pid) in g_ids:
                continue
            r = g.iloc[-1]
            it.append(["p", str(int(pid)), str(r["vards"]), f"{POZ_EN.get(str(r['pozicija']), str(r['pozicija']))} · {r['team']}",
                       str(r["team"]), int(g["points"].sum()) * 2 + int(g["game_id"].nunique())])
    try:
        cur = ielasit_tiesnesus(versija)[0]
    except Exception:
        cur = None
    if cur is not None and not cur.empty:
        rr = cur[cur["loma"] == "referee"]
        for vards, g in rr.groupby("vards"):
            n_ = int(g["game_id"].nunique())
            it.append(["r", str(vards), str(vards), f"Referee · {n_} games this season", "", 20 + n_])
    for k in sorted(da.KOMANDAS):
        it.append(["t", k, da.pilns_nosaukums(k), f"Team · {k}", k, 1000])
    logo = {k: da.logo_url(k) for k in da.KOMANDAS}
    return json.dumps({"i": it, "l": logo}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def _mekl_cb():
    """Slēptais lauks: skripts ieraksta "p:8478402|laiks" → pēc šīs izpildes – pāreja uz profilu."""
    v = str(st.session_state.get("mekl_cel") or "")
    st.session_state["mekl_cel"] = ""
    v = v.split("|", 1)[0].strip()
    if v:
        st.session_state["_mekl_uz"] = v


def _mekl_iet(v):
    t_, _, k = v.partition(":")
    if t_ in ("p", "g") and k.isdigit():
        st.switch_page(PROFILS_SP, query_params={"id": k})
    elif t_ == "r" and k:
        st.switch_page(PROFILS_TS, query_params={"n": k})
    elif t_ == "t" and k in da.KOMANDAS:
        st.session_state.pop("kom_qp_apstradats", None)
        lp_ = _lapa_pec_nosaukuma("Komandas statistika")
        if lp_ is not None:
            st.switch_page(lp_, query_params={"team": k})
    elif t_ == "c" and k.count("-") == 1:
        st.session_state.pop("sl_qp_apstradats", None)
        lp_ = _lapa_pec_nosaukuma("Salīdzināt komandas")
        if lp_ is not None:
            st.switch_page(lp_, query_params={"teams": k})


def meklesana_josla():
    """Augšējā joslā: slēptais lauks pārejām (navIet) un meklētāja dati (window.__nhlMekl)."""
    import streamlit.components.v1 as components
    with st.container(key="mekl_slept"):
        st.text_input("search", key="mekl_cel", on_change=_mekl_cb, label_visibility="collapsed")
        try:
            components.html(f"<script>window.parent.__nhlMekl = {mekl_indekss(VERSIJA)};</script>", height=0)
        except Exception:
            pass
    uz = st.session_state.pop("_mekl_uz", None)
    if uz:
        _mekl_iet(uz)


MEKL_POGA_HTML = ('<span class="mekl"><span class="mekl-poga" role="button" tabindex="0" aria-label="Search">'
                  '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/>'
                  '<path d="m20 20-3.5-3.5"/></svg></span><span class="mekl-lauks"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" '
                  'stroke-width="2.2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/></svg>'
                  '<input class="mekl-in" type="search" placeholder="Search players, goalies, referees, teams" autocomplete="off" '
                  'autocorrect="off" autocapitalize="off" spellcheck="false" enterkeyhint="go" aria-label="Search">'
                  '<span class="mekl-x" role="button" tabindex="0" aria-label="Close">×</span></span>'
                  '<span class="mekl-sar" role="listbox"></span></span>')


# ---------------------------------------------------------------- kopīgi profila elementi
def _pf_sk(v, f="{:.0f}"):
    return "–" if v is None or (isinstance(v, float) and not np.isfinite(v)) or pd.isna(v) else f.format(v)


def _pf_mmss(minutes):
    if minutes is None or pd.isna(minutes):
        return "–"
    s_ = int(round(float(minutes) * 60))
    return f"{s_ // 60}:{s_ % 60:02d}"


def _pf_nak(kom, n=5):
    """Komandas nākamās spēles: [(laiks, pretinieks, mājās?)]."""
    x = da.nakamas_speles(KAL, 40, komanda=kom) if KAL is not None else None
    if x is None or x.empty:
        return []
    x = x[x["sakums_lv"] > pd.Timestamp.now(tz=da.LV_TZ) - pd.Timedelta(hours=3)].head(n)
    return [(r.sakums_lv, r.viesu_komanda if r.majas_komanda == kom else r.majas_komanda, r.majas_komanda == kom) for r in x.itertuples()]


def _pf_hero(pid, vards, kom, augsa, apraksts, cipi, foto=True):
    e = _html.escape
    vv = str(vards).split(" ", 1)
    pirmais, uzv = (vv[0], vv[1]) if len(vv) > 1 else ("", vv[0])
    f_ = ""
    if foto and pid is not None:
        sod = da.sodien_lv()
        sez = sod.year if sod.month >= 9 else sod.year - 1
        f_ = f'<div class="pf-foto" style="background-image:url(\'https://assets.nhle.com/mugs/nhl/{sez}{sez + 1}/{e(kom)}/{int(pid)}.png\')"></div>'
    elif not foto:
        f_ = ('<div class="pf-foto pf-ik"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
              'stroke-linejoin="round"><path d="M8 3h8l1 4-5 3-5-3z"/><path d="M7 7v13h10V7"/><path d="M10 11h4M10 15h4"/></svg></div>')
    lg = (f'<img class="pf-bg" src="{e(da.logo_url(kom))}" alt="">' if kom else "")
    km = (f'<span class="pf-km">{nav_saite("t", kom, da.pilns_nosaukums(kom))}</span>' if kom else "")
    pv = ("<span>" + e(pirmais) + "</span>") if pirmais else ""
    img_ = ('<img src="' + e(da.logo_url(kom)) + '" alt="">') if kom else ""
    return (f'<div class="pf-hero">{lg}{f_}<div class="pf-ti"><div class="pf-u">{e(augsa)}</div>'
            f'<div class="pf-v">{pv}<b>{e(uzv)}</b></div>'
            f'<div class="pf-m">{img_}{km}<span>{e(apraksts)}</span></div>'
            f'<div class="pf-cipi">{"".join(cipi)}</div></div></div>')


def _pf_cips(teksts, cls=""):
    return f'<span class="pf-c {cls}">{_html.escape(teksts)}</span>'


def _pf_nak_cips(kom):
    n_ = _pf_nak(kom, 1)
    if not n_:
        return []
    t_, o_, maj = n_[0]
    return [_pf_cips(f"Next: {'vs' if maj else '@'} {o_} · {pd.Timestamp(t_).strftime('%a %b %d, %H:%M')}", "nak")]


def _pf_sekcija(virsraksts, apraksts=""):
    e = _html.escape
    st.markdown(f'<div class="pf-h"><b>{e(virsraksts)}</b>{"<span>" + e(apraksts) + "</span>" if apraksts else ""}</div>',
                unsafe_allow_html=True)


def _pf_rezs(game_id, kom):
    """Komandas rezultāts spēlē: 'W 4–2 OT' / 'L 1–3'."""
    x = DF[(DF["game_id"] == game_id) & (DF["komanda"] == kom)]
    if x.empty:
        return ""
    r = x.iloc[0]
    g_, z_ = int(r["g_tot"]), int(r["z_tot"])
    b_ = str(r["beigas"]) if str(r["beigas"]) in ("OT", "SO") else ""
    return f"{'W' if g_ > z_ else 'L'} {g_}–{z_}{(' ' + b_) if b_ else ''}"


def _pf_josla(nos, vert, pct, txt_pct=None):
    """Rinda ar procentiles joslu (0–100) pret līgu."""
    e = _html.escape
    if pct is None or pd.isna(pct):
        return ""
    kr = "aug" if pct >= 67 else ("zem" if pct < 34 else "vid")
    return (f'<div class="pf-j"><span class="pf-jn">{e(nos)}</span><span class="pf-jv">{e(vert)}</span>'
            f'<span class="pf-jb"><i class="{kr}" style="width:{max(3, pct):.0f}%"></i></span>'
            f'<span class="pf-jp">{e(txt_pct or f"{pct:.0f}")}</span></div>')


def _pf_pct(serija, vert, augsts=True):
    s_ = pd.Series(serija).dropna()
    if s_.empty or vert is None or pd.isna(vert):
        return None
    p_ = (s_ < vert).mean() * 100 + (s_ == vert).mean() * 50
    return p_ if augsts else 100 - p_


def _pf_nak_html(kom):
    e = _html.escape
    nn = _pf_nak(kom, 5)
    if not nn:
        return ""
    def _a(t_, o_, maj):
        pr_ = f"{kom}-{o_}" if maj else f"{o_}-{kom}"                    # mājinieki pa kreisi
        return (f'<a class="nav-a pf-nk" data-nav="c:{e(pr_)}" href="{e(iekseja_saite("compare", teams=pr_))}" target="_blank" rel="noopener" '
                f'title="Compare {e(pr_.replace("-", " vs "))}"><small>{e(pd.Timestamp(t_).strftime("%a %b %d"))}</small><img src="{e(da.logo_url(o_))}" alt="">'
                f'<b>{"vs" if maj else "@"} {e(o_)}</b><small>{e(pd.Timestamp(t_).strftime("%H:%M"))}</small><i class="pf-cmp">Compare ⇄</i></a>')
    return '<div class="pf-nak">' + "".join(_a(t_, o_, maj) for t_, o_, maj in nn) + "</div>"


def _pf_ripa_svg(sh):
    """Uzbrukuma zonas karte: metieni (pelēki, izmērs = xG) un vārti (dzelteni). NHL koordinātas → viena puse (x ≥ 0)."""
    if sh is None or sh.empty or "x" not in sh.columns:
        return ""
    x = pd.to_numeric(sh["x"], errors="coerce")
    y = pd.to_numeric(sh["y"], errors="coerce")
    ok_ = x.notna() & y.notna()
    x, y, xg_, gv = x[ok_], y[ok_], sh.loc[ok_, "xg"].astype(float), sh.loc[ok_, "varti"].astype(float)
    flip = x < 0
    x = x.where(~flip, -x)
    y = y.where(~flip, -y)
    pts = []
    for xx, yy, q, gg in sorted(zip(x, y, xg_, gv), key=lambda z_: z_[3]):
        X, Y = min(99.0, max(0.0, xx)), min(84.5, max(0.5, 42.5 - yy))
        r_ = 0.9 + 3.2 * min(0.6, q)
        pts.append(f'<circle cx="{X:.1f}" cy="{Y:.1f}" r="{r_:.2f}" class="{"g" if gg > 0 else "m"}"/>')
    rink = ('<path class="rk" d="M0 0.5 H72 A28 28 0 0 1 99.5 28.5 V56.5 A28 28 0 0 1 72 84.5 H0"/>'
            '<line class="bl" x1="25" y1="0.5" x2="25" y2="84.5"/><line class="gl" x1="89" y1="3" x2="89" y2="82"/>'
            '<path class="cr" d="M89 38.5 A6 6 0 0 0 89 46.5"/><rect class="nt" x="89" y="39.5" width="3.3" height="6" rx=".8"/>'
            '<circle class="fc" cx="69" cy="20.5" r="15"/><circle class="fc" cx="69" cy="64.5" r="15"/>'
            '<circle class="fd" cx="69" cy="20.5" r=".9"/><circle class="fd" cx="69" cy="64.5" r=".9"/>')
    return f'<svg class="pf-ripa" viewBox="-1 0 101.5 85" role="img" aria-label="Shot map">{rink}{"".join(pts)}</svg>'


def _pf_tabula(df, **kw):
    rtabula(df, hide_index=True, width="stretch", kartot=False, **kw)


def _pf_karte(atsl):
    return st.container(key=f"karte_pf_{atsl}")


# ---------------------------------------------------------------- spēlētājs
def lapa_profils():
    q_ = st.query_params.get("id")
    try:
        pid = int(q_)
    except (TypeError, ValueError):
        pid = None
    if pid is None:
        st.markdown(lapas_galva("Players", "Player card", "Open a player from the search (magnifier at the top) or from the Players table"),
                    unsafe_allow_html=True)
        return
    vg = ielasit_papildu("vartsargi", VERSIJA)
    if vg is not None and not vg.empty:
        gv_ = vg[vg["playerId"] == pid]
        if not gv_.empty and (gv_["toi"].map(da.toi_minutes) > 0).any():
            _profils_vartsargs(pid, vg)
            return
    sk = ielasit_papildu("speletaji", VERSIJA)
    if sk is None or sk.empty or not (sk["playerId"] == pid).any():
        st.markdown(lapas_galva("Players", "Player card", ""), unsafe_allow_html=True)
        st.info("This player has no games in this season's data.")
        return
    _profils_speletajs(pid, sk)


def _pf_espn(pid):
    es = _pf_fails("fantasy_espn.csv", VERSIJA)
    if es is None or es.empty or "playerId" not in es.columns:
        return None
    r = es[es["playerId"] == pid]
    return None if r.empty else r.sort_values("datums").iloc[-1]


def _pf_espn_cipi(pid):
    r = _pf_espn(pid)
    if r is None:
        return []
    c_ = []
    tr = str(r.get("trauma") or "")
    if tr and tr != "ACTIVE":
        c_.append(_pf_cips(TRAUMA_EN.get(tr, tr.replace("_", " ").capitalize()), "trauma"))
    if pd.notna(r.get("rostered")):
        c_.append(_pf_cips(f"{float(r['rostered']):.1f}% rostered (ESPN)", "rost"))
    return c_


def _profils_speletajs(pid, sk):  # noqa: C901
    e = _html.escape
    g = sk[sk["playerId"] == pid].copy()
    g["tm"] = g["toi"].map(da.toi_minutes)
    g = g.sort_values(["datums", "game_id"])
    r0 = g.iloc[-1]
    vards, kom, poz = str(r0["vards"]), str(r0["team"]), str(r0["pozicija"])
    num = r0.get("numurs")
    GP = int(g["game_id"].nunique())
    G, A, P = int(g["goals"].sum()), int(g["assists"].sum()), int(g["points"].sum())
    SOG, PM, PIM = int(g["sog"].sum()), int(g["plusMinus"].sum()), int(g["pim"].sum())
    HIT, BLK, PPG = int(g["hits"].sum()), int(g["blockedShots"].sum()), int(g["powerPlayGoals"].sum())
    GV, TK = int(g["giveaways"].sum()), int(g["takeaways"].sum())
    toi = g["tm"].mean()
    sh_pct = G / SOG * 100 if SOG else None
    # sērija: spēles pēc kārtas ar punktu (no jaunākās)
    ser = 0
    for v_ in g["points"].to_numpy()[::-1]:
        if v_ <= 0:
            break
        ser += 1
    cipi = []
    if pd.notna(num):
        cipi.append(_pf_cips(f"#{int(num)}", "num"))
    cipi += _pf_espn_cipi(pid)
    if ser >= 3:
        cipi.append(_pf_cips(f"{ser}-game point streak", "ser"))
    cipi += _pf_nak_cips(kom)
    st.markdown(_pf_hero(pid, vards, kom, f"Player card · {POZ_EN.get(poz, poz)}", f"{GP} games this season", cipi), unsafe_allow_html=True)

    p10 = g.tail(10)
    kk = [kpi_kartite("Points", f'<span class="s">{P}</span>', f"{P / GP:.2f} per game · {G} G + {A} A",
                      likne=likne_svg(list(p10["points"].cumsum()))),
          kpi_kartite("Goals", f'<span class="s">{G}</span>', f"Shooting {_pf_sk(sh_pct, '{:.1f}')}% · PP goals {PPG}"),
          kpi_kartite("Shots on goal", f'<span class="s">{SOG}</span>', f"{SOG / GP:.1f} per game",
                      likne=likne_svg(list(p10["sog"]), "#a78bfa")),
          kpi_kartite("Ice time", f'<span class="s">{_pf_mmss(toi)}</span>', "average per game",
                      likne=likne_svg(list(p10["tm"]), "#34d399"))]
    st.markdown(f'<div class="kk-r">{"".join(kk)}</div>', unsafe_allow_html=True)

    # visi rādītāji
    fo = pd.to_numeric(g["faceoffWinningPctg"], errors="coerce")
    fo = fo[fo > 0].mean() * 100 if poz == "C" and (fo > 0).any() else None
    sif = [("Games", GP), ("Goals", G), ("Assists", A), ("Points", P), ("+/-", f"{PM:+d}"), ("PIM", PIM),
           ("Shots", SOG), ("Shooting %", _pf_sk(sh_pct, "{:.1f}")), ("PP goals", PPG), ("Hits", HIT), ("Blocks", BLK),
           ("Giveaways", GV), ("Takeaways", TK), ("Shifts / game", _pf_sk(g["shifts"].mean(), "{:.1f}")),
           ("Points / 60", _pf_sk(P / (g["tm"].sum() / 60) if g["tm"].sum() else None, "{:.2f}"))]
    if fo is not None:
        sif.append(("Faceoff %", f"{fo:.1f}"))
    with _pf_karte("visi"):
        _pf_sekcija("Season totals", "regular season games in the app's data")
        st.markdown('<div class="pf-grid">' + "".join(f'<div><small>{e(a_)}</small><b>{e(str(b_))}</b></div>' for a_, b_ in sif) + "</div>",
                    unsafe_allow_html=True)

    # pret līgu (procentiles tajā pašā pozīciju grupā, ≥ 10 spēles)
    L = da.speletaju_lideri(sk)
    if not L.empty:
        grupa = L[(L["GP"] >= 10) & ((L["Poz"] == "D") if poz == "D" else (L["Poz"] != "D"))].copy()
        for k_ in ("G", "A", "SOG", "HIT", "BLK"):
            grupa[k_ + "_sp"] = grupa[k_] / grupa["GP"]
        rr = [("Points / game", f"{P / GP:.2f}", _pf_pct(grupa["P_sp"], P / GP)),
              ("Goals / game", f"{G / GP:.2f}", _pf_pct(grupa["G_sp"], G / GP)),
              ("Assists / game", f"{A / GP:.2f}", _pf_pct(grupa["A_sp"], A / GP)),
              ("Shots / game", f"{SOG / GP:.1f}", _pf_pct(grupa["SOG_sp"], SOG / GP)),
              ("Ice time", _pf_mmss(toi), _pf_pct(grupa["TOI"], toi)),
              ("Hits / game", f"{HIT / GP:.1f}", _pf_pct(grupa["HIT_sp"], HIT / GP)),
              ("Blocks / game", f"{BLK / GP:.1f}", _pf_pct(grupa["BLK_sp"], BLK / GP)),
              ("Plus / minus", f"{PM:+d}", _pf_pct(grupa["PM"], PM))]
        with _pf_karte("liga"):
            _pf_sekcija("Compared with the league", f"percentile among {'defensemen' if poz == 'D' else 'forwards'} with 10+ games "
                                                    f"({len(grupa)}) · 50 = average")
            st.markdown('<div class="pf-js">' + "".join(_pf_josla(a_, b_, c_) for a_, b_, c_ in rr) + "</div>", unsafe_allow_html=True)

    # veiksme pēc xG + metienu karte
    m = metienu_xg_dati(VERSIJA)
    shm = m[m["metejs"] == pid] if m is not None else None
    adv = _pf_fails("fantasy_advanced.csv", VERSIJA)
    ar = None
    if adv is not None and not adv.empty and "player_id" in adv.columns:
        a_ = adv[adv["player_id"] == pid]
        ar = None if a_.empty else a_.iloc[0]
    if shm is not None and not shm.empty:
        ixg = float(shm["xg"].sum())
        gol = int(shm["varti"].sum())
        dl = gol - ixg
        if dl >= 2 and gol >= 1.3 * max(ixg, 0.1):
            verd, kl = "Running hot – scoring well above his chances; likely to cool off", "karsts"
        elif dl <= -2:
            verd, kl = "Unlucky – scoring below his chances; goals should come", "auksts"
        else:
            verd, kl = "Scoring about as expected", "vid"
        mx = max(gol, ixg, 1)
        with _pf_karte("xg"):
            _pf_sekcija("Luck check · goals vs expected (xG)", "regulation goals on unblocked shots (no empty-net, OT or shootout) · our xG model")
            st.markdown(
                f'<div class="pf-xg"><div class="pf-xgl"><div class="pf-verd {kl}">{e(verd)}</div>'
                f'<div class="pf-bar"><span>Goals</span><i class="g" style="width:{gol / mx * 100:.0f}%"></i><b>{gol}</b></div>'
                f'<div class="pf-bar"><span>Expected</span><i class="x" style="width:{ixg / mx * 100:.0f}%"></i><b>{ixg:.1f}</b></div>'
                f'<div class="pf-grid mini"><div><small>Goals − xG</small><b>{S_minus(f"{dl:+.1f}")}</b></div>'
                f'<div><small>Unblocked shots</small><b>{len(shm)}</b></div>'
                f'<div><small>xG per shot</small><b>{ixg / max(len(shm), 1):.3f}</b></div>'
                f'<div><small>High-danger shots</small><b>{int(shm["bistams"].sum())}</b></div>'
                + (f'<div><small>On-ice PDO</small><b>{float(ar["s_pdo"]):.1f}</b></div>' if ar is not None and pd.notna(ar.get("s_pdo")) else "")
                + f'</div></div><div class="pf-xgr">{_pf_ripa_svg(shm)}'
                f'<div class="pf-leg"><span><i class="g"></i>Goal</span><span><i class="m"></i>Shot · size = xG</span></div></div></div>',
                unsafe_allow_html=True)

    # padziļinātie (sezona / 30 / 14 dienas)
    if ar is not None:
        def _a(pref, k_, f_="{:.2f}"):
            v_ = ar.get(f"{pref}_{k_}")
            return _pf_sk(float(v_) if v_ is not None and pd.notna(v_) else None, f_)
        rinda = [("Games", "gp", "{:.0f}"), ("Points", "pts", "{:.0f}"), ("Power-play points", "ppp", "{:.0f}"),
                 ("Ice time / game", "toi_gp", "{:.1f}"), ("Shots / 60", "sog60", "{:.1f}"), ("ixG / 60", "ixg60", "{:.2f}"),
                 ("High-danger chances / 60", "ihdcf60", "{:.1f}"), ("Goals − ixG", "g_ixg", "{:+.1f}"),
                 ("On-ice xGF %", "xgf_pct", "{:.1f}"), ("On-ice Corsi %", "cf_pct", "{:.1f}"), ("On-ice PDO", "pdo", "{:.1f}")]
        tab = pd.DataFrame({"Stat": [a_ for a_, _, _ in rinda], "Season": [_a("s", k_, f_) for _, k_, f_ in rinda],
                            "Last 30 days": [_a("l30", k_, f_) for _, k_, f_ in rinda],
                            "Last 14 days": [_a("l14", k_, f_) for _, k_, f_ in rinda]})
        with _pf_karte("adv"):
            _pf_sekcija("Advanced", f"all situations · data through {ar.get('stats_through', '')}")
            _pf_tabula(tab, paskaidr={"Stat": "ixG = expected goals from his own shots · xGF % / Corsi % = share of expected goals / shot "
                                              "attempts for his team while he is on the ice · PDO = on-ice shooting % + save % (100 = average; "
                                              "far above usually drops)"})

    # spēļu žurnāls
    gl = g.sort_values(["datums", "game_id"], ascending=False).head(10)
    log = pd.DataFrame({
        "Date": [pd.Timestamp(d_).strftime("%b %d") for d_ in gl["datums"]],
        "Opponent": [("vs " if ha == "home" else "@ ") + _pf_pretinieks(gid, kom) for gid, ha in zip(gl["game_id"], gl["home_away"])],
        "Result": [_pf_rezs(gid, kom) for gid in gl["game_id"]],
        "G": gl["goals"].astype(int), "A": gl["assists"].astype(int), "P": gl["points"].astype(int),
        "+/-": [f"{int(v_):+d}" for v_ in gl["plusMinus"]], "SOG": gl["sog"].astype(int), "HIT": gl["hits"].astype(int),
        "BLK": gl["blockedShots"].astype(int), "PIM": gl["pim"].astype(int), "TOI": [_pf_mmss(v_) for v_ in gl["tm"]]})
    with _pf_karte("log"):
        _pf_sekcija("Last 10 games", "newest first")
        _pf_tabula(log)

    # mājās / izbraukumā / pēdējās 10
    def _split(x, nos):
        n_ = int(x["game_id"].nunique())
        if not n_:
            return None
        return {"Split": nos, "GP": n_, "G": int(x["goals"].sum()), "A": int(x["assists"].sum()), "P": int(x["points"].sum()),
                "P/GP": f"{x['points'].sum() / n_:.2f}", "SOG/GP": f"{x['sog'].sum() / n_:.1f}", "TOI": _pf_mmss(x["tm"].mean())}
    sp_ = [s_ for s_ in (_split(g, "Season"), _split(g[g["home_away"] == "home"], "Home"), _split(g[g["home_away"] == "away"], "Away"),
                         _split(g.tail(10), "Last 10"), _split(g.tail(5), "Last 5")) if s_]
    with _pf_karte("split"):
        _pf_sekcija("Splits")
        _pf_tabula(pd.DataFrame(sp_))
    nk = _pf_nak_html(kom)
    if nk:
        with _pf_karte("nak"):
            _pf_sekcija("Upcoming games", da.pilns_nosaukums(kom))
            st.markdown(nk, unsafe_allow_html=True)


def S_minus(s_):
    return str(s_).replace("-", "−")


@st.cache_data(show_spinner=False)
def _pf_pretinieki(versija):
    return {(int(r.game_id), str(r.komanda)): str(r.pretinieks) for r in DF[["game_id", "komanda", "pretinieks"]].itertuples()}


def _pf_pretinieks(gid, kom):
    return _pf_pretinieki(VERSIJA).get((int(gid), str(kom)), "?")


# ---------------------------------------------------------------- vārtsargs
def _sv_dala(serija):
    """'13/14' kolonna → (atvairīti, metieni) kopā."""
    a_ = b_ = 0
    for v_ in serija.astype(str):
        if "/" in v_:
            x_, y_ = v_.split("/", 1)
            try:
                a_ += int(x_)
                b_ += int(y_)
            except ValueError:
                pass
    return a_, b_


def _profils_vartsargs(pid, vg):  # noqa: C901
    e = _html.escape
    v = vg.copy()
    v["tm"] = v["toi"].map(da.toi_minutes)
    v = v[v["tm"] > 0]
    g = v[v["playerId"] == pid].sort_values(["datums", "game_id"])
    r0 = g.iloc[-1]
    vards, kom = str(r0["vards"]), str(r0["team"])
    GP = int(g["game_id"].nunique())
    GS = int(g["starter"].astype(str).str.lower().eq("true").sum())
    dec = g["decision"].astype(str)
    W, L, OT = int((dec == "W").sum()), int((dec == "L").sum()), int((dec == "O").sum())
    SA, SV, GA = int(g["shotsAgainst"].sum()), int(g["saves"].sum()), int(g["goalsAgainst"].sum())
    svp = SV / SA * 100 if SA else None
    gaa = GA * 60 / g["tm"].sum() if g["tm"].sum() else None
    so = int(((g["goalsAgainst"] == 0) & (g["tm"] >= 59) & (dec == "W")).sum())
    lg = da.vartsargu_lideri(v)
    lg_sv = float(lg["SV"].sum() / lg["SA"].sum() * 100) if not lg.empty and lg["SA"].sum() else None
    m = metienu_xg_dati(VERSIJA)
    shp = m[m["vartsargs"] == pid] if m is not None else None
    gsax = float(shp["xg"].sum() - shp["varti"].sum()) if shp is not None and not shp.empty else None
    # starta daļa: komandas pēdējās 10 spēles
    kom_sp = v[v["team"] == kom].sort_values(["datums", "game_id"])
    ped = kom_sp["game_id"].drop_duplicates().tail(10)
    sak = kom_sp[kom_sp["game_id"].isin(ped) & kom_sp["starter"].astype(str).str.lower().eq("true")]
    sak_n = int((sak["playerId"] == pid).sum())
    cipi = []
    if pd.notna(r0.get("numurs")):
        cipi.append(_pf_cips(f"#{int(r0['numurs'])}", "num"))
    cipi += _pf_espn_cipi(pid)
    cipi.append(_pf_cips(f"Started {sak_n} of team's last {len(ped)}", "ser" if sak_n >= 6 else ""))
    cipi += _pf_nak_cips(kom)
    st.markdown(_pf_hero(pid, vards, kom, "Goalie card", f"{GP} games · {W}-{L}-{OT}", cipi), unsafe_allow_html=True)

    g10 = g.tail(10)
    sv10 = [(s_ / a_ * 100) if a_ else None for s_, a_ in zip(g10["saves"], g10["shotsAgainst"])]
    kk = [kpi_kartite("Save %", f'<span class="s">{_pf_sk(svp, "{:.1f}")}</span>', f"league {_pf_sk(lg_sv, '{:.1f}')}",
                      likne=likne_svg([x_ for x_ in sv10 if x_ is not None], "#22d3ee")),
          kpi_kartite("Goals against avg", f'<span class="s">{_pf_sk(gaa, "{:.2f}")}</span>', f"{GA} goals against in {GP} games"),
          kpi_kartite("Record", f'<span class="s">{W}-{L}-{OT}</span>', f"{GS} starts · {so} shutouts"),
          kpi_kartite("Saved above expected", f'<span class="s">{S_minus(_pf_sk(gsax, "{:+.1f}"))}</span>',
                      "GSAx: expected goals against − goals allowed")]
    st.markdown(f'<div class="kk-r">{"".join(kk)}</div>', unsafe_allow_html=True)

    es_a, es_b = _sv_dala(g["evenStrengthShotsAgainst"])
    pp_a, pp_b = _sv_dala(g["powerPlayShotsAgainst"])
    sh_a, sh_b = _sv_dala(g["shorthandedShotsAgainst"])
    lg_sp = lg.copy()
    if not lg_sp.empty:
        lg_sp = lg_sp[lg_sp["GP"] >= 5]
    qs = int(((g["saves"] / g["shotsAgainst"].where(g["shotsAgainst"] > 0) * 100) >= (lg_sv or 90)).sum())
    sif = [("Games", GP), ("Starts", GS), ("Wins", W), ("Losses", L), ("OT / SO losses", OT), ("Shutouts", so),
           ("Shots against", SA), ("Saves", SV), ("Goals against", GA),
           ("Even-strength SV %", _pf_sk(es_a / es_b * 100 if es_b else None, "{:.1f}")),
           ("Power-play SV %", _pf_sk(pp_a / pp_b * 100 if pp_b else None, "{:.1f}")),
           ("Shorthanded SV %", _pf_sk(sh_a / sh_b * 100 if sh_b else None, "{:.1f}")),
           ("Shots against / game", f"{SA / GP:.1f}"), ("Quality starts", f"{qs} of {GP}"),
           ("Minutes", f"{g['tm'].sum():.0f}")]
    with _pf_karte("visi"):
        _pf_sekcija("Season totals", "quality start = save % at or above league average")
        st.markdown('<div class="pf-grid">' + "".join(f'<div><small>{e(a_)}</small><b>{e(str(b_))}</b></div>' for a_, b_ in sif) + "</div>",
                    unsafe_allow_html=True)

    if not lg_sp.empty:
        gs_map = {}
        if m is not None:
            mm_ = m[m["vartsargs"].notna()].groupby("vartsargs").agg(xga=("xg", "sum"), ga=("varti", "sum"))
            gs_map = ((mm_["xga"] - mm_["ga"])).to_dict()
        lg_sp["GSAx_sp"] = [gs_map.get(float(p_), np.nan) / gp_ for p_, gp_ in zip(lg_sp["playerId"], lg_sp["GP"])]
        lg_sp["SA_sp"] = lg_sp["SA"] / lg_sp["GP"]
        rr = [("Save %", _pf_sk(svp, "{:.1f}"), _pf_pct(lg_sp["SVpct"], svp)),
              ("Goals against avg", _pf_sk(gaa, "{:.2f}"), _pf_pct(lg_sp["GAA"], gaa, augsts=False)),
              ("GSAx / game", _pf_sk(gsax / GP if gsax is not None else None, "{:+.2f}"),
               _pf_pct(lg_sp["GSAx_sp"], gsax / GP if gsax is not None else None)),
              ("Win share", f"{W / max(GP, 1) * 100:.0f}%", _pf_pct(lg_sp["W"] / lg_sp["GP"], W / max(GP, 1))),
              ("Workload (shots / game)", f"{SA / GP:.1f}", _pf_pct(lg_sp["SA_sp"], SA / GP))]
        with _pf_karte("liga"):
            _pf_sekcija("Compared with the league", f"percentile among goalies with 5+ games ({len(lg_sp)}) · 50 = average")
            st.markdown('<div class="pf-js">' + "".join(_pf_josla(a_, b_, c_) for a_, b_, c_ in rr) + "</div>", unsafe_allow_html=True)

    gl = g.sort_values(["datums", "game_id"], ascending=False).head(10)
    gsx_sp = {}
    if shp is not None and not shp.empty:
        gsx_sp = (shp.groupby("game_id")["xg"].sum() - shp.groupby("game_id")["varti"].sum()).to_dict()
    log = pd.DataFrame({
        "Date": [pd.Timestamp(d_).strftime("%b %d") for d_ in gl["datums"]],
        "Opponent": [("vs " if ha == "home" else "@ ") + _pf_pretinieks(gid, kom) for gid, ha in zip(gl["game_id"], gl["home_away"])],
        "Result": [_pf_rezs(gid, kom) for gid in gl["game_id"]],
        "Dec": [{"W": "W", "L": "L", "O": "OTL"}.get(str(x_), "–") for x_ in gl["decision"]],
        "SA": gl["shotsAgainst"].astype(int), "SV": gl["saves"].astype(int), "GA": gl["goalsAgainst"].astype(int),
        "SV %": [f"{s_ / a_ * 100:.1f}" if a_ else "–" for s_, a_ in zip(gl["saves"], gl["shotsAgainst"])],
        "GSAx": [S_minus(f"{gsx_sp[float(gid)]:+.2f}") if float(gid) in gsx_sp else "–" for gid in gl["game_id"]],
        "TOI": [_pf_mmss(v_) for v_ in gl["tm"]]})
    with _pf_karte("log"):
        _pf_sekcija("Last 10 games", "newest first · GSAx from regulation shots")
        _pf_tabula(log)

    def _split(x, nos):
        n_ = int(x["game_id"].nunique())
        if not n_:
            return None
        sa_, sv_ = x["shotsAgainst"].sum(), x["saves"].sum()
        d_ = x["decision"].astype(str)
        return {"Split": nos, "GP": n_, "Record": f"{int((d_ == 'W').sum())}-{int((d_ == 'L').sum())}-{int((d_ == 'O').sum())}",
                "SV %": f"{sv_ / sa_ * 100:.1f}" if sa_ else "–", "GAA": f"{x['goalsAgainst'].sum() * 60 / x['tm'].sum():.2f}" if x["tm"].sum() else "–",
                "SA/GP": f"{sa_ / n_:.1f}"}
    sp_ = [s_ for s_ in (_split(g, "Season"), _split(g[g["home_away"] == "home"], "Home"), _split(g[g["home_away"] == "away"], "Away"),
                         _split(g.tail(10), "Last 10"), _split(g.tail(5), "Last 5")) if s_]
    with _pf_karte("split"):
        _pf_sekcija("Splits")
        _pf_tabula(pd.DataFrame(sp_))
    nk = _pf_nak_html(kom)
    if nk:
        with _pf_karte("nak"):
            _pf_sekcija("Upcoming games", da.pilns_nosaukums(kom))
            st.markdown(nk, unsafe_allow_html=True)


# ---------------------------------------------------------------- tiesnesis
def lapa_tiesnesis_profils():  # noqa: C901
    e = _html.escape
    vards = str(st.query_params.get("n") or "").strip()
    cur, prev, _info = ielasit_tiesnesus(VERSIJA)
    if not vards:
        st.markdown(lapas_galva("Referees", "Referee card", "Open a referee from the search (magnifier at the top) or the Referees table"),
                    unsafe_allow_html=True)
        return
    tab, liga = da.tiesnesu_apkopojums(cur, prev)
    key = da.atslega(vards)
    sp = da.tiesnesu_speles(cur, vards) if cur is not None else pd.DataFrame()
    if key not in tab.index and sp.empty:
        st.markdown(lapas_galva("Referees", "Referee card", ""), unsafe_allow_html=True)
        st.info("No games found for this referee.")
        return
    r = tab.loc[key] if key in tab.index else None
    vards = str(r["vards"]) if r is not None and pd.notna(r["vards"]) else vards
    gp_t = int(r["GP_t"]) if r is not None else len(sp)
    gp_p = int(r["GP_p"]) if r is not None else 0
    cipi = [_pf_cips(f"{gp_t} games this season", "num")]
    if gp_p:
        cipi.append(_pf_cips(f"{gp_p} games in previous seasons", ""))
    plan = ielasit_planotos(VERSIJA)
    nak = pd.DataFrame()
    if plan is not None and not plan.empty:
        pl = plan[(plan["loma"] == "referee") & (plan["vards"].map(da.atslega) == key)]
        if not pl.empty:
            nak = pl.drop_duplicates("game_id").copy()
            nak["t"] = pd.to_datetime(nak["sakums_utc"], utc=True).dt.tz_convert(da.LV_TZ)
            nak = nak[nak["t"] > pd.Timestamp.now(tz=da.LV_TZ) - pd.Timedelta(hours=3)].sort_values("t")
    if not nak.empty:
        n0 = nak.iloc[0]
        cipi.append(_pf_cips(f"Next: {n0['away_team']} @ {n0['home_team']} · {n0['t'].strftime('%a %b %d, %H:%M')}", "nak"))
    st.markdown(_pf_hero(None, vards, "", "Referee card", "NHL referee · penalties = minor penalties called in regulation", cipi, foto=False),
                unsafe_allow_html=True)

    if r is not None:
        lb = liga["blend"]
        rank_t = tab[(tab["GP_t"] + tab["GP_p"]) >= 10]["kopa"].rank(ascending=False, method="min")
        rk = int(rank_t.get(key)) if key in rank_t.index and pd.notna(rank_t.get(key)) else None
        dlt_ = S_minus(_pf_sk(r["kopa"] - lb["kopa"] if pd.notna(r["kopa"]) else None, "{:+.2f}"))
        kk = [kpi_kartite("Penalties / game", f'<span class="s">{_pf_sk(r["kopa"], "{:.2f}")}</span>',
                          f"league {lb['kopa']:.2f} · {dlt_}"),
              kpi_kartite("On home team", f'<span class="s">{_pf_sk(r["majas"], "{:.2f}")}</span>', f"league {lb['majas']:.2f}"),
              kpi_kartite("On road team", f'<span class="s">{_pf_sk(r["viesi"], "{:.2f}")}</span>', f"league {lb['viesi']:.2f}"),
              kpi_kartite("Rank", f'<span class="s">{rk if rk else "–"}</span>',
                          f"of {len(rank_t)} refs with 10+ games (1 = most penalties)")]
        st.markdown(f'<div class="kk-r">{"".join(kk)}</div>', unsafe_allow_html=True)
        rinda = [("Penalties / game", "kopa"), ("On home team", "majas"), ("On road team", "viesi"),
                 ("1st period", "p1"), ("2nd period", "p2"), ("3rd period", "p3")]
        tb = pd.DataFrame({"Stat": [a_ for a_, _ in rinda],
                           "This season": [_pf_sk(r.get(f"{k_}_t"), "{:.2f}") for _, k_ in rinda],
                           "Previous seasons": [_pf_sk(r.get(f"{k_}_p"), "{:.2f}") for _, k_ in rinda],
                           "Combined": [_pf_sk(r.get(k_), "{:.2f}") for _, k_ in rinda],
                           "League": [_pf_sk(lb.get(k_), "{:.2f}") for _, k_ in rinda],
                           "vs league": [S_minus(_pf_sk(r.get(k_) - lb.get(k_) if pd.notna(r.get(k_)) else None, "{:+.2f}")) for _, k_ in rinda]})
        with _pf_karte("ref"):
            _pf_sekcija("Penalty profile", "combined = this season and previous seasons, pulled toward the league average for small samples")
            mx = max([float(r.get(k_) or 0) for k_ in ("p1", "p2", "p3")] + [float(lb.get(k_) or 0) for k_ in ("p1", "p2", "p3")] + [0.1])
            st.markdown('<div class="pf-per">' + "".join(
                f'<div><small>{e(n_)}</small><span class="pf-pb"><i class="t" style="height:{float(r.get(k_) or 0) / mx * 100:.0f}%"></i>'
                f'<i class="l" style="height:{float(lb.get(k_) or 0) / mx * 100:.0f}%"></i></span><b>{_pf_sk(r.get(k_), "{:.2f}")}</b></div>'
                for n_, k_ in (("P1", "p1"), ("P2", "p2"), ("P3", "p3")))
                + '<p><span><i class="t"></i>This referee</span><span><i class="l"></i>League</span></p></div>', unsafe_allow_html=True)
            _pf_tabula(tb)

    if not sp.empty:
        rows = []
        for kom_ in sorted(set(sp["home_team"]) | set(sp["away_team"])):
            h_ = sp[sp["home_team"] == kom_]
            a_ = sp[sp["away_team"] == kom_]
            n_ = len(h_) + len(a_)
            pen = int(h_["pen_home"].sum() + a_["pen_away"].sum())
            opp = int(h_["pen_away"].sum() + a_["pen_home"].sum())
            rows.append({"Team": kom_, "Games": n_, "Penalties on team": pen, "On opponents": opp, "Per game": f"{pen / n_:.2f}"})
        tt = pd.DataFrame(rows).sort_values(["Games", "Penalties on team"], ascending=False)
        tt["Team"] = [HtmlSuna(f'<span class="fb pf-tk"><img class="tb-logo" src="{_html.escape(da.logo_url(k_))}" alt="">'
                               f'{nav_saite("t", k_, k_)}</span>') for k_ in tt["Team"]]
        with _pf_karte("kom"):
            _pf_sekcija("Teams this season", "penalties called on each team in his games")
            _pf_tabula(tt)
        lg_avg = float(liga["t"]["kopa"]) if pd.notna(liga["t"]["kopa"]) else None
        log = pd.DataFrame({
            "Date": [pd.Timestamp(d_).strftime("%b %d") for d_ in sp["datums"]],
            "Game": sp["away_team"] + " @ " + sp["home_team"],
            "Home pen.": sp["pen_home"].astype(int), "Road pen.": sp["pen_away"].astype(int), "Total": sp["pen_total"].astype(int),
            "P1-P2-P3": [f"{int(a_)}-{int(b_)}-{int(c_)}" for a_, b_, c_ in zip(sp["pen_p1"], sp["pen_p2"], sp["pen_p3"])],
            "PIM": (sp["pim_home"] + sp["pim_away"]).astype(int),
            "vs league": [S_minus(f"{t_ - lg_avg:+.1f}") if lg_avg is not None else "–" for t_ in sp["pen_total"]]})
        with _pf_karte("log"):
            _pf_sekcija("Games this season", "newest first")
            _pf_tabula(log)
    if not nak.empty:
        with _pf_karte("nak"):
            _pf_sekcija("Upcoming assignments", "announced referees")
            st.markdown('<div class="pf-nak">' + "".join(
                f'<a class="nav-a pf-nk" data-nav="c:{e(x_.home_team)}-{e(x_.away_team)}" '
                f'href="{e(iekseja_saite("compare", teams=f"{x_.home_team}-{x_.away_team}"))}" target="_blank" rel="noopener">'
                f'<small>{e(x_.t.strftime("%a %b %d"))}</small><span class="pf-2l"><img src="{e(da.logo_url(x_.away_team))}" alt="">'
                f'<img src="{e(da.logo_url(x_.home_team))}" alt=""></span><b>{e(x_.away_team)} @ {e(x_.home_team)}</b>'
                f'<small>{e(x_.t.strftime("%H:%M"))}</small><i class="pf-cmp">Compare ⇄</i></a>' for x_ in nak.head(6).itertuples()) + "</div>",
                unsafe_allow_html=True)


# ============================================================================
# LAPA: TIESNEŠI
# ============================================================================
def lapa_tiesnesi():
    lapas_virsraksts("referees")
    cur, prev, info = ielasit_tiesnesus(VERSIJA)
    if info:
        st.warning(info)
    if cur is None and prev is None:
        st.info("Tiesnešu dati vēl nav pieejami. Tie parādīsies pēc nākamās datu atjaunināšanas "
                "(sezonas/tiesnesi.csv); iepriekšējo sezonu dati – sezonas/vesture/<sezona>/tiesnesi.csv.")
        return
    db_sez = da.vestures_sezonas()
    db_txt = ", ".join(f"{s_[:4]}/{s_[6:]}" for s_ in db_sez) if db_sez else "nav"

    with st.expander("Aprēķina iestatījumi", expanded=False):
        c1, c2 = st.columns(2)
        w_prev = c1.slider("DB svars (%)", 0, 100, 60, 5, key="ti_w",
                           help=f"DB = iepriekšējās sezonas kopā ({db_txt})") / 100
        k = c2.slider("Līgas vidējā korekcija K (spēles)", 0, 30, 10, key="ti_k")
        st.caption(f"Kombinētais rādītājs = {w_prev:.0%} × DB ({db_txt}) + {1 - w_prev:.0%} × šī sezona. "
                   f"Katra sezonas komponente tiek pievilkta pie līgas vidējā, kas vienāds ar {k} spēlēm: "
                   "jaunam tiesnesim vai ar maz spēlēm rādītājs ir tuvu līgas vidējam.")

    tab, liga = da.tiesnesu_apkopojums(cur, prev, w_prev=w_prev, k=k)
    if tab.empty:
        st.info("Nav tiesnešu datu.")
        return
    if prev is None:
        st.caption("Iepriekšējo sezonu dati (sezonas/vesture/<sezona>/tiesnesi.csv) nav atrasti, tāpēc tiek lietota tikai šī sezona.")

    m = st.columns(4)
    m[0].metric("Līgas vidējais šosezon", fmt(liga["t"]["kopa"]), border=True)
    m[1].metric("Līgas vidējais DB", f"{liga['p']['kopa']:.2f}" if pd.notna(liga["p"]["kopa"]) else "–", border=True,
                help=f"Iepriekšējās sezonas kopā: {db_txt}")
    m[2].metric("Tiesneši datubāzē", len(tab), border=True)
    m[3].metric("Spēles ar tiesnešiem šosezon",
                0 if cur is None else int(cur.loc[cur["loma"] == "referee", "game_id"].nunique()), border=True)

    t_tab, t_rez, t_spele = st.tabs(["Tiesnešu tabula", "Gaidāmie noraidījumi spēlei", "Tiesneša spēles"])
    with t_tab:
        min_sp = st.slider("Rādīt tiesnešus ar vismaz tik spēlēm (šī sezona + DB kopā)", 0, 150, 0, key="ti_min")
        t = tab[(tab["GP_t"] + tab["GP_p"]) >= min_sp].sort_values("kopa", ascending=False).reset_index(drop=True)
        vis = pd.DataFrame({
            "Tiesnesis": [HtmlSuna(f'<span class="fb">{nav_saite("r", v_, v_)}</span>') for v_ in t["vards"]], "Spēles šosezon": t["GP_t"], "Spēles DB": t["GP_p"],
            "Noraid. vid. šosezon": t["kopa_t"], "Noraid. vid. DB": t["kopa_p"],
            "Kombinētais": t["kopa"], "Pret līgu": t["kopa_vs_liga"],
            "Mājas komanda": t["majas"], "Viesu komanda": t["viesi"], "Dati": t["dati"]})
        fm = st.column_config.NumberColumn(format="%.2f")
        rtabula(vis, hide_index=True, width="stretch",
                     height=min(900, 35 * (len(vis) + 1) + 3),
                     column_config={"Noraid. vid. šosezon": fm, "Noraid. vid. DB": fm, "Kombinētais": fm,
                                    "Mājas komanda": fm, "Viesu komanda": fm,
                                    "Pret līgu": st.column_config.NumberColumn(format="%+.2f")},
                     paskaidr={"Spēles DB": f"Spēles iepriekšējās sezonās kopā ({db_txt})",
                               "Noraid. vid. šosezon": "Vidēji noraidījumi spēlē šosezon (abām komandām kopā)",
                               "Noraid. vid. DB": f"Vidēji noraidījumi spēlē iepriekšējās sezonās kopā ({db_txt})",
                               "Kombinētais": "Šīs sezonas un DB vidējais, pievilkts pie līgas vidējā (sk. Aprēķina iestatījumi)",
                               "Pret līgu": "Kombinētais mīnus līgas vidējais: + = vairāk noraidījumu nekā vidēji",
                               "Mājas komanda": "Kombinētie noraidījumi mājas komandai spēlē",
                               "Viesu komanda": "Kombinētie noraidījumi viesu komandai spēlē",
                               "Dati": "Spēļu skaits (šī sezona + DB): Maz < 8 spēles, Vidēji 8–19, OK 20+"})
        st.caption("Noraidījumi = abu komandu minor sodu skaits spēles pamatlaikā (dubultais minor = 2; bez major, 10 min disciplinārajiem un kautiņiem), "
                   f"ko pieskaita katram spēles tiesnesim. DB = iepriekšējās sezonas kopā ({db_txt}).")

    with t_rez:
        vardi = tab["vards"].dropna().sort_values().tolist()
        izv = st.multiselect("Spēles tiesneši (parasti divi)", vardi, max_selections=3, key="ti_izv")
        pr = da.tiesnesu_prognoze(tab, liga, izv)
        if not izv:
            st.caption("Nav izvēlēts neviens tiesnesis, tāpēc rādīts līgas kombinētais vidējais.")
        c = st.columns(3)
        c[0].metric("Noraidījumi spēlē kopā", f"{pr['kopa']:.2f}", f"{pr['kopa'] - liga['blend']['kopa']:+.2f} pret līgu",
                    border=True)
        c[1].metric("Mājas komandai", f"{pr['majas']:.2f}", border=True)
        c[2].metric("Viesu komandai", f"{pr['viesi']:.2f}", border=True)
        c = st.columns(3)
        for i, per in enumerate(("p1", "p2", "p3")):
            c[i].metric(f"{i + 1}. periodā", f"{pr[per]:.2f}", f"{pr[per] - liga['blend'][per]:+.2f} pret līgu", border=True)
        st.caption("Šo vērtību vēlāk var padot modelim (da.tiesnesu_prognoze), lai koriģētu noraidījumu prognozi.")

    with t_spele:
        if cur is None:
            st.info("Šosezon vēl nav tiesnešu spēļu.")
        else:
            vards = st.selectbox("Tiesnesis", sorted(cur.loc[cur["loma"] == "referee", "vards"].unique()), key="ti_sel")
            sp = da.tiesnesu_speles(cur, vards)
            rtabula(pd.DataFrame({
                "Datums": [i18n.datums(x_, "%d.%m.%Y") for x_ in pd.to_datetime(sp["datums"])],
                "Spēle": sp["away_team"] + " @ " + sp["home_team"],
                "Noraid. mājas": sp["pen_home"], "Noraid. viesi": sp["pen_away"], "Kopā": sp["pen_total"],
                "PIM min": sp["pim_home"] + sp["pim_away"]}), hide_index=True, width="stretch")

# ============================================================================
# JAUNAIS DIZAINS – KOPĪGIE ELEMENTI (kopš v1.1.58): lapas galva, segmentu pogas, kartītes, KPI kartītes ar līkni
#   Lapas galva: lapas_galva() – uzraksts virs (piem., SPĒLĒTĀJI), virsraksts (pirmais vārds trekns, pārējie plāni), apraksts;
#     konteiners galva_<x> (pa kreisi galva, pa labi gdala_<x> ar pogām).
#   Kartīte: konteiners karte_<x> (fons, apmale, noapaļota); tās galva kgalva_<x>, filtri kfiltri_<x>.
#   KPI: kpi_kartites_html() – 4 kartītes rindā (planšetē / telefonā 2).
#   Segmentu pogas: visas izvele() / sledzis() grupas (konteineri pgr_*) – viena josla ar aktīvo izceltu ciānā.
# ============================================================================
DIZAINS_CSS = """<style>
:root { --d-t: #e8edf7; --d-m: rgba(232,237,247,.68); --d-d: rgba(232,237,247,.48); --d-b: rgba(255,255,255,.10); --d-b2: rgba(255,255,255,.06);
  --d-kart: rgba(9,14,66,.55); --d-kart-ena: 0 10px 30px rgba(0,0,25,.18); --d-c: #22d3ee; --d-c2: #67e8f9; --d-v: #a78bfa; --d-p: #f472b6;
  --d-seg: rgba(255,255,255,.04); --d-seg-h: rgba(255,255,255,.06); --d-seg-akt: rgba(34,211,238,.13); --d-seg-loks: rgba(34,211,238,.34);
  --d-flise: rgba(255,255,255,.035); --d-galva: #070c52; --d-sliede: rgba(255,255,255,.08); --d-x: rgba(255,255,255,.16);
  --d-zals: #34d399; --d-dzelt: #fbbf24; --d-dzelt-t: #fcd34d; --d-sark: #f87171; }
html.gaiss { --d-t: #0b1f4a; --d-m: rgba(11,31,74,.72); --d-d: rgba(11,31,74,.52); --d-b: rgba(11,31,74,.10); --d-b2: rgba(11,31,74,.07);
  --d-kart: rgba(255,255,255,.76); --d-kart-ena: 0 1px 2px rgba(11,31,74,.04), 0 14px 34px rgba(11,31,74,.08); --d-c: #0891b2; --d-c2: #0e7490;
  --d-v: #7c3aed; --d-p: #db2777; --d-seg: rgba(255,255,255,.78); --d-seg-h: rgba(11,31,74,.05); --d-seg-akt: rgba(8,145,178,.12);
  --d-seg-loks: rgba(8,145,178,.38); --d-flise: rgba(11,31,74,.035); --d-galva: #f5f8fc; --d-sliede: rgba(11,31,74,.08); --d-x: rgba(11,31,74,.16);
  --d-zals: #059669; --d-dzelt: #d97706; --d-dzelt-t: #b45309; --d-sark: #dc2626; }

/* ----- lapas galva ----- */
[class*="st-key-galva_"] { display: flex !important; flex-direction: row !important; flex-wrap: wrap; align-items: flex-end; justify-content: space-between;
  gap: 14px 28px !important; margin: .1rem 0 1.1rem; }
[class*="st-key-galva_"] > div { width: auto !important; flex: 0 1 auto; min-width: 0; }
[class*="st-key-galva_"] [data-testid="stMarkdownContainer"] { margin-bottom: 0 !important; }
[class*="st-key-gdala_"] { display: flex !important; flex-direction: row !important; flex-wrap: wrap; align-items: center; justify-content: flex-end; gap: 10px !important; }
[class*="st-key-gdala_"] > div { width: auto !important; }
.lg-u { font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif; font-size: 11px; font-weight: 800; letter-spacing: .28em; text-transform: uppercase;
  color: var(--d-c); margin-bottom: 6px; }
.lg-v { font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif; font-size: 38px; font-weight: 800; letter-spacing: -.035em; line-height: 1.06; color: var(--d-t); }
.lg-v span { font-weight: 300; }
.lg-a { margin-top: 8px; font-size: 14.5px; line-height: 1.45; color: var(--d-m); max-width: 600px; }
@media (max-width: 768px) { .lg-v { font-size: 30px; } .lg-a { font-size: 13.5px; } [class*="st-key-gdala_"] { justify-content: flex-start; } }

/* ----- segmentu pogas (visas izvele / sledzis grupas) ----- */
[class*="st-key-pg_"] { width: auto !important; gap: 5px !important; }
.pg-lab { font-size: 10.5px; font-weight: 700; letter-spacing: .14em; text-transform: uppercase; color: var(--d-d); opacity: 1; margin: 0 0 0 .2rem; }
[class*="st-key-pgr_"] { display: inline-flex !important; flex-direction: row !important; flex-wrap: wrap; gap: 2px !important; width: auto !important; max-width: 100%;
  padding: 3px !important; border-radius: 12px; background: var(--d-seg); border: 1px solid var(--d-b); box-sizing: border-box; }
[class*="st-key-pgr_"] > div { width: auto !important; flex: 0 0 auto; }
[class*="st-key-pgr_"] button { background: transparent !important; border: 0 !important; box-shadow: none !important; border-radius: 9px !important;
  min-height: 32px !important; padding: 4px 13px !important; transform: none !important; transition: background .15s ease, color .15s ease; }
[class*="st-key-pgr_"] button p { color: var(--d-m) !important; font-weight: 600 !important; font-size: 13.5px !important; }
[class*="st-key-pgr_"] button:hover { background: var(--d-seg-h) !important; transform: none !important; box-shadow: none !important; }
[class*="st-key-pgr_"] button:hover p { color: var(--d-t) !important; }
[class*="st-key-pgr_"] button[data-testid="stBaseButton-primary"], [class*="st-key-pgr_"] button[kind="primary"] {
  background: var(--d-seg-akt) !important; box-shadow: inset 0 0 0 1px var(--d-seg-loks) !important; }
[class*="st-key-pgr_"] button[data-testid="stBaseButton-primary"] p, [class*="st-key-pgr_"] button[kind="primary"] p { color: var(--d-t) !important; }
[class*="st-key-pgr_"] button:focus-visible { outline: 2px solid var(--d-c); outline-offset: 1px; }

/* ----- kārtošanas poga virs tabulām ("⇅ Kārtot") – tāda pati kā segmentu pogas ----- */
[class*="st-key-tbs_"] button { background: var(--d-seg) !important; border: 1px solid var(--d-b) !important; box-shadow: none !important;
  border-radius: 10px !important; min-height: 32px !important; }
[class*="st-key-tbs_"] button p { color: var(--d-m) !important; font-size: 13px !important; }
[class*="st-key-tbs_"] button:hover { background: var(--d-seg-h) !important; } [class*="st-key-tbs_"] button:hover p { color: var(--d-t) !important; }

/* ----- kartīte ----- */
[class*="st-key-karte_"] { background: var(--d-kart); border: 1px solid var(--d-b); border-radius: 20px; padding: 18px 20px 12px !important;
  box-shadow: var(--d-kart-ena); gap: .7rem !important; }
[class*="st-key-kgalva_"] { display: flex !important; flex-direction: row !important; flex-wrap: wrap; justify-content: space-between; align-items: flex-start;
  gap: 12px 20px !important; }
[class*="st-key-kgalva_"] > div { width: auto !important; min-width: 0; }
[class*="st-key-kgalva_"] [data-testid="stMarkdownContainer"] { margin-bottom: 0 !important; }
[class*="st-key-kfiltri_"] { display: flex !important; flex-direction: row !important; flex-wrap: wrap; gap: 8px 10px !important; align-items: center; justify-content: flex-end; }
[class*="st-key-kfiltri_"] > div { width: auto !important; }
[class*="st-key-kmin_"] { display: flex !important; flex-direction: row !important; align-items: center; gap: 8px !important; }
[class*="st-key-kmin_"] > div { width: auto !important; }
.kg-v { font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif; font-size: 17px; font-weight: 700; color: var(--d-t); letter-spacing: -.01em; }
.kg-a { font-size: 12.5px; color: var(--d-d); margin-top: 3px; }
.kg-l { font-size: 10.5px; font-weight: 700; letter-spacing: .14em; text-transform: uppercase; color: var(--d-d); white-space: nowrap; }
[class*="st-key-karte_"] [data-testid="stCaptionContainer"] { color: var(--d-d) !important; }
/* tabula kartītē: bez vertikālām līnijām, virsraksti ar lielajiem burtiem */
[class*="st-key-karte_"] .tb { font-size: 13.5px; border: 0 !important; }
[class*="st-key-karte_"] .tb :is(th, td) { border-left: 0 !important; border-right: 0 !important; border-top: 0 !important; }
[class*="st-key-karte_"] .tb th { background: var(--d-galva) !important; font-size: 10.5px; font-weight: 700; letter-spacing: .12em; text-transform: uppercase;
  color: var(--d-d) !important; border-bottom: 1px solid var(--d-b) !important; padding-top: .55rem; padding-bottom: .55rem; }
[class*="st-key-karte_"] .tb td { border-bottom: 1px solid var(--d-b2) !important; padding-top: .55rem; padding-bottom: .55rem; }
[class*="st-key-karte_"] .tb td.c0, [class*="st-key-karte_"] .tb td.c1 { background: var(--d-galva) !important; }
[class*="st-key-karte_"] .tb td.c0 { color: var(--d-d); font-weight: 600; }
[class*="st-key-karte_"] .tb tbody tr:hover td { background: rgba(34,211,238,.05) !important; }
@media (min-width: 1401px) { [class*="st-key-karte_"] .tb td.c0, [class*="st-key-karte_"] .tb td.c1 { background: transparent !important; } }

/* ----- KPI kartītes ----- */
.kk-r { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px; margin: 0 0 16px; }
.kk { position: relative; overflow: hidden; background: var(--d-kart); border: 1px solid var(--d-b); border-radius: 18px; padding: 14px 18px 13px;
  box-shadow: var(--d-kart-ena); min-width: 0; }
.kk-u { display: flex; align-items: center; gap: 7px; font-size: 10.5px; font-weight: 800; letter-spacing: .16em; text-transform: uppercase; color: var(--d-d);
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.kk-u i { flex: none; width: 13px; height: 13px; background: var(--d-c); -webkit-mask: var(--ik) center / contain no-repeat; mask: var(--ik) center / contain no-repeat; }
.kk-v { display: flex; align-items: center; gap: 9px; margin-top: 8px; min-width: 0; }
.kk-v .s { flex: none; font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif; font-size: 26px; font-weight: 800; color: var(--d-t); letter-spacing: -.02em; line-height: 1.1; }
.kk-v .n { font-size: 15px; font-weight: 600; color: var(--d-t); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; min-width: 0; }
.kk-v .n.liels { font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif; font-size: 22px; font-weight: 800; letter-spacing: -.02em; }
.kk-v img { flex: none; width: 30px; height: 30px; object-fit: contain; }
.kk-a { font-size: 12.5px; color: var(--d-d); margin-top: 4px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.kk.ar-l .kk-a { padding-right: 112px; }
.kk-l { position: absolute; right: 14px; bottom: 12px; width: 104px; height: 34px; }
@media (max-width: 1100px) { .kk-r { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
@media (max-width: 560px) { .kk-r { gap: 10px; } .kk { padding: 12px 13px; } .kk-l { display: none; } .kk.ar-l .kk-a { padding-right: 0; }
  .kk-v .s { font-size: 22px; } .kk-v .n.liels { font-size: 17px; } .kk-v .n { font-size: 13.5px; white-space: normal; line-height: 1.25; }
  .kk-u { font-size: 9.5px; letter-spacing: .1em; white-space: normal; line-height: 1.3; } .kk-a { white-space: normal; line-height: 1.35; font-size: 12px; } }
/* esošās KPI kartītes (Picks, Fakti u.c.) tādā pašā izskatā */
html .kpi, html .kn { background: var(--d-kart) !important; border: 1px solid var(--d-b) !important; border-radius: 18px; box-shadow: var(--d-kart-ena); }
html .kpi-l { font-size: 10.5px; font-weight: 800; letter-spacing: .14em; color: var(--d-d); opacity: 1; }
html .kpi-v { color: var(--d-t); }

/* ----- Karstākie spēlētāji: šūnas ----- */
.ksp { display: inline-flex; align-items: center; gap: 11px; }
.ksp img { width: 32px !important; height: 32px !important; max-width: none !important; object-fit: contain; flex: none; }
.ksp b { display: block; font-weight: 700; font-size: 14px; color: var(--d-t); }
.ksp small { display: flex; align-items: center; gap: 7px; font-size: 12px; color: var(--d-d); margin-top: 1px; white-space: nowrap; }
.ksp small .kss { gap: 5px; }
.kh { display: inline-flex; align-items: center; gap: 9px; }
.kh b { font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif; font-size: 15px; font-weight: 800; min-width: 2rem; text-align: right; color: var(--d-t); }
.kh-j { display: inline-block; width: 92px; height: 6px; border-radius: 6px; background: var(--d-sliede); overflow: hidden; }
.kh-j .kh-f { display: block; height: 100%; border-radius: 6px; background: linear-gradient(90deg, var(--d-c), var(--d-v), var(--d-p)); }
.tb .kh.spw { border-bottom: 0; }
.fb.kser { display: inline-flex; align-items: center; gap: 4px; padding: 2px 9px; border-radius: 999px; font-size: 12px; font-weight: 700; white-space: nowrap;
  border: 1px solid var(--d-b); color: var(--d-d); }
.kser.k { background: rgba(251,191,36,.12); border-color: rgba(251,191,36,.38); color: var(--d-dzelt-t); }
.kser svg { width: 11px; height: 11px; }
.fb.kf .kst b { background: var(--d-c); } .fb.kf .kst b.v { background: var(--d-v); }

/* ----- šaurāki ekrāni: tabula kartītē ritinās horizontāli (virsraksta rinda pielīp lodziņa augšā) ----- */
@media (max-width: 1400px) {
  [class*="st-key-karte_"] .tb-wrap { overflow-x: auto; }
  [class*="st-key-karte_"] .tb-wrap.garsa { max-height: 72vh; overflow: auto; overscroll-behavior: contain; }
  [class*="st-key-karte_"] .tb thead th { top: 0 !important; }
}
@media (max-width: 768px) {
  [class*="st-key-kfiltri_"] { justify-content: flex-start; }
  [class*="st-key-karte_"] { padding: 16px 14px 10px !important; border-radius: 18px; }
}
</style>"""


def lapas_galva(uzraksts, virsraksts, apraksts=""):
    """Lapas galva: uzraksts virs (ciāns), virsraksts (pirmais vārds trekns, pārējie plāni), apraksts zem. Teksti tiek tulkoti šeit."""
    e = _html.escape
    pirmais, _, parejie = T(virsraksts).partition(" ")
    v = e(pirmais) + (f" <span>{e(parejie)}</span>" if parejie else "")
    return (f'<div class="lg"><div class="lg-u">{e(T(uzraksts))}</div><div class="lg-v" role="heading" aria-level="1">{v}</div>'
            + (f'<div class="lg-a">{e(T(apraksts))}</div>' if apraksts else "") + "</div>")


def likne_svg(vertibas, krasa="#22d3ee"):
    """Maza līkne KPI kartītei (vecākā → jaunākā vērtība)."""
    v = [float(x) for x in vertibas if x is not None and not pd.isna(x)]
    if len(v) < 2:
        return ""
    w, h, mx = 104, 34, max(max(v), 1.0)
    pts = [(3 + i * (w - 6) / (len(v) - 1), h - 4 - (x / mx) * (h - 10)) for i, x in enumerate(v)]
    lin = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    lauk = f"M{pts[0][0]:.1f},{h} L" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + f" L{pts[-1][0]:.1f},{h} Z"
    gid = f"kl{zlib.crc32(lin.encode()) % 1000000}"
    return (f'<svg class="kk-l" viewBox="0 0 {w} {h}" aria-hidden="true"><defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{krasa}" stop-opacity=".34"/><stop offset="1" stop-color="{krasa}" stop-opacity="0"/></linearGradient></defs>'
            f'<path d="{lauk}" fill="url(#{gid})"/><polyline points="{lin}" fill="none" stroke="{krasa}" stroke-width="2" stroke-linejoin="round" '
            f'stroke-linecap="round"/><circle cx="{pts[-1][0]:.1f}" cy="{pts[-1][1]:.1f}" r="2.8" fill="{krasa}"/></svg>')


def kpi_kartite(uzraksts, vertiba_html, apraksts="", ikona=None, likne=""):
    """Viena KPI kartīte (teksti jau tulkoti; vertiba_html – gatavs HTML)."""
    e = _html.escape
    ik = f"<i style='--ik: {_ik_url(ikona)}'></i>" if ikona else ""
    return (f'<div class="kk{" ar-l" if likne else ""}"><div class="kk-u">{ik}{e(uzraksts)}</div><div class="kk-v">{vertiba_html}</div>'
            f'<div class="kk-a">{e(apraksts)}</div>{likne}</div>')


# ============================================================================
# LAPA: KARSTĀKIE SPĒLĒTĀJI (jaunais dizains kopš v1.1.58)
# ============================================================================
KARST_IK = {                                                 # B variants: vienkrāsainas SVG ikonas (krāsa no CSS, kā formas stabiņiem)
    "f": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M13.5 1s1 3.5-1.5 6.5S8 12 9 15c-2-1-3-3-3-5C3 13 3 22 12 23c6 0 9-4 9-9 0-6-5-8-7.5-13z"/></svg>',
    "m": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12 3 2 12h3v8h5v-6h4v6h5v-8h3z"/></svg>',
    "v": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M21 16v-2l-8-5V3.5a1.5 1.5 0 0 0-3 0V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5z"/></svg>',
}
POZ_NOS = {"C": "Centrs", "L": "Kreisais malējais", "R": "Labais malējais", "D": "Aizsargs"}
POZ_IS = {"C": "C", "L": "LW", "R": "RW", "D": "D"}            # telefonā (kopš v1.1.64) – īsi, lai zem vārda ietilptu arī ikonas


def _ik_html(veids, kl, n=""):
    """Ikona paskaidrojuma tekstam (tādā pašā izskatā kā tabulā)."""
    return f'<span class="kss"><span class="kik {kl}">{KARST_IK[veids] * (2 if kl == "f3" else 1)}{n}</span></span>'


@st.cache_data(show_spinner=False)
def karsto_lideri(versija, logs=5):
    """Līgas līderi KPI kartītēm: katra spēlētāja pēdējās `logs` spēles; tikai aktīvie (spēlējuši savas komandas pēdējā spēlē).
    Atgriež {"varti": (vārds, komanda, skaits, [pa spēlēm]), "metieni": (...), "serija": (vārds, komanda, spēles)} vai None."""
    sk = ielasit_papildu("speletaji", versija)
    if sk is None or sk.empty:
        return None
    x = sk[["datums", "game_id", "team", "playerId", "vards", "goals", "points", "sog"]].copy()
    x["_d"] = pd.to_datetime(x["datums"], errors="coerce")
    x = x.sort_values(["playerId", "_d", "game_id"])
    kom_ped = x.groupby("team")["_d"].max()
    sp = x.groupby("playerId").agg(_d=("_d", "max"), team=("team", "last"), vards=("vards", "last"))
    aktivi = sp.index[sp["_d"] >= sp["team"].map(kom_ped)]
    x = x[x["playerId"].isin(aktivi)]
    if x.empty:
        return None
    w = x.groupby("playerId").tail(logs)
    s = w.groupby("playerId").agg(G=("goals", "sum"), P=("points", "sum"), SOG=("sog", "sum"))
    out = {}
    for atsl, kol, papild in (("varti", "G", "P"), ("metieni", "SOG", "G")):
        pid = s.sort_values([kol, papild], ascending=False).index[0]
        vert = w[w["playerId"] == pid]["goals" if kol == "G" else "sog"].fillna(0).tolist()
        out[atsl] = (sp.at[pid, "vards"], sp.at[pid, "team"], int(s.at[pid, kol]), vert)
    ser = x.groupby("playerId")["points"].agg(lambda v: da._trailing_serija(v.fillna(0).values))
    pts = x.groupby("playerId")["points"].sum()
    pid = pd.DataFrame({"s": ser, "p": pts}).sort_values(["s", "p"], ascending=False).index[0]
    out["serija"] = (sp.at[pid, "vards"], sp.at[pid, "team"], int(ser.at[pid]))
    return out


def lapa_karstie():
    sk = ielasit_papildu("speletaji", VERSIJA)
    if sk is None:
        st.info("Spēlētāju dati (sezonas/speletaji.csv) vēl nav pieejami.")
        return
    e = _html.escape
    max_gp = int(sk.groupby("playerId").size().max())
    min_noklus = str(max(2, min(3, max_gp)))
    # izvēles (pogas ir zemāk – galvā un kartītē; vērtības vajag jau tagad, lai aprēķinātu tabulu un KPI)
    MET, POZ, MIN = ["Punkti", "Vārti", "Piespēles"], ["Visi", "Uzbrucēji", "Aizsargi"], ["2", "3", "4", "5"]
    metrika = _izv_vertiba("ks_m", MET, "Punkti")
    poz = _izv_vertiba("ks_poz2", POZ, "Visi")
    min_sp = int(_izv_vertiba("ks_min2", MIN, min_noklus))

    with st.container(key="galva_ks"):
        st.markdown(lapas_galva("Spēlētāji", "Karstākie spēlētāji",
                                "Kurš tieši tagad spēlē virs sava līmeņa – atjaunots katru rītu pēc spēlēm."), unsafe_allow_html=True)
        with st.container(key="gdala_ks"):
            kart = izvele("", ["Karstākie kopā", "Virs savas normas"], key="ks_kart")

    logs = 5                                               # logs vienmēr pēdējās 5 spēles
    mkods = {"Punkti": "punkti", "Vārti": "vardi", "Piespēles": "piespeles"}[metrika]
    nos = {"punkti": "punkti", "vardi": "vārti", "piespeles": "piespēles"}[mkods]
    kol_m = {"punkti": "points", "vardi": "goals", "piespeles": "assists"}[mkods]
    norma = kart == "Virs savas normas"
    res = da.karstie_speletaji(sk, mkods, logs, min_sp, kartot="norma" if norma else "kopa")
    if not res.empty:
        res = res[(res["z"].notna()) | res["tr_serija"]] if norma else res[res["karstums"].notna() | res["tr_serija"]]
    if not res.empty and poz != "Visi":
        res = res[res["grupa"] == ("D" if poz == "Aizsargi" else "F")]
    res = res.head(50)

    # ---- KPI: karstākais (tabulas pirmais) + līgas līderi pēdējās 5 spēlēs ----
    kk = []
    if not res.empty:
        r0 = res.iloc[0]
        if norma:
            apr = T("{} {} pēdējās {} · virs normas {}σ", int(r0["m_w"]), T(nos), int(r0["n_w"]), f"{r0['z']:+.1f}") if pd.notna(r0["z"]) else ""
        else:
            apr = T("{} {} pēdējās {} · karstums {}/100", int(r0["m_w"]), T(nos), int(r0["n_w"]), f"{r0['karstums']:.0f}") if pd.notna(r0["karstums"]) else ""
        kk.append(kpi_kartite(T("Visvairāk virs normas") if norma else T("Karstākais šobrīd"),
                              f'<img src="{e(da.logo_url(r0["Komanda"]))}" alt=""><span class="n liels">{e(r0["Speletajs"])}</span>', apr, "hot-players"))
    lid = karsto_lideri(VERSIJA, logs)
    if lid:
        v_, k_, n_, vert = lid["varti"]
        kk.append(kpi_kartite(T("Visvairāk vārtu · pēdējās 5"), f'<span class="s">{n_}</span><span class="n">{e(v_)}</span>',
                              da.pilns_nosaukums(k_), "xg", likne_svg(vert, "#22d3ee")))
        v_, k_, n_ = lid["serija"]
        kk.append(kpi_kartite(T("Garākā punktu sērija"), f'<span class="s">{e(T("{} sp.", n_))}</span><span class="n">{e(v_)}</span>',
                              da.pilns_nosaukums(k_), "ot-so"))
        v_, k_, n_, vert = lid["metieni"]
        kk.append(kpi_kartite(T("Visvairāk metienu · pēdējās 5"), f'<span class="s">{n_}</span><span class="n">{e(v_)}</span>',
                              da.pilns_nosaukums(k_), "predictions", likne_svg(vert, "#a78bfa")))
    if kk:
        st.markdown(f'<div class="kk-r">{"".join(kk)}</div>', unsafe_allow_html=True)

    # ---- tabulas kartīte ----
    with st.container(key="karte_ks"):
        with st.container(key="kgalva_ks"):
            st.markdown(f'<div class="kg-v">{e(T("Karstākie spēlētāji"))}</div><div class="kg-a">'
                        + e(T("Pēdējās {} spēles · kārtots pēc kopējā karstuma", logs) if not norma else
                            T("Pēdējās {} spēles · kārtots pēc tā, cik spēlētājs pārspēj savu normu", logs)) + "</div>", unsafe_allow_html=True)
            with st.container(key="kfiltri_ks"):
                izvele("", MET, key="ks_m")
                izvele("", POZ, key="ks_poz2")
                with st.container(key="kmin_ks"):
                    st.markdown(f'<span class="kg-l">{e(T("Min. spēles"))}</span>', unsafe_allow_html=True)
                    izvele("", MIN, default=min_noklus, key="ks_min2")
        if res.empty:
            st.info("Nav spēlētāju, kas atbilst nosacījumiem (nepietiek spēļu vai rādītājs bijis tikai vienā spēlē). "
                    "Pamēģini samazināt minimālo spēļu skaitu vai izvēlēties garāku logu.")
        else:
            _karsto_tabula(res, sk, mkods, nos, kol_m, norma, logs)
    with st.expander("Kā tiek noteikts, ka spēlētājs ir karsts?"):
        _karsto_skaidrojums()


def _karsto_tabula(res, sk, mkods, nos, kol_m, norma, logs):
    e = _html.escape
    speles_df = da.speletaju_speles(sk[sk["playerId"].isin(res.index)], RAW, logs)

    def _limenis(r):                                        # 0 parasts · 1 silts · 2 karsts · 3 ļoti karsts
        if norma:
            z_ = r.z if pd.notna(r.z) else 0
            return 3 if z_ >= 3 else (2 if z_ >= 2 else (1 if z_ >= 1 else 0))
        k_ = r.karstums if pd.notna(r.karstums) else 0
        return 3 if k_ >= 70 else (2 if k_ >= 50 else (1 if k_ >= 30 else 0))

    rad_v = {"punkti": "punktu", "vardi": "vārtiem", "piespeles": "piespēli"}[mkods]

    def _liesmas(r):                                        # statuss: liesmas + mājas / izbraukuma sērija
        lv = _limenis(r)
        d_ = []
        if lv >= 2:
            d_.append(f'<span class="kik f{lv}" title="{"ļoti karsts" if lv == 3 else "karsts"}">' + KARST_IK["f"] * (lv - 1) + "</span>")
        if r.ser_majas >= da.VIETAS_SERIJAS_SLIEKSNIS:
            d_.append(f'<span class="kik m" title="{int(r.ser_majas)} mājas spēles pēc kārtas ar {rad_v}">{KARST_IK["m"]}{int(r.ser_majas)}</span>')
        if r.ser_viesos >= da.VIETAS_SERIJAS_SLIEKSNIS:
            d_.append(f'<span class="kik v" title="{int(r.ser_viesos)} izbraukuma spēles pēc kārtas ar {rad_v}">{KARST_IK["v"]}{int(r.ser_viesos)}</span>')
        return "".join(d_)

    def _speletajs(r):
        st_ = _liesmas(r)
        return (f'<span class="fb ksp"><img src="{e(da.logo_url(r.Komanda))}" alt=""><span><b>{e(r.Speletajs)}</b>'
                f'<small><span>{e(r.Komanda)} · <span class="poz-n">{e(T(POZ_NOS.get(r.Poz, r.Poz)))}</span>'
                f'<span class="poz-a">{e(POZ_IS.get(r.Poz, r.Poz))}</span></span>' + (f'<span class="kss">{st_}</span>' if st_ else "") + "</small></span></span>")

    def _karstums(r, r_):                                   # skaitlis + josla; uzvedot peli – "Kāpēc karsts" un sezona īsumā
        if norma:
            v = r.z
            txt, pl = (f"{v:+.1f}" if pd.notna(v) else "–"), (0 if pd.isna(v) else max(0, min(100, v / 4 * 100)))
        else:
            v = r.karstums
            txt, pl = (f"{v:.0f}" if pd.notna(v) else "–"), (0 if pd.isna(v) else max(0, min(100, v)))
        sez = T("{} sp · {}G {}A {}P · {} metieni", int(r.GP), int(r.G_sez), int(r.A_sez), int(r.P_sez), int(r.SOG_sez))
        return (f'<span class="fb kh spw" tabindex="0"><b>{txt}</b><span class="kh-j"><span class="kh-f" style="width:{pl:.0f}%"></span></span>'
                f'<span class="bubble"><span class="bt">{e(T("Kāpēc karsts"))}</span>{e(da.karstuma_teksts(r_, mkods))}'
                f'<span class="bl">{e(T("Sezonā"))}: {e(sez)}</span></span></span>')

    def _forma(pid):                                        # 5 stabiņi (vecākā → jaunākā)
        g = speles_df[speles_df["playerId"] == pid].iloc[::-1]
        st_ = ""
        for x in g.itertuples():
            v = int(getattr(x, kol_m))
            h = 4 + min(v, 4) * 6
            kl = "m" if x.vieta == "Mājās" else "v"
            tip = f"{x.datums:%d.%m} · {'mājās' if kl == 'm' else 'izbr.'} vs {x.pretinieks} · {int(x.goals)}G {int(x.assists)}A"
            st_ += f'<b class="{kl}{" n" if v == 0 else ""}" style="height:{h}px" title="{e(tip)}"></b>'
        return f'<span class="fb kf"><span class="kst">{st_}</span></span>'

    def _serija(n):
        n = int(n)
        if n < 1:
            return '<span class="fb kser">–</span>'
        vien = T("{} sp.", n).replace(str(n), "", 1)          # " GP" / " sp." – telefonā var paslēpt
        return (f'<span class="fb kser{" k" if n >= 5 else ""}">' + (KARST_IK["f"] if n >= 5 else "")
                + f'<span class="ks-n">{n}</span><span class="ks-u">{e(vien)}</span></span>')

    def _detalas(r, r_, pid):                               # detaļu rinda (atveras, pieskaroties rindai): visi rādītāji, kāpēc karsts, spēles
        f2 = lambda v, f_="{:.2f}": "–" if v is None or pd.isna(v) else f_.format(v)      # noqa: E731
        pari = [("G", int(r.G_w)), ("A", int(r.A_w)), ("P", int(r.P_w)), ("Metieni", int(r.SOG_w)), ("Sērija", T("{} sp.", int(r.serija))),
                ("Sezonā", f2(r.vid_sez)), ("Nāk. sp.", f2(r.gaidamie_nakamaja)),
                ("Karstums kopā", f2(r.karstums, "{:.0f}")) if norma else ("Pret normu", f2(r.z, "{:+.1f}σ"))]

        def _uzr(k_):                                       # nosaukums ar paskaidrojumu (pieskaroties / uzvedot) – tie paši, kas tabulas virsrakstos
            h_ = pask.get(k_)
            return (f'<span class="tbh" tabindex="0"><small>{e(T(k_))}</small><span class="bubble">{e(T(h_))}</span></span>' if h_
                    else f'<small>{e(T(k_))}</small>')
        g = speles_df[speles_df["playerId"] == pid]
        spel = "".join(f'<span class="tbd-s"><b>{e(i18n.datums(pd.Timestamp(x.datums), "%d.%m"))}</b> {"vs" if x.vieta == "Mājās" else "@"} '
                       f'{e(str(x.pretinieks))} · {int(x.goals)}G {int(x.assists)}A</span>' for x in g.itertuples())
        sez = T("{} sp · {}G {}A {}P · {} metieni", int(r.GP), int(r.G_sez), int(r.A_sez), int(r.P_sez), int(r.SOG_sez))
        return ('<div class="tbd-g">' + "".join(f'<span class="tbd-p">{_uzr(l_)}<b>{e(str(v_))}</b></span>' for l_, v_ in pari) + "</div>"
                + f'<div class="tbd-t"><small>{e(T("Kāpēc karsts"))}</small>{e(da.karstuma_teksts(r_, mkods))}</div>'
                + f'<div class="tbd-t"><small>{e(T("Sezonā"))}</small>{e(sez)}</div>'
                + (f'<div class="tbd-t"><small>{e(T("Pēdējās spēles"))}</small><span class="tbd-sl">{spel}</span></div>' if spel else "")
                + f'<div class="tbd-t tbd-l">{nav_saite("p", int(pid), "Open player card →", "pf-sai")}</div>')

    vis = pd.DataFrame({
        "#": range(1, len(res) + 1),
        "Spēlētājs": [_speletajs(r) for r in res.itertuples()],
        "Virs normas" if norma else "Karstums": [_karstums(r, r_) for r, (_, r_) in zip(res.itertuples(), res.iterrows())],
        f"Forma · {nos}": [_forma(pid) for pid in res.index],
        "G": res["G_w"].astype(int).values, "A": res["A_w"].astype(int).values, "P": res["P_w"].astype(int).values,
        "Metieni": res["SOG_w"].astype(int).values,
        "Sērija": [_serija(n) for n in res["serija"]],
        "Sezonā": res["vid_sez"].values,
        "Nāk. sp.": res["gaidamie_nakamaja"].values,
        **({"Karstums kopā": res["karstums"].values} if norma else {"Pret normu": res["z"].values}),
    })
    pask = {
        "Spēlētājs": f"Zem vārda: divas sarkanas liesmas – ļoti karsts, oranža liesma – karsts; zila māja / violeta lidmašīna ar skaitli – rādītājs tik mājas / izbraukuma spēlēs pēc kārtas (no {da.VIETAS_SERIJAS_SLIEKSNIS})",
        "Karstums": "Kopējais karstums 0–100 (forma pret līgu 40 %, virs savas normas 30 %, sērija 20 %, metieni 10 %): 30+ silts, 50+ karsts, 70+ ļoti karsts. "
                    "Uzvedot peli (telefonā – pieskaroties): kāpēc spēlētājs ir karsts un sezona īsumā",
        "Virs normas": "Indekss virs savas normas (z): 1+ silts, 2+ karsts, 3+ ļoti karsts. Uzvedot peli (telefonā – pieskaroties): kāpēc spēlētājs ir karsts un sezona īsumā",
        f"Forma · {nos}": f"Stabiņi – {nos} katrā loga spēlē (vecākā → jaunākā; ciāns = mājās, violets = izbraukumā; uzvedot peli – spēle)",
        "G": f"Vārti pēdējās {logs} spēlēs", "A": f"Piespēles pēdējās {logs} spēlēs", "P": f"Punkti pēdējās {logs} spēlēs",
        "Metieni": f"Metieni pēdējās {logs} spēlēs",
        "Sērija": f"Spēles pēc kārtas ar {'punktu' if mkods == 'punkti' else ('vārtiem' if mkods == 'vardi' else 'piespēli')}",
        "Sezonā": f"Vidēji {nos} spēlē visā sezonā",
        "Nāk. sp.": f"Gaidāmie {nos} nākamajā spēlē: 75% sezonas vidējais + 25% pēdējo spēļu vidējais (abi pievilkti pie līgas vidējā)",
        "Pret normu": "Indekss z: cik spēlētājs logā pārspēj savu līdzšinējo līmeni (0 = parasts līmenis, 2+ karsts)",
        "Karstums kopā": "Kopējais karstums 0–100 (forma pret līgu 40 %, virs savas normas 30 %, sērija 20 %, metieni 10 %): 30+ silts, 50+ karsts, 70+ ļoti karsts",
    }
    vis["_kar"] = (res["z"] if norma else res["karstums"]).values           # paslēptas kolonnas – tikai kārtošanai
    vis["_ser"] = res["serija"].values
    df_html(vis, config={"_kar": None, "_ser": None},
            formati={"Sezonā": "{:.2f}", "Nāk. sp.": "{:.2f}", "Pret normu": "{:+.1f}σ", "Karstums kopā": "{:.0f}"}, paskaidr=pask,
            kart_papildus={"_kar": "Virs normas (z)" if norma else "Karstums", "_ser": "Sērija"},
            kart_bez=("#",), pielip_kol=2,
            rindu_detalas=[_detalas(r, r_, pid) for r, (pid, r_) in zip(res.itertuples(), res.iterrows())])
    st.caption(("Kārtots pēc kopējā karstuma (forma, sērija, virs savas normas, metieni). " if not norma else
                "Kārtots pēc tā, cik spēlētājs pārspēj savu līdzšinējo līmeni. ")
               + f"Logs: pēdējās 5 (ja spēlētājs nospēlējis mazāk, tiek ņemtas visas viņa spēles). "
               "Sezonas sākumā izlase ir maza, tāpēc rangs var strauji mainīties. Tā ir statistikas indikācija, nevis garantija.")


def _karsto_skaidrojums():
    st.markdown(
        "**Logs.** Vienmēr tiek skatītas spēlētāja pēdējās 5 spēles (ja nospēlēts mazāk – visas). Rādītājs – punkti, vārti vai piespēles "
        "(punkti = vārti + piespēles). Pozīcijas filtrs atdala uzbrucējus un aizsargus, jo aizsargiem līgas vidējais ir daudz zemāks.\n\n"
        "**Kārtot: Karstākie kopā** (noklusējums) – kopējais **karstums 0–100** no četrām daļām:\n"
        "1. **Forma pret līgu – 40 %.** Cik logā iegūts vairāk par līgas vidējo savā pozīcijā (ņemot vērā spēļu skaitu). "
        "Šī daļa atbild uz jautājumu “vai viņš tagad spēlē augstā līmenī”, tāpēc augšā ir arī zvaigznes (piem., McDavid), kas spēlē labi visu laiku.\n"
        "2. **Virs savas normas – 30 %.** Indekss z (sk. zemāk): cik spēlētājs pārspēj pats sevi. Ja viņš spēlē zem savas normas, šī daļa nedaudz atņem.\n"
        "3. **Sērija – 20 %.** Spēles pēc kārtas ar rādītāju; pilnu svaru dod ~10 spēļu sērija (līdz 15 – vēl nedaudz vairāk).\n"
        "4. **Pamatotība – 10 %.** Vai metienu skaits logā audzis pret sezonas vidējo (līdz ±50 %). Vairāk metienu nozīmē, ka forma nav tikai veiksme. "
        "Piespēlēm metieni neko nepasaka, tāpēc tur šī daļa visiem ir vienāda.\n\n"
        f"Līmeņi: **70+** ļoti karsts {_ik_html('f', 'f3')}, **50–69** karsts {_ik_html('f', 'f2')}, **30–49** silts, zem 30 – parasti.\n\n"
        "**Kārtot: Virs savas normas** – tikai indekss **z** = (faktiskais − gaidāmais) / √gaidāmais. Gaidāmais = spēlētāja iepriekšējo spēļu vidējais "
        "(pirms loga), pievilkts pie līgas vidējā ar 10 spēlēm, lai jaunam vai maz spēlējušam spēlētājam tas būtu tuvu līgas vidējam; reizināts ar spēlēm logā. "
        f"0 = parasts līmenis, **1+** silts, **2+** karsts {_ik_html('f', 'f2')}, **3+** ļoti karsts {_ik_html('f', 'f3')}. Šajā režīmā augšā ir tie, kas pēkšņi spēlē daudz labāk nekā parasti "
        "(arī vidējie spēlētāji), bet zvaigzne, kas spēlē savā ierastajā augstajā līmenī, ir zemāk.\n\n"
        "**Kas tiek sarakstā.** Vismaz izvēlētais spēļu skaits logā (izvēle “Min. spēles”) un rādītājs vismaz **2 dažādās** spēlēs – viena “uzspridzināta” spēle nepadara karstu. "
        f"Papildus tiek iekļauti spēlētāji ar rādītāju **{da.VIETAS_SERIJAS_SLIEKSNIS}+ mājas** {_ik_html('m', 'm')} vai **izbraukuma** {_ik_html('v', 'v')} spēlēs pēc kārtas "
        "(skaitot tikai attiecīgās vietas spēles), pat ja kopējā forma nav izcila. Rāda līdz 50 spēlētājiem.\n\n"
        "**Simboli un kolonnas**\n"
        f"- Zem vārda: komanda un pozīcija; {_ik_html('f', 'f3')} ļoti karsts, {_ik_html('f', 'f2')} karsts; {_ik_html('m', 'm', '4')} / {_ik_html('v', 'v', '5')} – "
        "rādītājs tik mājas / izbraukuma spēlēs pēc kārtas (krāsas kā formas stabiņiem). Uzvedot peli uz ikonas – paskaidrojums.\n"
        "- **Karstums:** skaitlis 0–100 un josla (režīmā “Virs savas normas” – indekss z). Uzvedot peli (telefonā – pieskaroties) – **“Kāpēc karsts”**: "
        "cik iegūts logā, sērijas, vai auguši metieni (pamatots) vai ļoti augsts šaušanas % (var būt veiksme), vai audzis laiks laukumā (+1 min un vairāk), "
        "un sezona īsumā.\n"
        "- **Forma:** 5 stabiņi – katra loga spēle no vecākās (pa kreisi) uz jaunāko; augstums = rādītājs spēlē, ciāns – mājās, violets – izbraukumā, "
        "zems pelēks – 0. Uzvedot peli uz stabiņa – datums, pretinieks, G un A.\n"
        "- **G, A, P, Metieni:** vārti, piespēles, punkti un metieni logā.\n"
        "- **Sērija:** spēles pēc kārtas ar rādītāju (no jaunākās); ar liesmu – 5 un vairāk. **Sezonā:** vidēji spēlē visā sezonā.\n"
        "- **Nāk. sp.:** gaidāmais nākamajā spēlē = 75 % sezonas vidējais + 25 % loga vidējais (abi pievilkti pie līgas vidējā). "
        "Hokejā forma saglabājas tikai nedaudz – liela daļa uzliesmojumu ir veiksme, tāpēc prognoze ir piesardzīga.\n"
        "- **Pret normu:** indekss z – cik spēlētājs logā pārspēj savu līdzšinējo līmeni.\n"
        "- **Augšā kartītes:** karstākais spēlētājs tabulā un līgas līderi (visi spēlētāji, kas spēlēja savas komandas pēdējā spēlē): visvairāk vārtu "
        "un metienu pēdējās 5 spēlēs (līkne – pa spēlēm) un garākā pašreizējā punktu sērija.\n\n"
        "**Ņem vērā.** Sezonas sākumā izlase ir maza, tāpēc vietas var strauji mainīties. Pretinieku stiprums netiek ņemts vērā. "
        "Tā ir statistikas indikācija, nevis garantija.", unsafe_allow_html=True)


# ============================================================================
# JAUNAIS DIZAINS, 3. SOLIS (kopš v1.1.59): lapu galvas visām lapām, tabulas kartītēs, Streamlit logrīki jaunajā stilā
# ============================================================================
LAPU_GALVAS = {        # url → (uzraksts virs, virsraksts, apraksts); None – no navigācijas (grupas nosaukums / NAV_APRAKSTI)
    "standings": (None, "Līgas tabula", "Pamatlaika statistika · W ietver OT un SO uzvaras · klikšķini uz komandas, lai atvērtu tās lapu"),
    "compare": (None, "Salīdzināt komandas", None),
    "team": (None, "Komandas statistika", None),
    "periods": (None, "Periodi", None),
    "form": (None, "Forma un vārti", None),
    "xg": (None, "xG – paredzamie vārti", None),
    "over-under": (None, "Vairāk / Mazāk", None),
    "powerplay": (None, "Vairākums", None),
    "penalty-kill": (None, "Mazākums", None),
    "ot-so": (None, "OT / SO", None),
    "penalties": (None, "Noraidījumi", None),
    "back-to-back": (None, "Back to Back", None),
    "players": (None, "Spēlētāji", None),
    "referees": (None, "Tiesneši", None),
    "schedule": ("Spēles", "Spēļu kalendārs", "Nākamās spēles Rīgas laikā, tiesneši un ātrā salīdzināšana"),
    "results": ("Spēles", "Spēļu rezultāti", "Rezultāti pa dienām ar periodiem un spēles statistiku"),
    "facts": ("NHL", "Fakti", "Comebacks, pirmie vārti, trešā perioda karaļi un citi fakti"),
}


def lapas_virsraksts(url):
    """Lapas galva pēc LAPU_GALVAS: uzraksts virs = navigācijas grupa (Komandas / Statistika / Spēlētāji un tiesneši), apraksts = NAV_APRAKSTI."""
    uzr, virs, apr = LAPU_GALVAS.get(url, (None, LAPU_LV.get(url, ""), None))
    if uzr is None:
        uzr = next((n for t, n, s in STRUKTURA if t == "grupa" and any(rec[2] == url for rec, _p in s)), "NHL")
    if apr is None:
        apr = NAV_APRAKSTI.get(url, "")
    st.markdown(lapas_galva(uzr, virs, apr), unsafe_allow_html=True)


DIZAINS3_CSS = """<style>
/* ===== 3. solis (v1.1.59): tabulas kartītēs (necaurspīdīgas – pielīpošās kolonnas un virsraksts sakrīt ar fonu) ===== */
:root { --d-galva-h: #0c1366; } html.gaiss { --d-galva-h: #edf3fa; }
.tb-wrap { background: var(--d-galva); border: 1px solid var(--d-b); border-radius: 18px; padding: 2px 14px 4px; box-shadow: var(--d-kart-ena);
  box-sizing: border-box; overflow-x: auto; margin: 0 0 .5rem; }
.tb-wrap.garsa { max-height: 78vh; overflow: auto; }
[class*="st-key-karte_"] .tb-wrap, [class*="st-key-rmb_"] .tb-wrap, .st-key-rez_fokuss_kartite .tb-wrap, [data-testid="stExpander"] .tb-wrap {
  background: none; border: 0; padding: 0; box-shadow: none; border-radius: 0; }
[class*="st-key-karte_"], [class*="st-key-rmb_"], .st-key-rez_fokuss_kartite { background: var(--d-galva) !important; }
.tb { font-size: 13.5px; border: 0 !important; }
.tb th, .tb td { padding-left: .55rem; padding-right: .55rem; }
.tb :is(th, td) { border-left: 0 !important; border-right: 0 !important; border-top: 0 !important; }
.tb th { background: var(--d-galva) !important; font-size: 10.5px; font-weight: 700; letter-spacing: .1em; text-transform: uppercase;
  color: var(--d-d) !important; border-bottom: 1px solid var(--d-b) !important; padding-top: .6rem; padding-bottom: .6rem; }
.tb td { border-bottom: 1px solid var(--d-b2) !important; color: var(--d-t); }
.tb tbody tr:last-child td { border-bottom: 0 !important; }
.tb thead th { top: 0 !important; }
.tb td.c0, .tb td.c1, .tb th.c0, .tb th.c1 { background: var(--d-galva) !important; }
.tb tbody tr:hover td, .tb tbody tr:hover td.c0, .tb tbody tr:hover td.c1 { background: var(--d-galva-h) !important; }
.tb td.c1, .tb th.c1, .tb td.c0:not(:has(+ td.c1)), .tb th.c0:not(:has(+ th.c1)) { box-shadow: 1px 0 0 var(--d-b); }
.tb .bubble { background: var(--d-galva) !important; color: var(--d-t) !important; border: 1px solid var(--d-b) !important; border-radius: 12px !important;
  box-shadow: 0 12px 30px rgba(0,0,20,.35) !important; }
html.gaiss .tb .bubble { box-shadow: 0 12px 30px rgba(11,31,74,.16) !important; }
.tb .bubble a { color: var(--d-c2) !important; }
[class*="st-key-tbc_"] { margin-bottom: .2rem; }
@media (max-width: 900px), (hover: none) { .tb-wrap.garsa { max-height: 72vh; overscroll-behavior: contain; } }

/* ----- pogu grupas ārpus izvele(): salīdzināšana (periods, mājās / viesos) ----- */
.st-key-sl_per, .st-key-cmp_vh, .st-key-cmp_va { display: inline-flex !important; flex-direction: row !important; flex-wrap: wrap; gap: 2px !important;
  width: auto !important; max-width: 100%; padding: 3px !important; border-radius: 12px; background: var(--d-seg); border: 1px solid var(--d-b); margin-left: auto; margin-right: auto; }
:is(.st-key-sl_per, .st-key-cmp_vh, .st-key-cmp_va) button { background: transparent !important; border: 0 !important; box-shadow: none !important;
  border-radius: 9px !important; min-height: 30px !important; padding: 3px 12px !important; transform: none !important; }
:is(.st-key-sl_per, .st-key-cmp_vh, .st-key-cmp_va) button p { color: var(--d-m) !important; font-weight: 600 !important; }
:is(.st-key-sl_per, .st-key-cmp_vh, .st-key-cmp_va) button:hover { background: var(--d-seg-h) !important; }
:is(.st-key-sl_per, .st-key-cmp_vh, .st-key-cmp_va) button:is([data-testid="stBaseButton-primary"], [kind="primary"]) {
  background: var(--d-seg-akt) !important; box-shadow: inset 0 0 0 1px var(--d-seg-loks) !important; }
:is(.st-key-sl_per, .st-key-cmp_vh, .st-key-cmp_va) button:is([data-testid="stBaseButton-primary"], [kind="primary"]) p { color: var(--d-t) !important; }
/* Rezultāti: iepriekšējā / nākamā diena un datums */
.st-key-datums_josla button { background: var(--d-seg) !important; border: 1px solid var(--d-b) !important; box-shadow: none !important; transform: none !important; }
.st-key-datums_josla button p { color: var(--d-t) !important; }
.st-key-datums_josla button:hover { background: var(--d-seg-h) !important; }
.st-key-datums_lauks { background: var(--d-seg-akt) !important; border: 1px solid var(--d-seg-loks) !important; box-shadow: none !important; color: var(--d-t) !important; }
/* galvenā poga (Salīdzināt) – ciāna */
.st-key-sl_poga_josla button { background: linear-gradient(135deg, #0891b2 0%, #0e7490 100%) !important; border: 0 !important;
  box-shadow: 0 10px 26px rgba(8,145,178,.35) !important; }
.st-key-sl_poga_josla button:hover:not(:disabled) { background: linear-gradient(135deg, #06b6d4 0%, #0891b2 100%) !important; }
.st-key-sl_poga_josla button p { color: #ffffff !important; }
/* parastās pogas */
.stApp .stButton button[kind="secondary"], .stApp .stDownloadButton button { border-radius: 10px; }
html:not(.gaiss) .stApp :is(.stDownloadButton, .stButton) button:not([kind="primary"]) { background: var(--d-seg); border-color: var(--d-b); }

/* ----- cilnes (Streamlit jaunākās versijas: role=tab / stTab; vecākās: data-baseweb=tab) ----- */
.stTabs :is([data-baseweb="tab-list"], [role="tablist"]) { gap: 6px; }
.stTabs :is([data-baseweb="tab"], [data-testid="stTab"]) p { color: var(--d-m) !important; font-weight: 600 !important; }
.stTabs :is([data-baseweb="tab"], [data-testid="stTab"]):hover p { color: var(--d-t) !important; }
.stTabs :is([data-baseweb="tab"], [data-testid="stTab"])[aria-selected="true"] p { color: var(--d-t) !important; }
.stTabs [data-baseweb="tab-highlight"] { background-color: var(--d-c) !important; }
.stTabs [data-baseweb="tab-border"] { background-color: var(--d-b) !important; }

/* ----- izvēršamie bloki ----- */
.stApp [data-testid="stExpander"] details { background: var(--d-kart) !important; border: 1px solid var(--d-b) !important; border-radius: 16px !important;
  box-shadow: var(--d-kart-ena); }
.stApp [data-testid="stExpander"] details > summary { background: transparent !important; border-radius: 16px; }
.stApp [data-testid="stExpander"] details > summary:hover { background: var(--d-seg-h) !important; }
.stApp [data-testid="stExpander"] summary :is(p, span, div) { color: var(--d-t) !important; -webkit-text-fill-color: var(--d-t) !important; font-weight: 600; }
.stApp [data-testid="stExpander"] summary svg { color: var(--d-c) !important; }

/* ----- metrikas (st.metric ar rāmi) un rāmji (st.container(border=True)) ----- */
.stApp [data-testid="stMetric"] { background: var(--d-kart) !important; border: 1px solid var(--d-b) !important; border-radius: 18px !important;
  padding: 14px 18px !important; box-shadow: var(--d-kart-ena); }
.stApp [data-testid="stMetricLabel"] p { font-size: 10.5px !important; font-weight: 800 !important; letter-spacing: .14em; text-transform: uppercase;
  color: var(--d-d) !important; opacity: 1 !important; }
.stApp [data-testid="stMetricValue"], .stApp [data-testid="stMetricValue"] * { font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif !important;
  font-weight: 800 !important; color: var(--d-t) !important; letter-spacing: -.02em; }
[class*="st-key-rmb_"], .st-key-rez_fokuss_kartite { border-radius: 20px !important; border: 1px solid var(--d-b) !important; box-shadow: var(--d-kart-ena); }
.st-key-rez_fokuss_kartite { border: 1px solid var(--d-seg-loks) !important; box-shadow: 0 0 0 3px rgba(34,211,238,.14), var(--d-kart-ena) !important; }

/* ----- brīdinājumi, paraksti, ievades lauki ----- */
.stApp [data-testid="stAlertContainer"] { border-radius: 14px !important; }
html:not(.gaiss) .stApp [data-testid="stAlertContainer"] { background-color: rgba(34,211,238,.08) !important; border: 1px solid rgba(34,211,238,.22); }
.stApp [data-testid="stCaptionContainer"], .stApp [data-testid="stCaptionContainer"] p { color: var(--d-d) !important; }
.stApp [data-baseweb="select"] > div, .stApp [data-baseweb="input"], .stApp [data-baseweb="base-input"] { border-radius: 10px !important; }
.stApp .stMultiSelect [data-baseweb="tag"] { background-color: var(--d-seg-akt) !important; color: var(--d-t) !important; }
.stApp .stMultiSelect [data-baseweb="tag"] span { color: var(--d-t) !important; }
.pg-lab, .stApp [data-testid="stWidgetLabel"] p { color: var(--d-d) !important; }

/* ----- lapas galva ārpus galva_ konteinera: atstarpe līdz saturam ----- */
.lg { margin-bottom: 1.3rem; } [class*="st-key-galva_"] .lg { margin-bottom: 0; }

/* ----- virsraksti lapās (h3, h5) ----- */
.stApp h2, .stApp h3, .stApp h4, .stApp h5 { color: var(--d-t); }
</style>"""


# ============================================================================
# JAUNAIS DIZAINS, 4. SOLIS (kopš v1.1.60): tabulas kā maketā (komandas šūna, rindas, līgas tabula), rezultātu kartītes (B variants)
# ============================================================================
def komandas_suna(kods, saite=True):
    """Komandas šūna tabulās: logo + nosaukums (telefonā – saīsinājums); klikšķis atver komandas statistiku jaunā cilnē."""
    e = _html.escape
    sat = (f'<img class="tb-logo" width="32" height="32" src="{e(da.logo_url(kods))}" alt="">'
           f'<span class="tkm-n">{e(da.pilns_nosaukums(kods))}</span><span class="tkm-a">{e(str(kods))}</span>')
    if saite:
        sat = (f'<a class="tkm-l" href="{e(iekseja_saite("team", team=kods))}" target="_blank" rel="noopener" '
               f'title="Atvērt komandas statistiku">{sat}</a>')
    return HtmlSuna(f'<span class="fb tkm">{sat}</span>')


DIZAINS4_CSS = """<style>
/* ===== 4. solis (v1.1.60): visas tabulas kā maketā ===== */
.tb { font-size: 14px; font-variant-numeric: tabular-nums; }
.tb th, .tb td { padding-left: .72rem; padding-right: .72rem; }
.tb td { padding-top: .66rem; padding-bottom: .66rem; }
.tb th { font-size: 10.5px; letter-spacing: .14em; padding-top: .72rem; padding-bottom: .72rem; }
.tb td.rk { color: var(--d-d) !important; font-weight: 700; }
.tb td.c0:has(+ td.c1), .tb th.c0:has(+ th.c1) { width: 2.6rem; min-width: 2.6rem; max-width: 2.6rem; }
.tb td.c1, .tb th.c1 { left: 2.6rem; }
/* komandas šūna: logo + nosaukums (saite uz komandas lapu) */
.fb.tkm { display: inline-flex; }
.tkm a.tkm-l { display: inline-flex; align-items: center; gap: 12px; color: var(--d-t) !important; text-decoration: none !important; }
.tb .tkm img.tb-logo { display: block; width: 38px !important; height: 30px !important; margin: 0 !important; flex: none; transition: transform .15s ease; }
.tb td .fb { vertical-align: middle; }
.tkm a.tkm-l:hover img.tb-logo { transform: scale(1.1); }
.tkm-n { font-weight: 600; font-size: 14.5px; letter-spacing: -.005em; }
.tkm a.tkm-l:hover .tkm-n { color: var(--d-c2); }
.tkm-a { display: none; font-weight: 700; font-size: 13px; letter-spacing: .02em; }
@media (max-width: 640px) {
  .tkm-n { display: none; } .tkm-a { display: inline; } .tkm a.tkm-l { gap: 8px; }
  .tb .tkm img.tb-logo { width: 32px !important; height: 26px !important; }
}
/* skaitlis + josla: skaitlis nekad nesaraujas un neuzkāpj uz joslas */
.tb .pb2 { white-space: nowrap; } .tb .pb2 b { flex: none; } .tb .pb2 .tr { flex: none; }
.tb .fb.kh { display: inline-flex; align-items: center; gap: 10px; white-space: nowrap; }
.tb .fb.kh b { flex: none; min-width: 2.4rem; text-align: left; } .kh-j { flex: none; }
/* pēdējās 5 spēles: burti W / L / O (kā maketā) */
.fb.f5r { gap: 5px; }
.f5 { position: relative; display: inline-grid; place-items: center; width: 22px; height: 22px; border-radius: 6px; font-size: 11px; font-weight: 800;
  font-style: normal; cursor: help; outline: none; line-height: 1; }
.f5.w { color: #6ee7b7; background: rgba(52,211,153,.14); box-shadow: inset 0 0 0 1px rgba(52,211,153,.24); }
.f5.l { color: #fca5a5; background: rgba(248,113,113,.14); box-shadow: inset 0 0 0 1px rgba(248,113,113,.24); }
.f5.o { color: #fcd34d; background: rgba(251,191,36,.14); box-shadow: inset 0 0 0 1px rgba(251,191,36,.28); }
html.gaiss .f5.w { color: #047857; background: #d1fae5; box-shadow: none; } html.gaiss .f5.l { color: #b91c1c; background: #fee2e2; box-shadow: none; }
html.gaiss .f5.o { color: #b45309; background: #fef3c7; box-shadow: none; }
.f5:hover::after, .f5:focus::after { content: attr(data-tip); position: absolute; right: 50%; bottom: calc(100% + 7px); transform: translateX(50%);
  padding: .3rem .6rem; border-radius: .5rem; background: var(--d-galva); color: var(--d-t); border: 1px solid var(--d-b); font-size: .75rem; font-weight: 600;
  white-space: nowrap; z-index: 40; box-shadow: 0 8px 22px rgba(0,0,20,.3); pointer-events: none; }
.f5:last-child:hover::after, .f5:last-child:focus::after { right: 0; transform: none; }
/* tabula, kas ietilpst platumā (skripts pievieno klasi "der"): bez iekšējā lodziņa, virsraksta rinda pielīp lapas augšā zem joslas */
.tb-wrap.der, [class*="st-key-karte_"] .tb-wrap.der { overflow: visible !important; max-height: none !important; }
.tb-wrap.der .tb thead th { top: var(--tb-top, 0px) !important; }
.tb-wrap.der .tb td:is(.c0, .c1) { position: static; }
.tb-wrap.der .tb :is(td, th):is(.c0, .c1) { box-shadow: none !important; }
/* navigācija: visas neaktīvās saites vienā krāsā (kā maketā) */
html .stApp .st-key-navlinks [class*="st-key-navs-"] a[data-testid="stPageLink-NavLink"] :is(div, span, p) { color: inherit !important; -webkit-text-fill-color: currentColor !important; }
/* tabulu virsraksta rinda un pielīpošās kolonnas – tieši kartītes krāsā (bez atšķirīgas joslas) */
html .stApp .tb thead th, html .stApp .tb :is(td, th):is(.c0, .c1) { background: var(--d-galva) !important; }
html .stApp .tb tbody tr:hover > td { background: var(--d-galva-h) !important; }
/* poga "Kārtot" datorā – filtru rindas labajā malā (nevis atsevišķā rindā virs tabulas) */
@media (min-width: 1000px) {
  [data-testid="stLayoutWrapper"]:has(> [class*="st-key-frinda_"]) + [data-testid="stLayoutWrapper"]:has(> [class*="st-key-tbs_"]) {
    align-self: flex-end; width: auto !important; margin-top: calc(-1rem - 34px); position: relative; z-index: 3; }
}
/* 6 topu kartītes – 3 + 3 (nevis 4 + 2); cilnes ar lielāku atstarpi */
@media (min-width: 1000px) { .kpi-grid:has(> .kpi:nth-child(6):last-child) { grid-template-columns: repeat(3, minmax(0, 1fr)); } }
.stTabs :is([data-baseweb="tab-list"], [role="tablist"]) { gap: 1.2rem !important; }
/* 5 topu kartītes vienā rindā (platā ekrānā), nevis 4 + 1 */
@media (min-width: 1380px) {
  .kpi-grid:has(> .kpi:nth-child(5):last-child) { grid-template-columns: repeat(5, minmax(0, 1fr)); }
  .kpi-grid:has(> .kpi:nth-child(5):last-child) .ld-top { padding-right: 4.9rem; }
  .kpi-grid:has(> .kpi:nth-child(5):last-child) .ld-foto { width: 4.5rem; height: 4.5rem; }
}

/* ----- līgas tabula ----- */
.st-key-karte_liga .tb td:nth-child(7) { font-weight: 800; font-size: 15px; color: var(--d-t); }
.st-key-karte_liga .tb :is(th, td):nth-child(11) { text-align: right; }
.lpb { display: inline-flex; align-items: center; gap: 10px; white-space: nowrap; }
.lpb-t { display: block; flex: none; width: 92px; height: 7px; border-radius: 99px; background: var(--d-sliede); overflow: hidden; }
.lpb-t i { display: block; height: 100%; border-radius: 99px; background: linear-gradient(90deg, #0891b2, #22d3ee); }
.lpb b { flex: none; font-weight: 500; color: var(--d-m); min-width: 1.4rem; text-align: right; }
.fb.dif { font-weight: 600; } .fb.dif.p { color: var(--d-zals); } .fb.dif.m { color: var(--d-sark); } .fb.dif.z { color: var(--d-m); }
@media (max-width: 640px) { .lpb-t { width: 56px; } }

/* ----- Rezultāti: galva ar dienu joslu, dienas virsraksts, spēļu kartītes (B variants) ----- */
.st-key-gdala_rez .st-key-datums_josla { margin: 0 !important; }
.rz-dj { display: flex; align-items: baseline; justify-content: space-between; flex-wrap: wrap; gap: 4px 18px; margin: .1rem 0 .9rem; }
.rz-dv { font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif; font-size: 20px; font-weight: 750; letter-spacing: -.01em; color: var(--d-t); }
.rz-dv small { font-size: 13px; font-weight: 500; color: var(--d-d); margin-left: 10px; letter-spacing: 0; }
.rz-ds { font-size: 12.5px; color: var(--d-d); }
.rz-r { display: flex; flex-direction: column; gap: 14px; }
.rzb { position: relative; background: var(--d-kart); border: 1px solid var(--d-b); border-radius: 20px; box-shadow: var(--d-kart-ena); }
.rzb.fok { border-color: var(--d-seg-loks); box-shadow: 0 0 0 3px rgba(34,211,238,.14), var(--d-kart-ena); }
.rzb-tg { position: absolute; opacity: 0; width: 0; height: 0; pointer-events: none; }
.rzb-g { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.05fr); }
.rzb-k { padding: 16px 22px; border-right: 1px solid var(--d-b2); min-width: 0; display: flex; flex-direction: column; }
.rzb-c { flex: 1; display: flex; flex-direction: column; justify-content: center; }
.rzb-aug { display: flex; align-items: center; justify-content: space-between; gap: 12px; }
.rzb-st { flex: none; font-size: 10.5px; font-weight: 800; letter-spacing: .14em; text-transform: uppercase; color: var(--d-c2); padding: 4px 9px; border-radius: 8px;
  background: rgba(34,211,238,.10); border: 1px solid rgba(34,211,238,.24); white-space: nowrap; }
.rzb-st.ot { color: var(--d-dzelt-t); background: rgba(251,191,36,.10); border-color: rgba(251,191,36,.30); }
.rzb-info { font-size: 12px; color: var(--d-d); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; min-width: 0; }
.rzb-mt { display: grid; grid-template-columns: minmax(0, 1fr) auto minmax(0, 1fr); align-items: center; gap: 10px; margin: 12px 0 10px; }
a.rzb-tm { display: flex; flex-direction: column; align-items: center; text-align: center; gap: 6px; min-width: 0; text-decoration: none !important; color: var(--d-t) !important; }
.rzb-logo { width: 66px; height: 46px; object-fit: contain; transition: transform .15s ease; }
a.rzb-tm:hover .rzb-logo { transform: scale(1.08); }
a.rzb-tm b { font-size: 15px; font-weight: 700; line-height: 1.2; } a.rzb-tm.l b { font-weight: 500; color: var(--d-m); }
a.rzb-tm small { font-size: 10px; font-weight: 700; letter-spacing: .16em; text-transform: uppercase; color: var(--d-d); margin-top: -3px; }
.rzb-sc { display: flex; align-items: center; gap: 10px; font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif; font-size: 46px; font-weight: 800;
  letter-spacing: -.03em; line-height: 1; font-variant-numeric: tabular-nums; }
.rzb-sc em { font-style: normal; color: var(--d-d); font-weight: 300; font-size: 36px; margin-top: -4px; }
.rzb-sc .w { color: var(--d-t); } .rzb-sc .l { color: var(--d-d); }
.rzb-p { display: flex; justify-content: center; gap: 6px; flex-wrap: wrap; }
.rzb-pc { display: inline-flex; align-items: baseline; gap: 6px; padding: 4px 10px; border-radius: 999px; font-size: 13px; font-weight: 700; color: var(--d-t);
  background: var(--d-seg); border: 1px solid var(--d-b); font-variant-numeric: tabular-nums; }
.rzb-pc small { font-size: 10px; font-weight: 800; letter-spacing: .1em; color: var(--d-d); }
.rzb-pc.o { color: var(--d-dzelt-t); border-color: rgba(251,191,36,.34); background: rgba(251,191,36,.08); }
.rzb-ot { text-align: center; font-size: 11.5px; color: var(--d-d); margin-top: 8px; }
.rzb-s { padding: 14px 22px 12px; display: flex; flex-direction: column; justify-content: center; gap: 8px; min-width: 0; }
.rzb-j { display: grid; grid-template-columns: 46px minmax(0, 1fr) 46px; align-items: end; gap: 12px; }
.rzb-j .v { font-size: 14px; font-weight: 600; color: var(--d-m); font-variant-numeric: tabular-nums; line-height: 1; }
.rzb-j .v.r { text-align: right; } .rzb-j .v.w { color: var(--d-t); font-weight: 800; }
.rzb-l { text-align: center; font-size: 10px; font-weight: 800; letter-spacing: .14em; text-transform: uppercase; color: var(--d-d); margin-bottom: 4px; }
.rzb-b { display: flex; gap: 3px; height: 6px; } .rzb-b i { display: block; height: 100%; border-radius: 99px; }
.rzb-b .a { background: #22d3ee; } .rzb-b .h { background: #a78bfa; }
html.gaiss .rzb-b .a { background: #06b6d4; } html.gaiss .rzb-b .h { background: #8b5cf6; }
.rzb-ap { display: flex; align-items: center; justify-content: space-between; gap: 12px; margin-top: 4px; padding-top: 10px; border-top: 1px solid var(--d-b2);
  font-size: 12px; color: var(--d-d); }
.rzb-zv { display: inline-flex; align-items: center; gap: 6px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; min-width: 0; }
.rzb-zv svg { flex: none; width: 13px; height: 13px; color: var(--d-dzelt); }
label.rzb-dp { flex: none; display: inline-flex; align-items: center; gap: 4px; color: var(--d-c2); font-weight: 700; cursor: pointer; user-select: none;
  padding: 4px 8px; margin: -4px -8px; border-radius: 8px; }
label.rzb-dp:hover { background: var(--d-seg-h); }
label.rzb-dp svg { width: 14px; height: 14px; transition: transform .2s ease; }
.rzb-tg:checked ~ .rzb-g label.rzb-dp svg { transform: rotate(180deg); }
.rzb-det { display: none; padding: 4px 22px 16px; border-top: 1px solid var(--d-b2); }
.rzb-tg:checked ~ .rzb-det { display: block; }
.rzb-det p { color: var(--d-m); margin: .7rem 0 .35rem; } .rzb-det p b { color: var(--d-t); }
.rzb-det p.mc-dh { font-size: 10.5px; font-weight: 800; letter-spacing: .16em; text-transform: uppercase; color: var(--d-c2); margin-top: 1rem; }
.rzb-det .tb-wrap { background: transparent !important; border: 0 !important; box-shadow: none !important; padding: 0 !important; border-radius: 0 !important; }
.rzb-det .tb :is(th, td) { position: static !important; box-shadow: none !important; }
html .stApp .rzb-det .tb thead th, html .stApp .rzb-det .tb :is(td, th):is(.c0, .c1) { background: transparent !important; }
html:not(.gaiss) .rzb-logo { filter: drop-shadow(0 0 1px rgba(255,255,255,.55)) drop-shadow(0 0 3px rgba(255,255,255,.18)); }
@media (max-width: 760px) {
  .rzb-g { grid-template-columns: minmax(0, 1fr); }
  .rzb-k { border-right: 0; border-bottom: 1px solid var(--d-b2); padding: 14px 14px; }
  .rzb-aug { flex-direction: column; gap: 6px; } .rzb-info { white-space: normal; text-align: center; }
  .rzb-s { padding: 12px 14px 10px; } .rzb-sc { font-size: 38px; } .rzb-sc em { font-size: 30px; } a.rzb-tm b { font-size: 13px; }
  .rzb-logo { width: 56px; height: 40px; } .rzb-det { padding: 2px 12px 12px; }
  .rz-dv { font-size: 17px; }
}
@media (max-width: 640px) {
  .st-key-datums_josla { flex-wrap: nowrap !important; gap: 6px !important; justify-content: flex-start !important; }
  .st-key-datums_josla button { padding-left: .65rem !important; padding-right: .65rem !important; }
  .st-key-datums_josla button p { font-size: 13px !important; white-space: nowrap; }
  .st-key-datums_lauks { width: 7.4rem !important; }
  .st-key-datums_lauks::after { font-size: 13.5px; }
}

/* ----- kājene (kopš v1.1.61, B variants – centrēta): ripa ar nosaukumu, datu avoti, atruna, YouTube kanāls, versija ----- */
.kj { max-width: 760px; margin: 3.5rem auto 0; padding-top: 22px; border-top: 1px solid var(--d-b); text-align: center;
  color: var(--d-m); font-size: 12.5px; line-height: 1.5; }
.kj-zim { display: flex; align-items: center; justify-content: center; gap: 9px; white-space: nowrap; margin-bottom: 10px; text-align: left; }
.kj-ripa { width: 34px; height: 29px; flex: none; } .kj-ena { fill: rgba(0,0,20,.45); } html.gaiss .kj-ena { fill: rgba(11,31,74,.16); }
.kj-zim .t1 { display: block; font-size: 8px; font-weight: 700; letter-spacing: .32em; color: var(--d-c); line-height: 1; margin-bottom: 3px; }
.kj-zim .t2 { display: block; font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif; font-size: 15px; font-weight: 800; letter-spacing: -.02em;
  color: var(--d-t); line-height: 1; }
.kj-zim .t2 em { font-style: normal; font-weight: 300; opacity: .72; }
.kj-l2 { margin-top: 6px; color: var(--d-d); font-size: 11.5px; display: flex; flex-wrap: wrap; justify-content: center; align-items: center; row-gap: 4px; }
.kj-l2 > span { display: inline-flex; align-items: center; }
.kj-l2 > span + span::before { content: "·"; margin: 0 8px; color: var(--d-d); }
.kj a { color: var(--d-c2) !important; text-decoration: none !important; font-weight: 600; display: inline-flex; align-items: center; gap: 6px; }
.kj a:hover { text-decoration: underline !important; text-underline-offset: 3px; }
.kj-yt { width: 16px; height: 16px; flex: none; color: #ff4e45; }
.kj-v { font-size: 11px; letter-spacing: .04em; }
@media (max-width: 640px) { .kj { margin-top: 2.5rem; padding-bottom: 5.5rem; } .kj-l2 { flex-direction: column; } .kj-l2 > span + span::before { display: none; } }

/* ----- (v1.1.64) paskaidrojumi telefonā – tieši virs apakšējās joslas ar nelielu atstarpi (nevis zem tās) ----- */
@media (max-width: 768px) {
  html .stApp :is(.tb .bubble, .tb th:nth-last-child(-n+3) .bubble, .tip .bubble) { bottom: calc(82px + env(safe-area-inset-bottom, 0px)) !important; max-height: 52vh; }
}
/* detaļu rindas nosaukumi ar paskaidrojumu (pieskaroties – telefonā, uzvedot – datorā) */
.poz-a { display: none; }
.tbd .tbh small { border-bottom: 1px dotted var(--d-d); cursor: help; }
@media (max-width: 900px), (hover: none) { .tb .tbh:is(:focus, :focus-within) .bubble { display: block; } }
/* Rezultāti telefonā: spēles zvaigznes pilnībā (vairākās rindās) */
@media (max-width: 760px) {
  .rzb-ap { align-items: flex-end; } .rzb-zv { white-space: normal; align-items: flex-start; line-height: 1.45; } .rzb-zv svg { margin-top: 3px; }
}
/* Salīdzināšana: komandu krāsas un joslas – ciāna (kreisā) / violeta (labā), kā Rezultātos */
html .stApp :is(.cmp-krasa.a, .cmp-bar i.a, .cf-c i.a) { background: #22d3ee !important; }
html .stApp :is(.cmp-krasa.b, .cmp-bar i.b, .cf-c i.b) { background: #a78bfa !important; }
html.gaiss .stApp :is(.cmp-krasa.a, .cmp-bar i.a, .cf-c i.a) { background: #06b6d4 !important; }
html.gaiss .stApp :is(.cmp-krasa.b, .cmp-bar i.b, .cf-c i.b) { background: #8b5cf6 !important; }
html .stApp .cel-c.l { border-top-color: #22d3ee !important; } html .stApp .cel-c.r { border-top-color: #a78bfa !important; }
html.gaiss .stApp .cel-c.l { border-top-color: #06b6d4 !important; } html.gaiss .stApp .cel-c.r { border-top-color: #8b5cf6 !important; }
.cmp-bar { gap: 3px !important; height: 6px !important; } .cmp-bar i, .cmp-bar i.a, .cmp-bar i.b { border-radius: 99px !important; }
.cmp-krasa { border-radius: 99px !important; }

/* ----- (v1.1.63) pielīpošā virsraksta rinda nedaudz virs lodziņa / zem joslas malas – virs tās ritinot nekas nespīd cauri ----- */
html .stApp .tb-wrap:not(.der) > .tb > thead th { top: -3px !important; padding-top: calc(.72rem + 3px) !important; }
html .stApp .tb-wrap.der > .tb > thead th { top: calc(var(--tb-top, 0px) - 6px) !important; padding-top: calc(.72rem + 6px) !important; }

/* ----- (v1.1.63) Kalendārs: laiks – saite uz salīdzinājumu (⇄); telefonā katra spēle vienā rindā, tiesneši zem tās ----- */
.fb.kal-t { display: inline-flex; }
a.kal-cmp { display: inline-flex; align-items: center; gap: 6px; padding: 3px 8px; margin: -3px 0; border-radius: 8px; color: var(--d-t) !important;
  text-decoration: none !important; font-weight: 700; font-variant-numeric: tabular-nums; background: var(--d-seg-akt);
  box-shadow: inset 0 0 0 1px var(--d-seg-loks); transition: background .15s ease; }
a.kal-cmp svg { width: 13px; height: 13px; flex: none; color: var(--d-c); }
a.kal-cmp:hover { background: rgba(34,211,238,.24); } html.gaiss a.kal-cmp:hover { background: rgba(8,145,178,.2); }
.stApp [data-testid="stLayoutWrapper"]:has(> [class*="st-key-kal_slept_"]), .stApp [class*="st-key-kal_slept_"] { display: none !important; }
a.kal-cmp.kal-gaida { animation: kalGaida .9s ease-in-out infinite; } @keyframes kalGaida { 50% { opacity: .4; } }
/* (v1.1.66) tabula turpinās pa labi → labā mala izbalē (ēna); pielīpošās kolonnas telefonā – vilkšana ritina lapu */
@media (max-width: 900px), (hover: none) {
  .tb-wrap.tb-vel { -webkit-mask-image: linear-gradient(to right, #000 calc(100% - 44px), rgba(0,0,0,.28));
                    mask-image: linear-gradient(to right, #000 calc(100% - 44px), rgba(0,0,0,.28)); }
  .tb-wrap:not(.der) .tb :is(td, th):is(.c0, .c1) { touch-action: none; }
}
/* ===== (v1.1.67) meklētājs augšējā joslā ===== */
.stApp [data-testid="stLayoutWrapper"]:has(> .st-key-mekl_slept), .stApp .st-key-mekl_slept { display: none !important; }
.mekl { position: relative; display: inline-flex; flex: none; }
.mekl-poga { width: 38px; height: 38px; display: inline-grid; place-items: center; cursor: pointer; border-radius: 11px;
  border: 1px solid var(--nav-mala); background: var(--nav-cips); color: var(--nav-t); transition: color .15s ease, background .15s ease; }
.mekl-poga:hover, .mekl.atv .mekl-poga { color: var(--nav-t-akt); background: var(--nav-hover); }
.mekl-poga:focus-visible { outline: 2px solid var(--nav-akc); outline-offset: 2px; }
.mekl-poga svg { width: 18px; height: 18px; }
.mekl-lauks, .mekl-sar { display: none; }
.mekl.atv .mekl-lauks { display: flex; align-items: center; gap: 10px; position: fixed; z-index: 1000060; left: var(--mekl-l, 10px); right: 10px;
  top: calc((var(--nav-h, 64px) - 46px) / 2); height: 46px; padding: 0 8px 0 14px; border-radius: 14px; box-sizing: border-box;
  background: var(--d-kart, #0f1660); border: 1px solid var(--d-c, #22d3ee); box-shadow: 0 10px 30px rgba(0,0,0,.35), 0 0 0 4px rgba(34,211,238,.12);
  animation: meklIzv .24s cubic-bezier(.2,.8,.2,1); }
@keyframes meklIzv { from { clip-path: inset(0 calc(100% - 46px) 0 0 round 14px); opacity: .6; } to { clip-path: inset(0 0 0 0 round 14px); opacity: 1; } }
.mekl-lauks > svg { width: 18px; height: 18px; flex: none; color: var(--d-c, #22d3ee); }
.mekl-in { flex: 1; min-width: 0; height: 100%; border: 0; outline: 0; background: transparent; color: var(--d-t, #fff); font: 500 16px 'Inter', system-ui, sans-serif; }
.mekl-in::placeholder { color: var(--d-d, #94a3b8); opacity: .9; }
.mekl-in::-webkit-search-cancel-button { display: none; }
.mekl-x { width: 32px; height: 32px; flex: none; display: grid; place-items: center; border-radius: 9px; cursor: pointer; font-size: 22px; line-height: 1;
  color: var(--d-d, #94a3b8); }
.mekl-x:hover { background: var(--nav-hover, rgba(255,255,255,.08)); color: var(--d-t, #fff); }
.mekl.atv .mekl-sar { display: block; position: fixed; z-index: 1000060; left: var(--mekl-l, 10px); right: 10px; top: calc((var(--nav-h, 64px) + 46px) / 2 + 8px);
  max-height: min(70vh, 520px); overflow-y: auto; overscroll-behavior: contain; padding: 6px; border-radius: 16px; box-sizing: border-box;
  background: var(--d-kart, #0f1660); border: 1px solid var(--d-b, rgba(255,255,255,.12)); box-shadow: 0 18px 40px rgba(0,0,0,.4);
  animation: meklSar .18s ease-out; }
@keyframes meklSar { from { opacity: 0; transform: translateY(-6px); } to { opacity: 1; transform: none; } }
.mekl-it { display: flex; align-items: center; gap: 12px; padding: 9px 10px; border-radius: 11px; cursor: pointer; }
.mekl-it.iz, .mekl-it:hover { background: rgba(34,211,238,.12); }
html.gaiss .mekl-it.iz, html.gaiss .mekl-it:hover { background: rgba(8,145,178,.1); }
.mekl-it img { width: 30px; height: 30px; object-fit: contain; flex: none; }
.mekl-ti { width: 30px; height: 30px; flex: none; display: grid; place-items: center; border-radius: 50%; font-weight: 800; font-size: 13px;
  background: rgba(167,139,250,.18); color: #a78bfa; }
.mekl-n { flex: 1; min-width: 0; display: flex; flex-direction: column; }
.mekl-n b { font-weight: 700; font-size: 15px; color: var(--d-t); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.mekl-n small { font-size: 12.5px; color: var(--d-d); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.mekl-it em { flex: none; font-style: normal; font-size: 10px; font-weight: 800; letter-spacing: .12em; text-transform: uppercase; padding: 4px 8px;
  border-radius: 99px; background: rgba(34,211,238,.14); color: var(--d-c); }
.mekl-it em.v-g { background: rgba(52,211,153,.14); color: #34d399; }
.mekl-it em.v-r { background: rgba(167,139,250,.16); color: #a78bfa; }
.mekl-it em.v-t { background: rgba(251,191,36,.16); color: #f59e0b; }
.mekl-tuks { padding: 14px 12px; font-size: 14px; color: var(--d-d); }
@media (prefers-reduced-motion: reduce) { .mekl.atv .mekl-lauks, .mekl.atv .mekl-sar { animation: none; } }

/* ===== (v1.1.67) saites uz profiliem tabulās ===== */
a.nav-a { color: inherit !important; text-decoration: none !important; border-bottom: 1px dotted transparent; font-weight: inherit; }
a.nav-a:hover { color: var(--d-c) !important; border-bottom-color: currentColor; }
.tb td a.nav-a { font-weight: 600; }
a.nav-a.kal-gaida { animation: kalGaida .9s ease-in-out infinite; }
.tbd-l a.pf-sai { display: inline-flex; padding: 6px 12px; border-radius: 99px; background: rgba(34,211,238,.14); color: var(--d-c) !important;
  font-weight: 700; font-size: 13px; border: 0; }

/* ===== (v1.1.67) profila kartītes ===== */
.pf-hero { position: relative; overflow: hidden; display: flex; align-items: center; gap: 22px; padding: 22px 24px; margin: 0 0 16px;
  border-radius: 22px; background: linear-gradient(135deg, var(--d-kart) 0%, var(--d-galva) 100%); border: 1px solid var(--d-b); box-shadow: var(--d-kart-ena); }
.pf-bg { position: absolute; right: -40px; top: 50%; transform: translateY(-50%); width: 300px; height: 300px; object-fit: contain; opacity: .09; pointer-events: none; }
.pf-foto { position: relative; flex: none; width: 128px; height: 128px; border-radius: 50%; background-color: var(--d-galva); background-size: 140%;
  background-position: 50% 18%; background-repeat: no-repeat; border: 3px solid var(--d-c); box-shadow: 0 0 0 6px rgba(34,211,238,.12); }
.pf-foto.pf-ik { display: grid; place-items: center; color: #a78bfa; border-color: #a78bfa; box-shadow: 0 0 0 6px rgba(167,139,250,.12); }
.pf-foto.pf-ik svg { width: 58px; height: 58px; }
.pf-ti { position: relative; min-width: 0; flex: 1; }
.pf-u { font-size: 11px; font-weight: 800; letter-spacing: .18em; text-transform: uppercase; color: var(--d-c); }
.pf-v { display: flex; flex-direction: column; margin: 4px 0 8px; line-height: 1; }
.pf-v span { font: 600 20px 'Plus Jakarta Sans', 'Inter', sans-serif; color: var(--d-d); letter-spacing: -.01em; }
.pf-v b { font: 800 44px 'Plus Jakarta Sans', 'Inter', sans-serif; color: var(--d-t); letter-spacing: -.035em; text-transform: uppercase; margin-top: 2px;
  overflow-wrap: anywhere; }
.pf-m { display: flex; align-items: center; flex-wrap: wrap; gap: 8px; font-size: 14.5px; color: var(--d-d); }
.pf-m img { width: 26px; height: 26px; object-fit: contain; }
.pf-m .pf-km a { font-weight: 700; color: var(--d-t) !important; }
.pf-m .pf-km::after { content: "·"; margin-left: 8px; color: var(--d-d); }
.pf-cipi { display: flex; flex-wrap: wrap; gap: 7px; margin-top: 12px; }
.pf-c { display: inline-flex; align-items: center; padding: 5px 11px; border-radius: 99px; font-size: 12.5px; font-weight: 700;
  background: rgba(148,163,184,.14); color: var(--d-t); border: 1px solid var(--d-b); }
.pf-c.num { background: rgba(34,211,238,.14); color: var(--d-c); border-color: transparent; }
.pf-c.rost { background: rgba(167,139,250,.15); color: #a78bfa; border-color: transparent; }
.pf-c.trauma { background: rgba(239,68,68,.16); color: #f87171; border-color: transparent; }
.pf-c.ser { background: rgba(251,146,60,.16); color: #fb923c; border-color: transparent; }
.pf-c.nak { background: transparent; }
.pf-h { display: flex; align-items: baseline; flex-wrap: wrap; gap: 4px 12px; margin: 2px 0 12px; }
.pf-h b { font: 800 17px 'Plus Jakarta Sans', 'Inter', sans-serif; color: var(--d-t); letter-spacing: -.01em; }
.pf-h span { font-size: 12.5px; color: var(--d-d); }
.pf-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(128px, 1fr)); gap: 10px; }
.pf-grid > div { background: var(--d-galva); border: 1px solid var(--d-b); border-radius: 13px; padding: 10px 12px; min-width: 0; }
.pf-grid small { display: block; font-size: 10.5px; font-weight: 800; letter-spacing: .1em; text-transform: uppercase; color: var(--d-d);
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.pf-grid b { display: block; margin-top: 4px; font: 800 21px 'Plus Jakarta Sans', 'Inter', sans-serif; color: var(--d-t); letter-spacing: -.02em; }
.pf-grid.mini { grid-template-columns: repeat(auto-fill, minmax(118px, 1fr)); margin-top: 14px; }
.pf-grid.mini b { font-size: 18px; }
.pf-js { display: grid; gap: 9px; }
.pf-j { display: grid; grid-template-columns: minmax(110px, 190px) 64px 1fr 36px; align-items: center; gap: 12px; }
.pf-jn { font-size: 13.5px; color: var(--d-d); font-weight: 600; }
.pf-jv { font-weight: 800; color: var(--d-t); text-align: right; font-variant-numeric: tabular-nums; }
.pf-jb { height: 10px; border-radius: 99px; background: rgba(148,163,184,.16); overflow: hidden; }
.pf-jb i { display: block; height: 100%; border-radius: 99px; background: var(--neit, #64748b); transition: width .6s ease; }
.pf-jb i.aug { background: linear-gradient(90deg, #22d3ee, #34d399); }
.pf-jb i.vid { background: linear-gradient(90deg, #64748b, #94a3b8); }
.pf-jb i.zem { background: linear-gradient(90deg, #f87171, #fb923c); }
.pf-jp { font-size: 12.5px; font-weight: 800; color: var(--d-d); text-align: right; font-variant-numeric: tabular-nums; }
.pf-xg { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1.1fr); gap: 22px; align-items: start; }
.pf-verd { display: inline-block; padding: 7px 12px; border-radius: 11px; font-weight: 700; font-size: 14px; margin-bottom: 14px;
  background: rgba(148,163,184,.14); color: var(--d-t); }
.pf-verd.karsts { background: rgba(251,146,60,.16); color: #fb923c; }
.pf-verd.auksts { background: rgba(34,211,238,.14); color: var(--d-c); }
.pf-bar { display: grid; grid-template-columns: 76px 1fr 46px; align-items: center; gap: 10px; margin: 8px 0; }
.pf-bar span { font-size: 12.5px; font-weight: 700; color: var(--d-d); text-transform: uppercase; letter-spacing: .08em; }
.pf-bar i { display: block; height: 14px; border-radius: 99px; min-width: 4px; }
.pf-bar i.g { background: #fbbf24; } .pf-bar i.x { background: #a78bfa; }
.pf-bar b { font: 800 18px 'Plus Jakarta Sans', 'Inter', sans-serif; color: var(--d-t); text-align: right; }
.pf-ripa { width: 100%; height: auto; display: block; background: var(--d-galva); border-radius: 14px; border: 1px solid var(--d-b); }
.pf-ripa .rk { fill: none; stroke: rgba(148,163,184,.45); stroke-width: .6; }
.pf-ripa .bl { stroke: rgba(59,130,246,.6); stroke-width: 1.2; } .pf-ripa .gl { stroke: rgba(239,68,68,.55); stroke-width: .5; }
.pf-ripa .cr { fill: rgba(34,211,238,.18); stroke: rgba(239,68,68,.5); stroke-width: .4; } .pf-ripa .nt { fill: none; stroke: rgba(148,163,184,.7); stroke-width: .5; }
.pf-ripa .fc { fill: none; stroke: rgba(239,68,68,.35); stroke-width: .5; } .pf-ripa .fd { fill: rgba(239,68,68,.5); }
.pf-ripa .m { fill: rgba(148,163,184,.45); } .pf-ripa .g { fill: #fbbf24; stroke: #fff7d6; stroke-width: .3; }
.pf-leg { display: flex; gap: 16px; margin-top: 8px; font-size: 12.5px; color: var(--d-d); }
.pf-leg i { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 6px; vertical-align: -1px; }
.pf-leg i.g { background: #fbbf24; } .pf-leg i.m { background: rgba(148,163,184,.6); }
.pf-nak { display: flex; gap: 10px; overflow-x: auto; padding-bottom: 4px; }
.pf-nk { flex: 1 0 104px; display: flex; flex-direction: column; align-items: center; gap: 5px; padding: 12px 8px; border-radius: 14px;
  background: var(--d-galva); border: 1px solid var(--d-b); }
.pf-nk img { width: 34px; height: 34px; object-fit: contain; }
.pf-nk b { font-size: 14px; color: var(--d-t); white-space: nowrap; } .pf-nk small { font-size: 12px; color: var(--d-d); white-space: nowrap; }
.pf-2l { display: flex; gap: 4px; } .pf-2l img { width: 28px; height: 28px; }
.pf-per { display: flex; align-items: flex-end; gap: 22px; margin: 0 0 16px; flex-wrap: wrap; }
.pf-per > div { display: flex; flex-direction: column; align-items: center; gap: 6px; }
.pf-per small { font-size: 11px; font-weight: 800; letter-spacing: .12em; color: var(--d-d); }
.pf-per b { font-weight: 800; color: var(--d-t); }
.pf-pb { display: flex; align-items: flex-end; gap: 4px; height: 90px; }
.pf-pb i { width: 18px; border-radius: 6px 6px 3px 3px; min-height: 4px; }
.pf-pb i.t { background: linear-gradient(180deg, #a78bfa, #7c3aed); } .pf-pb i.l { background: rgba(148,163,184,.45); }
.pf-per p { display: flex; gap: 14px; margin: 0 0 6px auto; font-size: 12.5px; color: var(--d-d); }
.pf-per p i { display: inline-block; width: 10px; height: 10px; border-radius: 3px; margin-right: 6px; vertical-align: -1px; }
.pf-per p i.t { background: #a78bfa; } .pf-per p i.l { background: rgba(148,163,184,.6); }
@media (max-width: 760px) {
  .pf-hero { padding: 16px; gap: 14px; align-items: flex-start; }
  .pf-foto { width: 78px; height: 78px; border-width: 2px; box-shadow: 0 0 0 4px rgba(34,211,238,.12); }
  .pf-foto.pf-ik svg { width: 38px; height: 38px; }
  .pf-v span { font-size: 15px; } .pf-v b { font-size: 30px; }
  .pf-m { font-size: 13px; } .pf-c { font-size: 11.5px; padding: 4px 9px; }
  .pf-bg { width: 200px; height: 200px; right: -50px; }
  .pf-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; } .pf-grid > div { padding: 8px 9px; } .pf-grid b { font-size: 17px; }
  .pf-grid small { font-size: 9.5px; letter-spacing: .06em; white-space: normal; line-height: 1.25; }
  .pf-j { grid-template-columns: minmax(0, 1.2fr) 52px minmax(0, 1fr) 28px; gap: 8px; } .pf-jn { font-size: 12.5px; }
  .pf-xg { grid-template-columns: 1fr; gap: 14px; }
}
[class*="st-key-karte_pf_"] .tb td, [class*="st-key-karte_pf_"] .tb th { white-space: nowrap; }
.pf-tk { display: inline-flex !important; align-items: center; gap: 8px; } .pf-tk .tb-logo { width: 24px; height: 24px; object-fit: contain; }
.pf-grid.mini small { white-space: normal; line-height: 1.25; }
.pf-js { padding-bottom: 6px; }
.pf-xgr { max-width: 620px; width: 100%; justify-self: end; }
.mekl.atv .mekl-lauks, .mekl.atv .mekl-sar { background: var(--d-galva-h, #0c1366) !important; backdrop-filter: none; }
html.gaiss .mekl.atv .mekl-lauks, html.gaiss .mekl.atv .mekl-sar { background: #ffffff !important; }
/* (v1.1.68) meklētājs – mazs lodziņš uzreiz zem navigācijas joslas, labā mala pie lupas (arī telefonā) */
.mekl.atv .mekl-lauks { left: auto; right: var(--mekl-r, 12px); width: min(380px, calc(100vw - 20px)); top: calc(var(--nav-h, 64px) + 8px); height: 44px;
  animation: meklNol .2s cubic-bezier(.2,.8,.2,1); }
.mekl.atv .mekl-sar { left: auto; right: var(--mekl-r, 12px); width: min(380px, calc(100vw - 20px)); top: calc(var(--nav-h, 64px) + 8px + 44px + 6px);
  max-height: min(60vh, 460px); }
@keyframes meklNol { from { opacity: 0; transform: translateY(-8px) scale(.98); } to { opacity: 1; transform: none; } }
@media (max-width: 768px) { .mekl.atv .mekl-lauks, .mekl.atv .mekl-sar { right: 10px; width: calc(100vw - 20px); } }
/* (v1.1.68) profila sīkumi */
.pf-grid { grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); }
.pf-grid small { white-space: normal; line-height: 1.25; min-height: 2.5em; }
.pf-nk img { width: 68px !important; height: 48px !important; max-width: none !important; object-fit: contain; }
.pf-leg { margin: 10px 0 4px; justify-content: flex-end; }
.pf-xgr { padding-bottom: 6px; }
@media (max-width: 760px) { .pf-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); } .pf-grid small { min-height: 0; } }
/* (v1.1.69) kvadrātiņi vairs neiziet ārpus kartītes; nākamo spēļu kartītes – spiežamas (salīdzinājums) */
.pf-grid, .pf-grid > div, .pf-nak, .pf-nk, .pf-js, .pf-xg { box-sizing: border-box; }
.pf-grid { width: 100%; margin-bottom: 4px; }
.pf-nak { width: 100%; padding: 2px 2px 8px; margin: 0; }
a.nav-a.pf-nk { text-decoration: none !important; border: 1px solid var(--d-b) !important; color: inherit !important; cursor: pointer;
  transition: border-color .15s ease, transform .15s ease, background .15s ease; }
a.nav-a.pf-nk:hover { border-color: var(--d-c) !important; background: rgba(34,211,238,.08); transform: translateY(-2px); }
[class*="st-key-karte_pf_"] { padding-bottom: 20px !important; }
/* ===== (v1.1.70) komandas lapa – A izkārtojums ===== */
.kt-hero { position: relative; overflow: hidden; display: flex; align-items: center; gap: 22px; padding: 20px 24px; margin: 6px 0 4px;
  border-radius: 22px; background: linear-gradient(135deg, var(--d-kart) 0%, var(--d-galva) 100%); border: 1px solid var(--d-b); box-shadow: var(--d-kart-ena); }
.kt-bg { position: absolute; right: -30px; top: 50%; transform: translateY(-50%); width: 280px; height: 280px; object-fit: contain; opacity: .08; pointer-events: none; }
.kt-hlogo { position: relative; width: 100px; height: 100px; object-fit: contain; flex: none; }
.kt-ti { position: relative; min-width: 0; flex: 1; }
.kt-u { font-size: 11px; font-weight: 800; letter-spacing: .16em; text-transform: uppercase; color: var(--d-c); }
.kt-v { font: 800 38px 'Plus Jakarta Sans', 'Inter', sans-serif; letter-spacing: -.03em; color: var(--d-t); line-height: 1.1; margin: 4px 0 4px; }
.kt-a { font-size: 14.5px; color: var(--d-d); }
.kt-cipi { display: flex; flex-wrap: wrap; gap: 7px; margin-top: 10px; }
.kt-c { display: inline-flex; align-items: center; padding: 5px 11px; border-radius: 99px; font-size: 12.5px; font-weight: 700; background: rgba(148,163,184,.14); color: var(--d-t); }
.kt-c.z { background: rgba(52,211,153,.15); color: #34d399; } .kt-c.s { background: rgba(248,113,113,.15); color: #f87171; }
a.kt-c.cy, .kt-c.cy { background: rgba(34,211,238,.14); color: var(--d-c) !important; border: 0 !important; }
.kt-c.mini { padding: 2px 7px; font-size: 10.5px; margin-left: 6px; }
.kt-kk { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; margin: 4px 0 14px; }
.kt-k { background: var(--d-kart); border: 1px solid var(--d-b); border-radius: 18px; padding: 14px 16px; min-width: 0; box-shadow: var(--d-kart-ena); box-sizing: border-box; }
.kt-ku { font-size: 10.5px; font-weight: 800; letter-spacing: .14em; text-transform: uppercase; color: var(--d-d); }
.kt-kn { font: 800 25px 'Plus Jakarta Sans', 'Inter', sans-serif; letter-spacing: -.02em; color: var(--d-t); margin-top: 6px; white-space: nowrap; }
.kt-ka { font-size: 12.5px; color: var(--d-d); margin-top: 3px; }
.kt-rk { display: inline-block; margin-top: 8px; font-size: 11.5px; font-weight: 800; padding: 3px 8px; border-radius: 7px; background: rgba(148,163,184,.16); color: var(--d-t); }
.kt-rk.z { background: rgba(52,211,153,.15); color: #34d399; } .kt-rk.s { background: rgba(248,113,113,.15); color: #f87171; }
.kt-f { display: flex; gap: 4px; margin-top: 9px; flex-wrap: wrap; }
.kt-f i { width: 22px; height: 22px; border-radius: 6px; display: grid; place-items: center; font: 800 11px 'Inter', sans-serif; font-style: normal; color: #fff; }
.kt-W { background: #16a34a; } .kt-L { background: #dc2626; } .kt-O { background: #d97706; }
.kt-luck { display: flex; align-items: center; gap: 12px 22px; flex-wrap: wrap; margin-bottom: 14px; }
.kt-lm { display: flex; align-items: center; gap: 10px; font-size: 11px; font-weight: 800; letter-spacing: .08em; text-transform: uppercase; color: var(--d-d); }
.kt-lb { position: relative; width: 220px; height: 12px; border-radius: 99px; background: linear-gradient(90deg, #22d3ee, #94a3b8 50%, #fb923c); }
.kt-lb b { position: absolute; top: -6px; width: 5px; height: 24px; margin-left: -2px; border-radius: 3px; background: #fff; box-shadow: 0 0 0 3px rgba(0,0,0,.25); }
.kt-luck.liels .kt-lb { width: 300px; }
.kt-lt { flex: 1; min-width: 240px; } .kt-lt .pf-verd { margin-bottom: 6px; } .kt-la { font-size: 13px; color: var(--d-d); }
.kt-toi { display: grid; gap: 2px; }
.kt-tr { display: grid; grid-template-columns: minmax(0, 1fr) 66px 46px minmax(60px, 34%); gap: 10px; align-items: center; padding: 7px 0; border-bottom: 1px solid var(--d-b); }
.kt-tr:last-child { border-bottom: 0; }
.kt-tn { min-width: 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; font-weight: 700; }
.kt-tn small { margin-left: 6px; color: var(--d-d); font-weight: 600; font-size: 12px; }
.kt-tv { font-weight: 800; font-variant-numeric: tabular-nums; white-space: nowrap; } .kt-tp { color: var(--d-d); font-size: 13px; }
.kt-tb { height: 8px; border-radius: 99px; background: rgba(148,163,184,.16); overflow: hidden; } .kt-tb i { display: block; height: 100%; background: linear-gradient(90deg, #22d3ee, #34d399); }
.kt-inj > div { display: flex; justify-content: space-between; gap: 10px; padding: 7px 0; border-bottom: 1px solid var(--d-b); font-size: 13.5px; }
.kt-inj > div:last-child { border-bottom: 0; } .kt-inj em { font-style: normal; color: #f87171; font-weight: 700; font-size: 12px; white-space: nowrap; }
.kt-tuks { color: var(--d-d); font-size: 13.5px; }
.kt-split { display: flex; gap: 3px; height: 12px; border-radius: 99px; overflow: hidden; margin: 2px 0 10px; } .kt-split i { display: block; }
.kt-vgl { display: flex; flex-wrap: wrap; gap: 8px 18px; font-size: 13.5px; }
.kt-vgl span { display: inline-flex; align-items: center; gap: 6px; } .kt-vgl span > i { width: 10px; height: 10px; border-radius: 3px; display: inline-block; }
.kt-vgl small { color: var(--d-d); }
.kt-gr { overflow-x: auto; } .kt-gr svg { width: 100%; min-width: 560px; height: auto; display: block; }
.kt-gr .xf { fill: rgba(34,211,238,.55); } .kt-gr .xa { fill: rgba(167,139,250,.55); } .kt-gr .ax { stroke: rgba(148,163,184,.35); stroke-width: 1; }
.kt-gr .gf { fill: #fbbf24; stroke: #fff; stroke-width: .8; } .kt-gr .ga { fill: #f87171; stroke: #fff; stroke-width: .8; }
.kt-gr .tl { fill: var(--d-d); font: 600 9px 'Inter', sans-serif; text-anchor: middle; }
[class*="st-key-karte_kt_"] { padding-bottom: 18px !important; }
.kt-h2 { font: 800 17px 'Plus Jakarta Sans', 'Inter', sans-serif; color: var(--d-t); margin: 10px 0 6px; }
@media (max-width: 1100px) { .kt-kk { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
@media (max-width: 760px) {
  .kt-hero { padding: 14px; gap: 12px; align-items: flex-start; border-radius: 18px; }
  .kt-hlogo { width: 58px; height: 58px; } .kt-bg { width: 170px; height: 170px; right: -40px; }
  .kt-v { font-size: 25px; } .kt-a { font-size: 13px; } .kt-u { font-size: 10px; letter-spacing: .1em; }
  .kt-c { font-size: 11.5px; padding: 4px 9px; }
  .kt-kk { gap: 8px; } .kt-k { padding: 11px 12px; border-radius: 14px; }
  .kt-ku { font-size: 9.5px; letter-spacing: .08em; } .kt-kn { font-size: 19px; white-space: normal; } .kt-ka { font-size: 11.5px; }
  .kt-f i { width: 18px; height: 18px; font-size: 10px; border-radius: 5px; }
  .kt-lb, .kt-luck.liels .kt-lb { width: 100%; } .kt-lm { width: 100%; } .kt-lt { min-width: 0; }
  .kt-tr { grid-template-columns: minmax(0, 1fr) 46px 38px 56px; gap: 8px; font-size: 13px; }
}
/* (v1.1.70) telefonā komandu izvēle kompakta – 8 kolonnas, 4 rindas */
@media (max-width: 640px) {
  .st-key-kom_registis { grid-template-columns: repeat(8, minmax(0, 1fr)) !important; gap: 2px !important; width: 100%; }
  .st-key-kom_registis > div, [class*="st-key-kt_"] { width: 100% !important; height: 2.6rem !important; }
  [class*="st-key-kt_"] .kt-logo { width: 1.9rem !important; height: 1.9rem !important; }
  [class*="st-key-kt_"][class*="_akt"] .kt-logo, [class*="st-key-kt_"][class*="_akt"]:hover .kt-logo { transform: scale(1.35); }
}

.pf-cmp { font-style: normal; font-size: 11px; font-weight: 800; letter-spacing: .06em; color: var(--d-c); margin-top: 2px; opacity: .85; }

.tb .kal-k img.tb-logo { display: none !important; width: 26px !important; height: 22px !important; margin: 0 !important; flex: none; }
.kal-a, .kal-rl { display: none; }
.fb.kal-r { gap: 5px; }
@media (max-width: 640px) {
  [class*="st-key-rmb_kal_"] .tb-wrap { overflow: visible !important; max-height: none !important; }
  [class*="st-key-rmb_kal_"] .tb, [class*="st-key-rmb_kal_"] .tb > tbody { display: block; width: 100%; }
  [class*="st-key-rmb_kal_"] .tb > thead { display: none; }
  [class*="st-key-rmb_kal_"] .tb > tbody > tr { display: grid; grid-template-columns: auto auto auto minmax(0, 1fr); grid-template-areas: "t a h ." "t r r r";
    align-items: center; column-gap: 12px; row-gap: 4px; padding: 11px 2px; border-bottom: 1px solid var(--d-b2); }
  [class*="st-key-rmb_kal_"] .tb > tbody > tr:last-child { border-bottom: 0; }
  html .stApp [class*="st-key-rmb_kal_"] .tb > tbody > tr:is(*, :hover) > td { display: block; padding: 0 !important; border: 0 !important; position: static !important;
    background: none !important; box-shadow: none !important; white-space: nowrap; }
  [class*="st-key-rmb_kal_"] .tb > tbody > tr > td:nth-child(1) { grid-area: t; align-self: start; }
  [class*="st-key-rmb_kal_"] .tb > tbody > tr > td:nth-child(2) { grid-area: a; }
  [class*="st-key-rmb_kal_"] .tb > tbody > tr > td:nth-child(3) { grid-area: h; }
  html .stApp [class*="st-key-rmb_kal_"] .tb > tbody > tr > td:nth-child(4) { grid-area: r; white-space: normal !important; font-size: 12.5px; color: var(--d-d); }
  [class*="st-key-rmb_kal_"] .kal-k { gap: 7px; font-weight: 700; font-size: 15px; }
  [class*="st-key-rmb_kal_"] td:nth-child(3) .kal-k::before { content: "@"; margin-right: 5px; color: var(--d-d); font-weight: 500; }
  [class*="st-key-rmb_kal_"] .kal-n { display: none; } [class*="st-key-rmb_kal_"] .kal-a { display: inline; }
  [class*="st-key-rmb_kal_"] .tb .kal-k img.tb-logo { display: block !important; }
  [class*="st-key-rmb_kal_"] .kal-rl { display: inline; color: var(--d-d); font-weight: 700; font-size: 10px; letter-spacing: .1em; text-transform: uppercase; }
  [class*="st-key-rmb_kal_"] .fb.kal-r { display: inline; } [class*="st-key-rmb_kal_"] .fb.kal-r > span + span { margin-left: 6px; color: var(--d-m); }
  [class*="st-key-rmb_kal_"] a.kal-cmp { padding: 6px 9px; margin: 0; font-size: 15px; }
}

/* ----- (v1.1.62) ritināmas tabulas: nekas neparādās pa kreisi no pielīpošās kolonnas (atkāpe – šūnās, nevis lodziņā) ----- */
.tb-wrap { padding-left: 0 !important; padding-right: 0 !important; }
.tb-wrap:not(:is([class*="st-key-karte_"], [class*="st-key-rmb_"], .st-key-rez_fokuss_kartite, [data-testid="stExpander"], .rzb-det) .tb-wrap) > .tb {
  --tb-mala: 1rem; }
.tb-wrap > .tb > * > tr:not(.tb-det) > :is(th, td):first-child { padding-left: max(var(--tb-mala, 0px), .72rem); }
.tb-wrap > .tb > * > tr:not(.tb-det) > :is(th, td):first-child:has(+ .c1) { padding-left: max(var(--tb-mala, 0px), .3rem); }
.tb-wrap > .tb > * > tr > :is(th, td):last-child { padding-right: max(var(--tb-mala, 0px), .72rem); }
.tb-wrap > .tb :is(td, th).c0:has(+ .c1) { width: calc(2.3rem + var(--tb-mala, .3rem)); min-width: calc(2.3rem + var(--tb-mala, .3rem));
  max-width: calc(2.3rem + var(--tb-mala, .3rem)); }
.tb-wrap > .tb :is(td, th).c1 { left: calc(2.3rem + var(--tb-mala, .3rem)); }
/* pielīpošajām šūnām rindu atdalītājs ar ēnu (rāmis zem tām citādi pazūd) */
.tb tbody tr:not(:last-child) > td.c0:has(+ td.c1) { box-shadow: inset 0 -1px 0 var(--d-b2); }
.tb tbody tr:not(:last-child) > :is(td.c1, td.c0:not(:has(+ td.c1))) { box-shadow: 1px 0 0 var(--d-b), inset 0 -1px 0 var(--d-b2); }
.tb tbody tr.tb-atv > td:is(.c0, .c1) { box-shadow: none; }

/* ----- (v1.1.62) detaļu rinda zem tabulas rindas (Karstie): atveras, pieskaroties / uzklikšķinot rindai ----- */
.tb tr.tb-det { display: none; }
.tb tr.tb-atv + tr.tb-det { display: table-row; }
table.tb-izv > tbody > tr:not(.tb-det) { cursor: pointer; }
html .stApp .tb tr.tb-atv > td, html .stApp .tb tr.tb-det > td { background: var(--d-galva-h) !important; }
.tb tr.tb-atv > td { border-bottom-color: transparent !important; }
.tb tr.tb-det > td { white-space: normal !important; text-align: left !important; position: static !important; box-shadow: none !important;
  padding: .15rem 1rem .95rem 3.3rem !important; }
.tb tbody tr:nth-last-child(2):has(+ tr.tb-det:last-child) > td { border-bottom: 0 !important; }
.tbd { display: flex; flex-direction: column; gap: 10px; max-width: 760px; }
.tbd-g { display: flex; flex-wrap: wrap; gap: 6px 18px; }
.tbd-p { display: inline-flex; align-items: baseline; gap: 6px; white-space: nowrap; }
.tbd :is(.tbd-p, .tbd-t) small { font-size: 9.5px; font-weight: 800; letter-spacing: .12em; text-transform: uppercase; color: var(--d-d); }
.tbd-p b { font-size: 14px; font-weight: 700; color: var(--d-t); }
.tbd-t { font-size: 12.5px; color: var(--d-m); line-height: 1.45; } .tbd-t small { display: block; margin-bottom: 2px; }
.tbd-sl { display: flex; flex-wrap: wrap; gap: 3px 14px; } .tbd-s { white-space: nowrap; } .tbd-s b { color: var(--d-t); font-weight: 700; }

/* ----- (v1.1.62) Karstie telefonā: kompakta tabula, kas ietilpst ekrānā (#, spēlētājs, karstums, forma, P, sērija) ----- */
@media (max-width: 640px) {
  .st-key-karte_ks .tb > * > tr > :is(th, td):is(:nth-child(5), :nth-child(6), :nth-child(8), :nth-child(10), :nth-child(11), :nth-child(12)) { display: none !important; }
  .st-key-karte_ks .tb > * > tr:not(.tb-det) > :is(th, td) { padding: .6rem .28rem !important; }
  .st-key-karte_ks .tb > * > tr:not(.tb-det) > :is(th, td):first-child { width: 1.45rem !important; min-width: 1.45rem !important; max-width: 1.45rem !important;
    padding-left: 0 !important; text-align: center; }
  .st-key-karte_ks .tb :is(th, td).c1 { left: 1.45rem !important; }
  .st-key-karte_ks .tb th { letter-spacing: .06em !important; font-size: 9.5px !important; white-space: normal !important; line-height: 1.25; vertical-align: bottom; }
  .st-key-karte_ks .ksp { gap: 6px !important; } .st-key-karte_ks .ksp img { width: 20px !important; height: 20px !important; }
  .st-key-karte_ks .ksp b { font-size: 13px !important; max-width: 98px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .st-key-karte_ks .ksp small { font-size: 11px !important; max-width: 104px; flex-wrap: wrap; white-space: normal !important; column-gap: 5px !important; row-gap: 1px; }
  .st-key-karte_ks .ksp small > span:first-child { white-space: nowrap; } .st-key-karte_ks .poz-n { display: none; } .st-key-karte_ks .poz-a { display: inline; }
  .st-key-karte_ks .ksp small .kss, .st-key-karte_ks .ksp small .kss .kik { gap: 2px !important; } .st-key-karte_ks .ksp small .kss { column-gap: 4px !important; }
  .st-key-karte_ks .ksp small .kss .kik { font-size: 10.5px; } .st-key-karte_ks .ksp small .kss .kik svg { width: 10px !important; height: 10px !important; }
  .st-key-karte_ks .tb .fb.kh { flex-direction: column; align-items: flex-start !important; gap: 4px !important; }
  .st-key-karte_ks .tb .fb.kh b { min-width: 0 !important; font-size: 14px; } .st-key-karte_ks .kh-j { width: 34px !important; height: 4px !important; }
  .st-key-karte_ks .kh .bubble { display: none !important; }
  .st-key-karte_ks .kst { gap: 2px !important; } .st-key-karte_ks .kst b { width: 5px !important; }
  .st-key-karte_ks .tb td.rk::after { content: ""; display: block; width: 6px; height: 6px; margin: 5px auto 0; border-right: 1.5px solid currentColor;
    border-bottom: 1.5px solid currentColor; transform: rotate(45deg); opacity: .55; transition: transform .2s ease; }
  .st-key-karte_ks .tb tr.tb-atv td.rk::after { transform: rotate(225deg); margin-top: 8px; }
  .st-key-karte_ks .tb tr.tb-det > td { padding: .1rem .5rem .9rem 1.8rem !important; }
  .st-key-karte_ks .ks-u { display: none; } .st-key-karte_ks .fb.kser { padding: 2px 8px !important; gap: 3px !important; font-size: 12px !important; }
}
</style>"""


# ============================================================================
# NAVIGĀCIJA (kopš v1.1.57): fiksēta josla augšā pa visu platumu – zīmols (ripa), saites, "Atjaunots" čips, motīva poga.
#   Dators (> 1240 px): saites rindā, grupām izkrītošā izvēlne ar ikonām un īsiem aprakstiem (uzvedot peli).
#   Planšete / telefons (≤ 1240 px): josla – zīmols, motīva poga, ☰; ☰ atver izvēlnes lapu ar visām sadaļām.
#   Telefons (≤ 768 px): apakšā josla Karstie · Prognozes · Komandas · Statistika · Citas; pēdējās trīs atver izvēlnes
#   lapu tikai ar savām apakšlapām (JS uzliek joslai data-izv="t" / "s" / "m").
# Ikonas: līnijas SVG kā CSS maska (krāsa = teksta krāsa), katrai saitei pēc tās konteinera atslēgas (--ik).
# Saišu konteineru atslēgas: navs-<i>-f<x> (atsevišķa saite), navg-<i>-f<x> (grupa), navp-<i>-<j> (saite grupā);
#   f<x> – kurai apakšējās joslas pogai pieder: h (Karstie / Prognozes), t (Komandas), s (Statistika), m (Citas).
# ============================================================================
import urllib.parse as _up

NAV_IK = {      # 24×24 līniju ikonas (kā maketos); atslēga – lapas url vai īpašs nosaukums
    "hot-players": '<path d="M12 3c.8 3.2 4.6 5.4 4.6 9.6a4.6 4.6 0 0 1-9.2 0c0-2.3 1.3-3.8 2.3-4.8.4 1.4 1.3 2.3 2.3 2.3-.9-2.8 0-5 0-7.1z"/>',
    "predictions": '<path d="M3 17l5-6 4 4 4.5-7L21 14"/><path d="M3 21h18"/>',
    "standings": '<rect x="4" y="4" width="7" height="7" rx="1.5"/><rect x="13" y="4" width="7" height="7" rx="1.5"/><rect x="4" y="13" width="7" height="7" rx="1.5"/><rect x="13" y="13" width="7" height="7" rx="1.5"/>',
    "compare": '<path d="M7 20V4M7 4L3.5 7.5M7 4l3.5 3.5M17 4v16M17 20l-3.5-3.5M17 20l3.5-3.5"/>',
    "team": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0"/><path d="M15.5 4.6a3.5 3.5 0 0 1 0 6.8M18 14.3a6.5 6.5 0 0 1 3.5 5.7"/>',
    "periods": '<circle cx="12" cy="13.5" r="7.5"/><path d="M12 10v3.8l2.4 1.6M9.5 2.5h5"/>',
    "form": '<path d="M4 4v16h16"/><path d="M7.5 15l3.5-4.5 3 2.5 5-6.5"/>',
    "xg": '<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="4.5"/><circle cx="12" cy="12" r="1" fill="black"/>',
    "over-under": '<path d="M7 4v16M7 4L3.5 7.5M7 4l3.5 3.5M17 20V4M17 20l-3.5-3.5M17 20l3.5-3.5"/>',
    "powerplay": '<path d="M13 2.5L4.5 13.5H11l-1 8 8.5-11H12z"/>',
    "penalty-kill": '<path d="M12 3l7.5 2.8v5.7c0 4.7-3.2 7.9-7.5 9.5-4.3-1.6-7.5-4.8-7.5-9.5V5.8z"/>',
    "ot-so": '<path d="M4.5 11a7.5 7.5 0 0 1 13.4-4.6M18.5 3v4h-4M19.5 13a7.5 7.5 0 0 1-13.4 4.6M5.5 21v-4h4"/>',
    "penalties": '<path d="M14.5 3.5l6 6M12 6l6 6M13.2 4.8L6.8 11.2l6 6 6.4-6.4M9.8 14.2L3.5 20.5"/>',
    "back-to-back": '<rect x="3.5" y="5" width="17" height="15.5" rx="2"/><path d="M3.5 10h17M8 3v4M16 3v4M9 15h6M13 13l2 2-2 2"/>',
    "players": '<circle cx="12" cy="8" r="4"/><path d="M4.5 21a7.5 7.5 0 0 1 15 0"/>',
    "referees": '<circle cx="9" cy="14.5" r="5"/><path d="M12.5 11l8-4v3.5l-6.3 3"/><circle cx="9" cy="14.5" r="1.2" fill="black"/>',
    "schedule": '<rect x="3.5" y="5" width="17" height="15.5" rx="2"/><path d="M3.5 10h17M8 3v4M16 3v4"/>',
    "results": '<path d="M8 4h8v5a4 4 0 0 1-8 0z"/><path d="M8 6H5.5a2.5 2.5 0 0 0 2.6 3.6M16 6h2.5a2.5 2.5 0 0 1-2.6 3.6M12 13v4M8.5 21h7M9.5 17h5"/>',
    "facts": '<path d="M9 18h6M10 21h4"/><path d="M12 3a6 6 0 0 0-3.9 10.6c.6.6.9 1.3.9 2.4h6c0-1.1.3-1.8.9-2.4A6 6 0 0 0 12 3z"/>',
    "_komandas": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0"/><path d="M15.5 4.6a3.5 3.5 0 0 1 0 6.8M18 14.3a6.5 6.5 0 0 1 3.5 5.7"/>',
    "_statistika": '<path d="M4 4v16h16"/><path d="M8 16v-4M12 16V8M16 16v-6"/>',
    "_speletaji": '<circle cx="12" cy="8" r="4"/><path d="M4.5 21a7.5 7.5 0 0 1 15 0"/>',
    "_citas": '<circle cx="5.5" cy="12" r="1.6" fill="black" stroke="none"/><circle cx="12" cy="12" r="1.6" fill="black" stroke="none"/><circle cx="18.5" cy="12" r="1.6" fill="black" stroke="none"/>',
    "_chev": '<path d="M6 9l6 6 6-6"/>',
}
NAV_GRUPU_IK = {"Komandas": "_komandas", "Statistika": "_statistika", "Spēlētāji un tiesneši": "_speletaji"}
NAV_ISIE = {"Spēlētāji un tiesneši": "Spēlētāji, tiesneši"}       # īsāks nosaukums joslā (izvēlnē paliek pilnais)
NAV_APRAKSTI = {        # īss apraksts zem nosaukuma izkrītošajā izvēlnē (datorā)
    "standings": "Turnīra tabula un komandu rādītāji",
    "compare": "Divas komandas blakus",
    "team": "Vienas komandas detalizēti dati",
    "periods": "Vārti un metieni pa periodiem",
    "form": "Pēdējās 5 / 10 spēles, tendences",
    "xg": "Gaidāmie vārti, metienu kvalitāte, GSAx",
    "over-under": "Kopējie vārti 4.5 · 5.5 · 6.5 pa komandām",
    "powerplay": "PP %, iespējas, vārti",
    "penalty-kill": "PK %, vārti mazākumā",
    "ot-so": "Papildlaika un metienu sērijas rezultāti",
    "penalties": "Izprovocētie un saņemtie sodi",
    "back-to-back": "Atpūtas dienas un ceļošana",
    "players": "Spēlētāju statistika un līderi",
    "referees": "Tiesneši un viņu tendences",
}
NAV_APAKSA = {"Karstākie spēlētāji": "h", "Prognozes": "h", "Komandas": "t", "Statistika": "s"}     # pārējās – "m" (Citas)

# Kanāla ripa (logo C variants: ciāna krāsās), tā pati, kas maketos
RIPA_SVG = ('<svg class="ripa" viewBox="0 0 52 44" aria-hidden="true"><ellipse class="ripa-ena" cx="26" cy="31" rx="24" ry="9.5"/>'
            '<path d="M3 15v12a23 10 0 0 0 46 0V15z" fill="#0891b2"/><path d="M3 19.5a23 10 0 0 0 46 0v4.2a23 10 0 0 1-46 0z" fill="#0e7490"/>'
            '<ellipse cx="26" cy="15" rx="23" ry="10" fill="#67e8f9" stroke="#a5f3fc" stroke-width="1"/>'
            '<path d="M19.5 9.2h13v2.3h-8.6l4 2.9-4 2.9h8.8v2.3H19.5v-2.1l5-3.1-5-3.1z" fill="#000039"/></svg>')


def _ik_url(nos):
    s = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='1.8' "
         "stroke-linecap='round' stroke-linejoin='round'>" + NAV_IK[nos].replace('"', "'") + "</svg>")
    return 'url("data:image/svg+xml,' + _up.quote(s, safe="") + '")'


def _css_teksts(s):
    return str(s).replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ")


NAV_CSS = """<style>
/* ===== NAVIGĀCIJA (kopš v1.1.57) – krāsas abiem motīviem ===== */
:root { --nav-h: 64px; --nav-pad: calc(max(0px, (100vw - 1500px) / 2) + 5rem); --nav-fons: rgba(3,6,42,.68); --nav-mala: rgba(255,255,255,.10); --nav-t: rgba(232,237,247,.70); --nav-t-akt: #ffffff;
  --nav-akt-fons: rgba(34,211,238,.10); --nav-akt-loks: rgba(34,211,238,.30); --nav-akc: #22d3ee; --nav-hover: rgba(255,255,255,.07);
  --nav-izv-fons: rgba(6,10,48,.97); --nav-ik-fons: rgba(34,211,238,.12); --nav-ik: #67e8f9; --nav-apr: rgba(232,237,247,.52);
  --nav-flise: rgba(255,255,255,.04); --nav-cips: rgba(255,255,255,.05); --nav-fons-aizsegs: rgba(0,0,22,.60); --nav-ena: 0 20px 48px rgba(0,0,20,.60); }
html.gaiss { --nav-fons: rgba(255,255,255,.80); --nav-mala: rgba(11,31,74,.09); --nav-t: rgba(11,31,74,.68); --nav-t-akt: #0b1f4a;
  --nav-akt-fons: rgba(8,145,178,.10); --nav-akt-loks: rgba(8,145,178,.32); --nav-akc: #0891b2; --nav-hover: rgba(11,31,74,.05);
  --nav-izv-fons: rgba(255,255,255,.98); --nav-ik-fons: rgba(8,145,178,.10); --nav-ik: #0e7490; --nav-apr: rgba(11,31,74,.56);
  --nav-flise: rgba(11,31,74,.035); --nav-cips: rgba(255,255,255,.75); --nav-fons-aizsegs: rgba(11,31,74,.28); --nav-ena: 0 20px 48px rgba(11,31,74,.18); }
@media (max-width: 1240px) { :root { --nav-h: 58px; } }
@media (max-width: 768px) { :root { --nav-pad: 1rem; } }

/* tukšie elementi (tikai <style>) un fiksētās joslas ietvars neaizņem vietu lapas augšā */
.stApp [data-testid="stElementContainer"]:has(> [data-testid="stMarkdown"] [data-testid="stMarkdownContainer"] > style:only-child) { display: none !important; }
.stApp [data-testid="stLayoutWrapper"]:has(> :is(.st-key-topbar, .st-key-nav_skripts, .st-key-auth_krat)) {
  position: absolute !important; width: 0 !important; height: 0 !important; margin: 0 !important; overflow: visible !important; }

/* lapas saturs sākas zem fiksētās joslas */
.stApp .stMainBlockContainer, .stApp [data-testid="stMainBlockContainer"] { padding-top: calc(var(--nav-h) + 1.4rem) !important; }

/* ----- josla ----- */
.st-key-topbar { position: fixed !important; top: 0; left: 0; right: 0; z-index: 1000; height: var(--nav-h); width: auto !important; margin: 0 !important;
  display: flex !important; flex-direction: row !important; flex-wrap: nowrap !important; align-items: center; gap: 1.3rem !important;
  padding: 0 var(--nav-pad) !important; border-bottom: 1px solid var(--nav-mala); box-sizing: border-box; }
.st-key-topbar::before { content: ""; position: absolute; inset: 0; z-index: -1; pointer-events: none; background: var(--nav-fons);
  -webkit-backdrop-filter: blur(18px) saturate(1.3); backdrop-filter: blur(18px) saturate(1.3); }
.st-key-topbar > div { width: auto !important; flex: 0 0 auto; min-width: 0; }
.st-key-topbar > div:has(> .st-key-navlinks) { flex: 1 1 auto !important; }
.st-key-topbar > div:has(> .st-key-navlab) { margin-left: auto !important; }
.st-key-topbar [data-testid="stLayoutWrapper"] { width: auto !important; }
.st-key-topbar [data-testid="stVerticalBlock"] { gap: 0 !important; }
.st-key-topbar [data-testid="stElementContainer"] { width: auto !important; margin: 0 !important; }
.st-key-topbar [data-testid="stMarkdown"], .st-key-topbar [data-testid="stMarkdownContainer"] { margin: 0 !important; }
.st-key-topbar [data-testid="stMarkdownContainer"] p { margin: 0; }
.st-key-topbar a[data-testid="stPageLink-NavLink"] > span:has([data-testid="stIconMaterial"]),
.st-key-topbar [data-testid="stIconMaterial"] { display: none !important; }        /* Material ikonas aizstātas ar līniju ikonām (--ik) */
.st-key-topbar a[data-testid="stPageLink-NavLink"] { text-decoration: none !important; }
.st-key-topbar, .st-key-topbar p, .st-key-topbar a, .st-key-topbar .nav-title { font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif !important; }

/* ----- zīmols: ripa + ICE MATH / NHL stats; neredzama saite pāri visam zīmolam (ved uz Fakti) ----- */
.st-key-brand { position: relative; gap: 0 !important; }
.zim { display: flex; align-items: center; gap: 10px; white-space: nowrap; }
.zim .ripa { width: 42px; height: 36px; display: block; flex: none; }
.zim .ripa-ena { fill: rgba(0,0,20,.45); } html.gaiss .zim .ripa-ena { fill: rgba(11,31,74,.16); }
.zim .t1 { display: block; font-size: 9px; font-weight: 700; letter-spacing: .32em; line-height: 1; color: var(--nav-ik); margin-bottom: 4px; }
.zim .t2 { display: block; font-size: 19px; font-weight: 800; letter-spacing: -.02em; line-height: 1; color: var(--nav-t-akt); }
.zim .t2 em { font-style: normal; font-weight: 300; opacity: .72; }
.st-key-brand [data-testid="stElementContainer"]:has([data-testid="stPageLink"]) { position: absolute !important; inset: 0; z-index: 2; opacity: 0; }
.st-key-brand [data-testid="stPageLink"], .st-key-brand a[data-testid="stPageLink-NavLink"] { display: block !important; width: 100% !important; height: 100% !important; }

/* ----- saites un grupu nosaukumi ----- */
.st-key-navlinks { display: flex !important; flex-direction: row !important; align-items: center; gap: 2px !important; overflow: visible !important; }
.st-key-navlinks > div { width: auto !important; flex: 0 0 auto; overflow: visible !important; }
.izv-galva, .izv-atj { display: none; }
.st-key-navlinks > div:has(.izv-galva), .st-key-navlinks > div:has(.izv-atj) { display: none !important; }
.st-key-navlinks [class*="st-key-navs-"] a[data-testid="stPageLink-NavLink"], .nav-title {
  position: relative; display: flex !important; align-items: center; gap: 7px; padding: 9px 12px !important; border-radius: 11px !important;
  background: transparent !important; color: var(--nav-t) !important; cursor: pointer; transition: background .15s ease, color .15s ease; white-space: nowrap; }
.st-key-navlinks [class*="st-key-navs-"] a[data-testid="stPageLink-NavLink"] p, .nav-title span {
  font-size: 14px !important; font-weight: 600 !important; line-height: 1.2 !important; color: inherit !important; white-space: nowrap; }
.st-key-topbar a[data-testid="stPageLink-NavLink"]::before, .nav-title .nav-ik {
  content: ""; flex: 0 0 auto; width: 18px; height: 18px; background: currentColor;
  -webkit-mask: var(--ik) center / contain no-repeat; mask: var(--ik) center / contain no-repeat; }
.nav-title .nav-chev { flex: 0 0 auto; width: 14px; height: 14px; background: currentColor; opacity: .6; --ik: __CHEV__;
  -webkit-mask: var(--ik) center / contain no-repeat; mask: var(--ik) center / contain no-repeat; }
.st-key-brand a[data-testid="stPageLink-NavLink"]::before { display: none; }
.st-key-navlinks [class*="st-key-navs-"] a[data-testid="stPageLink-NavLink"]:hover, [class*="st-key-navg-"]:hover .nav-title {
  background: var(--nav-hover) !important; color: var(--nav-t-akt) !important; }
.st-key-navlinks [class*="st-key-navs-"][class*="-akt"] a[data-testid="stPageLink-NavLink"], .nav-title.aktivs {
  color: var(--nav-t-akt) !important; background: var(--nav-akt-fons) !important; box-shadow: inset 0 0 0 1px var(--nav-akt-loks); }
.st-key-navlinks [class*="st-key-navs-"][class*="-akt"] a[data-testid="stPageLink-NavLink"]::after, .nav-title.aktivs::after {
  content: ""; position: absolute; left: 22%; right: 22%; bottom: calc((var(--nav-h) - 38px) / -2); height: 2px; border-radius: 2px;
  background: var(--nav-akc); box-shadow: 0 0 12px var(--nav-akc); }

/* ----- izkrītošā izvēlne (dators) ----- */
[class*="st-key-navg-"] { position: relative; }
[class*="st-key-navi-"] { display: none !important; position: absolute !important; top: calc(100% + 13px); left: -8px; z-index: 1001;
  width: 330px !important; max-width: none !important; padding: 14px !important; gap: 2px !important;
  background: linear-gradient(90deg, #22d3ee, #a78bfa, #f472b6) top / 100% 2px no-repeat, var(--nav-izv-fons);
  -webkit-backdrop-filter: blur(20px); backdrop-filter: blur(20px); border: 1px solid var(--nav-mala); border-radius: 16px; box-shadow: var(--nav-ena); }
[class*="st-key-navi-"]::before { content: ""; position: absolute; left: 0; right: 0; top: -16px; height: 16px; }      /* "tilts": pele nepazaudē izvēlni */
[class*="st-key-navg-"][class*="-rr"] [class*="st-key-navi-"] { left: auto; right: -8px; }
[class*="st-key-navi-"].st-key-navi-divk { display: none; }
@media (hover: hover) and (min-width: 1241px) { [class*="st-key-navg-"]:hover [class*="st-key-navi-"] { display: grid !important; } }
@media (hover: none) and (min-width: 1241px) { [class*="st-key-navg-"]:focus-within [class*="st-key-navi-"] { display: grid !important; } }
@media (min-width: 1241px) { .st-key-topbar.nav-aizvert [class*="st-key-navg-"] [class*="st-key-navi-"] { display: none !important; } }   /* tikai datora izkrītošajai izvēlnei (kopš v1.1.62) */
[class*="st-key-navi-"] > div { width: auto !important; }
[class*="st-key-navi-"][class*="-2k"] { grid-template-columns: repeat(2, minmax(0, 1fr)); column-gap: 6px !important; width: 640px !important; }
.izv-gr { font-size: 10.5px; font-weight: 800; letter-spacing: .22em; text-transform: uppercase; color: var(--nav-ik); padding: 2px 10px 8px; }
[class*="st-key-navi-"] > div:has(.izv-gr) { grid-column: 1 / -1; }
[class*="st-key-navp-"] a[data-testid="stPageLink-NavLink"] { position: relative; display: grid !important; grid-template-columns: 36px 1fr; column-gap: 12px;
  align-items: center; padding: 9px 10px !important; border-radius: 12px !important; background: transparent !important; color: var(--nav-t-akt) !important; }
[class*="st-key-navp-"] a[data-testid="stPageLink-NavLink"]::before { width: 36px; height: 36px; border-radius: 10px; -webkit-mask: none; mask: none;
  background: var(--nav-ik-fons); }
[class*="st-key-navp-"] a[data-testid="stPageLink-NavLink"]::after { content: ""; position: absolute; left: 19px; top: 50%; width: 18px; height: 18px;
  transform: translateY(-50%); background: var(--nav-ik); -webkit-mask: var(--ik) center / contain no-repeat; mask: var(--ik) center / contain no-repeat; }
[class*="st-key-navp-"] a[data-testid="stPageLink-NavLink"] p { font-size: 14px !important; font-weight: 700 !important; line-height: 1.25 !important; color: inherit !important; white-space: normal; }
[class*="st-key-navp-"] a[data-testid="stPageLink-NavLink"] p::after { display: block; margin-top: 2px; font-size: 12px; font-weight: 500;
  color: var(--nav-apr); white-space: normal; line-height: 1.35; font-family: 'Inter', system-ui, sans-serif; }
[class*="st-key-navp-"] a[data-testid="stPageLink-NavLink"]:hover { background: var(--nav-hover) !important; }
[class*="st-key-navp-"][class*="-akt"] a[data-testid="stPageLink-NavLink"] { background: var(--nav-akt-fons) !important; box-shadow: inset 0 0 0 1px var(--nav-akt-loks); }

/* ----- labā puse: "Atjaunots" čips (zaļais punkts lēni pulsē), motīva poga, ☰ ----- */
.nav-lab { display: flex; align-items: center; gap: 10px; }
.cips { display: inline-flex; align-items: center; gap: 7px; padding: 6px 11px; border-radius: 999px; border: 1px solid var(--nav-mala);
  background: var(--nav-cips); font-size: 12px; font-weight: 500; color: var(--nav-t); white-space: nowrap; font-family: 'Inter', system-ui, sans-serif; }
.cips .dot { position: relative; flex: none; width: 7px; height: 7px; border-radius: 50%; background: #34d399; box-shadow: 0 0 6px rgba(52,211,153,.55);
  animation: nav-elpo 2.8s ease-in-out infinite; }
.cips .dot::after { content: ""; position: absolute; inset: 0; border-radius: 50%; background: #34d399; animation: nav-vilnis 2.8s ease-out infinite; }
@keyframes nav-vilnis { 0% { transform: scale(1); opacity: .65; } 75%, 100% { transform: scale(3.4); opacity: 0; } }
@keyframes nav-elpo { 0%, 100% { opacity: 1; } 50% { opacity: .7; } }
@media (prefers-reduced-motion: reduce) { .cips .dot, .cips .dot::after { animation: none; } }
.tema-poga, .izv-poga { position: relative; width: 38px; height: 38px; flex: none; display: inline-grid; place-items: center; padding: 0; cursor: pointer;
  border-radius: 11px; border: 1px solid var(--nav-mala); background: var(--nav-cips); color: var(--nav-t); transition: color .15s ease, background .15s ease; }
.tema-poga:hover, .izv-poga:hover { color: var(--nav-t-akt); background: var(--nav-hover); }
.tema-poga:focus-visible, .izv-poga:focus-visible, .tbg:focus-visible { outline: 2px solid var(--nav-akc); outline-offset: 2px; }
.tema-poga svg, .izv-poga svg { width: 18px; height: 18px; display: block; }
.tema-poga .s { display: none; } html.gaiss .tema-poga .s { display: block; } html.gaiss .tema-poga .m { display: none; }
.izv-poga { display: none; }
.izv-fons { display: none; }

/* ----- apakšējā josla (tikai telefonā) ----- */
.st-key-tabbar { display: none !important; }

/* ===== Planšete un telefons: josla – zīmols, motīva poga, ☰; saites – izvēlnes lapā ===== */
@media (max-width: 1240px) {
  .st-key-topbar { gap: .6rem !important; }
  .zim .ripa { width: 38px; height: 32px; } .zim .t2 { font-size: 17px; }
  .izv-poga { display: inline-grid; }
  .st-key-navlinks { display: none !important; }
  .st-key-topbar.izv-atv .st-key-navlinks, .st-key-topbar:has(.izv-poga:focus) .st-key-navlinks, .st-key-topbar .st-key-navlinks:focus-within {
    display: grid !important; grid-template-columns: repeat(6, minmax(0, 1fr)); align-content: start; gap: 8px !important;
    position: fixed !important; z-index: 1003; top: calc(var(--nav-h) + 8px); right: 12px; width: min(440px, calc(100vw - 24px)) !important;
    max-height: calc(100vh - var(--nav-h) - 20px); overflow-y: auto !important; overscroll-behavior: contain; padding: 16px !important;
    background: var(--nav-izv-fons); -webkit-backdrop-filter: blur(22px); backdrop-filter: blur(22px);
    border: 1px solid var(--nav-mala); border-radius: 20px; box-shadow: var(--nav-ena); }
  .st-key-topbar.izv-atv .izv-fons { display: block; position: fixed; inset: 0; z-index: 1002; background: var(--nav-fons-aizsegs); }
  .st-key-navlinks > div { grid-column: span 3; width: auto !important; }
  .st-key-navlinks > div:has(.izv-galva), .st-key-navlinks > div:has(.izv-atj), .st-key-navlinks > div:has(> [class*="st-key-navg-"]) { grid-column: 1 / -1; }
  .st-key-navlinks > div:has(.izv-galva), .st-key-navlinks > div:has(.izv-atj) { display: block !important; }
  .izv-galva { display: flex; align-items: center; justify-content: space-between; padding: 2px 2px 6px; }
  .izv-galva b { font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif; font-size: 22px; font-weight: 800; letter-spacing: -.02em; color: var(--nav-t-akt); }
  .izv-x { width: 38px; height: 38px; display: grid; place-items: center; border-radius: 11px; border: 1px solid var(--nav-mala); background: var(--nav-cips);
    color: var(--nav-t); cursor: pointer; font-size: 22px; line-height: 1; }
  .izv-atj { display: flex; justify-content: flex-start; padding-top: 4px; }
  .nav-title { display: none !important; }
  [class*="st-key-navg-"] { position: static; }
  .st-key-navlinks [class*="st-key-navi-"], .st-key-navlinks [class*="st-key-navg-"][class*="-rr"] [class*="st-key-navi-"] {
    display: grid !important; position: static !important; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 8px !important;
    width: auto !important; max-width: 100% !important; min-width: 0; padding: 0 !important; background: none; border: 0; box-shadow: none; -webkit-backdrop-filter: none; backdrop-filter: none; }
  .st-key-navlinks [class*="st-key-navi-"][class*="-2k"] { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  [class*="st-key-navi-"]::before { display: none; }
  .izv-gr { padding: 10px 2px 0; }
  /* flīzes: pa visu šūnas platumu */
  .st-key-navlinks [data-testid="stLayoutWrapper"], .st-key-navlinks [data-testid="stVerticalBlock"], .st-key-navlinks [data-testid="stElementContainer"],
  .st-key-navlinks [data-testid="stPageLink"], .st-key-navlinks [data-testid="stPageLink"] > div { width: 100% !important; max-width: 100% !important; }
  .st-key-navlinks a[data-testid="stPageLink-NavLink"] { width: 100% !important; margin: 0 !important; box-sizing: border-box; }
  .st-key-navlinks [class*="st-key-navs-"] a[data-testid="stPageLink-NavLink"], .st-key-navlinks [class*="st-key-navp-"] a[data-testid="stPageLink-NavLink"] {
    display: flex !important; align-items: center; gap: 12px; min-height: 54px; padding: 10px 12px !important; border-radius: 14px !important;
    background: var(--nav-flise) !important; border: 1px solid var(--nav-mala); color: var(--nav-t-akt) !important; box-shadow: none; }
  .st-key-navlinks [class*="st-key-navs-"] a[data-testid="stPageLink-NavLink"]::before, .st-key-navlinks [class*="st-key-navp-"] a[data-testid="stPageLink-NavLink"]::before {
    width: 34px; height: 34px; border-radius: 10px; background: var(--nav-ik-fons); -webkit-mask: none; mask: none; flex: 0 0 34px; }
  .st-key-navlinks [class*="st-key-navs-"] a[data-testid="stPageLink-NavLink"]::after, .st-key-navlinks [class*="st-key-navp-"] a[data-testid="stPageLink-NavLink"]::after,
  .st-key-navlinks [class*="st-key-navs-"][class*="-akt"] a[data-testid="stPageLink-NavLink"]::after {
    content: ""; position: absolute; left: 20px; top: 50%; bottom: auto; right: auto; width: 18px; height: 18px; transform: translateY(-50%); border-radius: 0;
    background: var(--nav-ik); box-shadow: none; -webkit-mask: var(--ik) center / contain no-repeat; mask: var(--ik) center / contain no-repeat; }
  .st-key-navlinks a[data-testid="stPageLink-NavLink"] p { font-size: 14.5px !important; font-weight: 700 !important; white-space: normal !important; }
  .st-key-navlinks [class*="st-key-navp-"] a[data-testid="stPageLink-NavLink"] p::after { display: none; }
  .st-key-navlinks [class*="st-key-navs-"][class*="-akt"] a[data-testid="stPageLink-NavLink"],
  .st-key-navlinks [class*="st-key-navp-"][class*="-akt"] a[data-testid="stPageLink-NavLink"] { background: var(--nav-akt-fons) !important; border-color: var(--nav-akt-loks); }
  /* statistika: 3 kolonnas, ikona virs nosaukuma */
  .st-key-navlinks [class*="st-key-navi-"][class*="-2k"] a[data-testid="stPageLink-NavLink"] { flex-direction: column; justify-content: center; gap: 6px;
    min-height: 78px; padding: 10px 4px !important; text-align: center; }
  .st-key-navlinks [class*="st-key-navi-"][class*="-2k"] a[data-testid="stPageLink-NavLink"]::before { width: 0; height: 22px; flex: 0 0 22px; background: none; }
  .st-key-navlinks [class*="st-key-navi-"][class*="-2k"] a[data-testid="stPageLink-NavLink"]::after { left: 50%; top: 12px; transform: translateX(-50%); width: 20px; height: 20px; }
  .st-key-navlinks [class*="st-key-navi-"][class*="-2k"] a[data-testid="stPageLink-NavLink"] p { font-size: 12.5px !important; line-height: 1.2 !important; text-align: center; }
  /* filtrs pēc apakšējās joslas pogas (Komandas / Statistika / Citas) */
  .st-key-topbar[data-izv="t"] .st-key-navlinks > div:has(> :is([class*="st-key-navs-"], [class*="st-key-navg-"]):not([class*="-ft"])),
  .st-key-topbar[data-izv="s"] .st-key-navlinks > div:has(> :is([class*="st-key-navs-"], [class*="st-key-navg-"]):not([class*="-fs"])),
  .st-key-topbar[data-izv="m"] .st-key-navlinks > div:has(> :is([class*="st-key-navs-"], [class*="st-key-navg-"]):not([class*="-fm"])) { display: none !important; }
}
@media (min-width: 1241px) and (max-width: 1479px) {        /* šaurāks dators: saites kompaktākas, lai visa josla ietilpst */
  .st-key-topbar { gap: 1rem !important; }
  .st-key-navlinks [class*="st-key-navs-"] a[data-testid="stPageLink-NavLink"], .nav-title { padding: 9px 8px !important; gap: 6px; }
  .st-key-navlinks [class*="st-key-navs-"] a[data-testid="stPageLink-NavLink"] p, .nav-title span { font-size: 13.5px !important; } }
@media (min-width: 1241px) and (max-width: 1399px) { .st-key-navlab .cips-t { display: none; } .st-key-navlab .cips { padding: 6px 9px; } }
@media (max-width: 640px) { .st-key-navlab .cips { display: none; } }

/* ===== Telefons: izvēlne kā apakšējā lapa, apakšējā josla ar 5 pogām ===== */
@media (max-width: 768px) {
  .stApp .stMainBlockContainer, .stApp [data-testid="stMainBlockContainer"] { padding-bottom: calc(6.5rem + env(safe-area-inset-bottom, 0px)) !important; }
  .st-key-topbar.izv-atv .st-key-navlinks, .st-key-topbar:has(.izv-poga:focus) .st-key-navlinks, .st-key-topbar .st-key-navlinks:focus-within {
    top: auto; bottom: 0; left: 0; right: 0; width: auto !important; max-height: 86vh; border-radius: 22px 22px 0 0; border-bottom: 0;
    padding: 10px 16px calc(18px + env(safe-area-inset-bottom, 0px)) !important; }
  .st-key-navlinks > div:has(.izv-galva)::before { content: ""; display: block; width: 40px; height: 4px; border-radius: 4px; margin: 0 auto 10px;
    background: var(--nav-mala); }
  .st-key-tabbar { display: grid !important; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 0 !important; position: fixed !important; z-index: 1001;
    left: 10px; right: 10px; bottom: calc(10px + env(safe-area-inset-bottom, 0px)); height: 64px; width: auto !important; padding: 0 4px !important;
    background: var(--nav-izv-fons); -webkit-backdrop-filter: blur(20px); backdrop-filter: blur(20px); border: 1px solid var(--nav-mala); border-radius: 20px;
    box-shadow: var(--nav-ena); }
  .st-key-tabbar > div, .st-key-tabbar > div > div, .st-key-tabbar [data-testid="stElementContainer"], .st-key-tabbar [data-testid="stPageLink"],
  .st-key-tabbar [data-testid="stPageLink"] > div, .st-key-tabbar [data-testid="stMarkdown"], .st-key-tabbar [data-testid="stMarkdownContainer"] {
    height: 100% !important; width: 100% !important; min-width: 0; margin: 0 !important; }
  .st-key-tabbar a[data-testid="stPageLink-NavLink"], .tbg { position: relative; display: flex !important; flex-direction: column; align-items: center; justify-content: center;
    gap: 4px; height: 62px !important; margin: 0 !important; padding: 0 !important; border-radius: 14px !important; background: transparent !important; color: var(--nav-t) !important; cursor: pointer;
    -webkit-tap-highlight-color: transparent; }
  .st-key-tabbar a[data-testid="stPageLink-NavLink"]::before, .tbg i { content: ""; display: block; width: 22px; height: 22px; flex: 0 0 22px; background: currentColor;
    -webkit-mask: var(--ik) center / contain no-repeat; mask: var(--ik) center / contain no-repeat; }
  .st-key-tabbar a[data-testid="stPageLink-NavLink"] p, .tbg span { font-size: 10.5px !important; font-weight: 600 !important; line-height: 1 !important;
    color: inherit !important; white-space: nowrap; margin: 0; }
  .st-key-tabbar [class*="-akt"] a[data-testid="stPageLink-NavLink"], .tbg.akt { color: var(--nav-t-akt) !important; }
  .st-key-tabbar [class*="-akt"] a[data-testid="stPageLink-NavLink"]::before, .tbg.akt i { background: var(--nav-akc); }
  .st-key-tabbar [class*="-akt"] a[data-testid="stPageLink-NavLink"]::after, .tbg.akt::after { content: ""; position: absolute; top: -1px; left: 50%; width: 26px; height: 3px;
    margin-left: -13px; border-radius: 0 0 3px 3px; background: var(--nav-akc); box-shadow: 0 0 10px var(--nav-akc); }
}
</style>"""


def atjaunosanas_laiki():
    """(pēdējā veiksmīgā datu atjaunošana, nākamā plānotā) Rīgas laikā; pēdējā = None, ja faila nav vai tas nav nolasāms."""
    lv = lambda t: t.astimezone(da.LV_TZ)                                                       # noqa: E731
    tagad = datetime.datetime.now(datetime.timezone.utc)
    atjaun = None                                       # tikai no veiksmīgas NHL Daily Update palaišanas (nhl_dati.py raksta šo failu)
    c = da.DATU_MAPE / "pedeja_atjaunosana.json"
    if c.exists():
        try:
            import json as _json
            atjaun = lv(pd.Timestamp(_json.loads(c.read_text(encoding="utf-8"))["utc"]).to_pydatetime())
        except Exception:
            atjaun = None
    kandidati = []                                     # nākamie ieplānotie laiki šodien un rīt (abi grafiki), agrākais pēc tagad
    for d_ in (0, 1):
        for h, m in DATU_ATJAUNINASANA_LV:
            kandidati.append((lv(tagad) + timedelta(days=d_)).replace(hour=h, minute=m, second=0, microsecond=0))
        for h, m in DATU_ATJAUNINASANA_UTC:
            kandidati.append(lv((tagad + timedelta(days=d_)).replace(hour=h, minute=m, second=0, microsecond=0)))
    nak = min(k for k in kandidati if k > lv(tagad))
    return atjaun, nak


def _atjaunots_html(ar_nakamo=False):
    """Čips "Atjaunots 08:40" (zaļais punkts pulsē); vecākam datumam – ar datumu. ar_nakamo – izvēlnes lapai pievieno nākamo laiku."""
    try:
        atjaun, nak = atjaunosanas_laiki()
    except Exception:
        return ""
    if atjaun is None:
        return ""
    sodien = atjaun.date() == datetime.datetime.now(da.LV_TZ).date()
    laiks = atjaun.strftime("%H:%M") if sodien else i18n.datums(atjaun, "%d.%m. %H:%M")
    nak_t = nak.strftime("%H:%M") if nak.date() == datetime.datetime.now(da.LV_TZ).date() else i18n.datums(nak, "%d.%m. %H:%M")
    virsr = _html.escape(T("Dati atjaunoti {} · nākamā atjaunošana {}", i18n.datums(atjaun, "%d.%m. %H:%M"), i18n.datums(nak, "%d.%m. %H:%M")), quote=True)
    teksts = T("Atjaunots {} · nākamā {}", laiks, nak_t) if ar_nakamo else T("Atjaunots {}", laiks)
    return f'<span class="cips" title="{virsr}"><i class="dot"></i><span class="cips-t">{_html.escape(teksts)}</span></span>'


def _nav_ikonu_css(struktura):
    """Katras saites ikona (--ik) un apraksts izkrītošajā izvēlnē pēc konteinera atslēgas."""
    r = []
    for i, (tips, nosaukums, saraksts) in enumerate(struktura):
        if tips == "grupa":
            r.append(f'[class*="st-key-navg-{i}-"] {{ --ik: {_ik_url(NAV_GRUPU_IK.get(nosaukums, "_statistika"))}; }}')
            for j, (rec, _p) in enumerate(saraksts):
                url = rec[2]
                if url in NAV_IK:
                    r.append(f'[class*="st-key-navp-{i}-{j}"] {{ --ik: {_ik_url(url)}; }}')
                if url in NAV_APRAKSTI:
                    r.append(f'[class*="st-key-navp-{i}-{j}"] a[data-testid="stPageLink-NavLink"] p::after {{ content: "{_css_teksts(T(NAV_APRAKSTI[url]))}"; }}')
        else:
            url = saraksts[0][0][2]
            if url in NAV_IK:
                r.append(f'[class*="st-key-navs-{i}-"] {{ --ik: {_ik_url(url)}; }}')
    r.append(f'[class*="st-key-tbl-h0"] {{ --ik: {_ik_url("hot-players")}; }} [class*="st-key-tbl-h1"] {{ --ik: {_ik_url("predictions")}; }}')
    r.append(f'.tbg[data-izv="t"] {{ --ik: {_ik_url("_komandas")}; }} .tbg[data-izv="s"] {{ --ik: {_ik_url("_statistika")}; }} '
             f'.tbg[data-izv="m"] {{ --ik: {_ik_url("_citas")}; }}')
    return "<style>\n" + "\n".join(r) + "\n</style>"


IZV_POGA_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg>'


def augseja_josla(aktiva):
    """Fiksēta josla augšā: zīmols, saites (grupām – izkrītošā izvēlne), čips "Atjaunots", motīva poga (to ievieto skripts), ☰;
    telefonā arī apakšējā josla. Visas saites ir st.page_link (pāreja starp lapām bez lapas pārlādes)."""
    pedejais = len(STRUKTURA) - 1
    st.markdown(NAV_CSS.replace("__CHEV__", _ik_url("_chev")) + "\n" + _nav_ikonu_css(STRUKTURA) + "\n" + DIZAINS_CSS + "\n" + PROGN_CSS + "\n" + DIZAINS3_CSS + "\n" + DIZAINS4_CSS, unsafe_allow_html=True)
    apakssadala = {}                                  # apakšējās joslas poga → vai aktīvā lapa pieder tai
    with st.container(key="topbar"):
        with st.container(key="brand"):
            st.markdown(f'<div class="zim">{RIPA_SVG}<div><span class="t1">ICE MATH</span><span class="t2">NHL <em>stats</em></span></div></div>',
                        unsafe_allow_html=True)
            st.page_link(ZIMOLA_LAPA or VISAS_LAPAS[0], label="Fakti")
        with st.container(key="navlinks"):            # datorā – saišu rinda; planšetē / telefonā – izvēlnes lapa (☰)
            st.markdown('<div class="izv-galva"><b>Izvēlne</b><span class="izv-x" role="button" aria-label="Aizvērt">×</span></div>',
                        unsafe_allow_html=True)
            for i, (tips, nosaukums, saraksts) in enumerate(STRUKTURA):
                fx = NAV_APAKSA.get(nosaukums, "m")
                if tips == "lapa":
                    akt = saraksts[0][1].title == aktiva.title
                    apakssadala[fx] = apakssadala.get(fx, False) or akt
                    with st.container(key=f"navs-{i}-f{fx}" + ("-akt" if akt else "")):
                        st.page_link(saraksts[0][1], label=nosaukums)
                    continue
                aktivs = any(p.title == aktiva.title for _, p in saraksts)
                apakssadala[fx] = apakssadala.get(fx, False) or aktivs
                with st.container(key=f"navg-{i}-f{fx}" + ("-rr" if i == pedejais else "")):      # -rr: izvēlne līdzināta pie labās malas
                    st.markdown(f'<div class="nav-title{" aktivs" if aktivs else ""}" tabindex="0"><i class="nav-ik"></i>'
                                f'<span>{NAV_ISIE.get(nosaukums, nosaukums)}</span><i class="nav-chev"></i></div>', unsafe_allow_html=True)
                    with st.container(key=f"navi-{i}" + ("-2k" if len(saraksts) > 4 else "")):
                        st.markdown(f'<div class="izv-gr">{nosaukums}</div>', unsafe_allow_html=True)
                        for j, (rec, p) in enumerate(saraksts):
                            with st.container(key=f"navp-{i}-{j}" + ("-akt" if p.title == aktiva.title else "")):
                                st.page_link(p, label=rec[1])
            st.markdown(f'<div class="izv-atj">{_atjaunots_html(True)}</div>', unsafe_allow_html=True)
        with st.container(key="navlab"):
            st.markdown(f'<div class="nav-lab">{_atjaunots_html()}{MEKL_POGA_HTML}<span class="tema-vieta"></span>'
                        f'<span class="izv-poga" tabindex="0" role="button" aria-label="Izvēlne" aria-expanded="false">{IZV_POGA_SVG}</span>'
                        f'<div class="izv-fons"></div></div>', unsafe_allow_html=True)
        with st.container(key="tabbar"):              # telefonā: apakšējā josla
            lapas_h = [s[0][1] for t, n, s in STRUKTURA if t == "lapa" and NAV_APAKSA.get(n) == "h"]
            for k, (p, nos) in enumerate(zip(lapas_h, ("Karstie", "Prognozes"))):
                with st.container(key=f"tbl-h{k}" + ("-akt" if p.title == aktiva.title else "")):
                    st.page_link(p, label=nos)
            for fx, nos in (("t", "Komandas"), ("s", "Statistika"), ("m", "Citas")):
                with st.container(key=f"tbg-{fx}"):
                    st.markdown(f'<div class="tbg{" akt" if apakssadala.get(fx) else ""}" data-izv="{fx}" tabindex="0" role="button">'
                                f'<i></i><span>{nos}</span></div>', unsafe_allow_html=True)
        meklesana_josla()                             # kopš v1.1.67: meklētāja dati + slēptais lauks pārejām


IZVELNES_SKRIPTS = """
<script>
(function () {
  var w = window.parent, d = w.document;
  try { d.documentElement.lang = '__VALODA__'; } catch (e) {}     // lietotne tikai angliski (kopš 11.12.2026)
  function josla() { return d.querySelector('.st-key-topbar'); }
  // Streamlit var pārbūvēt šo kadru (piem., mainoties elementu secībai lapā). Iepriekšējā kadra klausītāji tiek noņemti, un katrs jauns kadrs
  // reģistrē savus; tāpēc izvēlnes nepaliek "iestrēgušas" (agrāk vecais kadrs bija likvidēts, bet tā iestatītais stāvoklis palika).
  var vecais = w.__nhlIzv;
  if (vecais) { try { vecais.reg.forEach(function (n) { d.removeEventListener(n[0], n[1], true); }); } catch (e) {} }
  // ---- izvēlnes lapa (planšete / telefons): ☰ atver visas sadaļas; apakšējās joslas pogas – tikai savas grupas (data-izv) ----
  function izvAizvert() {
    var b = josla(); if (!b) return;
    b.classList.remove('izv-atv'); b.removeAttribute('data-izv');
    var p = b.querySelector('.izv-poga'); if (p) p.setAttribute('aria-expanded', 'false');
  }
  function izvAtvert(f) {
    var b = josla(); if (!b) return;
    b.classList.remove('nav-aizvert');                // pēc pārejas no izvēlnes (telefonā) – visas grupas atkal redzamas
    b.classList.add('izv-atv'); if (f) b.setAttribute('data-izv', f); else b.removeAttribute('data-izv');
    var p = b.querySelector('.izv-poga'); if (p) p.setAttribute('aria-expanded', 'true');
    var l = b.querySelector('.st-key-navlinks'); if (l) l.scrollTop = 0;
  }
  function nonemtFokusu() { if (d.activeElement && d.activeElement.blur) d.activeElement.blur(); }
  function klik(e) {                      // nospiežot saiti joslā: aizver izvēlni un noņem fokusu
    var t = e.target, b = josla();
    if (!b || !t || !t.closest) return;
    var p = t.closest('.st-key-topbar .izv-poga, .st-key-topbar .tbg');
    if (p) {
      e.preventDefault();
      var f = p.getAttribute('data-izv') || '';
      if (b.classList.contains('izv-atv') && (b.getAttribute('data-izv') || '') === f) izvAizvert(); else izvAtvert(f);
      nonemtFokusu(); return;
    }
    if (t.closest('.st-key-topbar .izv-x, .st-key-topbar .izv-fons')) { e.preventDefault(); izvAizvert(); nonemtFokusu(); return; }
    var a = t.closest('.st-key-topbar a');
    if (!a) return;
    b.classList.add('nav-aizvert'); izvAizvert();
    nonemtFokusu();
  }
  function taustins(e) { if (e.key === 'Escape') { var b = josla(); if (b && b.classList.contains('izv-atv')) { izvAizvert(); nonemtFokusu(); } } }
  function atvert(e) {                    // atkal ļauj atvērt, kad lietotājs uzved peli vai pieskaras grupas nosaukumam
    var t = e.target.closest && e.target.closest('.nav-title');
    var b = josla();
    if (t && b) b.classList.remove('nav-aizvert');
  }
  var raf = 0;
  function tbTop() {                      // tabulu virsraksti pielīp zem augšējās joslas, ja tā ir pielipusi ekrāna augšā
    raf = 0; var b = josla(), v = 0;
    if (b) { var r = b.getBoundingClientRect(), ps = w.getComputedStyle(b).position; if ((ps === 'sticky' || ps === 'fixed') && r.top >= -1 && r.top < 40 && r.bottom > 0) v = Math.round(r.bottom + 6); }
    d.documentElement.style.setProperty('--tb-top', v + 'px');
  }
  function tbDer() {                      // tabula ietilpst platumā (datorā) → klase "der": bez iekšējā lodziņa, virsraksts pielīp zem joslas
    var der_ok = w.matchMedia('(hover: hover) and (min-width: 901px)').matches;
    d.querySelectorAll('.tb-wrap').forEach(function (wr) {
      var t = wr.querySelector('table'); if (!t) return;
      var der = der_ok && t.scrollWidth <= wr.clientWidth + 2;
      if (wr.classList.contains('der') !== der) wr.classList.toggle('der', der);
      tbVel(wr);
    });
  }
  function plan() { if (!raf) raf = w.requestAnimationFrame(function () { tbTop(); tbDer(); }); }
  function tbIzv(e) {                     // tabula ar detaļām (tb-izv): klikšķis rindai atver / aizver zem tās esošo detaļu rindu
    var t = e.target; if (!t || !t.closest || t.closest('a, .bubble')) return;
    var tr = t.closest('table.tb-izv > tbody > tr'); if (!tr || tr.classList.contains('tb-det')) return;
    var nx = tr.nextElementSibling; if (!nx || !nx.classList.contains('tb-det')) return;
    var bija = tr.classList.contains('tb-atv'), y0 = tr.getBoundingClientRect().top;
    tr.parentElement.querySelectorAll('tr.tb-atv').forEach(function (x) { x.classList.remove('tb-atv'); });     // vienlaikus – tikai viena
    if (!bija) tr.classList.add('tb-atv');
    var dy = tr.getBoundingClientRect().top - y0;                // aizvērtā rinda bija augstāk – rinda neaizlec prom no pirksta
    if (Math.abs(dy) > 1) { var sc = tr.closest('.tb-wrap'), m = d.querySelector('[data-testid="stMain"]');
      if (sc && sc.scrollHeight > sc.clientHeight + 2 && getComputedStyle(sc).overflowY !== 'visible') { var s0 = sc.scrollTop; sc.scrollTop += dy; dy -= sc.scrollTop - s0; }
      if (Math.abs(dy) > 1 && m) m.scrollTop += dy; }
  }
  function kalCmp(e) {                    // kopš v1.1.65: Kalendāra laiks → salīdzinājums tajā pašā cilnē (nospiež slēpto pogu, bez pārlādes)
    var t = e.target; if (!t || !t.closest || e.button || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
    var a = t.closest('a.kal-cmp[data-kal]'); if (!a) return;
    var bt = d.querySelector('.st-key-kals_' + a.getAttribute('data-kal') + ' button'); if (!bt) return;     // nav pogas → jaunā cilnē
    e.preventDefault(); e.stopPropagation();
    a.classList.add('kal-gaida'); bt.click();
  }
  // ---- Results (kopš v1.1.66): vienlaikus atvērtas tikai vienas detaļas; React pārizmanto kartītes (citā dienā tajā pašā vietā
  // paliktu atvērta cita spēle), tāpēc atvērta drīkst būt tikai lietotāja tikko atvērtā (id) vai servera atvērtā (data-fok) ----
  function rzMaina(e) {
    var t = e.target; if (!t || !t.classList || !t.classList.contains('rzb-tg')) return;
    if (t.checked) { w.__rzAtv = t.id; d.querySelectorAll('input.rzb-tg:checked').forEach(function (x) { if (x !== t) x.checked = false; }); }
    else if (w.__rzAtv === t.id) w.__rzAtv = null;
  }
  function rzSinh() {
    d.querySelectorAll('input.rzb-tg:checked').forEach(function (x) {
      if (x.id !== w.__rzAtv && !x.hasAttribute('data-fok')) x.checked = false;
    });
  }
  // ---- tabulas telefonā (kopš v1.1.66): pa labi ir vēl kolonnas → ēna labajā malā (klase tb-vel) + vienreiz "pavelc" ----
  var tel = function () { return w.matchMedia('(max-width: 900px), (hover: none)').matches; };
  var mazakKust = function () { return w.matchMedia('(prefers-reduced-motion: reduce)').matches; };
  function tbVel(wr) {
    var vel = !wr.classList.contains('der') && wr.scrollWidth > wr.clientWidth + 4 && wr.scrollLeft + wr.clientWidth < wr.scrollWidth - 4;
    if (wr.classList.contains('tb-vel') !== vel) wr.classList.toggle('tb-vel', vel);
  }
  function pavelc(wr) {
    if (wr.getAttribute('data-pav') || !tel() || mazakKust() || wr.scrollLeft > 0 || wr.scrollWidth <= wr.clientWidth + 4) return;
    wr.setAttribute('data-pav', '1');
    var t0 = 0, A = Math.min(56, wr.scrollWidth - wr.clientWidth), T = 900;
    function solis(ts) {
      if (!t0) t0 = ts;
      var k = Math.min(1, (ts - t0) / T);
      if (wr.__pirksts) return;                                    // lietotājs pieskārās – animāciju pārtrauc
      wr.scrollLeft = Math.round(A * Math.sin(Math.PI * k));
      if (k < 1) w.requestAnimationFrame(solis); else wr.scrollLeft = 0;
    }
    w.setTimeout(function () { w.requestAnimationFrame(solis); }, 350);
  }
  var io = w.IntersectionObserver ? new w.IntersectionObserver(function (ee) {
    ee.forEach(function (x) { if (x.isIntersecting && x.intersectionRatio >= 0.6) { pavelc(x.target); io.unobserve(x.target); } });
  }, { threshold: [0.6] }) : null;
  function tbSkats() {
    d.querySelectorAll('.tb-wrap').forEach(function (wr) {
      tbVel(wr);
      if (io && !wr.__nov) { wr.__nov = 1; io.observe(wr); }
    });
  }
  // ---- pielīpošās kolonnas (c0, c1) telefonā: vilkšana ritina LAPU (nevis tabulu); pa labi – tabulu, kā līdz šim ----
  var vilk = null, inerc = 0;
  function lapa() { return d.querySelector('[data-testid="stMain"]'); }
  function pirkstsSak(e) {
    var t = e.target, wr = t && t.closest && t.closest('.tb-wrap'); if (wr) wr.__pirksts = 1;
    if (!tel() || !wr || wr.classList.contains('der') || e.touches.length !== 1) { vilk = null; return; }
    if (!t.closest('.tb td.c0, .tb td.c1, .tb th.c0, .tb th.c1') || t.closest('button, input, .bubble')) { vilk = null; return; }
    if (inerc) { w.cancelAnimationFrame(inerc); inerc = 0; }
    vilk = { y: e.touches[0].clientY, x: e.touches[0].clientX, t: Date.now(), v: 0, kust: false };
  }
  function pirkstsKust(e) {
    if (!vilk || e.touches.length !== 1) return;
    var y = e.touches[0].clientY, dy = vilk.y - y, now = Date.now(), m = lapa();
    if (!vilk.kust && Math.abs(dy) < 4 && Math.abs(e.touches[0].clientX - vilk.x) < 4) return;
    vilk.kust = true;
    if (e.cancelable) e.preventDefault();
    if (m) m.scrollTop += dy;
    var dt = Math.max(1, now - vilk.t); vilk.v = 0.8 * (dy / dt) + 0.2 * vilk.v;
    vilk.y = y; vilk.t = now;
  }
  function pirkstsBeig(e) {
    var t = e.target, wr = t && t.closest && t.closest('.tb-wrap'); if (wr) wr.__pirksts = 0;
    if (!vilk) return;
    var v = vilk.kust ? vilk.v : 0, m = lapa(), pr = 0; vilk = null;
    if (!m || Math.abs(v) < 0.05) return;
    function ruls(ts) {                                            // inerce kā parastai ritināšanai
      if (!pr) pr = ts; var dt = ts - pr; pr = ts;
      m.scrollTop += v * dt; v *= Math.pow(0.95, dt / 16);
      inerc = Math.abs(v) > 0.02 ? w.requestAnimationFrame(ruls) : 0;
    }
    inerc = w.requestAnimationFrame(ruls);
  }
  if (vecais && vecais.mo) { try { vecais.mo.disconnect(); } catch (e) {} }
  if (vecais && vecais.tch) { try { vecais.tch.forEach(function (n) { d.removeEventListener(n[0], n[1], { capture: true }); }); } catch (e) {} }
  var mraf = 0;
  var mo = new w.MutationObserver(function () { if (!mraf) mraf = w.requestAnimationFrame(function () { mraf = 0; rzSinh(); tbSkats(); }); });
  mo.observe(d.body, { childList: true, subtree: true, attributes: true, attributeFilter: ['id', 'class'] });
  var tch = [['touchstart', pirkstsSak, { capture: true, passive: true }], ['touchmove', pirkstsKust, { capture: true, passive: false }],
             ['touchend', pirkstsBeig, { capture: true, passive: true }], ['touchcancel', pirkstsBeig, { capture: true, passive: true }]];
  tch.forEach(function (n) { d.addEventListener(n[0], n[1], n[2]); });
  // ---- meklētājs un pārejas uz profiliem (kopš v1.1.67) ----
  // navIet("p:8478402") ieraksta vērtību slēptajā Streamlit laukā (mekl_cel) → Python pāriet uz lapu tajā pašā cilnē bez pārlādes.
  function navIet(k) {
    var inp = d.querySelector('.st-key-mekl_cel input'); if (!inp) return false;
    var setter = Object.getOwnPropertyDescriptor(w.HTMLInputElement.prototype, 'value').set;
    setter.call(inp, k + '|' + Date.now());
    inp.dispatchEvent(new w.Event('input', { bubbles: true }));
    inp.dispatchEvent(new w.KeyboardEvent('keydown', { key: 'Enter', code: 'Enter', keyCode: 13, which: 13, bubbles: true }));
    return true;
  }
  function navKlik(e) {
    var t = e.target; if (!t || !t.closest || e.button || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
    var a = t.closest('a.nav-a[data-nav]'); if (!a) return;
    if (navIet(a.getAttribute('data-nav'))) { e.preventDefault(); e.stopPropagation(); a.classList.add('kal-gaida'); }
  }
  var MEKL_VEIDI = { p: 'Player', g: 'Goalie', r: 'Referee', t: 'Team' };
  function norm(s) { return String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase(); }
  function meklSar() {
    var D = w.__nhlMekl; if (!D || !D.i) return [];
    if (!D._n) D.i.forEach(function (it) { it._n = norm(it[2]); it._w = it._n.split(/[\\s\\-'’.]+/); it._k = norm(it[1]); });
    D._n = 1; return D.i;
  }
  function meklAtrast(q) {
    q = norm(q).trim(); if (!q) return [];
    var tok = q.split(/\\s+/), out = [];
    meklSar().forEach(function (it) {
      var sc = 0;
      for (var i = 0; i < tok.length; i++) {
        var tk = tok[i], best = 0;
        for (var j = 0; j < it._w.length; j++) if (it._w[j].indexOf(tk) === 0) { best = 3; break; }
        if (!best && it._n.indexOf(tk) >= 0) best = 1;
        if (!best && it[0] === 't' && it._k.indexOf(tk) === 0) best = 3;
        if (!best) return;
        sc += best;
      }
      if (it._n.indexOf(q) === 0) sc += 4;
      if (it[0] === 't' && it._k === q) sc += 6;
      out.push([sc, it]);
    });
    out.sort(function (a, b) { return b[0] - a[0] || b[1][5] - a[1][5]; });
    return out.slice(0, 8).map(function (x) { return x[1]; });
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function meklEl() { return d.querySelector('.st-key-topbar .mekl'); }
  function meklZimet() {
    var m = meklEl(); if (!m) return;
    var inp = m.querySelector('.mekl-in'), sar = m.querySelector('.mekl-sar'), q = inp.value;
    var rez = meklAtrast(q), D = w.__nhlMekl || { l: {} };
    m.__rez = rez; m.__iz = rez.length ? 0 : -1;
    if (!q.trim()) { sar.innerHTML = '<div class="mekl-tuks">Type a name – players, goalies, referees or teams</div>'; return; }
    if (!rez.length) { sar.innerHTML = '<div class="mekl-tuks">Nothing found for “' + esc(q) + '”</div>'; return; }
    sar.innerHTML = rez.map(function (it, i) {
      var lg = it[4] && D.l[it[4]] ? '<img src="' + esc(D.l[it[4]]) + '" alt="">' : '<span class="mekl-ti">R</span>';
      return '<div class="mekl-it' + (i === 0 ? ' iz' : '') + '" role="option" data-k="' + esc(it[0] + ':' + it[1]) + '">' + lg +
             '<span class="mekl-n"><b>' + esc(it[2]) + '</b><small>' + esc(it[3]) + '</small></span><em class="v-' + it[0] + '">' +
             MEKL_VEIDI[it[0]] + '</em></div>';
    }).join('');
  }
  function meklAtvert() {
    var m = meklEl(); if (!m) return;
    var p = m.querySelector('.mekl-poga'), r = p.getBoundingClientRect(), W = w.innerWidth;
    m.style.setProperty('--mekl-r', Math.max(10, W - r.right) + 'px');            // lodziņš zem joslas, labā mala pie lupas
    m.classList.add('atv'); izvAizvert();
    var inp = m.querySelector('.mekl-in'); meklZimet();
    w.setTimeout(function () { try { inp.focus(); inp.select(); } catch (e) {} }, 30);
  }
  function meklAizvert() { var m = meklEl(); if (m && m.classList.contains('atv')) { m.classList.remove('atv'); var i = m.querySelector('.mekl-in'); if (i) i.blur(); } }
  function meklIet(k) { meklAizvert(); var m = meklEl(); if (m) { m.querySelector('.mekl-in').value = ''; } navIet(k); }
  function meklKlik(e) {
    var t = e.target; if (!t || !t.closest) return;
    var m = meklEl(); if (!m) return;
    if (t.closest('.mekl-poga')) { e.preventDefault(); if (m.classList.contains('atv')) meklAizvert(); else meklAtvert(); return; }
    if (t.closest('.mekl-x')) { e.preventDefault(); meklAizvert(); return; }
    var it = t.closest('.mekl-it'); if (it) { e.preventDefault(); meklIet(it.getAttribute('data-k')); return; }
    if (m.classList.contains('atv') && !t.closest('.mekl')) meklAizvert();
  }
  function meklIevade(e) { if (e.target && e.target.classList && e.target.classList.contains('mekl-in')) meklZimet(); }
  function meklTaust(e) {
    var t = e.target;
    if ((e.key === 'Enter' || e.key === ' ') && t && t.classList && t.classList.contains('mekl-poga')) { e.preventDefault(); meklAtvert(); return; }
    if (e.key === '/' && !(t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.isContentEditable))) { e.preventDefault(); meklAtvert(); return; }
    if (!t || !t.classList || !t.classList.contains('mekl-in')) return;
    var m = meklEl(), rez = (m && m.__rez) || [], its = m ? m.querySelectorAll('.mekl-it') : [];
    if (e.key === 'Escape') { e.preventDefault(); meklAizvert(); return; }
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault(); if (!rez.length) return;
      m.__iz = (m.__iz + (e.key === 'ArrowDown' ? 1 : -1) + rez.length) % rez.length;
      its.forEach(function (x, i) { x.classList.toggle('iz', i === m.__iz); });
      if (its[m.__iz] && its[m.__iz].scrollIntoView) its[m.__iz].scrollIntoView({ block: 'nearest' });
      return;
    }
    if (e.key === 'Enter') { e.preventDefault(); if (rez.length && m.__iz >= 0) meklIet(rez[m.__iz][0] + ':' + rez[m.__iz][1]); }
  }
  var reg = [['change', rzMaina], ['click', klik], ['click', meklKlik], ['click', navKlik], ['input', meklIevade], ['keydown', meklTaust],
             ['click', kalCmp], ['click', tbIzv], ['keydown', taustins], ['pointerover', atvert], ['touchstart', atvert], ['focusin', atvert], ['scroll', plan]];
  reg.forEach(function (n) { d.addEventListener(n[0], n[1], true); });
  w.addEventListener('resize', plan);
  plan();
  w.__nhlIzv = { reg: reg, mo: mo, tch: tch };
  tbSkats();
  var b0 = josla(); if (b0) { b0.classList.remove('nav-aizvert'); b0.classList.remove('izv-atv'); b0.removeAttribute('data-izv'); }          // jauns kadrs = tīrs sākums
  // ---- motīvs (kopš v1.1.57): pēc noklusējuma tumšais; gaišais – ar pogu joslā (saule/mēness). Izvēle glabājas pārlūkā
  // (localStorage "nhl_motivs" = "gaiss" / "tumss"). CSS: tumšais = html:not(.gaiss), gaišais = html.gaiss; klase "tumss" paliek
  // saderībai (tās pašas izcelsmes iframe komponenti un skripti).
  function tumss() {
    try { return w.localStorage.getItem('nhl_motivs') !== 'gaiss'; } catch (e) { return true; }
  }
  var IFR_CSS = 'html.tumss body{color:#e6ebf2!important;background:transparent!important}html.tumss .lbl,html.tumss .nos,html.tumss span,html.tumss div{color:#e6ebf2}';
  function iframes(t) {                    // tās pašas izcelsmes komponenti (piem., rullīši): tāda pati klase un gaišs teksts
    d.querySelectorAll('iframe').forEach(function (f) {
      try { var dd = f.contentDocument; if (!dd || !dd.documentElement) return;
        dd.documentElement.classList.toggle('tumss', t);
        if (!dd.getElementById('nhl-tumss')) { var s = dd.createElement('style'); s.id = 'nhl-tumss'; s.textContent = IFR_CSS; (dd.head || dd.documentElement).appendChild(s); }
      } catch (e) {}
    });
  }
  function gaissFons(el) {
    var cs = w.getComputedStyle(el), bg = cs.backgroundColor || '', bi = cs.backgroundImage || '';
    return /rgba?\\((25[0-5]|24\\d), *(25[0-5]|24\\d), *(25[0-5]|24\\d)(, *(1|0?\\.[5-9]\\d*))?\\)/.test(bg) || /gradient/.test(bi) && /(255, 255, 255|white)/.test(bi);
  }
  function krasa(s) {                      // "rgb(a)(...)" → {g: gaisums 0–255, a: alfa, pel: vai pelēcīga (nav krāsaina)}
    var m = (s || '').match(/rgba?\\(([\\d.]+),\\s*([\\d.]+),\\s*([\\d.]+)(?:,\\s*([\\d.]+))?\\)/);
    if (!m) return null;
    var r = +m[1], g = +m[2], b = +m[3];
    return { g: 0.299 * r + 0.587 * g + 0.114 * b, a: m[4] === undefined ? 1 : +m[4], pel: Math.max(r, g, b) - Math.min(r, g, b) < 40 };
  }
  var LAUKU_ZONAS = '.stSelectbox, .stMultiSelect, [data-baseweb="popover"], [data-testid="stSelectboxVirtualDropdown"], [role="listbox"]';
  function tumsieLauki(t) {                 // izvēlnes un to saraksti: Streamlit krāsas nāk no iekšējām klasēm, tāpēc pārkrāso pēc aprēķinātās krāsas
    d.querySelectorAll(LAUKU_ZONAS).forEach(function (z) {
      [z].concat(Array.prototype.slice.call(z.querySelectorAll('*'))).forEach(function (el) {
        if (el instanceof w.SVGElement) return;
        if (t) {
          var cs = w.getComputedStyle(el), bg = krasa(cs.backgroundColor), tx = krasa(cs.color), mainits = false;
          if (el.dataset.nhlLauks !== '1') el.dataset.nhlOrigL = el.getAttribute('style') || '';
          if (bg && bg.a > 0.3 && bg.g > 185) {                    // gaišs fons → tumši zils (izceltā rinda nedaudz gaišāka)
            el.style.setProperty('background-color', bg.g > 238 ? '#0d1456' : '#1a2370', 'important'); mainits = true;
          }
          if (tx && tx.g < 140 && tx.pel) {                        // tumšs pelēks teksts → gaišs (krāsainu tekstu neaiztiek)
            el.style.setProperty('color', '#e6ebf2', 'important'); el.style.setProperty('-webkit-text-fill-color', '#e6ebf2', 'important'); mainits = true;
          }
          if (mainits) el.dataset.nhlLauks = '1'; else if (el.dataset.nhlLauks !== '1') delete el.dataset.nhlOrigL;
        } else if (el.dataset.nhlLauks === '1') {
          el.setAttribute('style', el.dataset.nhlOrigL || ''); delete el.dataset.nhlOrigL; delete el.dataset.nhlLauks;
        }
      });
    });
  }
  function tabuBultas(t) {                  // cilņu ritināšanas bultiņas tumšajā motīvā – tumši zilas
    d.querySelectorAll('.stTabs').forEach(function (tb) {
      var kandidati = [], tw = d.createTreeWalker(tb, 1, { acceptNode: function (n) {      // cilņu saturu un pašas cilnes izlaiž ar visu apakškoku
        if (n.matches('[data-baseweb="tab-panel"], [role="tab"]')) return 2;             // FILTER_REJECT
        return n.matches('[data-baseweb="tab-list"], [data-baseweb="tab-highlight"], [data-baseweb="tab-border"]') ? 3 : 1;   // SKIP / ACCEPT
      } });
      while (tw.nextNode()) kandidati.push(tw.currentNode);
      kandidati.forEach(function (el) {
        if (t) {
          if (el.dataset.nhlBulta === '1' || (el.getBoundingClientRect().width < 90 && gaissFons(el))) {
            if (el.dataset.nhlBulta !== '1') el.dataset.nhlOrig = el.getAttribute('style') || '';     // oriģinālais stils atjaunošanai
            el.dataset.nhlBulta = '1';
            el.style.setProperty('background', '#0d1456', 'important'); el.style.setProperty('background-image', 'none', 'important');
            el.style.setProperty('color', '#67e8f9', 'important');
            // krāsa tikai pašam svg (ceļi to manto); ceļus neaiztiek, jo ikonām ir caurspīdīgs fona kvadrāts (fill="none")
            el.querySelectorAll('svg').forEach(function (s) { s.style.setProperty('color', '#67e8f9', 'important'); s.style.setProperty('fill', 'currentColor', 'important'); });
          }
        } else if (el.dataset.nhlBulta === '1') {
          el.setAttribute('style', el.dataset.nhlOrig || ''); delete el.dataset.nhlOrig;
          el.querySelectorAll('svg').forEach(function (s) { s.style.removeProperty('fill'); s.style.removeProperty('color'); });
          delete el.dataset.nhlBulta;
        }
      });
    });
  }
  function piemerot() { var t = tumss(), de = d.documentElement; de.classList.toggle('tumss', t); de.classList.toggle('gaiss', !t);
    iframes(t); tabuBultas(t); tumsieLauki(t);
    var sw = d.querySelector('.tema-poga'); if (sw) { sw.setAttribute('aria-pressed', t ? 'true' : 'false'); sw.title = t ? '__T_GAISS__' : '__T_TUMSS__'; } }
  function sledzis(atjaunot) {             // motīva poga joslā (vietā .tema-vieta; telefonā – blakus ☰)
    var vieta = d.querySelector('.st-key-topbar .tema-vieta'); if (!vieta) return;
    var vecais_sw = vieta.querySelector('.tema-poga');
    if (vecais_sw) { if (!atjaunot) return; vecais_sw.remove(); }       // jauns skripta kadrs: poga ar dzīvu klikšķa apstrādi
    var sw = d.createElement('button'); sw.type = 'button'; sw.className = 'tema-poga'; sw.setAttribute('aria-label', '__T_MOTIVS__');
    sw.innerHTML = '<svg class="m" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
      + '<path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg>'
      + '<svg class="s" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="12" r="4"/>'
      + '<path d="M12 2.5v2M12 19.5v2M4.6 4.6l1.4 1.4M18 18l1.4 1.4M2.5 12h2M19.5 12h2M4.6 19.4L6 18M18 6l1.4-1.4"/></svg>';
    sw.addEventListener('click', function (e) { e.preventDefault(); e.stopPropagation();
      try { w.localStorage.setItem('nhl_motivs', tumss() ? 'gaiss' : 'tumss'); } catch (e2) {}
      piemerot(); });
    vieta.appendChild(sw); piemerot();
  }
  piemerot(); sledzis(true);
  if (w.__nhlTemaMO) { try { w.__nhlTemaMO.disconnect(); } catch (e) {} }   // vecā kadra novērotāju aizstāj ar šī kadra
  var __nhlTemaT = null;
  w.__nhlTemaMO = new w.MutationObserver(function () {                 // apvienots: ne biežāk kā reizi 150 ms
    if (__nhlTemaT) return;
    __nhlTemaT = w.setTimeout(function () {
      __nhlTemaT = null;
      if (josla() && !d.querySelector('.tema-poga')) sledzis(false);
      tbDer();
      if (tumss()) { iframes(true); tabuBultas(true); tumsieLauki(true); }
    }, 150);
  });
  if (w.__nhlTemaInt) { w.clearInterval(w.__nhlTemaInt); w.__nhlTemaInt = null; }    // automātiskā maiņa pēc laika vairs nav (kopš v1.1.57)
  w.__nhlTemaMO.observe(d.body, { childList: true, subtree: true });
  function tirit() {                       // kadrs tiek likvidēts: noņem savus klausītājus un iestrēgušo stāvokli
    try { w.removeEventListener('resize', plan); reg.forEach(function (n) { d.removeEventListener(n[0], n[1], true); }); if (w.__nhlIzv && w.__nhlIzv.reg === reg) w.__nhlIzv = null; var b = josla(); if (b) { b.classList.remove('nav-aizvert'); b.classList.remove('izv-atv'); b.removeAttribute('data-izv'); } } catch (e) {}
  }
  window.addEventListener('pagehide', tirit);
  window.addEventListener('unload', tirit);
})();
</script>
"""

if NAV_REZIMS == "pielagots":
    augseja_josla(lapas)
    with st.container(key="nav_skripts"):       # stabila pozīcija: skripta kadrs netiek pārbūvēts, mainoties citiem elementiem
        try:
            import streamlit.components.v1 as components
            components.html(IZVELNES_SKRIPTS.replace("__VALODA__", i18n.valoda()).replace("__T_GAISS__", T("Gaišais motīvs"))
                            .replace("__T_TUMSS__", T("Tumšais motīvs")).replace("__T_MOTIVS__", T("Gaišais / tumšais motīvs")), height=0)
        except Exception:       # skripts ir tikai uzlabojums: bez tā izvēlne aizveras, nospiežot jebkur citur
            pass
# ============================================================================
# SEZONA UN RS / PO: statistika vienmēr tiek skaitīta atsevišķi regulārajai sezonai un play-off.
# Pārslēdzējs "Regulārā sezona · Play-off" parādās tikai tad, kad datos ir play-off spēles.
# Rezultāti, Kalendārs, Prognozes, Karstākie spēlētāji un Tiesneši izmanto visas šīs sezonas spēles; Līgas pārskats – tikai RS.
# ============================================================================
SEZ_DALAS = {da.TIPS_RS: "Regulārā sezona", da.TIPS_PO: "Play-off"}
LAPAS_VISAS_SPELES = {"Rezultāti", "Kalendārs", "Prognozes", "Karstākie spēlētāji", "Tiesneši"}
RAW_VISS, DF_VISS = RAW, DF
if RAW_VISS is not None and not RAW_VISS.empty:
    SEZONA = int(RAW_VISS["sezona"].max())
    RAW_VISS = RAW_VISS[RAW_VISS["sezona"] == SEZONA]
    DF_VISS = DF_VISS[DF_VISS["sezona"].fillna(SEZONA) == SEZONA] if DF_VISS is not None and not DF_VISS.empty else DF_VISS
    PO_IR = bool((RAW_VISS["tips"] == da.TIPS_PO).any())
else:
    SEZONA, PO_IR = None, False
_lapa_nos = LAPU_LV.get(getattr(lapas, "url_path", ""), getattr(lapas, "title", ""))
if _lapa_nos in LAPAS_VISAS_SPELES:
    SEZ_DALA = None
elif _lapa_nos == "Līgas pārskats" or not PO_IR:
    SEZ_DALA = da.TIPS_RS
else:
    SEZ_DALA = st.session_state.get("sez_dala", da.TIPS_RS) if st.session_state.get("sez_dala") in SEZ_DALAS else da.TIPS_RS
if RAW_VISS is not None and not RAW_VISS.empty:
    RAW = RAW_VISS if SEZ_DALA is None else RAW_VISS[RAW_VISS["tips"] == SEZ_DALA]
    DF = DF_VISS if SEZ_DALA is None else DF_VISS[DF_VISS["tips"] == SEZ_DALA]
    SPELU_ID = set(RAW["game_id"])
if PO_IR and _lapa_nos not in LAPAS_VISAS_SPELES:
    if _lapa_nos == "Līgas pārskats":
        st.markdown('<div class="sez-piez">Līgas tabula: tikai regulārā sezona</div>', unsafe_allow_html=True)
    else:
        with st.container(key="pgr_sez_dala"):
            for _k, _nos in SEZ_DALAS.items():
                st.button(_nos, key=f"sezd_{_k}", type="primary" if SEZ_DALA == _k else "secondary",
                          on_click=lambda k_=_k: st.session_state.__setitem__("sez_dala", k_))

lapas.run()


KANALA_SAITE = "https://www.youtube.com/@IceMathHockey"          # kājenē: Ice Math YouTube kanāls (atveras jaunā cilnē)
YT_SVG = ('<svg class="kj-yt" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M21.6 7.2a2.5 2.5 0 0 0-1.8-1.8C18.2 5 12 5 12 5s-6.2 0-7.8.4'
          'A2.5 2.5 0 0 0 2.4 7.2 26 26 0 0 0 2 12a26 26 0 0 0 .4 4.8 2.5 2.5 0 0 0 1.8 1.8C5.8 19 12 19 12 19s6.2 0 7.8-.4a2.5 2.5 0 0 0 1.8-1.8A26 26 0 0 0 22 12'
          'a26 26 0 0 0-.4-4.8zM10 15V9l5.2 3z"/></svg>')


def kajene_html():
    """Lapas apakšā (kopš v1.1.61 – centrēta): kanāla ripa ar nosaukumu, datu avoti un atjaunošanas laiks, īsa atruna,
    YouTube kanāls un versija. Aprēķinu skaidrojumi ir pašās lapās (paraksti zem tabulām)."""
    e = _html.escape
    h_, m_ = DATU_ATJAUNINASANA_LV[0]
    ripa = RIPA_SVG.replace('class="ripa"', 'class="kj-ripa"').replace('class="ripa-ena"', 'class="kj-ena"')
    return (f'<div class="kj"><div class="kj-zim">{ripa}<div><span class="t1">ICE MATH</span><span class="t2">NHL <em>stats</em></span></div></div>'
            f'<div class="kj-l1">{e(T("Dati: NHL un Scouting The Refs · atjaunojas katru rītu {}", f"{h_:02d}:{m_:02d}"))}</div>'
            f'<div class="kj-l2"><span>{e(T("Tikai informācijai – statistiski modeļi, nav garantija un nav likmju ieteikums"))}</span>'
            f'<span><a href="{KANALA_SAITE}" target="_blank" rel="noopener noreferrer">{YT_SVG}@IceMathHockey</a></span>'
            f'<span class="kj-v">{e(APP_VERSIJA)}</span></div></div>')


st.markdown(kajene_html(), unsafe_allow_html=True)
if st.query_params.get("i18n") == "1" and i18n.en():       # tulkojumu pārbaude: teksti, kam vēl nav angļu tulkojuma
    _tr_tr = i18n.trukstosie()
    with st.expander(f"i18n: {len(_tr_tr)} untranslated", expanded=True):
        st.code("\n".join(_tr_tr) or "–", language=None)

# ===== app.py beigas (ja šī rinda redzama GitHub failā, fails ir augšupielādēts pilnīgi) =====
