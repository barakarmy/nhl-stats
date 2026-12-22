# NHL stats – kodols/dizains3.py: dizains, 3. solis (lapu galvas, tabulas kartītēs).
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.


# ============================================================================
# JAUNAIS DIZAINS, 3. SOLIS (kopš v1.1.59): lapu galvas visām lapām, tabulas kartītēs, Streamlit logrīki jaunajā stilā
# ============================================================================
LAPU_GALVAS = {        # url → (uzraksts virs, virsraksts, apraksts); None – no navigācijas (grupas nosaukums / NAV_APRAKSTI)
    "standings": ("Teams", "League standings", "Regulation-time stats · W includes OT and SO wins · click a team for its page"),
    "compare": (None, "Salīdzināt komandas", None),
    "team": (None, "Komandas statistika", None),
    "periods": (None, "Periodi", None),
    "form": (None, "Form & goals", None),
    "xg": (None, "xG – expected goals", None),
    "over-under": (None, "Over / Under", None),
    "powerplay": (None, "Vairākums", None),
    "penalty-kill": (None, "Mazākums", None),
    "ot-so": (None, "OT / SO", None),
    "penalties": (None, "Noraidījumi", None),
    "back-to-back": (None, "Back to Back", None),
    "players": ("Teams & Players", "Player stats", None),
    "referees": ("Officials", "Tiesneši", None),
    "schedule": ("Spēles", "Game schedule", "Upcoming games in Riga time, referees and quick comparison"),
    "results": ("Spēles", "Game results", "Results by day with periods and game stats"),
    "facts": ("NHL", "Fakti", "Comebacks, first goals, third-period kings and other facts"),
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
@media (max-width: 640px) {   /* (v1.1.161) telefonā rādītāju kartītes pa divām rindā (Referees: agrāk 4 lielas viena zem otras) */
  .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] [data-testid="stMetric"]) { flex-direction: row !important; flex-wrap: wrap !important; gap: 10px !important; }
  .stApp [data-testid="stHorizontalBlock"]:has(> [data-testid="stColumn"] [data-testid="stMetric"]) > [data-testid="stColumn"] {
    flex: 1 1 calc(50% - 5px) !important; min-width: calc(50% - 5px) !important; width: auto !important; }
  .stApp [data-testid="stMetric"] { padding: 14px 14px 12px !important; height: 100%; }
  .stApp [data-testid="stMetricLabel"] p { letter-spacing: .09em; white-space: normal !important; }
}
[class*="st-key-rmb_"], .st-key-rez_fokuss_kartite { border-radius: 20px !important; border: 1px solid var(--d-b) !important; box-shadow: var(--d-kart-ena); }
.st-key-rez_fokuss_kartite { border: 1px solid var(--d-seg-loks) !important; box-shadow: 0 0 0 3px rgba(34,211,238,.14), var(--d-kart-ena) !important; }

/* ----- brīdinājumi, paraksti, ievades lauki ----- */
.stApp [data-testid="stAlertContainer"] { border-radius: 14px !important; }
html:not(.gaiss) .stApp [data-testid="stAlertContainer"] { background-color: rgba(34,211,238,.08) !important; border: 1px solid rgba(34,211,238,.22); }
.stApp [data-testid="stCaptionContainer"], .stApp [data-testid="stCaptionContainer"] p { color: var(--d-d) !important; opacity: 1 !important; }      /* (v1.1.162) bez Streamlit papildu 60 % – citādi gandrīz nesalasāms */
.stApp [data-baseweb="select"] > div, .stApp [data-baseweb="input"], .stApp [data-baseweb="base-input"] { border-radius: 10px !important; }
.stApp .stMultiSelect [data-baseweb="tag"] { background-color: var(--d-seg-akt) !important; color: var(--d-t) !important; }
.stApp .stMultiSelect [data-baseweb="tag"] span { color: var(--d-t) !important; }
.pg-lab, .stApp [data-testid="stWidgetLabel"] p { color: var(--d-d) !important; }

/* ----- lapas galva ārpus galva_ konteinera: atstarpe līdz saturam ----- */
.lg { margin-bottom: 1.3rem; } [class*="st-key-galva_"] .lg { margin-bottom: 0; }

/* ----- virsraksti lapās (h3, h5) ----- */
.stApp h2, .stApp h3, .stApp h4, .stApp h5 { color: var(--d-t); }
</style>"""
