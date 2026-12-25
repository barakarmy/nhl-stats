# NHL stats – kodols/paligfunkcijas.py: palīgfunkcijas: tabulas (df_html, rtabula), saites, formatēšana.
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

# ============================================================================
# PALĪGFUNKCIJAS
# ============================================================================
def _izv_vertiba(key, opcijas, noklusejums):
    v = st.session_state.get(key)
    return v if v in opcijas else noklusejums


def _izv_set(key, v):
    st.session_state[key] = v


# (v1.1.162) Filtri, kas paliek, kad lietotājs aiziet uz citu lapu (piem., uz spēlētāja lapu) un atgriežas. Streamlit lauka vērtību citādi aizmirst,
# tiklīdz lauks kādā izpildē netiek zīmēts (pogu grupām izvele / sledzis tas nav vajadzīgs). Noklusējumu šiem laukiem liek ar filtra_nokl(),
# nevis parametru value – citādi Streamlit brīdina par divkārt dotu vērtību.
PALIEK_FILTRI = ("sp_kom", "sp_kart", "sp_poz", "vg_kom", "vg_kart", "xg_kom", "kal_dienas", "ti_w", "ti_k", "ti_min")


def filtrus_paturet():
    """Katras izpildes sākumā (kodols/palaisana.py), pirms lapa zīmē savus laukus."""
    for k_ in PALIEK_FILTRI:
        if k_ in st.session_state:
            st.session_state[k_] = st.session_state[k_]


def filtra_nokl(key, v):
    """Filtra sākuma vērtība, kamēr lietotājs pats neko nav izvēlējies; atgriež key: st.toggle("…", key=filtra_nokl("ti_k", True))."""
    if key not in st.session_state:
        st.session_state[key] = v
    return key


def izv_adrese(key, param, slugi):
    """(v1.1.137) Pogu izvēle (izvele / sledzis / _izv_vertiba ar šo key) tiek glabāta arī adresē (?param=slug), lai pēc lapas
    atsvaidzināšanas (F5) vai atverot saiti atvērtos tas pats skats. slugi: {vērtība: slug} (sledzis neitrālajai pogai – None).
    Jāizsauc PIRMS vērtības nolasīšanas (izvele / _izv_vertiba)."""
    inv = {s_: v_ for v_, s_ in slugi.items()}
    q_ = st.query_params.get(param)
    if q_ in inv and st.session_state.get(f"_{key}_qp") != q_:       # adrese mainīta (saite, F5, atpakaļ poga) → tā vērtība
        st.session_state[f"_{key}_qp"] = q_
        st.session_state[key] = inv[q_]
    v_ = st.session_state.get(key)
    if v_ in slugi:
        st.session_state[f"_{key}_qp"] = slugi[v_]
        if st.query_params.get(param) != slugi[v_]:
            st.query_params[param] = slugi[v_]


def adrese_nonemt(*params):
    """(v1.1.137) Noņem adreses parametrus, kas attiecas uz citu skatu (piem., Picks filtrus, kad atvērts skats Games).
    (v1.1.161) Visus vienā reizē – pārlūka vēsturē tas ir viens ieraksts, nevis katram parametram savs."""
    if any(p_ in st.query_params for p_ in params):
        st.query_params.from_dict({k_: st.query_params.get_all(k_) for k_ in list(st.query_params) if k_ not in params})


NAV_MIRKLA = ("lg", "tadd", "tdrop", "tset", "tat", "tkeep", "tned", "pk", "mn", "gs", "ex")       # (v1.1.161) vienreizējie parametri: līgas maiņa, izmēģināmā maiņa (tned – nākamā nedēļa),
#                                                                            (v1.1.169) Pickups sākuma skats (pk) un spēlētājs Trade analyzer (mn), (v1.1.170) Fantasy guide sadaļa (gs), (v1.1.176) parauga komanda (ex)


