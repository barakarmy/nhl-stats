# NHL stats – lapas/statistika/sadalas_sakums.py: sadaļas Statistics sākums /statistics (kopš v1.1.75) – visu statistikas lapu kartītes.
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

SS_CSS = """<style>
.ss-gr { font-size: 12px; font-weight: 800; letter-spacing: .16em; text-transform: uppercase; color: var(--d-c); margin: 1.4rem 0 .6rem; }
[class*="st-key-ss_g_"] { display: grid !important; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 12px !important; }
[class*="st-key-ss_g_"] > div { width: 100% !important; min-width: 0; }
[class*="st-key-ss_k_"] { position: relative; height: 100%; min-height: 104px; box-sizing: border-box; padding: 16px 16px 14px !important; border-radius: 18px;
  background: var(--d-galva); border: 1px solid var(--d-b); box-shadow: var(--d-kart-ena); transition: transform .18s ease, border-color .18s ease; }
[class*="st-key-ss_k_"]:hover { transform: translateY(-3px); border-color: var(--d-c); }
.ss-r { display: flex; gap: 12px; align-items: flex-start; }
[class*="st-key-ss_k_"] [data-testid="stMarkdownContainer"], [class*="st-key-ss_k_"] [data-testid="stMarkdown"] { margin-bottom: 0 !important; }
.ss-ik { flex: none; width: 40px; height: 40px; border-radius: 12px; display: grid; place-items: center; color: var(--d-c);
  background: color-mix(in srgb, var(--d-c) 14%, transparent); }
.ss-ik svg { width: 22px; height: 22px; }
.ss-v { font: 800 17px 'Plus Jakarta Sans', 'Inter', sans-serif; color: var(--d-t); letter-spacing: -.01em; }
.ss-a { color: var(--d-d); font-size: 13.5px; line-height: 1.45; margin-top: 3px; }
[class*="st-key-ss_k_"] [data-testid="stElementContainer"]:has([data-testid="stPageLink"]),
[class*="st-key-ss_k_"] [data-testid="stPageLink"], [class*="st-key-ss_k_"] [data-testid="stPageLink"] a {
  position: absolute !important; inset: 0; width: 100% !important; max-width: none !important; height: 100% !important; margin: 0; z-index: 2; }
[class*="st-key-ss_k_"] [data-testid="stPageLink"] { opacity: 0; }       /* visa kartīte ir saite (pati saite neredzama) */
@media (max-width: 640px) {
  [class*="st-key-ss_g_"] { grid-template-columns: 1fr; gap: 8px !important; }
  [class*="st-key-ss_k_"] { min-height: 0; padding: 12px 14px !important; border-radius: 14px; }
  .ss-ik { width: 34px; height: 34px; border-radius: 10px; } .ss-ik svg { width: 19px; height: 19px; }
  .ss-v { font-size: 15.5px; } .ss-a { font-size: 12.5px; } .ss-gr { margin: 1rem 0 .45rem; }
}
</style>"""
SS_APRAKSTI = {                 # apraksti lapām, kurām tā nav NAV_APRAKSTI
    "hot-players": "Players and goalies on a run – last 5 and 10 games",
    "schedule": "Upcoming games, referees and quick comparison",
    "results": "Results by day with periods and game stats",
}


def lapa_statistika_sakums():
    e = _html.escape
    st.markdown(SS_CSS, unsafe_allow_html=True)
    st.markdown(lapas_galva("Statistics", "NHL statistics", "Teams, players, goalies and referees – choose a page"), unsafe_allow_html=True)
    grupas = [("Overview", [])]
    for tips, nosaukums, saraksts in STRUKTURA:          # atsevišķās joslas lapas – "Overview", izvēlnes grupas – katra savā blokā
        if tips == "lapa":
            grupas[0][1].extend(saraksts)
        else:
            grupas.append((NAV_ISIE.get(nosaukums, nosaukums), saraksts))
    for gi, (g_nos, saraksts) in enumerate(grupas):
        st.markdown(f'<div class="ss-gr">{e(T(g_nos))}</div>', unsafe_allow_html=True)
        with st.container(key=f"ss_g_{gi}"):
            for rec, p in saraksts:
                url = rec[2]
                apr = NAV_APRAKSTI.get(url) or SS_APRAKSTI.get(url, "")
                ik = NAV_IK.get(url, "")
                with st.container(key=f"ss_k_{url.replace('-', '_')}"):
                    st.markdown(f'<div class="ss-r"><div class="ss-ik"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
                                f'stroke-linecap="round" stroke-linejoin="round">{ik}</svg></div><div><div class="ss-v">{e(T(rec[1]))}</div>'
                                f'<div class="ss-a">{e(T(apr))}</div></div></div>', unsafe_allow_html=True)
                    st.page_link(p, label=T(rec[1]))
