# NHL stats – kodols/stils.py: galvenais CSS un lapas fons.
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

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
[class*="st-key-tbs_"] button > span:not(:has(p)), [class*="st-key-tbs_"] button > div > span:not(:has(p)),
[class*="st-key-tbs_"] button > div > div:has([data-testid="stIconMaterial"]):not(:has(p)) { display: none !important; }      /* (v1.1.161) arī bultiņas vieta – "Sort" pogas vidū */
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
  .mc-tg:checked ~ .mc .mc-btn::after { content: "Hide details"; }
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
.ld-v span { font-weight: 400; opacity: .6; font-size: .78rem; display: block; line-height: 1.35; }      /* (v1.1.161) paskaidrojums vienmēr savā rindā – kartītes vienādas, "3-0-0" nedala divās rindās */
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
/* (v1.1.138) Picks: spēļu saraksts (A) un vēstures žurnāls (C) */
.pk-kpi .kpi-v.pos, .psl .pos, .lg-w .pos { color: var(--d-zals); } .pk-kpi .kpi-v.neg, .psl .neg, .lg-w .neg { color: var(--d-sark); }
.psl .dim, .lg-w .dim { color: var(--d-d); } .lg-w .sm { font-size: .72rem; } .lg-w .nw, .psl .nw { white-space: nowrap; }
.psl .pl, .lg-w .pl { display: inline-flex; align-items: center; padding: .12rem .55rem; border-radius: 99px; font-size: .72rem; font-weight: 800;
  white-space: nowrap; border: 1px solid transparent; vertical-align: 1px; }
.pl-pick { color: var(--d-zals); background: color-mix(in srgb, var(--d-zals) 14%, transparent); border-color: color-mix(in srgb, var(--d-zals) 40%, transparent) !important; }
.pl-saved { color: var(--d-c); background: color-mix(in srgb, var(--d-c) 12%, transparent); border-color: color-mix(in srgb, var(--d-c) 35%, transparent) !important; }
.pl-wait { color: var(--d-dzelt-t); background: color-mix(in srgb, var(--d-dzelt) 13%, transparent); border-color: color-mix(in srgb, var(--d-dzelt) 38%, transparent) !important; }
.pl-no { color: var(--d-d); background: var(--d-flise); border-color: var(--d-b) !important; }
.pl-pend { color: var(--d-v); background: color-mix(in srgb, var(--d-v) 15%, transparent); }
.pl-w { color: var(--d-zals); background: color-mix(in srgb, var(--d-zals) 17%, transparent); }
.pl-l { color: var(--d-sark); background: color-mix(in srgb, var(--d-sark) 15%, transparent); }
.pl-p { color: var(--d-d); background: var(--d-flise); }
.psl { margin: .2rem 0 .6rem; }
.psl-d { display: flex; flex-wrap: wrap; align-items: baseline; gap: .3rem .7rem; margin: 1.1rem 0 .5rem; }
.psl-d b { font-size: 1.05rem; font-weight: 800; color: var(--d-t); } .psl-d span { font-size: .8rem; color: var(--d-d); }
.psl-g { border: 1px solid var(--d-b); border-radius: 16px; background: var(--d-kart); box-shadow: var(--d-kart-ena); margin-bottom: .55rem; overflow: hidden; }
.psl-s { display: grid; grid-template-columns: 3.6rem minmax(0, 1.15fr) minmax(0, 1.75fr) 1rem; gap: .4rem .9rem; align-items: center;
  padding: .7rem 1rem; cursor: pointer; list-style: none; }
.psl-s::-webkit-details-marker { display: none; }
.psl-s:hover { background: var(--d-seg-h); }
.psl-tm b { display: block; font-size: .98rem; font-variant-numeric: tabular-nums; } .psl-tm small { font-size: .72rem; color: var(--d-d); }
.psl-k { display: inline-flex; align-items: center; gap: .3rem; font-weight: 800; }
.psl-k img { width: 1.35rem; height: 1.35rem; object-fit: contain; }
.psl-at { margin: 0 .35rem; color: var(--d-d); font-size: .8rem; }
.psl-v { margin-top: .2rem; font-size: .75rem; color: var(--d-d); }
.psl-v i { font-style: normal; font-weight: 800; margin-right: .2rem; } .psl-v i.ok { color: var(--d-zals); } .psl-v i.gd, .psl-v i.nz { color: var(--d-dzelt-t); }
.psl-st { font-size: .88rem; line-height: 1.7; }
.psl-ar::before { content: "▾"; color: var(--d-d); font-size: 1.05rem; display: inline-block; transition: transform .15s; }
.psl-g[open] .psl-ar::before { transform: rotate(180deg); }
.psl-x { padding: 0 1rem .8rem; overflow-x: auto; }
.psl-t, .lg-t { width: 100%; border-collapse: collapse; font-size: .82rem; }
.psl-t th, .lg-t th { font-size: .66rem; font-weight: 800; letter-spacing: .08em; text-transform: uppercase; color: var(--d-d); text-align: left;
  padding: .45rem .55rem; border-bottom: 1px solid var(--d-b); white-space: nowrap; }