def nav_mirkla(*atsl):
    """(v1.1.161) Vienreizējie parametri: no saites tajā pašā cilnē (session_state, sk. _mekl_iet) vai no adreses (saite atvērta jaunā cilnē).
    Izņem prasītos un atgriež {atslēga: teksts}. No adreses visus vienreizējos noņem uzreiz – vēsturē nepaliek lieki ieraksti."""
    m = dict(st.session_state.get("_nav_mirkla") or {})
    adr = {k_: str(st.query_params.get(k_) or "") for k_ in NAV_MIRKLA if k_ in st.query_params}
    if adr:
        m.update(adr)
        adrese_nonemt(*adr)
    out = {k_: str(m.pop(k_) or "") for k_ in atsl if k_ in m}
    st.session_state["_nav_mirkla"] = m
    return {k_: v_ for k_, v_ in out.items() if v_}


ETIKETES = {"Izbraukumā": "Viesos",          # redzamie nosaukumi pogām (iekšējā vērtība paliek nemainīta)
            **({k: v for k, v in picks.TIRGU_NOS.items()} if picks is not None else {})}    # Picks tirgu kodi (1x2, ml, tot, pm) → nosaukumi


NEITRALAS_ETIK = {"Visa sezona": "Sezona", "Visi periodi": "Visi"}       # sledzis(): neitrālās pogas redzamais nosaukums


def sledzis(label, opcijas, neitrala, default=None, key=None):
    """
    Pārslēdzēju pogas (kā komandu salīdzinājumā): klikšķis ieslēdz opciju, atkārtots klikšķis uz tās pašas to izslēdz.
    Ja nekas nav ieslēgts, tiek rādīts neitrālais skats (neitrala, piem., "Visas" vai "Visa sezona"); kopš v1.1.60 tas ir pirmā poga.
    """
    opcijas = list(opcijas)
    key = key or "sl_" + "".join(ch if ch.isalnum() else "_" for ch in label)
    if key not in st.session_state or (st.session_state[key] is not None and st.session_state[key] not in opcijas):
        st.session_state[key] = default if default in opcijas else None
    cur = _izv_vertiba(key, opcijas, st.session_state.get(key))
    with st.container(key=f"pg_{key}"):
        if label:
            st.markdown(f'<div class="pg-lab">{_html.escape(label)}</div>', unsafe_allow_html=True)
        with st.container(key=f"pgr_{key}"):
            st.button(NEITRALAS_ETIK.get(neitrala, neitrala), key=f"{key}__0", type="secondary" if cur in opcijas else "primary",
                      on_click=_izv_set, args=(key, None))              # neitrālais skats (kopš v1.1.60 – arī kā poga)
            for o in opcijas:
                st.button(ETIKETES.get(o, str(o)), key=f"{key}__{o}", type="primary" if o == cur else "secondary", on_click=_sl_tog, args=(key, o))
    return cur if cur in opcijas else neitrala


def izvele(label, opcijas, default=None, key=None, etiketes=None):
    """Filtru / kārtošanas pogu grupa (kopš v1.1.58 – segmentu josla, aktīvā izcelta ciānā). Atgriež izvēlēto vērtību.
    etiketes: {vērtība: redzamais nosaukums} – ja pogas nosaukums atšķiras no vērtības (piem., datums)."""
    opcijas = list(opcijas)
    key = key or "izv_" + "".join(ch if ch.isalnum() else "_" for ch in label)
    d = default if default in opcijas else opcijas[0]
    cur = _izv_vertiba(key, opcijas, d)
    with st.container(key=f"pg_{key}"):
        if label:
            st.markdown(f'<div class="pg-lab">{_html.escape(label)}</div>', unsafe_allow_html=True)
        with st.container(key=f"pgr_{key}"):
            for o in opcijas:
                st.button((etiketes or {}).get(o) or ETIKETES.get(o, str(o)), key=f"{key}__{o}", type="primary" if o == cur else "secondary",
                          on_click=_izv_set, args=(key, o))
    return cur


