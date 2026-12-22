# NHL stats – kodols/kopigie.py: kopīgās palīgfunkcijas, ko izmanto vairākas sadaļas (kopš v1.1.75 – iznestas no lapu failiem,
# lai katra sadaļa (Statistics / Predictions / Fantasy) varētu darboties arī viena pati, piem., kā atsevišķa lietotne uz VPS).
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.


# ---- no lapas/prognozes.py ----

def _pk(x, uzr=""):
    """Procenti un taisnīgais koeficients vienā nedalāmā vienībā (uzr – īss apzīmējums virs, piem., 1 / X / 2)."""
    u = f'<small class="pk-u">{_html.escape(uzr)}</small>' if uzr else ""
    return f'<span class="pk-x">{u}<b>{x * 100:.0f}%</b><span class="pk-k">{modelis.koeficients(x):.2f}</span></span>'


PROGN_CSS = """<style>
/* ===== Prognozes (kopš v1.1.58): spēļu kartītes divās kolonnās ===== */
.gk-r { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; margin: 0 0 16px; align-items: start; }
@media (max-width: 1100px) { .gk-r { grid-template-columns: minmax(0, 1fr); } }
.gk { background: var(--d-kart); border: 1px solid var(--d-b); border-radius: 20px; padding: 16px 20px 14px; box-shadow: var(--d-kart-ena); min-width: 0; color: var(--d-m); }
.gk-h { display: flex; justify-content: space-between; align-items: center; gap: 10px; font-size: 13px; color: var(--d-d); }
.gk-h b { color: var(--d-t); font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif; font-size: 14px; font-weight: 800; }
.gk-tic { display: inline-flex; align-items: center; gap: 6px; white-space: nowrap; color: var(--d-m); }
.gk-tic i { width: 7px; height: 7px; border-radius: 50%; background: var(--d-zals); box-shadow: 0 0 6px var(--d-zals); }
.gk-tic.vid i { background: var(--d-dzelt); box-shadow: 0 0 6px var(--d-dzelt); } .gk-tic.zem i { background: var(--d-sark); box-shadow: 0 0 6px var(--d-sark); }
.gk-t { display: grid; grid-template-columns: minmax(0, 1fr) auto minmax(0, 1fr); align-items: center; gap: 12px; margin-top: 12px; }
.gk-k { display: flex; align-items: center; gap: 10px; min-width: 0; }
.gk-k.m { flex-direction: row-reverse; text-align: right; }
.gk-k img { width: 42px !important; height: 42px !important; max-width: none !important; object-fit: contain; flex: none; }
.gk-k b { display: block; font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif; font-weight: 700; font-size: 15.5px; color: var(--d-t); line-height: 1.2; }
.gk-k small { display: block; font-size: 12.5px; color: var(--d-d); }
.gk-k .gs { display: none; }
.gk-x { text-align: center; white-space: nowrap; }
.gk-x b { font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif; font-size: 26px; font-weight: 800; letter-spacing: -.02em; color: var(--d-t); }
.gk-x b span { color: var(--d-d); font-weight: 400; margin: 0 4px; }
.gk-x small { display: block; font-size: 9.5px; font-weight: 700; letter-spacing: .16em; text-transform: uppercase; color: var(--d-d); margin-top: 2px; }
.gk-p { display: flex; justify-content: space-between; gap: 8px; margin-top: 14px; font-size: 12.5px; color: var(--d-m); }
.gk-p b { color: var(--d-t); } .gk-p small { color: var(--d-d); margin-left: 3px; }
.gk-j { display: flex; gap: 3px; height: 8px; margin-top: 6px; }
.gk-j i { display: block; height: 100%; border-radius: 4px; }
.gk-j .a { background: var(--d-v); } .gk-j .x { background: var(--d-x); } .gk-j .h { background: var(--d-c); }
.gk-tm { font-size: 11.5px; color: var(--d-d); margin-top: 7px; }
.gk-tm .pl, .gk-fl .d.pl { color: var(--d-zals); font-weight: 700; } .gk-tm .mn, .gk-fl .d.mn { color: var(--d-sark); font-weight: 700; }
.gk-f { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 12px; }
.gk-fl { border: 1px solid var(--d-b); border-radius: 14px; padding: 10px 12px; background: var(--d-flise); min-width: 0; }
.gk-fl .u { font-size: 10px; font-weight: 800; letter-spacing: .14em; text-transform: uppercase; color: var(--d-d); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.gk-fl .v { display: flex; align-items: baseline; gap: 4px 8px; margin-top: 4px; flex-wrap: wrap; }
.gk-fl .v b { font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif; font-size: 20px; font-weight: 800; color: var(--d-t); }
.gk-fl .v span { font-size: 12.5px; color: var(--d-d); }
.gk-fl .v .d { margin-left: auto; font-size: 11.5px; font-weight: 700; padding: 2px 7px; border-radius: 6px; background: var(--d-seg-h); color: var(--d-m); }
.gk-fl .v .d.pl { background: rgba(52,211,153,.14); } .gk-fl .v .d.mn { background: rgba(248,113,113,.14); }
.gk-c { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 12px; }
.gk-ch { display: inline-flex; align-items: center; gap: 6px; padding: 4px 10px; border-radius: 999px; border: 1px solid var(--d-b); font-size: 12px;
  color: var(--d-m); background: var(--d-flise); line-height: 1.35; }
.gk-ch svg { width: 13px; height: 13px; flex: none; }
.gk-ch.br { border-color: rgba(251,191,36,.42); background: rgba(251,191,36,.10); color: var(--d-dzelt-t); }
.gk-ch.info { border-color: rgba(34,211,238,.42); background: rgba(34,211,238,.10); color: var(--d-c2); }
.gk-ch.ok { border-color: rgba(52,211,153,.40); background: rgba(52,211,153,.10); color: var(--d-zals); }
.gk .pk-d { margin-top: 12px; padding-top: 10px; border-top: 1px solid var(--d-b2); }
.gk .pk-d summary { color: var(--d-c2) !important; font-size: 12.5px; }
.gk .pk-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
.gk .pk-t td { border-top-color: var(--d-b2); }
@media (max-width: 560px) {
  .gk { padding: 14px 14px 12px; } .gk-k img { width: 34px !important; height: 34px !important; } .gk-k b { font-size: 15px; }
  .gk-k .gl { display: none; } .gk-k .gs { display: inline; }
  .gk-x b { font-size: 21px; } .gk-t { gap: 8px; } .gk-f { grid-template-columns: 1fr; } .gk .pk-grid { grid-template-columns: 1fr; }
  .gk-p { font-size: 11.5px; }
}
</style>"""


