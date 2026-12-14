# NHL stats – lapas/prognozes.py: lapa Predictions (prognozes, picks).
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

# ============================================================================
# LAPA: PROGNOZES
# ============================================================================
@st.cache_data(show_spinner=False)
def modela_dati(versija):
    """Modeļa spēļu tabula (DB + šī sezona), parametri un reitingi uz šodienu (kešots pēc datu versijas)."""
    raw_db, df_db = ielasit_db_visu(versija)
    raw_t, df_t, _ = ielasit_visu(versija)
    dalas = [x for x in (raw_db, raw_t) if x is not None and not x.empty]
    if not dalas:
        return None, None, None, None, None, None
    vg_d = [x for x in (da.ielasit_db_tabulu("vartsargi"), da.ielasit_tabulu("vartsargi")) if x is not None and not x.empty]
    p, meta = modelis.ielasit_parametrus()
    metieni, xmod = None, None
    if modelis.vajag_metienus(p):                          # metienus (xG) ielādē tikai, ja kalibrētais modelis tos izmanto
        import xg as xgm
        m_d = [x for x in (da.ielasit_db_tabulu("metieni"), da.ielasit_tabulu("metieni")) if x is not None and not x.empty]
        metieni = pd.concat(m_d, ignore_index=True) if m_d else None
        xmod = xgm.ielasit_modeli()
    raw_all = pd.concat(dalas, ignore_index=True)
    sez = int(raw_t["sezona"].max()) if raw_t is not None and not raw_t.empty else int(raw_all["sezona"].max())
    sp_d = [x for x in (da.ielasit_db_tabulu("speletaji"), da.ielasit_tabulu("speletaji")) if x is not None and not x.empty]
    g, mod, vr, vu, p = modelis.sagatavot(raw_all, pd.concat(vg_d, ignore_index=True) if vg_d else None, metieni, p,
                                          pd.Timestamp.now(tz=da.LV_TZ).tz_localize(None).normalize(), sez, xmod,
                                          speletaji=pd.concat(sp_d, ignore_index=True) if sp_d else None,   # sastāvs (kopš 10.12.2026)
                                          traumas=da.ielasit_tabulu("fantasy_espn"))
    rindas = pd.concat([x for x in (df_db, df_t) if x is not None and not x.empty], ignore_index=True).sort_values(["datums", "game_id"])
    return g, mod, (p, meta), rindas, vr, vu


def _speles_faktori(home, away, sakums):
    """Atpūta un ceļš katrai komandai pirms šīs spēles (aizvadītās + kalendārā ieplānotās spēles)."""
    out = {}
    for puse, kods in (("h", home), ("a", away)):
        pirms = komandas_speles_pirms(kods, pd.Timestamp(sakums))
        b2b = cels = 0
        if pirms:
            iepr = pirms[-1]
            dienas = (_et_datums(sakums) - _et_datums(iepr[0])).days
            b2b = int(dienas == 1)
            if dienas <= 2 and lokacijas is not None and lokacijas.attalums_km(iepr[1], home) >= modelis.GARS_CELS_KM:
                cels = 1
        out[f"b2b_{puse}"], out[f"cels_{puse}"] = b2b, cels
    return out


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

GK_IK = {
    "vartsargs": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" aria-hidden="true"><rect x="3.5" y="6" width="17" height="12" rx="2"/><path d="M3.5 10h17M9 6v12M15 6v12"/></svg>',
    "ok": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>',
    "br": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linejoin="round" aria-hidden="true"><path d="M12 4l9 16H3L12 4z"/><path d="M12 10v4.2M12 17v.4" stroke-linecap="round"/></svg>',
    "sastavs": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0M15.5 4.6a3.5 3.5 0 0 1 0 6.8M18 14.3a6.5 6.5 0 0 1 3.5 5.7"/></svg>',
    "info": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="8.5"/><path d="M12 11v5M12 8v.4"/></svg>',
}


def _gk_cips(teksts, veids="", ikona=None):
    ik = GK_IK.get(ikona or veids or "info", "")
    return f'<span class="gk-ch{(" " + veids) if veids else ""}">{ik}{_html.escape(teksts)}</span>'


def _tirgus_dati(home, away, pr):
    """Tirgus (Pinnacle bez uzcenojuma vai vidējais) šai spēlei: {"1x2": {...}, "ml": {...}, "tot": (līnija, tirgus over, modelis over)} vai None."""
    x = speles_koeficienti(home, away)
    if x is None or x["majas"].iloc[0] != home:          # kalendārā mājinieki ir pirmā komanda; drošībai pārbaude
        return None
    out = {}
    k = {izn: _pinnacle_vai_vid(x, "1x2", izn)[0] for izn in ("1", "X", "2")}
    if all(k.values()):
        out["1x2"] = modelis.tirgus_varbutibas(k)
    km = {izn: _pinnacle_vai_vid(x, "ml", izn)[0] for izn in ("1", "2")}
    if all(km.values()):
        out["ml"] = modelis.tirgus_varbutibas(km)
    tot = x[(x["tirgus"] == "tot") & (x["bukmeikers"] == "pinnacle")]
    if tot.empty:
        tot = x[x["tirgus"] == "tot"]
    if not tot.empty:
        lin = float(tot["linija"].mode().iloc[0])
        ko = {i: _pinnacle_vai_vid(x, "tot", i, lin)[0] for i in ("over", "under")}
        tvo = modelis.tirgus_varbutibas(ko) if all(ko.values()) else None
        mo = modelis.pilnas_speles_over(pr, lin)
        if tvo and mo is not None:
            out["tot"] = (lin, tvo["over"], mo)
    return {k_: v_ for k_, v_ in out.items() if v_} or None


def _starpiba_html(d):
    kl = " pl" if d >= 5 else (" mn" if d <= -5 else "")
    return f'<span class="d{kl}">{d:+.0f} pp</span>'


