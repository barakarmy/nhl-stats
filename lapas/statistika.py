# NHL stats – lapas/statistika.py: lapas Periods, Form & goals, Over / Under, Power play, Penalties.
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

# ============================================================================
# LAPAS: PERIODI
# ============================================================================
def iekseja_saite(cels, **param):
    """Saite uz citu lietotnes sadaļu ar parametriem un īslaicīgu parakstu (jaunā cilnē nav jāievada parole)."""
    from urllib.parse import urlencode
    zet = saites_zetons()
    if zet:
        param["t"] = zet
    return f"/{cels}" + (f"?{urlencode(param)}" if param else "")


class HtmlSuna(str):
    """Gatavs HTML tabulas šūnai (df_html to neaizvieto ar escape)."""


HTML_ZIME = '<span class="fb">'      # pandas 3 pārvērš str apakšklases par parastu str, tāpēc HTML šūnas atpazīst arī pēc sākuma


def ir_html_suna(v):
    return isinstance(v, HtmlSuna) or (isinstance(v, str) and (v.startswith(HTML_ZIME) or v.startswith('<span class="fb ')))


def forma_bumbas(df, n=5):
    """
    Pēdējo n spēļu forma (vecākā → jaunākā; kopš v1.1.60 – burti kā maketā): W zaļš = win (arī OT / SO), L sarkans = loss,
    O dzeltens = OT loss / SO loss. Uzvedot (vai pieskaroties) burtam: datums, pretinieks, rezultāts un iznākums.
    """
    e = _html.escape
    sak = dict(zip(RAW["game_id"], RAW["sakums_lv"])) if "sakums_lv" in RAW.columns else {}
    out = {}
    for kom, g in df.sort_values(["datums", "game_id"]).groupby("komanda"):
        bumbas = ""
        for r in g.tail(n).itertuples():
            ot = str(r.beigas).upper() in ("OT", "SO")
            kl = "w" if r.rez == "W" else ("o" if r.rez == "OTL" or ot else "l")
            bg = da.beigu_etikete(r.beigas)
            s_ = sak.get(r.game_id)
            dat = f"{s_:%d.%m}" if s_ is not None and pd.notna(s_) else f"{pd.Timestamp(r.datums):%d.%m}"
            iz = REZ_NOZIME.get(rez_kods(r.rez, r.beigas), "")
            tip = f"{dat} · {'vs' if r.majas == 1 else '@'} {da.pilns_nosaukums(r.pretinieks)} {int(r.g_tot)}:{int(r.z_tot)}{(' ' + bg) if bg else ''} · {iz}"
            bumbas += f'<b class="f5 {kl}" data-tip="{e(tip)}" tabindex="0">{kl.upper()}</b>'
        out[kom] = HtmlSuna(f'<span class="fb f5r">{bumbas}</span>')
    return pd.Series(out)


def speles_saite(game_id):
    """Saite uz šīs spēles protokolu lietotnes sadaļā Rezultāti (atveras jaunā cilnē; saitē ir īslaicīgs paraksts, lai nebūtu jāievada parole)."""
    zet = saites_zetons()
    return f"/results?spele={int(game_id)}" + (f"&t={zet}" if zet else "")


def burbula_html(virsraksts, ieraksti):
    """Burbuļa saturs: virsraksts + rindas. ieraksti: [{'teksts', 'saite' (rezultāts), 'url', 'piez'}]."""
    e = _html.escape
    rindas = ""
    for it in ieraksti:
        if it.get("url"):
            saite = f' – <a href="{e(it["url"])}" target="_blank" rel="noopener noreferrer">{e(it["saite"])}</a>'
        else:
            saite = f' – {e(it["saite"])}' if it.get("saite") else ""
        piez = f' <span class="bpiez">{e(it["piez"])}</span>' if it.get("piez") else ""
        rindas += f'<span class="bl">{e(it["teksts"])}{saite}{piez}</span>'
    return f'<span class="bt">{e(virsraksts)}</span>{rindas}'


def spelu_burbuli(scope, n, rez_fn, virsraksts, komandas):
    """
    Katrai komandai burbulis ar pēdējām n spēlēm (jaunākā pirmā): 'vs Pretinieks – (komandas vārti:pretinieka vārti)', rezultāts ir
    pasvītrota saite uz spēles protokolu jaunā cilnē. rez_fn(rinda) atgriež (komandas, pretinieka) skaitļus.
    """
    sub_ = da.filtret(DF, scope, n).sort_values(["komanda", "datums", "game_id"], ascending=[True, False, False])
    out = {}
    for kods, g in sub_.groupby("komanda"):
        if kods not in komandas:
            continue
        ier = []
        for r in g.itertuples():
            x, y = rez_fn(r)
            ier.append({"teksts": f"vs {da.pilns_nosaukums(r.pretinieks)}", "saite": f"({fmt(x, '{:.0f}')}:{fmt(y, '{:.0f}')})",
                        "url": speles_saite(r.game_id)})
        out[kods] = burbula_html(virsraksts, ier)
    return out