# ---- no lapas/salidzinat.py ----

_KSP_SAR = {}          # (v1.1.162) šīs izpildes saraksti: komanda → spēles (agrāk katrai prognozei abas tabulas filtrēja no jauna – 44 reizes lapā)


def _komandu_spelu_saraksti():
    if not _KSP_SAR:
        raw_ = globals().get("RAW_VISS")                   # ceļojumam vienmēr visas spēles (RS un PO), neatkarīgi no atlases
        raw_ = RAW if raw_ is None else raw_
        for nos, t, maj, vie in (("raw", raw_, "home_team", "away_team"), ("kal", KAL, "majas_komanda", "viesu_komanda")):
            sar = _KSP_SAR.setdefault(nos, {})
            if t is None or t.empty or "sakums_lv" not in t.columns:
                continue
            for gid, s_, h_, a_ in zip(t["game_id"].tolist(), t["sakums_lv"], t[maj].tolist(), t[vie].tolist()):
                for k_ in {h_, a_}:
                    sar.setdefault(k_, []).append((s_, h_, gid))
    return _KSP_SAR


def komandas_speles_pirms(kods, lidz):
    """Komandas spēles pirms brīža `lidz`: aizvadītās (dati) un kalendārā plānotās. Atgriež [(sākums, mājinieki, game_id)] laika secībā."""
    sar = _komandu_spelu_saraksti()
    rindas = {r[2]: r for r in sar["raw"].get(kods, ()) if r[0] < lidz}
    for r in sar["kal"].get(kods, ()):
        if r[0] < lidz:
            rindas.setdefault(r[2], r)
    return sorted((v for v in rindas.values() if pd.notna(v[0])), key=lambda v: v[0])


def _et_datums(ts):
    return pd.Timestamp(ts).tz_convert("America/New_York").date()


def _sl_tog(atslega, v):          # pārslēdzējs: klikšķis ieslēdz, atkārtots klikšķis uz tā paša izslēdz (tad - visas spēles)
    st.session_state[atslega] = None if st.session_state.get(atslega) == v else v


# ---- no lapas/statistika.py ----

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


def speles_saite(game_id):
    """Saite uz šīs spēles protokolu lietotnes sadaļā Rezultāti (atveras jaunā cilnē; saitē ir īslaicīgs paraksts, lai nebūtu jāievada parole)."""
    zet = saites_zetons()
    return f"/results?spele={int(game_id)}" + (f"&t={zet}" if zet else "")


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


# ---- no lapas/komanda.py ----

def _lapa_pec_nosaukuma(nosaukums):
    return next((p for p in VISAS_LAPAS if LAPU_LV.get(p.url_path) == nosaukums), None)


# ---- no lapas/rezultati.py ----

# Ikdienas datu atjaunināšana (NHL Daily Update): cron-job.org 08:40 pēc Rīgas laika un GitHub rezerve 08:15 UTC (11:15 Rīgā vasaras laikā)
# (v1.1.161) + nakts palaišanas (22.12.2026): tikko beigušās spēles. Pirmais laiks sarakstā – rīta pilnā atjaunošana (kājenē).
DATU_ATJAUNINASANA_LV = [(8, 40), (0, 55), (3, 55), (5, 55)]      # cron-job.org (darba laika josla Europe/Riga)


DATU_ATJAUNINASANA_UTC = [(8, 15)]                # GitHub rezerves grafiks daily.yml: '15 8 * * *' (UTC) – rāda tikai, ja rīta atjaunošana nav izdevusies
