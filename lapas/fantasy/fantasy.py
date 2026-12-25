# NHL stats – lapas/fantasy/fantasy.py: Fantasy sadaļas sākums /fantasy – Overview (kopš v1.1.78; makets A, lietotāja izvēle).
# Ar pieslēgtu līgu – līgu kartītes un Action feed (mana_komanda.py). (v1.1.176) Bez komandas – "Tonight", trīs soļi "Connect your team" (īstais līgas lauks un
# komandas izvēle turpat) ar kustīgu piemēru blakus, "What you get" un trīs saraksti, kas noder arī bez komandas. Kustīgie piemēri ir tie paši, kas Fantasy guide
# (celvedis.py: fan_gd_piemers, FAN_GD_JS mini).
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

FAN_MAX_ROST = 40          # "brīvais" spēlētājs = ESPN rostered ≤ 40 % (kamēr nav līgas importa)


def fan_lapa_pec_url(url):
    return lapa_pec_url(url)                        # (v1.1.86) arī noklusējuma lapai (VPS režīmā /fantasy/)


def fan_brivie_filtrs(df, max_rost=FAN_MAX_ROST):
    """Brīvie aģenti: ja pievienota ESPN līga – tie, kas nav nevienā līgas komandā; citādi – ESPN rostered ≤ max_rost."""
    ov = st.session_state.get("_fan_ov_filtrs")
    if ov is not None:                              # (v1.1.142) Overview: visas manas līgas – bez maniem spēlētājiem, brīvs vismaz vienā līgā
        df = df[~df["player_id"].isin(ov["mani"])]
        if ov["aizn"] is not None:
            return df[~df["player_id"].isin(ov["aizn"])]
        return df[df["rostered"] <= max_rost]
    aizn = fan_ligas_aiznemtie() if "fan_ligas_aiznemtie" in globals() else None
    mani = fan_mani_ids() if "fan_mani_ids" in globals() else set()      # (v1.1.105) paša sastāvs nekad nav "brīvais aģents"
    if mani:
        df = df[~df["player_id"].isin(mani)]
    if aizn is not None:
        return df[~df["player_id"].isin(aizn)]
    return df[df["rostered"] <= max_rost]


def fan_pickups(df, n=None, max_rost=FAN_MAX_ROST, per="l14", min_gp=3):
    x = fan_brivie_filtrs(df, max_rost)
    x = x[x["vesels"] & (x[f"{per}_gp"] >= min(min_gp, fan_slieksnis(6))) & (x["s_gp"] >= fan_slieksnis(10))]      # (v1.1.117) vismaz 10 spēles sezonā
    x = x.sort_values(f"{per}_fp", ascending=False)
    return x.head(n) if n else x


def fan_tirgus(df, per="s", min_rost=40, min_gp=None):
    """G − ixG: buy low (vārtu mazāk, nekā pienākas), sell high (vairāk). Tikai uzbrucēji + aizsargi ar pietiekami daudz spēlēm."""
    min_gp = fan_slieksnis(10) if min_gp is None else min_gp
    x = df[(df["rostered"] >= min_rost) & (df[f"{per}_gp"] >= min_gp) & df[f"{per}_ixg"].notna()].copy()
    x["dif"] = x[f"{per}_g"] - x[f"{per}_ixg"]
    return x.sort_values("dif"), x.sort_values("dif", ascending=False)


def lapa_fantasy():
    e = _html.escape
    fan_galva("Fantasy overview", "What to do tonight and this week.",
              ligas=False)   # (v1.1.142) Overview – neitrāls, bez līgas pārslēga
    ir_ligas = any(not fan_liga_tuksa(sn) for sn in fan_ligas()[0]) and not st.session_state.get("_fan_demo")
    fan_karte_no_adreses()
    fan_nakts_no_adreses()                          # (v1.1.172) "Last night" saraksts logā (nakts.py)
    df = fan_speletaji()
    if df.empty:
        st.info("Fantasy data is not available yet (sezonas/fantasy_advanced.csv).")
        return
    try:
        if not (ir_ligas and fan_visas_ligas_bloks()):      # (v1.1.146) ar līgām – tikai svarīgākais visām līgām; bez līgām – kā sākt
            with fan_ar_ligu({}):
                saraksti = _fan_ov_saraksti(df)
            _fan_ov_bez_komandas(saraksti)
    finally:
        st.session_state.pop("_fan_ov_filtrs", None)