def vietas_teksts(scope):
    return {"Mājās": " · mājās", "Izbraukumā": " · viesos"}.get(scope, "")


def _tips(spec):
    """(vārdnīca, type_config, tips) no Streamlit column_config objekta (der gan jaunajam, gan vecajam formātam): 'image', 'progress', 'number', 'text'..."""
    d = spec if isinstance(spec, dict) else {}
    tc = d.get("type_config") or {}
    return d, tc, str(tc.get("type") or d.get("type") or "").lower().replace("column", "")


def _fmt_v(v, f=None):
    """Vērtība tekstā. f: '{:.2f}' vai printf stils '%.2f' (kā Streamlit column_config). Bez formāta: veseli skaitļi bez komata, citādi līdz 2 zīmēm bez liekām nullēm."""
    if v is None or (not isinstance(v, (str, bool)) and pd.isna(v)):
        return "–"
    if f:
        try:
            return f.format(v) if "{" in f else (f % v)
        except Exception:
            pass
    if isinstance(v, (int, np.integer)):
        return str(int(v))
    if isinstance(v, (float, np.floating)):
        return f"{v:.2f}".rstrip("0").rstrip(".")
    return str(v)


_TABULU_SKAITS = [0]          # tabulu numurs šajā izpildē (stabila atslēga katras tabulas kārtošanas izvēlei)
_TB_KONT = [0]                # kompakto tabulu (ar procentu joslām) konteineru numurs šajā izpildē
PB_KRASU_PASK = ("Krāsa – vieta šajā tabulā: zaļa – labākā ceturtdaļa, zila – virs vidējā, dzeltena – zem vidējā, "
                 "sarkana – sliktākā ceturtdaļa.")


def _pb_limenis(v, sliekšņi):
    """Procentu joslas krāsa (A + B): k3 zaļa – labākā ceturtdaļa tabulā, k2 zila, k1 dzeltena, k0 sarkana."""
    if v is None or pd.isna(v) or sliekšņi is None:
        return "k2"
    q75, q50, q25 = sliekšņi
    return "k3" if v >= q75 else ("k2" if v >= q50 else ("k1" if v >= q25 else "k0"))


def _tk_set(key, k, dilst, atslegt=False):
    st.session_state[key] = None if (k is None or atslegt) else (k, dilst)


def _kartosanas_izvele(key, opcijas, izv):
    """Moderna kārtošanas izvēlne virs tabulas: neliela tumša poga "⇅ Kārtot: Kolonna ↓", kas atver izvēlni ar kolonnām un virzienu."""
    k0, d0 = izv if izv else (None, True)
    etik = f"⇅  {opcijas[k0]}  {'↓' if d0 else '↑'}" if k0 in opcijas else "⇅  Sort"
    with st.container(key=f"tbs_{key}"):
        try:
            pop = st.popover(etik)
        except Exception:
            return
        with pop:
            with st.container(key=f"tbm_{key}"):
                st.markdown('<div class="tbm-lab">Kārtot pēc</div>', unsafe_allow_html=True)
                with st.container(key=f"tbmk_{key}"):
                    for i, (k, lbl) in enumerate(opcijas.items()):
                        st.button(lbl, key=f"{key}__k{i}", type="primary" if k == k0 else "secondary", on_click=_tk_set,
                                  args=(key, k, d0, k == k0))              # atkārtots klikšķis uz aktīvās kolonnas – atpakaļ uz noklusējumu
                st.markdown('<div class="tbm-lab">Secība</div>', unsafe_allow_html=True)
                with st.container(key=f"tbmd_{key}"):
                    st.button("↓ Highest first", key=f"{key}__dl", type="primary" if (k0 and d0) else "secondary", on_click=_tk_set, args=(key, k0 or next(iter(opcijas)), True))
                    st.button("↑ Lowest first", key=f"{key}__dm", type="primary" if (k0 and not d0) else "secondary", on_click=_tk_set, args=(key, k0 or next(iter(opcijas)), False))
                    if k0:
                        st.button("✕ Default", key=f"{key}__dr", on_click=_tk_set, args=(key, None, True))


