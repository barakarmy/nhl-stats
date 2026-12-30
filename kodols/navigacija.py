# NHL stats – kodols/navigacija.py: augšējā josla, izvēlne, skripti.
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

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
    "home": '<path d="M3.5 11 12 4l8.5 7"/><path d="M5.5 9.5V20h13V9.5"/><path d="M10 20v-5h4v5"/>',
    "dashboard": '<rect x="3.5" y="3.5" width="7.5" height="9" rx="1.6"/><rect x="13" y="3.5" width="7.5" height="5.5" rx="1.6"/><rect x="13" y="11" width="7.5" height="9.5" rx="1.6"/><rect x="3.5" y="14.5" width="7.5" height="6" rx="1.6"/>',
    "pickups": '<circle cx="9.5" cy="8" r="3.6"/><path d="M3 20c.6-3.4 3.3-5.5 6.5-5.5s5.9 2.1 6.5 5.5"/><path d="M18.5 8.5v6M15.5 11.5h6"/>',
    "my-team": '<circle cx="9" cy="8" r="3.4"/><path d="M2.8 19.5c.6-3.3 3.2-5.3 6.2-5.3s5.6 2 6.2 5.3"/><circle cx="17" cy="9" r="2.6"/><path d="M16.2 14.3c2.6-.3 4.6 1.4 5 4.2"/>',
    "fantasy-card": '<rect x="3.5" y="4.5" width="17" height="15" rx="2.5"/><circle cx="9" cy="11" r="2.4"/><path d="M5.8 16.6c.5-1.7 1.7-2.6 3.2-2.6s2.7.9 3.2 2.6M14 10h4M14 13.5h4"/>',
    "trade-analyzer": '<path d="M4 8h13l-3.5-3.5M20 16H7l3.5 3.5"/>',
    "trade-targets": '<path d="M7 4v16M3.5 16.5 7 20l3.5-3.5"/><path d="M17 20V4M13.5 7.5 17 4l3.5 3.5"/>',
    "weekly-schedule": '<rect x="3.5" y="5" width="17" height="15.5" rx="2.5"/><path d="M3.5 10h17M8 3v4M16 3v4M7.5 14h2M11 14h2M14.5 14h2M7.5 17h2M11 17h2"/>',
    "pricing": '<path d="M3.5 12.5V4.5h8l9 9-8 8z"/><circle cx="8" cy="9" r="1.6"/>',
    "fantasy-guide": '<path d="M12 6.5C10 4.9 7.200 4.500 4 4.700v13.600c3.200-.2 6 .2 8 1.800 2-1.600 4.800-2 8-1.800V4.700c-3.200-.2-6 .2-8 1.800zM12 6.500v13.600"/>',
    "fantasy": '<path d="M8 4h8v5a4 4 0 0 1-8 0z"/><path d="M8 6H5.5a2.5 2.5 0 0 0 2.6 3.6M16 6h2.5a2.5 2.5 0 0 1-2.6 3.6M12 13v4M8.5 21h7M9.5 17h5"/>',
}
NAV_GRUPU_IK = {"Teams & Players": "_komandas", "Statistika": "_statistika"}
NAV_ISIE = {"Fantasy guide": "Guide"}       # īsāks nosaukums joslā (izvēlnē paliek pilnais)
NAV_APRAKSTI = {        # īss apraksts zem nosaukuma izkrītošajā izvēlnē (datorā)
    "standings": "Standings and team metrics",
    "compare": "Two teams side by side",
    "team": "One team in detail",
    "periods": "Goals and shots by period",
    "form": "Last 5 / 10 games, trends",
    "xg": "Expected goals, shot quality, GSAx",
    "over-under": "Totals 4.5 · 5.5 · 6.5 by team",
    "powerplay": "PP %, chances, goals",
    "penalty-kill": "PK %, shorthanded goals against",
    "ot-so": "Overtime and shootout records",
    "penalties": "Minors drawn and taken",
    "back-to-back": "Rest days and travel",
    "players": "Player stats and leaders",
    "referees": "Referees and their tendencies",
    "facts": "Comebacks, first goals and more",
    "my-team": "Matchup, tasks and lineup by day",
    "fantasy-card": "Form, last 10 games, signals",
    "trade-targets": "Goals vs expected goals – who is due",
    "trade-analyzer": "Rest-of-season value of both sides",
    "fantasy-guide": "How every page works",
}
NAV_APAKSA = {"Karstākie spēlētāji": "h", "Prognozes": "h", "Līgas pārskats": "t", "Teams & Players": "t", "Statistika": "s"}     # pārējās – "m" (Citas)
# Fantasy sadaļa (kopš v1.1.78): apakšējā joslā Home · Overview · Pickups (izvēlne) · Buy/Sell · Schedule
# kopš v1.1.79: Home · Overview · My team (izvēlne) · Pickups (izvēlne) · More (Buy low · Sell high, Schedule)
NAV_APAKSA_FANTASY = {"Overview": "h", "My team": "t", "Pickups": "h", "Trade": "m", "Schedule": "m", "Fantasy guide": "m"}      # (v1.1.169) Pickups – viena lapa
NAV_TB_FANTASY = {"fantasy": "Overview", "trade-targets": "Trade", "weekly-schedule": "Schedule", "fantasy-guide": "Guide"}       # īsie nosaukumi apakšējā joslā
NAV_GRUPU_IK["My team"] = "_komandas"
NAV_GRUPU_IK["Trade"] = "trade-targets"

# Kanāla ripa (logo C variants: ciāna krāsās), tā pati, kas maketos
RIPA_SVG = ('<svg class="ripa" width="42" height="36" viewBox="0 0 52 44" aria-hidden="true"><ellipse class="ripa-ena" cx="26" cy="31" rx="24" ry="9.5"/>'
            '<path d="M3 15v12a23 10 0 0 0 46 0V15z" fill="#0891b2"/><path d="M3 19.5a23 10 0 0 0 46 0v4.2a23 10 0 0 1-46 0z" fill="#0e7490"/>'
            '<ellipse cx="26" cy="15" rx="23" ry="10" fill="#67e8f9" stroke="#a5f3fc" stroke-width="1"/>'
            '<path d="M19.5 9.2h13v2.3h-8.6l4 2.9-4 2.9h8.8v2.3H19.5v-2.1l5-3.1-5-3.1z" fill="#000039"/></svg>')


# (v1.1.179) logo vārds aiz "ICE MATH" katrai sadaļai; pamatlapā, cenu lapā un kājenē – Hockey
ZIMOLA_VARDI = {"statistics": "Stats", "predictions": "Picks", "fantasy": "Fantasy"}


def zimola_vards(lapa):
    return ZIMOLA_VARDI.get(lapas_sadala(lapa), "Hockey")


def zimola_html(vards):
    return f'<div><span class="t2">ICE MATH</span><span class="t1">{_html.escape(vards)}</span></div>'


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
  --nav-izv-fons: rgba(6,10,48,.97); --nav-ik-fons: rgba(34,211,238,.12); --nav-ik: #67e8f9; --nav-apr: rgba(232,237,247,.6);
  --nav-flise: rgba(255,255,255,.04); --nav-cips: rgba(255,255,255,.05); --nav-fons-aizsegs: rgba(0,0,22,.60); --nav-ena: 0 20px 48px rgba(0,0,20,.60); }
html.gaiss { --nav-fons: rgba(255,255,255,.80); --nav-mala: rgba(11,31,74,.09); --nav-t: rgba(11,31,74,.76); --nav-t-akt: #0b1f4a;
  --nav-akt-fons: rgba(8,145,178,.10); --nav-akt-loks: rgba(8,145,178,.32); --nav-akc: #0b6680; --nav-hover: rgba(11,31,74,.05);
  --nav-izv-fons: rgba(255,255,255,.98); --nav-ik-fons: rgba(8,145,178,.10); --nav-ik: #0e7490; --nav-apr: rgba(11,31,74,.69);
  --nav-flise: rgba(11,31,74,.035); --nav-cips: rgba(255,255,255,.75); --nav-fons-aizsegs: rgba(11,31,74,.28); --nav-ena: 0 20px 48px rgba(11,31,74,.18); }
@media (max-width: 1240px) { :root { --nav-h: 58px; } }
@media (max-width: 768px) { :root { --nav-pad: 1rem; } }

/* (v1.1.184) drošībai: pārslēdzot lapu vai cilni, vecās lapas stils pazūd mirkli pirms satura – bez šī logo, foto un ikonas uz brīdi izplestos pa visu
   ekrānu. :where = nulles svars, tāpēc jebkurš parastais izmērs ir stiprāks */