# ---------------------------------------------------------------- (v1.1.176) Overview bez komandas
def _fan_ov_saraksti(df):
    """Trīs saraksti "Right now in the NHL": [(virsraksts, paskaidrojums, lapa, saites teksts, HTML rindas), …]. Free plānā – tikpat rindu, cik sadaļu lapās."""
    e, pro = _html.escape, ir_funkcija("pro")
    n = 4 if pro else min(4, FAN_FREE_RINDAS)

    def rinda(foto, vards, apaksa, v, vien, pask):
        return (f'<div class="ov-r">{foto}<span class="n"><b>{vards}</b><small>{apaksa}</small></span>'
                f'<span class="v" title="{e(pask)}">{v}<small>{vien}</small></span></div>')
    sp = lambda r: (fan_foto(r["player_id"], r["team"]), fan_karte_saite(r["player_id"], r["name"], "fantasy"),      # noqa: E731
                    f'{e(r["team"])} · {e(FAN_POZ.get(r["pos"], r["pos"]))} · {r["rostered"]:.0f}% rostered')
    kar = "".join(rinda(*sp(r), f'{r["l14_fp"]:.2f}', fan_t("FP/G") + " · 14d", "Fantasy points per game over the last 14 days") for _, r in fan_pickups(df, n).iterrows())
    gv = fan_vartsargi(0)
    if not gv.empty:
        gv = gv[(gv["rost"] <= 50) & fan_vg_pietiek(gv, 4) & ~gv["trauma"].isin(FAN_NEVESELS) & (gv["wk"] > 0)].sort_values(["proj", "sv"], ascending=False).head(n)
    var = "".join(rinda(fan_foto(g.pid, g.team), fan_vartsarga_saite(g.pid, g.name, "fantasy"), f'{e(g.team)} · {g.rost:.0f}% rostered · SV {fan_sk(g.sv, "{:.3f}")}', f"{g.proj:.1f}",
                        "starts", "Starts we expect this week") for g in (gv.itertuples() if not gv.empty else []))
    buy, sell = fan_tirgus(df)
    k_ = (n + 1) // 2
    vei = "".join(rinda(*sp(r), f'{r["dif"]:+.1f}'.replace("-", "−"), z, p) for x, m, z, p in
                  ((buy, k_, "buy low", "Goals minus expected goals. He scores less than his chances are worth, so goals should come"),
                   (sell, n - k_, "sell high", "Goals minus expected goals. He scores more than his chances are worth, so he will probably cool off")) for _, r in x.head(m).iterrows())
    tuks = '<div class="ov-r"><span class="n"><small>Nobody right now.</small></span></div>'
    return [("Hot and free", f"best last 14 days, {FAN_MAX_ROST}% rostered or fewer", "pickups", "Pickups", kar or tuks),
            ("Goalies with starts", "most starts left this week, 50% rostered or fewer", "goalie-streams", "Goalies", var or tuks),
            ("Lucky and unlucky", "goals against expected goals this season", "trade-targets", "Buy low · Sell high", vei or tuks)]


def _fan_ov_solis(n, virsraksts, apaksa="", stavoklis=""):
    """Viens solis: numurs (vai ✓), virsraksts un paskaidrojums. n – kārtas numurs; stavoklis: "" | "ok" | "on"."""
    return (f'<div class="ov-so{" " + stavoklis if stavoklis else ""}" data-ovs="{n - 1}"><span class="ov-nr">{"✓" if stavoklis == "ok" else n}</span>'
            f'<div><b>{virsraksts}</b>{f"<small>{apaksa}</small>" if apaksa else ""}</div></div>')