def df_html(df, config=None, formati=None, prog=None, paskaidr=None, logo_kol=(), burbuli=None, bur_kol=None, platas=(), indekss=False, kartot=True,
            atgriezt=False, logo_saites=None, numurs_no=1, vienadiem=None, vienadiem_dati=None, kart_papildus=None, kart_bez=(),
            pielip_kol=None, kart_vieta=None, rindu_detalas=None):
    """
    Visas lietotnes tabulas: DataFrame kā caurspīdīga HTML tabula ar paskaidrojumiem virsrakstos (uzvedot peli).
    config: Streamlit column_config (None = kolonna paslēpta; image = logotips; progress = josla; format = skaitļa formāts; width='large' = plata teksta kolonna);
    formati/prog/logo_kol/platas: tas pats tieši; burbuli: saraksts (pa vienam katrai rindai) ar HTML burbuli kolonnai bur_kol (spēļu saraksts uz "Sp.").
    vienadiem: {kolonnas virsraksts: [(atslēga, tajā pašā virzienā?)]} – vienādu vērtību secība, kārtojot pēc šīs kolonnas; atslēgas ņem no
    vienadiem_dati (DataFrame ar tādu pašu rindu secību kā df). Bez tā vienādās vērtības paliek noklusējuma secībā (stabila kārtošana).
    kart_papildus: {kolonna: nosaukums} – papildu kārtošanas izvēles (kolonnai jābūt df, to var paslēpt ar config None), izvēlnē pirmās;
    kart_bez: kolonnas, kuras izvēlnē nerāda.
    pielip_kol: cik pirmās kolonnas pielīp, ritinot pa labi (noklusējums: "#" + logo = 2, citādi 1).
    kart_vieta: konteiners, kurā likt pogu "Kārtot" (piem., kartītes galvā blakus filtriem); citādi – virs tabulas.
    rindu_detalas: HTML katrai rindai – paslēpta detaļu rinda zem tās; klikšķis / pieskāriens rindai to atver (kopš v1.1.62).
    """
    if df is None or df.empty:
        if atgriezt:
            return ""
        st.info("No data for this view.")
        return
    e = _html.escape
    config, formati, prog, paskaidr = config or {}, formati or {}, prog or {}, paskaidr or {}
    if atgriezt:
        kartot = False
    if indekss:
        df = df.reset_index()
    df = df.reset_index(drop=True)
    kol = []
    for k in df.columns:
        spec = config.get(k, False)
        if spec is None:                                   # paslēpta kolonna
            continue
        d, tc, t = _tips(None if spec is False else spec)
        label = k if d.get("label") is None else d.get("label")
        nonnull = df[k].dropna()
        teksts = (not nonnull.empty) and isinstance(nonnull.iloc[0], str)
        kol.append({"k": k, "label": label, "logo": k in logo_kol or t == "image", "prog": prog.get(k) or ((tc.get("min_value", d.get("min_value", 0)), tc.get("max_value", d.get("max_value", 100))) if t == "progress" else None),
                    "fmt": formati.get(k) or tc.get("format") or d.get("format"), "wide": k in platas or d.get("width") == "large",
                    "help": d.get("help") or paskaidr.get(k) or palidziba(k), "teksts": teksts})
    # tabulas ar procentu joslām ir kompaktas: platums pēc satura, "Kārtot" poga – pie tabulas labās malas (kopīgs konteiners)
    kompakta = any(c["prog"] is not None for c in kol)
    konteiners = None
    if kompakta and not atgriezt:
        _TB_KONT[0] += 1
        konteiners = st.container(key=f"tbc_{_TB_KONT[0]}")
    for c in kol:                                          # paskaidrojumā – ko nozīmē joslas krāsa
        if c["prog"] is not None and c["help"]:
            c["help"] = T(c["help"]) + " " + T(PB_KRASU_PASK)
    # kārtošanas izvēlne (tabulām ar vismaz 4 rindām); izvēle tiek saglabāta sesijā katrai tabulai atsevišķi
    if kartot and len(df) >= 4:
        _TABULU_SKAITS[0] += 1
        key = f"tbk{_TABULU_SKAITS[0]}_{zlib.crc32('|'.join(map(str, df.columns)).encode()) % 100000}"
        kp = {k_: str(l_) for k_, l_ in (kart_papildus or {}).items() if k_ in df.columns}
        kp_lbl = {l_: k_ for k_, l_ in kp.items()}
        redz = {str(c["label"]) for c in kol}
        opcijas = {k_: l_ for k_, l_ in kp.items() if l_ not in redz}         # bez atbilstošas redzamās kolonnas – izvēlnes sākumā
        for c in kol:                                                          # pārējās – tabulas kolonnu secībā
            lbl_ = str(c["label"])
            if lbl_ in kp_lbl:
                opcijas[kp_lbl[lbl_]] = lbl_
            elif (not c["logo"] and lbl_ not in ("#", "") and not c["wide"] and c["k"] not in kart_bez
                  and not (len(df) and ir_html_suna(df[c["k"]].iloc[0]))):
                opcijas[c["k"]] = lbl_
        izv = st.session_state.get(key)
        if izv and izv[0] not in opcijas:
            izv = None
        if len(opcijas) >= 2:
            if kart_vieta is not None:
                with kart_vieta:
                    _kartosanas_izvele(key, opcijas, izv)
            elif konteiners is not None:
                with konteiners:
                    _kartosanas_izvele(key, opcijas, izv)
            else:
                _kartosanas_izvele(key, opcijas, izv)
        if izv:
            k, dilst = izv
            s = df[k]
            sek = [(c_, v_) for c_, v_ in (vienadiem or {}).get(k, []) if vienadiem_dati is not None and c_ in vienadiem_dati.columns]
            atsl, virz = pd.DataFrame(index=df.index), []
            if pd.api.types.is_numeric_dtype(s):
                atsl["_0"] = pd.to_numeric(s, errors="coerce")
                virz.append(not dilst)
            elif not sek:                                      # teksts (piem., "3-1") bez skaitliskām atslēgām – alfabētiski
                atsl["_0"] = s.astype(str).str.lower()
                virz.append(not dilst)
            for j_, (c_, vienads) in enumerate(sek):
                atsl[f"_{j_ + 1}"] = pd.to_numeric(vienadiem_dati[c_], errors="coerce").to_numpy()
                virz.append((not dilst) if vienads else dilst)
            seciba = atsl.sort_values(list(atsl.columns), ascending=virz, na_position="last", kind="stable").index
            df = df.loc[seciba].reset_index(drop=True)
            if burbuli is not None:
                burbuli = [burbuli[i] for i in seciba]
            if logo_saites is not None:
                logo_saites = [logo_saites[i] for i in seciba]
            if rindu_detalas is not None:
                rindu_detalas = [rindu_detalas[i] for i in seciba]
            if "#" in df.columns:
                df["#"] = range(numurs_no, numurs_no + len(df))
    # pielīpošās pirmās kolonnas (redzams, kurai komandai / spēlētājam pieder cipari, ritinot pa labi): "#" + logo vai pirmā kolonna
    pielip = pielip_kol or (2 if (len(kol) > 1 and str(kol[0]["label"]) == "#" and kol[1]["logo"]) else 1)
    for n_, c in enumerate(kol):
        c["pl"] = f" c{n_}" if n_ < pielip else ""
    galva = ""
    for c in kol:
        sad = f'<span class="tbh" tabindex="0">{e(str(c["label"]))}<span class="bubble">{e(c["help"])}</span></span>' if c["help"] and c["label"] != "" else e(str(c["label"]))
        galva += f'<th class="{("l" if (c["teksts"] and not c["logo"]) else "") + c["pl"]}">{sad}</th>'
    sliek = {}                                             # procentu joslu krāsu sliekšņi (kvartiles šajā tabulā)
    for c in kol:
        if c["prog"] is not None:
            x_ = pd.to_numeric(df[c["k"]], errors="coerce").dropna()
            sliek[c["k"]] = (x_.quantile(.75), x_.quantile(.5), x_.quantile(.25)) if len(x_) >= 4 and x_.nunique() > 1 else None
    rindas = ""
    for i, (_, r) in enumerate(df.iterrows()):
        rinda = ""
        for c in kol:
            v, k = r[c["k"]], c["k"]
            ns = len(rinda)
            if c["logo"]:
                img_ = f'<img class="tb-logo" width="38" height="38" src="{e(str(v))}" alt="">' if isinstance(v, str) and v else ""
                if img_ and logo_saites is not None and logo_saites[i]:
                    img_ = f'<a class="tb-logo-a" href="{e(logo_saites[i])}" target="_blank" rel="noopener" title="Atvērt komandas statistiku">{img_}</a>'
                rinda += f'<td class="lg">{img_}</td>'
            elif k == bur_kol and burbuli is not None and burbuli[i]:
                rinda += f'<td class="tbsp" tabindex="0"><span class="spw">{_fmt_v(v, "{:.0f}")}<span class="bubble">{burbuli[i]}</span></span></td>'
            elif c["prog"] is not None:
                lo, hi = c["prog"]
                platums = 0 if pd.isna(v) else max(0, min(100, (v - lo) / (hi - lo) * 100))
                txt_ = _fmt_v(v, c["fmt"]) + ("%" if "%" in str(c["label"]) and not pd.isna(v) else "")
                rinda += (f'<td><div class="pb2 {_pb_limenis(v, sliek.get(k))}"><b>{txt_}</b>'
                          f'<span class="tr"><i style="width:{platums:.0f}%"></i></span></div></td>')
            elif ir_html_suna(v):
                rinda += f'<td class="l">{v}</td>'
            elif isinstance(v, bool):
                rinda += f'<td class="l">{"✓" if v else ""}</td>'
            elif isinstance(v, (pd.Timestamp, datetime.date)):
                rinda += f'<td class="l">{v:%d.%m.%Y}</td>'
            elif isinstance(v, str):
                rinda += f'<td class="{"w" if c["wide"] else "l"}">{e(v)}</td>'
            elif isinstance(v, (int, float, np.integer, np.floating)) or v is None:
                rinda += (f'<td class="rk">' if str(c["label"]) == "#" else "<td>") + f'{_fmt_v(v, c["fmt"])}</td>'
            else:
                rinda += f'<td class="l">{e(str(v))}</td>'
            if c["pl"]:                                       # pielīpošā kolonna: klase pirmajā <td>
                sun = rinda[ns:]
                sun = sun.replace('<td class="', f'<td class="{c["pl"].strip()} ', 1) if sun.startswith('<td class="') else sun.replace("<td", f'<td class="{c["pl"].strip()}"', 1)
                rinda = rinda[:ns] + sun
        rindas += f"<tr>{rinda}</tr>"
        if rindu_detalas is not None:
            rindas += f'<tr class="tb-det"><td colspan="{len(kol)}"><div class="tbd">{rindu_detalas[i]}</div></td></tr>'
    garsa = " garsa" if len(df) > 12 else ""
    html_ = (f'<div class="tb-wrap{garsa}"><table class="tb{" kompakta" if kompakta else ""}{" tb-izv" if rindu_detalas is not None else ""}">'
             f'<thead><tr>{galva}</tr></thead>'
             f'<tbody>{rindas}</tbody></table></div>')
    if atgriezt:
        return html_
    if konteiners is not None:
        with konteiners:
            st.markdown(html_, unsafe_allow_html=True)
    else:
        st.markdown(html_, unsafe_allow_html=True)