def prognozes_karte_html(home, away, sakums, tiesn_txt, pr, nor, mod, vartsargi=None, tirgus=None):
    """Spēles prognozes kartīte (jaunais dizains kopš v1.1.58): viesi pa kreisi, mājinieki pa labi; 1X2 josla; uzvarētājs ar OT un
    kopējie vārti pret tirgu; čipi – vārtsargi, sastāvs, atpūta, ceļš, H2H, tiesneši; "Visi tirgi" – visas līnijas un periodi."""
    e = _html.escape
    f = pr["faktori"]
    cipi = []
    if vartsargi:
        for kom, sar, stat in vartsargi:
            if sar:
                pid, vards, pv, _ = max(sar, key=lambda z: z[2])
                uzv = vards.split(" ")[-1] if vards else "?"
                if stat == "Confirmed":
                    cipi.append(_gk_cips(T(f"{kom} {uzv} ✓ apstiprināts"), "ok", "vartsargs"))
                else:
                    cipi.append(_gk_cips(T(f"{kom} {uzv} (gaidāms)" if stat else f"{kom} {uzv} ~{pv * 100:.0f}% pēc rotācijas"), "", "vartsargs"))
    fv_h, fv_a = f.get("vartsargi", (1.0, 1.0))
    if abs(fv_h - 1) >= 0.02 or abs(fv_a - 1) >= 0.02:
        cipi.append(_gk_cips(T(f"vārtsargu ietekme: {home} vārti {fv_h - 1:+.0%}, {away} vārti {fv_a - 1:+.0%}"), "", "vartsargs"))
    sk_h, sk_a, sd_h, sd_a, inf_h, inf_a = f.get("sastavs") or (1.0, 1.0, 0.0, 0.0, None, None)
    if abs(sk_h - 1) >= 0.02 or abs(sk_a - 1) >= 0.02:
        cipi.append(_gk_cips(T(f"sastāvs: {home} vārti {sk_h - 1:+.0%}, {away} vārti {sk_a - 1:+.0%}"),
                             "info" if max(sk_h, sk_a) > 1.02 and min(sk_h, sk_a) >= 0.98 else "", "sastavs"))
    for kom, inf, sd in ((home, inf_h, sd_h), (away, inf_a, sd_a)):
        if inf and inf["trukst"] and sd <= -5:                  # svarīgākie trūkstošie (pēc ierastā laika laukumā)
            iss = {"INJURY_RESERVE": "IR", "SUSPENSION": "SUSP", "DAY_TO_DAY": "DTD"}          # ESPN statuss īsi
            cipi.append(_gk_cips(T(f"{kom} trūkst: " + ", ".join(v + (f" ({iss.get(st_, st_)})" if st_ else "") for v, _, st_ in inf["trukst"][:3])), "br"))
    for kom, atsl in ((home, "b2b_h"), (away, "b2b_a")):
        if f[atsl]:
            cipi.append(_gk_cips(T(f"{kom}: otrā spēle pēc kārtas"), "br"))
    for kom, atsl in ((home, "cels_h"), (away, "cels_a")):
        if f[atsl]:
            cipi.append(_gk_cips(T(f"{kom}: garš ceļš")))
    if f["po"]:
        cipi.append(_gk_cips(T("play-off")))
    kh, ka, n_h2h = f["h2h"]
    if n_h2h and (abs(kh - 1) > 0.005 or abs(ka - 1) > 0.005):
        cipi.append(_gk_cips(T(f"H2H ({n_h2h} sp.): {home} {kh - 1:+.0%}, {away} {ka - 1:+.0%}")))
    if nor and abs(nor["tiesnesu_koef"] - 1) > 0.005:
        cipi.append(_gk_cips(T(f"tiesneši: noraidījumi {nor['tiesnesu_koef'] - 1:+.0%}")))

    tic = {"Augsta": ("", "High confidence"), "Vidēja": ("vid", "Medium confidence"), "Zema": ("zem", "Low confidence")}[pr["ticamiba"]]
    sak = pd.Timestamp(sakums)
    galva = (f'<div class="gk-h"><span><b>{sak:%H:%M}</b> · {e(i18n.datums(sak, "%d.%m."))}</span>'
             f'<span class="gk-tic {tic[0]}" title="{e(T("Mazākais šīs sezonas spēļu skaits abām komandām: {}", pr["n_min"]))}"><i></i>{e(T(tic[1]))}</span></div>')
    kom = (f'<div class="gk-t"><div class="gk-k"><img src="{e(da.logo_url(away))}" alt=""><span><b><span class="gl">{e(da.pilns_nosaukums(away))}</span>'
           f'<span class="gs">{e(away)}</span></b>'
           f'<small>{e(T("Viesi"))}</small></span></div>'
           f'<div class="gk-x"><b>{pr["la"]:.2f}<span>:</span>{pr["lh"]:.2f}</b><small>{e(T("Gaidāmie vārti"))}</small></div>'
           f'<div class="gk-k m"><img src="{e(da.logo_url(home))}" alt=""><span><b><span class="gl">{e(da.pilns_nosaukums(home))}</span>'
           f'<span class="gs">{e(home)}</span></b>'
           f'<small>{e(T("Mājās"))}</small></span></div></div>')
    x = pr["1x2"]
    kf = modelis.koeficients
    josla = (f'<div class="gk-p"><span>{e(T("{} uzvara", away))} <b>{x["2"] * 100:.0f}%</b><small>{kf(x["2"]):.2f}</small></span>'
             f'<span>{e(T("Neizšķirts"))} <b>{x["X"] * 100:.0f}%</b><small>{kf(x["X"]):.2f}</small></span>'
             f'<span>{e(T("{} uzvara", home))} <b>{x["1"] * 100:.0f}%</b><small>{kf(x["1"]):.2f}</small></span></div>'
             f'<div class="gk-j" title="{e(T("Pamatlaikā"))}"><i class="a" style="flex:{x["2"]:.4f}"></i><i class="x" style="flex:{x["X"]:.4f}"></i>'
             f'<i class="h" style="flex:{x["1"]:.4f}"></i></div>')
    tm = ""
    if tirgus and tirgus.get("1x2"):
        tv = tirgus["1x2"]
        dal = []
        for izn, nos in (("2", away), ("X", "X"), ("1", home)):
            d = (x[izn] - tv[izn]) * 100
            kl = "pl" if d >= 5 else ("mn" if d <= -5 else "")
            dal.append(f'{e(nos)} {tv[izn] * 100:.0f}% <span class="{kl}">({d:+.0f})</span>')
        tm = (f'<div class="gk-tm" title="{e(T("Tirgus varbūtības no Pinnacle koeficientiem bez uzcenojuma; iekavās – modelis mīnus tirgus, procentpunktos"))}">'
              f'{e(T("Tirgus pamatlaikā"))}: ' + " · ".join(dal) + "</div>")
    # flīzes: uzvarētājs ar OT (favorīts) un kopējie vārti
    o = pr["ar_ot"]
    fav, fk = (home, "1") if o["1"] >= o["2"] else (away, "2")
    if tirgus and tirgus.get("ml"):
        tml = tirgus["ml"][fk]
        v1 = (f'<b>{o[fk] * 100:.0f}%</b><span>{e(T("tirgus"))} {tml * 100:.0f}%</span>' + _starpiba_html((o[fk] - tml) * 100))
    else:
        v1 = f'<b>{o[fk] * 100:.0f}%</b><span>{e(T("taisnīgais koef."))} {kf(o[fk]):.2f}</span>'
    fl1 = f'<div class="gk-fl"><div class="u">{e(T("{} uzvara ar OT", fav))}</div><div class="v">{v1}</div></div>'
    if tirgus and tirgus.get("tot"):
        lin, tvo, mo = tirgus["tot"]
        v2 = (f'<b>{mo * 100:.0f}%</b><span>over {lin:g} · {e(T("tirgus"))} {tvo * 100:.0f}%</span>' + _starpiba_html((mo - tvo) * 100))
        u2 = T("Total goals (incl. OT)")
    else:
        t55 = pr["totali"][5.5]
        v2 = f'<b>{pr["lh"] + pr["la"]:.2f}</b><span>{e(T("gaidāmie vārti"))} · over 5.5 {t55["over"] * 100:.0f}%</span>'
        u2 = T("Total goals")
    fl2 = f'<div class="gk-fl"><div class="u">{e(u2)}</div><div class="v">{v2}</div></div>'
    flizes = f'<div class="gk-f">{fl1}{fl2}</div>'
    # visi tirgi (kā līdz šim)
    rinda = lambda nos, *v: f'<tr><td>{e(nos)}</td>' + "".join(f"<td>{_pk(z)}</td>" for z in v) + "</tr>"   # noqa: E731
    tot = "".join(rinda(f"Totāls {lin}", pr["totali"][lin]["over"], pr["totali"][lin]["under"]) for lin in (4.5, 5.5, 6.5))
    pm = pr["plus_minus"]
    pml = (rinda(f"{home} −1.5 / {away} +1.5", pm["1 −1.5"], pm["2 +1.5"]) + rinda(f"{away} −1.5 / {home} +1.5", pm["2 −1.5"], pm["1 +1.5"]))
    otl = rinda("Papildlaiks (jā / nē)", pr["papildlaiks"]["ja"], pr["papildlaiks"]["ne"]) if "papildlaiks" in pr else ""
    top = " ".join(f'<span class="pk-top">{s_}<small>{pv * 100:.0f}%</small></span>' for pv, s_ in pr["top"])
    per = "".join(f'<tr><td>{nr}. periods <small>({v["gaidami"]:.2f})</small></td>'
                  + "".join(f'<td>{_pk(v[lin]["over"])}</td>' for lin in (0.5, 1.5, 2.5)) + "</tr>" for nr, v in pr["periodi"].items())
    o_ = pr["ar_ot"]
    ar_ot = (f'<table class="pk-t"><tr><th>{e(T("Uzvarētājs ar OT"))}</th><th></th><th></th></tr>'
             f'<tr><td>{e(home)} / {e(away)}</td><td>{_pk(o_["1"])}</td><td>{_pk(o_["2"])}</td></tr></table>')
    nor_html = ""
    if nor:
        nor_html = (f'<div class="pk-sek"><div class="pk-h">Noraidījumi (minor, pamatlaiks)</div>'
                    f'<div class="pk-piez">Gaidāmie: <b>{nor["kopa"]:.1f}</b> ({home} {nor["majas"]:.1f} · {away} {nor["viesi"]:.1f}; '
                    f'līgā šosezon vidēji {2 * nor.get("liga", 0):.1f} spēlē)'
                    f'{" · " + e(tiesn_txt) if tiesn_txt else ""}</div>'
                    f'<table class="pk-t"><tr><th></th><th>Over</th><th>Under</th></tr>'
                    + "".join(rinda(f"Noraidījumi {lin}", v["over"], v["under"]) for lin, v in nor["totali"].items())
                    + "</table></div>")
    sikak = (f'<details class="pk-d"><summary><span class="ld-a">Visi tirgi ▾</span><span class="ld-z">Paslēpt ▴</span></summary>'
             f'<div class="pk-grid"><div class="pk-sek"><div class="pk-h">Vārti (pamatlaiks)</div>'
             f'<table class="pk-t"><tr><th></th><th>Over</th><th>Under</th></tr>{tot}</table>'
             f'<table class="pk-t"><tr><th>±1.5</th><th></th><th></th></tr>{pml}</table>'
             f'<table class="pk-t"><tr><th>Neizšķirts pamatlaikā</th><th></th><th></th></tr>{otl}</table>{ar_ot}'
             f'<div class="pk-piez">Ticamākie rezultāti: {top}</div></div>'
             f'<div class="pk-sek"><div class="pk-h">Periodi: over (gaidāmie vārti)</div>'
             f'<table class="pk-t"><tr><th></th><th>0.5</th><th>1.5</th><th>2.5</th></tr>{per}</table></div>{nor_html}</div></details>')
    c = f'<div class="gk-c">{"".join(cipi)}</div>' if cipi else ""
    return f'<div class="gk">{galva}{kom}{josla}{tm}{flizes}{c}{sikak}</div>'


