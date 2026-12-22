# NHL stats – lapas/fakti_lapa.py: lapa Facts.
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

# ============================================================================
# LAPA: INTERESANTI FAKTI (comebacks, 3. perioda karaļi) – loģika failā fakti.py
# ============================================================================
@st.cache_data(show_spinner=False, max_entries=4)
def fakti_dati(versija, dala=None):
    v = ielasit_papildu("varti", versija)
    if fakti is None or v is None or v.empty:
        return None, None, None, None
    sp = RAW[["game_id", "datums", "home_team", "away_team", "home_total", "away_total", "spele_beidzas",
              "home_p1", "home_p2", "home_p3", "away_p1", "away_p2", "away_p3"]].dropna(subset=["home_total", "away_total"])
    gaita = fakti.spelu_gaita(sp, v)
    kops = fakti.komandu_kopsavilkums(gaita, fakti.tresa_perioda_stat(sp))
    ier = fakti.spelu_ieraksti(sp, v)
    return gaita, kops, fakti.fakti_json(sp, v, indent=2, gaita=gaita, kops=kops), ier


@st.cache_data(show_spinner=False, max_entries=4)
def spelu_xg_dati(versija, dala=None):
    """xG katrai komandai katrā spēlē (pamatlaiks, bez tukšajiem vārtiem): game_id, komanda, xgf, xga. None, ja nav metienu datu vai xG modeļa."""
    try:
        import xg as xgm
    except ImportError:
        return None
    m = ielasit_papildu("metieni", versija)
    mod = xgm.ielasit_modeli()
    if m is None or m.empty or not mod:
        return None
    kom, _ = xgm.spelu_xg(m, mod, tikai_pamatlaiks=True)
    if kom is None or kom.empty:
        return None
    kom["game_id"] = pd.to_numeric(kom["game_id"], errors="coerce")
    return kom[["game_id", "komanda", "xgf", "xga"]]


def komandu_xg(sub_df):
    """Komandu xG kopsavilkums dotajām spēlēm (DF rindām): xGF_sp, xGA_sp, xG_pct (xG daļa %), xG_GP (spēles ar xG datiem)."""
    x = spelu_xg_dati(_statistikas_v(), SEZ_DALA)
    if x is None or sub_df is None or sub_df.empty:
        return pd.DataFrame()
    j = sub_df[["game_id", "komanda"]].merge(x, on=["game_id", "komanda"], how="inner")
    if j.empty:
        return pd.DataFrame()
    g = j.groupby("komanda").agg(xG_GP=("game_id", "nunique"), xGF=("xgf", "sum"), xGA=("xga", "sum"))
    g["xGF_sp"] = g["xGF"] / g["xG_GP"]
    g["xGA_sp"] = g["xGA"] / g["xG_GP"]
    g["xG_pct"] = (g["xGF"] / (g["xGF"] + g["xGA"]).where((g["xGF"] + g["xGA"]) > 0) * 100)
    return g


@st.cache_data(show_spinner=False, max_entries=4)
def sausas_serijas_dati(versija, dala=None):
    v = ielasit_papildu("varti", versija)
    vg = ielasit_papildu("vartsargi", versija)
    if fakti is None or v is None or vg is None or v.empty or vg.empty:
        return []
    return fakti.sausas_serijas(vg, v)