def lapa_periodi():
    lapas_virsraksts("periods")
    augsa = st.container()
    with st.container(key="frinda_per"):
        p = int(izvele("Hockey period", ["1. periods", "2. periods", "3. periods"], key="per_p")[0])
        scope = sledzis("Spēles", ["Mājās", "Izbraukumā"], "Visas", key="per_scope")
        logs = sledzis("Period", ["Pēdējās 5", "Pēdējās 10"], "Visa sezona", key="per_logs")
    kolonna = ["Starpiba", "G"]                            # noklusējuma secība (vienādai starpībai – vairāk gūto); citu – tabulas izvēlnē "Kārtot"
    kartes_p = []
    for pp in (1, 2, 3):                                   # labākās komandas katrā periodā pēc vidēji gūtajiem vārtiem
        tp_ = da.periodu_tabula(DF, pp, scope, LOGI[logs])
        kartes_p.append(kom_kartes(tp_, "G_sp", f"{pp}. periods – vidēji gūti", lambda v: _sk(v, 2), seciba=[("Starpiba", True)]))
    kp_ = da.kopsavilkums(DF, scope, LOGI[logs])
    kartes_p.append(kom_kartes(kp_, "G_sp", "Regulation total – average scored", lambda v: _sk(v, 2), seciba=[("Starpiba", True)]))
    with augsa:
        st.markdown('<p class="ld-h">Topi</p>' + top_kartes_html(kartes_p), unsafe_allow_html=True)
    res = da.periodu_tabula(DF, p, scope, LOGI[logs])
    pask = {
        "Gūti": f"{p}. periodā gūtie vārti (kopā izvēlētajās spēlēs)",
        "Ielaisti": f"{p}. periodā ielaistie vārti (kopā izvēlētajās spēlēs)",
        "Starpība": f"Gūto un ielaisto vārtu starpība {p}. periodā (kopā izvēlētajās spēlēs)",
        "Gūti/v.": f"Vidēji gūtie vārti {p}. periodā vienā spēlē",
        "Ielaisti/v.": f"Vidēji ielaistie vārti {p}. periodā vienā spēlē",
        "Metieni/v.": f"Vidēji metieni vārtos {p}. periodā vienā spēlē",
        "Metieni pret/v.": f"Pretinieka vidējie metieni vārtos pret šo komandu {p}. periodā vienā spēlē",
    }
    n_ = LOGI[logs]
    burbuli = None
    if n_ in (5, 10) and not res.empty:        # "Visa sezona": spēļu saraksta burbuļus nerāda
        burbuli = spelu_burbuli(scope, n_, lambda r: (getattr(r, f"g_p{p}"), getattr(r, f"z_p{p}")),
                                f"{p}. periods · pēdējās {n_} spēles{vietas_teksts(scope)} (komanda:pretinieks)", set(res.index))
    tabula(res, {"G": "Gūti", "Z": "Ielaisti", "Starpiba": "Starpība",
                 "G_sp": "Gūti/v.", "Z_sp": "Ielaisti/v.", "SOG_sp": "Metieni/v.", "SA_sp": "Metieni pret/v."},
           sort_col=kolonna, paskaidr=pask, burbuli=burbuli,
           vienadiem={"Starpiba": [("G", True)], "G": [("Starpiba", True)], "Z": [("Starpiba", False)], "G_sp": [("Starpiba", True)],
                      "Z_sp": [("Starpiba", False)], "SOG_sp": [("G_sp", True)], "SA_sp": [("Z_sp", True)]},
           formati={"G_sp": "{:.2f}", "Z_sp": "{:.2f}", "SOG_sp": "{:.1f}", "SA_sp": "{:.1f}"},
           config={"Gūti/v.": st.column_config.NumberColumn(format="%.2f"),
                   "Ielaisti/v.": st.column_config.NumberColumn(format="%.2f"),
                   "Metieni/v.": st.column_config.NumberColumn(format="%.1f"),
                   "Metieni pret/v.": st.column_config.NumberColumn(format="%.1f")})