@st.cache_data(show_spinner=False, ttl=900)
def _mpt_dati(versija):
    """Modelis pret tirgu uz aizvadītām spēlēm (prognozes_arhivs.csv): (arhīvs, vērtējums) vai (None, None)."""
    prog = da.ielasit_prognozu_arhivu()
    if prog is None:
        return None, None
    r = RAW_VISS if globals().get("RAW_VISS") is not None else RAW
    rez = pd.DataFrame({"game_id": r["game_id"].astype("int64"),
                        "hg": r[["home_p1", "home_p2", "home_p3"]].fillna(0).sum(axis=1), "ag": r[["away_p1", "away_p2", "away_p3"]].fillna(0).sum(axis=1),
                        "h_tot": r["home_total"], "a_tot": r["away_total"]})
    return prog, modelis.vertet_pret_tirgu(prog, rez)


def modelis_pret_tirgu_bloks():
    """Pārbaude uz aizvadītām spēlēm: prognozes un koeficienti, kas saglabāti PIRMS spēles (prognozes_arhivs.csv)."""
    prog, v = _mpt_dati(VERSIJA)
    if prog is None:
        st.caption("Arhīvs vēl ir tukšs. Tas sāks krāties pēc koeficientu ielādēm (3× dienā): katrā ielādē tiek saglabātas modeļa "
                   "prognozes un tā brīža koeficienti, lai vēlāk godīgi salīdzinātu ar rezultātiem.")
        return
    n = v.get("speles", 0)
    st.caption(f"Arhīvā: {prog['game_id'].nunique()} spēles ar prognozēm, no tām aizvadītas un novērtējamas: {n}.")
    if n == 0:
        return
    if n < 200:
        st.warning(f"Tikai {n} spēles – rezultāti vēl ir ļoti nejauši. Ticamus secinājumus var izdarīt pēc ~200–300 spēlēm.")
    lg = v["logloss"]
    st.markdown(
        f"**Precizitāte 1X2 pamatlaikā** (log loss, mazāk = labāk): modelis **{lg['modelis']:.4f}** · tirgus rītā (Pinnacle vai labākie ES koef.) "
        f"**{lg['tirgus_rits']:.4f}** · tirgus pirms spēles **{lg['tirgus_nosl']:.4f}** · modelis un tirgus uz pusēm **{lg['apvienots']:.4f}**.")
    rindas = [x for x in v["likmes"] if x.get("likmes")]
    if rindas:
        rtabula(pd.DataFrame({
            "Tirgus": [x["tirgus"] for x in rindas], "Starpība ≥": [f"{x['slieksnis'] * 100:.0f}%" for x in rindas],
            "Likmes": [x["likmes"] for x in rindas], "Uzvaras %": [x["uzvaras"] / x["likmes"] * 100 for x in rindas],
            "ROI Pinnacle %": [x["roi_pin"] * 100 for x in rindas], "ROI labākais %": [x["roi_lab"] * 100 for x in rindas],
            "CLV %": [x["clv"] * 100 for x in rindas], "Pārspēj noslēgumu %": [x["parspeja_noslegumu"] * 100 for x in rindas]}),
            hide_index=True, kartot=False,
            column_config={k: st.column_config.NumberColumn(format="%.1f") for k in ("Uzvaras %", "ROI Pinnacle %", "ROI labākais %", "CLV %", "Pārspēj noslēgumu %")},
            paskaidr={"Starpība ≥": "A simulated bet is “placed” if model probability × morning odds − 1 is at least this large",
                      "ROI Pinnacle %": "Profit per bet (flat stakes) at Pinnacle morning odds (1X2 – best EU odds, as Pinnacle does not offer 1X2)",
                      "ROI labākais %": "The same at the best morning odds among EU bookmakers",
                      "CLV %": "How much better the morning odds were than the last known before the game: + means the market later moved in the model's direction",
                      "Pārspēj noslēgumu %": "Share of bets (%) where the morning odds were higher than the last before the game"})
    st.caption("Svarīgākais rādītājs ir CLV: ja tas ilgtermiņā ir pozitīvs, modelis atrod informāciju, ko tirgus vēl nav ievērtējis. "
               "ROI uz maziem paraugiem ir ļoti nejaušs. Tā ir simulācija, nevis ieteikums likt likmes.")


def _modela_skaidrojums(p, meta):
    st.markdown(
        "- **Komandu stiprums:** uzbrukums un aizsardzība no visām spēlēm, ņemot vērā pretinieku (svērta Puasona regresija). "
        "Šīs sezonas spēles sver vairāk, iepriekšējās sezonas (DB) – mazāk; sezonas sākumā prognoze balstās galvenokārt uz DB.\n"
        "- **Korekcijas:** mājas priekšrocība, otrā spēle pēc kārtas, garš ceļš, play-off, H2H (ja pārbaude rāda, ka tā uzlabo), "
        "tiesneši – noraidījumiem.\n"
        "- **xG (paredzamie vārti):** ja kalibrēšana to izvēlas, komandu stiprums tiek rēķināts no vārtu un paredzamo vārtu sajaukuma "
        "(metienu vieta, leņķis, veids, atlēcieni), un vārtsarga kvalitāte – kā ielaistie vārti pret paredzamajiem (GSAx).\n"
        "- **Sākuma vārtsargs:** kad komanda paziņo vārtsargu (✓ apstiprināts, “gaidāms” – ļoti ticams; pārbaude ik 30 min vakarā), "
        "modelis izmanto viņu; līdz tam – ticamo vārtsargu pēc rotācijas (komandas pēdējās 10 spēles; otrajā spēlē pēc kārtas biežāk sāk otrs vārtsargs) "
        "un viņa glābšanas % vienādos sastāvos (pievilkts pie līgas vidējā) salīdzinājumā ar komandas parasto vārtsargu sajaukumu. "
        "Ietekmes stiprumu nosaka kalibrēšana.\n"
        "- **Neizšķirti:** neizšķirtu iespēja pamatlaikā tiek pielāgota šīs sezonas līdzšinējam līmenim (ja kalibrēšana to izvēlas); "
        "no tās izriet arī tirgus “Papildlaiks jā/nē”.\n"
        "- **Visi tirgi** ir no vienas pamatlaika rezultātu matricas (ar neizšķirtu korekciju; gaidāmo vārtu kopsumma piesardzīgi pievilkta "
        "pie līgas vidējā, ja pārbaude to rāda); “ar OT” – neizšķirta gadījumā pēc vēstures. "
        "Koeficients = 1 / varbūtība (taisnīgais, bez bukmeikera uzcenojuma).")
    if p.get("sastavs_savi") or p.get("sastavs_pret"):
        st.markdown(
            "- **Sastāvs:** gaidāmais sastāvs ir komandas iepriekšējās spēles sastāvs bez spēlētājiem, kurus ESPN atzīmējis kā OUT / IR "
            "(viņu vietā – aizvietotājs). Spēlētāja vērtība – viņa ierastais laiks laukumā (trenera vērtējums). Ja trūkst spēlētāju, kuri "
            "parasti spēlē daudz, komandas gaidāmie vārti samazinās un pretinieka – nedaudz palielinās; stiprumu nosaka pārbaude pret vēsturi.")
    if meta:
        mt, bz = meta.get("parbaude", {}), meta.get("baze", {})
        st.markdown(
            f"**Pārbaude pret vēsturi** ({str(meta.get('parbaudes_sezona'))[:4]}/{str(meta.get('parbaudes_sezona'))[6:]}, "
            f"{mt.get('speles', 0)} spēles, katra prognozēta tikai no datiem pirms tās): log loss 1X2 **{mt.get('logloss_1x2', float('nan')):.4f}** "
            f"(bāze no iepriekšējo sezonu biežumiem {bz.get('logloss_1x2', float('nan')):.4f}; mazāk = labāk), totāls 5.5 "
            f"**{mt.get('logloss_o55', float('nan')):.4f}** (bāze {bz.get('logloss_o55', float('nan')):.4f}); neizšķirti pamatlaikā "
            f"{mt.get('neizskirti_prog', 0):.1%} prognoze / {mt.get('neizskirti_fakt', 0):.1%} fakts; vidēji vārti "
            f"{mt.get('videji_varti_prog', 0):.2f} / {mt.get('videji_varti_fakt', 0):.2f}. "
            f"H2H korekcija: {'tiek lietota' if p.get('h2h_lietot') else 'netiek lietota (neuzlaboja prognozes)'}. Kalibrēts: {meta.get('izveidots', '')}.")
        kal = meta.get("kalibracija_1") or []
        if kal:
            rtabula(pd.DataFrame({"Mājinieku uzvara (prognoze)": [f"{k['no'] * 100:.0f}–{k['lidz'] * 100:.0f}%" for k in kal],
                                  "Spēles": [k["speles"] for k in kal], "Vidēji prognoze": [k["prognoze"] * 100 for k in kal],
                                  "Notika": [k["fakts"] * 100 for k in kal]}), hide_index=True, kartot=False,
                    column_config={"Vidēji prognoze": st.column_config.NumberColumn(format="%.0f"), "Notika": st.column_config.NumberColumn(format="%.0f")},
                    paskaidr={"Notika": "Share of these games (%) the home team actually won in regulation – the closer to the prediction, the better calibrated the model"})
    else:
        st.caption("The model has not been calibrated against history yet (python modelis.py --kalibret), default settings are used.")


