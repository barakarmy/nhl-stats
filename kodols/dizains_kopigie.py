# NHL stats – kodols/dizains_kopigie.py: jaunā dizaina kopīgie elementi (lapas galva, KPI kartītes).
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

# ============================================================================
# JAUNAIS DIZAINS – KOPĪGIE ELEMENTI (kopš v1.1.58): lapas galva, segmentu pogas, kartītes, KPI kartītes ar līkni
#   Lapas galva: lapas_galva() – uzraksts virs (piem., SPĒLĒTĀJI), virsraksts (pirmais vārds trekns, pārējie plāni), apraksts;
#     konteiners galva_<x> (pa kreisi galva, pa labi gdala_<x> ar pogām).
#   Kartīte: konteiners karte_<x> (fons, apmale, noapaļota); tās galva kgalva_<x>, filtri kfiltri_<x>.
#   KPI: kpi_kartites_html() – 4 kartītes rindā (planšetē / telefonā 2).
#   Segmentu pogas: visas izvele() / sledzis() grupas (konteineri pgr_*) – viena josla ar aktīvo izceltu ciānā.
# ============================================================================
DIZAINS_CSS = """<style>
:root { --d-t: #e8edf7; --d-m: rgba(232,237,247,.74); --d-d: rgba(232,237,247,.58); --d-b: rgba(255,255,255,.10); --d-b2: rgba(255,255,255,.06);
  --d-kart: rgba(9,14,66,.55); --d-kart-ena: 0 10px 30px rgba(0,0,25,.18); --d-c: #22d3ee; --d-c2: #67e8f9; --d-v: #a78bfa; --d-p: #f472b6;
  --d-seg: rgba(255,255,255,.04); --d-seg-h: rgba(255,255,255,.06); --d-seg-akt: rgba(34,211,238,.13); --d-seg-loks: rgba(34,211,238,.34);
  --d-flise: rgba(255,255,255,.035); --d-galva: #070c52; --d-sliede: rgba(255,255,255,.08); --d-x: rgba(255,255,255,.16);
  --d-zals: #34d399; --d-dzelt: #fbbf24; --d-dzelt-t: #fcd34d; --d-sark: #f87171;
  --d-cf: #22d3ee; --d-zf: #34d399; --d-sf: #f87171; --d-dz: #fbbf24; --d-or: #fb923c; --d-lv: #ff6b79; --d-pag: .72; }      /* (v1.1.174) -f – toņi un stabiņi (bez teksta); dz, or, lv – teksts: dzeltens, oranžs, tiešraide; pag – pagājušo dienu blāvums */
html.gaiss { --d-t: #0b1f4a; --d-m: rgba(11,31,74,.82); --d-d: rgba(11,31,74,.69); --d-b: rgba(11,31,74,.10); --d-b2: rgba(11,31,74,.07);
  --d-kart: rgba(255,255,255,.76); --d-kart-ena: 0 1px 2px rgba(11,31,74,.04), 0 14px 34px rgba(11,31,74,.08); --d-c: #0b6680; --d-c2: #0a546a;
  --d-v: #6d28d9; --d-p: #be185d; --d-seg: rgba(255,255,255,.78); --d-seg-h: rgba(11,31,74,.05); --d-seg-akt: rgba(8,145,178,.12);
  --d-seg-loks: rgba(8,145,178,.38); --d-flise: rgba(11,31,74,.035); --d-galva: #f5f8fc; --d-sliede: rgba(11,31,74,.08); --d-x: rgba(11,31,74,.16);
  --d-zals: #046b4b; --d-dzelt: #d97706; --d-dzelt-t: #964206; --d-sark: #b51919;
  --d-cf: #0891b2; --d-zf: #059669; --d-sf: #dc2626; --d-dz: #964206; --d-or: #a83306; --d-lv: #c81e3a; --d-pag: .8; }      /* (v1.1.174) tekstiem tumšākas – uz gaiša fona vismaz 4.5 : 1 */

/* (v1.1.174) galvenās pogas (Done, Save, Connect, Keep …): tumšāks fons – baltais teksts salasāms abos motīvos */
button:is([data-testid="stBaseButton-primary"], [data-testid="stBaseButton-primaryFormSubmit"]) { background-color: #0e7490; border-color: #0e7490; }
button:is([data-testid="stBaseButton-primary"], [data-testid="stBaseButton-primaryFormSubmit"]):is(:hover, :active, :focus-visible) { background-color: #155e75; border-color: #155e75; }
.stApp button:is([data-testid="stBaseButton-primary"], [data-testid="stBaseButton-primaryFormSubmit"]) :is(p, [data-testid="stIconMaterial"]) { color: #fff; }

[data-testid="stPopoverBody"] button:is([data-variant="segmented_control"], [data-variant="pills"], [data-testid^="stBaseButton-segmented_control"], [data-testid^="stBaseButton-pills"]) { color: var(--d-m) !important; border-color: var(--d-b) !important; background: var(--d-seg) !important; }
[data-testid="stPopoverBody"] button:is([data-variant="segmented_control"], [data-variant="pills"], [data-testid^="stBaseButton-segmented_control"], [data-testid^="stBaseButton-pills"]):hover { color: var(--d-t) !important; border-color: var(--d-seg-loks) !important; }
[data-testid="stPopoverBody"] button:is([data-variant="segmented_control"], [data-variant="pills"]):is([data-selected="true"], [aria-pressed="true"], [aria-checked="true"]), [data-testid="stPopoverBody"] button:is([data-testid="stBaseButton-segmented_controlActive"], [data-testid="stBaseButton-pillsActive"]) { color: var(--d-t) !important; border-color: var(--d-cf) !important; background: color-mix(in srgb, var(--d-cf) 20%, transparent) !important; }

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
[class*="st-key-kmin_"] > div { width: auto !important; } [class*="st-key-kmin_"] [data-testid="stMarkdownContainer"] { margin-bottom: 0 !important; }
[class*="st-key-kmin_"] > div:has(.kg-l) { height: auto !important; align-self: center !important; } [class*="st-key-kmin_"] .kg-l { display: block; line-height: 1; }      /* (v1.1.161) uzraksts pogu vidū */
[class*="st-key-kmin_"] p:has(> .kg-l) { margin: 0 !important; line-height: 1; }      /* (v1.1.162) … arī bez rindkopas atkāpes apakšā */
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
/* (v1.1.184) logā ap 1100–1300 px apraksts pāriet otrā rindā – agrāk to nogrieza ("model said 7…"); tas pats pamatlapas kartītēs */
.kk-a { font-size: 12.5px; color: var(--d-d); margin-top: 4px; } html .sk-incl { white-space: normal; height: auto; min-height: 34px; line-height: 1.35; }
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
.fb.kf .kst b { background: var(--d-cf); } .fb.kf .kst b.v { background: var(--d-v); }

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
