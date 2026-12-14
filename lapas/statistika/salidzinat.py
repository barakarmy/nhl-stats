# NHL stats – lapas/salidzinat.py: lapa Compare teams.
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

# ============================================================================
# LAPA: SALĪDZINĀT KOMANDAS
# ============================================================================
SALIDZ_METRIKAS = [      # (nosaukums, paskaidrojums uzejot ar peli, kolonna, kam labāk ("augsts"/"zems"/"neitrals"), zīmes aiz komata)
    ("Scoring", [
        ("Goals per game", "Average per game (regulation)", "G_sp", "augsts", 2),
        ("Allowed per game", "Average per game (regulation)", "Z_sp", "zems", 2),
        ("Over 6.5", "% – share of games where the combined goals of both teams in regulation exceed 6.5", "Over65", "neitrals", 0),
        ("Over 5.5", "% – share of games where the combined goals of both teams in regulation exceed 5.5", "Over55", "neitrals", 0),
    ]),
    ("Metieni", [
        ("Shots on goal per game", "Average per game (regulation)", "SOG_sp", "augsts", 1),
        ("Opponent shots per game", "Average per game (regulation)", "SA_sp", "zems", 1),
    ]),
    ("Power play and penalties", [
        ("Power play PP", "% – total in the selected games: power-play goals / power-play opportunities", "PP_pct", "augsts", 1),
        ("Penalty kill PK", "% – total in the selected games: share of penalties killed", "PK_pct", "augsts", 1),
        ("Penalties per game", "Average per game (taken, regulation)", "PEN_sp", "zems", 1),
        ("Penalties drawn per game", "Average per game (opponent penalties)", "DRAW_sp", "augsts", 1),
    ]),
    ("Goals scored by period", [
        ("1. periods", "Vidēji spēlē", "G_p1", "augsts", 2),
        ("2. periods", "Vidēji spēlē", "G_p2", "augsts", 2),
        ("3. periods", "Vidēji spēlē", "G_p3", "augsts", 2),
    ]),
    ("Goals allowed by period", [
        ("1. periods", "Vidēji spēlē", "Z_p1", "zems", 2),
        ("2. periods", "Vidēji spēlē", "Z_p2", "zems", 2),
        ("3. periods", "Vidēji spēlē", "Z_p3", "zems", 2),
    ]),
]
SL_LOGI = {"Pēdējās 5": 5, "Pēdējās 10": 10}          # ja neviens nav izvēlēts: visas sezonas spēles
SL_H2H = "Savstarpējās"                                # tajā pašā pogu grupā: tikai šīs sezonas savstarpējās spēles
MAINA_IKONA = "data:image/png;base64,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"


def _sk(v, dec):
    """Skaitlis bez liekiem punktiem un nullēm: 3.00 → 3, 5.50 → 5.5, 26.0 → 26."""
    s = f"{v:.{dec}f}"
    return s.rstrip("0").rstrip(".") if "." in s else s


def tip_html(teksts, paskaidrojums):
    """Teksts ar paskaidrojumu, kas parādās, uzejot ar peli (vai pieskaroties)."""
    e = _html.escape
    return f'<span class="tip" tabindex="0">{e(str(teksts))}<span class="bubble">{e(paskaidrojums)}</span></span>'


def sl_rinda_html(nos, paskaidr, a, b, labak, dec):
    """Viena rinda: vērtība | nosaukums (paskaidrojums uzejot ar peli) | vērtība, un ciāna / violeta josla (kopš v1.1.64, kā Rezultātos). Labākais cipars treknrakstā."""
    if a is None or b is None or pd.isna(a) or pd.isna(b):
        fa = "–" if a is None or pd.isna(a) else _sk(a, dec)
        fb = "–" if b is None or pd.isna(b) else _sk(b, dec)
        sa, wa, wb = 50.0, False, False
    else:
        fa, fb = _sk(a, dec), _sk(b, dec)
        kopa = abs(a) + abs(b)
        sa = 50.0 if kopa == 0 else abs(a) / kopa * 100
        wa, wb = ((a > b, b > a) if labak == "augsts" else (a < b, b < a) if labak == "zems" else (False, False))
    return (f'<div class="cmp-row"><div class="cmp-top"><span class="cmp-v l{" win" if wa else ""}">{fa}</span>'
            f'<span class="cmp-lab">{tip_html(nos, paskaidr)}</span><span class="cmp-v r{" win" if wb else ""}">{fb}</span></div>'
            f'<div class="cmp-bar"><i class="a" style="width:{sa:.1f}%"></i><i class="b" style="width:{100 - sa:.1f}%"></i></div></div>')


def sl_komanda_html(kods, kl, gp_kopa, gp_skata, majas_puse):
    """Logo, komandas krāsa (zem logo, tā platumā) un nosaukums; nospēlēto spēļu skaits mājiniekiem pirms nosaukuma, viesiem aiz tā."""
    sk = tip_html(f"(GP. {gp_kopa})", f"Nospēlētās spēles kopā: {gp_kopa}" + (f" · šajā skatā: {gp_skata}" if gp_skata is not None and gp_skata != gp_kopa else ""))
    nos = _html.escape(da.pilns_nosaukums(kods))
    href = _html.escape(iekseja_saite("team", team=kods))
    return (f'<div class="cmp-col"><a class="cmp-logo-a" href="{href}" target="_blank" rel="noopener" title="Atvērt komandas statistiku">'
            f'<img class="cmp-logo" src="{_html.escape(da.logo_url(kods))}" alt="{_html.escape(kods)}"></a>'
            f'<div class="cmp-krasa {kl}"></div><div class="cmp-nos">{nos}</div><div class="cmp-gp">{sk}</div></div>')


