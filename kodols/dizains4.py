# NHL stats – kodols/dizains4.py: dizains, 4. solis (tabulas, rezultātu kartītes, kājene, v1.1.6x CSS).
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

# ============================================================================
# JAUNAIS DIZAINS, 4. SOLIS (kopš v1.1.60): tabulas kā maketā (komandas šūna, rindas, līgas tabula), rezultātu kartītes (B variants)
# ============================================================================
def komandas_suna(kods, saite=True):
    """Komandas šūna tabulās: logo + nosaukums (telefonā – saīsinājums); klikšķis atver komandas statistiku (kopš v1.1.162 – tajā pašā cilnē,
    kā spēlētājiem; Ctrl + klikšķis – jaunā)."""
    e = _html.escape
    sat = (f'<img class="tb-logo" width="32" height="32" src="{e(da.logo_url(kods))}" alt="">'
           f'<span class="tkm-n">{e(da.pilns_nosaukums(kods))}</span><span class="tkm-a">{e(str(kods))}</span>')
    if saite:
        sat = (f'<a class="tkm-l" data-nav="t:{e(str(kods))}" href="{e(iekseja_saite("team", team=kods))}" target="_blank" rel="noopener" '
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
.tb .tkm img.tb-logo { display: block; width: 38px !important; height: 30px !important; margin: 0 !important; flex: none; }
.tb td .fb { vertical-align: middle; }
.tkm-n { font-weight: 600; font-size: 14.5px; letter-spacing: -.005em; }
.tkm-a { display: none; font-weight: 700; font-size: 13px; letter-spacing: .02em; }
@media (max-width: 640px) {
  .tkm-n { display: none; } .tkm-a { display: inline; } .tkm a.tkm-l { gap: 8px; }
  .tb .tkm img.tb-logo { width: 32px !important; height: 26px !important; }
}
/* skaitlis + josla: skaitlis nekad nesaraujas un neuzkāpj uz joslas */
.tb .pb2 { white-space: nowrap; } .tb .pb2 b { flex: none; } .tb .pb2 .tr { flex: none; }
.tb .fb.kh { display: inline-flex; align-items: center; gap: 10px; white-space: nowrap; }
.tb .fb.kh b { flex: none; min-width: 2.4rem; text-align: left; } .kh-j { flex: none; }
/* (v1.1.162) Hot players: traumas zīme zem vārda */
.ks-tr { flex: none; font-size: 10px; font-weight: 800; line-height: 1.5; letter-spacing: .03em; padding: 0 5px; border-radius: 5px; background: rgba(248,113,113,.16); color: var(--d-sark); }
.ks-tr.d { background: rgba(251,146,60,.16); color: #fb923c; } html.gaiss .ks-tr { color: #b91c1c; } html.gaiss .ks-tr.d { color: var(--d-or); }
/* pēdējās 5 spēles: burti W / L / O (kā maketā) */
.fb.f5r { gap: 5px; }
.f5 { position: relative; display: inline-grid; place-items: center; width: 22px; height: 22px; border-radius: 6px; font-size: 11px; font-weight: 800;
  font-style: normal; cursor: help; outline: none; line-height: 1; }
.f5.w { color: #6ee7b7; background: rgba(52,211,153,.14); box-shadow: inset 0 0 0 1px rgba(52,211,153,.24); }
.f5.l { color: #fca5a5; background: rgba(248,113,113,.14); box-shadow: inset 0 0 0 1px rgba(248,113,113,.24); }
.f5.o { color: #fcd34d; background: rgba(251,191,36,.14); box-shadow: inset 0 0 0 1px rgba(251,191,36,.28); }
html.gaiss .f5.w { color: #047857; background: #d1fae5; box-shadow: none; } html.gaiss .f5.l { color: #b91c1c; background: #fee2e2; box-shadow: none; }
html.gaiss .f5.o { color: var(--d-dz); background: #fef3c7; box-shadow: none; }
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
/* (v1.1.162) topu kartītes: nosaukums, skaitlis, vārds un 2.–3. vieta visā rindā vienā līmenī – arī tad, ja kādai kartītei nosaukums ir divās rindās */
@supports (grid-template-rows: subgrid) {
  .kpi-grid:has(> .ld-k) { row-gap: 0; align-items: stretch; }
  .kpi-grid > .ld-k { display: grid; grid-row: span 6; grid-template-rows: subgrid; grid-template-columns: minmax(0, 1fr); row-gap: 0; margin-bottom: .7rem; }
  .ld-k > .ld-top { display: grid; grid-row: span 3; grid-template-rows: subgrid; grid-template-columns: minmax(0, 1fr); row-gap: 0; }
  .ld-top > .kpi-l { grid-area: 1 / 1; } .ld-top > .kpi-v { grid-area: 2 / 1; } .ld-top > .ld-v { grid-area: 3 / 1; }
  .ld-k > .ld-top::after { content: ""; grid-area: 1 / 1 / span 3 / auto; min-height: 5.9rem; pointer-events: none; }        /* vieta foto */
}
@media (max-width: 640px) { .kpi-grid > .ld-k { margin-bottom: .5rem; } .ld-k > .ld-top::after { min-height: 0; } }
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
.rzb-logo { width: 66px; height: 46px; object-fit: contain; }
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

/* ----- kājene (kopš v1.1.179 – viena "Ice Math Hockey" visās lapās): logo, statuss, saites, datu avoti, atruna, versija ----- */
.kj { max-width: 760px; margin: 3.5rem auto 0; padding-top: 24px; border-top: 1px solid var(--d-b); text-align: center;
  color: var(--d-m); font-size: 12.5px; line-height: 1.5; }
.kj-zim { display: flex; align-items: center; justify-content: center; gap: 10px; white-space: nowrap; margin-bottom: 12px; text-align: left; }
.kj-ripa { width: 40px; height: 34px; flex: none; } .kj-ena { fill: rgba(0,0,20,.45); } html.gaiss .kj-ena { fill: rgba(11,31,74,.16); }
.kj-zim .t2, .kj-zim .t1 { display: block; font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif; font-weight: 800; line-height: 1; }
.kj-zim .t2 { font-size: 17px; letter-spacing: .005em; word-spacing: .08em; color: var(--d-t); }
.kj-zim .t1 { margin-top: 5px; font-size: 9.5px; letter-spacing: .3em; text-transform: uppercase; color: var(--d-c); }
.kj-st { color: var(--d-t); font-size: 13px; font-weight: 600; margin-bottom: 10px; text-wrap: balance; }
.kj-sa { display: flex; flex-wrap: wrap; justify-content: center; gap: 8px 22px; margin-bottom: 14px; font-size: 13px; }
.kj-sa > span { display: inline-flex; flex-wrap: wrap; justify-content: center; gap: 8px 22px; }
.kj-l3 { margin: 4px auto 0; color: var(--d-d); font-size: 11.5px; max-width: 640px; text-wrap: balance; } .kj-l3 b { color: var(--d-t); font-weight: 700; }
.kj-l2 { margin-top: 8px; color: var(--d-d); font-size: 11.5px; display: flex; flex-wrap: wrap; justify-content: center; align-items: center; row-gap: 4px; }
.kj-l2 > span { display: inline-flex; align-items: center; }
.kj-l2 > span + span:not(:has(> .kj-skats))::before, html.skar .kj-l2 > span + span::before { content: "·"; margin: 0 8px; color: var(--d-d); }
.kj a, .kj a.nav-a { color: var(--d-c2) !important; text-decoration: none !important; font-weight: 600; display: inline-flex; align-items: center; gap: 6px; }
.kj-yt { width: 16px; height: 16px; flex: none; color: #ff4e45; } .kj-pa { width: 15px; height: 15px; flex: none; }
.kj-v { font-size: 11px; letter-spacing: .04em; }
@media (max-width: 640px) { .kj { margin-top: 2.5rem; padding-bottom: 5.5rem; } .kj-sa { gap: 4px; } .kj-sa > span { flex: 1 1 100%; gap: 4px 12px; } .kj-sa a { padding: 6px 4px; } }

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
html .stApp .tb-wrap.der > .tb > thead th { top: calc(var(--tb-top, 0px) - 9px) !important; padding-top: calc(.72rem + 6px) !important; }      /* (v1.1.182) −9: arī zem joslas 1 px līnijas */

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
.mekl-in::placeholder { color: var(--d-d, #94a3b8); opacity: 1; }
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
  background: rgba(167,139,250,.18); color: var(--d-v); }
.mekl-n { flex: 1; min-width: 0; display: flex; flex-direction: column; }
.mekl-n b { font-weight: 700; font-size: 15px; color: var(--d-t); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.mekl-n small { font-size: 12.5px; color: var(--d-d); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.mekl-it em { flex: none; font-style: normal; font-size: 10px; font-weight: 800; letter-spacing: .12em; text-transform: uppercase; padding: 4px 8px;
  border-radius: 99px; background: rgba(34,211,238,.14); color: var(--d-c); }
.mekl-it em.v-g { background: rgba(52,211,153,.14); color: var(--d-zals); }
.mekl-it em.v-r { background: rgba(167,139,250,.16); color: var(--d-v); }
.mekl-it em.v-t { background: rgba(251,191,36,.16); color: #f59e0b; }
.mekl-tuks { padding: 14px 12px; font-size: 14px; color: var(--d-d); }
.mekl.atv .mekl-sar:empty { display: none !important; }        /* (v1.1.83) tukšs lauks – bez burbuļa */
/* (v1.1.109) lapas meklētājs (.mekl-inl) – tāds pats izskats kā lupai, bet lapā */
.mekl-inl { position: relative; display: block; max-width: 560px; margin: 4px auto 14px; }
.mekl-inl .mekl-lauks { display: flex; align-items: center; gap: 10px; height: 46px; padding: 0 8px 0 14px; border-radius: 14px; box-sizing: border-box;
  background: var(--d-kart, #0f1660); border: 1px solid var(--d-b, rgba(255,255,255,.14)); transition: border-color .15s, box-shadow .15s; }
.mekl-inl .mekl-lauks:focus-within { border-color: var(--d-c, #22d3ee); box-shadow: 0 0 0 4px rgba(34,211,238,.12); }
.mekl-inl .mekl-sar { display: none; position: absolute; z-index: 60; left: 0; right: 0; top: 52px; max-height: min(60vh, 460px); overflow-y: auto;
  overscroll-behavior: contain; padding: 6px; border-radius: 16px; box-sizing: border-box; background: var(--d-kart, #0f1660);
  border: 1px solid var(--d-b, rgba(255,255,255,.12)); box-shadow: 0 18px 40px rgba(0,0,0,.4); }
html:not(.gaiss) .mekl-inl .mekl-sar, html:not(.gaiss) .mekl-inl .mekl-lauks { background: #0f1660; }
html.gaiss .mekl-inl .mekl-sar, html.gaiss .mekl-inl .mekl-lauks { background: #fff; }
.mekl-inl .mekl-lauks > svg { color: var(--d-c, #22d3ee); flex: none; }
.mekl-inl.atv .mekl-sar { display: block; animation: meklSar .18s ease-out; }
.mekl-inl.atv .mekl-sar:empty { display: none; }
.mekl-inl { min-height: 46px; }
/* (v1.1.111) lauks visā kolonnas platumā, virsraksts, izvēlētie spēlētāji (čipi) */
.mekl-inl.pl { max-width: none; margin: 0 0 8px; }
.mekl-virs { font-size: 12px; font-weight: 800; letter-spacing: .1em; text-transform: uppercase; color: var(--d-d); margin: 2px 0 6px; }
/* (v1.1.153) datorā saraksts atveras lapā (pabīda saturu uz leju), nevis pāri tam – tāpēc nekad nav ārpus ekrāna */
@media (min-width: 761px) { .mekl-inl.pl .mekl-sar { position: static; margin-top: 8px; max-height: min(50vh, 400px); box-shadow: none; scroll-margin: 80px 0 24px; } }
.mekl-cipi { display: flex; flex-wrap: wrap; gap: 6px; margin: 0 0 10px; }
.mekl-cip { display: inline-flex; align-items: center; gap: 6px; padding: 4px 4px 4px 8px; border-radius: 10px; font-size: 13px; max-width: 100%;
  background: color-mix(in srgb, var(--d-cf) 12%, transparent); border: 1px solid color-mix(in srgb, var(--d-cf) 30%, transparent); }
.mekl-cip img { width: 18px; height: 18px; object-fit: contain; flex: none; }
.mekl-cip b { font-weight: 700; color: var(--d-t); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; min-width: 0; }
.mekl-cip small { color: var(--d-d); font-size: 11.5px; white-space: nowrap; flex: none; }
a.nav-a.mekl-cip-x { width: 22px; height: 22px; display: grid; place-items: center; border-radius: 7px; font-size: 17px; line-height: 1;
  color: var(--d-d) !important; border-bottom: 0 !important; flex: none; }
a.nav-a.mekl-cip-x:hover { background: rgba(248,113,113,.18); color: var(--d-sark) !important; }
@media (max-width: 760px) {
  .mekl-inl.atv::before { content: ''; position: fixed; inset: 0; z-index: 1000050; background: rgba(2,6,30,.55); }
  html.gaiss .mekl-inl.atv::before { background: rgba(11,31,74,.25); }
  .mekl-inl.atv .mekl-lauks { position: fixed; z-index: 1000060; left: 10px; right: 10px; top: calc((var(--nav-h, 64px) - 46px) / 2);
    border-color: var(--d-c, #22d3ee); box-shadow: 0 10px 30px rgba(0,0,0,.35), 0 0 0 4px rgba(34,211,238,.12); }
  .mekl-inl.atv .mekl-sar { position: fixed; z-index: 1000060; left: 10px; right: 10px; top: calc((var(--nav-h, 64px) + 46px) / 2 + 8px);
    max-height: calc(var(--mekl-vh, 60vh) - (var(--nav-h, 64px) + 46px) / 2 - 18px); }
}
.mekl-inl .mekl-x { visibility: hidden; } .mekl-inl:focus-within .mekl-x, .mekl-inl.atv .mekl-x { visibility: visible; }
@media (prefers-reduced-motion: reduce) { .mekl.atv .mekl-lauks, .mekl.atv .mekl-sar { animation: none; } }

/* ===== (v1.1.67) saites uz profiliem tabulās ===== */
a.nav-a { color: inherit !important; text-decoration: none !important; border-bottom: 0; font-weight: inherit; }
.tb td a.nav-a { font-weight: 600; }
.tb:not(.tb-izv) td:has(a[data-nav]) { cursor: pointer; }      /* (v1.1.162) lapu atver visa šūna, ne tikai vārds */
/* (v1.1.164) spiežams vārds, komanda vai rezultāts visās lapās uzvedas kā poga (Fantasy – kopš v1.1.163): uzbraucot ar peli zem tā parādās gaišs fons,
   teksts krāsu nemaina un nepasvītrojas. nv – vārdi (nav_saite), tkm-l – komandas tabulās, rzb-tm – komandas Results, ks-s / l5s – spēļu rezultāti. */
a:is(.nv, .tkm-l, .rzb-tm, .kn-a, .ks-s, .l5s, .cmp-logo-a, .tb-logo-a), .pf-tk:has(> a.nv), .kj a, .tb .bubble a { --uz: rgba(148,163,184,.17); --sp: rgba(148,163,184,.3); --ap: 4px;
  text-decoration: none !important; border-radius: 7px; transition: background .12s, box-shadow .12s; }
a.rzb-tm { border-radius: 14px; } a:is(.cmp-logo-a, .tb-logo-a) { --ap: 6px; border-radius: 50%; }
@media (hover: hover) {
  a:is(.nv, .tkm-l, .rzb-tm, .kn-a, .ks-s, .l5s, .cmp-logo-a, .tb-logo-a):hover, .kj a:hover, .tb .bubble a:hover, .pf-tk:has(> a.nv):hover, .tb:not(.tb-izv) td:hover .pf-tk:has(> a.nv),
  .tb:not(.tb-izv) td:hover > .fb > a:is(.nv, .tkm-l) { background: var(--uz); box-shadow: 0 0 0 var(--ap) var(--uz); }
  a.nav-a.kt-c.cy:hover { background: rgba(34,211,238,.26); }
}
a:is(.nv, .tkm-l, .rzb-tm, .kn-a, .ks-s, .l5s, .cmp-logo-a, .tb-logo-a):active, .kj a:active, .tb .bubble a:active, .pf-tk:has(> a.nv):active { background: var(--sp) !important; box-shadow: 0 0 0 var(--ap) var(--sp) !important; }
.pf-tk > a.nv, .pf-tk > a.nv:is(:hover, :active) { background: none !important; box-shadow: none !important; }      /* logo un saīsinājums – viena poga */
a:is(.nv, .tkm-l, .rzb-tm, .kn-a, .ks-s, .l5s):focus-visible, .kj a:focus-visible { outline: 2px solid var(--d-c); outline-offset: 4px; }
/* spēles rezultāts – maza poga (agrāk pastāvīgi pasvītrots) */
a:is(.ks-s, .l5s) { padding: 1px 8px; background: var(--d-flise); box-shadow: inset 0 0 0 1px var(--d-b2); white-space: nowrap; } a.ks-s { text-align: center; }
@media (hover: hover) { a:is(.ks-s, .l5s):hover { background: var(--sp); box-shadow: inset 0 0 0 1px var(--d-b); } }
a[data-nav].kal-gaida { animation: kalGaida .9s ease-in-out infinite; }
.tbd-l a.pf-sai { display: inline-flex; padding: 6px 12px; border-radius: 99px; background: rgba(34,211,238,.14); color: var(--d-c) !important;
  font-weight: 700; font-size: 13px; border: 0; }

/* ===== (v1.1.67) profila kartītes ===== */
.pf-hero { position: relative; overflow: hidden; display: flex; align-items: center; gap: 22px; padding: 22px 24px; margin: 0 0 16px;
  border-radius: 22px; background: linear-gradient(135deg, var(--d-kart) 0%, var(--d-galva) 100%); border: 1px solid var(--d-b); box-shadow: var(--d-kart-ena); }
.pf-bg { position: absolute; right: -40px; top: 50%; transform: translateY(-50%); width: 300px; height: 300px; object-fit: contain; opacity: .09; pointer-events: none; }
.pf-foto { position: relative; flex: none; width: 128px; height: 128px; border-radius: 50%; background-color: var(--d-galva); background-size: 140%;
  background-position: 50% 18%; background-repeat: no-repeat; border: 3px solid var(--d-c); box-shadow: 0 0 0 6px rgba(34,211,238,.12); }
.pf-foto.pf-ik { display: grid; place-items: center; color: var(--d-v); border-color: #a78bfa; box-shadow: 0 0 0 6px rgba(167,139,250,.12); }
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
.pf-c.rost { background: rgba(167,139,250,.15); color: var(--d-v); border-color: transparent; }
.pf-c.trauma { background: rgba(239,68,68,.16); color: var(--d-sark); border-color: transparent; }
.pf-c.ser { background: rgba(251,146,60,.16); color: #fb923c; border-color: transparent; }
.pf-c.nak { background: transparent; }
/* (v1.1.117) gaišajā motīvā – iekļautās (style="color:…"; React tās pārraksta kā rgb(…)) spilgtās krāsas tumšākas, lai uz balta fona lasās */
html.gaiss [style^="color: rgb(52, 211, 153)"], html.gaiss [style*="; color: rgb(52, 211, 153)"], html.gaiss [style^="color:#34d399"] { color: #047857 !important; }
html.gaiss [style^="color: rgb(248, 113, 113)"], html.gaiss [style*="; color: rgb(248, 113, 113)"], html.gaiss [style^="color:#f87171"] { color: #b91c1c !important; }
html.gaiss [style^="color: rgb(251, 191, 36)"], html.gaiss [style*="; color: rgb(251, 191, 36)"], html.gaiss [style^="color:#fbbf24"] { color: var(--d-dz) !important; }
html.gaiss [style^="color: rgb(251, 146, 60)"], html.gaiss [style*="; color: rgb(251, 146, 60)"], html.gaiss [style^="color:#fb923c"] { color: var(--d-or) !important; }
html.gaiss [style^="color: rgb(34, 211, 238)"], html.gaiss [style*="; color: rgb(34, 211, 238)"], html.gaiss [style^="color:#22d3ee"] { color: #0e7490 !important; }
html.gaiss [style^="color: rgb(167, 139, 250)"], html.gaiss [style*="; color: rgb(167, 139, 250)"], html.gaiss [style^="color:#a78bfa"] { color: #6d28d9 !important; }
html.gaiss .pf-c.rost { color: #6d28d9; } html.gaiss .pf-c.trauma { color: #b91c1c; } html.gaiss .pf-c.ser { color: var(--d-or); } html.gaiss .pf-c.num { color: #0e7490; }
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
html.gaiss .pf-verd.karsts { color: var(--d-or); } html.gaiss .pf-verd.auksts { color: #0e7490; }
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
.kt-c.z { background: rgba(52,211,153,.15); color: var(--d-zals); } .kt-c.s { background: rgba(248,113,113,.15); color: var(--d-sark); }
a.kt-c.cy, .kt-c.cy { background: rgba(34,211,238,.14); color: var(--d-c) !important; border: 0 !important; }
.kt-c.mini { padding: 2px 7px; font-size: 10.5px; margin-left: 6px; }
.kt-kk { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; margin: 4px 0 14px; }
.kt-k { background: var(--d-kart); border: 1px solid var(--d-b); border-radius: 18px; padding: 14px 16px; min-width: 0; box-shadow: var(--d-kart-ena); box-sizing: border-box; }
.kt-ku { font-size: 10.5px; font-weight: 800; letter-spacing: .14em; text-transform: uppercase; color: var(--d-d); }
.kt-kn { font: 800 25px 'Plus Jakarta Sans', 'Inter', sans-serif; letter-spacing: -.02em; color: var(--d-t); margin-top: 6px; white-space: nowrap; }
.kt-ka { font-size: 12.5px; color: var(--d-d); margin-top: 3px; }
.kt-rk { display: inline-block; margin-top: 8px; font-size: 11.5px; font-weight: 800; padding: 3px 8px; border-radius: 7px; background: rgba(148,163,184,.16); color: var(--d-t); }
.kt-rk.z { background: rgba(52,211,153,.15); color: var(--d-zals); } .kt-rk.s { background: rgba(248,113,113,.15); color: var(--d-sark); }
.kt-f { display: flex; gap: 4px; margin-top: 9px; flex-wrap: wrap; }
.kt-f i { width: 22px; height: 22px; border-radius: 6px; display: grid; place-items: center; font: 800 11px 'Inter', sans-serif; font-style: normal; color: #fff; }
@media (min-width: 641px) { .kt-f { flex-wrap: nowrap; } .kt-f i { flex: 0 1 22px; min-width: 0; } }      /* (v1.1.162) 10 burti vienmēr vienā rindā */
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
.kt-tn { min-width: 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; font-weight: 700; padding: 4px 5px; margin: -4px -5px; }
.kt-tn small { margin-left: 6px; color: var(--d-d); font-weight: 600; font-size: 12px; }
.kt-tv { font-weight: 800; font-variant-numeric: tabular-nums; white-space: nowrap; } .kt-tp { color: var(--d-d); font-size: 13px; }
.kt-tb { height: 8px; border-radius: 99px; background: rgba(148,163,184,.16); overflow: hidden; } .kt-tb i { display: block; height: 100%; background: linear-gradient(90deg, #22d3ee, #34d399); }
.kt-inj > div { display: flex; justify-content: space-between; gap: 10px; padding: 7px 0; border-bottom: 1px solid var(--d-b); font-size: 13.5px; }
.kt-inj > div:last-child { border-bottom: 0; } .kt-inj em { font-style: normal; color: var(--d-sark); font-weight: 700; font-size: 12px; white-space: nowrap; }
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
# (v1.1.159 Fantasy, v1.1.162 visās lapās) tumšajā motīvā – NHL logo tumšam fonam (citādi, piem., TBL un TOR prognozēs gandrīz nav redzami)
DIZAINS4_CSS += "<style>" + "".join(
    f'html:not(.gaiss) img[src$="/{k_}_light.svg"]{{content:url("https://assets.nhle.com/logos/nhl/svg/{k_}_dark.svg")}}' for k_ in da.KOMANDAS) + "</style>"