# ============================================================================
# LAPA: FORMA UN VĀRTI
# ============================================================================
def lapa_forma():
    lapas_virsraksts("form")
    with st.container(key="frinda_fm"):
        n = int(izvele("Pēdējās spēles", ["5", "10"], key="fm_n"))

    res = da.kopsavilkums(DF, "Visas", n)
    res["Forma"] = forma_bumbas(DF, n)
    kol, asc = ["PTS", "W", "Starpiba", "G"], False       # noklusējums: punkti (vienādiem – uzvaras, starpība, gūtie); citu – izvēlnē "Kārtot"
    burbuli = spelu_burbuli("Visas", n, lambda r: (r.g_reg, r.z_reg), f"Pēdējās {n} spēles · pamatlaika vārti (komanda:pretinieks)", set(res.index))
    tabula(res, {"W": "W", "L": "L", "OTL": "OTL", "PTS": "Punkti",
                 "G": "Gūti vārti", "Z": "Ielaisti vārti", "Starpiba": "Starpība", "Forma": "Forma"},
           sort_col=kol, ascending=asc, burbuli=burbuli,
           vienadiem={"PTS": [("W", True), ("Starpiba", True), ("G", True)], "W": [("PTS", True), ("Starpiba", True)],
                      "L": [("PTS", False)], "OTL": [("PTS", False)], "G": [("Starpiba", True)], "Z": [("Starpiba", False)],
                      "Starpiba": [("G", True)]})


