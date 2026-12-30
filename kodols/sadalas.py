# NHL stats – kodols/sadalas.py: lietotnes sadaļas (Statistics, Predictions, Fantasy) un piekļuves tiesības (kopš v1.1.75).
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.
#
# UZBŪVE (domāta, lai vēlāk bez pārrakstīšanas varētu pāriet no Streamlit Cloud uz savu VPS):
#   kodols/            – kopīgais kods visām sadaļām (dati, stils, josla, tabulas, meklētājs, parole, tiesības)
#   lapas/sakums.py    – pamatlapa "/" (pēc pieteikšanās – sadaļu kartītes)
#   lapas/statistika/  – sadaļa Statistics  (/statistics + visas statistikas lapas)
#   lapas/prognozes/   – sadaļa Predictions (/predictions)
#   lapas/fantasy/     – sadaļa Fantasy     (/fantasy)
# Sadaļas faili izmanto tikai kodols/ un savas mapes failus – nevis citu sadaļu failus. Tāpēc katru sadaļu var palaist arī vienu pašu:
#   vides mainīgais NHL_SADALAS="statistics" (vai "predictions", "fantasy", vairākas ar komatu; tukšs = tikai pamatlapa).
#   Uz VPS: tas pats repozitorijs, vairāki konteineri ar dažādu NHL_SADALAS un server.baseUrlPath (/statistics, /predictions, /fantasy),
#   bet NHL_SADALU_ADRESES norāda, kur atrodas pārējās sadaļas (pamatlapas kartītēm), piem.:
#   NHL_SADALU_ADRESES="predictions=/predictions/,fantasy=/fantasy/"
# Streamlit Cloud: vides mainīgos var ielikt Secrets (augšējā līmeņa atslēgas Streamlit padara arī par vides mainīgajiem).

SADALAS = {
    "statistics": {"nosaukums": "Statistics", "url": "statistics", "faili": [
        "lapas/statistika/liga.py",               # Standings (līgas tabula)
        "lapas/statistika/salidzinat.py",         # Compare teams
        "lapas/statistika/statistika.py",         # Periods, Form & goals, Over / Under, Power play, Penalties
        "lapas/statistika/komanda.py",            # Team stats
        "lapas/statistika/fakti_lapa.py",         # Facts
        "lapas/statistika/mazakums_otso.py",      # Penalty kill, OT / SO
        "lapas/statistika/xg_lapa.py",            # xG
        "lapas/statistika/b2b.py",                # Back to Back
        "lapas/statistika/kalendars.py",          # Schedule
        "lapas/statistika/rezultati.py",          # Results
        "lapas/statistika/speletaji.py",          # Player stats
        "lapas/statistika/profili.py",            # spēlētāja / vārtsarga / tiesneša kartītes
        "lapas/statistika/tiesnesi.py",           # Referees
        "lapas/statistika/karstie.py",            # Hot players
        "lapas/statistika/sadalas_sakums.py",     # /statistics – sadaļas sākums (visu statistikas lapu kartītes)
    ]},
    "predictions": {"nosaukums": "Predictions", "url": "predictions", "faili": [
        "lapas/prognozes/prognozes.py",           # Predictions (prognozes, picks)
    ]},
    "fantasy": {"nosaukums": "Fantasy", "url": "fantasy", "faili": [
        "lapas/fantasy/fantasy_kopigie.py",       # Fantasy kopīgais: dati, punkti, nedēļa, tabulas, spēlētāja kartīte, CSS
        "lapas/fantasy/pieslegeji.py",            # līgu pieslēdzēji (ESPN; vēlāk Fantrax, Yahoo) → kopīgs līgas formāts – kopš v1.1.134
        "lapas/fantasy/loma.py",                  # PP1 un maiņas: kurš tikko pacelts vai nolaists – kopš v1.1.187
        "lapas/fantasy/fantasy.py",               # Overview (/fantasy)
        "lapas/fantasy/mana_komanda.py",          # My team: ESPN līga / sastāvs, Roster optimizer (/my-team), Action feed
        "lapas/fantasy/tiesraide.py",             # rezultāts spēļu laikā atjaunojas pats, vārtu gaismas dati – kopš v1.1.165
        "lapas/fantasy/zinas.py",                 # ziņa telefonā, kad pirms spēlēm jāmaina sastāvs – kopš v1.1.187
        "lapas/fantasy/karte.py",                 # Fantasy card (/fantasy-card) un spēlētāja kartīte logā – kopš v1.1.164
        "lapas/fantasy/nakts.py",                 # Overview "Last night": nakts rezultāts katrai līgai un saraksts logā – kopš v1.1.172
        "lapas/fantasy/streameri.py",             # šī vakara sākuma vārtsargi (Overview un Pickups)
        "lapas/fantasy/pickups.py",               # Pickups (/pickups): labākie brīvie aģenti un kurš viņu dēļ iet prom – kopš v1.1.169
        "lapas/fantasy/tirgus.py",                # Buy low · Sell high (/trade-targets)
        "lapas/fantasy/maina.py",                 # Trade analyzer (/trade-analyzer)
        "lapas/fantasy/grafiks.py",               # Schedule (/weekly-schedule)
        "lapas/fantasy/celvedis_saturs.py",       # Fantasy guide un "?" tūres teksti, telefona aplikācijas saite – kopš v1.1.173
        "lapas/fantasy/celvedis.py",              # Fantasy guide (/fantasy-guide) un "?" tūre katrā Fantasy lapā (v1.1.170; agrāk How to start)
    ]},
}