def _prognozu_dienas():
    """Nākamās spēļu dienas (NHL datums, kā kalendārā) ar vēl nesāktām spēlēm: [(datums, etiķete, spēles DataFrame)], līdz 3 dienām."""
    if KAL is None or KAL.empty:
        return []
    nak = KAL[KAL["sakums_lv"] > pd.Timestamp.now(tz=da.LV_TZ)].sort_values("sakums_lv")
    nak = nak[nak["majas_komanda"].isin(modelis.NHL_KOMANDAS_SARAKSTS) & nak["viesu_komanda"].isin(modelis.NHL_KOMANDAS_SARAKSTS)]
    if nak.empty:
        return []
    d_ = pd.to_datetime(nak["datums"], errors="coerce").dt.date if "datums" in nak.columns else nak["sakums_lv"].dt.date
    sodien = datetime.datetime.now(da.LV_TZ).date()
    out = []
    for dat in sorted(d_.dropna().unique())[:3]:
        g = nak[d_ == dat]
        if dat == sodien:
            et = T("Tonight · {}", len(g))
        elif dat == sodien + timedelta(days=1):
            et = T("Tomorrow · {}", len(g))
        else:
            et = f"{i18n.datums(pd.Timestamp(dat), '%d.%m.')} · {len(g)}"
        out.append((str(dat), et, g))
    return out


# ============================================================================
# PROGNOZES → PICKS: likmes ar vērtību (picks.py) un vēsture "picks pret realitāti"
# ============================================================================
BK_NOS_PICKS = {"labakais": "best (EU)"}


def _bk_nos(bk):
    return BK_NOS_PICKS.get(bk) or BUKMEIKERU_NOS.get(bk, str(bk))


def picks_iestatijumi():
    """Lietotāja iestatījumi aktuālajiem picks (vēsturē vienmēr tiek lietoti standarta iestatījumi no picks.NOKLUSETIE
    un vēsturiskās pārbaudes faila). Min. EV un modeļa svars tiek mainīti tikai, ja lietotājs tos pārvieto."""
    n = picks.NOKLUSETIE
    mev0 = n["min_ev"] if not isinstance(n["min_ev"], dict) else float(n["min_ev"].get("ml", 0.04))
    w0 = float(n["modela_svars"].get("ml", 0.5))
    ml0 = max(n["max_likme"].values()) if isinstance(n["max_likme"], dict) else float(n["max_likme"])
    with st.expander("Algorithm settings (this view only)", expanded=False):
        c1, c2, c3 = st.columns(3)
        min_ev = c1.slider("Min. EV %", 1.0, 15.0, round(mev0 * 100, 1), 0.5, key="pk_min_ev",
                           help="Likme tiek ieteikta tikai, ja sagaidāmā vērtība ir vismaz tik liela (p × koef − 1). "
                                "Ja nepārvieto – katram tirgum tiek lietots vēsturiskajā pārbaudē izvēlētais slieksnis")
        min_p = c2.slider("Min. probability %", 5, 50, int(n["min_p"] * 100), 1, key="pk_min_p",
                          help="Excludes “miracles”: picks with a low model probability (high variance)")
        max_nov = c3.slider("Max. difference from market (pp)", 4, 25, int(n["max_novirze"] * 100), 1, key="pk_nov",
                            help="If the model strongly disagrees with the sharpest market (Pinnacle without margin), the model most likely does not know something")
        c4, c5, c6 = st.columns(3)
        kd = c4.slider("Kelly fraction", 0.1, 1.0, n["kelly_dala"], 0.05, key="pk_kelly",
                       help="Fraction of full Kelly (¼ = 0.25 – the professional standard, reduces swings and the impact of model errors)")
        max_l = c5.slider("Max. stake % of bankroll", 1.0, 5.0, round(ml0 * 100, 1), 0.5, key="pk_maxl",
                          help="If not moved – each market uses the backtest limit (2 % in observation mode)")
        uz_sp = c6.slider("Max. picks per game", 1, 3, int(n["max_uz_speli"]), 1, key="pk_uzsp",
                          help="1X2, incl. OT and ±1.5 on the same team are correlated bets – usually only one per game")
        c7, c8 = st.columns([1, 2])
        w_1x2 = c7.slider("Model weight (winner)", 0.0, 1.0, w0, 0.05, key="pk_w1x2",
                          help="1X2, uzvarētājs ar OT un ±1.5: lēmuma varbūtība = svars × modelis + (1 − svars) × tirgus. 1.0 = tikai modelis, "
                               "0.5 = puse modelis, puse tirgus. Ja nepārvieto – tiek lietots vēsturiskajā pārbaudē izvēlētais svars katram tirgum")
        tirgi = c8.multiselect("Tirgi", list(picks.TIRGU_NOS), default=list(n["tirgi"]), key="pk_tirgi",
                               format_func=lambda t: picks.TIRGU_NOS[t],
                               help="By default – markets that were profitable in the historical backtest (if a backtest was run)")
        vg_ = st.checkbox("Only with announced starting goalies", value=bool(n.get("prasit_vartsargus", True)), key="pk_vg",
                          help="A pick is selected only when both teams' goalies are Confirmed / Expected (the history works the same way)")
    cfg = {"min_p": min_p / 100, "max_novirze": max_nov / 100, "kelly_dala": kd,
           "max_uz_speli": uz_sp, "tirgi": tuple(tirgi), "prasit_vartsargus": vg_}
    if abs(max_l / 100 - ml0) > 1e-9:
        cfg["max_likme"] = max_l / 100
    if abs(min_ev / 100 - mev0) > 1e-9:
        cfg["min_ev"] = min_ev / 100
    if abs(w_1x2 - w0) > 1e-9:
        cfg["modela_svars"] = {**n["modela_svars"], "1x2": w_1x2, "ml": w_1x2, "pm": w_1x2}
    return cfg


def _vartsarga_txt(kom, vs, statuss):
    """'BOS: Jeremy Swayman ✓' – ticamākais sākuma vārtsargs un paziņojuma statuss."""
    vards = max(vs, key=lambda z: z[2])[1]
    zime = {"Confirmed": " ✓", "Expected": " " + i18n.T("(gaidāms)")}.get(statuss, " " + i18n.T("(nav paziņots)"))   # EN: (expected)
    return f"{kom}: {vards}{zime}"


def aktualie_kandidati(md, cfg):
    """Visas izvēles nākamajām spēlēm ar koeficientiem (pašreizējais modelis + pašreizējie koeficienti)."""
    k, meta = ielasit_koef(VERSIJA)
    if k is None or k.empty:
        return [], meta, 0
    k = k[k["sakums_lv"] > pd.Timestamp.now(tz=da.LV_TZ)]
    if k.empty:
        return [], meta, 0
    po_ids = set(KAL.loc[KAL.get("speles_tips", pd.Series("RS", index=KAL.index)).astype(str) == "PO", "game_id"]) if KAL is not None else set()
    visi = []
    for gid, x in k.groupby("game_id"):
        home, away, sak = x["majas"].iloc[0], x["viesi"].iloc[0], x["sakums_lv"].iloc[0]
        if home not in modelis.NHL_KOMANDAS_SARAKSTS or away not in modelis.NHL_KOMANDAS_SARAKSTS:
            continue
        try:
            pr, vs_h, st_h, vs_a, st_a = speles_prognoze(home, away, sak, int(gid in po_ids), md)
            spele = {"game_id": int(gid), "sakums_utc": str(x["sakums_utc"].iloc[0]), "majas": home, "viesi": away, "ticamiba": pr["ticamiba"],
                     "vartsargi": (st_h, st_a)}
            vtxt = " · ".join(_vartsarga_txt(kom, vs, s_) for kom, vs, s_ in ((away, vs_a, st_a), (home, vs_h, st_h)) if vs)
            visi += [dict(k_, vartsargi_txt=vtxt) for k_ in picks.kandidati(spele, picks.modela_varbutibas(pr, x), x, cfg)]
        except Exception:
            continue
    return visi, meta, k["game_id"].nunique()


