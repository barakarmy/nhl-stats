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
   - Lietotne papildus pati (tiešsaistē, fonā, ik 10 min; lapa gaida ne ilgāk par 1,5 s) pārbauda Scouting The Refs spēlēm, kurām failā tiesnešu vēl nav.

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


# ============================================================================
# KODS SADALĪTS PA FAILIEM (kopš v1.1.72; kopš v1.1.75 – lapas pa sadaļām): app.py tikai importē bibliotēkas un secīgi izpilda failus
# kopīgā vārdu telpā (kā vienu lielu failu – visas funkcijas un mainīgie redzami visur).
#   1) kodols/ (sākums) – iestatījumi, sadaļas un tiesības, parole un lapu saraksts, stils, dati, kopīgās palīgfunkcijas, dizains;
#   2) ieslēgto sadaļu faili (saraksti – kodols/sadalas.py: SADALAS; ieslēgtās – AKTIVAS_SADALAS, vides mainīgais NHL_SADALAS);
#   3) pamatlapa lapas/sakums.py; 4) kodols/ (beigas) – augšējā josla un lapas palaišana.
# Jaunu lapu pievieno: failu lapas/<sadaļa>/<nosaukums>.py ar funkciju lapa_...(), ierakstu SADALAS (kodols/sadalas.py)
# un ierakstu NAV (kodols/parole_navigacija.py; Predictions / Fantasy lapām – turpat zem NAV).
# ============================================================================
KODOLS_SAKUMS = [
    "kodols/iestatijumi.py",           # neobligātie moduļi, moduļu pārlāde, lapas iestatījumi, valoda
    "kodols/sadalas.py",               # sadaļas (Statistics / Predictions / Fantasy), to faili un piekļuves tiesības (abonementi)
    "kodols/parole_navigacija.py",     # parole, pieteikšanās ekrāns, versija, lapu saraksts (NAV), navigācijas reģistrācija
    "kodols/stils.py",                 # galvenais CSS un lapas fons
    "kodols/dati.py",                  # datu ielāde un kešošana
    "kodols/paligfunkcijas.py",        # palīgfunkcijas: tabulas (rtabula), saites, formatēšana
    "kodols/kopigie.py",               # kopīgās palīgfunkcijas vairākām sadaļām (df_html, saites, PROGN_CSS ...)
    "kodols/meklesana.py",             # meklētājs joslā (lupa)
    "kodols/dizains_kopigie.py",       # jaunā dizaina kopīgie elementi (lapas galva, KPI kartītes)
    "kodols/dizains3.py",              # dizains, 3. solis (lapu galvas, tabulas kartītēs)
    "kodols/dizains4.py",              # dizains, 4. solis (tabulas, rezultātu kartītes, kājene, v1.1.6x CSS)
]
KODOLS_BEIGAS = [
    "kodols/navigacija.py",            # augšējā josla, izvēlne, skripti
    "kodols/palaisana.py",             # sezona RS / PO, lapas palaišana, kājene
]


def _deklaret_komponentu(nosaukums, **kw):
    """Streamlit komponenti jādeklarē no app.py: no izpildītajiem failiem Streamlit nevar noteikt moduli (RuntimeError)."""
    import streamlit.components.v1 as components
    return components.declare_component(nosaukums, **kw)


_SAKNE = os.path.dirname(os.path.abspath(__file__))


@st.cache_resource(show_spinner=False)
def _koda_atmina():
    """(v1.1.162) {fails: ((izmaiņu laiks, izmērs), kompilētais kods)}, kopīgs visām sesijām. Agrāk katrs klikšķis no jauna kompilēja visus 40 failus –
    tas bija vairāk nekā puse no vienkāršas lapas ielādes laika."""
    return {}


_KODS = _koda_atmina()


def _izpildit(fails):
    _cels = os.path.join(_SAKNE, fails)
    _s, _k = os.stat(_cels), _KODS.get(_cels)
    _zime = (_s.st_mtime_ns, _s.st_size)                  # fails augšupielādēts no jauna → kompilē vēlreiz
    if _k is None or _k[0] != _zime:
        with open(_cels, encoding="utf-8") as _fh:
            _k = _KODS[_cels] = (_zime, compile(_fh.read(), _cels, "exec"))
    exec(_k[1], globals())


for _fails in KODOLS_SAKUMS:
    _izpildit(_fails)
for _sadala in AKTIVAS_SADALAS:                  # tikai ieslēgtās sadaļas (kodols/sadalas.py)
    for _fails in SADALAS[_sadala]["faili"]:
        _izpildit(_fails)
_izpildit("lapas/sakums.py")                     # pamatlapa "/"
for _fails in KODOLS_BEIGAS:
    _izpildit(_fails)