SAKUMI = {}           # game_id -> sākuma laiks (Rīga), aizpildās pirmajā izsaukumā
REZ_NOZIME = {"W": "win", "L": "loss", "OTW": "OT win", "SOW": "SO win", "OTL": "OT loss", "SOL": "SO loss"}
REZ_KRASA = {"W": "rw", "OTW": "rwo", "SOW": "rwo", "L": "rl", "OTL": "rlo", "SOL": "rlo"}   # CSS: zaļš, sarkans, 30 % oranžs + zaļš/sarkans
REZ_BURTS = {"W": "W", "OTW": "W", "SOW": "W", "L": "L", "OTL": "L", "SOL": "L"}          # kvadrātā tikai W vai L


def rez_kods(rez, beigas):
    """Spēles iznākums: W, L, OTW, SOW, OTL, SOL (pēc oficiālā rezultāta un tā, kā spēle beidzās)."""
    b = str(beigas).upper()
    if rez == "W":
        return {"OT": "OTW", "SO": "SOW"}.get(b, "W")
    if rez == "OTL":
        return "SOL" if b == "SO" else "OTL"
    return "L" if rez == "L" else ""


def dt_html(ts, datums=None):
    """Datums ar laiku: datorā 02.10(05:00), telefonā laiks precīzi centrēts zem datuma."""
    if ts is not None and pd.notna(ts):
        return f'<span class="dt"><span class="dt-d">{i18n.datums(ts, "%d.%m")}</span><span class="dt-t">({ts:%H:%M})</span></span>'
    return f'<span class="dt"><span class="dt-d">{i18n.datums(pd.Timestamp(datums), "%d.%m")}</span></span>' if datums is not None else ""


def rez_zime(u, kl="l5u"):
    """W / L / OTW / SOW / OTL / SOL zīme ar paskaidrojumu (uzvedot peli vai pieskaroties)."""
    if not u:
        return ""
    return f'<span class="{kl} {REZ_KRASA.get(u, "")}" data-tip="{REZ_NOZIME.get(u, "")}" title="{REZ_NOZIME.get(u, "")}" tabindex="0">{REZ_BURTS.get(u, "")}</span>'


def sl_h2h_speles(kreisa, laba, df=None):
    """Savstarpējās spēles (kreisās komandas rindas pret labo), jaunākā augšā. Pēc noklusējuma – šī sezona (pašreizējā RS/PO atlase)."""
    df = DF if df is None else df
    if df is None or df.empty:
        return pd.DataFrame(columns=DF.columns)
    return df[(df["komanda"] == kreisa) & (df["pretinieks"] == laba)].sort_values(["datums", "game_id"], ascending=False)


def sl_db_rindas():
    """DB (iepriekšējo sezonu) komandu rindas ar to pašu RS/PO atlasi kā pašreizējā skatā; None, ja vēstures nav."""
    _, df_db = ielasit_db_visu(VERSIJA)
    if df_db is None or df_db.empty:
        return None
    return df_db if SEZ_DALA is None else df_db[df_db["tips"] == SEZ_DALA]


def sez_nos(s):
    s = str(int(s))
    return f"{s[:4]}/{s[6:]}"


SL_H2H_APJOMI = {"sezona": "This season", "visas": "All seasons"}


def sl_kopsavilkums_no(sub_df):
    """Kopsavilkums tikai no dotajām spēlēm (abām komandām), ar Over 5.5, tāpat kā sl_kopsavilkums."""
    k = da.kopsavilkums(sub_df, "Visas", None)
    if not k.empty and "Over55" not in k.columns:
        k["Over55"] = (sub_df["tot_reg_goals"] > 5.5).groupby(sub_df["komanda"]).mean() * 100
    return k


def sl_nakama_savstarpeja(kreisa, laba):
    """Nākamā savstarpējā spēle no kalendāra: (sākums, mājinieki) vai None."""
    if KAL is None or KAL.empty:
        return None
    x = KAL[(((KAL["majas_komanda"] == kreisa) & (KAL["viesu_komanda"] == laba)) | ((KAL["majas_komanda"] == laba) & (KAL["viesu_komanda"] == kreisa)))
            & (KAL["sakums_lv"] > pd.Timestamp.now(tz=da.LV_TZ))].sort_values("sakums_lv")
    return (x.iloc[0]["sakums_lv"], x.iloc[0]["majas_komanda"]) if not x.empty else None


def _nakama_txt(nak):
    if not nak:
        return ""
    pils = T(lokacijas.LOKACIJAS.get(nak[1], {}).get("pilseta", nak[1])) if lokacijas is not None else nak[1]
    return f"nākamā spēle {nak[0]:%d.%m(%H:%M)} · {pils}"


def _serijas_txt(kreisa, laba, x):
    w = int((x["rez"] == "W").sum())
    ot = int(x["beigas"].astype(str).str.upper().isin(["OT", "SO"]).sum())
    return (f'<b>{_html.escape(kreisa)} {w}–{len(x) - w} {_html.escape(laba)}</b>{f" ({ot} OT/SO)" if ot else ""} · '
            f'vārti {int(x["g_tot"].sum())}:{int(x["z_tot"].sum())}')