def _fan_ov_bez_komandas(saraksti):
    """Overview, kamēr nav nevienas pabeigtas līgas. Soļi ir īsti: 2. solī – līgas lauks un "Connect", 3. solī – komandas izvēle (tās pašas darbības, kas My team →
    Team settings); kad komanda izvēlēta, tajā pašā vietā parādās parastais Overview. Free plānā (My team ir Pro) lauka vietā – poga uz Free vs Pro."""
    e, pro, ie = _html.escape, ir_funkcija("pro"), fan_iest()
    d = fan_liga() if pro and fan_ir_platforma(ie.get("avots")) else None      # līga jau nolasīta, vēl jāizvēlas komanda
    bult = '<svg viewBox="0 0 14 14" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2.500 7h9M8 3.500L11.500 7 8 10.500"/></svg>'
    st.markdown(FAN_GD_CSS, unsafe_allow_html=True)                            # katrs <style> – savā izsaukumā (divus vienā rindā markdown sajauc)
    st.markdown(FAN_OV_CSS, unsafe_allow_html=True)
    with st.container(key="ov0"):
        st.markdown(fan_sovakar_josla(), unsafe_allow_html=True)
        with st.container(key="ov_h"):
            with st.container(key="ov_galva"):
                st.markdown('<span class="ov-l">How to start · one minute</span><div class="ov-v">Connect your team</div>'
                            '<div class="ov-ap">Then this page tells you every day who to start, who to add and who to drop.</div>', unsafe_allow_html=True)
            with st.container(key="ov_demo"):
                st.markdown(fan_gd_piemers("con", galvenais=True, apstajies=bool(d)), unsafe_allow_html=True)
            with st.container(key="ov_soli"):
                st.markdown(_fan_ov_solis(1, "Copy the address of your ESPN league", "" if d else "The league must be public: League → Settings → Basic settings", "ok" if d else ""), unsafe_allow_html=True)
                if d:
                    st.markdown(_fan_ov_solis(2, f'{e(d["nos"])} is connected', f'{len(d["komandas"])} teams', "ok"), unsafe_allow_html=True)
                    with st.container(key="ov_s3"):
                        st.markdown(_fan_ov_solis(3, "Tap your team", "Roster, scoring and opponent load by themselves", "on"), unsafe_allow_html=True)
                        kom = {t["id"]: t["nos"] for t in d["komandas"]}
                        with st.container(key="fn_liga_pills"):
                            st.pills("Which team is yours?", list(kom), format_func=lambda k_: kom.get(k_, str(k_)), key="fan_liga_kom", on_change=_fan_izvele_komandu, label_visibility="collapsed")
                        st.button("Another league", key="ov_cita", on_click=_fan_ov_cita_liga)
                else:
                    with st.container(key="ov_s2"):
                        st.markdown(_fan_ov_solis(2, "Paste it here and press Connect", "" if pro else "Your own team is part of Pro"), unsafe_allow_html=True)
                        if pro:
                            st.session_state["_fan_conn_akt"] = fan_ligas()[1]
                            with st.container(key="ov_in", horizontal=True, gap="small"):
                                st.text_input("League link or ID", key="fan_liga_id", on_change=_fan_ielade_liga, placeholder="Paste league link or ID", label_visibility="collapsed")
                                st.button("Connect", on_click=_fan_ielade_liga, key="fan_liga_btn", type="primary")
                            if st.session_state.get("_fan_liga_kl"):
                                st.markdown(f'<div class="fn-kl">⚠ {e(st.session_state["_fan_liga_kl"])}</div>', unsafe_allow_html=True)
                        else:
                            st.markdown(f'<a class="nav-a ov-pro" data-nav="u:pricing" href="{e(iekseja_saite("pricing"))}" target="_blank" rel="noopener">See Free vs Pro {bult}</a>', unsafe_allow_html=True)
                    st.markdown(_fan_ov_solis(3, "Tap your team", "Roster, scoring and opponent load by themselves"), unsafe_allow_html=True)
                cipi = ([("my-team?gs=ro", "Yahoo, Fantrax or private league: by hand")] if pro else []) + [("my-team?ex=1", "Look at an example team"), ("fantasy-guide", "Read the guide")]
                st.markdown('<div class="ov-ci">' + "".join(f'<a class="nav-a" data-nav="u:{u}" href="{e(_fan_gd_saite(u))}" target="_blank" rel="noopener">{t} {bult}</a>' for u, t in cipi) + "</div>", unsafe_allow_html=True)
        kart = (("dar", "What to do today", "Who to start, who is hurt, which spot is empty. All before the first game.", "my-team?ex=1", "See an example"),
                ("try1", "Who to add and who to drop", "Free agents in your league, and what each one gives your week.", "pickups", "Pickups"),
                ("pie", "Is this trade good for you?", "Ready offers, and the answer who wins.", "trade-analyzer", "Trade"))
        st.markdown('<div class="ov-t"><b>What you get</b><span>every page works for your own team</span></div><div class="ov-3">' + "".join(
            f'<div class="ov-k">{fan_gd_piemers(k)}<div class="tx"><b>{v}</b><small>{t}</small>'
            f'<a class="nav-a" data-nav="u:{u}" href="{e(_fan_gd_saite(u))}" target="_blank" rel="noopener">{sa} ›</a></div></div>' for k, v, t, u, sa in kart) + "</div>"
            + '<div class="ov-t"><b>Right now in the NHL</b><span>works without a team</span></div><div class="ov-3">' + "".join(
            f'<div class="ov-k"><div class="ov-kh"><div><b>{v}</b><small>{t}</small></div><a class="nav-a" data-nav="u:{u}" href="{e(iekseja_saite(u))}" target="_blank" rel="noopener">{sa} ›</a></div>{h}</div>'
            for v, t, u, sa, h in saraksti) + "</div>", unsafe_allow_html=True)
    if not pro:
        st.markdown('<div style="height:10px"></div>' + pro_bloks("full lists, your own team (My team), player cards and the trade analyzer."), unsafe_allow_html=True)
    fan_gd_mini()