# ============================================================================
# LAPA: OVER / UNDER
# ============================================================================
def lapa_over_under():
    lapas_virsraksts("over-under")
    with st.container(key="frinda_ou"):
        linija = float(izvele("Line", ["5.5", "6.5", "7.5"], default="6.5", key="ou_l"))
        scope = sledzis("Spēles", ["Mājās", "Izbraukumā"], "Visas", key="ou_s")
        logs = sledzis("Period", ["Pēdējās 5", "Pēdējās 10"], "Visa sezona", default="Pēdējās 10", key="ou_n")
    res = da.over_under(DF, linija, scope, LOGI[logs])
    kol = ["Over_pct", "Over", "Vid_kopa"]                 # noklusējums: Over % (vienādiem – vairāk vidēji vārtu spēlē augstāk); citu – izvēlnē "Kārtot"
    n_ = LOGI[logs]
    burbuli = None
    if n_ in (5, 10) and not res.empty:
        burbuli = spelu_burbuli(scope, n_, lambda r: (r.g_reg, r.z_reg),
                                f"Pēdējās {n_} spēles{vietas_teksts(scope)} · pamatlaika vārti (komanda:pretinieks)", set(res.index))
    tabula(res, {"Over": f"Over {linija}", "Over_pct": "Over %",
                 "Under": f"Under {linija}", "Under_pct": "Under %", "Vid_kopa": "Vid. vārti spēlē"},
           sort_col=kol, burbuli=burbuli, formati={"Vid_kopa": "{:.2f}"}, prog={"Over_pct": (0, 100), "Under_pct": (0, 100)},
           vienadiem={"Over": [("Over_pct", True), ("Vid_kopa", True)], "Over_pct": [("Over", True), ("Vid_kopa", True)],
                      "Under": [("Under_pct", True), ("Vid_kopa", False)], "Under_pct": [("Under", True), ("Vid_kopa", False)],
                      "Vid_kopa": [("Over_pct", True)]},
           config={"Over %": st.column_config.ProgressColumn("Over %", min_value=0, max_value=100, format="%.0f"),
                   "Under %": st.column_config.ProgressColumn("Under %", min_value=0, max_value=100, format="%.0f"),
                   "Vid. vārti spēlē": st.column_config.NumberColumn(format="%.2f")})