def _vide_saraksts(nosaukums, noklusejums):
    v = os.environ.get(nosaukums)
    return noklusejums if v is None else [x.strip() for x in v.split(",") if x.strip()]


AKTIVAS_SADALAS = [s for s in SADALAS if s in _vide_saraksts("NHL_SADALAS", list(SADALAS))]     # secība kā SADALAS
SAKUMS_ADRESE = os.environ.get("NHL_SAKUMS_ADRESE", "").strip()        # (v1.1.86) VPS: kopējā pamatlapa citā lietotnē, piem. "/"
SADALU_ADRESES = dict(x.split("=", 1) for x in _vide_saraksts("NHL_SADALU_ADRESES", []) if "=" in x)   # sadaļa → adrese citā lietotnē

# ============================================================================
# PIEKĻUVES TIESĪBAS (abonementi). Tagad: viena kopīga parole → visi pieteikušies saņem NOKLUSETAIS_PLANS ("full" = redz visu).
# Vēlāk: lietotāju konti (st.login / savs) + abonementu tabula (Stripe webhook to atjaunina) → lietotaja_plans() atgriež lietotāja plānu.
# Lapas pārbaude notiek vienā vietā – kodols/parole_navigacija.py (_lazy): ja plāns sadaļu neiekļauj, rāda abonementa_lapa().
# ============================================================================
PLANI = {                                    # plāna atslēga (glabāsies datubāzē) → sadaļas, ko tas atver (saturu var mainīt)
    "full": {"statistics", "predictions", "fantasy"},
    "stats": {"statistics"},
    "predictions": {"statistics", "predictions"},
    "fantasy": {"statistics", "fantasy"},
    "free": {"statistics", "predictions", "fantasy"},      # (v1.1.89) sadaļas atvērtas, bet daļa – tikai Pro (FUNKCIJAS["pro"])
    "pro": {"statistics", "predictions", "fantasy"},       # (v1.1.89) maksas plāns (tagad = "full")
    "admin": {"statistics", "predictions", "fantasy"},     # (v1.1.87) īpašnieks: viss + likmju daļa (FUNKCIJAS["tirgus"])
}
# (v1.1.87) funkciju līmenis: funkcija → plāni, kuros tā ir. Sadaļa var būt atvērta, bet daļa tajā – tikai noteiktiem plāniem.
FUNKCIJAS = {
    "tirgus": {"admin"},       # bukmeikeru koeficienti, modelis pret tirgu, Picks (EV, Kelly, bankrols) – publiski prognozes ir statistikas modelis
    # (v1.1.89) Pro: pilnas fantasy tabulas, My team / Player card / Trade analyzer, prognozes nākamajām dienām un detaļas ("kāpēc", visas varbūtības)
    "pro": {"full", "pro", "admin", "stats", "predictions", "fantasy"},
}
PRO_LAPAS = {"my-team", "fantasy-card", "trade-analyzer"}
# (v1.1.94) Pro cenas un sezona pricing lapai / sākumlapai (maini šeit)
PRO_CENAS = {"sezona": "2027/28", "early": "$14.99", "season": "$24.99", "month": "$4.99",
             "atverts": False}       # True – Pro var nopirkt: "Get notified" vietā "Upgrade to Pro" (sākumlapā)


