# NHL stats – lapas/sakums.py: pamatlapa (kopš v1.1.73) – pēc pieteikšanās trīs sadaļas: Statistics, Predictions, Fantasy.
# Kopš v1.1.75: kartītes tikai ieslēgtajām sadaļām (NHL_SADALAS) vai sadaļām citā lietotnē (NHL_SADALU_ADRESES); bez piekļuves – atzīme "Locked".
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

SAKUMS_CSS = """<style>
.sk-galva { text-align: center; margin: 1.2rem 0 1.8rem; }
.sk-galva .sk-u { font-size: 12px; font-weight: 800; letter-spacing: .24em; text-transform: uppercase; color: var(--d-c); }
.sk-galva h1 { font: 800 44px 'Plus Jakarta Sans', 'Inter', sans-serif !important; letter-spacing: -.035em; word-spacing: .07em; margin: .3rem 0 .4rem !important; color: var(--d-t); }
.sk-galva p { color: var(--d-d); font-size: 16px; margin: 0; }
.sk-galva h1 [data-testid="stHeaderActionElements"] { display: none !important; }                  /* (v1.1.179) citādi virsraksts nav tieši vidū */
.st-key-sk_kartes { display: grid !important; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 18px !important; max-width: 1180px; margin: 0 auto; }
.st-key-sk_kartes > div { width: 100% !important; min-width: 0; height: 100%; }
.st-key-sk_kartes > div > [class*="st-key-sk_k_"], .st-key-sk_kartes [class*="st-key-sk_k_"] { height: 100%; }
[class*="st-key-sk_k_"] { position: relative; min-height: 320px; border-radius: 24px; padding: 26px 24px 22px !important; box-sizing: border-box; overflow: hidden;
  background: linear-gradient(160deg, var(--d-kart) 0%, var(--d-galva) 100%); border: 1px solid var(--d-b); box-shadow: var(--d-kart-ena);
  transition: transform .2s ease, border-color .2s ease, box-shadow .2s ease; }
[class*="st-key-sk_k_"]:hover { transform: translateY(-4px); border-color: var(--sk-kr, var(--d-c)); box-shadow: 0 18px 40px rgba(0,0,0,.35); }
.st-key-sk_k_stats { --sk-kr: #22d3ee; } .st-key-sk_k_pred { --sk-kr: #a78bfa; } .st-key-sk_k_fan { --sk-kr: #fbbf24; }
/* (v1.1.117) gaišajā motīvā teksta krāsa tumšāka (pogu fons paliek kā bija) */
html.gaiss .st-key-sk_k_stats { --sk-tx: #0e7490; } html.gaiss .st-key-sk_k_pred { --sk-tx: #6d28d9; } html.gaiss .st-key-sk_k_fan { --sk-tx: #b45309; }
.sk-ik { width: 58px; height: 58px; border-radius: 18px; display: grid; place-items: center; color: var(--sk-tx, var(--sk-kr));
  background: color-mix(in srgb, var(--sk-kr) 16%, transparent); }
.sk-ik svg { width: 30px; height: 30px; }
.sk-v { font: 800 28px 'Plus Jakarta Sans', 'Inter', sans-serif; letter-spacing: -.02em; color: var(--d-t); margin: 18px 0 6px; }
.sk-a { color: var(--d-d); font-size: 14.5px; line-height: 1.5; min-height: 4.4em; }
.sk-pr { margin-top: 16px; padding: 12px 14px; border-radius: 14px; background: var(--d-galva); border: 1px solid var(--d-b); font-size: 13.5px; color: var(--d-t); }
.sk-pr small { display: block; font-size: 10.5px; font-weight: 800; letter-spacing: .12em; text-transform: uppercase; color: var(--d-d); margin-bottom: 3px; }
.sk-jauns.sk-slegts { background: rgba(148,163,184,.16); color: var(--d-d); }
.sk-ar { display: inline-flex; margin-top: 18px; padding: 9px 16px; border-radius: 12px; font-weight: 800; text-decoration: none !important;
  color: var(--sk-kr) !important; background: color-mix(in srgb, var(--sk-kr) 18%, transparent); }
.sk-ar::after { content: ""; position: absolute; inset: 0; z-index: 1; }
.sk-jauns { position: absolute; top: 22px; right: 22px; font-size: 11px; font-weight: 800; letter-spacing: .1em; text-transform: uppercase; padding: 5px 10px;
  border-radius: 99px; background: rgba(251,191,36,.16); color: #fbbf24; }
[class*="st-key-sk_k_"] [data-testid="stPageLink"] { margin-top: 18px; }
[class*="st-key-sk_k_"] a[data-testid="stPageLink-NavLink"] { display: inline-flex !important; width: auto !important; padding: 9px 16px !important; border-radius: 12px;
  background: color-mix(in srgb, var(--sk-kr) 18%, transparent) !important; }
[class*="st-key-sk_k_"] a[data-testid="stPageLink-NavLink"] p { color: var(--sk-kr) !important; -webkit-text-fill-color: var(--sk-kr) !important; font-weight: 800 !important; }
[class*="st-key-sk_k_"] a[data-testid="stPageLink-NavLink"] [data-testid="stIconMaterial"], [class*="st-key-sk_k_"] a[data-testid="stPageLink-NavLink"] > span:first-child:not(:has(p)),
[class*="st-key-sk_k_"] a[data-testid="stPageLink-NavLink"]::before { display: none !important; content: none !important; }
[class*="st-key-sk_k_"] a[data-testid="stPageLink-NavLink"]::after { content: ""; position: absolute; inset: 0; z-index: 1; }   /* visa kartīte spiežama */
[class*="st-key-sk_k_"] [data-testid="stElementContainer"], [class*="st-key-sk_k_"] [data-testid="stPageLink"],
[class*="st-key-sk_k_"] [data-testid="stPageLink"] > div { position: static !important; }
/* (v1.1.94) "Pass" kartītes: zīme, perforācija, saraksts; Enter poga visām vienā augstumā (saturs aizpilda kartīti) */
[class*="st-key-sk_k_"] { display: flex !important; flex-direction: column; background: linear-gradient(160deg, color-mix(in srgb, var(--sk-kr) 13%, var(--d-kart)) 0%, var(--d-galva) 100%);
  border-color: color-mix(in srgb, var(--sk-kr) 42%, transparent); }
[class*="st-key-sk_k_"] > [data-testid="stElementContainer"]:first-child { flex: 1 1 auto; }
.sk-ik { position: absolute; top: 24px; right: 24px; width: 48px !important; height: 48px !important; border-radius: 14px !important; }
.sk-ik svg { width: 24px !important; height: 24px !important; }
.sk-tg { display: inline-flex; align-items: center; gap: 6px; font-size: 11px; font-weight: 800; letter-spacing: .12em; text-transform: uppercase; padding: 6px 10px;
  border-radius: 99px; color: var(--sk-tx, var(--sk-kr)); background: color-mix(in srgb, var(--sk-kr) 14%, transparent); border: 1px solid color-mix(in srgb, var(--sk-kr) 40%, transparent); }
.sk-tg svg, .sk-li svg { width: 12px; height: 12px; vertical-align: -1px; }
.sk-nm { font-size: 12px; font-weight: 800; letter-spacing: .14em; color: var(--d-d); text-transform: uppercase; margin-top: 18px; }
.sk-v { color: var(--sk-tx, var(--sk-kr)) !important; margin: 2px 0 8px !important; font-size: 30px !important; }
.sk-perf { position: relative; margin: 18px -24px 14px; border-top: 2px dashed color-mix(in srgb, var(--sk-kr) 35%, transparent); }
.sk-perf::before, .sk-perf::after { content: ""; position: absolute; top: -14px; width: 26px; height: 26px; border-radius: 50%; background: var(--d-fons, #05093a); }
.sk-perf::before { left: -13px; } .sk-perf::after { right: -13px; }
.sk-li { list-style: none; padding: 0 !important; margin: 0 0 4px !important; font-size: 13.5px; line-height: 1.85; }
.sk-li li { margin: 0 !important; padding: 0 !important; } .sk-li li.ok { color: var(--d-t); } .sk-li li.ok svg { color: #34d399; }
.sk-li li.no { color: var(--d-d); } .sk-li li.no svg { color: #fbbf24; } .sk-li li.no b { color: #fbbf24; font-size: 10.5px; letter-spacing: .06em; }
[class*="st-key-sk_k_"] [data-testid="stPageLink"] { margin-top: 14px; }
[class*="st-key-sk_k_"] > [data-testid="stElementContainer"], [class*="st-key-sk_k_"] [data-testid="stPageLink"],
[class*="st-key-sk_k_"] [data-testid="stPageLink"] > div { width: 100% !important; }
[class*="st-key-sk_k_"] a[data-testid="stPageLink-NavLink"] { display: flex !important; width: 100% !important; justify-content: center; padding: 11px 16px !important;
  background: var(--sk-kr) !important; }
[class*="st-key-sk_k_"] a[data-testid="stPageLink-NavLink"] p { color: #071033 !important; -webkit-text-fill-color: #071033 !important; }
[class*="st-key-sk_k_"] > :last-child { height: 34px !important; flex: none !important; overflow: visible; }      /* Unlock / Included rinda – vienāds augstums */
[class*="st-key-sk_pro_"] a[data-testid="stPageLink-NavLink"] { background: none !important; padding: 8px 0 0 !important; position: relative !important; z-index: 2; }
[class*="st-key-sk_pro_"] a[data-testid="stPageLink-NavLink"]::after { display: none !important; }
[class*="st-key-sk_pro_"] a[data-testid="stPageLink-NavLink"] { justify-content: center; }
[class*="st-key-sk_pro_"] > [data-testid="stElementContainer"] { width: 100% !important; }
[class*="st-key-sk_pro_"] a[data-testid="stPageLink-NavLink"] > *, [class*="st-key-sk_pro_"] a[data-testid="stPageLink-NavLink"] p { width: 100%; text-align: center !important; }
[class*="st-key-sk_pro_"] a[data-testid="stPageLink-NavLink"] p { color: #fbbf24 !important; -webkit-text-fill-color: #fbbf24 !important; font-size: 13.5px !important; }
[class*="st-key-sk_pro_"] [data-testid="stPageLink"] { margin-top: 0 !important; }
.sk-incl { text-align: center; color: var(--d-d); font-size: 12.5px; font-weight: 600; padding-top: 10px; height: 34px; box-sizing: border-box;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.sk-ar { display: flex !important; justify-content: center; background: var(--sk-kr) !important; color: #071033 !important; }
.st-key-sk_josla { max-width: 980px; margin: 24px auto 0; display: flex !important; flex-direction: row !important; flex-wrap: wrap; gap: 14px !important; align-items: center;
  padding: 16px 20px !important; border-radius: 18px; background: linear-gradient(90deg, rgba(251,191,36,.12), rgba(167,139,250,.10)); border: 1px solid rgba(251,191,36,.35); }
.st-key-sk_josla > div { width: auto !important; flex: 0 0 auto; } .st-key-sk_josla > div:first-child { flex: 1 1 380px; }
.sk-jw { display: flex; gap: 14px; align-items: center; flex-wrap: wrap; }
.sk-tr { text-align: center; color: var(--d-d); font-size: 14.5px; margin: 26px auto 0; max-width: 980px; line-height: 1.7; }
.sk-tr a { text-decoration: none !important; font-weight: 700; } .sk-tr a.sk-tr-a { color: #fbbf24 !important; } .sk-tr a.sk-tr-c { color: var(--d-c) !important; }
/* (v1.1.179) gaišajā motīvā dzeltenais teksts uz balta nebija salasāms */
html.gaiss .sk-tr a.sk-tr-a, html.gaiss .sk-li li.no svg, html.gaiss .sk-li li.no b { color: #b45309 !important; }
html.gaiss [class*="st-key-sk_pro_"] a[data-testid="stPageLink-NavLink"] p { color: #b45309 !important; -webkit-text-fill-color: #b45309 !important; }
.sk-tr a { border-radius: 7px; transition: background .12s, box-shadow .12s; } .sk-tr a:hover { background: rgba(148,163,184,.17); box-shadow: 0 0 0 4px rgba(148,163,184,.17); }
.sk-jt { flex: 1 1 320px; color: var(--d-t); font-size: 15px; line-height: 1.5; } .sk-jt b { color: #fbbf24; }
.sk-not { display: inline-flex; padding: 10px 18px; border-radius: 12px; font-weight: 800; font-size: 14.5px; background: #22d3ee; color: #04263a !important;
  text-decoration: none !important; white-space: nowrap; }
.sk-not-n { background: transparent; border: 1px dashed rgba(148,163,184,.45); color: var(--d-d) !important; cursor: default; font-weight: 700; }
.st-key-sk_josla a[data-testid="stPageLink-NavLink"] { padding: 10px 18px !important; border-radius: 12px; background: #fbbf24 !important; }
.st-key-sk_josla a[data-testid="stPageLink-NavLink"] p { color: #3a2600 !important; -webkit-text-fill-color: #3a2600 !important; font-weight: 800 !important; }
.st-key-sk_josla a[data-testid="stPageLink-NavLink"] [data-testid="stIconMaterial"] { display: none !important; }
html.gaiss .sk-perf::before, html.gaiss .sk-perf::after { background: var(--d-fons, #eef3fa); }
@media (max-width: 900px) {
  .st-key-sk_kartes { grid-template-columns: 1fr; gap: 12px !important; }
  [class*="st-key-sk_k_"] { min-height: 0; padding: 18px 18px 16px !important; border-radius: 20px; }
  .sk-galva { margin: .4rem 0 1rem; } .sk-galva h1 { font-size: 30px !important; } .sk-galva p { font-size: 14px; }
  .sk-v { font-size: 24px !important; } .sk-a { min-height: 0; font-size: 13.5px; } .sk-perf { margin: 14px -18px 12px; }
}
</style>"""
SK_CHK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'
SK_SLEDZ = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
            '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg>')