# ============================================================================
# LAPA: POWERPLAY
# ============================================================================
def lapa_powerplay():
    lapas_virsraksts("powerplay")
    augsa = st.container()
    with st.container(key="frinda_pp"):
        scope = sledzis("Spēles", ["Mājās", "Izbraukumā"], "Visas", key="pp_s")
        logs = sledzis("Period", ["Pēdējās 5", "Pēdējās 10"], "Visa sezona", key="pp_n")
    kol = ["PP_pct", "PPG"]                                # noklusējums: PP % (vienādiem – vairāk vārtu); citu secību – izvēlnē "Kārtot"
    n_ = LOGI[logs]
    res = da.kopsavilkums(DF, scope, n_)
    if res.empty:
        st.info("No data for this view.")
        return
    pari, _ = _apakskopa_pari(scope, n_)
    tp = spelētaju_situacijas_topi("pp", pari)
    kartes = [spel_kartes(tp, "P", "Power-play points", lambda r: f" · {int(r.G)} v. + {int(r.A)} p."),
              spel_kartes(tp, "G", "Power-play goals"), spel_kartes(tp, "A", "Power-play assists"),
              kom_kartes(res, "PP_pct", "PP % (teams)", lambda v: f"{v:.1f}%", lambda k: f" · {int(res.loc[k, 'PPG'])}/{int(res.loc[k, 'PP_opp'])}",
                         filtrs=lambda x: x["PP_opp"] > 0, seciba=[("PPG", True)],
                         tip_f=lambda k: f"{int(res.loc[k, 'PPG'])} vārti no {int(res.loc[k, 'PP_opp'])} vairākumiem"),
              kom_kartes(res, "PPG", "PP goals (teams)", lambda v: f"{int(v)}", seciba=[("PP_pct", True)])]
    with augsa:
        st.markdown('<p class="ld-h">Topi</p>' + top_kartes_html(kartes), unsafe_allow_html=True)
    burbuli = None
    if n_ in (5, 10):
        burbuli = spelu_burbuli(scope, n_, lambda r: (r.ppg, r.ppg_allowed),
                                f"Pēdējās {n_} spēles{vietas_teksts(scope)} · vairākuma vārti (par:pret)", set(res.index))
    tabula(res, {"PPG": "PP vārti", "PP_opp": "PP iespējas", "PP_pct": "PP %",
                 "PP_sog": "PP metieni", "PPG_pret": "Ielaisti PP"},
           sort_col=kol, burbuli=burbuli, formati={"PP_pct": "{:.1f}"},
           vienadiem={"PP_pct": [("PPG", True)], "PPG": [("PP_pct", True)], "PP_opp": [("PPG", True)], "PP_sog": [("PPG", True)],
                      "PPG_pret": [("PPG", False)]},
           config={"PP %": st.column_config.NumberColumn(format="%.1f")})


# ============================================================================
# LAPA: NORAIDĪJUMI
# ============================================================================
def noraidijumu_topi_html(scope, n):
    """Noraidījumu topi: komandas (vidēji spēlē un pa periodiem) un spēlētāji (vidēji spēlē, kopā, sodu minūtes)."""
    t = da.noraidijumu_tabula(DF, scope, n, "skaits", True)
    kartes = []
    if t is not None and not t.empty:
        f2 = lambda v: _sk(v, 2)                                                                  # noqa: E731
        kartes += [kom_kartes(t, "s_kopa", "Penalties per game (teams)", f2),
                   kom_kartes(t, "s_1", "1st period (teams, average)", f2),
                   kom_kartes(t, "s_2", "2nd period (teams, average)", f2),
                   kom_kartes(t, "s_3", "3rd period (teams, average)", f2)]
    sk_ = ielasit_papildu("speletaji", VERSIJA)
    if sk_ is not None and not sk_.empty:
        pari, _ = _apakskopa_pari(scope, n)
        x = sk_[pd.Series([(gi, kk) in pari for gi, kk in zip(sk_["game_id"], sk_["team"])], index=sk_.index)]
        if not x.empty:
            agg = {"vards": ("vards", "last"), "GP": ("game_id", "nunique"), "PIM": ("pim", "sum")}
            if "noraid" in x.columns and x["noraid"].notna().any():
                agg["N"] = ("noraid", "sum")
            g = x.groupby(["playerId", "team"]).agg(**agg).reset_index()
            def spl(kol, nos, fmt, filtrs=None, tip=None):
                y = g if filtrs is None else g[filtrs(g)]
                y = y[y[kol] > 0].sort_values([kol, "GP"], ascending=[False, True]).head(10)
                return (nos, [(f"{r.vards} ({r.team})", fmt(getattr(r, kol)), f" · {int(r.GP)} sp.", spel_foto_html(r.playerId, r.team, r.vards) if i_ == 0 else "",
                               tip(r) if tip else "") for i_, r in enumerate(y.itertuples())])
            if "N" in g.columns:
                g["N_sp"] = g["N"] / g["GP"]
                min_gp = 3 if g["GP"].max() >= 5 else 1
                kartes += [spl("N_sp", "Penalties per game (player)", lambda v: _sk(v, 2), filtrs=lambda y: y["GP"] >= min_gp,
                               tip=lambda r: f"{int(r.N)} noraidījumi {int(r.GP)} spēlēs"),
                           spl("N", "Most penalties (player)", lambda v: f"{int(v)}")]
            kartes.append(spl("PIM", "Most penalty minutes (player)", lambda v: f"{int(v)}"))
    return top_kartes_html(kartes)