def notify_url():
    """(v1.1.94) "Get notified" saite (jaunumu vēstules reģistrācijas forma). Streamlit Secrets: NOTIFY_URL = "https://…"; nav – poga "soon"."""
    try:
        v = str(st.secrets["NOTIFY_URL"]).strip()
    except Exception:
        v = os.environ.get("NHL_NOTIFY_URL", "").strip()
    return v if v.startswith("https://") else ""     # (v1.1.89) lapas, kas visas ir tikai Pro (free redz pro_lapa())
PLANU_NOSAUKUMI = {"full": "Full", "stats": "Stats", "predictions": "Predictions", "fantasy": "Fantasy", "free": "Free", "pro": "Pro",
                   "admin": "Admin"}   # lietotājam redzamie
BEZMAKSAS_LAPAS = set()                      # lapu url, ko redz visi pieteikušies neatkarīgi no plāna (piem., {"hot-players", "standings"})
NOKLUSETAIS_PLANS = os.environ.get("NHL_PLANS", "full")        # NHL_PLANS – tikai testiem (piem., "stats"), parasti nav jāiestata


def lietotaja_plans():
    """Pieteikušā lietotāja abonementa plāns (pagaidām visiem viens – NOKLUSETAIS_PLANS)."""
    p = st.session_state.get("abonements")
    return p if p in PLANI else NOKLUSETAIS_PLANS


def ir_piekluve(sadala, url=None):
    """Vai lietotājs drīkst atvērt sadaļas lapu. sadala=None – kopīgā lapa (pamatlapa), to redz visi pieteikušies."""
    if sadala is None or (url and url in BEZMAKSAS_LAPAS):
        return True
    return sadala in PLANI.get(lietotaja_plans(), set())


def ir_funkcija(nosaukums):
    """(v1.1.87) Vai lietotāja plānā ir funkcija (FUNKCIJAS). Nezināma funkcija – pieejama visiem."""
    return lietotaja_plans() in FUNKCIJAS.get(nosaukums, set(PLANI))


_SLEDZ_SVG = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">'
              '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg>')
PRO_CSS = """<style>
.pro-b { display: flex; gap: 12px; align-items: center; padding: 12px 14px; border-radius: 14px; margin: 6px 0 14px; font-size: 13.5px; line-height: 1.45;
  color: var(--d-t); background: rgba(251,191,36,.08); border: 1px dashed rgba(251,191,36,.45); }
.pro-b .ik { flex: none; width: 34px; height: 34px; border-radius: 10px; display: grid; place-items: center; color: #fbbf24; background: rgba(251,191,36,.14); }
.pro-b .ik svg { width: 19px; height: 19px; } .pro-b b { color: #fbbf24; }
html.gaiss .pro-b b, html.gaiss .pro-b .ik { color: #b45309; }
.pro-not { display: inline-block; margin: 0 0 10px; padding: 8px 14px; border-radius: 11px; font-weight: 700; font-size: 13.5px;
  color: #0b1f4a !important; background: #fbbf24; text-decoration: none !important; }
.pro-demo-v { margin: 18px 0 -4px; font-size: 11px; font-weight: 800; letter-spacing: .14em; text-transform: uppercase; color: var(--d-d); }
html.gaiss .pro-b b, html.gaiss .pro-b .ik { color: #b45309; }
tr.fn-blur td, .fn-blur { filter: blur(4px); user-select: none; pointer-events: none; opacity: .65; }
</style>"""