SK_IK = {
    "stats": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M4 4v16h16"/><path d="M8 16v-4M12 16V8M16 16v-6"/></svg>',
    "pred": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M3 17l5-6 4 4 4.5-7L21 14"/><path d="M3 21h18"/></svg>',
    "fan": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M8 4h8v5a4 4 0 0 1-8 0z"/><path d="M8 6H5.5a2.5 2.5 0 0 0 2.6 3.6M16 6h2.5a2.5 2.5 0 0 1-2.6 3.6M12 13v4M8.5 21h7M9.5 17h5"/></svg>',
}


def _sk_prieksskats():
    """Īsi fakti kartītēm (ja kaut kas neizdodas – tukši)."""
    out = {"stats": "", "pred": ""}
    try:
        l_ = karsto_lideri(_statistikas_v()) if STATS_IR else None              # karsto_lideri – statistikas sadaļā (lapas/statistika/karstie.py)
        if l_ and l_.get("serija"):
            v_, k_, n_ = l_["serija"][:3]
            out["stats"] = f"Hottest point streak: {str(v_).split(' ')[-1]} ({k_}) · {int(n_)} games"
    except Exception:
        pass
    try:
        if KAL is not None and not KAL.empty:
            tagad = pd.Timestamp.now(tz=da.LV_TZ)
            n_ = int(((KAL["sakums_lv"] > tagad) & (KAL["sakums_lv"] <= tagad + pd.Timedelta(hours=24))).sum())
            out["pred"] = f"{n_} game{'s' if n_ != 1 else ''} in the next 24 hours" if n_ else "No games in the next 24 hours"
    except Exception:
        pass
    return out