def lapa_fakti():
    lapas_virsraksts("facts")
    gaita, kops, js, ier = fakti_dati(_statistikas_v(), SEZ_DALA)
    if gaita is None:
        st.info("This section needs the file fakti.py and goal data (sezonas/varti.csv).")
        return
    e = _html.escape
    cb = fakti.comebacks(gaita)
    k = kops.copy()
    pv, lpv = fakti.situaciju_tabula(ier, "pirmie", "vad")
    pi, lpi = fakti.situaciju_tabula(ier, "pirmie", "iedz")
    vel_notik, vel = fakti.velie_izlidzinajumi(ier)
    min_sp = 2 if k["iedz_sp"].max() >= 3 else 1

    def pct_karte(t, nos, kontekts, min_n):
        return kom_kartes(t, "win_pct", nos, lambda v: f"{v:.0f}%", filtrs=lambda x: x["sp"] >= min_n,
                          seciba=[("W", True), ("pts_pct", True), ("L", False)],
                          piez_f=lambda kk: f" · {int(t.loc[kk, 'W'])} no {int(t.loc[kk, 'sp'])}",
                          tip_f=lambda kk: f"{int(t.loc[kk, 'W'])} win, {int(t.loc[kk, 'OTL'])} OT/SO loss, {int(t.loc[kk, 'L'])} loss {kontekts}")
    # --- topi: tikai dominējošās komandas katrā rādītājā ---
    kartes = [
        ("Biggest comebacks", [(f"{da.pilns_nosaukums(r['komanda'])} pret {r['pretinieks']}", f"−{r['max_deficits']}",
                                f" · {pd.Timestamp(r['datums']):%d.%m.} · {fakti_gala(r)}{' ' + r['beigas'] if r['beigas'] != 'REG' else ''}",
                                komandas_logo_foto(r["komanda"]) if i_ == 0 else "",
                                f"Uzvara pēc {r['max_deficits']} vārtu deficīta ({r['deficita_brids'][0]}. periodā {r['deficita_brids'][1]})")
                               for i_, r in enumerate(cb[:10])]),
        pct_karte(pv, "Scores first → win %", "in games where they scored first", min_sp),
        pct_karte(pi, "Allows first → win %", "in games where they allowed the first goal", min_sp),
        kom_kartes(k, "iedz_pct", "3rd period kings (win %)", lambda v: f"{v:.0f}%", filtrs=lambda x: x["iedz_sp"] >= min_sp,
                   seciba=[("iedz_W", True), ("iedz_OTL", True)],
                   piez_f=lambda kk: f" · {int(k.loc[kk, 'iedz_W'])} no {int(k.loc[kk, 'iedz_sp'])}",
                   tip_f=lambda kk: f"{int(k.loc[kk, 'iedz_W'])} win no {int(k.loc[kk, 'iedz_sp'])} spēlēm, kurās pēc 2. perioda bija iedzinējos"),
        kom_kartes(k, "vad_pct", "Most reliable leaders (win %)", lambda v: f"{v:.0f}%", filtrs=lambda x: x["vad_sp"] >= min_sp,
                   seciba=[("vad_W", True), ("vad_OTL", True)],
                   piez_f=lambda kk: f" · {int(k.loc[kk, 'vad_W'])} no {int(k.loc[kk, 'vad_sp'])}",
                   tip_f=lambda kk: f"{int(k.loc[kk, 'vad_W'])} win no {int(k.loc[kk, 'vad_sp'])} spēlēm, kurās pēc 2. perioda vadīja"),
        kom_kartes(vel, "izlidzinaja", "Izlīdzinājumi beigās", lambda v: f"{int(v)}", filtrs=lambda x: x["izlidzinaja"] > 0,
                   seciba=[("izl_W", True), ("pret_izlidzinaja", False)],
                   piez_f=lambda kk: f" · {int(vel.loc[kk, 'izl_W'])} no tām win"),
        kom_kartes(k, "comebacks", "Most comebacks", lambda v: f"{int(v)}", filtrs=lambda x: x["comebacks"] > 0,
                   seciba=[("lielakais_cb", True), ("izlaistas_vadibas", False)],
                   piez_f=lambda kk: f" · lielākais −{int(k.loc[kk, 'lielakais_cb'])}"),
        kom_kartes(k, "izlaistas_vadibas", "Blown 2+ goal leads", lambda v: f"{int(v)}", filtrs=lambda x: x["izlaistas_vadibas"] > 0,
                   seciba=[("comebacks", False)]),
    ]
    st.markdown('<p class="ld-h">Topi</p>' + top_kartes_html(kartes), unsafe_allow_html=True)

    # --- situāciju pārlūks: izvēlies, ko tieši skatīties ---
    st.markdown('<p class="ld-h">Situācijas</p>', unsafe_allow_html=True)
    with st.container(key="frinda_fk"):
        brids = izvele("Moment", ["Pirmie vārti", "Pēc 1. perioda", "Pēc 2. perioda", "Izlīdzinājumi beigās"], key="fk_br")
        stav, starp = None, None
        if brids == "Pirmie vārti":
            stav = {"Gūst pirmie": "vad", "Ielaiž pirmie": "iedz"}[izvele("Who scored first", ["Gūst pirmie", "Ielaiž pirmie"], key="fk_pv")]
        elif brids in ("Pēc 1. perioda", "Pēc 2. perioda"):
            stav = {"Vadībā": "vad", "Iedzinējos": "iedz", "Neizšķirts": "neizs"}[izvele("State", ["Vadībā", "Iedzinējos", "Neizšķirts"], key="fk_st")]
            if stav != "neizs":
                starp = {"1 vārts": 1, "2 vārti": 2, "3+ vārti": 3}.get(
                    sledzis("Starpība", ["1 vārts", "2 vārti", "3+ vārti"], "Jebkura", key="fk_sp"))
    if brids == "Izlīdzinājumi beigās":
        t = vel[vel["izlidzinaja"] + vel["pret_izlidzinaja"] > 0]
        st.markdown(f'<div class="fk-liga">Izlīdzinājumi 3. perioda pēdējās 2 minūtēs: kopā {len(vel_notik)} '
                    f'(no tām {sum(1 for r in vel_notik if r["iznakums"] == "W")} beidzās ar win)</div>', unsafe_allow_html=True)
        if not t.empty:
            tabula(t, {"izlidzinaja": "Izlīdzināja", "izl_W": "No tām win", "pret_izlidzinaja": "Pret to izlīdzināja"},
                   sort_col=["izlidzinaja", "izl_W", "pret_izlidzinaja"], ascending=[False, False, True],
                   vienadiem={"izlidzinaja": [("izl_W", True)], "izl_W": [("izlidzinaja", True)], "pret_izlidzinaja": [("izlidzinaja", False)]},
                   paskaidr={"Izlīdzināja": "Goals in the last 2 minutes of the 3rd period that tied the game",
                             "No tām win": "Games the team also won after the equalizer (OT/SO)",
                             "Pret to izlīdzināja": "Times the opponent equalized in the last 2 minutes"})
        rn = "".join(
            f'<div class="fk-r"><span class="ks-d">{dt_html(SAKUMI.get(r["game_id"]) if SAKUMI else None, r["datums"])}</span>'
            f'<span class="ks-o"><img src="{e(da.logo_url(r["komanda"]))}" alt="">{e(da.pilns_nosaukums(r["komanda"]))}'
            f'<span class="ks-v">{"vs" if r["majas"] else "@"}</span><img src="{e(da.logo_url(r["pretinieks"]))}" alt=""></span>'
            f'<span class="fk-def fk-izl" title="Izlīdzinājums 3. periodā">{e(r["laiks"])}</span>'
            f'<a class="ks-s" href="{e(speles_saite(r["game_id"]))}" target="_blank" rel="noopener">{e(fakti_gala(r, ":"))}{(" " + r["beigas"]) if r["beigas"] != "REG" else ""}</a>'
            f'<span class="ks-z">{rez_zime(rez_kods(r["iznakums"], r["beigas"]))}</span></div>'
            for r in vel_notik)
        if rn:
            st.markdown(f'<div class="ks">{rn}</div>', unsafe_allow_html=True)
    else:
        br_kods = {"Pirmie vārti": "pirmie", "Pēc 1. perioda": "p1", "Pēc 2. perioda": "p2"}[brids]
        t, liga = fakti.situaciju_tabula(ier, br_kods, stav, starp)
        t = t[t["sp"] > 0]
        starp_t = ""
        if starp:
            starp_t = " ar " + str(starp) + ("+" if starp == 3 else "") + " vārtu"
        if br_kods == "pirmie":
            apr = {"vad": "guva pirmos vārtus", "iedz": "allowed the first goal"}
        else:
            apr = {"vad": brids.lower() + " vadīja" + (starp_t + " pārsvaru" if starp_t else ""),
                   "iedz": brids.lower() + " bija iedzinējos" + (starp_t + " deficītu" if starp_t else ""),
                   "neizs": brids.lower() + " bija neizšķirts"}
        apraksts = apr[stav]
        if t.empty:
            st.info("No games in this situation yet.")
        else:
            st.markdown(f'<div class="fk-liga">Spēles, kurās komanda {e(apraksts)}: kopā {int(t["sp"].sum())} · '
                        f'līgā vidēji <b>{liga:.0f}%</b> win</div>', unsafe_allow_html=True)
            tabula(t, {"sp": "Sp.", "W": "W", "L": "L", "OTL": "OTL", "win_pct": "Win %", "pts_pct": "Punkti %"},
                   sort_col=["win_pct", "W", "pts_pct", "L"], ascending=[False, False, False, True],      # win %; vienādiem – vairāk uzvaru augstāk
                   vienadiem={"win_pct": [("W", True), ("pts_pct", True)], "pts_pct": [("win_pct", True), ("W", True)],
                              "W": [("win_pct", True)], "sp": [("W", True)], "L": [("win_pct", False)], "OTL": [("pts_pct", False)]},
                   prog={"win_pct": (0, 100), "pts_pct": (0, 100)}, formati={"win_pct": "{:.0f}", "pts_pct": "{:.0f}"},
                   paskaidr={"Sp.": f"Spēles, kurās komanda {apraksts}", "W": "win (incl. OT win and SO win)", "L": "loss",
                             "OTL": "OT loss or SO loss", "Win %": "Win share in these games", "Punkti %": "Share of points earned (win 2, OT/SO loss 1)"})

    # --- comebacks: atverams saraksts ar visām spēlēm un atlasi pēc komandas ---
    if cb:
        with st.expander(f"Comebacks · {len(cb)} {'spēle' if len(cb) == 1 else 'spēles'} (uzvara pēc ≥ {fakti.MIN_DEFICITS} vārtu deficīta)"):
            skaits = pd.Series([r["komanda"] for r in cb]).value_counts()
            opc = ["Visas komandas"] + sorted(skaits.index, key=lambda kk: da.pilns_nosaukums(kk))
            izv_kom = st.selectbox("Komanda", opc, key="fk_cb_kom",
                                   format_func=lambda kk: kk if kk == "Visas komandas" else f"{da.pilns_nosaukums(kk)} ({int(skaits[kk])})")
            rindas_cb = cb if izv_kom == "Visas komandas" else [r for r in cb if r["komanda"] == izv_kom]
            rindas_cb = sorted(rindas_cb, key=lambda r: (r["datums"], r["game_id"]), reverse=True)    # secīgi pēc notikuma laika (jaunākās vispirms)
            # lapošana pa 10 spēlēm; mainot komandu, sāk no 1. lapas
            if st.session_state.get("fk_cb_pedeja_kom") != izv_kom:
                st.session_state["fk_cb_pedeja_kom"] = izv_kom
                st.session_state["fk_cb_lapa"] = 1
            lapas_n = max(1, -(-len(rindas_cb) // CB_LAPA))
            lapa = min(max(1, st.session_state.get("fk_cb_lapa", 1)), lapas_n)
            rn = ""
            for r in rindas_cb[(lapa - 1) * CB_LAPA: lapa * CB_LAPA]:
                kom, pret = r["komanda"], r["pretinieks"]
                h_, a_ = r["gala"].split(":")
                savi, pretv = (h_, a_) if r["majas"] else (a_, h_)
                db = r["deficita_rezultats"].split(":") if r["deficita_rezultats"] else ["", ""]
                d_savi, d_pret = (db[0], db[1]) if r["majas"] else (db[1], db[0])
                rn += (f'<div class="fk-r"><span class="ks-d">{dt_html(SAKUMI.get(r["game_id"]) if SAKUMI else None, r["datums"])}</span>'
                       f'<span class="ks-o"><img src="{e(da.logo_url(kom))}" alt="">{e(da.pilns_nosaukums(kom))}'
                       f'<span class="ks-v">{"vs" if r["majas"] else "@"}</span><img src="{e(da.logo_url(pret))}" alt="" title="{e(da.pilns_nosaukums(pret))}"></span>'
                       f'<span class="fk-def" title="Lielākais deficīts: {d_savi}:{d_pret}, {r["deficita_brids"][0]}. periodā {r["deficita_brids"][1]}">−{r["max_deficits"]}</span>'
                       f'<a class="ks-s" href="{e(speles_saite(r["game_id"]))}" target="_blank" rel="noopener">{savi}:{pretv}{(" " + r["beigas"]) if r["beigas"] != "REG" else ""}</a>'
                       f'<span class="ks-z">{rez_zime(fakti_rez_kods(r))}</span></div>')
            st.markdown(f'<div class="ks">{rn}</div>', unsafe_allow_html=True)
            if lapas_n > 1:
                st.markdown(f'<div class="fk-liga">Lapa {lapa} no {lapas_n} · spēles {(lapa - 1) * CB_LAPA + 1}–{min(lapa * CB_LAPA, len(rindas_cb))} no {len(rindas_cb)}</div>',
                            unsafe_allow_html=True)
                with st.container(key="pgr_fk_cb"):
                    for nr in range(1, lapas_n + 1):
                        st.button(str(nr), key=f"fk_cb_l{nr}", type="primary" if nr == lapa else "secondary",
                                  on_click=lambda n_=nr: st.session_state.__setitem__("fk_cb_lapa", n_))

    # --- SHUTOUT: vārtsargu sausās sērijas ≥ 120 min (aktīvās; pārtrauktā paliek līdz vārtsarga nākamajai spēlei) ---
    ser = sausas_serijas_dati(_statistikas_v(), SEZ_DALA)
    akt_n = sum(1 for x in ser if x["aktiva"])
    with st.expander(f"SHUTOUT · {akt_n} {'aktīva sērija' if akt_n == 1 else 'aktīvas sērijas'} (vārtsargs bez ielaistiem vārtiem ≥ 120 min)"):
        if not ser:
            st.markdown('<div class="fk-liga">Pašlaik nevienam vārtsargam nav sausās sērijas, kas ilgāka par 120 minūtēm.</div>', unsafe_allow_html=True)
        else:
            rn = ""
            for x in ser:
                mm = f"{x['sek'] // 60}:{x['sek'] % 60:02d}"
                if x["aktiva"]:
                    stat = f'<span class="fk-ser akt" title="Sērija turpinās kopš {pd.Timestamp(x["sakums"]):%d.%m.}">{mm} min</span>'
                    pie = f"aktīva · kopš {pd.Timestamp(x['sakums']):%d.%m.}" if x.get("sakums") else "aktīva"
                else:
                    stat = f'<span class="fk-ser" title="Sērija pārtraukta">{mm} min</span>'
                    pie = f"pārtraukta {pd.Timestamp(x['partraukta']):%d.%m.} · {x['partraukta_brids']}"
                rn += (f'<div class="fk-r"><span class="ks-d">{dt_html(None, x["pedeja_spele"])}</span>'
                       f'<span class="ks-o">{spel_foto_html(x["playerId"], x["komanda"], x["vards"]).replace("ld-foto", "fk-foto")}'
                       f'{e(x["vards"])}<img src="{e(da.logo_url(x["komanda"]))}" alt="" title="{e(da.pilns_nosaukums(x["komanda"]))}"></span>'
                       f'<span class="fk-pie">{e(pie)}</span>{stat}</div>')
            st.markdown(f'<div class="ks">{rn}</div>', unsafe_allow_html=True)

    # --- signāls (agrāk "Izcēlumi"): komandas, kas kādā rādītājā ļoti atšķiras no līgas ---
    izc = fakti.izcelumi(ier)
    st.markdown('<p class="ld-h">Signāls</p>', unsafe_allow_html=True)
    if izc:
        st.markdown('<div class="fk-izc">' + "".join(
            f'<div class="fk-iz {"aug" if x["augstak"] else "zem"}"><img src="{e(da.logo_url(x["komanda"]))}" alt="">'
            f'<div><b>{e(da.pilns_nosaukums(x["komanda"]))}</b><span>{e(x["teksts"])}</span></div></div>' for x in izc) + "</div>",
            unsafe_allow_html=True)
    else:
        st.markdown(f'<div class="fk-liga">Pagaidām neviena komanda būtiski neizceļas. Signālam vajag vismaz {fakti.IZCELUMA_MIN_SP} spēles situācijā '
                    f'un vismaz {int(fakti.IZCELUMA_MIN_STARP * 100)} procentpunktu atšķirību no līgas vidējā.</div>', unsafe_allow_html=True)
    st.download_button("Download data (JSON)", data=js, file_name="nhl_fakti.json", mime="application/json", key="fakti_json")


CB_LAPA = 10        # comebacks sarakstā spēles vienā lapā


def fakti_gala(r, zime="–"):
    """(v1.1.162) Gala rezultāts no komandas skatpunkta: savi–pretinieka (datos "gala" ir mājinieki:viesi)."""
    h_, a_ = str(r["gala"]).split(":")
    return f"{h_}{zime}{a_}" if r["majas"] else f"{a_}{zime}{h_}"


def fakti_rez_kods(r):
    return {"REG": "W", "OT": "OTW", "SO": "SOW"}.get(r["beigas"], "W")