def sl_h2h_kopsavilkums_html(kreisa, laba, sezona_r, visas_r, filtretas, apjoms):
    """
    Sērija (oficiālais rezultāts ar OT/SO) šajā sezonā un, ja izvēlētas visas sezonas, arī kopā; nākamā savstarpējā spēle;
    brīdinājums par mazo izlasi (un par sastāvu maiņu starp sezonām).
    """
    e = _html.escape
    nak = _nakama_txt(sl_nakama_savstarpeja(kreisa, laba))
    rindas = [f"Šī sezona: {_serijas_txt(kreisa, laba, sezona_r)}" if not sezona_r.empty else "This season: have not played yet"]
    if apjoms == "visas" and not visas_r.empty:
        sez = sorted(visas_r["sezona"].dropna().astype(int).unique())
        diap = sez_nos(sez[0]) if sez[0] == sez[-1] else f"{sez_nos(sez[0])}–{sez_nos(sez[-1])}"
        rindas.append(f"Visas sezonas ({diap}): {_serijas_txt(kreisa, laba, visas_r)}")
    n = len(filtretas)
    if not n:
        piez = "Ar šo vietas izvēli savstarpējo spēļu nav – izvēlies otru komandu mājās vai noņem izvēli."
    else:
        piez = (f"Statistika pēc {n} savstarpēj{'ās spēles' if n == 1 else 'ām spēlēm'} – izlase ir maza, procenti un vidējie ir mazāk droši nekā sezonas dati."
                + (" Iepriekšējās sezonās komandu sastāvi bija citādi." if apjoms == "visas" else ""))
    return ('<div class="h2h-sum">' + "".join(f'<div class="h2h-ser">{r}</div>' for r in rindas)
            + (f'<div class="h2h-ser h2h-nak">{e(nak)}</div>' if nak else "")
            + f'<div class="h2h-piez">{e(piez)}</div></div>')


def sl_h2h_saraksts_html(kreisa, rindas):
    """Viens kopīgs savstarpējo spēļu saraksts: datums, mājinieki – viesi, rezultāts (saite uz protokolu), W/L no kreisās komandas skatpunkta."""
    e = _html.escape
    global SAKUMI
    if not SAKUMI and "sakums_lv" in RAW.columns:
        SAKUMI = dict(zip(RAW["game_id"], RAW["sakums_lv"]))
    raw_db, _ = ielasit_db_visu(VERSIJA)
    sak_db = dict(zip(raw_db["game_id"], raw_db["sakums_lv"])) if raw_db is not None and "sakums_lv" in raw_db.columns else {}
    sez_tagad = globals().get("SEZONA")
    rn, pedeja_sez = "", None
    for r in rindas.itertuples():
        sez = int(r.sezona) if pd.notna(getattr(r, "sezona", None)) else sez_tagad
        if sez != pedeja_sez:                              # sezonas atdalītājs
            rn += f'<div class="h2h-sez">{sez_nos(sez)}{" · šī sezona" if sez == sez_tagad else ""}</div>'
            pedeja_sez = sez
        maj, vie = (kreisa, r.pretinieks) if r.majas == 1 else (r.pretinieks, kreisa)
        gm, gv = (int(r.g_tot), int(r.z_tot)) if r.majas == 1 else (int(r.z_tot), int(r.g_tot))
        bg = da.beigu_etikete(r.beigas)
        tagad = sez == sez_tagad
        saite = speles_saite(r.game_id) if tagad else f"https://www.nhl.com/gamecenter/{int(r.game_id)}"   # vēsturei – NHL protokols
        rn += (f'<div class="ks-r h2h-r"><span class="ks-d">{dt_html(SAKUMI.get(r.game_id) if tagad else sak_db.get(r.game_id), r.datums)}</span>'
               f'<span class="ks-o h2h-k"><img src="{e(da.logo_url(maj))}" alt="">{e(maj)}<span class="ks-v">–</span>'
               f'<img src="{e(da.logo_url(vie))}" alt="">{e(vie)}</span>'
               f'<a class="ks-s" href="{e(saite)}" target="_blank" rel="noopener">{gm}:{gv}{(" " + bg) if bg else ""}</a>'
               f'<span class="ks-z">{rez_zime(rez_kods(r.rez, r.beigas))}</span></div>')
    virsr = "Savstarpējās spēles" + (" (play-off)" if SEZ_DALA == da.TIPS_PO else "")
    return (f'<div class="h2h-l"><div class="l5h">{virsr}</div>'
            f'<div class="ks">{rn or "<div class=ks-r>Ar šādu atlasi spēļu nav</div>"}</div></div>')


def sl_pedejas5_html(kods, puse):
    """Komandas pēdējās 5 spēles (jaunākā augšā). Rezultāts ir saite uz spēles protokolu sadaļā Rezultāti (jaunā cilnē)."""
    g = DF[DF["komanda"] == kods].sort_values(["datums", "game_id"]).tail(5).iloc[::-1]
    global SAKUMI
    if not SAKUMI and "sakums_lv" in RAW.columns:
        SAKUMI = dict(zip(RAW["game_id"], RAW["sakums_lv"]))
    rindas = ""
    for r in g.itertuples():
        bg = da.beigu_etikete(r.beigas)
        rez = f"{int(r.g_tot)}:{int(r.z_tot)}" + (f" {bg}" if bg else "")
        u = rez_kods(r.rez, r.beigas)
        rindas += (f'<div class="l5r"><span class="l5d">{dt_html(SAKUMI.get(r.game_id), r.datums)}</span>'
                   f'<span class="l5v">{"vs" if r.majas == 1 else "@"}</span>'
                   f'<img class="l5lg" src="{_html.escape(da.logo_url(r.pretinieks))}" alt="{_html.escape(r.pretinieks)}" title="{_html.escape(da.pilns_nosaukums(r.pretinieks))}">'
                   f'<a class="l5s" href="{_html.escape(speles_saite(r.game_id))}" target="_blank" rel="noopener noreferrer">{rez}</a>'
                   f'<span class="l5z">{rez_zime(u)}</span></div>')
    return f'<div class="l5c {puse}"><div class="l5h">Pēdējās 5 spēles</div>{rindas or "<div class=l5r>Nav spēļu</div>"}</div>'