def fmt(x, formats="{:.2f}"):
    return "–" if x is None or pd.isna(x) else formats.format(x)


def komandas_etikete(kods):
    return f"{da.pilns_nosaukums(kods)} ({kods})"


POMOC = {
    # līgas / komandu tabulas
    "Sp.": "Games played",
    "Z": "loss (in regulation)",
    "OTL": "OT loss or SO loss (team gets 1 point)",
    "L": "loss (in regulation)",
    "Punkti": "Standings points: win 2, OT loss / SO loss 1, loss 0",
    "Punkti %": "Share of possible points earned: points / (2 × games)",
    "Vārti/sp": "Average goals scored per game in regulation (excluding overtime and shootouts)",
    "Ielaisti/sp": "Average goals allowed per game in regulation",
    "Starpība": "Goal difference in regulation (scored minus allowed)",
    "Metieni/sp": "Average shots on goal (SOG) per game in regulation (excluding overtime)",
    "Metienu daļa %": "Team's share of shots in regulation: SOG for / (SOG for + SOG against), excluding overtime",
    "PP %": "Power play efficiency in regulation: power-play goals / power-play opportunities, excluding overtime",
    "PK %": "Penalty kill efficiency in regulation: share of penalty kills without a goal allowed, excluding overtime",
    "Noraid./sp": "Average penalties per game (minor penalties in regulation only; double minor = 2; excluding majors, 10-min misconducts and fights)",
    "Forma (5)": "Last 5 games (oldest → newest): W – win (incl. OT / SO), L – loss, O – OT or SO loss. Hover a letter to see the score and opponent",
    "Forma": "Recent games (oldest → newest): W – win (incl. OT / SO), L – loss, O – OT or SO loss. Hover a letter to see the score and opponent",
    "Gūti vārti": "Goals scored in regulation in the selected recent games (total)",
    "Ielaisti vārti": "Goals allowed in regulation in the selected recent games (total)",
    # periodi
    "Gūti": "Goals scored in this period (total)",
    "Ielaisti": "Goals allowed in this period (total)",
    # over / under, vairākums, noraidījumi
    "Over %": "Share of games (%) where the combined goals of both teams in regulation exceeded the selected line",
    "Under %": "Share of games (%) where the combined goals of both teams in regulation were below the selected line",
    "Vid. vārti spēlē": "Average combined goals of both teams per game in regulation",
    "PP vārti": "Power-play goals in regulation (excluding overtime)",
    "PP iespējas": "Power-play opportunities in regulation (times the team played with the man advantage), excluding overtime",
    "PP metieni": "Power-play shots on goal in regulation (excluding overtime)",
    "Ielaisti PP": "Goals allowed to the opponent's power play in regulation",
    "Izcīnīti − saņemti": "Penalties drawn minus penalties taken per game; positive = the team draws more than it takes",
    # komandas lapa
    "Metieni": "Shots on goal for the whole game (incl. overtime, for information only): team–opponent",
    "Noraidījumi": "Team penalties per game (minor penalties in regulation only; double minor = 2; excluding majors, 10-min misconducts and fights)",
    "PIM min": "Minor penalty minutes per game (in regulation; excluding majors, 10-min misconducts and fights)",
    "Mājās": "Goal difference in this period in home games",
    "Viesos": "Goal difference in this period in away games",
    "Pēdējās 10": "Goal difference in this period in the last 10 games",
    # ceļojums un atpūta
    # karstie spēlētāji
    "Statuss": "🔥🔥 = very hot (index ≥ 3), 🔥 = hot (index ≥ 2)",
    "Sp. logā": "Games in the selected window (last N games; if the player has played fewer, all of his games)",
    "Sērija": "Consecutive games (counting from the most recent) in which the player recorded at least one of the selected stat",
    "Sezona īsumā": "Season summary: games, goals (G), assists (A), points (P), shots on goal",
    "Kāpēc karsts": "Automatic short explanation: output in the window, streak, shots and shooting %, ice time",
    # kalendārs
    "Laiks (Rīga)": "Game start time in Riga time. Tap the time (⇄) to compare the two teams",
    "Galvenie tiesneši": "Referees assigned to the game (the NHL announces them a few hours before the game)",
    # tiesneši
    "Spēles šosezon": "Games the referee has worked this season",
    "Kombinētais": "Combined rating: 60% previous seasons (DB) + 40% this season (weights can be changed in the settings); each part is pulled toward the league average when there are few games",
    "Pret līgu": "Combined rating minus the combined league average; positive = the referee calls more than average",
    "Mājas komanda": "Combined penalties per game for the home team",
    "Viesu komanda": "Combined penalties per game for the away team",
    "Noraid. mājas": "Home team penalties in the game",
    "Noraid. viesi": "Away team penalties in the game",
    "Kopā": "Penalties of both teams combined in regulation",
    # spēles detaļas
    "Per.": "Period (OT = overtime, SO = shootout)",
    "Laiks": "Time in the period when the goal was scored",
    "Piespēles": "Assisted by",
    "Situācija": "EV = even strength, PP = power play, SH = shorthanded",
    "Rez. pēc vārtiem": "Score after this goal (away–home)",
    "G": "Vārti",
    "A": "Piespēles",
    "P": "Points (goals + assists)",
    "TOI spēlē": "Time on ice in this game (mm:ss)",
    "Atvairīti": "Shots saved",
    "Metieni pret": "Shots against the goalie in this game",
    "SV %": "Save percentage: saves / shots against",
    "Iznākums": "W = win, L = loss, O = OT loss / SO loss",
    # spēlētāju tabulas (kolonnu nosaukumi no datu moduļa)
    "Poz": "Position: C center, L/R wings, D defenseman",
    "GP": "Games played",
    "PM": "Plus/minus: team goals for minus goals against while the player was on the ice at even strength",
    "PIM": "Sodu minūtes",
    "SOG": "Metieni vārtos",
    "HIT": "Hits on opponents",
    "BLK": "Opponent shots blocked",
    "PPG": "Power-play goals",
    "TOI": "Average time on ice per game (minutes)",
    "TOI_kopa": "Total time on ice (minutes)",
    "P_sp": "Points per game",
    "GS": "Games started",
    "W": "win (incl. OT win and SO win)",
    "SA": "Shots against the goalie",
    "SV": "Shots saved",
    "GA": "Goals allowed",
    "SVpct": "Save percentage: saves / shots against",
    "GAA": "Average goals allowed per 60 minutes",
}