def lapa_noraidijumi():
    lapas_virsraksts("penalties")
    augsa = st.container()
    with st.container(key="frinda_nr"):
        scope = sledzis("Spēles", ["Mājās", "Izbraukumā"], "Visas", key="nr_s")
        logs = sledzis("Period", ["Pēdējās 5", "Pēdējās 10"], "Visa sezona", key="nr_n")
        perioda = sledzis("Hockey period", ["1. periods", "2. periods", "3. periods"], "Visi periodi", key="nr_p")
        metrika = izvele("Stat", ["Noraidījumu skaits", "Sodu minūtes"], key="nr_m")
        vertiba = sledzis("Value", ["Vidēji spēlē"], "Kopā", default="Vidēji spēlē", key="nr_v")
        veids = izvele("Type", ["Saņemtie", "Izcīnītie"], key="nr_k")

    mkods = "skaits" if metrika == "Noraidījumu skaits" else "minutes"
    videji = vertiba == "Vidēji spēlē"
    vkods = "s" if veids == "Saņemtie" else "i"
    fm = "%.2f" if videji else "%.0f"
    res = da.noraidijumu_tabula(DF, scope, LOGI[logs], mkods, videji)

    mtxt = "noraidījumu skaits" if mkods == "skaits" else "sodu minūtes"
    vtxt = "average per game" if videji else "total in the selected games"
    ptxt = {"kopa": "in regulation (periods 1–3 combined, excluding overtime)", 1: "in the 1st period", 2: "in the 2nd period", 3: "in the 3rd period"}
    pkarte = {"Kopā": "kopa", "1. periods": 1, "2. periods": 2, "3. periods": 3}

    def apraksts(k, p):
        v = "taken by the team (own penalties)" if k == "s" else "drawn by the team (opponent penalties against this team)"
        return f"{T(mtxt[0].upper() + mtxt[1:])} {T(ptxt[p])}: {T(v)}, {T(vtxt)}"

    if perioda == "Visi periodi":
        kolonnas, pask = {}, {}
        for nos, p in [("1. periods", 1), ("2. periods", 2), ("3. periods", 3), ("Kopā", "kopa")]:      # Kopā – pēdējā kolonna
            kolonnas[f"{vkods}_{p}"] = nos
            pask[nos] = apraksts(vkods, p)
        tabula(res, kolonnas, sort_col=f"{vkods}_kopa", paskaidr=pask,
               vienadiem={f"{vkods}_{p}": [(f"{vkods}_kopa", True)] for p in (1, 2, 3)},
               config={nos: st.column_config.NumberColumn(format=fm) for nos in pkarte})
    else:
        p = pkarte[perioda]
        kolonnas = {f"s_{p}": "Saņemtie", f"i_{p}": "Izcīnītie", f"r_{p}": "Izcīnīti − saņemti"}
        pask = {"Saņemtie": apraksts("s", p), "Izcīnītie": apraksts("i", p),
                "Izcīnīti − saņemti": f"Izcīnīto un saņemto starpība ({ptxt[p]}, {mtxt}, {vtxt}); "
                                      "pozitīvs skaitlis = komanda izcīna vairāk, nekā saņem"}
        tabula(res, kolonnas, sort_col=[f"{vkods}_{p}", f"r_{p}"], ascending=[False, vkods == "s"], paskaidr=pask,
               vienadiem={f"s_{p}": [(f"i_{p}", False)], f"i_{p}": [(f"s_{p}", False)], f"r_{p}": [(f"i_{p}", True)]},
               config={"Saņemtie": st.column_config.NumberColumn(format=fm),
                       "Izcīnītie": st.column_config.NumberColumn(format=fm),
                       "Izcīnīti − saņemti": st.column_config.NumberColumn(format=fm.replace("%", "%+"))})
    with augsa:
        st.markdown('<p class="ld-h">Topi</p>' + noraidijumu_topi_html(scope, LOGI[logs]), unsafe_allow_html=True)