def lapa_sakums():
    e = _html.escape
    if SAKUMS_ADRESE:                              # (v1.1.86) VPS: pamatlapa ir atsevišķa lietotne (piem. "/") → pāradresē turp
        import streamlit.components.v1 as components
        # komponenta iframe (sandbox) pats nedrīkst pārvietot lapu – skriptu ievieto lietotnes lapā, tur location.replace ir atļauts
        js = "location.replace(" + json.dumps(SAKUMS_ADRESE).replace("<", chr(92) + "u003c") + ")"
        components.html("<script>try{var d=window.parent.document,s=d.createElement('script');s.textContent=" + json.dumps(js).replace("<", chr(92) + "u003c")
                        + ";d.body.appendChild(s)}catch(e){}</script>", height=0)
        st.markdown(f'<a href="{e(SAKUMS_ADRESE)}" target="_top">Home ›</a>', unsafe_allow_html=True)
        return
    st.markdown(SAKUMS_CSS, unsafe_allow_html=True)
    st.markdown('<div class="sk-galva"><div class="sk-u">Welcome to</div><h1>Ice Math Hockey</h1>'
                '<p>Choose a section – statistics, game predictions or fantasy hockey tools</p></div>', unsafe_allow_html=True)
    # (v1.1.94) "Pass" kartītes: zīme (Free / Free preview / Pro), ✓ kas ir plānā, 🔒 kas ir Pro, poga Enter apakšā (visām vienā augstumā)
    pro = ir_funkcija("pro")
    # (v1.1.96) saraksti: free – ✓ brīvais + 🔒 Pro; Pro – savs saraksts (bez "top 3" / "tonight" pretrunām); visām kartītēm 5 rindas
    pr = _sk_prieksskats()
    kartes = [("stats", "Statistics", "Teams, players, goalies and referees – standings, form, xG, special teams, schedule and results.",
               ["Standings & team metrics", "Hot players, xG, special teams", "Schedule & results", "Player & referee profiles", "Compare any two teams"],
               [], [], LAPA_STATS, pr.get("stats", "")),
              ("pred", "Predictions", "Win probabilities and expected goals for every game from a statistical model – and its track record.",
               ["Tonight's games: win %", "Model accuracy"], ["Next days", "Why: goalies, lineups, rest", "All probabilities"],
               ["Win % for every game day", "Expected goals & totals", "Why: goalies, lineups, rest", "All probabilities", "Model accuracy"],
               PROGNOZES_LAPA, pr.get("pred", "")),
              ("fan", "Fantasy", "The best pickups, goalie starts and trades for your own league.",
               ["Overview, schedule", "Top 3 in every list"], ["Full lists", "My team optimizer", "Trade analyzer, player cards"],
               ["Pickups: who to add, who to drop", "My team: ESPN import, optimizer", "Trade analyzer, buy low · sell high", "Player & goalie cards"],
               FANTASY_LAPA, "Fresh pickups and goalie starts every day")]
    sadalas_ = {"stats": "statistics", "pred": "predictions", "fan": "fantasy"}
    logo_v = {"stats": "Stats", "pred": "Picks", "fan": "Fantasy"}                          # (v1.1.179) tas pats vārds, kas logo sadaļā
    kartes = [k for k in kartes if k[5] is not None or sadalas_[k[0]] in SADALU_ADRESES]     # izslēgtās sadaļas bez adreses – nav
    if not kartes:
        st.info("No sections are enabled (NHL_SADALAS).")
        return
    st.markdown(f'<style>.st-key-sk_kartes {{ grid-template-columns: repeat({len(kartes)}, minmax(0, 1fr)); }}'
                '@media (max-width: 900px) { .st-key-sk_kartes { grid-template-columns: 1fr; } }</style>', unsafe_allow_html=True)
    lp_cenas = lapa_pec_url("pricing")
    with st.container(key="sk_kartes"):
        for k_, v_, a_, ok_, pro_, pro_li, lp_, fakts in kartes:
            slegts = not ir_piekluve(sadalas_[k_])
            if slegts:
                zime = f'{SK_SLEDZ} Locked'
            elif pro:
                zime = f'{SK_CHK} Pro · ' + ("included" if not pro_ else "full access")
            else:
                zime = f'{SK_CHK} Free · included' if not pro_ else f'{SK_CHK} Free preview'
            li = "".join(f'<li class="ok">{SK_CHK} {e(x)}</li>' for x in ((pro_li or ok_) if pro else ok_))
            if not pro:
                li += "".join(f'<li class="no">{SK_SLEDZ} {e(x)} <b>PRO</b></li>' for x in pro_)
            with st.container(key=f"sk_k_{k_}"):
                st.markdown(f'<div class="sk-ik">{SK_IK[k_]}</div><span class="sk-tg">{zime}</span>'
                            f'<div class="sk-nm">Ice Math {logo_v[k_]}</div><div class="sk-v">{e(v_)}</div><div class="sk-a">{e(a_)}</div>'
                            f'<div class="sk-perf"></div><ul class="sk-li">{li}</ul>'
                            + (f'<a class="sk-ar" href="{e(SADALU_ADRESES[sadalas_[k_]])}" target="_top">Enter {e(v_.lower())} ›</a>' if lp_ is None else ""),
                            unsafe_allow_html=True)
                if lp_ is not None:
                    st.page_link(lp_, label=f"Enter {v_.lower()} ›")
                if pro_ and not pro and lp_cenas is not None:
                    with st.container(key=f"sk_pro_{k_}"):
                        st.page_link(lp_cenas, label="Unlock everything with Pro ›")
                else:
                    st.markdown(f'<div class="sk-incl">{e(fakts) if fakts else "Included with your plan"}</div>', unsafe_allow_html=True)
    # Pro josla + Get notified (kopš v1.1.94; v1.1.96 – tikai free plānam, Pro lietotājam tā nav vajadzīga)
    if pro:
        return
    # (v1.1.97) variants 5: viena teksta rinda zem kartītēm (bez rāmja). Kamēr Pro nav atvērts – "Get notified when Pro opens"
    # (ja ir NOTIFY_URL), kad atvērts (PRO_CENAS["atverts"]) – "Upgrade to Pro". Saite uz pricing – vienmēr.
    url = notify_url()
    href = iekseja_saite("pricing")
    if PRO_CENAS.get("atverts"):
        otra = f' · <a class="nav-a sk-tr-c" data-nav="u:pricing" href="{e(href)}" target="_blank" rel="noopener">Upgrade to Pro</a>'
    elif url:
        otra = f' · <a class="sk-tr-c" href="{e(url)}" target="_blank" rel="noopener">Get notified when Pro opens</a>'
    else:
        otra = f' · <span>Pro opens for the {e(PRO_CENAS["sezona"])} season</span>'
    st.markdown(f'<div class="sk-tr">You\'re on the free plan. Want everything? '
                f'<a class="nav-a sk-tr-a" data-nav="u:pricing" href="{e(href)}" target="_blank" rel="noopener">See Free vs Pro ›</a>{otra}</div>',
                unsafe_allow_html=True)