def palidziba(label):
    """Paskaidrojums kolonnas virsrakstam (parādās, uzbraucot ar peli)."""
    if label in POMOC:
        return POMOC[label]
    for tips, apraksts in (("Over", "lielāka"), ("Under", "mazāka")):
        if str(label).startswith(tips + " "):
            return f"Spēles, kurās abu komandu vārtu summa pamatlaikā bija {apraksts} par {str(label)[len(tips) + 1:]}"
    return None


def cfg_ar_help(kolonnas, config=None, paskaidr=None):
    """column_config visām kolonnām ar paskaidrojumiem (help), saglabājot jau norādīto formatējumu.
    paskaidr: konkrētas tabulas paskaidrojumi, kas aizstāj vispārīgos (piem., periodu lapām)."""
    config = config or {}
    paskaidr = paskaidr or {}
    out = {}
    for k in kolonnas:
        h = paskaidr.get(k) or palidziba(k)
        spec = config.get(k)
        if spec is None:
            if h and k not in config:
                out[k] = st.column_config.Column(k, help=h)
        elif h:
            out[k] = {**spec, "help": h}
        else:
            out[k] = spec
    for k, v in config.items():        # arī kolonnas, kas paslēptas (None) vai nav tabulā
        out.setdefault(k, v)
    return out


