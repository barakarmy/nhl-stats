# NHL stats – lapas/sakums.py: pamatlapa (kopš v1.1.73) – pēc pieteikšanās trīs sadaļas: Statistics, Predictions, Fantasy.
# Kopš v1.1.75: kartītes tikai ieslēgtajām sadaļām (NHL_SADALAS) vai sadaļām citā lietotnē (NHL_SADALU_ADRESES); bez piekļuves – atzīme "Locked".
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

SAKUMS_CSS = """<style>
.sk-galva { text-align: center; margin: 1.2rem 0 1.8rem; }
.sk-galva .sk-u { font-size: 12px; font-weight: 800; letter-spacing: .24em; text-transform: uppercase; color: var(--d-c); }
.sk-galva h1 { font: 800 44px 'Plus Jakarta Sans', 'Inter', sans-serif !important; letter-spacing: -.035em; margin: .3rem 0 .4rem !important; color: var(--d-t); }
.sk-galva p { color: var(--d-d); font-size: 16px; margin: 0; }
.st-key-sk_kartes { display: grid !important; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 18px !important; max-width: 1180px; margin: 0 auto; }
.st-key-sk_kartes > div { width: 100% !important; min-width: 0; height: 100%; }
.st-key-sk_kartes > div > [class*="st-key-sk_k_"], .st-key-sk_kartes [class*="st-key-sk_k_"] { height: 100%; }
[class*="st-key-sk_k_"] { position: relative; min-height: 320px; border-radius: 24px; padding: 26px 24px 22px !important; box-sizing: border-box; overflow: hidden;
  background: linear-gradient(160deg, var(--d-kart) 0%, var(--d-galva) 100%); border: 1px solid var(--d-b); box-shadow: var(--d-kart-ena);
  transition: transform .2s ease, border-color .2s ease, box-shadow .2s ease; }
[class*="st-key-sk_k_"]:hover { transform: translateY(-4px); border-color: var(--sk-kr, var(--d-c)); box-shadow: 0 18px 40px rgba(0,0,0,.35); }
.st-key-sk_k_stats { --sk-kr: #22d3ee; } .st-key-sk_k_pred { --sk-kr: #a78bfa; } .st-key-sk_k_fan { --sk-kr: #fbbf24; }
.sk-ik { width: 58px; height: 58px; border-radius: 18px; display: grid; place-items: center; color: var(--sk-kr);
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
@media (max-width: 900px) {
  .st-key-sk_kartes { grid-template-columns: 1fr; gap: 12px !important; }
  [class*="st-key-sk_k_"] { min-height: 0; padding: 18px 18px 16px !important; border-radius: 20px; }
  .sk-galva { margin: .4rem 0 1rem; } .sk-galva h1 { font-size: 30px !important; } .sk-galva p { font-size: 14px; }
  .sk-ik { width: 46px; height: 46px; border-radius: 14px; } .sk-ik svg { width: 24px; height: 24px; }
  .sk-v { font-size: 22px; margin: 12px 0 4px; } .sk-a { min-height: 0; font-size: 13.5px; }
}
</style>"""
SK_IK = {
    "stats": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M4 4v16h16"/><path d="M8 16v-4M12 16V8M16 16v-6"/></svg>',
    "pred": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M3 17l5-6 4 4 4.5-7L21 14"/><path d="M3 21h18"/></svg>',
    "fan": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M8 4h8v5a4 4 0 0 1-8 0z"/><path d="M8 6H5.5a2.5 2.5 0 0 0 2.6 3.6M16 6h2.5a2.5 2.5 0 0 1-2.6 3.6M12 13v4M8.5 21h7M9.5 17h5"/></svg>',
}


def _sk_prieksskats():
    """Īsi fakti kartītēm (ja kaut kas neizdodas – tukši)."""
    out = {"stats": "", "pred": ""}
    try:
        l_ = karsto_lideri(VERSIJA) if STATS_IR else None              # karsto_lideri – statistikas sadaļā (lapas/statistika/karstie.py)
        if l_ and l_.get("serija"):
            v_, k_, n_ = l_["serija"][:3]
            out["stats"] = f"Longest point streak: {v_} ({k_}) · {int(n_)} games"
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
        js = "location.replace(" + json.dumps(SAKUMS_ADRESE).replace("<", "\\u003c") + ")"
        components.html("<script>try{var d=window.parent.document,s=d.createElement('script');s.textContent=" + json.dumps(js).replace("<", "\\u003c")
                        + ";d.body.appendChild(s)}catch(e){}</script>", height=0)
        st.markdown(f'<a href="{e(SAKUMS_ADRESE)}" target="_top">Home ›</a>', unsafe_allow_html=True)
        return
    st.markdown(SAKUMS_CSS, unsafe_allow_html=True)
    st.markdown('<div class="sk-galva"><div class="sk-u">Ice Math</div><h1>NHL stats</h1>'
                '<p>Choose a section – statistics, game predictions or fantasy hockey tools</p></div>', unsafe_allow_html=True)
    pr = _sk_prieksskats()
    kartes = [("stats", "Statistics", "Teams, players, goalies and referees: standings, form, xG, special teams, schedule and results.",
               ("Today" if pr["stats"] else ""), pr["stats"], LAPA_STATS, "Open statistics", False),
              ("pred", "Predictions", "Game-by-game win probabilities and expected goals from a statistical model – and how accurate it has been.",
               ("Schedule" if pr["pred"] else ""), pr["pred"], PROGNOZES_LAPA, "Open predictions", False),
              ("fan", "Fantasy", "Waiver pickups, streamers, goalie streams and buy-low / sell-high trade targets for your league.",
               "Tools", "Waiver wire · streamers · goalie streams · trade targets · schedule", FANTASY_LAPA, "Open fantasy", True)]
    sadalas_ = {"stats": "statistics", "pred": "predictions", "fan": "fantasy"}
    kartes = [k for k in kartes if k[5] is not None or sadalas_[k[0]] in SADALU_ADRESES]     # izslēgtās sadaļas bez adreses – nav
    if not kartes:
        st.info("No sections are enabled (NHL_SADALAS).")
        return
    st.markdown(f'<style>.st-key-sk_kartes {{ grid-template-columns: repeat({len(kartes)}, minmax(0, 1fr)); }}'
                '@media (max-width: 900px) { .st-key-sk_kartes { grid-template-columns: 1fr; } }</style>', unsafe_allow_html=True)
    with st.container(key="sk_kartes"):
        for k_, v_, a_, pu_, pt_, lp_, poga, jauns in kartes:
            slegts = not ir_piekluve(sadalas_[k_])
            with st.container(key=f"sk_k_{k_}"):
                st.markdown(f'<div class="sk-ik">{SK_IK[k_]}</div><div class="sk-v">{e(v_)}</div>'
                            f'<div class="sk-a">{e(a_)}</div>' + (f'<div class="sk-pr"><small>{e(pu_)}</small>{e(pt_)}</div>' if pt_ else "")
                            + ('<div class="sk-jauns sk-slegts">Locked</div>' if slegts else '<div class="sk-jauns">New</div>' if jauns else "")
                            + (f'<a class="sk-ar" href="{e(SADALU_ADRESES[sadalas_[k_]])}" target="_top">{e(poga)} ›</a>' if lp_ is None else ""),
                            unsafe_allow_html=True)
                if lp_ is not None:
                    st.page_link(lp_, label=f"{poga} ›")