# ============================================================================
# PRICING (kopš v1.1.94): Free pret Pro tabula, cena, Get notified, jautājumi. Cenas un sezona – PRO_CENAS (kodols/sadalas.py)
# ============================================================================
PRICING_RINDAS = [
    ("Statistics", None), ("All statistics pages, profiles, referees", ("y", "y")),
    ("Predictions", None), ("Win probabilities", ("tonight", "all days")), ("Expected goals, totals", ("y", "y")),
    ("Player picks (who gets a point or scores)", ("top 1", "all + results")),
    ("Why: goalies, lineups, rest, travel", ("n", "y")), ("All probabilities (±1.5, periods, exact scores)", ("n", "y")),
    ("Model accuracy & calibration", ("y", "y")),
    ("Fantasy", None), ("Overview, weekly schedule, how to start", ("y", "y")),
    ("Pickups, goalie starts, buy low · sell high", ("top 3", "full lists")),
    ("My team: ESPN import, lineup optimizer, best adds", ("n", "y")), ("Trade analyzer", ("n", "y")),
    ("Player & goalie cards", ("summary", "y")),
]
PRICING_BUJ = [
    ("When does Pro open?", "For the {sezona} season. Leave your email and you get the early-bird price."),
    ("Can I cancel?", "Yes, anytime – Pro stays active until the end of the paid period."),
    ("Which fantasy platforms?", "ESPN leagues import automatically; Yahoo, Sleeper and others – enter your roster by hand."),
    ("Is this betting advice?", "No. Predictions are a statistical model of game outcomes, shown for information and analysis."),
]
PRICING_CSS = """<style>
.pc-tb { max-width: 980px; margin: 0 auto; border-radius: 22px; overflow: hidden; border: 1px solid var(--d-b); background: var(--d-galva); box-shadow: var(--d-kart-ena); }
.pc-tb table { width: 100%; border-collapse: collapse; font-size: 14px; color: var(--d-t); }
.pc-tb th, .pc-tb td { padding: 12px 16px; border-bottom: 1px solid var(--d-b); text-align: center; }
.pc-tb th:first-child, .pc-tb td:first-child { text-align: left; }
.pc-tb thead th { font-size: 12px; letter-spacing: .12em; color: var(--d-d); font-weight: 800; background: color-mix(in srgb, var(--d-c) 5%, var(--d-galva)); }
.pc-tb thead th.p { color: #fbbf24; } html.gaiss .pc-tb thead th.p { color: #b45309; } .pc-tb td.p { background: rgba(251,191,36,.05); }
.pc-tb th small { display: block; font-size: 10px; letter-spacing: .08em; color: var(--d-c); margin-top: 2px; }
.pc-tb tr.gr td { font-size: 11px; font-weight: 800; letter-spacing: .14em; color: var(--d-c); text-transform: uppercase; background: color-mix(in srgb, var(--d-c) 5%, var(--d-galva)); }
.pc-tb .y { color: #34d399; font-weight: 800; } .pc-tb .y svg { width: 16px; height: 16px; vertical-align: -3px; } .pc-tb .n { color: var(--d-d); opacity: .5; } .pc-tb .pt { color: var(--d-d); font-size: 12.5px; }
.pc-tb tfoot td { border-bottom: 0; padding: 18px 16px; } .pc-cn { font: 800 24px 'Inter', sans-serif; } .pc-cn small { font-size: 12px; color: var(--d-d); font-weight: 600; }
.pc-m { font-size: 12px; color: var(--d-d); }
.pc-nt { max-width: 980px; margin: 18px auto 0; display: flex; gap: 14px; align-items: center; justify-content: center; flex-wrap: wrap; text-align: center; color: var(--d-d); font-size: 13.5px; }
.pc-buj { max-width: 980px; margin: 26px auto 0; display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.pc-buj div { padding: 16px 18px; border-radius: 16px; background: var(--d-galva); border: 1px solid var(--d-b); }
.pc-buj b { display: block; margin-bottom: 6px; color: var(--d-t); } .pc-buj span { color: var(--d-d); font-size: 14px; line-height: 1.5; }
@media (max-width: 700px) { .pc-tb { overflow-x: auto; } .pc-tb table { min-width: 520px; } .pc-buj { grid-template-columns: 1fr; }
  .pc-tb th, .pc-tb td { padding: 10px 10px; } }
</style>"""