def pick_karte_html(r, arh_atsl):
    e = _html.escape
    sak = pd.Timestamp(r["sakums_utc"]).tz_convert(da.LV_TZ)
    lin = None if pd.isna(r["linija"]) else r["linija"]
    saglabats = (int(r["game_id"]), r["tirgus"], str(r["iznakums"]), lin) in arh_atsl
    likme_v = r["likme_pct"] * picks.BANKROLLS
    p_t = "–" if pd.isna(r["p_tirgus"]) else f"{r['p_tirgus'] * 100:.0f}%"
    pin_t = "" if pd.isna(r["koef_pin"]) else f" · Pinnacle {r['koef_pin']:.2f}"
    vg_html = f'<div class="pc-s">Vārtsargi: {e(str(r["vartsargi_txt"]))}</div>' if r.get("vartsargi_txt") else ""
    w_ = r.get("modela_svars", 1.0)
    lem_t = ("Varbūtība, pēc kuras rēķināts EV un likme: " + ("tikai modelis" if w_ >= 1 else
             f"{w_ * 100:.0f}% modelis + {(1 - w_) * 100:.0f}% tirgus"))
    # EV zīmīte – vienā rindā ar spēles nosaukumu (agrāk absolūti augšējā labajā stūrī → šaurā kartītē pārklāja laiku)
    return (f'<div class="kpi pc"><div class="pc-h">'
            f'<div class="pc-t"><img src="{e(da.logo_url(r["viesi"]))}" alt="">{e(r["viesi"])} @ {e(r["majas"])}'
            f'<img src="{e(da.logo_url(r["majas"]))}" alt=""><span class="pc-d">{i18n.datums(sak, "%d.%m %H:%M")}</span></div>'
            f'<span class="pc-ev" title="Expected Value: p × (koef − 1) − (1 − p)">EV {r["ev"] * 100:+.1f}%</span></div>'
            f'<div class="pc-iz">{e(r["izvele"])}</div>'
            f'<div class="pc-k">{e(picks.TIRGU_NOS.get(r["tirgus"], r["tirgus"]))} · <b>{r["koef"]:.2f}</b> ({e(_bk_nos(r["bukmeikers"]))})'
            f'{pin_t}</div>'
            f'<div class="pc-r"><div title="Puasona modeļa varbūtība"><small>Modelis</small><b>{r["p_modelis"] * 100:.0f}%</b></div>'
            f'<div title="{e(lem_t)}"><small>Lēmums</small><b>{r["p_lemums"] * 100:.0f}%</b></div>'
            f'<div title="Tirgus taisnīgā varbūtība ({e(r["tirgus_avots"])} bez uzcenojuma)"><small>Tirgus</small><b>{p_t}</b></div>'
            f'<div title="¼ Kelly × ticamība, robežās 1–5 % bankrola"><small>Likme</small><b>{r["likme_pct"] * 100:.1f}%</b></div></div>'
            f'{vg_html}<div class="pc-s">Implied {r["implied"] * 100:.0f}% · ticamība: {e(str(r["ticamiba"]))} · Kelly (pilns) {r["kelly"] * 100:.1f}% · '
            f'{likme_v:.0f} no {picks.BANKROLLS:.0f} vien.'
            f'{" · ✓ saglabāts vēsturē" if saglabats else ""}</div></div>')


def picks_aktualie(md):
    cfg = picks_iestatijumi()
    if picks.PARBAUDE and not picks.NOKLUSETIE["tirgi"]:
        st.warning("No market was profitable in the historical backtest – the algorithm does not suggest picks right now (see History → Historical backtest).")
    visi, meta, n_sp = aktualie_kandidati(md, cfg)
    if not n_sp:
        st.info("There are currently no upcoming games with odds. Odds are loaded 3× a day (~09:00, ~16:30, ~23:00) for 3 days ahead.")
        return
    pk = picks.atlasit(visi, cfg)
    der = sum(1 for x in visi if x["der"])
    gaida_vg = sum(1 for x in visi if str(x.get("iemesls", "")).startswith("der, bet gaida"))
    kopa = float(pk["likme_pct"].sum()) if not pk.empty else 0.0
    ielade = ""
    if meta and meta.get("ielade"):
        try:
            ielade = f" · koeficienti: {pd.Timestamp(meta['ielade']).tz_convert(da.LV_TZ):%d.%m %H:%M}"
        except Exception:
            pass
    st.markdown('<div class="kpi-grid">' + "".join(
        f'<div class="kpi"><div class="kpi-l">{l}</div><div class="kpi-v">{v}</div><div class="kpi-s">{s_}</div></div>' for l, v, s_ in (
            ("Spēles ar koeficientiem", n_sp, f"novērtētas {len(visi)} izvēles{ielade}"),
            ("Ar pietiekamu vērtību", der, "izturēja visus filtrus" + (f" · vēl {gaida_vg} gaida vārtsargus" if gaida_vg else "")),
            ("Picks", len(pk), "pēc korelācijas filtra (spēlē)"),
            ("Kopējā likme", f"{kopa * 100:.1f}%", f"bankrola · {kopa * picks.BANKROLLS:.0f} no {picks.BANKROLLS:.0f} vien.")))
        + "</div>", unsafe_allow_html=True)
    arh = picks.ielasit_arhivu(str(da.DATU_MAPE / "picks_arhivs.csv"))
    arh_atsl = {(int(r.game_id), str(r.tirgus), str(r.iznakums), None if pd.isna(r.linija) else round(float(r.linija), 2)) for r in arh.itertuples()}
    if pk.empty:
        st.markdown('<div class="fk-liga">Šobrīd neviena izvēle neiztur filtrus – tas ir normāli: profesionāls spēlētājs liek likmes tikai tad, '
                    'kad ir vērtība. Iemeslus var redzēt zemāk.</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="pc-grid">' + "".join(pick_karte_html(r, arh_atsl) for _, r in pk.sort_values("sakums_utc").iterrows())
                    + "</div>", unsafe_allow_html=True)
    with st.expander(f"Visas novērtētās izvēles ({len(visi)}) un kāpēc tās netika izvēlētas"):
        if visi:
            d = pd.DataFrame(visi).sort_values("ev", ascending=False)
            atl = set(zip(pk["game_id"], pk["tirgus"], pk["iznakums"], pk["linija"].map(picks._lin))) if not pk.empty else set()
            d["Statuss"] = [("✓ pick" if (g_, t_, i_, picks._lin(l_)) in atl else ("qualifies (another pick in this game)" if d_ else iem))
                            for g_, t_, i_, l_, d_, iem in zip(d["game_id"], d["tirgus"], d["iznakums"], d["linija"], d["der"], d["iemesls"])]
            rtabula(pd.DataFrame({
                "Spēle": d["viesi"] + " @ " + d["majas"], "Izvēle": d["izvele"], "Koef.": d["koef"], "Bukmeikers": d["bukmeikers"].map(_bk_nos),
                "Modelis %": d["p_modelis"] * 100, "Lēmums %": d["p_lemums"] * 100, "Tirgus %": d["p_tirgus"] * 100, "EV %": d["ev"] * 100,
                "Statuss": d["Statuss"]}),
                hide_index=True, column_config={"Koef.": st.column_config.NumberColumn(format="%.2f"),
                                                **{k_: st.column_config.NumberColumn(format="%.1f") for k_ in ("Modelis %", "Lēmums %", "Tirgus %", "EV %")}},
                paskaidr={"Tirgus %": "Fair probability from Pinnacle (or average) odds without the margin",
                          "Statuss": "✓ pick – suggested bet; otherwise – why the pick was not suggested",
                          "Lēmums %": "Probability used for EV: 1X2, incl. OT and ±1.5 – model pulled toward the market (weight in settings), totals – model",
                          "EV %": "Expected value at the best available odds: p × (odds − 1) − (1 − p), p – decision probability"})
    with st.expander("How picks are selected"):
        n = picks.NOKLUSETIE
        ml_txt = f"{(max(n['max_likme'].values()) if isinstance(n['max_likme'], dict) else n['max_likme']) * 100:.0f}"
        ev_txt = (" / ".join(f"{T(picks.TIRGU_NOS.get(t_, t_))} {v_ * 100:.0f}%" for t_, v_ in n["min_ev"].items())
                  if isinstance(n["min_ev"], dict) else f"{n['min_ev'] * 100:.0f}%")
        st.markdown(
            "1. **Implied probability** = 1 / koeficients – ko paredz bukmeikers (ar uzcenojumu). **Tirgus taisnīgā varbūtība** – Pinnacle "
            "(asākais tirgus) koeficienti bez uzcenojuma; ja Pinnacle nav – vidējais.\n"
            "2. **Koeficients likmei** – labākais ES bukmeikeru koeficients, bet ne vairāk kā +10 % virs Pinnacle (lielāka atšķirība parasti ir novecojis koeficients).\n"
            "3. **Lēmuma varbūtība** p = svars × modelis + (1 − svars) × tirgus: uzvarētāja tirgiem (1X2, ar OT, ±1.5) svars "
            f"{n['modela_svars']['1x2']:g} (modelis sistemātiski vērtē autsaiderus augstāk par tirgu; visi trīs nāk no tā paša vārtu sadalījuma), "
            "totāliem – tikai modelis. "
            "**EV** = p × (koef − 1) − (1 − p).\n"
            f"4. **Filtri:** EV ≥ {ev_txt}, varbūtība ≥ {n['min_p'] * 100:.0f}%, koeficients ≤ {n['max_koef']:g}, "
            f"modelis nedrīkst atšķirties no tirgus vairāk par {n['max_novirze'] * 100:.0f} pp (tad visticamāk modelis kaut ko nezina – traumas, sastāvs) "
            "un tam jābūt optimistiskākam par taisnīgo tirgu.\n"
            "5. **Vārtsargi:** pick tiek atlasīts tikai, kad abu komandu sākuma vārtsargi ir paziņoti (Confirmed / Expected). "
            "Kad vārtsargi tiek paziņoti, darbplūsma ielādē jaunus koeficientus un picks tiek pārrēķināti.\n"
            "6. **Korelācija:** vienā spēlē tikai viena izvēle (ar lielāko EV).\n"
            f"7. **Likme:** Kelly f* = (p × koef − 1) / (koef − 1); tiek likts ¼ Kelly × ticamība (Augsta 1 / Vidēja 0.75 / Zema 0.5), "
            f"robežās {n['min_likme'] * 100:.0f}–{ml_txt}% bankrola (novērošanas režīmā esošam tirgum max {picks.NOVEROSANAS_MAX_LIKME * 100:.0f}%); vienā dienā kopā ne vairāk par {n['max_dienas_risks'] * 100:.0f}%.\n\n"
            "Vēsture tiek krāta automātiski (darbplūsma “NHL Odds”, 3× dienā) ar standarta iestatījumiem; iestatījumi augstāk maina tikai šo skatu.")
    st.caption("Picks ir matemātisks novērtējums, nevis garantija vai ieteikums likt likmes. Ticamus secinājumus par algoritmu var izdarīt tikai pēc "
               "vairākiem simtiem likmju (skat. Vēsture – īpaši CLV).")