def _sl_salidzinat(a, b):
    # noklusējums jaunam salīdzinājumam: mājiniekiem mājas spēles, viesiem izbraukuma spēles, visa sezona
    st.session_state.update(sl_a=a, sl_b=b, sl_rezims="salidzinajums", sl_vh="Mājās", sl_va="Izbraukumā", sl_logs=None, sl_h2h_vieta=None,
                            sl_h2h_apjoms=None)


def _sl_citas():
    st.session_state["sl_rezims"] = "izvele"


CMP_PELD_SKRIPTS = """
<script>
(function () {
  var w = window.parent, d = w.document;
  var vecais = w.__cmpPeld; if (vecais) { try { vecais.stop(); } catch (e) {} }      // iepriekšējā kadra klausītāji tiek noņemti
  var raf = 0;
  function noteikt() {
    raf = 0;
    var fl = d.querySelectorAll('.cmp-float'); if (!fl.length) return;
    var logo = d.querySelector('.st-key-cmp_head .cmp-logo') || d.querySelector('.cmp-head .cmp-logo');
    var josla = d.querySelector('.st-key-topbar'), augsa = 8;
    if (josla) {                                   // ja augšējā josla ir "pielipusi" ekrāna augšā, logo novieto zem tās
      var jr = josla.getBoundingClientRect();
      if (/^(sticky|fixed)$/.test(getComputedStyle(josla).position) && jr.top >= -1 && jr.top < 40 && jr.bottom > 0) augsa = Math.max(augsa, jr.bottom + 8);
    }
    var redzams = true;
    if (logo) { var r = logo.getBoundingClientRect(); redzams = r.bottom > augsa + 2; }   // redzama kaut daļa no virsraksta logo
    fl.forEach(function (f) { f.style.setProperty('--cf-top', augsa + 'px'); f.classList.toggle('on', !redzams); });
  }
  function plan() { if (!raf) raf = w.requestAnimationFrame(noteikt); }
  function tikski() {                       // taimeri "kopš iepriekšējās spēles": skaitās uz priekšu līdz spēles sākumam
    d.querySelectorAll('.tk[data-no]').forEach(function (el) {
      var rinda = el.closest('.cel-taim');
      if (Date.now() < +el.dataset.no) { if (rinda) rinda.style.display = 'none'; return; }
      if (rinda && rinda.style.display === 'none') rinda.style.display = '';
      var s = Math.max(0, Math.floor((Math.min(Date.now(), +el.dataset.lidz) - (+el.dataset.no)) / 1000));
      el.classList.toggle('stop', Date.now() >= +el.dataset.lidz);          // spēle sākusies: taimeris apstājas un vairs nepulsē
      var p = function (n) { return (n < 10 ? '0' : '') + n; };
      el.textContent = p(Math.floor(s / 3600)) + ':' + p(Math.floor(s % 3600 / 60)) + ':' + p(s % 60);
    });
  }
  var tid = w.setInterval(tikski, 1000); tikski();
  d.addEventListener('scroll', plan, true);
  w.addEventListener('resize', plan);
  var mo = new w.MutationObserver(plan); mo.observe(d.body, { childList: true, subtree: true });
  w.__cmpPeld = { stop: function () { w.clearInterval(tid); d.removeEventListener('scroll', plan, true); w.removeEventListener('resize', plan); mo.disconnect();
    d.querySelectorAll('.cmp-float.on').forEach(function (f) { f.classList.remove('on'); }); } };
  window.addEventListener('pagehide', function () { try { if (w.__cmpPeld) w.__cmpPeld.stop(); } catch (e) {} });
  plan();
})();
</script>
"""


def sl_peldosie_html(home, away):
    """Mazie logo, kas parādās ekrāna augšā virs attiecīgās puses, kad virsraksta logo ir aizritināti prom (ar komandas krāsu zem logo)."""
    e = _html.escape
    k = lambda kods, kl: (f'<div class="cf-k"><span class="cf-c"><img src="{e(da.logo_url(kods))}" alt="{e(kods)}" title="{e(da.pilns_nosaukums(kods))}">'   # noqa: E731
                          f'<i class="{kl}"></i></span></div>')
    return f'<div class="cmp-float" aria-hidden="true">{k(home, "a")}{k(away, "b")}</div>'


SPELES_ILGUMS_APTUVENI_H = 2.5   # taimerim: iepriekšējās spēles aptuvenās beigas = sākums + 2,5 h
MAJAS_PEC_DIENAM = 3      # ja kopš pēdējās spēles pagājušas tik dienas vai vairāk, ceļš tiek skaitīts no komandas mājām


def _cel_laiks(h):
    """Ceļojuma laiks tekstā: ~1 h 50 min / ~45 min."""
    if not h or h <= 0:
        return ""
    m = int(round(h * 60 / 5.0)) * 5
    return f"~{m // 60} h {m % 60:02d} min" if m >= 60 else f"~{m} min"


def _cel_pilseta(k):
    return T(lokacijas.LOKACIJAS.get(k, {}).get("pilseta", k)) if lokacijas is not None else k


