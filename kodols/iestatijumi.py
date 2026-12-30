# NHL stats – kodols/iestatijumi.py: neobligātie moduļi, moduļu pārlāde, lapas iestatījumi, valoda.
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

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
    for _nos in ("datu_apstrade", "lokacijas", "xg", "modelis", "fakti", "rulli", "fons", "picks", "i18n", "push_zinas"):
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

# (v1.1.179) cilnes virsraksts – "Ice Math Fantasy" u.c. (ieliek augseja_josla); te iepriekšējais, lai tas katrā klikšķī nemirgo
st.set_page_config(page_title=st.session_state.get("_cilnes_nos", "Ice Math Hockey"), page_icon=":material/sports_hockey:", layout="wide",
                   initial_sidebar_state="collapsed")
VALODA = i18n.sakt()          # vienmēr "en" (kopš 11.12.2026 lietotne tikai angliski; i18n.FIKSETA_VALODA)
T = i18n.T