@st.cache_data(show_spinner=False)
def picks_vesture_dati(versija):
    arh = picks.ielasit_arhivu(str(da.DATU_MAPE / "picks_arhivs.csv"))
    raw_ = globals().get("RAW_VISS")
    raw_ = RAW if raw_ is None else raw_
    return picks.rezultati(arh, raw_)


def _bankrola_svg(a):
    """Virtuālā bankrola līkne (Kelly likmes) pa izšķirtajām likmēm laika secībā.
    Uzejot ar peli (telefonā – pieskaroties) uz jebkuru vietu līknē, redzama attiecīgā likme un bankrols pēc tās."""
    x = a[a["rezultats"].isin(["W", "L", "P"])].sort_values(["sakums_utc", "game_id"])
    if len(x) < 2:
        return ""
    e = _html.escape
    B = picks.BANKROLLS
    y = np.concatenate([[B], B + x["pelna_bank"].cumsum().to_numpy()])
    n = len(y)
    lo, hi = min(y.min(), B), max(y.max(), B)
    pad = (hi - lo) * 0.08 or 1.0
    lo, hi = lo - pad, hi + pad
    w, h = 600, 130
    ypc = lambda v: (hi - v) / (hi - lo) * 100                                              # noqa: E731
    xs = [i / (n - 1) * w for i in range(n)]
    pts = " ".join(f"{xs[i]:.1f},{ypc(v) * h / 100:.1f}" for i, v in enumerate(y))
    y0 = ypc(B) * h / 100
    kr = "#16a34a" if y[-1] >= B else "#dc2626"
    svg = (f'<svg viewBox="0 0 {w} {h}" preserveAspectRatio="none" role="img" aria-label="Bankrola līkne">'
           f'<polygon points="0,{y0:.1f} {pts} {w},{y0:.1f}" fill="{kr}" fill-opacity=".08"/>'
           f'<line x1="0" y1="{y0:.1f}" x2="{w}" y2="{y0:.1f}" stroke="currentColor" stroke-opacity=".3" stroke-dasharray="4 4" vector-effect="non-scaling-stroke"/>'
           f'<polyline points="{pts}" fill="none" stroke="{kr}" stroke-width="2" stroke-linejoin="round" vector-effect="non-scaling-stroke"/></svg>')
    # ass: maksimums, sākuma bankrols, minimums (bez pārklāšanās)
    ass = [(y.max(), f"{y.max():.0f}"), (B, f"{B:.0f}"), (y.min(), f"{y.min():.0f}")]
    ylab, bij = "", []
    for v, t in ass:
        if all(abs(ypc(v) - p_) > 12 for p_ in bij):
            bij.append(ypc(v))
            ylab += f'<span class="bk-y" style="top:{ypc(v):.1f}%">{t}</span>'
    sak = pd.to_datetime(x["sakums_utc"], utc=True).dt.tz_convert(da.LV_TZ).to_list()
    rk = {"W": ("#16a34a", "Uzvara"), "L": ("#dc2626", "Loss"), "P": ("#64748b", "Push")}
    solis = 100 / (n - 1)
    joslas = []
    for i in range(n):
        if i == 0:
            saturs = f'<div class="bk-h">SĀKUMS</div><div class="bk-b">Bankrols {B:.0f}</div>'
        else:
            r = x.iloc[i - 1]
            k_, rt = rk.get(r["rezultats"], ("#64748b", ""))
            gala = f' · {e(str(r["gala"]))}' if isinstance(r.get("gala"), str) and r["gala"] else ""
            saturs = (f'<div class="bk-h">#{i} · {sak[i - 1]:%d.%m %H:%M}</div>'
                      f'<div>{e(str(r["viesi"]))} @ {e(str(r["majas"]))}</div>'
                      f'<div><b>{e(str(r["izvele"]))}</b> @ {float(r["koef"]):.2f} · likme {float(r["likme_pct"]) * 100:.1f}%</div>'
                      f'<div><b style="color:{k_}">{rt}</b>{gala} · {float(r["pelna_bank"]):+.1f} vien.</div>'
                      f'<div class="bk-b">Bankrols {y[i]:.0f} <small style="opacity:.6;font-weight:600">({y[i] - B:+.0f})</small></div>')
        poz = "pa-k" if i < n * 0.2 else "pa-l" if i > n * 0.8 else ""
        kr_i = rk.get(x.iloc[i - 1]["rezultats"], (kr,))[0] if i else kr
        joslas.append(f'<div class="bk-s" tabindex="0" style="left:{i * solis - solis / 2:.3f}%;width:{solis:.3f}%;--bk-k:{kr_i}">'
                      f'<i></i><b style="top:{ypc(y[i]):.1f}%"></b><div class="bk-t {poz}">{saturs}</div></div>')
    return f'<div class="bk">{ylab}<div class="bk-g">{svg}{"".join(joslas)}</div></div>'