def komandas_speles_pirms(kods, lidz):
    """Komandas spēles pirms brīža `lidz`: aizvadītās (dati) un kalendārā plānotās. Atgriež [(sākums, mājinieki, game_id)] laika secībā."""
    rindas = {}
    raw_ = globals().get("RAW_VISS")                       # ceļojumam vienmēr visas spēles (RS un PO), neatkarīgi no atlases
    raw_ = RAW if raw_ is None else raw_
    if raw_ is not None and not raw_.empty and "sakums_lv" in raw_.columns:
        x = raw_[((raw_["home_team"] == kods) | (raw_["away_team"] == kods)) & (raw_["sakums_lv"] < lidz)]
        for r in x.itertuples():
            rindas[r.game_id] = (r.sakums_lv, r.home_team, r.game_id)
    if KAL is not None and not KAL.empty:
        x = KAL[((KAL["majas_komanda"] == kods) | (KAL["viesu_komanda"] == kods)) & (KAL["sakums_lv"] < lidz)]
        for r in x.itertuples():
            rindas.setdefault(r.game_id, (r.sakums_lv, r.majas_komanda, r.game_id))
    return sorted((v for v in rindas.values() if pd.notna(v[0])), key=lambda v: v[0])


def _et_datums(ts):
    return pd.Timestamp(ts).tz_convert("America/New_York").date()


def sl_celojums_html(kreisa, laba):
    """
    Ceļojuma faktors salīdzinājumā (virs pēdējām 5 spēlēm).
    - Ja šīs komandas savā starpā spēlē tuvāko 2 dienu laikā: katrai komandai, cik jāceļo no pēdējās spēles vietas uz spēles vietu,
      ar kādu transportu un cik ilgi, atpūta un laika joslas; kritiski apstākļi tiek izcelti.
    - Citādi: attālums starp pilsētām, iespējamais pārvietošanās veids un laiks.
    """
    if lokacijas is None or kreisa not in lokacijas.LOKACIJAS or laba not in lokacijas.LOKACIJAS:
        return ""
    e = _html.escape
    sod = da.sodien_lv()
    spele = None
    if KAL is not None and not KAL.empty:
        d = KAL["datums_lv"].dt.date
        x = KAL[(d >= sod - timedelta(days=1)) & (d <= sod + timedelta(days=2)) & (KAL["sakums_lv"] > pd.Timestamp.now(tz=da.LV_TZ) - pd.Timedelta(hours=2))
                & (((KAL["majas_komanda"] == kreisa) & (KAL["viesu_komanda"] == laba)) | ((KAL["majas_komanda"] == laba) & (KAL["viesu_komanda"] == kreisa)))]
        if not x.empty:
            spele = x.sort_values("sakums_lv").iloc[0]
    if spele is None:                                      # nav savstarpējas spēles tuvākajās 2 dienās: tikai attālums starp pilsētām
        c = lokacijas.celojums(kreisa, laba)
        ikona = "🚌 bus" if c["veids"] == "autobuss" else "✈️ flight"
        tz = c["laika_joslu_starpiba_h"]
        tz_t = f" · laika joslu starpība {abs(tz):g} h" if tz else ""
        return (f'<div class="cel"><div class="cel-h">CEĻOJUMS</div>'
                f'<div class="cel-one"><div class="cel-km">{int(c["km"]):,} km</div>'.replace(",", " ")
                + f'<div class="cel-t">{e(_cel_pilseta(kreisa))} ↔ {e(_cel_pilseta(laba))} · {ikona} {_cel_laiks(c["laiks_h"])}{tz_t}</div>'
                f'<div class="cel-piez">Savstarpējas spēles tuvāko 2 dienu kalendārā nav</div></div></div>')
    majas, viesi = spele["majas_komanda"], spele["viesu_komanda"]
    sak = spele["sakums_lv"] if pd.notna(spele["sakums_lv"]) else pd.Timestamp(spele["datums_lv"]).tz_localize(da.LV_TZ) + pd.Timedelta(hours=2)
    f = lokacijas.speles_faktori(DF, majas, viesi, sak)

    def kolonna(kods, puse):
        # iepriekšējā spēle: aizvadītā vai jau kalendārā ieplānotā (piem., spēle iepriekšējā vakarā, kas vēl nav notikusi)
        sak_ts = pd.Timestamp(sak)
        pirms = komandas_speles_pirms(kods, sak_ts)
        iepr = pirms[-1] if pirms else None
        iepr_vieta = iepr[1] if iepr else None
        dienas = (_et_datums(sak_ts) - _et_datums(iepr[0])).days if iepr else None
        b2b = dienas == 1
        st_h = (sak_ts - pd.Timestamp(iepr[0])).total_seconds() / 3600 if iepr else None
        sp7 = sum(1 for s_ in pirms if (sak_ts - pd.Timestamp(s_[0])).total_seconds() <= 7 * 86400)
        fk = {"iepriekspeja_vieta": iepr_vieta}
        # sākumpunkts: pēdējās spēles pilsēta; ja kopš tās pagājušas 3+ dienas (vai spēles nav), komanda ceļo no mājām
        no_majam = not iepr_vieta or (dienas is not None and dienas >= MAJAS_PEC_DIENAM)
        no = kods if no_majam else iepr_vieta
        km = int(round(lokacijas.attalums_km(no, majas)))
        laiks = lokacijas.celojuma_laiks_h(km)
        tz = lokacijas.laika_joslu_starpiba_h(no, majas, pd.Timestamp(sak).to_pydatetime())
        krit, brid = [], []
        if b2b and km > 0:
            krit.append(f"otrā spēle pēc kārtas un ceļš {km:,} km".replace(",", " "))
        elif b2b:
            brid.append("otrā spēle pēc kārtas")
        if km >= 1500 and st_h is not None and st_h < 48 and not b2b:
            krit.append("garš ceļš īsā laikā")
        if tz and abs(tz) >= 2:
            brid.append(f"laika joslu maiņa {abs(tz):g} h")
        if sp7 >= 3:
            brid.append(f"{sp7 + 1}. spēle 7 dienās")
        if km == 0:
            galv, apaksa = "No travel", ("mājās" if no_majam else "last game here as well")
        else:
            ikona = "🚌" if km <= lokacijas.AUTOBUSA_LIMITS_KM else "✈️"
            galv, apaksa = f"{km:,} km".replace(",", " "), (f"{ikona} {_cel_laiks(laiks)} · {e(_cel_pilseta(no))} → {e(_cel_pilseta(majas))}"
                                                             + (" (no mājām)" if no_majam and fk.get("iepriekspeja_vieta") else ""))
        atp = ("game on the second day in a row" if b2b else (f"atpūta {dienas - 1} d." if dienas else "first game"))
        tz_t = f" · laika josla {'+' if tz > 0 else '−'}{abs(tz):g} h" if tz else ""
        cls = "krit" if krit else ("brid" if brid else "")
        pared = ""
        if iepr and b2b and pd.Timestamp(iepr[0]) > pd.Timestamp.now(tz=da.LV_TZ):    # iepriekšējā spēle vēl tikai paredzēta
            gm, gv = iepr[1], None
            if KAL is not None and not KAL.empty:
                rr_ = KAL[KAL["game_id"] == iepr[2]]
                if not rr_.empty:
                    gv = rr_.iloc[0]["viesu_komanda"]
            pret_ = gv if gm == kods else gm
            pared = (f'<div class="cel-pared">Paredzēta spēle {pd.Timestamp(iepr[0]).tz_convert(da.LV_TZ):%d.%m(%H:%M)} · '
                     f'{"vs" if gm == kods else "@"} {e(da.pilns_nosaukums(pret_)) if pret_ else ""} ({e(_cel_pilseta(gm))})</div>')
        nozime = pared + (f'<div class="cel-b krit">Kritiski: {e("; ".join(krit))}</div>' if krit else
                  (f'<div class="cel-b brid">Jāņem vērā: {e("; ".join(brid))}</div>' if brid else ""))
        loma = "mājās" if kods == majas else "viesos"
        taim = ""
        if b2b and iepr:                                   # otrā spēle pēc kārtas: dzīvs laiks kopš iepriekšējās spēles aptuvenām beigām līdz šīs spēles sākumam
            if True:
                beigas_ = pd.Timestamp(iepr[0]) + pd.Timedelta(hours=SPELES_ILGUMS_APTUVENI_H)       # aptuvenas beigas = sākums + 2,5 h
                no_ms, lidz_ms = int(beigas_.timestamp() * 1000), int(pd.Timestamp(sak).timestamp() * 1000)
                pag = max(0, min(int(datetime.datetime.now(datetime.timezone.utc).timestamp() * 1000), lidz_ms) - no_ms) // 1000
                apst = " stop" if int(datetime.datetime.now(datetime.timezone.utc).timestamp() * 1000) >= lidz_ms else ""
                tagad_ms = int(datetime.datetime.now(datetime.timezone.utc).timestamp() * 1000)
                slept = ' style="display:none"' if tagad_ms < no_ms else ""          # taimeris parādās tikai tad, kad iepriekšējā spēle (aptuveni) beigusies
                taim = (f'<div class="cel-taim"{slept}>Kopš iepriekšējās spēles beigām (~) <b class="tk{apst}" data-no="{no_ms}" data-lidz="{lidz_ms}">'
                        f'{pag // 3600:02d}:{pag % 3600 // 60:02d}:{pag % 60:02d}</b></div>')
        return (f'<div class="cel-c {puse} {cls}"><div class="cel-k">{e(kods)} · {loma}</div><div class="cel-km">{galv}</div>'
                f'<div class="cel-t">{apaksa}</div><div class="cel-t">{atp}{tz_t}</div>{nozime}{taim}</div>')

    sak_t = pd.Timestamp(sak).tz_convert(da.LV_TZ) if pd.Timestamp(sak).tzinfo else pd.Timestamp(sak)
    return (f'<div class="cel"><div class="cel-h">CEĻOJUMS</div>'
            f'<div class="cel-sub">Spēle {sak_t:%d.%m.} plkst. {sak_t:%H:%M} · {e(_cel_pilseta(majas))} ({e(majas)} mājās)</div>'
            f'<div class="cel-row">{kolonna(kreisa, "l")}{kolonna(laba, "r")}</div></div>')