:where(img[src*="/logos/nhl/"]) { width: 24px; height: 24px; object-fit: contain; }
:where(img[src*="/mugs/nhl/"]) { width: 36px; height: 36px; object-fit: cover; border-radius: 50%; }
:where(.stApp svg:not([width])) { width: 20px; height: 20px; }
/* tukšie elementi (tikai <style>) un fiksētās joslas ietvars neaizņem vietu lapas augšā */
.stApp [data-testid="stElementContainer"]:has(> [data-testid="stMarkdown"] [data-testid="stMarkdownContainer"] > style:only-child) { display: none !important; }
.stApp [data-testid="stLayoutWrapper"]:has(> :is(.st-key-topbar, .st-key-nav_skripts, .st-key-auth_krat, .st-key-auth_lasit)) {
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

/* ----- zīmols: ripa + ICE MATH + sadaļas vārds (HOCKEY, STATS, PICKS, FANTASY – kopš v1.1.179); neredzama saite pāri visam zīmolam (ved uz pamatlapu) ----- */
.st-key-brand { position: relative; gap: 0 !important; }
.zim { display: flex; align-items: center; gap: 10px; white-space: nowrap; }
.zim .ripa { width: 42px; height: 36px; display: block; flex: none; }
.zim .ripa-ena { fill: rgba(0,0,20,.45); } html.gaiss .zim .ripa-ena { fill: rgba(11,31,74,.16); }
.zim .t2, .zim .t1 { display: block; font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif; font-weight: 800; line-height: 1; }
.zim .t2 { font-size: 18px; letter-spacing: .005em; word-spacing: .08em; color: var(--nav-t-akt); }
.zim .t1 { margin-top: 5px; font-size: 10px; letter-spacing: .3em; text-transform: uppercase; color: var(--nav-ik); }
.st-key-brand [data-testid="stElementContainer"]:has([data-testid="stPageLink"]) { position: absolute !important; inset: 0; z-index: 2; opacity: 0 !important; }
.st-key-brand a[data-testid="stPageLink-NavLink"], .st-key-brand a[data-testid="stPageLink-NavLink"] * { color: transparent !important; }   /* (v1.1.117) "Home" nekad neredzams (arī pārlādes laikā) */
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
/* (v1.1.128) "Updated" čipa saraksts (variants A) */
.cips.atj { position: relative; cursor: pointer; outline: none; }
.cips .dot.o, .cips .dot.o::after { background: #64748b; box-shadow: none; animation: none; }
.atj-pop { display: none; position: absolute; top: calc(100% + 8px); right: 0; z-index: 1100; width: 330px; white-space: normal; cursor: default;
  background: var(--nav-izv-fons, #121c52); -webkit-backdrop-filter: blur(22px); backdrop-filter: blur(22px); border: 1px solid var(--nav-mala);
  border-radius: 14px; padding: 12px 14px; box-shadow: var(--nav-ena, 0 12px 30px rgba(0,0,0,.45)); font-size: 12.5px; color: var(--nav-t-akt, var(--nav-t)); }
.atj-pop::before { content: ""; position: absolute; left: 0; right: 0; top: -10px; height: 10px; }
.cips.atj:hover .atj-pop, .cips.atj:focus .atj-pop, .cips.atj:focus-within .atj-pop { display: block; }
.atj-v { display: block; font-size: 10.5px; font-weight: 800; letter-spacing: .12em; text-transform: uppercase; color: var(--nav-apr, var(--nav-t)); margin-bottom: 6px; }
.atj-r { display: flex; align-items: center; gap: 8px; padding: 6px 0; border-top: 1px solid var(--nav-mala); }
.atj-v + .atj-r { border-top: 0; }
.atj-r .g { width: 7px; height: 7px; border-radius: 50%; background: #34d399; flex: none; } .atj-r .g.o { background: #64748b; }
.atj-r .n { flex: 1; min-width: 0; } .atj-r .h { font-weight: 700; font-variant-numeric: tabular-nums; white-space: nowrap; }
.atj-r .s { color: var(--nav-apr, var(--nav-t)); font-size: 11.5px; white-space: nowrap; min-width: 64px; text-align: right; }
.atj-r .adm { font-size: 9.5px; font-weight: 800; color: #fbbf24; border: 1px solid rgba(251,191,36,.45); border-radius: 5px; padding: 0 4px; margin-left: 6px; }
html.gaiss .atj-r .adm { color: var(--d-dz); border-color: rgba(180,83,9,.45); }
.atj-ft { display: block; margin-top: 6px; font-size: 11px; color: var(--nav-apr, var(--nav-t)); }
.cips.atj.izv .atj-pop { left: 0; right: auto; width: min(400px, calc(100vw - 58px)); }
.cips.atj.izv:is(:hover, :focus, :focus-within) .atj-pop { display: none; } .cips.atj.izv.atv .atj-pop { display: block; }   /* (v1.1.130) izvēlnē – ar pieskārienu */
.tema-poga, .izv-poga { position: relative; width: 38px; height: 38px; flex: none; display: inline-grid; place-items: center; padding: 0; cursor: pointer;
  border-radius: 11px; border: 1px solid var(--nav-mala); background: var(--nav-cips); color: var(--nav-t); transition: color .15s ease, background .15s ease; }
.tema-poga:hover, .izv-poga:hover { color: var(--nav-t-akt); background: var(--nav-hover); }
.tema-poga:focus-visible, .izv-poga:focus-visible, .tbg:focus-visible { outline: 2px solid var(--nav-akc); outline-offset: 2px; }
.tema-poga svg, .izv-poga svg { width: 18px; height: 18px; display: block; }
.tema-poga .s { display: none; } html.gaiss .tema-poga .s { display: block; } html.gaiss .tema-poga .m { display: none; }
.izv-poga { display: none; }
.izv-fons { display: none; }
/* ----- iestatījumi (kopš v1.1.83): zobrata poga joslā → panelis (motīvs, tabulu kustība, skats telefonā). Glabājas pārlūkā. ----- */
.nav-lab .mekl { margin-right: 0; } .nav-lab > * { flex: none; }
.iest-pan { display: none; position: fixed; z-index: 1000070; top: calc(var(--nav-h, 64px) + 8px); right: var(--iest-r, 12px);
  width: min(340px, calc(100vw - 24px)); padding: 14px 16px 16px; border-radius: 18px; border: 1px solid var(--nav-mala);
  background: var(--nav-izv-fons, #0c1366); -webkit-backdrop-filter: blur(22px); backdrop-filter: blur(22px); box-shadow: 0 18px 50px rgba(0,0,0,.45);
  font-family: 'Inter', system-ui, sans-serif; color: var(--nav-t-akt); }
html:not(.gaiss) .iest-pan { background: #0c1366; } html.gaiss .iest-pan { background: #ffffff; box-shadow: 0 18px 50px rgba(11,31,74,.18); }
.iest-pan.atv { display: block; animation: iest-in .16s ease-out; }
@keyframes iest-in { from { opacity: 0; transform: translateY(-6px); } to { opacity: 1; transform: none; } }
.iest-gal { display: flex; align-items: center; justify-content: space-between; font-size: 16px; font-weight: 800; margin-bottom: 6px; }
.iest-x { width: 32px; height: 32px; border-radius: 10px; border: 1px solid var(--nav-mala); background: var(--nav-cips); color: var(--nav-t); cursor: pointer;
  font-size: 18px; line-height: 1; display: grid; place-items: center; padding: 0; }
.iest-r { display: flex; align-items: center; justify-content: space-between; gap: 12px; padding: 12px 0; border-top: 1px solid var(--nav-mala); }
.iest-r:first-of-type { border-top: 0; }
.iest-r > span { font-size: 14px; font-weight: 700; } .iest-r small { display: block; margin-top: 2px; font-size: 12px; font-weight: 500; color: var(--nav-t); line-height: 1.35; }
.iest-seg { display: inline-flex; flex: none; padding: 3px; border-radius: 11px; background: var(--nav-cips); border: 1px solid var(--nav-mala); }
.iest-seg button { border: 0; background: none; color: var(--nav-t); font: 600 12.5px 'Inter', sans-serif; padding: 6px 10px; border-radius: 8px; cursor: pointer; }
.iest-seg button.akt { background: var(--nav-akt-fons, rgba(34,211,238,.16)); color: var(--nav-t-akt); box-shadow: inset 0 0 0 1px var(--nav-akt-loks, rgba(34,211,238,.4)); }
.iest-sl { position: relative; flex: none; width: 44px; height: 26px; border-radius: 99px; border: 0; padding: 0; cursor: pointer; background: rgba(148,163,184,.35);
  transition: background .15s ease; }
.iest-sl::after { content: ""; position: absolute; top: 3px; left: 3px; width: 20px; height: 20px; border-radius: 50%; background: #fff; transition: transform .15s ease;
  box-shadow: 0 1px 3px rgba(0,0,0,.3); }
.iest-sl[aria-checked="true"] { background: #22d3ee; } .iest-sl[aria-checked="true"]::after { transform: translateX(18px); }
.iest-skats { display: none; } .iest-pan.skar .iest-skats { display: flex; }
.iest-pan:not(.skar) .iest-dat { display: block; } .iest-dat { display: none; font-size: 12px; color: var(--nav-t); line-height: 1.4; padding-top: 10px; border-top: 1px solid var(--nav-mala); }
.iest-poga svg { width: 19px; height: 19px; }
.tema-vieta { display: inline-flex; }
.tema-poga.iest-poga { width: auto; display: inline-flex; align-items: center; gap: 7px; padding: 0 10px 0 9px; }
.iest-pl { font: 800 10px 'Inter', sans-serif; letter-spacing: .1em; text-transform: uppercase; padding: 3px 6px; border-radius: 6px; line-height: 1; }
.iest-pl.pl-free { color: var(--nav-t); background: rgba(148,163,184,.18); }
.iest-pl.pl-pro { color: #22d3ee; background: rgba(34,211,238,.14); }
.iest-pl.pl-admin { color: #fbbf24; background: rgba(251,191,36,.15); }
html.gaiss .iest-pl.pl-pro { color: #0e7490; } html.gaiss .iest-pl.pl-admin { color: var(--d-dz); }
@media (max-width: 350px) { .st-key-topbar .iest-pl { display: none; } }       /* (v1.1.179) ļoti šauros telefonos – lai logo un pogas ietilpst */
.iest-konts > span b { color: #fbbf24; font-weight: 800; }
.iest-iziet { flex: none; border: 1px solid var(--nav-mala); background: var(--nav-cips); color: var(--nav-t-akt); font: 700 12.5px 'Inter', sans-serif;
  padding: 7px 12px; border-radius: 10px; cursor: pointer; }
.iest-iziet:hover { background: rgba(248,113,113,.14); border-color: rgba(248,113,113,.45); color: #f87171; }
.iest-iziet.ieiet { background: #22d3ee; border-color: #22d3ee; color: #04263a; } .iest-iziet.ieiet:hover { background: #67e8f9; color: #04263a; }
@media (max-width: 640px) { .iest-pan { left: 12px; right: 12px !important; width: auto; }
  .iest-skats { flex-wrap: wrap; } .iest-skats > span { flex: 1 1 100%; } .iest-skats .iest-seg { flex: 1 1 100%; } .iest-skats .iest-seg button { flex: 1; } }
/* (v1.1.187) ziņas telefonā: paskaidrojuma panelis ārpus Ice Math lietotnes (lietotnē telefonā panelis ir ikonas lapā) */
.zin-pan { width: min(380px, calc(100vw - 24px)); max-height: calc(100vh - 24px); overflow: auto; } .zin-pan p, .zin-pan li { margin: 0; font-size: 13px; line-height: 1.45; color: var(--nav-t); } .zin-pan b { color: var(--nav-t-akt); }
.zin-pan ol { margin: 8px 0 0; padding-left: 20px; display: grid; gap: 5px; } .zin-pan .zin-s { margin-top: 10px; padding-top: 12px; border-top: 1px solid var(--nav-mala); }
.zin-pan a { display: inline-block; margin-top: 10px; font-size: 13px; font-weight: 700; color: var(--nav-akc) !important; text-decoration: none !important; }
.zin-pan .iest-r + .iest-r { border-top: 1px solid var(--nav-mala); } .zin-pan .iest-gal + p { margin-bottom: 10px; } .zin-pan .iest-r > div { display: flex; gap: 6px; flex: none; }
.zin-b { flex: none; border: 1px solid var(--nav-mala); background: var(--nav-cips); color: var(--nav-t-akt); font: 700 12.5px 'Inter', sans-serif; padding: 7px 11px; border-radius: 10px; cursor: pointer; }
.zin-b:hover { border-color: var(--nav-akc); } .zin-b[disabled] { opacity: .55; cursor: default; } .zin-pan .zin-z { margin-top: 8px; font-weight: 700; color: var(--nav-t-akt); } .zin-pan .zin-z:empty { display: none; }
.iest-zin { display: none; } .iest-pan.zin .iest-zin { display: flex; }
@media (max-width: 640px) { .zin-pan { width: auto; top: auto !important; bottom: calc(84px + env(safe-area-inset-bottom)); max-height: calc(100vh - 108px - env(safe-area-inset-bottom)); } }
.kj a.kj-skats { display: none; color: var(--d-c) !important; font-weight: 700; cursor: pointer; text-decoration: none; }      /* (v1.1.179) datorā tiešām paslēpts */
html.skar .kj a.kj-skats { display: inline-flex; }

/* (v1.1.180) kamēr ielādējas cita lapa, josla nedzēšas (Streamlit vecos elementus padara blāvus) */
.st-key-topbar [data-stale="true"] { opacity: 1 !important; transition: none !important; }

/* (v1.1.181) telefonā: spēlētāja vārds paliek redzams zem joslas, kad kartītes augša ir aizritināta (skripts: vards) */
.nhl-vards { display: none; }
@media (max-width: 760px) {
  /* (v1.1.182) sākas 3 px zem joslas malas: joslas apakšējā 1 px līnija ir puscaurspīdīga, un caur to spīdēja ritināmais teksts */
  .nhl-vards { display: flex; align-items: baseline; gap: 7px; position: fixed; z-index: 999; top: calc(var(--nav-h) - 3px); left: 0; right: 0; box-sizing: border-box; padding: 9px var(--nav-pad); cursor: pointer;
    background: #02043b; border-bottom: 1px solid var(--nav-mala); white-space: nowrap;      /* joslas krāsa, tikai necaurspīdīga – lai vārds vienmēr skaidri lasāms */
    font: 600 15px/1.2 'Plus Jakarta Sans', 'Inter', sans-serif; opacity: 0; visibility: hidden; transition: opacity .16s, visibility 0s .16s; -webkit-tap-highlight-color: transparent; }
  html.gaiss .nhl-vards { background: #fbfcff; } .nhl-vards.red { opacity: 1; visibility: visible; transition: opacity .16s; }
  .nhl-vards span { flex: none; color: var(--d-d); } .nhl-vards b { min-width: 0; overflow: hidden; text-overflow: ellipsis; font-weight: 800; font-size: 20px; letter-spacing: -.03em; text-transform: uppercase; color: var(--d-t); }
  .nhl-vards.fc { gap: 5px; font-size: 20px; font-weight: 300; letter-spacing: -.02em; } .nhl-vards.fc span { color: var(--d-t); } .nhl-vards.fc b { text-transform: none; letter-spacing: -.02em; }
  .nhl-vards.logs { top: 0; padding: 10px 26px 11px; background: #0b1150; }
}

/* ----- apakšējā josla (tikai telefonā) ----- */
.st-key-tabbar { display: none !important; }

/* ===== Planšete un telefons: josla – zīmols, motīva poga, ☰; saites – izvēlnes lapā ===== */
@media (max-width: 1240px) {
  .st-key-topbar { gap: .6rem !important; }
  .zim .ripa { width: 38px; height: 32px; } .zim .t2 { font-size: 17px; } .zim .t1 { font-size: 9.5px; }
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
    display: flex !important; align-items: center; gap: 12px; min-height: 60px; padding: 10px 12px !important; border-radius: 14px !important;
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
  .st-key-tabbar { display: grid !important; grid-auto-flow: column; grid-auto-columns: minmax(0, 1fr); gap: 0 !important; position: fixed !important; z-index: 1001;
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
  .st-key-topbar .st-key-tabbar a[data-testid="stPageLink-NavLink"] { color: var(--nav-t) !important; } .st-key-topbar .st-key-tabbar [class*="-akt"] a[data-testid="stPageLink-NavLink"] { color: var(--nav-t-akt) !important; }
  .st-key-topbar .st-key-tabbar a[data-testid="stPageLink-NavLink"] :is(span, div, p) { font-family: Inter, sans-serif !important; color: inherit !important; }      /* (v1.1.169) lapas un izvēlnes – vienāds uzraksts */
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
    rits = lv(tagad).replace(hour=DATU_ATJAUNINASANA_LV[0][0], minute=DATU_ATJAUNINASANA_LV[0][1], second=0, microsecond=0)
    for d_ in (0, 1):
        for h, m in DATU_ATJAUNINASANA_LV:
            kandidati.append((lv(tagad) + timedelta(days=d_)).replace(hour=h, minute=m, second=0, microsecond=0))
        if d_ or (atjaun is not None and atjaun >= rits):                  # (v1.1.161) rīta atjaunošana ir notikusi – rezerve vairs nav "nākamā"
            continue
        for h, m in DATU_ATJAUNINASANA_UTC:
            kandidati.append(lv((tagad + timedelta(days=d_)).replace(hour=h, minute=m, second=0, microsecond=0)))
    nak = min(k for k in kandidati if k > lv(tagad))
    return atjaun, nak


@st.cache_data(show_spinner=False, ttl=60)
def _atjaunosanas_saraksts():
    """(v1.1.128) Katra datu veida pēdējā atjaunošana (UTC): [(nosaukums, laiks, tikai_adminam)]. Avoti – faili, ko raksta GitHub Actions."""
    import json as _json
    r = []
    def _ts(v):
        try:
            t = pd.Timestamp(v)
            return t if t.tzinfo else t.tz_localize("UTC")
        except Exception:
            return None
    def _json_laiks(fails, lauks):
        c = da.DATU_MAPE / fails
        try:
            return _ts(_json.loads(c.read_text(encoding="utf-8"))[lauks]) if c.exists() else None
        except Exception:
            return None
    def _csv_max(fails, kol):
        c = da.DATU_MAPE / fails
        try:
            if not c.exists():
                return None
            x = pd.to_datetime(pd.read_csv(c, usecols=[kol], encoding="utf-8-sig")[kol], utc=True, errors="coerce").max()
            return None if pd.isna(x) else x
        except Exception:
            return None
    r.append(("Starting goalies", _csv_max("vartsargi_sakuma.csv", "ielade"), False))
    r.append(("Referees", _csv_max("tiesnesi_planotie.csv", "atjaunots_utc"), False))
    r.append(("Odds", _json_laiks("koeficienti_meta.json", "ielade"), True))
    dien = _json_laiks("pedeja_atjaunosana.json", "utc")       # ikdienas darbs: statistika, prognozes un ESPN rostered %
    r.append(("Stats & predictions", dien, False))
    r.append(("ESPN rostered %", dien, False))
    return [x for x in r if x[1] is not None]


def _atj_laiks(t, tagad):
    """Rīgas laiks "19:05" (v1.1.141: bez "yesterday" / datuma – cik sen, redzams blakus ailē "16 h ago")."""
    return t.tz_convert(da.LV_TZ).strftime("%H:%M")


def _atj_pirms(t, tagad):
    m = max(0, int((tagad - t).total_seconds() // 60))
    if m < 1:
        return "just now"
    if m < 60:
        return f"{m} min ago"
    h = m // 60
    return f"{h} h ago" if h < 48 else f"{h // 24} days ago"


def _atjaunots_html(ar_nakamo=False):
    """(v1.1.128) Čips "Updated 19:05" – jaunākā atjaunošana no visiem datiem; uzbraucot / uzspiežot – saraksts pēc svaiguma
    (variants A). Odds rinda – tikai admin plānā. ar_nakamo – izvēlnes (telefona) versija: saraksts atveras zem čipa."""
    try:
        adm = lietotaja_plans() == "admin"
        r = sorted([x for x in _atjaunosanas_saraksts() if adm or not x[2]], key=lambda x: x[1], reverse=True)
    except Exception:
        return ""
    if not r:
        return ""
    tagad = pd.Timestamp.now(tz=da.LV_TZ)
    jaun = r[0][1]
    svaigs = (tagad - jaun).total_seconds() < 2 * 3600
    e = _html.escape
    rindas = "".join(
        f'<span class="atj-r"><i class="g{"" if (tagad - t).total_seconds() < 2 * 3600 else " o"}"></i><span class="n">{e(n)}'
        f'{"<span class=adm>ADMIN</span>" if a_ else ""}</span><span class="h">{e(_atj_laiks(t, tagad))}</span>'
        f'<span class="s">{e(_atj_pirms(t, tagad))}</span></span>' for n, t, a_ in r)
    return (f'<span class="cips atj{" izv" if ar_nakamo else ""}" tabindex="0" role="button" aria-label="Data updates">'
            f'<i class="dot{"" if svaigs else " o"}"></i><span class="cips-t">Updated {e(_atj_laiks(jaun, tagad))}</span>'
            f'<span class="atj-pop"><span class="atj-v">Data updates · Riga time</span>{rindas}'
            f'<span class="atj-ft">Refresh the page to load the latest data.</span></span></span>')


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
                r.append(f'[class*="st-key-navs-{i}-"] {{ --ik: {_ik_url(url)}; }} [class*="st-key-tbl-u{i}"] {{ --ik: {_ik_url(url)}; }}')
    r.append(f'[class*="st-key-tbl-h0"] {{ --ik: {_ik_url("hot-players")}; }} [class*="st-key-tbl-h1"] {{ --ik: {_ik_url("predictions")}; }}')
    r.append(f'[class*="st-key-tbl-home"] {{ --ik: {_ik_url("home")}; }} [class*="st-key-tbl-st"] {{ --ik: {_ik_url("_statistika")}; }} '
             f'[class*="st-key-tbl-fan"] {{ --ik: {_ik_url("fantasy")}; }} [class*="st-key-navs-x0"] {{ --ik: {_ik_url("_statistika")}; }} '
             f'[class*="st-key-navs-x1"] {{ --ik: {_ik_url("predictions")}; }} [class*="st-key-navs-x2"] {{ --ik: {_ik_url("fantasy")}; }} '
             f'[class*="st-key-navs-x3"] {{ --ik: {_ik_url("pricing")}; }}')
    r.append(f'.tbg[data-izv="t"] {{ --ik: {_ik_url("_komandas")}; }} .tbg[data-izv="s"] {{ --ik: {_ik_url("_statistika")}; }} '
             f'.tbg[data-izv="m"] {{ --ik: {_ik_url("_citas")}; }}')
    return "<style>\n" + "\n".join(r) + "\n</style>"


IEST_POGA_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/></svg>'     # (v1.1.90) iestatījumu zobrats – HTML joslā (nevis skripta veidots)
PLANA_ZIME = {"free": ("Free", "free"), "admin": ("Admin", "admin")}          # plāns → (zīme uz pogas, krāsas klase); citi – "Pro"
IZV_POGA_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg>'


# (v1.1.180) Pēdējais stils joslas CSS blokā: kad tas ir pārlūkā, ir ielādējies viss lapas izskats un saturu drīkst rādīt (parole_navigacija.py: IELADES_SKRIPTS)
IELADES_BEIGAS = '<style class="lp-css">.lp-css { display: none; }</style>'


def augseja_josla(aktiva):
    """Fiksēta josla augšā: zīmols, saites (grupām – izkrītošā izvēlne), čips "Atjaunots", motīva poga (to ievieto skripts), ☰;
    telefonā arī apakšējā josla. Visas saites ir st.page_link (pāreja starp lapām bez lapas pārlādes)."""
    st.session_state["_cilnes_nos"] = f"Ice Math {zimola_vards(aktiva)}"        # (v1.1.179) cilnes virsraksts tāds pats kā logo
    st.set_page_config(page_title=st.session_state["_cilnes_nos"])
    _str_css = SADALU_STRUKTURA.get(lapas_sadala(aktiva)) or STRUKTURA
    st.markdown(NAV_CSS.replace("__CHEV__", _ik_url("_chev")) + "\n" + _nav_ikonu_css(_str_css) + "\n" + DIZAINS_CSS + "\n" + PROGN_CSS + "\n" + DIZAINS3_CSS + "\n" + DIZAINS4_CSS
                + "\n" + str(globals().get("SPP_CSS") or "")      # (v1.1.184) Player picks stils paliek arī brīdī, kad lapu pārslēdz (prognozes.py)
                + "\n" + IELADES_BEIGAS, unsafe_allow_html=True)
    apakssadala = {}                                  # apakšējās joslas poga → vai aktīvā lapa pieder tai
    # kopš v1.1.73: sadaļa – pamatlapa / Predictions / Fantasy (josla: saites starp sadaļām) vai statistika (pilnā izvēlne);
    # kopš v1.1.75 – pēc lapas sadaļas (LAPU_SADALA); izslēgtās sadaļas (NHL_SADALAS) joslā netiek rādītas
    sadala = "stats" if lapas_sadala(aktiva) == "statistics" else "cits"
    # kopš v1.1.78: sadaļām ar savu joslu (SADALU_STRUKTURA: statistika, fantasy) – to izvēlnes; citur – saites starp sadaļām
    struktura = SADALU_STRUKTURA.get(lapas_sadala(aktiva)) or []
    fantasy_josla = lapas_sadala(aktiva) == "fantasy" and bool(struktura)
    nav_apaksa = NAV_APAKSA_FANTASY if fantasy_josla else NAV_APAKSA
    if fantasy_josla:
        sadala = "stats"                              # tā pati pilnā josla (izvēlnes), tikai ar Fantasy lapām
    pedejais = len(struktura) - 1
    sadalu_saites = [(i, lp_, nos_) for i, (s_, nos_) in enumerate((("statistics", "Statistics"), ("predictions", "Predictions"), ("fantasy", "Fantasy")))
                     if (lp_ := SADALU_LAPAS.get(s_)) is not None] + [(3, PRICING_LAPA, "Pricing")]       # (v1.1.94) Pricing – pamatlapas joslā
    # kopš v1.1.76: meklētājs (lupa) – tikai sadaļās, kurām tas paredzēts (MEKLESANAS_SADALAS); pamatlapā un Predictions – nav
    ar_meklesanu = STATS_IR and lapas_sadala(aktiva) in MEKLESANAS_SADALAS
    with st.container(key="topbar"):
        with st.container(key="brand"):
            st.markdown(f'<div class="zim">{RIPA_SVG}{zimola_html(zimola_vards(aktiva))}</div>', unsafe_allow_html=True)
            st.page_link(SAKUMS, label="Home")                # kopš v1.1.73 zīmols ved uz pamatlapu
        with st.container(key="navlinks"):            # datorā – saišu rinda; planšetē / telefonā – izvēlnes lapa (☰)
            st.markdown('<div class="izv-galva"><b>Menu</b><span class="izv-x" role="button" aria-label="Close">×</span></div>',
                        unsafe_allow_html=True)
            for i, lp_, nos_ in sadalu_saites:
                if sadala == "stats":                     # statistikas sadaļā – tās izvēlnes (sadaļas maina zīmols → pamatlapa)
                    break
                with st.container(key=f"navs-x{i}-fm" + ("-akt" if lp_.title == aktiva.title else "")):
                    st.page_link(lp_, label=nos_)
            for i, (tips, nosaukums, saraksts) in enumerate(struktura if sadala == "stats" else []):
                fx = nav_apaksa.get(nosaukums, "m")
                if tips == "lapa":
                    akt = saraksts[0][1].title == aktiva.title
                    apakssadala[fx] = apakssadala.get(fx, False) or akt
                    with st.container(key=f"navs-{i}-f{fx}" + ("-akt" if akt else "")):
                        st.page_link(saraksts[0][1], label=NAV_ISIE.get(nosaukums, nosaukums))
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
            # (v1.1.90) konta + iestatījumu poga: zobrats un plāna zīme (Free / Pro / Admin) – visos plānos, visās lapās;
            # HTML joslā (agrāk skripts ielika pogu, un pēc pārejas uz citu sadaļu React to pārvietoja paslēptā elementā)
            _plans = lietotaja_plans()
            _zime, _zkl = PLANA_ZIME.get(_plans, ("Pro", "pro"))
            _plans_nos = {"full": "Pro (full access)", "admin": "Admin", "free": "Free", "pro": "Pro"}.get(_plans, PLANU_NOSAUKUMI.get(_plans, _plans))
            _iest = (f'<span class="tema-poga iest-poga" role="button" tabindex="0" aria-haspopup="dialog" aria-expanded="false" '
                     f'aria-label="Settings · plan {_html.escape(_zime)}" title="Settings · plan {_html.escape(_zime)}">{IEST_POGA_SVG}'
                     f'<span class="iest-pl pl-{_zkl}">{_html.escape(_zime)}</span></span>')
            st.markdown(f'<div class="nav-lab">{_atjaunots_html()}{MEKL_POGA_HTML if ar_meklesanu else ""}'
                        f'<span class="tema-vieta" data-plans="{_html.escape(_plans)}" data-plans-nos="{_html.escape(_plans_nos)}"'
                        f'{" data-viesis=1" if st.session_state.get("viesis") else ""}{" data-zin=1" if "fan_zin_ir" in globals() and fan_zin_ir() else ""}>{_iest}</span>'
                        f'<span class="izv-poga" tabindex="0" role="button" aria-label="Menu" aria-expanded="false">{IZV_POGA_SVG}</span>'
                        f'<div class="izv-fons"></div></div>', unsafe_allow_html=True)
        with st.container(key="tabbar"):              # telefonā: apakšējā josla
            with st.container(key="tbl-home" + ("-akt" if aktiva.title == SAKUMS.title else "")):
                st.page_link(SAKUMS, label="Home")
            if fantasy_josla:                         # Fantasy: Overview · My team (izvēlne) · Pickups · More (Trade, Schedule)
                ir_m = False
                for i, (tips, nosaukums, saraksts) in enumerate(struktura):
                    fx = nav_apaksa.get(nosaukums, "m")
                    if tips == "lapa" and fx == "h":                    # Overview, Pickups – uzreiz lapa
                        rec, lp_ = saraksts[0]
                        with st.container(key=f"tbl-u{i}" + ("-akt" if lp_.title == aktiva.title else "")):
                            st.page_link(lp_, label=NAV_TB_FANTASY.get(rec[2], nosaukums))
                    elif tips == "grupa" and fx != "m":
                        with st.container(key=f"tbg-{fx}"):
                            st.markdown(f'<div class="tbg tbg-{_html.escape(NAV_GRUPU_IK.get(nosaukums, ""))}{" akt" if apakssadala.get(fx) else ""}" '
                                        f'data-izv="{fx}" tabindex="0" role="button"><i></i><span>{_html.escape(nosaukums)}</span></div>',
                                        unsafe_allow_html=True)
                    else:
                        ir_m = True
                if ir_m:
                    with st.container(key="tbg-m"):
                        st.markdown(f'<div class="tbg{" akt" if apakssadala.get("m") else ""}" data-izv="m" tabindex="0" role="button">'
                                    f'<i></i><span>More</span></div>', unsafe_allow_html=True)
            elif sadala == "stats":
                with st.container(key="tbl-h0" + ("-akt" if LAPA_KARSTIE.title == aktiva.title else "")):
                    st.page_link(LAPA_KARSTIE, label="Hot")
                for fx, nos in (("t", "Komandas"), ("s", "Statistika"), ("m", "More")):
                    with st.container(key=f"tbg-{fx}"):
                        st.markdown(f'<div class="tbg{" akt" if apakssadala.get(fx) else ""}" data-izv="{fx}" tabindex="0" role="button">'
                                    f'<i></i><span>{nos}</span></div>', unsafe_allow_html=True)
            else:
                _tb = [(k_, lp_, nos_) for k_, s_, nos_ in (("st", "statistics", "Stats"), ("h1", "predictions", "Predictions"), ("fan", "fantasy", "Fantasy"))
                       if (lp_ := SADALU_LAPAS.get(s_)) is not None]
                for k_, lp_, nos_ in _tb:
                    with st.container(key=f"tbl-{k_}" + ("-akt" if lp_.title == aktiva.title else "")):
                        st.page_link(lp_, label=nos_)
        meklesana_josla(ar_meklesanu)                 # slēptais lauks pārejām (navIet) visur; meklētāja dati – tikai ar lupu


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
    var cz = t.closest('.cips.atj.izv');      // (v1.1.130) izvēlnē "Updated": 1. pieskāriens – atver sarakstu un izvēlni paritina uz augšu, 2. – aizver
    if (cz) {
      e.preventDefault();
      var atv = !cz.classList.contains('atv');
      cz.classList.toggle('atv', atv); nonemtFokusu();
      var pp = cz.querySelector('.atj-pop'), vt = cz.closest('.izv-atj');
      if (vt) vt.style.paddingBottom = atv && pp ? (pp.offsetHeight + 14) + 'px' : '';     // vieta sarakstam izvēlnes apakšā
      if (atv) {
        var l = b.querySelector('.st-key-navlinks');
        if (l && pp) w.requestAnimationFrame(function () {
          var dz = pp.getBoundingClientRect().bottom - l.getBoundingClientRect().bottom + 16;
          if (dz > 0) l.scrollTo({ top: l.scrollTop + dz, behavior: 'smooth' });
        });
      }
      return;
    }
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
      var der = (der_ok || wr.classList.contains('fn-kal')) && t.scrollWidth <= wr.clientWidth + 2;      // (v1.1.166) Schedule kalendārs ietilpst arī telefonā
      if (wr.classList.contains('der') !== der) wr.classList.toggle('der', der);
      tbVel(wr);
    });
  }
  function plan() { if (!raf) raf = w.requestAnimationFrame(function () { tbTop(); tbDer(); vards(); }); }
  function vards() {                      // (v1.1.181) telefonā: kad spēlētāja kartītes augša aizritināta, zem joslas paliek viņa vārds (profils, Fantasy card, kartīte logā)
    var lg = d.querySelector('[data-testid="stDialog"] .fc-h .fc-v'), h = lg || d.querySelector('.pf-hero .pf-v, .st-key-fc_kr .fc-h .fc-v'), b = lg ? null : josla(),
      k = lg ? lg.closest('[role="dialog"]') : d.querySelector('.stApp'), v = d.querySelector('.nhl-vards'), red = false, z;
    if (h && k && w.innerWidth <= 760) {
      var a = h.getBoundingClientRect(), y = b ? b.getBoundingClientRect().bottom : 0; z = lg ? k : h.closest('.st-key-fc_kr'); z = z && z.getBoundingClientRect();
      red = a.height > 0 && a.bottom < y + 6 && (!z || z.bottom > y + 90);      // z – vieta, kas ir par šo spēlētāju (zem Fantasy card ir citu spēlētāju saraksts)
    }
    if (v && (!h || v.parentElement !== k)) { v.remove(); v = null; }
    if (!red) { if (v) v.classList.remove('red'); return; }
    if (!v) {
      v = d.createElement('div'); v.setAttribute('aria-hidden', 'true'); v.className = 'nhl-vards' + (h.classList.contains('fc-v') ? ' fc' : '') + (lg ? ' logs' : '');
      v.addEventListener('click', function () { (lg ? k.closest('[data-testid="stDialog"]') : d.querySelector('[data-testid="stMain"]')).scrollTo({ top: 0, behavior: w.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); });
      k.appendChild(v); v.getBoundingClientRect();              // lai pirmoreiz arī parādās pakāpeniski
    }
    if (v.__h !== h.innerHTML) { v.__h = h.innerHTML; v.innerHTML = h.innerHTML; }
    if (lg) { v.style.left = z.left + 'px'; v.style.width = z.width + 'px'; }
    v.classList.add('red');
  }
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
  // ---- (v1.1.176) My team sastāvs: uzspiež FP/G vai Proj – kārto pēc skaitļa, vēlreiz – atpakaļ platformas secībā (data-i). Rindas pārvieto tikai pārlūkā;
  // pēc Streamlit pārzīmēšanas (cita nedēļa, izmēģināta maiņa) secību uzliek no jauna. Izvēle dzīvo, kamēr ir atvērta šī lapa. ----
  function rsKart(t) {
    var k = w.__nhlRs || '', b = t.tBodies[0], R, g = 0, ir; if (!b) return;
    R = Array.prototype.slice.call(b.rows); function sk(r, a) { return parseFloat(r.getAttribute('data-' + a)) || 0; }
    ir = R.slice(); R.sort(function (x, y) {
      var bx = x.classList.contains('fn-br'), by = y.classList.contains('fn-br'); if (bx || by) return bx - by;
      if (k) { var ex = x.hasAttribute('data-e'), ey = y.hasAttribute('data-e'); if (ex !== ey) return ex - ey; if (!ex) { var v = sk(x, 'v') - sk(y, 'v') || sk(y, k) - sk(x, k); if (v) return v; } }
      return sk(x, 'i') - sk(y, 'i');
    });
    if (R.some(function (r, i) { return r !== ir[i]; })) R.forEach(function (r) { b.appendChild(r); });
    R.forEach(function (r) { var v = !!k && !g && r.getAttribute('data-v') === '1'; if (v) g = 1; if (r.classList.contains('so-g') !== v) r.classList.toggle('so-g', v); });
    ['f', 'p'].forEach(function (x) { if (t.classList.contains('so-' + x) !== (k === x)) t.classList.toggle('so-' + x, k === x); var h = t.querySelector('[data-so="' + x + '"]'); h = h && h.closest('th'); if (h) { if (k === x) { if (h.getAttribute('aria-sort') !== 'descending') h.setAttribute('aria-sort', 'descending'); } else if (h.hasAttribute('aria-sort')) h.removeAttribute('aria-sort'); } });
  }
  function rsSinh() { var t = d.querySelector('.fn-rost table'); if (!t) { if (w.__nhlRs && !/\\/my-team/.test(w.location.pathname)) w.__nhlRs = ''; return; } if (w.__nhlRs || t.classList.contains('so-f') || t.classList.contains('so-p')) rsKart(t); }
  function rsKlik(e) {
    var h = e.target && e.target.closest ? e.target.closest('.fn-rost [data-so]') : null, k; if (!h || e.type === 'keydown' && e.key !== 'Enter' && e.key !== ' ') return;
    e.preventDefault(); k = h.getAttribute('data-so'); w.__nhlRs = w.__nhlRs === k ? '' : k; rsKart(h.closest('table'));
  }
  // ---- tabulas telefonā (kopš v1.1.66): pa labi ir vēl kolonnas → ēna labajā malā (klase tb-vel) + vienreiz "pavelc" ----
  var tel = function () { return w.matchMedia('(max-width: 900px), (hover: none)').matches; };
  var mazakKust = function () { return w.matchMedia('(prefers-reduced-motion: reduce)').matches; };
  function tbVel(wr) {
    var vel = !wr.classList.contains('der') && wr.scrollWidth > wr.clientWidth + 4 && wr.scrollLeft + wr.clientWidth < wr.scrollWidth - 4;
    if (wr.classList.contains('tb-vel') !== vel) wr.classList.toggle('tb-vel', vel);
  }
  function tbKust() { try { return w.localStorage.getItem('nhl_tb_kust') !== '0'; } catch (e) { return true; } }   // iestatījumi (v1.1.83)
  function pavelc(wr) {
    if (wr.getAttribute('data-pav') || !tel() || mazakKust() || !tbKust() || wr.scrollLeft > 0 || wr.scrollWidth <= wr.clientWidth + 4) return;
    wr.setAttribute('data-pav', '1');
    wr.style.scrollSnapType = 'none';                              // animācijas laikā bez "pielipšanas" pie kolonnām
    var t0 = 0, A = Math.min(56, wr.scrollWidth - wr.clientWidth), T = 900;
    function solis(ts) {
      if (!t0) t0 = ts;
      var k = Math.min(1, (ts - t0) / T);
      if (wr.__pirksts) { wr.style.scrollSnapType = ''; return; }   // lietotājs pieskārās – animāciju pārtrauc
      wr.scrollLeft = Math.round(A * Math.sin(Math.PI * k));
      if (k < 1) w.requestAnimationFrame(solis); else { wr.scrollLeft = 0; wr.style.scrollSnapType = ''; }
    }
    w.setTimeout(function () { w.requestAnimationFrame(solis); }, 350);
  }
  function pavelcRedz(wr) {              // (v1.1.180) lapa vēl ir zem ielādes ripas → pakustina tikai tad, kad saturs redzams
    if (/^[sl]$/.test(d.documentElement.getAttribute('data-ld') || '')) w.setTimeout(function () { pavelcRedz(wr); }, 200); else pavelc(wr);
  }
  var io = w.IntersectionObserver ? new w.IntersectionObserver(function (ee) {
    ee.forEach(function (x) { if (x.isIntersecting && x.intersectionRatio >= 0.6) { pavelcRedz(x.target); io.unobserve(x.target); } });
  }, { threshold: [0.6] }) : null;
  function tbSkats() {
    d.querySelectorAll('.tb-wrap').forEach(function (wr) {
      tbVel(wr);
      if (io && !wr.__nov) { wr.__nov = 1; io.observe(wr); }
      var c0 = wr.classList.contains('fn-tw') && wr.querySelector('.fn-tb thead th:first-child');      // (v1.1.83) kolonnas "pielīp" pie
      if (c0) { var pl = c0.offsetWidth + 'px'; if (wr.style.scrollPaddingLeft !== pl) wr.style.scrollPaddingLeft = pl; }   // pielīpošās malas
    });
  }
  // ---- (v1.1.184) nedēļas skats, kas ekrānā neietilpst (mača grafiks, sastāva tabula), atveras uz šodienas un dienām, kas palikušas, nevis uz pirmdienas.
  // Nostāda, kad saturs parādās un kad mainās diena vai nedēļa; ja lietotājs jau pats paritinājis, vietu nemaina. ----
  function sodSkats() {
    d.querySelectorAll('.fn-rc-sc, .fn-tw.tb-wrap').forEach(function (wr) {
      if (!wr.clientWidth || wr.__pirksts) return;
      var gr = wr.classList.contains('fn-rc-sc'), s = wr.querySelector(gr ? '.fn-rd.sd small' : 'thead th.sd'), k = s ? s.textContent : '', c0, q, x0, mx, x;
      if (wr.__sodK === k && (!k || Math.abs(wr.scrollLeft - wr.__sodX) > 3 || wr.scrollWidth === wr.__sodW)) return;
      if (!s) { if (wr.__sodK) wr.scrollLeft = 0; wr.__sodK = ''; return; }
      c0 = gr ? null : wr.querySelector('thead th:first-child'); q = (gr ? s.parentNode : s).getBoundingClientRect(); x0 = q.left - wr.getBoundingClientRect().left + wr.scrollLeft; mx = wr.scrollWidth - wr.clientWidth;
      x = Math.max(0, Math.min(Math.round(x0 - (c0 ? c0.offsetWidth : 0)), mx));
      if (!gr && (mx < q.width || s.previousElementSibling.classList.contains('fp') && x0 + q.width <= wr.clientWidth + 2)) x = 0;      // viss gandrīz ietilpst vai redzama jau pirmā diena – paliek redzams arī FP/G
      if (Math.abs(wr.scrollLeft - x) > 3) wr.scrollLeft = x;
      wr.__sodK = k; wr.__sodX = wr.scrollLeft; wr.__sodW = wr.scrollWidth;
    });
  }
  // ---- pielīpošās kolonnas (c0, c1) telefonā: vilkšana ritina LAPU (nevis tabulu); pa labi – tabulu, kā līdz šim ----
  var vilk = null, inerc = 0;
  function lapa() { return d.querySelector('[data-testid="stMain"]'); }
  function pirkstsSak(e) {
    var t = e.target, wr = t && t.closest && t.closest('.tb-wrap'); if (wr) wr.__pirksts = 1;
    if (!tel() || !wr || wr.classList.contains('der') || e.touches.length !== 1) { vilk = null; return; }
    if (!t.closest('.tb td.c0, .tb td.c1, .tb th.c0, .tb th.c1, .fn-tb td.c0, .fn-tb th.c0') || t.closest('button, input, .bubble')) { vilk = null; return; }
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
  var mo = new w.MutationObserver(function () { if (!mraf) mraf = w.requestAnimationFrame(function () { mraf = 0; rzSinh(); tbSkats(); sodSkats(); rsSinh(); vards(); zinasDer(); }); });
  mo.observe(d.body, { childList: true, subtree: true, attributes: true, attributeFilter: ['id', 'class'] });
  var tch = [['touchstart', pirkstsSak, { capture: true, passive: true }], ['touchmove', pirkstsKust, { capture: true, passive: false }],
             ['touchend', pirkstsBeig, { capture: true, passive: true }], ['touchcancel', pirkstsBeig, { capture: true, passive: true }]];
  tch.forEach(function (n) { d.addEventListener(n[0], n[1], n[2]); });
  // ---- (v1.1.160) pārlūka "Atpakaļ" ar vienu piespiedienu ----
  // Streamlit katrai adreses parametru maiņai izveido savu vēstures ierakstu: TRY / līgas maiņa ("?lg", "?tadd" …, ko lapa uzreiz noņem) deva 3–4
  // liekus ierakstus (Atpakaļ vēlreiz izpildīja TRY), bet pāreja uz profilu – vienu lieku ("/waivers?id=…" pirms "/player?id=…"). Tāpat bez jauna
  // ieraksta paliek parametri, ko lapa pieliek pati uzreiz pēc atvēršanas ("/team?team=TOR" → "&tab=overview"): kopš atvēršanas nekas nav nospiests.
  // (v1.1.161) TRY un līgas maiņa adresi vairs nemaina (Python: nav_mirkla). Šī daļa darbojas lapas, nevis skripta kadra vidē: kadru Streamlit
  // reizēm pārbūvē tieši pārejas brīdī, un tajos dažos milisekunžu desmitos vēsturē atkal nonāca liekie ieraksti.
  function vesture(w, d) {
    var V = '164';
    if (w.__nhlVest === V) return;
    w.__nhlVest = V;
    // (v1.1.162) Streamlit Cloud lietotne ir ietvarā (/~/+/…), un ārējā lapa katrai adreses ziņai pielika VĒL vienu vēstures ierakstu – arī pēc
    // "Atpakaļ", tāpēc strādāja tikai pirmais "Atpakaļ". Ārējā lapa adresi tagad tikai nomaina; vēsturi veido šī lapa.
    try {
      var ar = w.parent, arR = ar !== w && ar.location.origin === w.location.origin && ar.History.prototype.replaceState;
      if (arR) ar.history.pushState = function (s, t, u) { return arR.call(ar.history, s, t, u); };
    } catch (e) {}
    var MIRKLA = ['lg', 'tadd', 'tdrop', 'tnon', 'tned'], psOrig = w.History.prototype.pushState;
    function irMirkla(u) { return MIRKLA.some(function (k) { return u.searchParams.has(k); }); }
    // (v1.1.162) Fantasy spēlētāja / vārtsarga kartīte (dialogs, ?p= / ?g=). Aizverot to (X, Esc, klikšķis blakus), lapa adresi maina ar jaunu ierakstu,
    // un nākamais "Atpakaļ" kartīti atvēra vēlreiz. Tagad aizvēršana = atgriešanās iepriekšējā ierakstā (vai, ja tāda nav, – adreses nomaiņa).
    function irKarte(u) { return !/\\/fantasy-card$/.test(u.pathname) && (u.searchParams.has('p') || u.searchParams.has('g')); }
    function bezMirkla(u) { var x = new URL(u.href); MIRKLA.forEach(function (k) { x.searchParams.delete(k); }); return x.pathname + x.search + x.hash; }
    ['pointerdown', 'keydown'].forEach(function (k) { d.addEventListener(k, function () { w.__nhlDarb = Date.now(); }, true); });
    if (!w.__nhlLapaT) w.__nhlLapaT = Date.now();
    w.history.pushState = function (s, t, u) {
      try {
        var c = new URL(w.location.href), n = u == null ? null : new URL(u, w.location.href), L = w.__nhlPed || {}, tg = Date.now();
        if (n && n.pathname === c.pathname) {
          if (n.href === c.href) return w.history.replaceState(s, t, u);      // tā pati adrese
          var jauns = false; n.searchParams.forEach(function (v, k) { if (c.searchParams.get(k) !== v) jauns = true; });
          if (irKarte(c) && !irKarte(n) && !jauns) {           // (v1.1.164) ar jaunu parametru – tā nav aizvēršana, bet pāreja ("?id=…" pirms "/player?id=…")
            var K = w.__nhlKarte || {};
            if (K.uz !== c.href || K.no !== n.href) return w.history.replaceState(s, t, u);
            w.__nhlKarte = null; w.history.back();
            w.setTimeout(function () { if (w.location.href === c.href) w.history.replaceState(s, t, n.href); }, 600);       // drošībai
            return;
          }
          if (irKarte(n)) {
            if (irKarte(c)) { if (w.__nhlKarte && w.__nhlKarte.uz === c.href) w.__nhlKarte.uz = n.href; return w.history.replaceState(s, t, u); }      // cita kartīte tajā pašā logā
            w.__nhlKarte = { no: c.href, uz: n.href }; w.__nhlPed = { uz: n.href, t: tg, m: 0 };
            return psOrig.call(w.history, s, t, u);
          }
          if (irMirkla(c) || irMirkla(n)) {                    // mirkļa parametri – tajā pašā ierakstā
            w.__nhlPed = { uz: n.href, no: L.m && L.uz === c.href ? L.no : bezMirkla(c), t: tg, m: 1 };
            return w.history.replaceState(s, t, u);
          }
          var ped = Math.max(w.__nhlLapaT, L.uz === c.href ? L.t : 0);        // pēdējā maiņa; kopš tās nekas nav nospiests →
          w.__nhlPed = { uz: n.href, t: tg, m: 0 };                            // parametru pieliek pati lapa: viens ieraksts vienai darbībai
          if ((w.__nhlDarb || 0) < ped) return w.history.replaceState(s, t, u);
        } else if (n) {
          w.__nhlLapaT = tg;
          if (L.uz === c.href && L.m) w.history.replaceState(w.history.state, '', L.no);       // atstātajai lapai paliek tīrā adrese
          else if (L.uz === c.href && tg - L.t < 3000 && n.search && n.search === c.search) {  // switch_page ar parametriem
            w.__nhlPed = null; return w.history.replaceState(s, t, u);
          }
        }
      } catch (e) {}
      return psOrig.call(w.history, s, t, u);
    };
  }
  try { var vs = d.createElement('script'); vs.textContent = '(' + vesture.toString() + ')(window, document)'; (d.head || d.body).appendChild(vs); vs.remove(); } catch (e) {}
  if (w.__nhlVest !== '164') vesture(w, d);          // ja lapas drošības noteikumi ievietotu skriptu neļauj – no šī kadra (kā v1.1.160)
  // ---- (v1.1.164) līgas rāmja stūri (Fantasy): kad lapa stāv atvērta un neviens neko nedara, krāsainie stūri retumis īsi "atdzīvojas" ----
  // Piecas animācijas (slidojums, piespēle, rāmis aizveras, komēta, ledus šķembas; katra 1,7–2,6 s) sajauktā secībā. Miers: pirmā – ne agrāk kā pēc 12–25 s,
  // tālāk pēc 45–110 s un tikai tad, ja vismaz 10 s nav kustināta pele, ritināts vai rakstīts; ne ar atvērtu logu vai izvēlni, ne citā pārlūka cilnē, ne ar
  // "reduce motion". Zīmē ēnu kokā (shadow DOM) – lapas novērotāji (tabulas, motīvs) tā izmaiņas neredz.
  // (v1.1.165) Sestā – vārtu gaisma – nav nejauša: tā iedegas, kad komanda guvusi punktus (gaisma), un te pat ir taimeris, kas spēļu laikā pārlasa rezultātu (dzivs).
  // (v1.1.166) Miera animācija – tikai izvēlētās līgas kartītei (data-akt), vārtu gaisma – visām; katrai savs slēdzis iestatījumos (nhl_sturi, nhl_gaisma).
  // Kadrs t = 0 un t = 1 ir tieši parastie stūri (CSS .fn-kk::before / ::after), tāpēc sākums un beigas nav pamanāmas.
  function sturi(w, d) {
    var V = '168', NS = 'http://www.w3.org/2000/svg', nr = 0;
    if (w.__nhlSturi && w.__nhlSturi.v === V) return;
    if (w.__nhlSturi && w.__nhlSturi.beigt) w.__nhlSturi.beigt();
    function el(n, a, p) { var e = d.createElementNS(NS, n), k; for (k in a) e.setAttribute(k, a[k]); if (p) p.appendChild(e); return e; }
    function clamp(x, a, b) { return Math.max(a, Math.min(b, x)); }
    function lerp(a, b, t) { return a + (b - a) * t; }
    function io(t) { return t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }
    function out(t) { return 1 - Math.pow(1 - t, 3); }
    function ph(t, a, b) { return clamp((t - a) / (b - a), 0, 1); }
    // Kartītes rāmis kā viena līnija pulksteņrādītāja virzienā (garums P). A – augšējais labais stūris (sākums, garums), B – apakšējais kreisais.
    function Kart(card) {
      var r = card.getBoundingClientRect(), cs = w.getComputedStyle(card), o = this, i = 2, q = Math.PI / 2, z = w.devicePixelRatio || 1, ap = function (x) { return Math.round(x * z) / z; };
      var X0 = ap(r.left), Y0 = ap(r.top), W = ap(r.right) - X0, H = ap(r.bottom) - Y0;                  // kā pārlūks zīmē kartīti – ekrāna pikseļos
      nr++; o.nr = nr; o.card = card; o.w = W; o.h = H; o.ka = cs.getPropertyValue('--ka').trim() || '#22d3ee'; o.kb = cs.getPropertyValue('--kb').trim() || o.ka;
      o.gaiss = d.documentElement.classList.contains('gaiss'); o.balts = o.gaiss ? 'color-mix(in srgb, ' + o.ka + ' 55%, #0b1f4a)' : '#ffffff';
      function R(k) { return Math.max(0, (parseFloat(cs[k]) || 0) - i); }
      var tl = R('borderTopLeftRadius'), tr = R('borderTopRightRadius'), br = R('borderBottomRightRadius'), bl = R('borderBottomLeftRadius');
      var lx = Math.min(170, W * .46), ly = Math.min(50, H * .58), T = W - 2 * i - tl - tr, L = H - 2 * i - tr - br, Bt = W - 2 * i - br - bl, K = H - 2 * i - bl - tl;
      o.d = 'M' + (i + tl) + ',' + i + ' H' + (W - i - tr) + (tr ? ' A' + tr + ',' + tr + ' 0 0 1 ' + (W - i) + ',' + (i + tr) : '') + ' V' + (H - i - br) + (br ? ' A' + br + ',' + br + ' 0 0 1 ' + (W - i - br) + ',' + (H - i) : '')
        + ' H' + (i + bl) + (bl ? ' A' + bl + ',' + bl + ' 0 0 1 ' + i + ',' + (H - i - bl) : '') + ' V' + (i + tl) + (tl ? ' A' + tl + ',' + tl + ' 0 0 1 ' + (i + tl) + ',' + i : '') + ' Z';
      o.P = T + L + Bt + K + q * (tl + tr + br + bl);
      o.a = W - lx - i - tl; o.a2 = T + q * tr + (ly - i - tr); o.la = o.a2 - o.a;
      var s = T + q * tr + L + q * br; o.b = s + (W - i - br - lx); o.b2 = s + Bt + q * bl + (ly - i - bl); o.lb = o.b2 - o.b;
      o.host = d.createElement('span'); o.host.setAttribute('aria-hidden', 'true'); o.host.style.cssText = 'position:absolute;left:' + (X0 - r.left) + 'px;top:' + (Y0 - r.top) + 'px;width:0;height:0;pointer-events:none';
      var sh = o.host.attachShadow({ mode: 'open' }), st = 'position:absolute;left:0;top:0;overflow:visible;pointer-events:none;z-index:';
      o.bg = el('svg', { width: W, height: H, viewBox: '0 0 ' + W + ' ' + H, style: st + '-1' }, sh);            // aiz teksta: gaisma, šķembas
      o.fg = el('svg', { width: W, height: H, viewBox: '0 0 ' + W + ' ' + H, style: st + '50' }, sh);
      o.def = el('defs', {}, o.fg);
      var g = el('linearGradient', { id: 'g', gradientUnits: 'userSpaceOnUse', x1: 0, x2: W, y1: 0, y2: 0 }, o.def);
      [[0, o.kb], [lx / W, o.ka], [1 - lx / W, o.ka], [1, o.kb]].forEach(function (x) { el('stop', { offset: x[0], style: 'stop-color:' + x[1] }, g); });
      var bd = el('defs', {}, o.bg); o.bdef = bd; el('rect', { x: 0, y: 0, width: W, height: H, rx: Math.max(tl, tr, br, bl) + i }, el('clipPath', { id: 'c' }, bd));
      o.ref = el('path', { d: o.d, fill: 'none' }, o.fg); o.g = el('g', {}, o.fg); o.b0 = el('g', {}, o.bg); card.appendChild(o.host);
    }
    var K = Kart.prototype;
    K.pt = function (s) { var P = this.P; return this.ref.getPointAtLength(((s % P + P) % P) / P * this.ref.getTotalLength()); };
    K.seg = function (s0, len, a) {                       // līnijas gabals no s0 (garums len)
      a = a || {}; var P = this.P; len = clamp(len, 0, P);
      var e = el('path', { d: this.d, fill: 'none', pathLength: P, 'stroke-width': a.w || 4, 'stroke-dashoffset': -s0, opacity: a.o == null ? 1 : a.o }, this.g);
      if (len < P - .5) e.setAttribute('stroke-dasharray', len + ' ' + Math.max(.001, P - len));
      if (a.cap) e.setAttribute('stroke-linecap', a.cap); e.style.stroke = a.c || 'url(#g)'; if (a.gl > .3) e.style.filter = 'drop-shadow(0 0 ' + a.gl + 'px ' + (a.gc || this.ka) + ')';
    };
    K.stari = function (a) { this.seg(this.a, this.la, a); this.seg(this.b, this.lb, a); };
    K.tirs = function () { var g = this.g, b = this.b0; while (g.firstChild) g.firstChild.remove(); while (b.firstChild) b.firstChild.remove(); };
    K.sprid = function (x, y, r, op) {                    // mīksts gaismas plankums līgas krāsā
      if (!this.rg) { var g = this.rg = el('radialGradient', { id: 'r' }, this.bdef); [[0, 1], [.45, .35], [1, 0]].forEach(function (s) { el('stop', { offset: s[0], style: 'stop-color:' + this.ka + ';stop-opacity:' + s[1] }, g); }, this); }
      el('circle', { cx: x, cy: y, r: r, fill: 'url(#r)', opacity: op }, this.b0);
    };
    K.baka = function (x, y, m, a, op) {                  // vārtu gaismas stars no stūra (m: +1 – pa labi, -1 – pa kreisi; a – leņķis), tikai kartītes iekšpusē
      var r = Math.max(220, this.w * .8), id = 'k' + (m > 0 ? 1 : 0), P = function (u) { return (x + m * r * Math.cos(u)) + ',' + (y - m * r * Math.sin(u)); };
      if (!this.bdef.querySelector('#' + id)) { var g = el('radialGradient', { id: id, gradientUnits: 'userSpaceOnUse', cx: x, cy: y, r: r }, this.bdef); [[0, .85], [.35, .4], [1, 0]].forEach(function (s) { el('stop', { offset: s[0], 'stop-color': '#ff2d3f', 'stop-opacity': s[1] }, g); }); }
      el('path', { d: 'M' + x + ',' + y + ' L' + P(a + .18) + ' L' + P(a - .18) + ' Z', fill: 'url(#' + id + ')', opacity: op }, el('g', { 'clip-path': 'url(#c)' }, this.b0)).style.filter = 'blur(6px)';
    };
    K.sark = function (x, y, r, op, ieks) {               // sarkana gaisma stūrī (ieks – tikai kartītes iekšpusē)
      if (!this.sg) { var g = this.sg = el('radialGradient', { id: 's' }, this.bdef); [[0, 1], [.45, .35], [1, 0]].forEach(function (s) { el('stop', { offset: s[0], 'stop-color': '#ff2d3f', 'stop-opacity': s[1] }, g); }); }
      el('circle', { cx: x, cy: y, r: r, fill: 'url(#s)', opacity: op }, ieks ? el('g', { 'clip-path': 'url(#c)' }, this.b0) : this.b0);
    };
    K.cips = function (tx) {                              // "+2.3 Tkachuk" pie rezultāta (tx: [garais, īsais])
      var c = this.card, r = c.getBoundingClientRect(), e = this.cp = d.createElement('div'), red = function (q) { var x = c.querySelector(q); return x && x.offsetWidth ? x : null; }, a = red('.s') || red('.w'), W, x = 0, y = 0;
      e.style.cssText = 'position:absolute;left:0;top:0;z-index:60;white-space:nowrap;font:800 12.5px/1 Inter,system-ui,sans-serif;color:#fff;background:#dc1f36;border-radius:99px;padding:6px 10px;box-shadow:0 4px 14px rgba(220,31,54,.45);pointer-events:none;opacity:0';
      e.textContent = tx[0]; this.host.shadowRoot.appendChild(e); W = e.offsetWidth;
      if (a) {                                            // Overview: aiz lielā rezultāta; ja neietilpst – bez vārda
        var g = d.createRange(); g.selectNodeContents(a); g = g.getBoundingClientRect(); x = g.right - r.left + 12; y = (g.top + g.bottom) / 2 - r.top - e.offsetHeight / 2;
        if (x + W > this.w - 8) { e.textContent = tx[1]; W = e.offsetWidth; }
      } else { x = this.w; y = -e.offsetHeight / 2 - 1; if (W > this.w * .6) { e.textContent = tx[1]; W = e.offsetWidth; } }      // citur: uz kartītes augšmalas – neaizsedz nosaukumu
      e.style.left = Math.max(6, Math.min(x, this.w - W - (a ? 8 : 26))) + 'px'; e.style.top = y + 'px';
    };
    K.aste = function (s, gar, vir, c, wd, op) {          // aste aiz kustīga punkta (vir: +1 – kustas pa pulksteni)
      var n = 14, a = 1 - Math.pow(1 - Math.min(.97, op), 1 / n), i, l; for (i = n; i > 0; i--) { l = gar * Math.pow(i / n, 1.35); this.seg(vir > 0 ? s - l : s, l, { c: c, w: lerp(wd, 1.2, i / n), o: a }); }
    };
    var AN = {
      slid: [1.7, function (k, t) {                        // stūri noslīd pusapli un samainās vietām
        var p = io(t), z = Math.sin(Math.PI * t), ex = z * k.P * .085;
        [[k.a, k.la, k.b, k.lb], [k.b, k.lb, k.a + k.P, k.la]].forEach(function (x) { var s = lerp(x[0], x[2], p); k.aste(s + 4, z * k.P * .2, 1, k.ka, 3, .55 * z); k.seg(s, lerp(x[1], x[3], p) + ex, { gl: 9 * z }); });
      }],
      pass: [2.5, function (k, t) {                        // ripa no apakšējā stūra uz augšējo un atpakaļ
        var a = ph(t, 0, .13), u = ph(t, .13, .42), n = ph(t, .42, .56), v = ph(t, .56, .85), b = ph(t, .85, 1), at = 15, sp = function (x) { return Math.sin(x * Math.PI * 2.2) * Math.exp(-3.2 * x); };
        var bl = a < 1 ? -at * Math.sin(a * Math.PI / 2) : -at * (1 - out(ph(t, .13, .2))), tr = u >= 1 ? 20 * sp(n) : 0;
        if (n >= .62) tr = -at * Math.sin(ph(n, .62, 1) * Math.PI / 2);
        if (n >= 1) tr = -at * (1 - out(ph(t, .56, .63)));
        var bl2 = v >= 1 ? 20 * sp(b) * (1 - b) : 0, tr0 = u >= 1 && n < .62 ? tr : 0, s = null, dv = 0;
        k.seg(k.a + (n >= .62 ? -tr : 0), k.la + tr0 + (n >= .62 ? tr : 0), { gl: 12 * (u >= 1 ? 1 - n : 0) });
        k.seg(k.b - (v < .01 ? bl : 0), k.lb + (v < .01 ? bl : 0) + bl2, { gl: 12 * (v >= 1 ? 1 - b : 0) });
        if (u >= 1 && n < 1) k.seg(k.a, k.la, { c: k.balts, o: (k.gaiss ? .5 : .75) * (1 - n) });
        if (v >= 1) k.seg(k.b, k.lb, { c: k.balts, o: (k.gaiss ? .5 : .75) * (1 - b) });
        if (u < 1 && t > .02) { s = lerp(k.b - (a < 1 ? bl : 0) - 5, k.a2 + 4, Math.pow(u, .8)); dv = u > 0 ? -1 : 0; }
        else if (u >= 1 && v < 1 && n > .45) { s = lerp(k.a + (n >= .62 ? -tr : 0) - 5, k.b2 - k.P + 4, Math.pow(v, .8)); dv = v > 0 ? -1 : 0; }
        if (s !== null) {
          if (dv) k.aste(s, 130, -1, k.ka, 6, .85);
          var p = k.pt(s), o = t < .08 ? t / .08 : 1; k.sprid(p.x, p.y, 20, .7 * o);
          el('circle', { cx: p.x, cy: p.y, r: 6, fill: '#0a0f24', stroke: k.gaiss ? k.ka : '#fff', 'stroke-width': 2, opacity: o }, k.g);
        }
      }],
      lock: [2, function (k, t) {                          // līnijas satiekas, viss rāmis iemirdzas
        var e = t < .4 ? io(t / .4) : (t < .58 ? 1 : 1 - io((t - .58) / .42)), g1 = (k.b - k.a2) / 2, g2 = (k.a + k.P - k.b2) / 2, f = t < .4 ? 0 : Math.max(0, 1 - (t - .4) / .34);
        if (f > 0) el('rect', { x: 0, y: 0, width: k.w, height: k.h, 'clip-path': 'url(#c)', fill: k.gaiss ? k.ka : '#fff', opacity: .16 * f }, k.b0);
        if (e >= .999) { k.seg(0, k.P, { gl: 5 + 12 * f }); k.seg(0, k.P, { c: k.balts, o: (k.gaiss ? .35 : .85) * f, w: 3 }); return; }
        [[k.a, k.la, g2], [k.b, k.lb, g1]].forEach(function (x) { var s = x[0] - x[2] * e, l = x[1] + (g1 + g2) * e; k.seg(s, l, { gl: 5 * e + 12 * f }); if (f > 0) k.seg(s, l, { c: k.balts, o: (k.gaiss ? .35 : .85) * f, w: 3 }); });
      }],
      comet: [2.6, function (k, t) {                       // dzirkstele apskrien rāmi
        var s = k.a2 + io(t) * k.P, z = Math.min(1, Math.sin(Math.PI * t) * 2.4), sp = Math.sin(Math.PI * t), p; k.stari();
        [[k.a, k.la], [k.b, k.lb]].forEach(function (x) { var m = Math.abs((s - x[0] - x[1] / 2) % k.P), o = Math.max(0, 1 - Math.min(m, k.P - m) / (x[1] * 1.1)) * z; if (o > 0) k.seg(x[0], x[1], { c: k.balts, o: (k.gaiss ? .3 : .8) * o, gl: 12 }); });
        k.aste(s, k.P * (.06 + .2 * sp), 1, k.ka, 5, .95 * z); k.aste(s, k.P * .05, 1, k.balts, 3.4, (k.gaiss ? .5 : .95) * z);
        p = k.pt(s); k.sprid(p.x, p.y, 26, .9 * z); el('circle', { cx: p.x, cy: p.y, r: 3.6, style: 'fill:' + k.balts, opacity: z }, k.g);
      }],
      spray: [1.9, function (k, t) {                       // stūri strauji nobremzē, ledus šķembas pa gaisu
        var i, j; if (!k.sk) { k.sk = []; for (j = 0; j < 2; j++) for (i = 0; i < 40; i++) k.sk.push({ b: j, v: 70 + 210 * Math.random(), a: (8 + 58 * Math.random()) * Math.PI / 180, r: .9 + 2.5 * Math.random(), d: .1 * Math.random(), l: .45 + .4 * Math.random(), k: Math.random() }); }
        var go = t < .16 ? out(t / .16) : (t < .42 ? 1 : 1 - io(ph(t, .42, .9))), D = 62 * go, hit = ph(t, .1, .9), a = k.pt(k.a - 62), c = k.pt(k.b - 62), kr = k.gaiss ? ['#38bdf8', '#7dd3fc'] : ['#ffffff', '#c9f3ff'];
        [[k.a, k.la], [k.b, k.lb]].forEach(function (x) { k.aste(x[0] - D + x[1], 34 * (t < .2 ? go : 0), -1, k.ka, 3, .5); k.seg(x[0] - D, x[1], { gl: 10 * Math.max(0, 1 - Math.abs(t - .16) * 5) * Math.min(1, t * 20) }); });
        if (hit > 0 && hit < 1) k.sk.forEach(function (p) {
          var x = (hit - p.d) / p.l; if (x <= 0 || x >= 1) return;
          var tm = x * .75, q = p.b ? c : a, vx = p.v * Math.cos(p.a), vy = p.v * Math.sin(p.a);
          el('circle', { cx: p.b ? q.x + vx * tm : q.x - vx * tm, cy: p.b ? q.y - 3 - vy * tm + 150 * tm * tm : q.y + 3 + vy * tm * .75 + 60 * tm * tm, r: p.r * (1 - .5 * x),
            fill: p.k < .55 ? kr[0] : (p.k < .8 ? kr[1] : k.ka), opacity: (1 - x) * .95 }, p.r > 1.9 ? k.g : k.b0);
        });
      }]
    };
    // Vārtu gaisma: 2,6 s sarkana bāka abos stūros un 5,2 s uzraksts, kas guva. k.mier – ierīcē izvēlēts "reduce motion": gaisma nepulsē un negriežas.
    AN.lampa = [5.2, function (k, t) {
      var x = Math.min(1, t * 2), env = Math.sin(Math.PI * Math.min(1, x * 1.02)), pu = k.mier ? .55 : .5 - .5 * Math.cos(6 * Math.PI * x), I = x > 0 && x < 1 ? Math.pow(Math.max(0, env), .6) * (.35 + .65 * pu) : 0;
      var sk = Math.min(ph(x, 0, .07), 1 - ph(x, .93, 1)), W = k.w, H = k.h, z = k.gaiss ? .72 : 1, c = k.cp, u = t * 5.2;
      if (sk < 1) k.stari({ o: 1 - sk });
      if (I > 0) {
        k.sark(W - 6, 6, 190, .75 * I * z, true); k.sark(6, H - 6, 190, .75 * I * z, true); k.sark(W - 4, 4, 58, .8 * I * z); k.sark(4, H - 4, 58, .8 * I * z);
        if (!k.mier) { var a = (x * 3 % 1) * 1.9 - .34; k.baka(W - 4, 4, -1, a, .8 * Math.max(0, env) * z); k.baka(4, H - 4, 1, a, .8 * Math.max(0, env) * z); }
      }
      if (sk > 0) { for (var g = 0; g < 7; g++) k.stari({ c: '#ff2d3f', w: 5.5 + g * 2.4, o: .15 * Math.pow(.8, g) * (.35 + .65 * I) * sk, cap: 'round' }); k.stari({ c: '#ff2d3f', o: sk }); if (!k.gaiss) k.stari({ c: '#ffe3e5', w: 1.8, o: .9 * I }); }      // mirdzums – platākas līnijas, nevis drop-shadow (telefonam vieglāk)
      if (c) { var n = ph(u, .1, .45), b = ph(u, 4.8, 5.2), at = n < 1 ? 1 + 2.7 * Math.pow(n - 1, 3) + 1.7 * Math.pow(n - 1, 2) : 1; c.style.opacity = Math.min(1, n * 1.6) * (1 - b); c.style.transform = k.mier ? 'none' : 'translateY(' + ((1 - n) * 9 - b * 6) + 'px) scale(' + (.75 + .25 * at) + ')'; }
    }];
    var iet = null, maiss = [], pedeja = '', darb = Date.now(), nak = Date.now() + 12000 + Math.random() * 13000;
    function kadrs(k, nos, t) { k.tirs(); AN[nos][1](k, t); }
    function beigt() { if (!iet) return; var k = iet; iet = null; if (k.raf) w.cancelAnimationFrame(k.raf); if (k.rz) k.rz(); k.card.classList.remove('ka-on'); k.host.remove(); }
    function speleti(card, nos, tx) {
      beigt(); var k = iet = new Kart(card), t0 = 0, T = AN[nos][0] * 1000; k.mier = mazak(); kadrs(k, nos, 0); card.classList.add('ka-on');
      if (nos === 'lampa') {
        if (tx) k.cips(tx);                                 // jaunais skaitlis uz brīdi sarkans (arī My team tablo)
        var R = Array.prototype.slice.call(card.querySelectorAll('.fn-rz')).concat(card.matches('.fn-lsw-k') ? Array.prototype.slice.call(d.querySelectorAll('.fn-sb .fn-rz')) : []), beidz = function () { R.forEach(function (e) { e.classList.remove('uz'); }); };
        R.forEach(function (e) { e.classList.add('uz'); }); var tm = w.setTimeout(beidz, 2600); k.rz = function () { w.clearTimeout(tm); beidz(); };
      }
      k.raf = w.requestAnimationFrame(function solis(ts) {
        if (iet !== k) return; t0 = t0 || ts; var t = (ts - t0) / T;
        try { if (t >= 1 || !card.isConnected || !k.host.isConnected) return beigt(); kadrs(k, nos, t); } catch (e) { return beigt(); }
        k.raf = w.requestAnimationFrame(solis);
      });
    }
    function nakama() {                                     // visas piecas sajauktā secībā, tad no jauna; nekad divas vienādas pēc kārtas
      if (!maiss.length) { maiss = Object.keys(AN).filter(function (n) { return n !== 'lampa'; }).sort(function () { return Math.random() - .5; }); if (maiss[0] === pedeja) maiss.push(maiss.shift()); }
      return (pedeja = maiss.shift());
    }
    function mazak() { return w.matchMedia('(prefers-reduced-motion: reduce)').matches; }
    function ieslegts(k) {                                  // slēdži iestatījumos (tas pats: iestIesl); "reduce motion" miera animāciju izslēdz, ja lietotājs nav izvēlējies pats
      var v = null; try { v = w.localStorage.getItem(k); } catch (e) {} return v === null ? !(k === 'nhl_sturi' && mazak()) : v !== '0';
    }
    function brivs() {                                      // nav atvērts logs, izvēlne vai meklētājs un lapa neko nerēķina
      if (d.documentElement.hasAttribute('data-ld') || d.querySelector('[data-testid="stApp"][data-test-script-state="running"]')) return false;
      // (v1.1.166) skaita tikai redzamos: aizvērtais iestatījumu panelis paliek lapā un līdz pārlādei apturēja gan animācijas, gan rezultāta atjaunošanu
      return !Array.prototype.some.call(d.querySelectorAll('[role="dialog"], [data-testid="stPopoverBody"], .mekl-inl.atv, .st-key-topbar.izv-atv'), function (x) { return x.getClientRects().length > 0; });
    }
    function drikst() {
      if (d.visibilityState !== 'visible' || iet || !ieslegts('nhl_sturi')) return false;
      var a = d.activeElement; if (a && /^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName) && Date.now() - darb < 30000) return false;      // raksta vai tikko izvēlējās sarakstā
      return brivs();
    }
    function kartites() {                                   // pilnībā redzamās līgu kartītes
      var g = d.querySelector('.st-key-topbar'), h = g ? Math.max(0, g.getBoundingClientRect().bottom) : 0;
      return Array.prototype.filter.call(d.querySelectorAll('.fn-kk'), function (c) { var r = c.getBoundingClientRect(); return r.width > 120 && r.height > 30 && r.top >= h && r.bottom <= w.innerHeight && r.left >= -1 && r.right <= w.innerWidth + 1; });
    }
    // ---- (v1.1.165) spēļu laikā rezultāts pārlasās pats: serveris (lapas/fantasy/tiesraide.py) pasaka, pēc cik ms nospiest slēpto pogu fragmentā
    function dzivs() {
      var z = d.querySelectorAll('.fn-live'), tg = Date.now(), i, e, b;
      for (i = 0; i < z.length; i++) { e = z[i]; b = e.getAttribute('data-id'); if (e.__id !== b) { e.__id = b; e.__due = tg + (+e.getAttribute('data-n') || 60000); } }
      if (!z.length || d.visibilityState !== 'visible' || !brivs()) return;
      for (i = 0; i < z.length; i++) {                      // pa vienam; ja atbildes nav – mēģina vēlreiz pēc 30 s
        e = z[i]; if (tg < e.__due) continue; e.__due = tg + 30000;
        b = e.closest('[class*="st-key-fn_live_"]'); b = b && b.querySelector('button'); if (b) { b.click(); return; }
      }
    }
    // Vārtu gaisma: ja kopš reizes, kad šo kartīti pēdējoreiz redzēji, komanda ieguvusi vismaz vienas piespēles vērtību (data-sl) vai pārņēmusi kategoriju.
    // Skatās uz pieaugumu, nevis laiku, tāpēc strādā gan ar pārlasīšanu reizi minūtē, gan biežāk, gan no rīta pēc nakts spēlēm. Mazāku pieaugumu (metiens +0.1) tikai iegaumē.
    var redz = null;
    function redzetie() { if (!redz) { try { redz = JSON.parse(w.localStorage.getItem('nhl_fan_rez') || '{}'); } catch (e) {} if (!redz || typeof redz !== 'object') redz = {}; } return redz; }
    function iegaumet(lid, n) {
      var R = redzetie(), L; R[lid] = n; L = Object.keys(R).sort(function (a, b) { return (R[b].t || 0) - (R[a].t || 0); }); L.slice(12).forEach(function (a) { delete R[a]; });
      try { w.localStorage.setItem('nhl_fan_rez', JSON.stringify(R)); } catch (e) {}
    }
    function lasitKarti(c) {
      var a = function (n) { return c.getAttribute('data-' + n); }, sp = {}, sg = a('sg') === null ? null : {};
      (a('sp') || '').split(';').forEach(function (x) { var y = x.split(':'); if (y.length === 3) sp[y[0]] = [y[1], +y[2]]; });
      (a('sg') || '').split(';').forEach(function (x) { var y = x.split(':'); if (y.length === 5) sg[y[0]] = [y[1], +y[2], +y[3], +y[4]]; });
      return { mp: a('mp'), pt: a('pt') === null ? null : +a('pt'), ku: a('ku'), sd: a('sd'), sp: sp, sg: sg, t: Date.now() };
    }
    function varti(v, n) {                                  // (v1.1.168) kas kopš pēdējās reizes guvis vārtus / piespēles vai kurš vārtsargs uzvarējis: {id: [uzvārds, +G, +A, +W]}
      var o = {}, i, x, y; if (!v.sg) return o;
      for (i in n.sg) { x = n.sg[i]; y = v.sg[i] || ['', 0, 0, 0]; if (x[1] > y[1] || x[2] > y[2] || x[3] > (y[3] || 0)) o[i] = [x[0], Math.max(0, x[1] - y[1]), Math.max(0, x[2] - y[2]), Math.max(0, x[3] - (y[3] || 0))]; }
      return o;
    }
    function vartiKat(o) {                                  // kategoriju līgā: ["+1 G Kaprizov · +1 W Oettinger", "+1 G · +1 W"] vai ""
      var T = [], I = [];
      ['G', 'A', 'W'].forEach(function (k, j) {
        var s = 0, N = []; for (var i in o) if (o[i][j + 1]) { s += o[i][j + 1]; N.push(o[i][0]); }
        if (s) { I.push('+' + s + ' ' + k); T.push('+' + s + ' ' + k + ' ' + N.slice(0, 2).join(', ') + (N.length > 2 ? ' +' + (N.length - 2) : '')); }
      });
      return T.length ? [T.join(' · '), I.join(' · ')] : '';
    }
    function jaunums(v, n, sl) {                            // ["+2.3 Tkachuk", "+2.3"], ["+1 G Kaprizov", "+1 G"], ["Now leading G, PPP", "G, PPP"] vai "" (nav ko svinēt)
      if (!v || v.mp !== n.mp || (v.pt === null) !== (n.pt === null)) return '';
      var sod = v.sd === n.sd, V_ = n.sg && sod ? varti(v, n) : null;      // spēļu laikā – tikai vārti, piespēles un vārtsarga uzvara, ja platforma tos dod
      if (n.pt === null) {
        if (V_) return vartiKat(V_);                        // ATOI, SOG u.c. vadība mainās ik pa minūtei
        var vec = String(v.ku || '').split(','), j = String(n.ku || '').split(',').filter(function (x) { return x && vec.indexOf(x) < 0; });
        if (!j.length) return ''; var t = j.slice(0, 3).join(', ') + (j.length > 3 ? ' +' + (j.length - 3) : ''); return ['Now leading ' + t, t];
      }
      var g = n.pt - v.pt, L = [], i, p;                    // kas guva – tikai tās pašas dienas ietvaros (deg arī tad, ja vārtsargs tajā brīdī punktus zaudējis)
      if (sod) for (i in n.sp) { p = n.sp[i][1] - (v.sp && v.sp[i] ? v.sp[i][1] : 0); if (V_ && v.sg ? V_[i] && p > .05 : p >= sl - .05) L.push([n.sp[i][0], p]); }
      if (!L.length) { g = '+' + g.toFixed(1); return !(V_ && v.sg) && n.pt - v.pt >= sl - .05 ? [g, g] : ''; }      // bloķēti metieni u.c. sīkumi kopā gaismu neiededz
      L.sort(function (a, b) { return b[1] - a[1]; }); g = '+' + L.reduce(function (a, x) { return a + x[1]; }, 0).toFixed(1);
      return [g + ' ' + L.slice(0, 2).map(function (x) { return x[0]; }).join(', ') + (L.length > 2 ? ' +' + (L.length - 2) : ''), g];
    }
    function gaisma() {
      if (d.visibilityState !== 'visible') return;
      Array.prototype.some.call(d.querySelectorAll('.fn-kk[data-lv]'), function (c) {
        var lid = c.getAttribute('data-lv'), zim = ['lv', 'mp', 'pt', 'ku', 'sd', 'sp', 'sg'].map(function (n) { return c.getAttribute('data-' + n); }).join('|');
        if (c.__zim === zim) return false;
        var n = lasitKarti(c), tx = ieslegts('nhl_gaisma') ? jaunums(redzetie()[lid], n, +c.getAttribute('data-sl') || 1) : '';
        if (tx && (iet || !brivs() || kartites().indexOf(c) < 0)) return false;            // iedegsies, kad kartīte būs redzama un nekas nebūs atvērts
        c.__zim = zim; iegaumet(lid, n); if (!tx) return false;
        nak = Math.max(nak, Date.now() + 45000 + Math.random() * 65000); speleti(c, 'lampa', tx); return true;
      });
    }
    function izveleta() { return kartites().filter(function (c) { return c.hasAttribute('data-akt'); })[0]; }      // Overview – izvēlētās līgas kartīte, citur – pārslēga kartīte
    var par = null;
    function paraugs(k) { if (ieslegts(k)) par = { k: k, t: Date.now() }; else if (par && par.k === k) par = null; }                                      // slēdzis tikko ieslēgts: vienreiz parāda, kad iestatījumi aizvērti
    function sirds() {
      dzivs(); gaisma();
      var tg = Date.now(), c;
      if (par && tg - par.t > 60000) par = null;
      if (par && !iet && d.visibilityState === 'visible' && brivs() && (c = izveleta())) { speleti(c, par.k === 'nhl_gaisma' ? 'lampa' : nakama()); par = null; nak = Math.max(nak, tg + 45000); return; }
      if (tg < nak || tg - darb < 10000 || !drikst()) return;
      c = izveleta(); if (!c) { nak = tg + 5000; return; }
      nak = tg + 45000 + Math.random() * 65000; speleti(c, nakama());
    }
    var pX = -99, pY = -99, kust = function (e) {
      if (e && e.type === 'pointermove') { if (Math.abs(e.screenX - pX) + Math.abs(e.screenY - pY) < 5) return; pX = e.screenX; pY = e.screenY; }      // peles trīce vai lapas pārzīmēšana zem peles nav kustība
      darb = Date.now(); if (e && e.type === 'visibilitychange') redz = null;
    }, EV = ['pointermove', 'pointerdown', 'wheel', 'touchstart', 'touchmove', 'keydown', 'scroll'];
    EV.forEach(function (n) { d.addEventListener(n, kust, { capture: true, passive: true }); }); d.addEventListener('visibilitychange', kust);
    var iv = w.setInterval(sirds, 1000);
    w.__nhlSturi = { v: V, speleti: speleti, AN: AN, Kart: Kart, kadrs: kadrs, nakama: nakama, jaunums: jaunums, paraugs: paraugs, stav: function () { return { nak: nak - Date.now(), miers: Date.now() - darb, iet: !!iet, pedeja: pedeja }; },
      beigt: function () { w.clearInterval(iv); EV.forEach(function (n) { d.removeEventListener(n, kust, { capture: true }); }); d.removeEventListener('visibilitychange', kust); beigt(); w.__nhlSturi = null; } };
  }
  try { var ss = d.createElement('script'); ss.textContent = '(' + sturi.toString() + ')(window, document)'; (d.head || d.body).appendChild(ss); ss.remove(); } catch (e) {}
  if (!w.__nhlSturi) sturi(w, d);
  // ---- (v1.1.170) paskaidrojumi: viens burbulis visām vietām, kur kodā ir title="…" ----
  // (v1.1.176) Vienmēr zem elementa (virs – tikai, ja apakšā nav vietas) un virs visa pārējā: to neaizsedz ne tabulas galva, ne pielīpošā kolonna.
  // Datorā – pie elementa, tiklīdz uzbrauc (pārlūka paša paskaidrojums parādās pēc sekundes, sīkiem burtiem). Telefonā – pieskaroties, ekrāna apakšā virs
  // joslas, tieši kā tabulu virsrakstiem; pogās un rindās, kur pieskāriens kaut ko izdara, – turot pirkstu.
  function skaidro(w, d) {
    var V = '185', T = 0, el = null, b = null, tur = 0, nost = 0, pir = 0, PG = 'a, button, input, select, textarea, label, summary, [role="button"], [role="option"], [role="tab"], [data-a]';
    var PAS = { fan_liga_atj: 'Refresh: load your roster, lineup and matchup again now', fan_iest_mainit: 'Team settings: league, team, roster, lineup spots and the FP/G period', fn_popi: 'Scoring: what each stat is worth in your league',
      fn_lk_ed: 'Names and colour, only in this app', fan_liga_cita: 'This league stays. Switch between leagues in the menu at the top', fn_lk_o: 'Fill in the original names. Press Save to keep them' };
    if (w.__nhlSk && w.__nhlSk.v === V) return; if (w.__nhlSk) w.__nhlSk.beigt();
    function atr(t) {
      var e = t && t.closest ? t.closest('[title], [data-sk]') : null, s, k = t && t.closest ? t.closest('[class*="st-key-fn_lsw_kr"] button') : null, q = t && t.closest && !e ? t.closest('button') : null, z;
      if (q) for (z in PAS) if (q.closest('.st-key-' + z)) { q.setAttribute('data-sk', PAS[z]); return q; }                       // (v1.1.176) Fantasy pogas (Streamlit savu paskaidrojumu rāda virs pogas)
      if (k) { s = (k.textContent || '').trim(); if (s) k.setAttribute('data-sk', s); return s ? k : null; }                      // (v1.1.173) Team settings → Edit: krāsas nosaukums
      if (!e || e.closest('svg, iframe')) return null;
      if ((s = e.getAttribute('title'))) { e.setAttribute('data-sk', s); e.removeAttribute('title'); if (!e.getAttribute('aria-label') && !(e.textContent || '').trim()) e.setAttribute('aria-label', s); }
      return e.getAttribute('data-sk') ? e : null;
    }
    function burb() {
      if (b && b.isConnected) return b; b = d.createElement('div'); b.className = 'nhl-sk'; b.setAttribute('role', 'tooltip');
      if (!d.getElementById('nhl-sk-css')) { var c = d.createElement('style'); c.id = 'nhl-sk-css';
        c.textContent = '.nhl-sk{position:fixed;z-index:1000200;display:none;width:max-content;max-width:min(21rem,calc(100vw - 16px));padding:.45rem .7rem;border-radius:.5rem;border:1px solid rgba(255,255,255,.14);background:#05093a;color:#e8ecff;'
          + "font:500 12.5px/1.45 Inter,system-ui,sans-serif;letter-spacing:0;text-align:left;box-shadow:0 .25rem 1rem rgba(0,0,0,.35);white-space:pre-line;pointer-events:none}html.gaiss .nhl-sk{background:#fff;color:#1e293b;border-color:rgba(49,51,63,.14);box-shadow:0 .25rem 1rem rgba(0,0,0,.18)}"
          + '.nhl-sk.ap{left:.5rem!important;right:.5rem;top:auto!important;bottom:calc(82px + env(safe-area-inset-bottom,0px));width:auto;max-width:none;font-size:14.4px;box-shadow:0 -.25rem 1.5rem rgba(0,0,0,.32)}[data-sk]{-webkit-touch-callout:none}'; (d.head || d.body).appendChild(c); }
      d.body.appendChild(b); return b;
    }
    function slept() { w.clearTimeout(T); T = 0; el = null; if (b) b.style.display = 'none'; }
    function radit(e, ap) {
      var x = burb(), r = e.getBoundingClientRect(), q, y; el = e; x.textContent = e.getAttribute('data-sk'); x.classList.toggle('ap', !!ap); x.style.left = '0'; x.style.top = '0'; x.style.display = 'block'; if (ap) return;
      q = x.getBoundingClientRect(); y = r.bottom + 7; if (y + q.height > w.innerHeight - 6) y = r.top - q.height - 7 >= 6 ? r.top - q.height - 7 : Math.max(6, w.innerHeight - q.height - 6);
      x.style.left = Math.round(Math.max(8, Math.min(w.innerWidth - q.width - 8, r.left + r.width / 2 - q.width / 2))) + 'px'; x.style.top = Math.round(y) + 'px';
    }
    function virs(ev) {
      if (ev.pointerType && ev.pointerType !== 'mouse') return; var e = atr(ev.target); if (e === el) return; var bija = !!el; slept(); if (!e) return;
      el = e; T = w.setTimeout(function () { if (el === e && e.isConnected && atr(e) === e) radit(e); }, bija ? 0 : 140);      // (v1.1.185) atr vēlreiz: ja lapa pa to laiku pārzīmēta, burbulis bija tukšs
    }
    function sak(ev) {                                     // pieskāriena sākums: turot pirkstu – paskaidrojums arī uz pogas vai rindas
      nost = 0; if (ev.pointerType === 'mouse') { slept(); return; } pir = 1; var e = atr(ev.target); w.clearTimeout(tur); if (!e || !e.closest(PG) || e.closest('a')) return;
      tur = w.setTimeout(function () { radit(e, 1); nost = 1; }, 480);
    }
    function beidz() { w.clearTimeout(tur); }
    function klik(ev) {
      if (!pir) return; pir = 0; if (nost) { nost = 0; ev.preventDefault(); ev.stopPropagation(); return; }
      var e = atr(ev.target), bija = el; slept(); if (e && e !== bija && !e.closest(PG)) radit(e, 1);
    }
    function ritina() { beidz(); if (el) slept(); }
    function fok(ev) { var e = ev.target, r; try { r = e.matches(':focus-visible'); } catch (x) { r = 0; } if (!r || pir || !e.closest('[class*="fn-"], [class*="bp-"], [class*="mn-"]')) return; e = atr(e); if (e && e !== el) { slept(); radit(e); } }      // ar tastatūru (Tab)
    var N = [['pointerover', virs], ['pointerdown', sak], ['pointerup', beidz], ['pointercancel', beidz], ['click', klik], ['scroll', ritina], ['wheel', ritina], ['keydown', slept], ['focusin', fok], ['focusout', slept]];
    N.forEach(function (n) { d.addEventListener(n[0], n[1], { capture: true, passive: n[0] !== 'click' }); });
    w.__nhlSk = { v: V, beigt: function () { N.forEach(function (n) { d.removeEventListener(n[0], n[1], { capture: true }); }); slept(); if (b) b.remove(); w.__nhlSk = null; } };
  }
  try { var sk = d.createElement('script'); sk.textContent = '(' + skaidro.toString() + ')(window, document)'; (d.head || d.body).appendChild(sk); sk.remove(); } catch (e) {}
  if (!w.__nhlSk) skaidro(w, d);
  // ---- (v1.1.170) "?" pie Fantasy lapas virsraksta: īsa tūre pašā lapā ----
  // Soļi nāk no Python (lapas/fantasy/celvedis.py: FAN_GD_DALAS → data-tu): [kur lapā, nosaukums, teksts, ko tabulā pabīdīt redzamu]; telefonam – savs saraksts (m).
  // Kur lapā: "a || b" – pirmais, kas ir redzams; "a && b" – abi vienā rāmī; "^a" – tikai pirmais tāds elements; "~a" – cieši ap tekstu; beigās " @k,a,l,z" – rāmis par
  // tik pikseļiem lielāks. Rāda tikai soļus, kuru vieta ir lapā; pārējo ekrānu aptumšo un uzspiest neļauj. Datorā burbulis ir blakus izgaismotajai vietai, telefonā –
  // ekrāna apakšā. Beigās – tā pati sadaļa pamācībā (Fantasy guide).
  // (v1.1.173) Precīzāki rāmji: slīdošajās kartītēs – tikai pilnībā redzamās, garš saraksts turpinās aiz ekrāna malas, nevis tiek pārgriezts. Cits soļu saraksts –
  // pēc tā, kas lapā redzams (mc), un kamēr atvērts logs (v), piemēram, Team settings.
  function ture(w, d) {
    var V = '176', K = null, L = [], n = 0, O = null, R = null, B = null, E = [], tE = 0, gT = 0, raf = 0, zud = 0, no = null, f0 = null, t0 = 0, vf = null, sak = 0, tb = [], PAD = 7;
    if (w.__nhlTu && w.__nhlTu.v === V) return; if (w.__nhlTu) w.__nhlTu.beigt();
    function esc(t) { return String(t).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
    function mierigi() { return w.matchMedia('(prefers-reduced-motion: reduce)').matches; }
    function tel() { return w.innerWidth <= 640; }
    function augsa() { return parseFloat(w.getComputedStyle(d.documentElement).getPropertyValue('--tb-top')) || 0; }                // pielipusī augšējā josla (tbTop)
    function redz(e) { var r = e.getBoundingClientRect(); return r.width > 2 && r.height > 2 && w.getComputedStyle(e).visibility !== 'hidden'; }
    function galva() { return d.querySelector('[data-testid="stMain"]'); }
    function dala(s) {                                       // → [{ e: elements, c: cieši ap tekstu, m: papildu pikseļi }]
      var m = / @(-?\\d+),(-?\\d+),(-?\\d+),(-?\\d+)$/.exec(s), z, A; if (m) { s = s.slice(0, m.index); m = m.slice(1).map(Number); } z = s.charAt(0); if (z === '^' || z === '~') s = s.slice(1);
      try { A = Array.prototype.filter.call(d.querySelectorAll(s), redz); } catch (e) { A = []; } return (z === '^' ? A.slice(0, 1) : A).map(function (e) { return { e: e, c: z === '~', m: m }; });
    }
    function merki(s) { var A = []; s.split(' || ').some(function (v) { A = v.split(' && ').reduce(function (o, x) { return o.concat(dala(x)); }, []); return A.length; }); return A; }
    function izmeri(x) {
      var r = x.e.getBoundingClientRect(), g, z, u, q = null, m = x.m || [0, 0, 0, 0];
      if (x.c && r.width) {                                  // tikai redzamais teksts, nevis visa šūna
        g = d.createRange(); u = d.createTreeWalker(x.e, 4); while (u.nextNode()) if (u.currentNode.nodeValue.trim()) { g.selectNodeContents(u.currentNode); z = g.getBoundingClientRect(); if (z.width) q = q ? { left: Math.min(q.left, z.left), top: Math.min(q.top, z.top), right: Math.max(q.right, z.right), bottom: Math.max(q.bottom, z.bottom), width: 1, height: 1 } : z; }
        if (q) r = q;
      }
      return r.width && r.height ? { l: r.left - m[0], t: r.top - m[1], r: r.right + m[2], b: r.bottom + m[3] } : null;
    }
    function laukums() {                                     // viens rāmis ap visām soļa vietām
      var tg = Date.now(), q = null, A, P; if (tg - tE > 250 || !E.length || !E[0].e.isConnected) { E = merki(L[n][0]); tE = tg; }
      A = E.map(izmeri).filter(Boolean); P = A.filter(function (r) { return r.l >= -3 && r.r <= w.innerWidth + 3; }); (P.length ? P : A).forEach(function (r) { if (!q) q = r; else q = { l: Math.min(q.l, r.l), t: Math.min(q.t, r.t), r: Math.max(q.r, r.r), b: Math.max(q.b, r.b) }; });
      return q;
    }
    function ja(k) { return !k ? tel() : k.charAt(0) === '!' ? !merki(k.slice(1)).length : !!merki(k).length; }                      // "" – telefons; selektors – redzams; "!selektors" – nav redzams
    function stils() {
      if (d.getElementById('nhl-tu-css')) return; var c = d.createElement('style'); c.id = 'nhl-tu-css';
      c.textContent = '.nhl-tu{position:fixed;inset:0;z-index:1000150;overscroll-behavior:contain;touch-action:none}.nhl-tu *{box-sizing:border-box}.nhl-tu.tk{background:rgba(1,1,28,.74)}.nhl-tu .tu-r{position:fixed;left:0;top:0;border-radius:15px;pointer-events:none;box-shadow:0 0 0 3px #22d3ee,0 0 0 5000px rgba(1,1,28,.74)}.nhl-tu.tk .tu-r{display:none}'
        + ".nhl-tu .tu-b{position:fixed;left:0;top:0;width:min(350px,calc(100vw - 20px));padding:17px 18px 15px;border-radius:19px;background:#fff;color:#33456b;font:500 15px/1.5 Inter,system-ui,sans-serif;text-align:left;box-shadow:0 18px 50px rgba(0,0,0,.5);cursor:default}.nhl-tu .tu-n{display:block;font:700 12.5px/1 Inter,system-ui,sans-serif;color:#0e7490}"
        + ".nhl-tu .tu-v{display:block;margin:8px 0 4px;font:700 19px/1.25 'Plus Jakarta Sans',Inter,sans-serif;letter-spacing:-.01em;color:#0b1f4a}.nhl-tu .tu-p{display:flex;align-items:center;gap:9px;margin-top:16px}.nhl-tu .tu-p i{flex:1}"
        + ".nhl-tu button,.nhl-tu a.nav-a,.nhl-tu a.nav-a:is(:hover,:visited){display:inline-grid;place-items:center;min-height:42px;margin:0;padding:0 16px;border:1px solid rgba(11,31,74,.17)!important;border-radius:13px;background:#fff;color:#0b1f4a!important;font:700 14.5px/1 Inter,system-ui,sans-serif!important;text-decoration:none!important;white-space:nowrap;cursor:pointer;-webkit-tap-highlight-color:transparent}"
        + '.nhl-tu button:hover,.nhl-tu a.nav-a:hover{background:#eef4fb}.nhl-tu button.g{border-color:#0e7490!important;background:#0e7490;color:#fff!important}.nhl-tu button.g:hover{background:#0b5f76}.nhl-tu .tu-b .tu-x{position:absolute;right:9px;top:9px;display:grid;width:36px;min-height:36px;padding:0;border:0!important;border-radius:11px;color:#5b6b8c!important;font:500 23px/1 Inter,system-ui,sans-serif!important}.nhl-tu .tu-v{padding-right:26px}.nhl-tu :is(button,a):focus-visible{outline:3px solid #22d3ee;outline-offset:2px}.nhl-tu a.nav-a{border-color:rgba(14,116,144,.45)!important;color:#0e7490!important}'
        + '@media (max-width:640px){.nhl-tu .tu-b{left:10px;right:10px;width:auto;padding:16px 16px calc(14px + env(safe-area-inset-bottom,0px))}.nhl-tu .tu-p{flex-wrap:wrap}.nhl-tu button,.nhl-tu a.nav-a,.nhl-tu a.nav-a:is(:hover,:visited){min-height:46px}}@media (max-width:365px){.nhl-tu .tu-p{gap:6px}.nhl-tu .tu-p :is(button,a.nav-a,a.nav-a:hover,a.nav-a:visited){padding:0 11px;font-size:13.5px!important}}';
      (d.head || d.body).appendChild(c);
    }
    function burbulis() {
      var p = n === L.length - 1 || !L.length, s = L[n] || ['', K.b.n, 'The guide shows how this page works, step by step.'];
      B.innerHTML = '<button type="button" class="tu-x" data-tg="x" aria-label="Close">×</button>' + (L.length ? '<span class="tu-n">' + (n + 1) + ' / ' + L.length + '</span>' : '') + '<span class="tu-v" id="nhl-tu-v">' + esc(s[1]) + '</span><span id="nhl-tu-t">' + esc(s[2]) + '</span><div class="tu-p">'
        + (n ? '<button type="button" data-tg="-1">Back</button>' : (L.length > 1 ? '<button type="button" data-tg="x">Skip</button>' : '')) + '<i></i>'
        + (p ? '<a class="nav-a" data-nav="u:fantasy-guide?gs=' + esc(K.b.k) + '" href="' + esc(K.b.h) + '" target="_blank" rel="noopener">Open the guide ›</a><button type="button" class="g" data-tg="x">Done</button>' : '<button type="button" class="g" data-tg="1">Next</button>') + '</div>';
      var g = B.querySelector('.tu-p button.g'); if (g) g.focus({ preventScroll: true });
    }
    function galvT() {                                       // (v1.1.176) tabulas galva, kas ritinot paliek pie augšmalas: rāmis sākas zem tās un pirmā rinda ir redzama
      var e = E.length && E[0].e, t = e && e.closest('tbody') && e.closest('table'), c = t && t.tHead && t.tHead.rows[0] && t.tHead.rows[0].cells[0], g; if (!c || w.getComputedStyle(c).position !== 'sticky') return 0;
      for (g = t.parentElement; g && g !== galva(); g = g.parentElement) if (w.getComputedStyle(g).overflowY !== 'visible') return 0; return t.tHead.offsetHeight;
    }
    function ritinat() {                                    // soļa vieta – redzama, un burbulim blakus ir vieta
      var q = laukums(), m = galva(), a = augsa() + (gT = galvT()), H = w.innerHeight, W = w.innerWidth, h = B.offsetHeight + 26, b = B.offsetWidth + 26, ok; if (!q || !m) return;
      ok = q.t >= a + 8 && q.b <= H - (tel() ? h : 10) && (tel() || q.b + h <= H - 8 || q.t - h >= a + 4 || q.r + b <= W - 8 || q.l - b >= 8); if (ok) return;
      m.scrollBy({ top: q.t - a - (q.b - q.t < 160 ? Math.max(26, Math.min(170, (H - a - h - q.b + q.t) / 2)) : 26), behavior: mierigi() ? 'auto' : 'smooth' });          // mazai vietai – arī tas, kas ir virs tās
    }
    function pabidit(s) {                                   // telefonā tabula ir platāka par ekrānu: pabīda, lai redzams tas, par ko ir solis
      var e = s && merki(s)[0], g, r, q, c; e = e && e.e; g = e && e.parentElement; while (g && !(g.scrollWidth > g.clientWidth + 4 && /auto|scroll/.test(w.getComputedStyle(g).overflowX))) g = g.parentElement; if (!g) return;
      r = e.getBoundingClientRect(); q = g.getBoundingClientRect(); c = g.querySelector('tbody td'); if (r.right <= q.right - 6) return;
      if (!tb.some(function (x) { return x[0] === g; })) tb.push([g, g.scrollLeft]); g.scrollLeft += r.left - q.left - (c ? c.offsetWidth : 0) - 10;
    }
    function uz(i) { n = i; E = []; gT = 0; f0 = vf; t0 = Date.now(); burbulis(); if (L.length) { pabidit(L[n][3]); ritinat(); } }
    function kadrs() {
      raf = O ? w.requestAnimationFrame(kadrs) : 0; if (!O) return;
      var W = w.innerWidth, H = w.innerHeight, a = augsa(), bw = B.offsetWidth, bh = B.offsetHeight, q = L.length ? laukums() : null, tg = Date.now(), f, k, x, y, u;
      u = d.querySelector('.fn-q[data-tu]'); if (u && u.getAttribute('data-tu') === K.z && (q || !L.length)) zud = 0; else if (!zud) zud = tg; else if (tg - zud > 1200) { if (u && u.getAttribute('data-tu') === K.z && n < L.length - 1) { zud = 0; uz(n + 1); } else beigt(); return; }
      if (!q) { if (!L.length) { B.style.left = Math.round((W - bw) / 2) + 'px'; B.style.top = Math.round((H - bh) / 2) + 'px'; } return; }
      f = { l: Math.max(5, q.l - PAD), t: Math.max(a + gT + (gT ? -4 : 3), q.t - PAD), r: Math.min(W - 5, q.r + PAD), b: Math.min(H + 40, q.b + PAD) }; if (f.b < f.t + 20) f.b = f.t + 20;                        // garš saraksts turpinās aiz burbuļa vai ekrāna malas
      vf = f; k = mierigi() || !f0 ? 1 : Math.min(1, (tg - t0) / 280); if (k < 1) { k = 1 - Math.pow(1 - k, 3); f = { l: f0.l + (f.l - f0.l) * k, t: f0.t + (f.t - f0.t) * k, r: f0.r + (f.r - f0.r) * k, b: f0.b + (f.b - f0.b) * k }; }
      R.style.transform = 'translate(' + f.l.toFixed(1) + 'px,' + f.t.toFixed(1) + 'px)'; R.style.width = (f.r - f.l).toFixed(1) + 'px'; R.style.height = (f.b - f.t).toFixed(1) + 'px'; f = vf;
      if (tel()) { B.style.left = '10px'; y = f.t > H - bh - 60 ? Math.max(a + 10, 10) : H - bh - 10; B.style.top = Math.round(y) + 'px'; return; }
      x = Math.max(10, Math.min(W - bw - 10, (f.l + f.r - bw) / 2)); y = Math.max(a + 10, Math.min(H - bh - 10, f.t));
      if (f.b + 14 + bh <= H - 10) y = f.b + 14; else if (f.t - 14 - bh >= a + 4) y = f.t - 14 - bh; else if (f.r + 14 + bw <= W - 8) x = f.r + 14; else if (f.l - 14 - bw >= 8) x = f.l - 14 - bw; else y = H - bh - 22;
      B.style.left = Math.round(x) + 'px'; B.style.top = Math.round(y) + 'px';
    }
    function atvert(p) {
      try { K = JSON.parse(p.getAttribute('data-tu')); } catch (e) { return; } beigt(); K.z = p.getAttribute('data-tu'); no = p; sak = galva() ? galva().scrollTop : 0; var lg = (K.v || []).filter(function (x) { return ja(x[0]); })[0]; K.b = lg ? { k: lg[1], n: lg[2], h: lg[3] } : { k: K.k, n: K.n, h: K.h };
      L = (lg ? lg[4] : K.m && ja(K.mc) ? K.m : K.d).filter(function (s) { return merki(s[0]).length; }); stils();
      O = d.createElement('div'); O.className = 'nhl-tu' + (L.length ? '' : ' tk'); O.setAttribute('role', 'dialog'); O.setAttribute('aria-modal', 'true'); O.setAttribute('aria-labelledby', 'nhl-tu-v'); O.setAttribute('aria-describedby', 'nhl-tu-t'); O.innerHTML = '<div class="tu-r"></div><div class="tu-b" aria-live="polite"></div>'; d.body.appendChild(O);
      R = O.firstChild; B = O.lastChild; vf = f0 = null; zud = 0; uz(0); kadrs(); try { w.localStorage.setItem('nhl_ture', '1'); } catch (e) {} d.documentElement.removeAttribute('data-tu0');
    }
    function beigt() {                                      // aizver un atgriež lapu, kā tā bija pirms tūres
      if (raf) w.cancelAnimationFrame(raf); raf = 0; if (!O) return; O.remove(); O = null; tb.forEach(function (x) { if (x[0].isConnected) x[0].scrollLeft = x[1]; }); tb = [];
      if (no && no.isConnected) { no.focus({ preventScroll: true }); if (galva()) galva().scrollTo({ top: sak, behavior: mierigi() ? 'auto' : 'smooth' }); }
    }
    function klik(e) {
      var t = e.target, p = t && t.closest ? t.closest('.fn-q[data-tu]') : null, g; if (p) { e.preventDefault(); e.stopPropagation(); atvert(p); return; }
      if (!O || !O.contains(t)) return; if (t.closest('a[data-nav]')) { no = null; w.setTimeout(beigt, 0); return; }
      g = t.closest('[data-tg]'); e.preventDefault(); e.stopPropagation(); if (!g) return; g = g.getAttribute('data-tg'); if (g === 'x') beigt(); else if (L[n + +g]) uz(n + +g);
    }
    function taust(e) {
      if (!e.isTrusted) return;                              // navIet sūta mākslīgu Enter slēptajam laukam – tas nav lietotāja taustiņš
      if (!O) { var p = e.target && e.target.closest ? e.target.closest('.fn-q[data-tu]') : null; if (p && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); e.stopPropagation(); atvert(p); } return; }
      if (e.key === 'Escape') beigt(); else if (e.key === 'ArrowRight') { if (L[n + 1]) uz(n + 1); } else if (e.key === 'ArrowLeft') { if (n) uz(n - 1); }
      else if (e.key === 'Tab') { var F = Array.prototype.slice.call(B.querySelectorAll('button, a')), i = F.indexOf(d.activeElement); F[(i + (e.shiftKey ? F.length - 1 : 1)) % F.length].focus(); } else { if (!O.contains(e.target)) { e.preventDefault(); e.stopPropagation(); } return; }
      e.preventDefault(); e.stopPropagation();
    }
    function izmers() { if (O && L.length) ritinat(); }
    d.addEventListener('click', klik, true); d.addEventListener('keydown', taust, true); w.addEventListener('resize', izmers);
    try { if (!w.localStorage.getItem('nhl_ture')) d.documentElement.setAttribute('data-tu0', ''); } catch (e) {}                   // kamēr nav izmantota, "?" divreiz viegli iepulsējas
    w.__nhlTu = { v: V, atvert: atvert, stav: function () { return O ? { n: n, k: L.length, d: L.map(function (s) { return s[1]; }) } : null; }, beigt: function () { beigt(); d.removeEventListener('click', klik, true); d.removeEventListener('keydown', taust, true); w.removeEventListener('resize', izmers); w.__nhlTu = null; } };
  }
  try { var tr = d.createElement('script'); tr.textContent = '(' + ture.toString() + ')(window, document)'; (d.head || d.body).appendChild(tr); tr.remove(); } catch (e) {}
  if (!w.__nhlTu) ture(w, d);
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
  function logsAtv() { return Array.prototype.some.call(d.querySelectorAll('[role="dialog"]'), function (x) { return x.getClientRects().length > 0; }); }      // (v1.1.166) aizvērtais iestatījumu panelis neskaitās
  function gaidaBeigas(a) {               // (v1.1.93) "ielādējas" pulsēšana beidzas, kad atvērts dialogs (spēlētāja kartīte), saite pazudusi vai pēc 10 s
    var t0 = Date.now(), nav0 = a.getAttribute('data-nav'), sakta = false, iv = w.setInterval(function () {
      // (v1.1.105) arī, ja React šo pašu elementu izmantoja citai saitei (nākamais spēlētājs sarakstā vairs nemirgo)
      // (v1.1.164) un kad izpilde ir beigusies – Fantasy card sarakstā uzspiestā rinda paliek tajā pašā vietā
      var ap = d.querySelector('[data-testid="stApp"]'), st = ap ? ap.getAttribute('data-test-script-state') : '', beidza = sakta && st !== 'running';
      if (st === 'running') sakta = true;
      if (beidza || logsAtv() || !a.isConnected || a.getAttribute('data-nav') !== nav0 || Date.now() - t0 > 10000) { a.classList.remove('kal-gaida'); w.clearInterval(iv); }
    }, 200);
  }
  function navKlik(e) {
    var t = e.target; if (!t || !t.closest || e.button || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
    var a = t.closest('a[data-nav], [role="button"][data-nav]');      // (v1.1.172) + poga līgas kartītes iekšpusē (Last night)
    // (v1.1.162) spēlētāja / komandas šūna: atver arī foto, otrā rinda un tukšā vieta blakus vārdam (lielāks laukums pirkstam); birkas ar paskaidrojumu – nē
    if (!a && !t.closest('a, button, input, label, summary, .tip, .tbh, .bubble, [data-tip], [title], [data-sk]')) {
      var su = t.closest('.fn-pc') || t.closest('.fn-tb td, .tb:not(.tb-izv) td'), sa = su ? su.querySelectorAll('a[data-nav]') : [];
      var iz = w.getSelection ? w.getSelection() : null;
      if (sa.length === 1 && (!iz || iz.isCollapsed)) a = sa[0];
    }
    if (!a) return;
    if (navIet(a.getAttribute('data-nav'))) {
      e.preventDefault(); e.stopPropagation();
      if (!a.matches('.fn-tj-x')) { a.classList.add('kal-gaida'); gaidaBeigas(a); }   // (v1.1.105) × izmēģināto maiņu joslā nepulsē (React to pašu elementu atdod nākamajai maiņai)
    }
  }
  function navTaust(e) {                                               // (v1.1.172) tai pašai pogai – Enter / atstarpe
    var t = e.target; if ((e.key !== 'Enter' && e.key !== ' ') || !t || !t.matches || !t.matches('[role="button"][data-nav]:not(a)')) return;
    e.preventDefault(); e.stopPropagation(); t.click();
  }
  // ---- (v1.1.166) Schedule: dienas galva ir poga – tabulā paliek komandas, kas spēlē izvēlētajās dienās (rindu klases d0…d6), dienas kolonna izcelta, pārējās blāvas ----
  // (v1.1.171) Vairākas dienas: komandas, kurām tajās ir visvairāk spēļu – trīs dienas pēc kārtas nespēlē neviena, tāpēc agrāk saraksts palika tukšs.
  function grKlik(e) {
    var t = e.target; if (!t || !t.closest || (e.type === 'keydown' && e.key !== 'Enter' && e.key !== ' ')) return;
    var p = t.closest('.kd-i[data-gd], .kd-x'), tb = p && p.closest('table'); if (!tb) return;
    e.preventDefault(); var L = Array.prototype.slice.call(tb.querySelectorAll('.kd-i[data-gd]')), izv = [], n = 0;
    if (p.matches('.kd-x')) L.forEach(function (x) { x.setAttribute('aria-pressed', 'false'); });
    else p.setAttribute('aria-pressed', p.getAttribute('aria-pressed') === 'true' ? 'false' : 'true');
    L.forEach(function (x) { var i = x.getAttribute('data-gd'), a = x.getAttribute('aria-pressed') === 'true'; if (a) izv.push('d' + i); tb.classList.toggle('g' + i, a); });
    tb.classList.toggle('atl', izv.length > 0);
    var R = Array.prototype.slice.call(tb.querySelectorAll('tbody tr')), z = izv.length, C = R.map(function (r) { return izv.filter(function (k) { return r.classList.contains(k); }).length; }), mx = z ? Math.max.apply(null, C) : 0;
    R.forEach(function (r, i) { r.hidden = C[i] !== mx; if (!r.hidden) n++; });
    var sk = tb.querySelector('.kd-n'), tx = tb.querySelector('.kd-t'), sv = z < 2 ? '' : (mx < z ? mx + ' of ' + z : (z === 2 ? 'both days' : 'all ' + z));
    if (sk) sk.setAttribute('data-n', n); if (tx) { tx.setAttribute('data-s', sv); tx.setAttribute('data-t', sv && 'play ' + sv + (z === 2 && mx === z ? '' : ' days')); }
  }
  var MEKL_VEIDI = { p: 'Player', g: 'Goalie', r: 'Referee', t: 'Team' };
  function norm(s) { return String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase(); }
  function meklSar(D) {
    D = D || w.__nhlMekl; if (!D || !D.i) return [];
    if (!D._n) D.i.forEach(function (it) { it._n = norm(it[2]); it._w = it._n.split(/[\\s\\-'’.]+/); it._k = norm(it[1]); });
    D._n = 1; return D.i;
  }
  function meklAtrast(q, D, flt) {                 // (v1.1.109) D – datu avots (augšējā lupa: __nhlMekl; lapas meklētājs: data-avots)
    q = norm(q).trim(); if (!q) return [];
    var tok = q.split(/\\s+/), out = [];
    meklSar(D).forEach(function (it) {
      if (flt && !flt(it)) return;
      var sc = 0, pl = it._w.length - 1;
      for (var i = 0; i < tok.length; i++) {
        var tk = tok[i], best = 0;
        // (v1.1.107) vesels vārds 4, vārda sākums 3, uzvārds +1 – "connor" atrod arī Kyle Connor (agrāk vārda Connor… spēlētāji viņu izspieda)
        for (var j = 0; j < it._w.length; j++) {
          var b_ = it._w[j] === tk ? 4 : (it._w[j].indexOf(tk) === 0 ? 3 : 0);
          if (b_ && j === pl && it[0] !== 't') b_ += 1;
          if (b_ > best) best = b_;
        }
        if (!best && it._n.indexOf(tk) >= 0) best = 1;
        if (!best && it[0] === 't' && it._k.indexOf(tk) === 0) best = 3;
        if (!best) return;
        sc += best;
      }
      if (it._n.indexOf(q) === 0) sc += 1;
      if (it[0] === 't' && it._k === q) sc += 6;
      out.push([sc, it]);
    });
    out.sort(function (a, b) { return b[0] - a[0] || b[1][5] - a[1][5]; });
    var rez = out.slice(0, 10).map(function (x) { return x[1]; });
    // (v1.1.107) pirmā ir komanda (pilns vārds no nosaukuma vai saīsinājums) → zem tās viss sastāvs alfabētiski pēc uzvārda
    var kom = rez.filter(function (it) { return it[0] === 't'; });
    if (kom.length === 1 && rez[0] === kom[0]) {
      var tk_ = kom[0], pilns = tok.every(function (t) { return tk_._w.indexOf(t) >= 0 || tk_._k === t; });
      if (pilns) {
        var sast = meklSar(D).filter(function (it) { return (it[0] === 'p' || it[0] === 'g') && it[4] === tk_[1] && (!flt || flt(it)); });
        sast.sort(function (a, b) { var x = a._w[a._w.length - 1], y = b._w[b._w.length - 1]; return x < y ? -1 : (x > y ? 1 : (a._n < b._n ? -1 : 1)); });
        rez = [tk_].concat(sast);
      }
    }
    return rez;
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function meklEl() { return d.querySelector('.st-key-topbar .mekl'); }
  function meklZimet(m_) {
    var m = m_ || meklEl(); if (!m) return;
    var D = (m_ && w[m_.getAttribute('data-avots')]) || w.__nhlMekl || { l: {} };
    var inp = m.querySelector('.mekl-in'), sar = m.querySelector('.mekl-sar'), q = inp.value;
    var flt = m_ ? inlFiltrs(m_) : null, visi = false;
    var rez = meklAtrast(q, D, flt);
    if (m_ && !q.trim() && m_.hasAttribute('data-tikai')) {          // (v1.1.111) neliels saraksts (piem. tavs sastāvs) – tukšā laukā rāda visus
      rez = meklSar(D).filter(function (it) { return it[0] !== 't' && flt(it); }).sort(function (a, b) { return a._n < b._n ? -1 : 1; });
      visi = true;
    }
    m.__rez = rez; m.__iz = rez.length ? 0 : -1;
    if (!q.trim() && !visi) { sar.innerHTML = ''; return; }        // (v1.1.83) tukšs lauks – bez paskaidrojuma burbuļa
    if (!rez.length) {                                              // (v1.1.161) spēlētājs ir, bet ne šajā sarakstā (cits sastāvs, jau izvēlēts)
      var cits = flt ? meklAtrast(q, D, null).filter(function (it) { return it[0] !== 't'; })[0] : null;
      sar.innerHTML = '<div class="mekl-tuks">' + (cits ? '<b>' + esc(cits[2]) + '</b> is not in this list' : 'Nothing found for “' + esc(q) + '”') + '</div>'; return;
    }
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
  // (v1.1.109) lapas meklētājs (.mekl-inl, piem. Fantasy card): tāds pats saraksts kā lupai; komanda → sastāvs; spēlētājs → data-uz + id
  // (v1.1.110) telefonā atvērts lapas meklētājs paceļas joslas vietā (kā lupa); saraksta augstums – līdz tastatūrai (visualViewport)
  function inlVh() {
    var vv = w.visualViewport, h = vv ? vv.height : w.innerHeight;
    d.querySelectorAll('.mekl-inl.atv').forEach(function (x) { x.style.setProperty('--mekl-vh', Math.round(h) + 'px'); });
  }
  function inlFiltrs(mi) {             // data-veidi (p/g/t), data-tikai (atļautie id), data-izsl (izslēgtie id)
    var v = mi.getAttribute('data-veidi') || 'pgt', ti = mi.getAttribute('data-tikai'), iz = mi.getAttribute('data-izsl');
    var T = ti !== null ? ',' + ti + ',' : null, I = iz ? ',' + iz + ',' : '';
    return function (it) {
      if (v.indexOf(it[0]) < 0) return false;
      if (it[0] === 't') return true;
      if (T !== null && T.indexOf(',' + it[1] + ',') < 0) return false;
      return !(I && I.indexOf(',' + it[1] + ',') >= 0);
    };
  }
  function inlRedzams(mi) {            // (v1.1.153) Try / sastāva lauki: lapa pabīdās, lai atvērtais saraksts ir redzams viss
    if (!mi.classList.contains('pl') || !w.matchMedia('(min-width: 761px)').matches) return;
    w.setTimeout(function () { var s = mi.querySelector('.mekl-sar'); if (s && s.offsetHeight) s.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); }, 40);
  }
  function inlAtv(mi) { mi.classList.add('atv'); inlVh(); }
  if (w.visualViewport && !w.__nhlInlVv) { w.__nhlInlVv = 1; w.visualViewport.addEventListener('resize', inlVh); }
  function inlIet(mi, k) {
    var inp = mi.querySelector('.mekl-in'), t_ = k.split(':')[0], id = k.slice(t_.length + 1);
    if (t_ === 't') {
      var D = w[mi.getAttribute('data-avots')], it = D && D.i ? D.i.filter(function (x) { return x[0] === 't' && x[1] === id; })[0] : null;
      inp.value = it ? it[2] : id; meklZimet(mi); try { inp.focus(); } catch (e) {} return;
    }
    inp.value = ''; mi.classList.remove('atv'); try { inp.blur(); } catch (e) {}
    meklZimet(mi); navIet(mi.getAttribute('data-uz') + id);
  }
  function meklKlik(e) {
    var t = e.target; if (!t || !t.closest) return;
    var mi = t.closest('.mekl-inl');
    d.querySelectorAll('.mekl-inl.atv').forEach(function (x) { if (x !== mi) x.classList.remove('atv'); });
    if (mi && t === mi) {                    // (v1.1.110) klikšķis uz aptumšotā fona (telefonā) – aizver
      e.preventDefault(); mi.classList.remove('atv'); var ib = mi.querySelector('.mekl-in'); if (ib) ib.blur(); return;
    }
    if (mi) {
      var it_ = t.closest('.mekl-it'); if (it_) { e.preventDefault(); inlIet(mi, it_.getAttribute('data-k')); return; }
      if (t.closest('.mekl-x')) { e.preventDefault(); var i_ = mi.querySelector('.mekl-in'); i_.value = ''; meklZimet(mi); i_.focus(); return; }
      if (t.closest('.mekl-in')) { inlAtv(mi); meklZimet(mi); inlRedzams(mi); }
      return;
    }
    var m = meklEl(); if (!m) return;
    if (t.closest('.pf-mekl')) { e.preventDefault(); meklAtvert(); return; }     // (v1.1.99) tukšās spēlētāja lapas poga "Search players"
    if (t.closest('.mekl-poga')) { e.preventDefault(); if (m.classList.contains('atv')) meklAizvert(); else meklAtvert(); return; }
    if (t.closest('.mekl-x')) { e.preventDefault(); meklAizvert(); return; }
    var it = t.closest('.mekl-it'); if (it) { e.preventDefault(); meklIet(it.getAttribute('data-k')); return; }
    if (m.classList.contains('atv') && !t.closest('.mekl')) meklAizvert();
  }
  function msIzvele(e) {                  // (v1.1.83) telefonā: izvēlējies spēlētāju multiselect sarakstā → saraksts un tastatūra aizveras
    if (!w.matchMedia('(hover: none)').matches) return;
    var t = e.target; if (!t || !t.closest || !t.closest('[data-testid="stMultiSelectDropdown"] [role="option"]')) return;
    w.setTimeout(function () { var a = d.activeElement; if (a && a.tagName === 'INPUT' && a.closest('[data-testid="stMultiSelect"]')) a.blur(); }, 80);
  }
  function meklIevade(e) {
    if (!(e.target && e.target.classList && e.target.classList.contains('mekl-in'))) return;
    var mi = e.target.closest('.mekl-inl'); if (mi) { inlAtv(mi); meklZimet(mi); return; }
    meklZimet();
  }
  function meklTaust(e) {
    if (e.key === '/' && !e.ctrlKey && !e.metaKey && !e.altKey) {          // (v1.1.164) "/" – uz Fantasy card meklētāju (ja neraksta citā laukā)
      var fk = d.querySelector('.mekl-inl.fc-mk .mekl-in'), ak = d.activeElement;
      if (fk && !(ak && (/^(INPUT|TEXTAREA|SELECT)$/.test(ak.tagName) || ak.isContentEditable)) && !logsAtv()) { e.preventDefault(); fk.focus(); return; }
    }
    var t = e.target;
    if ((e.key === 'Enter' || e.key === ' ') && t && t.classList && t.classList.contains('mekl-poga')) { e.preventDefault(); meklAtvert(); return; }
    if (e.key === '/' && !(t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.isContentEditable))) { e.preventDefault(); meklAtvert(); return; }
    if (!t || !t.classList || !t.classList.contains('mekl-in')) return;
    var mi = t.closest('.mekl-inl');
    var m = mi || meklEl(), rez = (m && m.__rez) || [], its = m ? m.querySelectorAll('.mekl-it') : [];
    if (e.key === 'Escape') { e.preventDefault(); if (mi) { mi.classList.remove('atv'); t.blur(); } else meklAizvert(); return; }
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault(); if (!rez.length) return;
      m.__iz = (m.__iz + (e.key === 'ArrowDown' ? 1 : -1) + rez.length) % rez.length;
      its.forEach(function (x, i) { x.classList.toggle('iz', i === m.__iz); });
      if (its[m.__iz] && its[m.__iz].scrollIntoView) its[m.__iz].scrollIntoView({ block: 'nearest' });
      return;
    }
    if (e.key === 'Enter') {
      e.preventDefault(); if (!rez.length || m.__iz < 0) return;
      var k_ = rez[m.__iz][0] + ':' + rez[m.__iz][1];
      if (mi) inlIet(mi, k_); else meklIet(k_);
    }
  }
  var reg = [['click', rsKlik], ['keydown', rsKlik], ['change', rzMaina], ['click', klik], ['click', meklKlik], ['click', navKlik], ['click', msIzvele], ['click', zinKlik], ['keydown', zinTaust], ['click', iestKlik], ['keydown', iestTaust], ['click', grKlik], ['keydown', grKlik], ['keydown', navTaust], ['input', meklIevade], ['keydown', meklTaust],
             ['click', kalCmp], ['click', tbIzv], ['keydown', taustins], ['pointerover', atvert], ['touchstart', atvert], ['focusin', atvert], ['scroll', plan]];
  reg.forEach(function (n) { d.addEventListener(n[0], n[1], true); });
  w.addEventListener('resize', plan);
  w.addEventListener('message', zinasZina);                 // (v1.1.187) ikonas lapa (nhl-ikona)
  plan();
  w.__nhlIzv = { reg: reg, mo: mo, tch: tch };
  tbSkats(); sodSkats();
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
    arejai({ nhl: 'motivs', m: t ? 'tumss' : 'gaiss' });              // (v1.1.180) telefona ikonas lapa: augšējās joslas krāsa
    iframes(t); tabuBultas(t); tumsieLauki(t);
    if (d.getElementById('nhl-iest')) iestPanelis(); }
  // ---- iestatījumi (kopš v1.1.83): zobrata poga joslā (motīva pogas vietā) → panelis: motīvs, tabulu kustība, skats telefonā.
  // localStorage: nhl_motivs (gaiss/tumss), nhl_tb_kust, nhl_sturi un nhl_gaisma ('0' = izslēgta), nhl_skats (auto/tablet/desktop – tikai skārienekrāniem).
  function lsGet(k, n) { try { var v = w.localStorage.getItem(k); return v === null ? n : v; } catch (e) { return n; } }
  function lsSet(k, v) { try { w.localStorage.setItem(k, v); } catch (e) {} }
  function skar() { return w.matchMedia('(hover: none) and (pointer: coarse)').matches; }
  var SKATI = { tablet: 'width=1024', desktop: 'width=1440' };     // (v1.1.84) 1440 – joslā redzams arī "Updated …" teksts
  function skatsDok() { var r = [d]; try { if (w.top && w.top !== w && w.top.document) r.push(w.top.document); } catch (e) {} return r; }
  // (v1.1.84) lietotne no sākuma ekrāna ikonas (nhl-ikona, cita vietne): ārējā lapa nav pieejama → tai sūta ziņu (skats, adrese)
  function arejaCita() { try { return w.top !== w && !w.top.document; } catch (e) { return true; } }
  function arejai(z) { if (arejaCita()) { try { w.top.postMessage(z, '*'); } catch (e) {} } }
  function adreseSutit() {               // pašreizējā lapa (bez /~/+ un embed parametriem) → ikonas lapa to atceras atsvaidzināšanai
    if (!arejaCita()) return;
    var p = w.location.pathname, q = new URLSearchParams(w.location.search);
    if (p.indexOf('/~/+') === 0) p = p.slice(4);
    p = p || '/';
    q.delete('embed'); q.delete('embed_options');
    var s = q.toString(), a = p + (s ? '?' + s : '');
    if (w.__nhlAdrese !== a) { w.__nhlAdrese = a; arejai({ nhl: 'adrese', p: a }); }
  }
  function kjLaiks() {                   // (v1.1.84) kājenes pulkstenis (Rīgas laiks) + ierīces laiks, ja tā ir citā laika joslā
    d.querySelectorAll('.kj-tz').forEach(function (el) {
      var n = new Date(), b = el.querySelector('.kj-tagad'), y = el.querySelector('.kj-jusu');
      try { if (b) b.textContent = n.toLocaleTimeString('en-GB', { timeZone: 'Europe/Riga', hour: '2-digit', minute: '2-digit' }); } catch (e) {}
      var rOff = parseInt(el.getAttribute('data-off'), 10), jOff = -n.getTimezoneOffset();
      if (y && isFinite(rOff) && jOff !== rOff) {
        y.textContent = ' · your device ' + n.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' }) + ' (UTC' + (jOff >= 0 ? '+' : '−') + Math.abs(jOff / 60) + ')';
        y.hidden = false;
      }
    });
  }
  function cdLaiks() {                   // (v1.1.163) Action feed "Before puck · 5h 12m 43s": atskaite līdz spēles sākumam; pēc sākuma lapa pati pārrēķina uzdevumus
    d.querySelectorAll('[data-cd]').forEach(function (el) {
      var cd = +el.getAttribute('data-cd'), sv = +el.getAttribute('data-sv');
      if (el.__cd !== cd) { el.__cd = cd; el.__nob = Math.abs(sv - Date.now()) > 120000 ? sv - Date.now() : 0; }        // ierīces pulkstenis stipri nepareizs → servera laiks
      var s = Math.round((cd - Date.now() - el.__nob) / 1000), t = 'started';
      if (s > 0) {
        var h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), c = s % 60;
        t = (h ? h + 'h ' : '') + (m < 10 ? '0' : '') + m + 'm ' + (c < 10 ? '0' : '') + c + 's';
      }
      if (el.textContent !== t) el.textContent = t;
      if (el.classList.contains('driz') !== (s < 1800)) el.classList.toggle('driz', s < 1800);
      if (s < -8 && w.__nhlCdPed !== cd && d.visibilityState === 'visible' && !logsAtv() && !/^(INPUT|TEXTAREA)$/.test((d.activeElement || {}).tagName || '')) {
        w.__nhlCdPed = cd; navIet('x:0');
      }
    });
  }
  if (w.__nhlCdInt) w.clearInterval(w.__nhlCdInt);
  w.__nhlCdInt = w.setInterval(cdLaiks, 1000); cdLaiks();
  if (w.__nhlKjInt) w.clearInterval(w.__nhlKjInt);
  w.__nhlKjInt = w.setInterval(kjLaiks, 15000); w.setTimeout(kjLaiks, 300);
  if (w.__nhlAdrInt) w.clearInterval(w.__nhlAdrInt);
  w.__nhlAdrese = null; w.__nhlAdrInt = w.setInterval(adreseSutit, 700); adreseSutit();
  function skatsPiem() {                   // "Desktop site": maina viewport (arī streamlit.app ārējā lapā), pārlūks parāda platāku lapu samazinātu
    var v = skar() ? lsGet('nhl_skats', 'auto') : 'auto';
    skatsDok().forEach(function (dd) {
      try {
        var m = dd.querySelector('meta[name="viewport"]');
        if (!m) { if (v === 'auto') return; m = dd.createElement('meta'); m.name = 'viewport'; (dd.head || dd.documentElement).appendChild(m); }
        if (!m.hasAttribute('data-nhl-orig')) m.setAttribute('data-nhl-orig', m.getAttribute('content') || 'width=device-width, initial-scale=1');
        var c = SKATI[v] || m.getAttribute('data-nhl-orig'); if (m.getAttribute('content') !== c) m.setAttribute('content', c);
      } catch (e) {}
    });
    arejai({ nhl: 'skats', v: v });
    d.documentElement.classList.toggle('skar', skar());
    d.querySelectorAll('.kj-skats').forEach(function (a) { a.textContent = v === 'auto' ? 'Desktop site' : 'Mobile site'; });
  }
  var GEAR = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">'
    + '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1'
    + 'a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1'
    + 'a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1'
    + 'a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/></svg>';
  function iestPanelis() {
    var p = d.getElementById('nhl-iest');
    if (!p) {
      p = d.createElement('div'); p.id = 'nhl-iest'; p.className = 'iest-pan'; p.setAttribute('role', 'dialog'); p.setAttribute('aria-label', 'Settings');
      p.innerHTML = '<div class="iest-gal"><span>Settings</span><button type="button" class="iest-x" aria-label="Close">×</button></div>'
        + '<div class="iest-r iest-konts"><span>Signed in<small class="iest-plans"></small></span>'
        + '<button type="button" class="iest-iziet">Log out</button></div>'
        + '<div class="iest-r"><span>Theme</span><div class="iest-seg" data-k="nhl_motivs"><button type="button" data-v="tumss">Dark</button>'
        + '<button type="button" data-v="gaiss">Light</button></div></div>'
        + '<div class="iest-r"><span>Table swipe hint<small>On phones a wide table slides once to show there are more columns</small></span>'
        + '<button type="button" class="iest-sl" role="switch" data-k="nhl_tb_kust" aria-label="Table swipe hint"></button></div>'
        + '<div class="iest-r"><span>League card animation<small>In Fantasy the coloured corners of your selected league move now and then while the page is idle</small></span>'
        + '<button type="button" class="iest-sl" role="switch" data-k="nhl_sturi" aria-label="League card animation"></button></div>'
        + '<div class="iest-r"><span>Goal light<small>The card of any of your leagues flashes red when your team scores there</small></span>'
        + '<button type="button" class="iest-sl" role="switch" data-k="nhl_gaisma" aria-label="Goal light"></button></div>'
        + '<div class="iest-r iest-zin"><span>Phone alerts<small>A message on your phone before the games when your lineup needs a change</small></span>'
        + '<button type="button" class="zin-b" data-zatv="1">Set up</button></div>'
        + '<div class="iest-r iest-skats"><span>Layout<small>Tablet and Desktop show the wider page, zoomed out to fit your screen</small></span>'
        + '<div class="iest-seg" data-k="nhl_skats"><button type="button" data-v="auto">Phone</button><button type="button" data-v="tablet">Tablet</button>'
        + '<button type="button" data-v="desktop">Desktop</button></div></div>'
        + '<div class="iest-dat">On a computer the layout follows the window width – make the window narrower to see the phone layout.</div>';
      d.body.appendChild(p);
    }
    p.classList.toggle('skar', skar());
    var vt = d.querySelector('.st-key-topbar .tema-vieta'), pl = p.querySelector('.iest-plans');
    if (vt && pl) pl.textContent = 'Plan: ' + (vt.getAttribute('data-plans-nos') || '–');
    p.classList.toggle('zin', !!(vt && vt.hasAttribute('data-zin')));                             // (v1.1.187) ziņas telefonā – tikai kontam, kurā tās ir
    var vs = !!(vt && vt.hasAttribute('data-viesis')), kt = p.querySelector('.iest-konts > span'), bt = p.querySelector('.iest-iziet');
    if (kt && kt.firstChild) kt.firstChild.nodeValue = vs ? 'Not signed in' : 'Signed in';      // (v1.1.95) publiskajā režīmā viesis
    if (bt) { bt.textContent = vs ? 'Sign in' : 'Log out'; bt.classList.toggle('ieiet', vs); }
    p.querySelectorAll('.iest-seg').forEach(function (g) {
      var k = g.getAttribute('data-k'), v = k === 'nhl_motivs' ? (tumss() ? 'tumss' : 'gaiss') : lsGet(k, 'auto');
      g.querySelectorAll('button').forEach(function (b) { b.classList.toggle('akt', b.getAttribute('data-v') === v); });
    });
    p.querySelectorAll('.iest-sl').forEach(function (sl) { sl.setAttribute('aria-checked', iestIesl(sl.getAttribute('data-k')) ? 'true' : 'false'); });
    return p;
  }
  function iestIesl(k) {                    // (v1.1.166) slēdzis: nav izvēlēts → ieslēgts; miera animācija ar ierīces "reduce motion" → izslēgta
    var v = lsGet(k, null); return v === null ? !(k === 'nhl_sturi' && w.matchMedia('(prefers-reduced-motion: reduce)').matches) : v !== '0';
  }
  function iestAtv() { var p = d.getElementById('nhl-iest'); return !!(p && p.classList.contains('atv')); }
  function iestAizvert() { var p = d.getElementById('nhl-iest'); if (p) p.classList.remove('atv');
    var b = d.querySelector('.st-key-topbar .iest-poga'); if (b) b.setAttribute('aria-expanded', 'false'); }
  function iestAtvert() {
    var p = iestPanelis(), b = d.querySelector('.st-key-topbar .iest-poga');
    if (b) { var r = b.getBoundingClientRect(); p.style.setProperty('--iest-r', Math.max(12, w.innerWidth - r.right) + 'px'); b.setAttribute('aria-expanded', 'true'); }
    try { meklAizvert(); izvAizvert(); } catch (e) {}
    p.classList.add('atv');
  }
  function iestKlik(e) {
    var t = e.target; if (!t || !t.closest) return;
    if (t.closest('.kj-skats')) { e.preventDefault(); lsSet('nhl_skats', lsGet('nhl_skats', 'auto') === 'auto' ? 'desktop' : 'auto'); skatsPiem(); return; }
    if (t.closest('.st-key-topbar .iest-poga')) { e.preventDefault(); e.stopPropagation(); if (iestAtv()) iestAizvert(); else iestAtvert(); return; }
    var p = t.closest('#nhl-iest');
    if (!p) { if (iestAtv()) iestAizvert(); return; }
    if (t.closest('.iest-x')) { iestAizvert(); return; }
    if (t.closest('[data-zatv]')) { iestAizvert(); if (zinEl()) zinAtvert(); else { w.__nhlZinAtv = Date.now(); navIet('u:fantasy'); } return; }      // (v1.1.187)
    if (t.closest('.iest-iziet')) {      // (v1.1.88) izrakstīties: aizmirst saglabāto pieteikšanos un atvērt to pašu lapu no jauna (jauna sesija → parole)
      var ieiet = t.closest('.iest-iziet').classList.contains('ieiet');      // (v1.1.95) viesis → "Sign in": tā pati lapa ar ?login=1
      try {
        var sk = d.createElement('script');          // komponenta iframe pats lapu pārlādēt nedrīkst – skripts lietotnes lapā
        sk.textContent = ieiet ? "var q=new URLSearchParams(location.search);q.delete('viesis');q.set('login','1');location.replace(location.pathname+'?'+q.toString())"
          : "try{localStorage.removeItem('nhl_auth')}catch(e){};var q=new URLSearchParams(location.search);q.delete('viesis');q.delete('login');"
            + "location.replace(location.pathname+(q.toString()?'?'+q.toString():''))";
        d.body.appendChild(sk);
      } catch (e) {}
      return;
    }
    var sb = t.closest('.iest-seg button');
    if (sb) {
      var k = sb.parentNode.getAttribute('data-k'); lsSet(k, sb.getAttribute('data-v'));
      if (k === 'nhl_motivs') piemerot(); else if (k === 'nhl_skats') skatsPiem();
      iestPanelis(); return;
    }
    var sz = t.closest('.iest-sl'), szk = sz && sz.getAttribute('data-k');
    if (sz) { lsSet(szk, iestIesl(szk) ? '0' : '1'); iestPanelis(); if (/^nhl_(sturi|gaisma)$/.test(szk) && w.__nhlSturi && w.__nhlSturi.paraugs) w.__nhlSturi.paraugs(szk); }
  }
  function iestTaust(e) {
    if (e.key === 'Escape' && iestAtv()) { iestAizvert(); return; }
    var t = e.target;
    if ((e.key === 'Enter' || e.key === ' ') && t && t.closest && t.closest('.st-key-topbar .iest-poga')) { e.preventDefault(); if (iestAtv()) iestAizvert(); else iestAtvert(); }
  }
  // ---- (v1.1.187) ziņas telefonā: zvaniņš .fn-zin pie Action feed (lapas/fantasy/zinas.py). Atļauju pārlūks dod tikai augšējai lapai, tāpēc Ice Math
  // lietotnē telefonā (nhl-ikona, lapa iekš tās) zvaniņš atver ikonas lapas paneli. Citur – panelis ar jau ieslēgtajiem telefoniem un soļiem, kā ieslēgt.
  // Ikonas lapa → lietotne: 'ikona' (vai šis telefons var saņemt ziņas un tā zīme), 'zinas-iet' (darbība Python pusei), 'ej' (uzspiesta ziņa → lapa).
  var ZIN_NO = /^https:\\/\\/barakarmy\\.github\\.io$|^http:\\/\\/(localhost|127\\.0\\.0\\.1)(:\\d+)?$/, ZIN_LAPA = 'https://barakarmy.github.io/nhl-ikona/', zinGaida = 0;
  function zinEl() { return d.querySelector('.fn-zin'); }
  function zinIer(z) { try { return JSON.parse((z && z.getAttribute('data-ier')) || '[]'); } catch (e) { return []; } }
  function zinE(t) { return String(t || '').replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function zinSutit(k) {                   // darbība Python pusei; rezultātu gaida zvaniņa atribūtā data-st (lapa pārrēķinās)
    var z = zinEl(); if (!z || !navIet('n:' + k)) return false;
    if (zinGaida) w.clearInterval(zinGaida);
    var t0 = Date.now(), sen = z.getAttribute('data-st') || '';
    zinGaida = w.setInterval(function () {
      var z2 = zinEl(), st = z2 ? z2.getAttribute('data-st') || '' : sen, beigas = Date.now() - t0 > 25000;
      if (st === sen && !beigas) return;
      w.clearInterval(zinGaida); zinGaida = 0;
      if (st === sen) st = k.charAt(0) + ':err:' + Date.now();
      arejai({ nhl: 'zinas-st', st: st, ier: zinIer(z2) }); zinasDer();
      var p = d.getElementById('nhl-zin'); if (p && p.classList.contains('atv')) zinPan(st);
    }, 250);
    return true;
  }
  function zinasDer() {                    // zvaniņa izskats: ieslēgts šajā telefonā (lietotnē) vai vismaz vienā telefonā (citur)
    var z = zinEl(); if (!z) return;
    var L = zinIer(z), me = w.__nhlZin, ir = me ? L.some(function (x) { return x.z === me.h; }) : L.length > 0, v = ir ? '1' : '0';
    if (z.getAttribute('data-sis') !== v) z.setAttribute('data-sis', v);
    // (v1.1.189) lietotne atvērta telefonā, kas saņem ziņas: reizi 3 dienās to atzīmē kontā. Kas 2 nedēļas nav atvērts (piem., ikona noņemta), tam ziņas beidzas (fantasy_zinas.py)
    if (me && me.h && !w.__nhlZinRedz && L.some(function (x) { return x.z === me.h && x.s >= 3; })) {
      w.__nhlZinRedz = 1;                  // pēc brīža, un ne tad, kad atvērta kartīte: pārrēķins to aizvērtu
      w.setTimeout(function redz() { if (logsAtv()) w.setTimeout(redz, 4000); else if (!navIet('n:s' + me.h)) w.__nhlZinRedz = 0; }, 1500);
    }
    if (me && ir && d.querySelector('.fn-gr')) {                     // Overview: darbu skaits – ciparam uz telefona ikonas
      var nb = d.querySelector('.fn-sec h3 .fn-nb'), n = nb ? parseInt(nb.textContent, 10) || 0 : 0;
      if (w.__nhlDarbi !== n) { w.__nhlDarbi = n; arejai({ nhl: 'darbi', n: n }); }
    }
    if (w.__nhlZinAtv) { var sen = Date.now() - w.__nhlZinAtv; w.__nhlZinAtv = 0; if (sen < 20000) zinAtvert(); }      // Settings → "Set up" no citas lapas
  }
  function zinasZina(e) {
    var z = e.data; if (e.source !== w.top || w.top === w || !ZIN_NO.test(e.origin) || !z || typeof z !== 'object') return;
    if (z.nhl === 'ikona') { w.__nhlZin = { push: String(z.push || ''), h: String(z.h || '') }; zinasDer(); }
    else if (z.nhl === 'zinas-iet' && typeof z.k === 'string' && /^(\\+[A-Za-z0-9_-]{100,2600}|[-t][0-9a-f]{12})$/.test(z.k)) {
      if (!zinSutit(z.k)) arejai({ nhl: 'zinas-st', st: z.k.charAt(0) + ':err:' + Date.now(), ier: zinIer(zinEl()) });
    } else if (z.nhl === 'ej' && typeof z.p === 'string' && /^\\/[a-z-]*(\\?[A-Za-z0-9=&_-]*)?$/.test(z.p)) navIet('u:' + z.p.slice(1));
  }
  function zinPan(st) {                    // panelis ārpus lietotnes
    var z = zinEl(), p = d.getElementById('nhl-zin'), L = zinIer(z), iek = arejaCita(), r = z && z.getBoundingClientRect(),
      zi = { 't:ok': 'Test sent. It should be on your phone in a few seconds.', 't:gone': 'That phone does not take alerts any more. Turn them on again there.', 't:err': 'The test could not be sent. Try again in a minute.',
        '-:ok': 'Alerts are off for that phone.', '-:err': 'That did not work. Try again in a minute.' }[String(st || '').split(':').slice(0, 2).join(':')] || '';
    if (!p) { p = d.createElement('div'); p.id = 'nhl-zin'; p.className = 'iest-pan zin-pan'; p.setAttribute('role', 'dialog'); p.setAttribute('aria-label', 'Phone alerts'); d.body.appendChild(p); }
    p.innerHTML = '<div class="iest-gal"><span>Phone alerts</span><button type="button" class="iest-x" aria-label="Close">×</button></div>'
      + '<p>A message on your phone before the games when your lineup needs a change. Nothing to change – no message.</p>'
      + L.map(function (x) {
          return '<div class="iest-r"><span>' + zinE(x.n) + '<small>On since ' + zinE(x.d) + ' · first message ' + zinE(x.h) + ' h before the first game</small></span><div><button type="button" class="zin-b" data-zt="' + zinE(x.z)
            + '">Test</button><button type="button" class="zin-b" data-zn="' + zinE(x.z) + '">Turn off</button></div></div>'; }).join('')
      + '<p class="zin-z" role="status">' + zi + '</p>'
      + (L.some(function (x) { return !/^iP/.test(x.n || ''); }) ? '<p>Removed the icon from the phone? The browser keeps the permission, so messages still come. Turn them off here, or with the button in any message.</p>' : '')
      + (iek ? '<div class="zin-s"><p>Close Ice Math completely and open it again from your home screen – the bell needs its newest version.</p></div>'
        : '<div class="zin-s"><p><b>' + (L.length ? 'Another phone?' : 'Turn it on from your phone') + '</b></p><ol><li>Open Ice Math from its icon on your home screen.</li><li>On Overview tap <b>Phone alerts</b>.</li>'
          + '<li>Tap <b>Turn on</b> and allow notifications.</li></ol><a href="' + ZIN_LAPA + '" target="_blank" rel="noopener">No icon yet? Get it ›</a></div>');
    if (r) { p.style.setProperty('--iest-r', Math.max(12, d.documentElement.clientWidth - r.right) + 'px'); p.style.display = 'block'; p.style.top = Math.max(12, Math.min(r.bottom + 8, w.innerHeight - p.offsetHeight - 12)) + 'px'; p.style.display = ''; }      // (v1.1.189) pēc īstā augstuma: garāks panelis agrāk zemā logā aizgāja aiz apakšmalas
    return p;
  }
  function zinAizvert() { var p = d.getElementById('nhl-zin'); if (p) p.classList.remove('atv'); }
  function zinAtvert() {
    var z = zinEl(); if (!z) return;
    if (arejaCita() && w.__nhlZin) { arejai({ nhl: 'zinas', a: 'atvert', kl: z.getAttribute('data-kl') || '', ier: zinIer(z) }); return; }
    try { iestAizvert(); } catch (e) {}
    zinPan('').classList.add('atv');
  }
  function zinKlik(e) {
    var t = e.target; if (!t || !t.closest) return;
    var p = d.getElementById('nhl-zin'), atv = p && p.classList.contains('atv'), b;
    if (t.closest('.fn-zin')) { e.preventDefault(); e.stopPropagation(); if (atv) zinAizvert(); else zinAtvert(); return; }
    if (!atv || t.closest('[data-zatv]')) return;
    if (!t.closest('#nhl-zin') || t.closest('.iest-x')) { zinAizvert(); return; }
    if ((b = t.closest('[data-zt], [data-zn]'))) {
      var nz = b.getAttribute('data-zn'); p.querySelectorAll('.zin-b').forEach(function (x) { x.disabled = true; });
      p.querySelector('.zin-z').textContent = nz ? 'Turning off…' : 'Sending…';
      if (!zinSutit(nz ? '-' + nz : 't' + b.getAttribute('data-zt'))) zinPan((nz ? '-' : 't') + ':err');
    }
  }
  function zinTaust(e) {
    var p = d.getElementById('nhl-zin'), t = e.target;
    if (e.key === 'Escape' && p && p.classList.contains('atv')) { zinAizvert(); return; }
    if ((e.key === 'Enter' || e.key === ' ') && t && t.closest && t.closest('.fn-zin')) { e.preventDefault(); zinAtvert(); }
  }
  function sledzis() {                     // (v1.1.90) poga ir joslas HTML; skripts tikai noņem vecās versijas skripta veidotās pogas
    d.querySelectorAll('button.tema-poga').forEach(function (b) { b.remove(); });
  }
  skatsPiem();
  piemerot(); sledzis();
  arejai({ nhl: 'zinas', a: 'st' }); zinasDer();               // (v1.1.187) ikonas lapa atbild ar 'ikona'
  if (w.__nhlTemaMO) { try { w.__nhlTemaMO.disconnect(); } catch (e) {} }   // vecā kadra novērotāju aizstāj ar šī kadra
  var __nhlTemaT = null;
  w.__nhlTemaMO = new w.MutationObserver(function () {                 // apvienots: ne biežāk kā reizi 150 ms
    if (__nhlTemaT) return;
    __nhlTemaT = w.setTimeout(function () {
      __nhlTemaT = null;
      if (d.querySelector('button.tema-poga')) sledzis();
      tbDer();
      if (tumss()) { iframes(true); tabuBultas(true); tumsieLauki(true); }
    }, 150);
  });
  if (w.__nhlTemaInt) { w.clearInterval(w.__nhlTemaInt); w.__nhlTemaInt = null; }    // automātiskā maiņa pēc laika vairs nav (kopš v1.1.57)
  w.__nhlTemaMO.observe(d.body, { childList: true, subtree: true });
  function tirit() {                       // kadrs tiek likvidēts: noņem savus klausītājus un iestrēgušo stāvokli
    try { w.removeEventListener('resize', plan); w.removeEventListener('message', zinasZina); if (zinGaida) w.clearInterval(zinGaida); reg.forEach(function (n) { d.removeEventListener(n[0], n[1], true); }); if (w.__nhlIzv && w.__nhlIzv.reg === reg) w.__nhlIzv = null; var b = josla(); if (b) { b.classList.remove('nav-aizvert'); b.classList.remove('izv-atv'); b.removeAttribute('data-izv'); } } catch (e) {}
    // (v1.1.160) arī tabulu vilkšanas un novērotāju daļa – citādi pēc kadra pārbūves tie paliek dubultā (telefonā ritina divreiz ātrāk)
    try { mo.disconnect(); if (io) io.disconnect(); tch.forEach(function (n) { d.removeEventListener(n[0], n[1], { capture: true }); }); } catch (e) {}
  }
  window.addEventListener('pagehide', tirit);          // (v1.1.160) bez 'unload' – pārlūki to vairs neatļauj (kļūda konsolē), pietiek ar pagehide
})();
</script>
"""

if NAV_REZIMS == "pielagots":
    augseja_josla(lapas)
    with st.container(key="nav_skripts"):       # stabila pozīcija: skripta kadrs netiek pārbūvēts, mainoties citiem elementiem
        try:
            import streamlit.components.v1 as components
            components.html(IZVELNES_SKRIPTS.replace("__VALODA__", i18n.valoda()).replace("__T_GAISS__", T("Light theme"))
                            .replace("__T_TUMSS__", T("Dark theme")).replace("__T_MOTIVS__", T("Light / dark theme")), height=0)
        except Exception:       # skripts ir tikai uzlabojums: bez tā izvēlne aizveras, nospiežot jebkur citur
            pass