def picks_vesture():
    a = picks_vesture_dati(VERSIJA)
    if a is None or a.empty:
        st.info("Vēsture vēl ir tukša. Picks tiek saglabāti automātiski pēc katras koeficientu ielādes (3× dienā), un rezultāti "
                "tiem tiek pievienoti, tiklīdz spēle ir aizvadīta.")
        return
    with st.container(key="frinda_pkv"):
        tirgus_f = sledzis("Tirgus", list(picks.TIRGU_NOS), "Visi", key="pkv_t")
        stat_f = sledzis("Statuss", ["Izšķirti", "Gaida"], "Visi", key="pkv_s")
    x = a if tirgus_f == "Visi" else a[a["tirgus"] == tirgus_f]
    k = picks.kopsavilkums(x)
    e = _html.escape
    if k.get("likmes", 0):
        bank = picks.BANKROLLS + k["pelna_bank"]
        kartes = [
            ("Picks (settled)", f"{k['likmes']}", f"{k['uzvaras']}-{k['zaud']}-{k['atgriezti']} (W-L-P) · gaida {k['gaida']}"),
            ("Hits", f"{k['uzvaras'] / max(1, k['uzvaras'] + k['zaud']) * 100:.0f}%", f"vidēji lēmuma varbūtība {k['vid_p'] * 100:.0f}% · koef. {k['vid_koef']:.2f}"),
            ("ROI (vienādas likmes)", f"{k['roi_vien'] * 100:+.1f}%", f"{k['pelna_vien']:+.2f} vien. · vidējais EV {k['vid_ev'] * 100:+.1f}%"),
            ("Bankroll (Kelly)", f"{bank:.0f}", f"no {picks.BANKROLLS:.0f} · {k['pelna_bank']:+.0f} vien. ({k['roi_bank'] * 100:+.1f}% no likmēm)"),
            ("CLV", "–" if pd.isna(k["clv"]) else f"{k['clv'] * 100:+.1f}%",
             "–" if pd.isna(k["clv_poz"]) else f"pozitīvs {k['clv_poz'] * 100:.0f}% picks · koef. pret tirgu pirms spēles"),
        ]
        st.markdown('<div class="kpi-grid">' + "".join(
            f'<div class="kpi"><div class="kpi-l">{e(l)}</div><div class="kpi-v">{e(v)}</div><div class="kpi-s">{e(s_)}</div></div>' for l, v, s_ in kartes)
            + "</div>" + _bankrola_svg(x), unsafe_allow_html=True)
        if k["likmes"] < 200:
            st.caption(f"Tikai {k['likmes']} izšķirtas likmes – ROI vēl ir ļoti nejaušs (svārstības ±{100 / max(1, k['likmes']) ** 0.5:.0f}%). "
                       "Ticamākais agrīnais rādītājs ir CLV: vai mūsu koeficients bija labāks par tirgus taisnīgo koeficientu tieši pirms spēles.")
    else:
        st.markdown(f'<div class="fk-liga">Izšķirtu picks vēl nav · gaida rezultātu: {k.get("gaida", 0)}</div>', unsafe_allow_html=True)
    # pa tirgiem
    iz = a[a["rezultats"].isin(["W", "L", "P"])]
    if not iz.empty and tirgus_f == "Visi" and iz["tirgus"].nunique() > 1:
        t = iz.groupby("tirgus").agg(n=("rezultats", "size"), w=("rezultats", lambda s_: (s_ == "W").sum()), roi=("pelna_vien", "mean"),
                                     ev=("ev", "mean"), clv=("clv", "mean"))
        rtabula(pd.DataFrame({"Tirgus": [picks.TIRGU_NOS.get(i, i) for i in t.index], "Picks": t["n"].to_numpy(),
                              "Uzvaras %": (t["w"] / t["n"] * 100).to_numpy(), "ROI %": (t["roi"] * 100).to_numpy(),
                              "Vid. EV %": (t["ev"] * 100).to_numpy(), "CLV %": (t["clv"] * 100).to_numpy()}),
                hide_index=True, kartot=False,
                column_config={k_: st.column_config.NumberColumn(format="%.1f") for k_ in ("Uzvaras %", "ROI %", "Vid. EV %", "CLV %")})
    # saraksts: jaunākās augšā
    y = x.copy()
    if stat_f == "Izšķirti":
        y = y[y["rezultats"].isin(["W", "L", "P"])]
    elif stat_f == "Gaida":
        y = y[y["rezultats"].isna()]
    if y.empty:
        st.info("No picks in this selection.")
        return
    y = y.sort_values(["sakums_utc", "game_id"], ascending=False)
    sak = pd.to_datetime(y["sakums_utc"], utc=True).dt.tz_convert(da.LV_TZ)
    rez_html = {"W": '<span class="pr-w">W</span>', "L": '<span class="pr-l">L</span>', "P": '<span class="pr-p">P</span>'}

    def gala_html(gid, gala):
        if not gala:
            return HtmlSuna('<span class="fb"></span>–')
        return HtmlSuna(f'<span class="fb"></span><a href="{e(speles_saite(gid))}" target="_blank" rel="noopener">{e(gala)}</a>')
    tab = pd.DataFrame({
        "Datums": [i18n.datums(s_, "%d.%m %H:%M") for s_ in sak], "Spēle": (y["viesi"] + " @ " + y["majas"]).to_numpy(), "Izvēle": y["izvele"].to_numpy(),
        "Koef.": pd.to_numeric(y["koef"]).to_numpy(), "Modelis %": (y["p_modelis"] * 100).to_numpy(),
        "Lēmums %": (pd.to_numeric(y["p_lemums"], errors="coerce").fillna(y["p_modelis"]) * 100).to_numpy(), "EV %": (y["ev"] * 100).to_numpy(),
        "Likme %": (y["likme_pct"] * 100).to_numpy(),
        "Rezultāts": [HtmlSuna('<span class="fb"></span>' + rez_html.get(r_, "–")) if isinstance(r_, str) else HtmlSuna('<span class="fb"></span>gaida')
                      for r_ in y["rezultats"]],
        "Gala": [gala_html(g_, gl) for g_, gl in zip(y["game_id"], y["gala"])],
        "Peļņa (vien.)": y["pelna_bank"].to_numpy(), "CLV %": (y["clv"] * 100).to_numpy()})
    rtabula(tab, hide_index=True,
            column_config={"Koef.": st.column_config.NumberColumn(format="%.2f"), "Modelis %": st.column_config.NumberColumn(format="%.0f"),
                           "Lēmums %": st.column_config.NumberColumn(format="%.0f"), "EV %": st.column_config.NumberColumn(format="%+.1f"), "Likme %": st.column_config.NumberColumn(format="%.1f"),
                           "Peļņa (vien.)": st.column_config.NumberColumn(format="%+.1f"), "CLV %": st.column_config.NumberColumn(format="%+.1f")},
            paskaidr={"Izvēle": "The bet the algorithm selected (saved before the game, not changed later)",
                      "Koef.": "Odds at the time of selection (best available EU bookmaker odds)",
                      "Lēmums %": "Probability used for EV and stake (1X2, incl. OT, ±1.5 – model pulled toward the market)",
                      "EV %": "Expected value at the time of selection", "Likme %": "Share of bankroll (¼ Kelly × confidence, 1–5 %)",
                      "Rezultāts": "W – win, L – loss, P – push (stake returned); totals and ±1.5 – full game incl. OT/SO, 1X2 – regulation",
                      "Gala": "Final score (home:away); link to the game summary",
                      "Peļņa (vien.)": f"Peļņa vienībās ar Kelly likmi (bankrols {picks.BANKROLLS:.0f})",
                      "CLV %": "Our odds vs the market's fair odds at the last load before the game: + = we beat the closing line"})
    st.download_button("Download history (CSV)", data=a.to_csv(index=False).encode("utf-8"), file_name="nhl_picks_vesture.csv",
                       mime="text/csv", key="picks_csv")


def picks_parbaudes_bloks():
    """Vēsturiskās pārbaudes rezultāts (picks.py --parbaude → sezonas/vesture/picks_parametri.json)."""
    d = picks.PARBAUDE
    if not d:
        st.caption("Vēsturiskā pārbaude vēl nav veikta. Lokāli: `python vesturiskie_koef.py` (iepriekšējo sezonu koeficienti), tad "
                   "`python picks.py --parbaude` → `sezonas/vesture/picks_parametri.json` (augšupielādē GitHub). Līdz tam tiek lietoti "
                   "noklusējuma iestatījumi, kas nav pārbaudīti pret vēsturi.")
        return
    sez = lambda x: f"{str(x)[:4]}/{str(x)[6:]}"                                                    # noqa: E731
    st.markdown(f"Parametri izvēlēti uz **{', '.join(sez(x) for x in d.get('apmacibas_sezonas', []))}**, godīgi pārbaudīti uz "
                f"**{sez(d.get('parbaudes_sezona'))}** (katra spēle prognozēta tikai no datiem pirms tās). Koeficienti: {d.get('avots', '')}. "
                f"Izveidots: {d.get('izveidots', '')}.")
    if d.get("bez_nopludes"):
        st.caption(f"Bez noplūdes: modeļa iestatījumi – {d.get('modela_parametri')}; xG modelis – {d.get('xg_modelis')}. "
                   "Pārbaudes sezona netika izmantota ne parametru izvēlē, ne modeļa kalibrēšanā.")
    elif d.get("modela_parametri"):
        st.caption(f"⚠ Pārbaudes sezona var būt daļēji izmantota modeļa kalibrēšanā ({d.get('modela_parametri')}; xG – {d.get('xg_modelis')}).")
    rindas = []
    for t, x in (d.get("tirgi") or {}).items():
        a_, b_ = x.get("apmaciba") or {}, x.get("parbaude") or {}
        lim = x.get("limenis") or ("pilns" if x.get("iesl") else "izslēgts")
        statuss = {"pilns": "✓ on", "novērošana": "◐ observation (max 2 % stake)"}.get(lim, f"izslēgts – {x.get('iemesls', '')}")
        k_ = x.get("kopa") or {}
        rindas.append({"Tirgus": picks.TIRGU_NOS.get(t, t), "Statuss": statuss,
                       "Modeļa svars": x.get("svars"), "Min. EV %": (x["min_ev"] * 100) if x.get("min_ev") is not None else None,
                       "Apmācība: likmes": a_.get("likmes"), "Apmācība: ROI %": a_["roi"] * 100 if a_.get("likmes") else None,
                       "Pārbaude: likmes": b_.get("likmes"), "Pārbaude: ROI %": b_["roi"] * 100 if b_.get("likmes") else None,
                       "± (1 SE) %": b_["se"] * 100 if b_.get("likmes") else None,
                       "Kopā: ROI %": k_["roi"] * 100 if k_.get("likmes") else None})
    if rindas:
        rtabula(pd.DataFrame(rindas), hide_index=True, kartot=False,
                column_config={k_: st.column_config.NumberColumn(format="%.1f") for k_ in ("Min. EV %", "Apmācība: ROI %", "Pārbaude: ROI %", "± (1 SE) %", "Kopā: ROI %")},
                paskaidr={"Modeļa svars": "Decision probability = weight × model + (1 − weight) × market",
                          "Apmācība: ROI %": "Flat stakes at closing odds in the seasons used to choose the parameters",
                          "Pārbaude: ROI %": "The same in the latest season, which was not used for parameter selection (the honest result)",
                          "± (1 SE) %": "Standard error: the ROI randomness margin – if ROI is smaller than this, the result may be random",
                          "Kopā: ROI %": "All seasons together (for information; optimistic, because the settings were chosen as the best on the training part)",
                          "Statuss": "✓ on – profitable in both stages and test-season ROI > 1 standard error; ◐ observation – profitable in both stages but not yet reliable, stakes max 2 %"})
    b = d.get("bankrols_parbaudes_sezona") or {}
    tirgi = (d.get("parametri") or {}).get("tirgi") or []
    if tirgi:
        st.caption(f"Pilns algoritms pārbaudes sezonā (1 pick spēlē, ¼ Kelly): bankrols {picks.BANKROLLS:.0f} → {b.get('bankrols', 0):.0f}, "
                   f"{b.get('likmes', 0)} likmes, lielākais kritums {b.get('max_kritums', 0) * 100:.0f}%. 1X2 pamatlaikā vēsturē nav "
                   "koeficientu – tas seko tirgum “Uzvarētājs (ar OT)”.")
    else:
        st.warning("Vēsturiskajā pārbaudē neviens tirgus nebija pelnošs pret noslēguma koeficientiem – Picks vēsturē netiek krāti. "
                   "Iestatījumos tirgus var ieslēgt skatam, bet ilgtermiņā tas nozīmē zaudējumu.")