def lapa_pricing():
    e = _html.escape
    st.markdown(SAKUMS_CSS + PRICING_CSS, unsafe_allow_html=True)
    st.markdown('<div class="sk-galva"><div class="sk-u">Pricing</div><h1>Free vs Pro</h1><p>Everything you get – side by side</p></div>',
                unsafe_allow_html=True)
    plans = lietotaja_plans()
    tavs_free, tavs_pro = (plans == "free"), (plans != "free")

    def sun(v):
        return {"y": f'<span class="y">{SK_CHK}</span>', "n": '<span class="n">–</span>'}.get(v, f'<span class="pt">{e(v)}</span>')
    rr = ""
    for nos, v in PRICING_RINDAS:
        rr += (f'<tr class="gr"><td colspan="3">{e(nos)}</td></tr>' if v is None else
               f'<tr><td>{e(nos)}</td><td>{sun(v[0])}</td><td class="p">{sun(v[1])}</td></tr>')
    c = PRO_CENAS
    st.markdown(f'<div class="pc-tb"><table><thead><tr><th></th><th>FREE{"<small>YOUR PLAN</small>" if tavs_free else ""}</th>'
                f'<th class="p">PRO{"<small>YOUR PLAN</small>" if tavs_pro else ""}</th></tr></thead><tbody>{rr}</tbody>'
                f'<tfoot><tr><td><b>Price</b><div class="pc-m">Pro opens for the {e(c["sezona"])} season</div></td><td><div class="pc-cn">$0</div></td>'
                f'<td class="p"><div class="pc-cn">{e(c["early"])}<small> / season early bird</small></div>'
                f'<div class="pc-m">then {e(c["season"])} · or {e(c["month"])} / month</div></td></tr></tfoot></table></div>', unsafe_allow_html=True)
    url = notify_url()
    st.markdown('<div class="pc-nt"><span>One email when Pro opens + the early-bird price. No spam.</span>'
                + (f'<a class="sk-not" href="{e(url)}" target="_blank" rel="noopener">Get notified</a>' if url else
                   '<span class="sk-not sk-not-n">Get notified · soon</span>') + '</div>', unsafe_allow_html=True)
    st.markdown('<div class="pc-buj">' + "".join(f'<div><b>{e(q)}</b><span>{e(a.format(sezona=c["sezona"]))}</span></div>' for q, a in PRICING_BUJ)
                + '</div>', unsafe_allow_html=True)