def sl_kopsavilkums(scope, n):
    """Komandu kopsavilkums salīdzinājumam. Over 5.5 tiek aprēķināts šeit, ja datu_apstrade.py vēl ir vecā versija bez tā."""
    k = da.kopsavilkums(DF, scope, n)
    if not k.empty and "Over55" not in k.columns:
        sub_ = da.filtret(DF, scope, n)
        k["Over55"] = (sub_["tot_reg_goals"] > 5.5).groupby(sub_["komanda"]).mean() * 100
    return k


def _sl_tog(atslega, v):          # pārslēdzējs: klikšķis ieslēdz, atkārtots klikšķis uz tā paša izslēdz (tad - visas spēles)
    st.session_state[atslega] = None if st.session_state.get(atslega) == v else v


def lapa_salidzinat():
    lapas_virsraksts("compare")
    qa, qb = st.query_params.get("a"), st.query_params.get("b")    # vecās saites: ?a=DET&b=WPG; kopš v1.1.69 – ?teams=DET-WPG
    qt = str(st.query_params.get("teams") or "")
    if qt.count("-") == 1:
        qa, qb = qt.split("-")
    if qa in da.KOMANDAS and qb in da.KOMANDAS and qa != qb and st.session_state.get("sl_qp_apstradats") != (qa, qb):
        st.session_state["sl_qp_apstradats"] = (qa, qb)
        _sl_salidzinat(qa, qb)
    kodi = sorted(da.KOMANDAS, key=lambda k: da.KOMANDAS[k])
    if "sl_a" not in st.session_state:                       # noklusējums: pirmā kalendāra spēle, kas vēl nav sākusies (mājinieki kreisajā pusē)
        nak = None
        if KAL is not None and not KAL.empty:
            nak = KAL[KAL["sakums_lv"] > pd.Timestamp.now(tz=da.LV_TZ)].sort_values("sakums_lv").head(1)
        if nak is not None and not nak.empty:
            st.session_state["sl_a"], st.session_state["sl_b"] = nak.iloc[0]["majas_komanda"], nak.iloc[0]["viesu_komanda"]
        else:
            st.session_state["sl_a"], st.session_state["sl_b"] = kodi[0], kodi[1]

    # 1) komandu izvēle: rullīši, "VS" un poga "Salīdzināt"
    if st.session_state.get("sl_rezims", "izvele") == "izvele":
        a0, b0 = st.session_state["sl_a"], st.session_state["sl_b"]
        if rulli is not None:
            komandas = [{"kods": k, "nos": da.pilns_nosaukums(k), "logo": da.logo_url(k)} for k in kodi]
            try:
                kom_a, kom_b = rulli.izvele(komandas, (a0, b0), key="sl_rulli", etiketes=(T("Mājas"), T("Viesi")))
            except TypeError:
                kom_a, kom_b = rulli.izvele(komandas, (a0, b0), key="sl_rulli")
        else:                                                # rezerves variants, ja rulli.py nav augšupielādēts
            c1, c2 = st.columns(2)
            kom_a = c1.selectbox("First team", kodi, index=kodi.index(a0), format_func=komandas_etikete, key="sl_sel_a")
            kom_b = c2.selectbox("Second team", kodi, index=kodi.index(b0), format_func=komandas_etikete, key="sl_sel_b")
        if kom_a == kom_b:
            st.caption("Choose two different teams.")
        for k_ in ("teams", "a", "b"):                      # izvēles skatā adresē komandu nav: /compare
            if k_ in st.query_params:
                del st.query_params[k_]
        with st.container(key="sl_poga_josla"):          # moderna tumša poga lapas vidū (nevis pa visu platumu)
            st.button("Compare", disabled=(kom_a == kom_b), on_click=_sl_salidzinat, args=(kom_a, kom_b), key="sl_poga")
        return

    # 2) salīdzinājums: rullīši pazūd; virsraksts [mājinieki] [VS + maiņas poga] [viesi], zem nosaukumiem katrai komandai Mājās/Izbraukumā
    home, away = st.session_state["sl_a"], st.session_state["sl_b"]
    st.session_state["sl_qp_apstradats"] = (home, away)               # adrese seko salīdzinājumam (arī pēc maiņas pogas)
    for k_ in ("a", "b"):
        if k_ in st.query_params:
            del st.query_params[k_]
    if st.query_params.get("teams") != f"{home}-{away}":
        st.query_params["teams"] = f"{home}-{away}"
    vh = st.session_state.setdefault("sl_vh", "Mājās")
    va = st.session_state.setdefault("sl_va", "Izbraukumā")
    logs = st.session_state.get("sl_logs")
    h2h_visas = sl_h2h_speles(home, away)                 # šīs sezonas savstarpējās spēles (kreisās komandas skatpunktā)
    df_db = sl_db_rindas()                                # iepriekšējās sezonas (tā pati RS/PO atlase)
    h2h_db = sl_h2h_speles(home, away, df_db) if df_db is not None else h2h_visas.iloc[0:0]
    n_t, n_db = len(h2h_visas), len(h2h_db)
    if logs == SL_H2H and n_t + n_db == 0:                # citam pārim varēja palikt ieslēgts
        st.session_state["sl_logs"] = logs = None
    h2h = logs == SL_H2H
    n = SL_LOGI.get(logs)
    kopa = da.kopsavilkums(DF, "Visas", None)
    apjoms = "sezona"
    if h2h:                                               # statistika tikai no savstarpējām spēlēm; vieta – viena kopīga izvēle
        hv = st.session_state.get("sl_h2h_vieta")
        if hv not in (home, away):
            hv = st.session_state["sl_h2h_vieta"] = None
        apjoms = st.session_state.get("sl_h2h_apjoms")
        if apjoms not in SL_H2H_APJOMI or (apjoms == "sezona" and n_t == 0) or (apjoms == "visas" and n_db == 0):
            apjoms = st.session_state["sl_h2h_apjoms"] = "sezona" if n_t else "visas"
        h2h_kopa = pd.concat([h2h_visas, h2h_db], ignore_index=True) if apjoms == "visas" else h2h_visas
        h2h_kopa = h2h_kopa.sort_values(["datums", "game_id"], ascending=False)
        h2h_rindas = h2h_kopa if hv is None else h2h_kopa[h2h_kopa["majas"] == (1 if hv == home else 0)]
        avots = pd.concat([x for x in (DF, df_db if apjoms == "visas" else None) if x is not None], ignore_index=True)
        kh = ka = sl_kopsavilkums_no(avots[avots["game_id"].isin(set(h2h_rindas["game_id"]))])
    else:
        kh, ka = sl_kopsavilkums(vh or "Visas", n), sl_kopsavilkums(va or "Visas", n)
    a = kh.loc[home] if home in kh.index else None
    b = ka.loc[away] if away in ka.index else None
    gp = lambda k: int(kopa.loc[k, "GP"]) if k in kopa.index else 0                    # noqa: E731

    with st.container(key="cmp_head"):
        with st.container(key="cmp_ch"):
            st.markdown(sl_komanda_html(home, "a", gp(home), int(a["GP"]) if a is not None else 0, True), unsafe_allow_html=True)
            if not h2h:                                   # savstarpējās spēlēs vieta ir viena kopīga izvēle (zemāk)
                with st.container(key="cmp_vh"):
                    for v in ("Mājās", "Izbraukumā"):
                        st.button(ETIKETES.get(v, v), key=f"slvh_{v}", type="primary" if v == vh else "secondary", on_click=_sl_tog, args=("sl_vh", v))
        with st.container(key="cmp_cm"):
            st.markdown('<div class="cmp-vs">VS</div>', unsafe_allow_html=True)
            with st.container(key="sl_maina"):
                st.markdown(f'<img class="maina-ik" src="{MAINA_IKONA}" alt="Salīdzināt citas komandas">', unsafe_allow_html=True)
                st.button("Compare other teams", key="sl_maina_poga", on_click=_sl_citas)
        with st.container(key="cmp_ca"):
            st.markdown(sl_komanda_html(away, "b", gp(away), int(b["GP"]) if b is not None else 0, False), unsafe_allow_html=True)
            if not h2h:
                with st.container(key="cmp_va"):
                    for v in ("Mājās", "Izbraukumā"):
                        st.button(ETIKETES.get(v, v), key=f"slva_{v}", type="primary" if v == va else "secondary", on_click=_sl_tog, args=("sl_va", v))
    kx_ = speles_koeficienti(home, away)                  # koeficienti nākamajai spēlei starp šīm komandām (ja ir)
    if kx_ is not None:
        st.markdown(koef_bloks_html(kx_, ielasit_koef(VERSIJA)[1]), unsafe_allow_html=True)
    with st.container(key="sl_per"):                       # pēdējās 5 / 10 / savstarpējās: vienlaikus ieslēgta viena; neviena = visa sezona
        for p in SL_LOGI:
            st.button(p, key=f"slp_{p}", type="primary" if p == logs else "secondary", on_click=_sl_tog, args=("sl_logs", p))
        nak_txt = _nakama_txt(sl_nakama_savstarpeja(home, away)) if n_t == 0 else ""
        nav_nevienas = n_t + n_db == 0
        st.button(f"{SL_H2H} ({n_t})" if not n_db else f"{SL_H2H} ({n_t} · kopā {n_t + n_db})", key="slp_h2h",
                  type="primary" if h2h else "secondary", disabled=nav_nevienas,
                  help=("Nav spēlējušas ne šosezon, ne iepriekšējās sezonās" + (f" · {nak_txt}" if nak_txt else "")) if nav_nevienas else
                       (f"Šosezon {n_t}, iepriekšējās sezonās {n_db} savstarpējās spēles" if n_db else None),
                  on_click=_sl_tog, args=("sl_logs", SL_H2H))
    if n_t == 0:
        st.markdown(f'<div class="h2h-nav">Savstarpējās: šosezon vēl nav spēlējušas{f" · {_html.escape(nak_txt)}" if nak_txt else ""}'
                    f'{f" · iepriekšējās sezonās {n_db} spēles" if n_db else ""}</div>', unsafe_allow_html=True)
    if h2h:
        with st.container(key="pgr_h2hv"):                # viena kopīga vietas izvēle: neviena = visas savstarpējās spēles
            for kods in (home, away):
                st.button(f"{kods} mājās", key=f"slh2h_{kods}", type="primary" if hv == kods else "secondary",
                          on_click=_sl_tog, args=("sl_h2h_vieta", kods))
        if n_db:
            with st.container(key="pgr_h2hsez"):          # šī sezona / visas sezonas (DB)
                for k_, nos_ in SL_H2H_APJOMI.items():
                    st.button(nos_, key=f"slh2hs_{k_}", type="primary" if apjoms == k_ else "secondary",
                              disabled=(k_ == "sezona" and n_t == 0),
                              on_click=lambda v_=k_: st.session_state.__setitem__("sl_h2h_apjoms", v_))

    rindas = sl_peldosie_html(home, away)
    if h2h:
        rindas += sl_h2h_kopsavilkums_html(home, away, h2h_visas, pd.concat([h2h_visas, h2h_db], ignore_index=True), h2h_rindas, apjoms)
    for grupa, metrikas in SALIDZ_METRIKAS:
        rindas += f'<div class="cmp-group">{_html.escape(T(grupa).upper())}</div>'
        for nos, pask, k, labak, dec in metrikas:
            rindas += sl_rinda_html(nos, pask, a.get(k) if a is not None else None, b.get(k) if b is not None else None, labak, dec)
    try:
        rindas += sl_celojums_html(home, away)              # ceļojuma faktors (virs pēdējām 5 spēlēm)
    except Exception:
        pass
    if h2h:                                               # savstarpējās: viens kopīgs saraksts (abām komandām tās ir tās pašas spēles)
        rindas += sl_h2h_saraksts_html(home, h2h_rindas)
    else:
        rindas += f'<div class="cmp-l5">{sl_pedejas5_html(home, "l")}{sl_pedejas5_html(away, "r")}</div>'
    st.markdown(f'<div class="cmp-wrap">{rindas}</div>', unsafe_allow_html=True)
    with st.container(key="cmp_skripts"):                 # peldošo logo skripts (neredzams; stabila vieta)
        try:
            import streamlit.components.v1 as components
            components.html(CMP_PELD_SKRIPTS, height=0)
        except Exception:
            pass