def lapa_picks(md):
    if picks is None:
        st.info("This section needs the file picks.py.")
        return
    with st.container(key="frinda_pks"):
        skats = izvele("Picks", ["Aktuālie", "Vēsture"], key="pk_skats")
    if skats == "Vēsture":
        picks_vesture()
        with st.expander("Historical backtest (previous seasons)"):
            picks_parbaudes_bloks()
    else:
        picks_aktualie(md)


def speles_prognoze(home, away, sak, po, md):
    """Modeļa prognoze vienai nākamajai spēlei (ar atpūtu, ceļu un ticamajiem / paziņotajiem vārtsargiem): (pr, vs_h, st_h, vs_a, st_a)."""
    g, mod, (p, _), _, vr, vu = md
    fk = _speles_faktori(home, away, sak)
    vs_h = modelis.ticamie_vartsargi(vr, home, fk["b2b_h"], vu) if vr is not None else []
    vs_a = modelis.ticamie_vartsargi(vr, away, fk["b2b_a"], vu) if vr is not None else []
    svs = da.ielasit_sakuma_vartsargus()                           # paziņotie sākuma vārtsargi aizstāj rotāciju
    vs_h, st_h = modelis.apstiprinatie_vartsargi(vs_h, vr, home, *da.sakuma_vartsargs(svs, home, away, home, sak), vu)
    vs_a, st_a = modelis.apstiprinatie_vartsargi(vs_a, vr, away, *da.sakuma_vartsargs(svs, home, away, away, sak), vu)
    pr = modelis.prognoze(mod, g, home, away, p, po=po, vg_h=modelis.sagaidama_attieciba(vs_h),
                          vg_a=modelis.sagaidama_attieciba(vs_a), **fk)
    return pr, vs_h, st_h, vs_a, st_a


def lapa_prognozes():
    md = modela_dati(da.modela_versija())                # pārrēķina tikai, kad mainās spēles / vārtsargi / metieni / iestatījumi
    SADALAS = ["Spēles", "Picks", "Modelis pret tirgu"]
    dienas = _prognozu_dienas()
    with st.container(key="galva_prog"):
        st.markdown(lapas_galva("Modelis", "Prognozes", "Puasona modelis ar vārtsargiem, atpūtu, ceļu un sastāviem · "
                                "taisnīgais koeficients = 1 / varbūtība · pamatlaiks"), unsafe_allow_html=True)
        with st.container(key="gdala_prog"):
            sadala = _izv_vertiba("prog_sad2", SADALAS, "Spēles")
            if sadala == "Spēles" and dienas:
                etik = {d: et for d, et, _ in dienas}     # pogu redzamie nosaukumi (vērtība – datums)
                diena = izvele("", list(etik), key="prog_diena", etiketes=etik)
            else:
                diena = None
            izvele("", SADALAS, key="prog_sad2")
    if md[1] is None:
        st.info("The model has no data yet (neither this season nor DB).")
        return
    g, mod, (p, meta), rindas, vr, vu = md
    if sadala == "Picks":
        lapa_picks(md)
        return
    if sadala == "Modelis pret tirgu":
        with st.container(key="karte_mpt"):
            st.markdown(f'<div class="kg-v">{_html.escape(T("Modelis pret tirgu (reālās spēles)"))}</div>', unsafe_allow_html=True)
            modelis_pret_tirgu_bloks()
        return
    if KAL is None or KAL.empty:
        st.warning("Schedule not found (sezonas/nhl_kalendars.csv).")
        return
    if not dienas:
        st.info("There are no upcoming games in the schedule right now.")
        return
    speles = next((gg for d, _, gg in dienas if d == diena), dienas[0][2])

    # ---- prognozes izvēlētajai dienai (vajag jau KPI kartītēm) ----
    kartites, brid_kom, vg_apst, vg_kopa, starpibas = [], 0, 0, 0, []
    for _, r in speles.iterrows():
        home, away, sak = r["majas_komanda"], r["viesu_komanda"], r["sakums_lv"]
        po = int(str(r.get("speles_tips", "RS")) == "PO")
        pr, vs_h, st_h, vs_a, st_a = speles_prognoze(home, away, sak, po, md)
        vardi, ref_pr, liga_kopa = speles_tiesnesi(r["game_id"])
        tk = (ref_pr["kopa"] / liga_kopa) if (vardi and ref_pr is not None and liga_kopa and pd.notna(ref_pr["kopa"])) else 1.0
        nor = modelis.noraidijumi(rindas, home, away, p=p, tiesnesu_koef=tk, tips="PO" if po else "RS")
        tiesn_txt = ("Tiesneši: " + ", ".join(vardi)) if vardi else "referees not announced yet"
        tirg = _tirgus_dati(home, away, pr)
        kartites.append(prognozes_karte_html(home, away, sak, tiesn_txt, pr, nor, mod, [(away, vs_a, st_a), (home, vs_h, st_h)], tirg))
        sast = pr["faktori"].get("sastavs") or (1.0, 1.0, 0.0, 0.0, None, None)
        brid_kom += sum(1 for inf, sd in ((sast[4], sast[2]), (sast[5], sast[3])) if inf and inf.get("trukst") and sd <= -5)
        for vs, st_ in ((vs_h, st_h), (vs_a, st_a)):
            if vs:
                vg_kopa += 1
                vg_apst += int(st_ == "Confirmed")
        if tirg and tirg.get("ml"):
            for izn, kom_, pret in (("1", home, away), ("2", away, home)):
                starpibas.append(((pr["ar_ot"][izn] - tirg["ml"][izn]) * 100, kom_, pret, pr["ar_ot"][izn], tirg["ml"][izn]))

    # ---- KPI ----
    e = _html.escape
    prog_a, v_mpt = _mpt_dati(VERSIJA)
    kk = []
    if v_mpt and v_mpt.get("speles"):
        lg = v_mpt["logloss"]
        kk.append(kpi_kartite(T("Season accuracy"), f'<span class="s">{lg["modelis"]:.3f}</span>',
                              T("log loss 1X2 · market {} · {} games", f'{lg["tirgus_rits"]:.3f}', v_mpt["speles"])))
    else:
        kk.append(kpi_kartite(T("Season accuracy"), '<span class="s">–</span>', T("archive still building")))
    if starpibas:
        d, kom_, pret, pm_, pt_ = max(starpibas, key=lambda z: abs(z[0]))
        kk.append(kpi_kartite(T("Biggest gap vs market"), f'<span class="s">{e(kom_)}</span><span class="n">{e(T("pret {}", pret))}</span>',
                              T("incl. OT: model {}% · market {}% · {} pp", f"{pm_ * 100:.0f}", f"{pt_ * 100:.0f}", f"{d:+.0f}")))
    else:
        kk.append(kpi_kartite(T("Biggest gap vs market"), '<span class="s">–</span>', T("no odds for these games yet")))
    kk.append(kpi_kartite(T("Lineup alerts"), f'<span class="s">{brid_kom}</span>',
                          T("teams missing key players") if brid_kom else T("no key players missing")))
    kk.append(kpi_kartite(T("Goalies confirmed"), f'<span class="s">{vg_apst} / {vg_kopa}</span>', T("checked every 30 min in the evening")))
    st.markdown(f'<div class="kk-r">{"".join(kk)}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="gk-r">{"".join(kartites)}</div>', unsafe_allow_html=True)
    st.caption("Predictions are a mathematical estimate from the available data (regulation), not a guarantee.")
    with st.expander("How the model works and how accurate it is", expanded=False):
        _modela_skaidrojums(p, meta)