def rtabula_html(df, column_config=None, paskaidr=None):
    """Tabula kā HTML virkne (bez kārtošanas), ievietošanai citā HTML (piem., spēles detaļās)."""
    return df_html(df, config=cfg_ar_help(list(df.columns), column_config, paskaidr), kartot=False, atgriezt=True)


def rtabula_bez_kartosanas(df, column_config=None, paskaidr=None, **kw):
    """Tabula bez kārtošanas izvēlnes (spēļu protokoli Rezultātos)."""
    kw["kartot"] = False
    rtabula(df, column_config=column_config, paskaidr=paskaidr, **kw)


def rtabula(df, column_config=None, paskaidr=None, **kw):
    """Tabula (caurspīdīga HTML) ar paskaidrojumiem kolonnu virsrakstos. Citi Streamlit st.dataframe parametri (width, height) netiek lietoti."""
    df_html(df, config=cfg_ar_help(list(df.columns), column_config, paskaidr),
            indekss=(kw.get("hide_index") is False and not isinstance(df.index, pd.RangeIndex)), kartot=kw.get("kartot", True))


def tabula(res, kolonnas, sort_col, ascending=False, config=None, grafiks=False, paskaidr=None, burbuli=None, formati=None, prog=None, numurs_no=1,
           vienadiem=None):
    """Komandu rangu tabula ar logotipiem. res: DataFrame ar indeksu 'komanda'; kolonnas: {iekšējais: virsraksts}.
    sort_col / ascending: noklusējuma secība – viena kolonna vai saraksts (piem., ["PTS", "W"] un [False, False]); vienādām vērtībām
    secību nosaka nākamās kolonnas, pēc tām – komandas kods.
    vienadiem: {iekšējā kolonna: [(cita kolonna, tajā pašā virzienā?)]} – kā sakārtot vienādās vērtības, kad lietotājs izvēlnē "Kārtot"
    izvēlas šo kolonnu (piem., Over vienādiem – vairāk vidēji vārtu augstāk, Under vienādiem – mazāk). Teksta kolonnām (piem., "3-1")
    kārto tikai pēc šīm kolonnām.
    burbuli: {komanda: HTML} spēļu saraksts burbulī uz kolonnas "Sp."; formati/prog: {iekšējais: formāts / (min, max)}. (Grafiki lietotnē vairs netiek rādīti.)"""
    if res is None or res.empty:
        st.info("No data for this view.")
        return
    sk = list(sort_col) if isinstance(sort_col, (list, tuple)) else [sort_col]
    asc = list(ascending) if isinstance(ascending, (list, tuple)) else [ascending] * len(sk)
    t = res.sort_index().sort_values(sk, ascending=asc, kind="stable").reset_index()
    bur = [burbuli.get(k) for k in t["komanda"]] if burbuli else None
    sek, sek_dati = None, None
    if vienadiem:
        sek = {kolonnas[k]: v for k, v in vienadiem.items() if k in kolonnas}
        kol_ = sorted({c for v in vienadiem.values() for c, _ in v if c in t.columns})
        sek_dati = t[kol_].reset_index(drop=True) if kol_ else None
    t.insert(0, "Komanda", [komandas_suna(k) for k in t["komanda"]])           # logo + nosaukums; klikšķis atver komandas statistiku
    t.insert(0, "#", range(numurs_no, numurs_no + len(t)))
    t = t[["#", "Komanda"] + list(kolonnas)].rename(columns=kolonnas)
    cfg = {"#": st.column_config.NumberColumn("#", width="small")}
    cfg.update(config or {})
    fm = {kolonnas[k]: v for k, v in (formati or {}).items() if k in kolonnas}
    pg = {kolonnas[k]: v for k, v in (prog or {}).items() if k in kolonnas}
    df_html(t, config=cfg_ar_help(list(t.columns), cfg, paskaidr), formati=fm, prog=pg, burbuli=bur, bur_kol=kolonnas.get("GP"),
            numurs_no=numurs_no, vienadiem=sek, vienadiem_dati=sek_dati, pielip_kol=2)