def pro_bloks(teksts):
    """(v1.1.89) Slēgtas daļas vieta free plānā: "Pro" kartīte (HTML)."""
    href = iekseja_saite("pricing")
    return (PRO_CSS + f'<div class="pro-b"><div class="ik">{_SLEDZ_SVG}</div><div><b>Pro</b> · {_html.escape(teksts)}<br>'
            '<span style="color:var(--d-d)">Pro subscriptions are coming soon · </span>'
            f'<a class="nav-a nv" data-nav="u:pricing" href="{_html.escape(href)}" target="_blank" rel="noopener" '
            'style="color:#fbbf24 !important;font-weight:700">See Free vs Pro ›</a></div></div>')


def pro_lapa(url=None):
    """(v1.1.89) Lapa, kas ir tikai Pro (PRO_LAPAS), free plānā."""
    nos = {"my-team": "My team", "fantasy-card": "Fantasy card", "trade-analyzer": "Trade analyzer"}.get(url, "This page")
    st.markdown(lapas_galva("Pro", nos, PRO_LAPU_APR.get(url, "This tool is part of the Pro plan.")), unsafe_allow_html=True)
    st.markdown(pro_bloks(f"{nos} – your own roster, lineup optimizer, player cards and trade analysis are in the Pro plan."),
                unsafe_allow_html=True)
    nu = notify_url()
    if nu:                                                              # (v1.1.117) kad ir NOTIFY_URL – arī šeit
        st.markdown(f'<a class="pro-not" href="{_html.escape(nu)}" target="_blank" rel="noopener">🔔 Get notified when Pro opens ›</a>',
                    unsafe_allow_html=True)
    if url == "fantasy-card" and ir_piekluve("statistics", "player"):     # (v1.1.99) bezmaksas alternatīva – statistikas spēlētāja kartīte
        lp_ = LAPA_PEC_URL.get("player")
        if lp_ is not None:
            st.page_link(lp_, label="Free: player stats card ›")
    st.page_link(SAKUMS, label="‹ Back to home")
    if "fan_pro_demo" in globals():                                     # (v1.1.117) aizmiglots priekšskatījums uz demo sastāva
        try:
            globals()["fan_pro_demo"](url)
        except Exception:
            pass


PRO_LAPU_APR = {"my-team": "See who actually fits your lineup each day, empty spots, bench games and the best adds – for your own league.",
                "trade-analyzer": "Compare both sides of a trade by rest-of-season value and see what it does to your lineup.",
                "fantasy-card": "Every player – form against the season, his last 10 games, this week's opponents and signals."}


def abonementa_lapa(sadala):
    """Rāda lapas vietā, ja lietotāja plāns šo sadaļu neiekļauj."""
    nos = SADALAS.get(sadala, {}).get("nosaukums", sadala)
    st.markdown(lapas_galva(nos, "Not in your plan", f"The {nos} section is not included in your current subscription."), unsafe_allow_html=True)
    plani = [PLANU_NOSAUKUMI.get(p, p) for p, s in PLANI.items() if sadala in s and p != "admin"]
    st.markdown('<div class="ab-k"><div class="ab-ik"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" '
                'stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg></div>'
                f'<div><b>{_html.escape(nos)}</b> is included in the {_html.escape(" / ".join(plani) or "–")} plan{"s" if len(plani) > 1 else ""}.<br>'
                'Subscriptions are coming soon – contact Ice Math to get access.</div></div>'
                '<style>.ab-k { display: flex; gap: 16px; align-items: center; max-width: 640px; padding: 18px 20px; border-radius: 18px; '
                'background: var(--d-galva); border: 1px solid var(--d-b); color: var(--d-t); font-size: 15px; line-height: 1.5; margin-bottom: 14px; }'
                '.ab-ik { flex: none; width: 48px; height: 48px; border-radius: 14px; display: grid; place-items: center; color: #fbbf24; '
                'background: rgba(251,191,36,.14); } .ab-ik svg { width: 26px; height: 26px; }</style>', unsafe_allow_html=True)
    st.page_link(SAKUMS, label="‹ Back to home")