.psl-t td, .lg-t td { padding: .45rem .55rem; border-bottom: 1px solid var(--d-b2); vertical-align: middle; }
.psl-t .n, .lg-t .n { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
.psl-t tr.pk-on td { background: color-mix(in srgb, var(--d-zals) 9%, transparent); }
.psl-pd { font-size: .78rem; color: var(--d-d); margin-top: .5rem; }
html.gaiss .psl-t td, html.gaiss .psl-t th, html.gaiss .lg-t td, html.gaiss .lg-t th { border-left: 0 !important; border-right: 0 !important; }
.lg-w { border: 1px solid var(--d-b); border-radius: 16px; background: var(--d-kart); box-shadow: var(--d-kart-ena); overflow-x: auto; margin: .3rem 0 .8rem; }
.lg-t { min-width: 820px; }
.lg-t tr.lg-day td { background: var(--d-flise); font-size: .84rem; padding-top: .55rem; padding-bottom: .55rem; }
.lg-t tr.lg-day b { color: var(--d-t); }
.lg-t a { color: inherit; text-decoration: underline dotted; }
@media (min-width: 900px) { .kpi-grid.pk-kpi { grid-template-columns: repeat(5, minmax(0, 1fr)); } }
.psl-m > div:first-child { display: flex; align-items: center; flex-wrap: wrap; }
/* (v1.1.143) "Loading…" ripa ir position:fixed, bet tās elementa konteiners kolonnā aizņēma vietu (+ atstarpi) – visa lapa pārzīmēšanas
   laikā nolaidās par ~16px un atpakaļ. Tagad konteiners ir ārpus plūsmas – lapa nekustas. */
[data-testid="stElementContainer"]:has(.nhl-ld), .element-container:has(.nhl-ld) { position: absolute !important; width: 0 !important;
  height: 0 !important; margin: 0 !important; overflow: visible !important; }
.psl-sp { display: inline-flex; align-items: center; white-space: nowrap; }
.psl-sp > * { flex-shrink: 0; } .lg-t .psl-sp { width: max-content; }
.lg-tk { display: inline-flex; align-items: center; } .lg-tk .psl-k, .lg-t .psl-sp .psl-k { line-height: 1.2; }
.lg-t .psl-sp { line-height: 1.2; vertical-align: middle; } .lg-t td:has(> .psl-sp) { line-height: 1; }
.lg-tk.zd { opacity: .5; } .lg-t td .sm { white-space: nowrap; }
.lg-t a.lg-sc { display: inline-flex; align-items: baseline; line-height: 1.2; margin: 0 .45rem; padding: .08rem .45rem; border-radius: 6px; background: var(--d-flise); border: 1px solid var(--d-b2);
  font-weight: 800; font-variant-numeric: tabular-nums; text-decoration: none; color: var(--d-t); }
.lg-t a.lg-sc small { margin-left: .25rem; font-size: .62rem; font-weight: 700; color: var(--d-d); }
.lg-t a.lg-sc:hover { border-color: var(--d-d); }
@media (max-width: 640px) {
  .psl-s { grid-template-columns: 3rem minmax(0, 1fr) 1rem; padding: .65rem .75rem; }
  .psl-st { grid-column: 1 / -1; }
  .psl-ar { grid-row: 1; grid-column: 3; }
  .psl-t td { white-space: nowrap; }
  .psl-t { min-width: 600px; }
  .psl-x { padding: 0 .6rem .7rem; }
}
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
/* (v1.1.161) tumšajā motīvā izvēlnes lauks uzreiz tumšs: Streamlit 1.69 tas ir div[role=group], un līdz šim to pārkrāsoja tikai skripts –
   atverot lapu, lauks uz mirkli bija balts. Garš nosaukums – ar daudzpunkti, nevis nogriezts */
html:not(.gaiss) :is([data-testid="stSelectbox"], [data-testid="stMultiSelect"]) div[role="group"] { background-color: #0d1456 !important; border-color: rgba(255,255,255,.12) !important; color: var(--t-teksts) !important; }
html:not(.gaiss) :is([data-testid="stSelectbox"], [data-testid="stMultiSelect"]) [role="group"] :is(input, button) { color: var(--t-teksts) !important; -webkit-text-fill-color: var(--t-teksts); }
[data-testid="stSelectbox"] [role="group"] input { text-overflow: ellipsis; }
html:not(.gaiss) [data-testid="stTooltipIcon"] svg, html:not(.gaiss) [data-testid="stTooltipIcon"] svg * { stroke: rgba(203,213,225,.72) !important; }      /* "?" pie rādītāja nosaukuma */
/* (v1.1.160) gaišajā motīvā izvēlnes lauks – balts kā pārējie lauki (Streamlit noklusējums ir iedzeltens); saraksta burti – kā lapā */
html.gaiss :is([data-testid="stSelectbox"], [data-testid="stMultiSelect"]) div[role="group"] { background-color: #ffffff !important; border-color: rgba(11,31,74,.14) !important; color: #0b1f4a !important; }
html.gaiss [data-testid="stSelectbox"] [role="group"] :is(input, button) { color: #0b1f4a !important; }
[data-testid="stSelectboxVirtualDropdown"] [role="option"], [data-testid="stMultiSelectDropdown"] [role="option"], [data-testid="stDateInputCalendar"] * { font-family: Inter, sans-serif; }
/* (v1.1.160) tumšajā motīvā jaunā Streamlit saraksti un kalendārs bija balti ar baltu tekstu (Results datums, Referees izvēle) */
html:not(.gaiss) :is([data-testid="stSelectboxVirtualDropdown"], [data-testid="stMultiSelectDropdown"], [data-testid="stDateInputCalendar"], [data-testid="stDateInputHeaderPickerPopover"]) {
  background-color: var(--t-karte2) !important; border: 1px solid var(--t-mala) !important; color: var(--t-teksts) !important; }
html:not(.gaiss) :is([data-testid="stMultiSelectDropdown"], [data-testid="stSelectboxVirtualDropdown"], [data-testid="stDateInputHeaderPickerPopover"]) [role="option"],
html:not(.gaiss) :is([data-testid="stMultiSelectDropdown"], [data-testid="stSelectboxVirtualDropdown"], [data-testid="stDateInputHeaderPickerPopover"]) [role="option"] * { color: var(--t-teksts) !important; }
html:not(.gaiss) :is([data-testid="stMultiSelectDropdown"], [data-testid="stSelectboxVirtualDropdown"], [data-testid="stDateInputHeaderPickerPopover"]) [role="option"]:is(:hover, [aria-selected="true"]) { background-color: #1a2370 !important; }
html:not(.gaiss) [data-testid="stDateInputHeaderPickerPopover"] [role="option"][data-disabled] { opacity: .4; }
html:not(.gaiss) [data-testid="stTooltipContent"] { background-color: #05093a !important; color: var(--t-teksts) !important; border: 1px solid rgba(255,255,255,.14); }
/* (v1.1.161) dialogi (arī Streamlit "Page not found", ja adrese nepareiza) tumšajā motīvā bija balti ar gandrīz baltu virsrakstu */
html:not(.gaiss) [data-testid="stDialog"] > div { background-color: #0b1150; color: var(--t-teksts); border: 1px solid rgba(255,255,255,.10); }
html:not(.gaiss) [data-testid="stDialog"]:not(:has(.fn-kh, .fn-dz)) > div * { color: var(--t-teksts) !important; }
/* izlecošie logi, dialogi un paskaidrojumi ir ārpus .stApp – tas pats burtveidols kā lapā */
:is([data-testid="stPopoverBody"], [data-testid="stDialog"], [data-testid="stTooltipContent"], [data-testid="stDateInputHeaderPickerPopover"]),
:is([data-testid="stPopoverBody"], [data-testid="stDialog"], [data-testid="stTooltipContent"]) :is(p, li, label, input, textarea, button, h1, h2, h3, h4, small, [data-testid="stMarkdownContainer"]) {
  font-family: 'Inter', system-ui, -apple-system, 'Segoe UI', sans-serif; }
html:not(.gaiss) [data-testid="stDateInputCalendar"] :is(th, header, header *, button, button *) { color: var(--t-teksts) !important; }
html:not(.gaiss) [data-testid="stDateInputCalendar"] button:disabled { opacity: .35; }
html:not(.gaiss) [data-testid="stDateInputCalendar"] [role="gridcell"] > [role="button"][data-disabled] { color: rgba(232,237,247,.32) !important; }
html:not(.gaiss) [data-testid="stDateInputCalendar"] [role="gridcell"] > [role="button"]:not([data-disabled], [data-selected]):hover { background-color: #1a2370 !important; }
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