def _fan_ov_cita_liga():
    """"Another league": atsakās no tikko nolasītās līgas (komanda vēl nav izvēlēta)."""
    st.session_state.pop("fan_liga_kom", None)
    st.session_state["fan_liga_id"] = ""
    fan_saglabat(liga={"id": "", "komanda": None})


FAN_OV_CSS = """<style>
.st-key-ov0 { gap: 0 !important; } .st-key-ov0 [data-testid="stMarkdownContainer"] { margin-bottom: 0 !important; } .st-key-ov0 .fn-band { width: 100%; margin-bottom: 18px; } .st-key-ov0 .fn-band h3 { font-size: 21px; }
.st-key-ov_h { display: grid !important; grid-template-columns: minmax(0, 1fr) minmax(0, 1.02fr); grid-template-rows: auto 1fr; gap: 0 34px !important; align-items: start; padding: 30px 30px 26px 32px; border: 1px solid color-mix(in srgb, var(--d-cf) 38%, transparent); border-radius: 24px; background: radial-gradient(120% 140% at 100% 0, color-mix(in srgb, var(--d-cf) 17%, transparent), transparent 58%), var(--d-galva); box-shadow: var(--d-kart-ena); }
.st-key-ov_h > * { width: 100% !important; min-width: 0; } .st-key-ov_h > *:has(.ov-ap) { grid-area: 1 / 1; } .st-key-ov_h > *:has(.ov-so):not(:has(.ov-ap)) { grid-area: 2 / 1; } .st-key-ov_h > *:has([data-gdh]) { grid-area: 1 / 2 / 3; align-self: center; }
.ov-l { display: block; font: 800 11px/1 Inter, sans-serif; letter-spacing: .14em; text-transform: uppercase; color: var(--d-c); } .ov-v { margin: 12px 0 8px; font: 800 32px/1.12 'Plus Jakarta Sans', Inter, sans-serif; letter-spacing: -.025em; color: var(--d-t); } .ov-ap { color: var(--d-m); font: 500 15px/1.45 Inter, sans-serif; }
.st-key-ov_soli { gap: 4px !important; margin-top: 18px; } .ov-so { display: grid; grid-template-columns: 34px minmax(0, 1fr); gap: 13px; align-items: center; margin: 0 -12px; padding: 9px 12px; border-radius: 15px; border: 1px solid transparent; transition: background .25s, border-color .25s; } .ov-so b { display: block; font: 700 15.5px/1.35 Inter, sans-serif; color: var(--d-t); } .ov-so small { display: block; font: 500 13px/1.4 Inter, sans-serif; color: var(--d-d); }
.ov-nr { display: grid; place-items: center; width: 32px; height: 32px; border-radius: 50%; border: 1.5px solid var(--d-seg-loks); color: var(--d-c); font: 800 14px/1 Inter, sans-serif; transition: background .25s; } .ov-so.ok .ov-nr { background: color-mix(in srgb, var(--d-zf) 20%, transparent); border-color: transparent; color: var(--d-zals); }
.ov-so.on, :is(.st-key-ov_s2, .st-key-ov_s3):is(.on, :has(.ov-so.on)) { background: color-mix(in srgb, var(--d-cf) 12%, transparent); border-color: color-mix(in srgb, var(--d-cf) 40%, transparent); } :is(.st-key-ov_s2, .st-key-ov_s3) .ov-so { margin: 0; padding: 0; border: 0; background: none !important; } :is(.ov-so.on, .st-key-ov_s2.on) .ov-nr { background: var(--d-c); border-color: var(--d-c); color: #04122b; } html.gaiss :is(.ov-so.on, .st-key-ov_s2.on) .ov-nr { color: #fff; }
.st-key-ov_s2, .st-key-ov_s3 { gap: 10px !important; width: calc(100% + 24px) !important; margin: 0 -12px; padding: 10px 12px 12px; border-radius: 15px; border: 1px solid transparent; transition: background .25s, border-color .25s; } .st-key-ov_soli > *:has(> :is(.st-key-ov_s2, .st-key-ov_s3)) { width: 100%; overflow: visible; }
.st-key-ov_in { padding-left: 47px; gap: 9px !important; flex-wrap: nowrap !important; } .st-key-ov_in > *:has(input) { flex: 1 1 auto !important; min-width: 0; } .st-key-ov_in > *:has(button) { flex: none !important; width: auto !important; } .st-key-ov_in [data-testid="stTextInput"] div:has(> input) { height: 46px; border-radius: 13px !important; border-color: var(--d-b) !important; background: #0f1660 !important; } html.gaiss .st-key-ov_in [data-testid="stTextInput"] div:has(> input) { background: #fff !important; } .st-key-ov_in [data-testid="stTextInput"] div:has(> input:focus) { border-color: var(--d-c) !important; } .st-key-ov_in input { height: 44px; font-family: Inter, sans-serif; font-size: 14.5px; color: var(--d-t) !important; } .st-key-ov_in input::placeholder { color: var(--d-d) !important; opacity: 1; }
.st-key-ov_in button { height: 46px; padding: 0 22px; border-radius: 13px; border: 0 !important; background: var(--d-c) !important; color: #04122b !important; } html.gaiss .st-key-ov_in button { color: #fff !important; } .st-key-ov_in button :is([data-testid="stMarkdownContainer"], p) { font-weight: 800 !important; color: #04122b !important; } html.gaiss .st-key-ov_in button :is([data-testid="stMarkdownContainer"], p) { color: #fff !important; } .st-key-ov_in button:hover { filter: brightness(1.08); }
.st-key-ov_s2 .fn-kl { margin-left: 47px; } .st-key-ov_s3 .st-key-fn_liga_pills, .st-key-ov_cita { padding-left: 47px; } .st-key-ov_cita button { min-height: 32px; padding: 0; border: 0; background: none !important; color: var(--d-c); } .st-key-ov_cita button p { font-size: 13px !important; font-weight: 700 !important; }
.ov-ci { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 14px; } .ov-ci a.nav-a, .ov-ci a.nav-a:is(:hover, :visited), a.nav-a.ov-pro, a.nav-a.ov-pro:is(:hover, :visited) { display: inline-flex; align-items: center; gap: 8px; min-height: 40px; padding: 0 14px; border-radius: 12px; border: 1px solid var(--d-b) !important; background: var(--d-seg); font: 700 13px/1.2 Inter, sans-serif; color: var(--d-t) !important; text-decoration: none !important; } .ov-ci a.nav-a:hover { background: rgba(148,163,184,.18); } .ov-ci svg { flex: none; color: var(--d-c); }
a.nav-a.ov-pro, a.nav-a.ov-pro:is(:hover, :visited) { min-height: 46px; margin-left: 47px; padding: 0 20px; border: 0 !important; background: var(--d-c); color: #04122b !important; font-weight: 800; } html.gaiss a.nav-a.ov-pro { color: #fff !important; } a.nav-a.ov-pro:hover { filter: brightness(1.08); }
/* kustīgie piemēri (celvedis.py) */
.gd.ov-gd { display: block; } .ov-gd figure { margin: 0; } .ov-gd[data-gdh] .gd-b { border-radius: 18px; } .ov-gd[data-gdh] figcaption { margin-top: 12px; min-height: 22px; text-align: center; font: 600 14px/1.45 Inter, sans-serif; } .ov-gd figcaption b { display: none; } .ov-gd figcaption span { color: var(--d-m); } .ov-gd:empty { aspect-ratio: 16/9; border-radius: 18px; border: 1px solid var(--d-b2); background: color-mix(in srgb, var(--d-cf) 4%, var(--d-galva)); }
.ov-k .ov-gd :is(figcaption, .gd-pr) { display: none; } .ov-k .ov-gd .gd-b { border: 0; border-bottom: 1px solid var(--d-b2); border-radius: 0; } .ov-k .ov-gd:empty { border: 0; border-radius: 0; } @media (hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference) { .ov-gd[data-gdh] .gd-pz { display: none !important; } }
/* "What you get" un "Right now in the NHL" */
.ov-t { display: flex; align-items: baseline; flex-wrap: wrap; gap: 2px 12px; margin: 30px 0 13px; } .ov-t b { font: 800 19px/1.2 'Plus Jakarta Sans', Inter, sans-serif; letter-spacing: -.01em; color: var(--d-t); } .ov-t span { color: var(--d-d); font: 500 13px/1.3 Inter, sans-serif; } .ov-3 { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 16px; } .ov-k { display: flex; flex-direction: column; min-width: 0; border: 1px solid var(--d-b); border-radius: 20px; background: var(--d-galva); overflow: hidden; box-shadow: var(--d-kart-ena); }
.ov-k .tx { display: flex; flex-direction: column; align-items: flex-start; flex: 1; padding: 15px 18px 17px; } .ov-k .tx b { font: 700 16px/1.3 Inter, sans-serif; color: var(--d-t); } .ov-k .tx small { margin: 3px 0 11px; font: 500 13px/1.45 Inter, sans-serif; color: var(--d-d); } .ov-k .tx a { margin-top: auto; } .ov-k :is(.tx, .ov-kh) > a.nav-a, .ov-k :is(.tx, .ov-kh) > a.nav-a:is(:hover, :visited) { flex: none; border-bottom: 0; font: 700 13px/1.3 Inter, sans-serif; color: var(--d-c) !important; text-decoration: none !important; } .ov-k :is(.tx, .ov-kh) > a.nav-a:hover { text-decoration: underline !important; text-underline-offset: 3px; }
.ov-kh { display: flex; align-items: flex-start; justify-content: space-between; gap: 12px; min-height: 66px; padding: 14px 18px 12px; } .ov-kh b { display: block; font: 700 15px/1.25 Inter, sans-serif; color: var(--d-t); } .ov-kh small { display: block; margin-top: 3px; font: 500 12px/1.35 Inter, sans-serif; color: var(--d-d); }
.ov-r { display: flex; align-items: center; gap: 11px; min-height: 54px; padding: 6px 18px; border-top: 1px solid var(--d-b2); } .ov-r .fn-ft { flex: none; width: 34px; height: 34px; } .ov-r .n { flex: 1; min-width: 0; } .ov-r .n b { display: block; font: 700 14px/1.25 Inter, sans-serif; color: var(--d-t); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; } .ov-r .n small { display: block; font: 500 12px/1.35 Inter, sans-serif; color: var(--d-d); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; } .ov-r .v { flex: none; text-align: right; font: 800 15px/1.1 'Plus Jakarta Sans', Inter, sans-serif; color: var(--d-t); cursor: help; } .ov-r .v small { display: block; margin-top: 3px; font: 500 11px/1 Inter, sans-serif; color: var(--d-d); }
@media (max-width: 1100px) { .ov-kh { flex-direction: column; gap: 6px; } }
@media (max-width: 860px) { .st-key-ov_h { grid-template-columns: minmax(0, 1fr); grid-template-rows: none; padding: 22px 18px 18px; border-radius: 20px; } .st-key-ov_h > *:has(.ov-so):not(:has(.ov-ap)), .st-key-ov_h > *:has([data-gdh]) { grid-area: auto; } .st-key-ov_h > *:has([data-gdh]) { margin-top: 16px; } .st-key-ov_h > *:has(.ov-so):not(:has(.ov-ap)) { order: 2; } .ov-v { font-size: 26px; } .ov-3 { grid-template-columns: minmax(0, 1fr); gap: 14px; } .ov-kh { flex-direction: row; } }
@media (max-width: 560px) { .st-key-ov_in { flex-wrap: wrap !important; padding-left: 0; } .st-key-ov_in > *:has(input), .st-key-ov_in > *:has(button) { flex: 1 1 100% !important; } .st-key-ov_in button { width: 100%; } .st-key-ov_in input { font-size: 16px !important; } .st-key-ov_s2 .fn-kl, a.nav-a.ov-pro { margin-left: 0; } .st-key-ov_s3 .st-key-fn_liga_pills, .st-key-ov_cita { padding-left: 0; } .ov-ci a.nav-a { flex: 1 1 100%; justify-content: center; } }
</style>"""
