# NHL stats – lapas/fantasy/celvedis.py: Fantasy guide /fantasy-guide (kopš v1.1.170; agrāk How to start /getting-started) un "?" tūre katrā Fantasy lapā.
# Šeit – kā tas izskatās un strādā: dati pārlūkam, izskats (FAN_GD_CSS) un skripts (FAN_GD_JS). VISI TEKSTI un vietas lapās – celvedis_saturs.py (kopš v1.1.173).
# Katrai lapai: bilde ar numuriem (FAN_GD_JS: bilde; numurs un rāmis – no data-g / data-gr), kustīgi piemēri (buve – AIN; kura lapa kuru rāda – KURAS), zīmes,
# "Step by step" un jautājumi. Vienlaikus kustas viens piemērs: datorā, kamēr uz tā ir pele, telefonā un planšetē – pēc kārtas pa vienai reizei, tad "Replay".
# Pamācība 15 minūtes atceras, kur apstājies (sadaļu, atvērtos blokus un vietu lapā); vēlāk atveras no sākuma.
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.


def fan_gd_qr(teksts):
    """QR kods (SVG) saitei – bez papildu bibliotēkas: baitu režīms, kļūdu labošana M, versijas 1–6 (līdz 106 zīmēm). Garākai saitei – ""."""
    d = str(teksts).encode()
    bl = {1: (16, 1, 10), 2: (28, 1, 16), 3: (44, 1, 26), 4: (32, 2, 18), 5: (43, 2, 24), 6: (27, 4, 16)}      # datu baiti blokā, bloku skaits, labošanas baiti blokā
    v = next((v_ for v_, (a_, b_, _) in bl.items() if len(d) + 2 <= a_ * b_), None)
    if v is None:
        return ""
    a, b, c = bl[v]
    biti = "0100" + f"{len(d):08b}" + "".join(f"{x:08b}" for x in d) + "0000"
    biti = biti[:a * b * 8]
    biti += "0" * (-len(biti) % 8)
    dati = [int(biti[i:i + 8], 2) for i in range(0, len(biti), 8)]
    dati += [(236, 17)[i % 2] for i in range(a * b - len(dati))]
    pak, log, x = [0] * 512, [0] * 256, 1                                          # Galuā lauks 256 Rīda–Solomona kodam
    for i in range(255):
        pak[i] = pak[i + 255] = x
        log[x] = i
        x = x << 1 ^ (285 if x > 127 else 0)
    gen = [1]
    for i in range(c):
        gen = [(pak[log[p] + i] if p else 0) ^ q for p, q in zip([0, *gen], [*gen, 0])]
    bloki, lab = [dati[i * a:(i + 1) * a] for i in range(b)], []
    for blk in bloki:
        r = blk + [0] * c
        for i in range(a):
            if r[i]:
                for j, q in enumerate(gen):
                    r[i + j] ^= pak[log[r[i]] + log[q]] if j and q else 0
        lab.append(r[a:])
    plusma = "".join(f"{blk[i]:08b}" for i in range(a) for blk in bloki) + "".join(f"{q[i]:08b}" for i in range(c) for q in lab)
    n = 17 + 4 * v
    m, fiks = [[0] * n for _ in range(n)], [[False] * n for _ in range(n)]

    def liec(r_, k_, vert):
        if 0 <= r_ < n and 0 <= k_ < n:
            m[r_][k_], fiks[r_][k_] = int(vert), True

    for r0, k0 in ((0, 0), (0, n - 7), (n - 7, 0)):                                # trīs stūru zīmes ar balto apmali
        for i in range(-1, 8):
            for j in range(-1, 8):
                liec(r0 + i, k0 + j, 0 <= i <= 6 and 0 <= j <= 6 and max(abs(i - 3), abs(j - 3)) != 2)
    if v > 1:
        for i in range(-2, 3):
            for j in range(-2, 3):
                liec(n - 7 + i, n - 7 + j, max(abs(i), abs(j)) != 1)
    for i in range(8, n - 8):
        liec(6, i, i % 2 == 0)
        liec(i, 6, i % 2 == 0)
    formats = [((8, i), (n - 1 - i, 8)) for i in range(6)] + [((8, 7), (n - 7, 8)), ((8, 8), (8, n - 8)), ((7, 8), (8, n - 7))] + [((14 - i, 8), (8, n - 15 + i)) for i in range(9, 15)]
    for viena, otra in formats:
        liec(*viena, 0)
        liec(*otra, 0)
    liec(n - 8, 8, 1)
    k, i = n - 1, 0
    while k > 0:                                                                   # dati čūskā no labā apakšējā stūra
        k -= k == 6
        for r_ in (range(n - 1, -1, -1) if (n - 1 - k + (k < 6)) // 2 % 2 == 0 else range(n)):
            for k_ in (k, k - 1):
                if not fiks[r_][k_]:
                    m[r_][k_] = int(plusma[i]) if i < len(plusma) else 0
                    i += 1
        k -= 2
    maskas = (lambda r, k: (r + k) % 2, lambda r, k: r % 2, lambda r, k: k % 3, lambda r, k: (r + k) % 3, lambda r, k: (r // 2 + k // 3) % 2,
              lambda r, k: r * k % 2 + r * k % 3, lambda r, k: (r * k % 2 + r * k % 3) % 2, lambda r, k: ((r + k) % 2 + r * k % 3) % 2)
    labaka = None
    for nr, f in enumerate(maskas):
        z = [[m[r][k] ^ (0 if fiks[r][k] else int(f(r, k) == 0)) for k in range(n)] for r in range(n)]
        fb = x = nr << 10                                                          # formāts: kļūdu labošana M (00) un maskas numurs
        for i in range(14, 9, -1):
            x ^= 1335 << (i - 10) if x >> i & 1 else 0
        fb = (fb | x) ^ 21522
        for i, (viena, otra) in enumerate(formats):
            z[viena[0]][viena[1]] = z[otra[0]][otra[1]] = fb >> (14 - i) & 1
        rindas = ["".join(map(str, r)) for r in [*z, *zip(*z)]]                    # sods par garām svītrām, 2×2 laukumiem, stūra zīmei līdzīgo un nevienmērīgu krāsu
        sods = sum(len(g) - 2 for r in rindas for g in re.findall(r"0{5,}|1{5,}", r)) + 40 * sum(r.count("10111010000") + r.count("00001011101") for r in rindas)
        sods += 3 * sum(z[r][k] == z[r][k + 1] == z[r + 1][k] == z[r + 1][k + 1] for r in range(n - 1) for k in range(n - 1)) + int(abs(sum(map(sum, z)) / n / n - .5) * 20) * 10
        if labaka is None or sods < labaka[0]:
            labaka = (sods, z)
    cels = "".join(f"M{g.start()} {r}h{len(g.group())}v1h-{len(g.group())}z" for r, rinda in enumerate(labaka[1]) for g in re.finditer("1+", "".join(map(str, rinda))))
    return f'<svg viewBox="0 0 {n} {n}" shape-rendering="crispEdges" aria-hidden="true"><path fill="#04122b" d="{cels}"/></svg>'


def _fan_gd_saite(u):
    """Pamācības sadaļas lapas adrese ar parametriem ("my-team?gs=ie") → saite jaunai cilnei."""
    cels, _, prm = (u or "").partition("?")
    return iekseja_saite(cels, **dict(x.split("=", 1) for x in prm.split("&") if "=" in x)) if cels else ""


def fan_ture_html():
    """"?" pie lapas virsraksta: poga ar tūres soļiem (data-tu) – skripts ture() (kodols/navigacija.py) izgaismo īstās vietas lapā. Citās lapās – ""."""
    k = FAN_GD_LAPAS.get(getattr(globals().get("lapas"), "url_path", ""))
    if not k or st.session_state.get("_fan_demo"):                               # demo priekšskatījums (free plāns) ir aizmiglots – tūres nav
        return ""
    if k == "ov":                                                                 # vai kāda līga jau ir pievienota
        bez = all(fan_liga_tuksa(s) for s in fan_ligas()[0])
    else:
        bez = k in FAN_GD_BEZ and fan_liga_tuksa(fan_iest())                      # no iestatījumiem – ESPN ielādi virsraksts negaida
    dalas, tel = (FAN_GD_BEZ[k], FAN_GD_TEL.get(k + "0")) if bez else (FAN_GD_DALAS[k], FAN_GD_TEL.get(k))
    if bez and not ir_funkcija("pro"):
        dalas = [FAN_GD_FREE.get((k, i), x) for i, x in enumerate(dalas)]
    logi = [] if bez else FAN_GD_LOGI.get(k, [])                                  # lapā atvērts iestatījumu logs – tūre rāda to
    pap = {} if bez else {i: x for (k_, i), x in FAN_GD_PAPILDUS.items() if k_ == k}
    k = "st" if bez and k in ("ov", "mt") else k                                  # beigās – pamācības sadaļa "Start here"
    nos = {x[0]: x[1] for x in FAN_GD_SAD}

    def soli(sar):
        """Soļi tūrei: [kur, virsraksts, teksts, ko tabulā pabīdīt]; aiz vajadzīgā soļa – tikai tūrē rādāmais (FAN_GD_PAPILDUS)."""
        o = []
        for x in sar:
            y = dalas[x] if isinstance(x, int) else x
            o += [[z[2], z[0], z[1], *z[3:]] for z in (y, *([pap[x]] if isinstance(x, int) and x in pap else []))]
        return o

    dati = {"k": k, "n": nos[k], "h": iekseja_saite("fantasy-guide", gs=k), "d": soli(range(len(dalas)))}
    if tel:
        dati["mc"], dati["m"] = tel[0], soli(tel[1])
    if logi:
        dati["v"] = [[kad, s, nos[s], iekseja_saite("fantasy-guide", gs=s), soli(sar)] for kad, s, sar in logi]
    return ('<span class="fn-q" role="button" tabindex="0" title="Show me around" aria-label="Show me around" '
            f'data-tu="{_html.escape(json.dumps(dati, ensure_ascii=False, separators=(",", ":")))}">?</span>')


def fan_gd_dati():
    """Pamācības saturs pārlūka daļai (FAN_GD_JS)."""
    zim = {"__DTD__": "DAY_TO_DAY", "__OUT__": "OUT", "__IR__": "INJURY_RESERVE", "__SUSP__": "SUSPENSION"}
    biezi = fan_live_biezi()
    app = FAN_GD_APP if re.match(r"https?://[^\s\"'<>]+$", FAN_GD_APP) else "https://barakarmy.github.io/nhl-ikona/"
    return {
        "s": [[k, n, a, u or "", _fan_gd_saite(u), kw] for k, n, a, u, kw in FAN_GD_SAD], "l": FAN_GD_LINIJA, "pl": FAN_GD_PRO, "b": FAN_GD_BILDES,
        "d": {k: [list(x[:2]) for x in v] for k, v in FAN_GD_DALAS.items()},
        "o": {k: [[gr[0], [[a, t.replace("__LIVE__", biezi)] for a, t in gr[1]], *gr[2:]] for gr in v] for k, v in FAN_GD_SOLI.items()},
        "q": [[t, j, a.replace("__LIVE__", biezi), p.split()] for t, j, a, p in FAN_GD_BUJ],
        "z": [[g, fan_statuss_html(zim[h]) if h in zim else h, t, p.split()] for g, h, t, p in FAN_GD_ZIMES], "v": FAN_GD_SAISIN, "p": 0 if ir_funkcija("pro") else 1,
        "app": {"u": app, "t": re.sub(r"^https?://(www\.)?|/$", "", app), "q": fan_gd_qr(app), "r": RIPA_SVG}, "kr": FAN_KRASAS_SAR,
        **({"iz": st.session_state["_fan_gd_iz"]} if st.session_state.get("_fan_gd_iz") else {}),
    }


def lapa_fan_uz_celvedi():
    """Vecā adrese /getting-started → /fantasy-guide."""
    st.switch_page(lapa_pec_url("fantasy-guide"))


def lapa_fan_celvedis():
    import streamlit.components.v1 as components
    fan_galva("Fantasy guide", "How every page works.", ligas=False)
    gs = nav_mirkla("gs").get("gs", "")                                          # sadaļa, ko atvērt (no tūres beigām vai citas lapas)
    if gs:
        st.session_state["_fan_gd_iz"] = {"n": str(time.time_ns()), "s": gs[:3]}
    elif st.session_state.get("_lapa_iepr") != "fantasy-guide":
        st.session_state.pop("_fan_gd_iz", None)
    st.markdown(FAN_GD_CSS + '<div class="gd-vieta"><div class="gd-ield">Opening the guide…</div></div>', unsafe_allow_html=True)
    v = hashlib.md5(FAN_GD_JS.encode()).hexdigest()[:8]
    js = json.dumps(fan_gd_dati(), ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    components.html(f'<script type="application/json" id="dt">{js}</script><script>(function () {{ var w = window.parent, d = w.document;\n' + FAN_GD_JS.replace("__V__", v)
                    + f"\nif (!w.__nhlGd || w.__nhlGd.v !== '{v}') {{ try {{ var s = d.createElement('script'); s.textContent = '(' + gd.toString() + ')(window, document)'; "
                    "(d.head || d.body).appendChild(s); s.remove(); } catch (e) {} if (!w.__nhlGd) gd(w, d); }\nw.__nhlGd.dati(document.getElementById('dt').textContent); })();</script>", height=0)


FAN_GD_CSS = """<style>
.gd-ield { padding: 26px 20px; border: 1px solid var(--d-b); border-radius: 20px; background: var(--d-galva); color: var(--d-d); font: 600 14px/1.4 Inter, sans-serif; } .gd-vieta.gat > .gd-ield { display: none; }
.gd { --gk: #04073f; --gc: #070c52; --gl: rgba(255,255,255,.11); --gp: rgba(255,255,255,.2); --gz: #6ee7b7; --gc2: #a5f3fc; --go: #fcd34d; --gv: #34d399; --gs: #fb8585; --gwp: 100%; --gwk: #fff; color: var(--d-t); font: 500 15px/1.5 Inter, sans-serif; display: grid; grid-template-columns: 196px minmax(0, 1fr); gap: 30px; align-items: start; }
html.gaiss .gd { --gk: #e9eff9; --gc: #ffffff; --gl: rgba(11,31,74,.13); --gp: rgba(11,31,74,.17); --gz: var(--d-zals); --gc2: var(--d-c2); --go: #92400e; --gv: var(--d-zals); --gs: var(--d-sark); --gwp: 34%; --gwk: #0b1f4a; }
.gd, .gd *, .gd *::before, .gd *::after { box-sizing: border-box; } .gd button { font: inherit; color: inherit; background: none; border: 0; padding: 0; margin: 0; cursor: pointer; text-align: left; -webkit-tap-highlight-color: transparent; } .gd :is(h3, h4, p, ol, dl, dd, figure) { margin: 0; padding: 0; } .gd :is(button, input, a):focus-visible { outline: 2px solid var(--d-c); outline-offset: 2px; } .gd i { font-style: normal; }
.gd-ic { width: 18px; height: 18px; flex: none; stroke: currentColor; fill: none; stroke-width: 1.9; stroke-linecap: round; stroke-linejoin: round; }
/* izvēlne un meklētājs */
.gd-m { position: sticky; top: calc(var(--tb-top, 70px) + 10px); display: grid; gap: 3px; } .gd .gd-m > button { display: flex; align-items: center; gap: 11px; min-height: 42px; padding: 0 13px; border-radius: 12px; color: var(--d-m); font-weight: 600; font-size: 14px; line-height: 1.2; } .gd .gd-m > button:hover { background: var(--d-seg-h); color: var(--d-t); } .gd .gd-m > button[aria-pressed="true"] { background: var(--d-seg-akt); box-shadow: inset 0 0 0 1px var(--d-seg-loks); color: var(--d-t); } .gd-m hr { width: 100%; height: 1px; margin: 7px 0; border: 0; background: var(--d-b); }
.gd-me { display: flex; align-items: center; gap: 10px; height: 46px; padding: 0 14px; margin: 0 0 26px; border-radius: 14px; border: 1px solid var(--d-b); background: var(--d-seg); color: var(--d-d); } .gd-me:focus-within { border-color: var(--d-c); } .gd .gd-me input { flex: 1; min-width: 0; height: 100%; border: 0; outline: 0; background: none; color: var(--d-t); font: 600 15px/1 Inter, sans-serif; -webkit-appearance: none; appearance: none; } .gd-me input::placeholder { color: var(--d-d); opacity: 1; font-weight: 500; } .gd .gd-me button { display: grid; place-items: center; width: 30px; height: 30px; border-radius: 9px; }
.gd-s { min-width: 0; } .gd-h { display: flex; align-items: center; gap: 15px; margin: 0 0 20px; } .gd-hi { flex: none; display: grid; place-items: center; width: 48px; height: 48px; border-radius: 15px; background: color-mix(in srgb, var(--d-cf) 15%, transparent); color: var(--d-c); } .gd-hi .gd-ic { width: 22px; height: 22px; } .gd .gd-h h3 { font: 700 25px/1.15 'Plus Jakarta Sans', Inter, sans-serif !important; letter-spacing: -.02em; color: var(--d-t); padding: 0; } .gd-h p { color: var(--d-d); font-size: 15px; margin-top: 2px; } .gd-h > div { min-width: 0; margin-right: auto; } .gd-pro { display: inline-grid; place-items: center; height: 23px; margin-left: 11px; padding: 0 9px; border-radius: 8px; border: 1px solid rgba(251,191,36,.4); background: rgba(251,191,36,.15); color: var(--go); font: 800 12px/1 Inter, sans-serif; letter-spacing: .02em; vertical-align: 4px; }
.gd a.nav-a.gd-go, .gd a.nav-a.gd-go:is(:hover, :visited) { flex: none; display: grid; place-items: center; height: 42px; padding: 0 17px; border-radius: 13px; border: 1px solid var(--d-seg-loks) !important; background: color-mix(in srgb, var(--d-cf) 9%, transparent); color: var(--d-c) !important; font: 700 14px/1 Inter, sans-serif !important; text-decoration: none !important; white-space: nowrap; } .gd a.nav-a.gd-go:hover { background: color-mix(in srgb, var(--d-cf) 18%, transparent); }
/* lapas bilde ar numuriem */
.gd-k { display: grid; grid-template-columns: minmax(0, 1.6fr) minmax(0, 1fr); gap: 26px; align-items: start; } .gd-k > div { min-width: 0; } .gd-kl { display: grid; gap: 3px; align-self: center; } .gd .gd-kl button { display: flex; gap: 13px; align-items: center; width: 100%; padding: 9px 12px; border-radius: 14px; } .gd .gd-kl button:is(:hover, .on) { background: color-mix(in srgb, var(--d-cf) 11%, transparent); } .gd-kl b { display: block; font-size: 15px; font-weight: 700; line-height: 1.3; } .gd-kl small { display: block; font-size: 13.5px; line-height: 1.42; color: var(--d-d); }
.gd-nr { flex: none; display: inline-grid; place-items: center; width: 27px; height: 27px; border-radius: 50%; background: var(--d-c); color: #04122b; font: 800 13px/1 Inter, sans-serif; } html.gaiss .gd-nr, html.gaiss .gd .gd-dz { color: #fff; }
.gd-gl { display: block; margin: 34px 0 14px; font: 800 11.5px/1.2 Inter, sans-serif; letter-spacing: .13em; text-transform: uppercase; color: var(--d-d); }
/* zīmes */
.gd-zl { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 292px), 1fr)); gap: 12px 26px; } .gd-z { display: grid; grid-template-columns: 108px minmax(0, 1fr); gap: 14px; align-items: center; font-size: 14px; line-height: 1.4; color: var(--d-m); } .gd-z > span:first-child { display: flex; justify-content: center; align-items: center; min-width: 0; height: 46px; border-radius: 13px; background: var(--d-seg); border: 1px solid var(--d-b2, var(--d-b)); } .gd-z .fn-op { display: inline-flex; align-items: center; justify-content: center; min-width: 52px; height: 28px; padding: 0 8px; border-radius: 8px; font-size: 12.5px; font-weight: 700; }
.gd-cp { display: inline-grid; place-items: center; min-width: 46px; height: 28px; padding: 0 9px; border-radius: 8px; font: 700 12.5px/1 Inter, sans-serif; white-space: nowrap; } .gd-cp.m { font-size: 11.5px; } .gd-cp.z { background: rgba(52,211,153,.16); color: var(--gz); box-shadow: inset 0 0 0 1px rgba(52,211,153,.4); } .gd-cp.c { background: color-mix(in srgb, var(--d-cf) 17%, transparent); color: var(--gc2); } .gd-cp.p { background: rgba(148,163,184,.16); color: var(--d-d); text-decoration: line-through; } .gd-cp.t { text-decoration: none; font-size: 16px; } .gd-cp.o { background: rgba(251,191,36,.19); color: var(--go); }
.gd-pt { font-size: 13px; color: var(--d-t); } .gd-pt.r { color: var(--d-sark); } .gd-pt.y { color: var(--d-dzelt); } .gd-pt.c { color: var(--d-c); } .gd-sk { font: 800 17px/1 'Plus Jakarta Sans', Inter, sans-serif; } .gd-sk.z { color: var(--d-zals); } .gd-ad { display: inline-flex; gap: 6px; } .gd-ad u { width: 10px; height: 10px; border-radius: 50%; background: var(--d-cf); text-decoration: none; } .gd-ad u.t { background: none; box-shadow: inset 0 0 0 2px var(--d-c); } .gd-ad u.n { background: rgba(148,163,184,.35); }
.gd-st { display: inline-block; width: 46px; height: 28px; border-radius: 9px; background: color-mix(in srgb, var(--d-cf) 16%, transparent); border: 1px solid var(--d-b); border-top: 3px solid var(--d-c); border-right: 3px solid var(--d-c); } .gd-qz, .gd-zi { display: inline-grid; place-items: center; width: 32px; height: 32px; border-radius: 10px; border: 1px solid var(--d-b); background: var(--d-seg); color: var(--d-c); } .gd-qz { width: 26px; height: 26px; border-radius: 50%; border-color: var(--d-seg-loks); font: 700 14px/1 Inter, sans-serif; }
/* detalizēti */
.gd-ac { border: 1px solid var(--d-b); border-radius: 17px; background: var(--d-galva); overflow: hidden; } .gd-ac + .gd-ac { margin-top: 11px; } .gd .gd-ac > button { display: flex; align-items: center; justify-content: space-between; gap: 14px; width: 100%; padding: 17px 19px; font-weight: 700; font-size: 15.5px; } .gd .gd-ac > button:hover { background: var(--d-seg-h); } .gd-ac > button small { margin-left: 11px; font-weight: 500; font-size: 13.5px; color: var(--d-d); } .gd-ac > button .gd-ic { color: var(--d-c); transition: transform .2s; } .gd-ac.at > button .gd-ic { transform: rotate(180deg); } .gd-ac > div { display: none; padding: 3px 19px 22px; } .gd-ac.at > div { display: block; }
.gd-so { list-style: none; display: grid; gap: 14px; counter-reset: s; } .gd-so li { display: grid; grid-template-columns: 27px minmax(0, 1fr); gap: 14px; font-size: 15px; line-height: 1.55; color: var(--d-m); max-width: 760px; } .gd-so li b { color: var(--d-t); } .gd-ac h4, .gd-vg { margin: 20px 0 13px !important; font: 700 15px/1.3 Inter, sans-serif !important; color: var(--d-c); } .gd-ac > div > h4:first-child { margin-top: 2px !important; }
.gd-q { border-top: 1px solid var(--d-b); } .gd-q:first-of-type { border-top: 0; } .gd .gd-q > button { display: flex; align-items: center; justify-content: space-between; gap: 14px; width: 100%; padding: 14px 2px; font-weight: 600; font-size: 15px; line-height: 1.4; } .gd .gd-q > button:hover { color: var(--d-c); } .gd-q > button .gd-ic { width: 16px; height: 16px; color: var(--d-d); transition: transform .2s; } .gd-q.at > button .gd-ic { transform: rotate(180deg); } .gd-q p { display: none; margin: -3px 0 16px; padding: 0 30px 0 2px; max-width: 760px; color: var(--d-m); font-size: 15px; } .gd-q.at p { display: block; }
.gd-va { display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 330px), 1fr)); gap: 0 30px; } .gd-va > div { display: grid; grid-template-columns: 104px minmax(0, 1fr); gap: 12px; padding: 10px 0; border-top: 1px solid var(--d-b2); font-size: 14px; line-height: 1.45; } .gd-va b { font-weight: 700; } .gd-va span { color: var(--d-m); }
.gd-re { display: grid; gap: 9px; } .gd .gd-re button { display: grid; grid-template-columns: 38px minmax(0, 1fr) auto; gap: 14px; align-items: center; width: 100%; padding: 13px 16px; border: 1px solid var(--d-b); border-radius: 15px; background: var(--d-galva); } .gd .gd-re button:hover { border-color: var(--d-seg-loks); } .gd-re .gd-hi { width: 38px; height: 38px; border-radius: 12px; } .gd-re .gd-hi .gd-ic { width: 18px; height: 18px; } .gd-re b { display: block; font-size: 15px; line-height: 1.35; } .gd-re small { display: block; margin-top: 2px; font-size: 13.5px; line-height: 1.45; color: var(--d-m); } .gd-re em { font-style: normal; font-size: 12.5px; color: var(--d-d); white-space: nowrap; } .gd mark { background: color-mix(in srgb, var(--d-cf) 30%, transparent); color: inherit; border-radius: 3px; } .gd-tk { padding: 26px 4px; color: var(--d-d); }
/* ---------- vienkāršotās bildes: viss mērogojas līdzi platumam (cqw) ---------- */
.gd-b { position: relative; container-type: inline-size; aspect-ratio: 16/10.4; border-radius: 17px; border: 1px solid var(--gl); background: var(--gk); overflow: hidden; user-select: none; -webkit-user-select: none; } .gd-in { position: absolute; inset: 0; padding: 3.2cqw 5.6cqw 2.6cqw 5.6cqw; font: 600 2.1cqw/1.2 Inter, sans-serif; color: var(--d-t); }
.gd-sg { display: inline-flex; padding: .5cqw; border-radius: 1.5cqw; border: 1px solid var(--gl); background: var(--d-seg); } .gd-sg i { padding: 1cqw 1.5cqw; border-radius: 1.1cqw; color: var(--d-m); font-size: 1.75cqw; white-space: nowrap; } .gd-sg i.on { background: color-mix(in srgb, var(--d-cf) 17%, transparent); box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--d-cf) 42%, transparent); color: var(--d-t); }
.gd-rw { display: flex; align-items: center; gap: 1.4cqw; } .gd-kr { border: 1px solid var(--gl); border-radius: 2cqw; background: var(--gc); } .gd-li { height: 7.1cqw; padding: 0 1.6cqw; border-top: 1px solid var(--gl); } .gd-li.on { background: color-mix(in srgb, var(--d-cf) 14%, transparent); box-shadow: inset .5cqw 0 0 var(--d-c); } .gd-li.w { background: rgba(251,133,133,.12); }
.gd-av { flex: none; width: 4.2cqw; height: 4.2cqw; border-radius: 50%; background: #64748b; position: relative; overflow: hidden; } .gd-av::before { content: ""; position: absolute; left: 27%; top: 17%; width: 46%; height: 42%; border-radius: 50%; background: #f1d3ba; } .gd-av::after { content: ""; position: absolute; left: 14%; top: 66%; width: 72%; height: 60%; border-radius: 50%; background: rgba(255,255,255,.9); } .gd-av.y { background: #d99a14; } .gd-av.g { background: #0b7a55; } .gd-av.r { background: #b3202f; } .gd-av.b { background: #1d4fbf; } .gd-av.v { background: #6d3fc4; } .gd-av.k { border-radius: 28%; } .gd-av.k::before, .gd-av.k::after { display: none; } .gd-pu { flex: none; width: 1.7cqw; height: 1.7cqw; border-radius: 50%; }
.gd-br { flex: none; display: block; height: 1.15cqw; border-radius: 1cqw; background: var(--gp); } .gd-tx { flex: 1; min-width: 0; } .gd-tx .gd-br + .gd-br { margin-top: .8cqw; opacity: .5; } .gd-ch { flex: none; display: inline-grid; place-items: center; height: 3.2cqw; min-width: 4.6cqw; padding: 0 .7cqw; border-radius: .9cqw; font-size: 1.45cqw; font-weight: 700; white-space: nowrap; } .gd-ch.z { background: rgba(52,211,153,.18); color: var(--gz); box-shadow: inset 0 0 0 1px rgba(52,211,153,.42); } .gd-ch.c { background: color-mix(in srgb, var(--d-cf) 17%, transparent); color: var(--gc2); } .gd-ch.o { background: rgba(251,191,36,.19); color: var(--go); } .gd-ch.p { background: rgba(148,163,184,.15); color: var(--d-d); } .gd-ch.s { background: rgba(248,113,113,.17); color: var(--gs); } .gd-ch.n { color: var(--d-d); opacity: .5; } .gd-ch.v { background: rgba(167,139,250,.2); color: var(--d-v); }
.gd-pl { color: var(--gv); font-weight: 800; } .gd-mi { color: var(--gs); font-weight: 800; } .gd-dm { color: var(--d-d); } .gd-ls { font-size: 1.4cqw; letter-spacing: .1em; font-weight: 700; } .gd-po { flex: none; display: inline-grid; place-items: center; height: 4.6cqw; padding: 0 2cqw; border-radius: 1.4cqw; border: 1px solid color-mix(in srgb, var(--d-cf) 42%, transparent); background: color-mix(in srgb, var(--d-cf) 11%, transparent); color: var(--d-c); font-size: 1.75cqw; font-weight: 700; white-space: nowrap; } .gd-po.f { background: var(--d-c); color: #04122b; } html.gaiss .gd-po.f { color: #fff; } .gd-ib { flex: none; display: grid; place-items: center; width: 5cqw; height: 5cqw; border-radius: 1.4cqw; border: 1px solid var(--gl); background: var(--d-seg); color: var(--d-c); } .gd-ib .gd-ic { width: 2.4cqw; height: 2.4cqw; }
.gd .gd-dz { position: absolute; z-index: 4; transform: translate(-50%, -50%); width: 3.9cqw; height: 3.9cqw; min-width: 20px; min-height: 20px; border-radius: 50%; display: grid; place-items: center; background: var(--d-c); color: #04122b; font: 800 max(11px, 1.9cqw)/1 Inter, sans-serif; box-shadow: 0 0 0 .45cqw color-mix(in srgb, var(--d-cf) 26%, transparent), 0 .4cqw 1.4cqw rgba(0,0,0,.35); cursor: pointer; } .gd-vt { position: absolute; z-index: 3; border: 2px solid var(--d-c); border-radius: 1.6cqw; box-shadow: 0 0 0 200cqw rgba(2,2,30,.55); opacity: 0; transition: opacity .15s; pointer-events: none; } html.gaiss .gd-vt { box-shadow: 0 0 0 200cqw rgba(15,35,80,.38); } .gd-vt.on { opacity: 1; }
/* kustīgās darbības */
.gd-da { display: grid; gap: 22px; } .gd-da figure { min-width: 0; } .gd-l { aspect-ratio: 16/9; cursor: pointer; } .gd-da figcaption { margin-top: 11px; font-size: 14px; line-height: 1.4; min-height: 58px; } .gd-da figcaption b { display: block; font-weight: 700; font-size: 15px; } .gd-da figcaption span { color: var(--d-m); } .gd-pr { display: flex; gap: 5px; margin-top: 10px; } .gd-pr i { flex: 1; height: 3px; border-radius: 3px; background: rgba(148,163,184,.25); }
.gd-sl { position: absolute; inset: 0; padding: 3.2cqw; font: 600 3.1cqw/1.25 Inter, sans-serif; color: var(--d-t); opacity: 0; transition: opacity .28s; pointer-events: none; display: grid; align-content: center; } .gd-sl > div { width: calc(100% / var(--m, 1)); min-width: 0; transform: scale(var(--m, 1)); transform-origin: 0 50%; } .gd-sl.on { opacity: 1; } .gd-l .gd-av { width: 7cqw; height: 7cqw; } .gd-l .gd-po { height: 8.4cqw; font-size: 3.2cqw; border-radius: 2.2cqw; padding: 0 3.4cqw; } .gd-l .gd-ch { height: 5.6cqw; min-width: 8.4cqw; font-size: 2.6cqw; border-radius: 1.5cqw; padding: 0 1.4cqw; } .gd-l .gd-br { height: 1.9cqw; } .gd-l .gd-sg i { font-size: 2.9cqw; padding: 1.6cqw 2.3cqw; } .gd-l .gd-kr { border-radius: 3cqw; } .gd-l .gd-ls { font-size: 2.4cqw; } .gd-l .gd-li { height: 11cqw; padding: 0 2.4cqw; } .gd-l .gd-li:first-child { border-top: 0; } .gd-l .gd-ib { width: 9cqw; height: 9cqw; border-radius: 2.4cqw; } .gd-l .gd-ib .gd-ic { width: 4.4cqw; height: 4.4cqw; } .gd-l small { font-size: 2.4cqw; color: var(--d-d); } .gd-vi { font-size: 4.4cqw; font-weight: 700; margin-bottom: 2cqw; }
.gd-ku { position: absolute; z-index: 6; left: 0; top: 0; width: 6cqw; height: 6cqw; opacity: 0; transition: transform .75s cubic-bezier(.4,.1,.2,1), opacity .2s; pointer-events: none; } .gd-ku svg { width: 100%; height: 100%; filter: drop-shadow(0 .3cqw .5cqw rgba(0,0,0,.45)); } .gd-ku::after { content: ""; position: absolute; left: -3cqw; top: -3cqw; width: 8cqw; height: 8cqw; border-radius: 50%; border: .5cqw solid var(--d-c); opacity: 0; } .gd-ku.kl::after { animation: gd-kl .5s ease-out; } @keyframes gd-kl { 0% { opacity: .9; transform: scale(.3); } 100% { opacity: 0; transform: scale(1.5); } } .gd-l .gd-hv { background: color-mix(in srgb, var(--d-cf) 14%, transparent) !important; } 
@media (max-width: 1000px) { .gd { grid-template-columns: minmax(0, 1fr); gap: 16px; } .gd-m { top: max(0px, calc(var(--tb-top, 0px) - 7px)); z-index: 30; display: flex; gap: 6px; margin: 0 -12px; padding: 9px 12px; overflow-x: auto; background: var(--gd-m, var(--d-galva)); border-bottom: 1px solid var(--d-b); scrollbar-width: none; } .gd-m::-webkit-scrollbar, .gd-m hr { display: none; } .gd .gd-m > button { flex: none; min-height: 40px; white-space: nowrap; gap: 8px; } .gd-me { margin-bottom: 20px; } }
@media (max-width: 860px) { .gd-k { grid-template-columns: minmax(0, 1fr); gap: 14px; } .gd-da figcaption { min-height: 0; } } @media (max-width: 560px) { .gd-h { flex-wrap: wrap; } .gd .gd-h h3 { font-size: 22px !important; } .gd-h > div { flex: 1 1 60%; } .gd a.nav-a.gd-go { width: 100%; } .gd-hi { width: 44px; height: 44px; } .gd-z { grid-template-columns: 104px minmax(0, 1fr); } .gd-va > div { grid-template-columns: 88px minmax(0, 1fr); } .gd .gd-re button { grid-template-columns: 38px minmax(0, 1fr); } .gd-re em { display: none; } }
/* (v1.1.173) piemēri: uzraksts "Hover to play" / "Play" / "Replay", laika josla */
.gd-sv { position: absolute; inset: 0; } .gd .gd-pz { position: absolute; z-index: 7; inset: 0; display: grid; place-items: end center; padding: 0 10px 13px; background: linear-gradient(180deg, transparent 45%, rgba(4,7,52,.62)); pointer-events: none; transition: opacity .18s; } html.gaiss .gd .gd-pz { background: linear-gradient(180deg, transparent 45%, rgba(214,226,246,.8)); } .gd-pz > span { display: inline-flex; align-items: center; gap: 9px; height: 38px; padding: 0 17px 0 14px; border-radius: 99px; background: rgba(6,12,56,.93); border: 1px solid color-mix(in srgb, var(--d-cf) 62%, transparent); color: #fff; font: 700 14px/1 Inter, sans-serif; white-space: nowrap; box-shadow: 0 6px 22px rgba(0,0,0,.34); } html.gaiss .gd-pz > span { background: rgba(255,255,255,.97); color: #0b1f4a; box-shadow: 0 6px 22px rgba(15,35,80,.2); } .gd-l .gd-pz .gd-ic { width: 14px; height: 14px; color: var(--d-c); stroke-width: 2.6; } figure.ir .gd-pz { opacity: 0; }
.gd-pr i { position: relative; overflow: hidden; } .gd-pr i::after { content: ""; position: absolute; inset: 0; border-radius: inherit; background: var(--d-cf); transform: scaleX(0); transform-origin: 0 50%; } .gd-pr i.on::after { transform: none; } .gd-pr i.ir::after { animation: gd-pild var(--t, 1500ms) linear both; } @keyframes gd-pild { from { transform: scaleX(0); } to { transform: none; } }
.gd-da.n2, .gd-da.n4 { grid-template-columns: repeat(2, minmax(0, 1fr)); } .gd-da:is(.n3, .n5, .n6) { grid-template-columns: repeat(3, minmax(0, 1fr)); } @media (max-width: 1180px) { .gd-da:is(.n3, .n5, .n6) { grid-template-columns: repeat(2, minmax(0, 1fr)); } } @media (max-width: 600px) { .gd-da.gd-da { grid-template-columns: minmax(0, 1fr); } }
/* vairākas bildes vienā sadaļā, saites tekstā, izcelts atrastais, sarakstu punkti */
.gd .gd-bt { margin: 40px 0 15px; font: 700 18px/1.3 'Plus Jakarta Sans', Inter, sans-serif !important; letter-spacing: -.01em; color: var(--d-t); padding: 0; } .gd .gd-h + .gd-bt { margin-top: 0; } .gd-bt small { margin-left: 12px; font: 500 14px/1.3 Inter, sans-serif; letter-spacing: 0; color: var(--d-d); } .gd .gd-sa { color: var(--d-c); font-weight: 700; } .gd .gd-sa:hover { text-decoration: underline; text-underline-offset: 3px; }
@keyframes gd-fl { 0%, 60% { background: color-mix(in srgb, var(--d-cf) 20%, transparent); box-shadow: 0 0 0 9px color-mix(in srgb, var(--d-cf) 20%, transparent); } 100% { background: transparent; box-shadow: 0 0 0 9px transparent; } } .gd .gd-fl { border-radius: 9px; animation: gd-fl 2.3s ease-out; }
.gd .gd-so li { margin: 0; padding: 0; } .gd-so.pu li { grid-template-columns: 8px minmax(0, 1fr); gap: 13px; } .gd-so.pu .gd-nr { width: 8px; height: 8px; margin: 8px 0 0; opacity: .85; } .gd-ac > button small { white-space: nowrap; }
/* Phone app: QR kods un saite */
.gd-ap { display: flex; gap: 26px; align-items: center; padding: 22px 24px; border: 1px solid var(--d-seg-loks); border-radius: 20px; background: color-mix(in srgb, var(--d-cf) 7%, transparent); } .gd-qr { flex: none; width: 170px; height: 170px; padding: 18px; border-radius: 16px; background: #fff; } .gd-qr svg { display: block; width: 100%; height: 100%; } .gd-at { min-width: 0; } .gd-at > b { display: block; font: 700 20px/1.25 'Plus Jakarta Sans', Inter, sans-serif; letter-spacing: -.01em; } .gd-at p { margin: 5px 0 15px; color: var(--d-m); font-size: 15px; } .gd-at .gd-tal { display: none; } .gd-at small { display: block; margin-top: 12px; color: var(--d-d); font-size: 13px; overflow-wrap: anywhere; }
.gd-apg { display: flex; flex-wrap: wrap; gap: 10px; } .gd :is(a.gd-po1, a.gd-po1:hover, a.gd-po1:visited, .gd-po2) { display: inline-grid; place-items: center; min-height: 44px; padding: 0 18px; border-radius: 13px; font: 700 14.5px/1 Inter, sans-serif !important; text-decoration: none !important; } .gd :is(a.gd-po1, a.gd-po1:hover, a.gd-po1:visited) { background: var(--d-c); color: #04122b !important; } html.gaiss .gd :is(a.gd-po1, a.gd-po1:hover, a.gd-po1:visited) { color: #fff !important; } .gd .gd-po2 { border: 1px solid var(--d-seg-loks); color: var(--d-c); min-width: 116px; } .gd .gd-po2:hover { background: color-mix(in srgb, var(--d-cf) 12%, transparent); }
@media (hover: none), (pointer: coarse) { .gd-qr, .gd-at .gd-dat { display: none; } .gd-at .gd-tal { display: block; } .gd-ap { padding: 20px; } } @media (max-width: 560px) { .gd-ap { flex-direction: column; align-items: stretch; } .gd-qr { align-self: center; } .gd-apg > * { flex: 1; } }
/* jauno bilžu daļas: slēdzis, krāsas aplis, līgas kartīte, aplikācijas ikona, telefons */
.gd-sw { flex: none; display: inline-block; position: relative; width: 6.4cqw; height: 3.6cqw; border-radius: 3cqw; background: rgba(148,163,184,.35); } .gd-sw::after { content: ""; position: absolute; left: .45cqw; top: .45cqw; width: 2.7cqw; height: 2.7cqw; border-radius: 50%; background: #fff; } .gd-sw.on { background: var(--d-c); } .gd-sw.on::after { left: 3.25cqw; } .gd-l .gd-sw { width: 9.6cqw; height: 5.4cqw; } .gd-l .gd-sw::after { left: .7cqw; top: .7cqw; width: 4cqw; height: 4cqw; } .gd-l .gd-sw.on::after { left: 4.9cqw; }
.gd-kra { flex: none; display: inline-block; width: 4.1cqw; height: 4.1cqw; border-radius: 50%; } .gd-kra.on { box-shadow: 0 0 0 .4cqw var(--gc), 0 0 0 .85cqw var(--d-t); } .gd-l .gd-kra.on { box-shadow: 0 0 0 .7cqw var(--gk), 0 0 0 1.3cqw var(--d-t); }
.gd-lkr { position: relative; overflow: hidden; border-radius: 2cqw; color: var(--d-t); background: linear-gradient(135deg, color-mix(in srgb, var(--k) 27%, var(--gc)), color-mix(in srgb, var(--k2) 11%, var(--gc)) 80%); } .gd-lkr::before, .gd-lkr::after { content: ""; position: absolute; width: 36%; height: 44%; pointer-events: none; } .gd-lkr::before { right: 0; top: 0; border-top: .55cqw solid var(--k); border-right: .55cqw solid var(--k2); border-radius: 0 2cqw 0 0; } .gd-lkr::after { left: 0; bottom: 0; border-bottom: .55cqw solid var(--k); border-left: .55cqw solid var(--k2); border-radius: 0 0 0 2cqw; } .gd-l .gd-lkr::before, .gd-l .gd-lkr::after { border-width: 0; } .gd-l .gd-lkr::before { border-top-width: .9cqw; border-right-width: .9cqw; } .gd-l .gd-lkr::after { border-bottom-width: .9cqw; border-left-width: .9cqw; }
.gd-ai { flex: none; position: relative; display: inline-grid; place-items: center; overflow: hidden; border-radius: 24%; background: #05083f; } .gd-ai svg { width: 78%; height: auto; } .gd-ai img { position: absolute; inset: 0; width: 100%; height: 100%; } .gd-tel { position: relative; width: 25cqw; height: 55.5cqw; padding: 2.4cqw 1.7cqw; border-radius: 3.6cqw; border: .8cqw solid #1f2937; box-shadow: 0 0 0 .25cqw rgba(255,255,255,.22); overflow: hidden; } .gd-pg { display: inline-flex; align-items: center; gap: .8cqw; height: 5.2cqw; padding: 0 1.5cqw; font-size: 1.6cqw; } .gd-pg .gd-ic { width: 2.3cqw; height: 2.3cqw; } .gd-l .gd-ic { width: 100%; height: 100%; }
/* dzīvā līgas kartīte piemēros "Goal light" un "Moving corners" */
.gd-dk { max-width: 440px; margin: 0 auto; padding: 15px 17px 14px; border-radius: 16px; font: 600 13px/1.3 Inter, sans-serif; } .gd-dr { display: flex; align-items: center; gap: 9px; } .gd-dr b { flex: 1; min-width: 0; font-size: 14px; } .gd-dr i { color: #22d3ee; font-weight: 800; } html.gaiss .gd-dr i { color: var(--d-c2); } .gd-de { padding: 4px 7px; border-radius: 6px; background: #d3203a; color: #fff; font-size: 10.5px; font-weight: 800; } .gd-dk .s { display: block; margin: 11px 0 5px; font: 800 26px/1.1 'Plus Jakarta Sans', Inter, sans-serif; letter-spacing: -.02em; white-space: nowrap; } .gd-dk small { color: var(--d-d); font-size: 12.5px; }
/* zīmes: divkrāsaina līga, vārtu gaisma */
.gd-st.v { background: linear-gradient(135deg, rgba(251,191,36,.25), rgba(244,63,94,.12)); border-top-color: #fbbf24; border-right-color: #f43f5e; } .gd-st.g { background: rgba(255,45,63,.16); border-top-color: #ff2d3f; border-right-color: #ff2d3f; box-shadow: 0 0 12px rgba(255,45,63,.6); } .gd-gl2 { display: inline-block; padding: 6px 9px; border-radius: 99px; background: #dc1f36; color: #fff; font: 800 11.5px/1 Inter, sans-serif; white-space: nowrap; } .gd-sk.y { color: var(--go); font-size: 14px; }
@container (max-width: 460px) { .gd-in { padding-left: 7.4cqw; padding-right: 7.4cqw; } .gd-in .gd-k2 { margin-top: 2.6cqw !important; } .gd-in .gd-tr2 { margin-top: 5cqw !important; height: 48.5cqw !important; } .gd-in .gd-bh { padding-left: 4.4cqw !important; } .gd-mz { display: none; } }
.gd-cp.t.m { font-size: 11.5px; }
@media (prefers-reduced-motion: reduce) { .gd-ku, .gd-sl { transition: none; } .gd-ku.kl::after, .gd .gd-fl { animation: none; } }
</style>"""

FAN_GD_JS = r"""
function gd(w, d) {
  var V = '__V__', ILGI = 15 * 60000, S = tuksais(), IZN = '', JS0 = '', D = null, R = null, T = [], fiks = 0;
  // S – kas atvērts: sadaļa (s), meklētais (q), atvērtie bloki (at), ritinājums (y), kad pēdējoreiz lietots (t). Ja atgriežas 15 minūšu laikā – turpina
  // turpat (izlasa soli, aiziet izmēģināt, atgriežas); vēlāk pamācība sākas no jauna.
  function tuksais() { return { s: 'st', q: '', at: {}, y: 0, t: 0 }; }
  function svaigs(x) { return !!(x && x.t && Date.now() - x.t < ILGI); }
  if (w.__nhlGd) { S = w.__nhlGd.stav(); IZN = w.__nhlGd.izn(); w.__nhlGd.beigt(); }
  else { try { var ie = JSON.parse(w.sessionStorage.getItem('nhl_gd') || 'null'); if (svaigs(ie)) { S.s = ie.s; S.at = ie.at || {}; S.y = ie.y || 0; S.t = ie.t; } } catch (e) {} }
  function esc(t) { return String(t).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function norm(t) { return String(t).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[\u2019\u2018]/g, "'").replace(/colour/g, 'color'); }
  var IK = { st: '<path d="M6 4l13 8-13 8z"/>', ov: '<path d="M8 21h8M12 17v4M7 4h10v5a5 5 0 0 1-10 0zM7 6H4a3 3 0 0 0 3 4M17 6h3a3 3 0 0 1-3 4"/>', mt: '<circle cx="9" cy="8" r="3.4"/><path d="M3 20c0-3.300 2.700-5.600 6-5.600s6 2.300 6 5.600M16 5a3.400 3.400 0 0 1 0 6.500M18 14.800c2 .8 3 2.700 3 5.200"/>', pk: '<circle cx="9" cy="8" r="3.4"/><path d="M3 20c0-3.300 2.700-5.600 6-5.600s6 2.300 6 5.600M19 8v6M16 11h6"/>',
    tr: '<path d="M7 4v14M7 18l-3-3M7 18l3-3M17 20V6M17 6l-3 3M17 6l3 3"/>', bs: '<path d="M4 17l5-6 4 3 7-8M15 6h5v5"/>', sc: '<rect x="4" y="5" width="16" height="16" rx="2.500"/><path d="M4 10h16M9 3v4M15 3v4"/>', fc: '<rect x="5" y="3" width="14" height="18" rx="2.500"/><circle cx="12" cy="10" r="2.600"/><path d="M8.500 17c.5-2 1.800-3 3.500-3s3 1 3.500 3"/>', zi: '<path d="M12 3l2.600 5.600 6 .7-4.500 4.100 1.200 6-5.300-3-5.300 3 1.200-6L3.400 9.300l6-.7z"/>',
    va: '<path d="M4 19L8.500 6 13 19M5.600 15h5.800M16 12.500a2.800 2.800 0 1 1 0 5.600 2.800 2.800 0 0 1 0-5.600M18.800 12.500v5.800"/>', qu: '<circle cx="12" cy="12" r="9"/><path d="M9.500 9.300a2.600 2.600 0 1 1 3.700 2.400c-.8.4-1.200 1-1.200 1.900M12 17h.01"/>', up: '<path d="M6 9l6 6 6-6"/>', me: '<circle cx="11" cy="11" r="6.500"/><path d="M16 16l4.500 4.500"/>', x: '<path d="M6 6l12 12M18 6L6 18"/>',
    at: '<path d="M20 11a8 8 0 1 0-.7 4.500M20 5v6h-6"/>', pu: '<rect x="3.500" y="6" width="17" height="14" rx="2"/><path d="M3.500 10h17M8 3.500V8M16 3.500V8M12 13v4M7.500 13.500v3M16.500 13.500v3"/>', ie: '<circle cx="12" cy="12" r="3.200"/><path d="M12 3v2.600M12 18.400V21M3 12h2.600M18.400 12H21M5.600 5.600l1.900 1.900M16.500 16.500l1.900 1.900M18.400 5.600l-1.900 1.900M7.500 16.500l-1.900 1.900"/>', so: '<path d="M8 5v14M8 19l-3-3M8 19l3-3M16 19V5M16 5l-3 3M16 5l3 3"/>', pl: '<path d="M12 5v14M5 12h14"/>', ok: '<path d="M5 12.500l4.500 4.500L19 7.500"/>',
    se: '<path d="M4 7h9M17 7h3M4 17h3M11 17h9"/><circle cx="15" cy="7" r="2.200"/><circle cx="9" cy="17" r="2.200"/>', ap: '<rect x="6.500" y="2.500" width="11" height="19" rx="2.800"/><path d="M10.500 18.500h3"/>',
    sh: '<path d="M12 3v11M8 6.500L12 3l4 3.500M7 10H5.500v10.500h13V10H17"/>', dt: '<circle cx="12" cy="5" r="1.300" fill="currentColor"/><circle cx="12" cy="12" r="1.300" fill="currentColor"/><circle cx="12" cy="19" r="1.300" fill="currentColor"/>',
    pz: '<path d="M8 5l11 7-11 7z" fill="currentColor"/>', rp: '<path d="M4.500 12a7.500 7.500 0 1 0 2.300-5.400M4.500 3.500v4h4"/>', ed: '<path d="M4 20l1-4L16 5l3 3L8 19z"/>', dz: '<path d="M5 7h14M9.500 7V4.500h5V7M7 7l1 13h8l1-13"/>' };
  function ik(k) { return '<svg class="gd-ic" viewBox="0 0 24 24" aria-hidden="true">' + IK[k] + '</svg>'; }

  // ---------------- būvklucīši vienkāršotajām bildēm (izmēri – cqw, bilde mērogojas pati) ----------------
  function av(c, s) { return '<span class="gd-av ' + c + '"' + (s ? ' style="width:' + s + 'cqw;height:' + s + 'cqw"' : '') + '></span>'; }
  function br(p, o, s) { return '<span class="gd-br" style="width:' + p + '%;' + (o ? 'opacity:' + o + ';' : '') + (s || '') + '"></span>'; }
  function ch(c, t, s) { return '<span class="gd-ch ' + c + '"' + (s ? ' style="' + s + '"' : '') + '>' + t + '</span>'; }
  function rw(h, s, a) { return '<div class="gd-rw"' + (s ? ' style="' + s + '"' : '') + (a || '') + '>' + h + '</div>'; }
  function kr(h, s, a) { return '<div class="gd-kr" style="' + (s || '') + '"' + (a || '') + '>' + h + '</div>'; }
  function sg(L, on, a) { return '<span class="gd-sg"' + (a || '') + '>' + L.map(function (x, i) { return '<i class="' + (i === on ? 'on' : '') + (x.charAt(0) === '#' ? ' ' + x.slice(1, 3) : '') + '">' + x.replace(/^#../, '') + '</i>'; }).join('') + '</span>'; }
  function po(t, k, s, a) { return '<span class="gd-po ' + (k || '') + '"' + (s ? ' style="' + s + '"' : '') + (a || '') + '>' + t + '</span>'; }
  function li(c, t, v, k) { return '<div class="gd-rw gd-li ' + (k || '') + '">' + av(c) + '<span class="gd-tx">' + t + '</span>' + v + '</div>'; }          // saraksta rinda
  function bt(p) { return br(p) + br(p * .6); }                                                                                                       // vārda vietā – strīpiņas
  // bildes daļa ar numuru n; kur numurs: l / r – blakus pa kreisi / pa labi, L / R – uz malas, t – uz augšmalas; skaitlis aiz tā – augstums (l.3 = 30 % no augšas)
  function g(n, r) { return ' data-g="' + n + '"' + (r ? ' data-gr="' + r + '"' : ''); }
  function ib(k, a) { return '<span class="gd-ib"' + (a || '') + '>' + ik(k) + '</span>'; }
  function kv(c, t, v, k) { return li(c + ' k', t, v, k); }                                                                                            // tas pats, bet komanda vai līga (krāsains kvadrāts)
  var SV = 'flex:none;width:6cqw;text-align:right';
  function sl(on, a) { return '<span class="gd-sw' + (on ? ' on' : '') + '"' + (a || '') + '></span>'; }                                              // slēdzis
  function kra(c, k, z) { c = c.split('+'); return '<i class="gd-kra' + (k ? ' ' + k : '') + '" style="background:linear-gradient(135deg,' + c[0] + ' 35%,' + (c[1] || c[0]) + ' 65%)' + (z ? ';width:' + z + 'cqw;height:' + z + 'cqw' : '') + '"></i>'; }      // krāsas aplis
  function lkarte(k, h, s, a, kl) { return '<div class="gd-lkr' + (kl ? ' ' + kl : '') + '" style="--k:' + k.split('+')[0] + ';--k2:' + (k.split('+')[1] || k) + ';' + (s || '') + '"' + (a || '') + '>' + h + '</div>'; }      // līgas kartīte ar krāsainajiem stūriem
  function pog(k, x, sark, a) { return '<span class="gd-po gd-pg" style="' + (sark ? 'color:var(--gs);border-color:color-mix(in srgb,var(--gs) 45%,transparent);background:none' : 'color:var(--d-t);border-color:var(--gl);background:var(--d-seg)') + '"' + (a || '') + '>' + ik(k) + x + '</span>'; }      // poga ar ikonu
  function tele(h, s) { return '<div class="gd-tel" style="' + (s || 'background:linear-gradient(170deg,#1e2a78,#0b1140 60%,#3b1d5e)') + '">' + h + '</div>'; }                                                              // telefona ekrāns
  function ikp(k) { return ik(k).replace('<svg', '<svg style="width:100%;height:100%"'); }                                                                                    // ikona rāmja lielumā
  var ZOB = ikp('ie');
  function dzivak(n, r) { return '<div class="gd-dk fn-kk" style="--k:#22d3ee;--k2:#22d3ee"><div class="gd-dr"><span class="gd-de">ESPN</span><b>' + n + '</b><i>Win 76%</i></div><span class="s fn-rz">' + r + '</span><small>Now 62.1 – 55.3 · 39 games left</small></div>'; }      // līgas kartīte īstajā izmērā – animāciju zīmē tas pats kods, kas lapā
  function appik(z) { return '<span class="gd-ai" style="width:' + z + 'cqw;height:' + z + 'cqw">' + D.app.r + '<img src="' + esc(D.app.u) + 'icon-192.png" alt="" onerror="this.remove()"></span>'; }

  // ---------------- lapu bildes: data-g – kura daļa (tā pati kārtība kā FAN_GD_DALAS) ----------------
  function bilde(k) {
    var DN = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
    if (k === 'st') return '<div style="font-size:2.900cqw;font-weight:700;margin:1cqw 0 3.200cqw">Team settings</div>' + sg(['ESPN league', 'Enter roster by hand'], 0, g(0, 'l'))
      + rw('<span class="gd-kr" style="flex:1;height:7cqw;display:flex;align-items:center;padding:0 2cqw;color:var(--d-m)"' + g(1, 'l') + '>fantasy.espn.com/hockey/league?leagueId=1204…</span>' + po('Connect', 'f', 'height:7cqw;font-size:2.100cqw;padding:0 3cqw', g(2, 'r')), 'margin-top:5.400cqw')
      + '<div style="margin-top:6.200cqw;width:fit-content"' + g(3, 'l') + '><b style="font-size:2.300cqw">Which team is yours?</b>' + rw(['Janis’s Scary Team', 'Kalvis’s Top-Notch', 'Agris’s Astounding'].map(function (x, i) { return '<span class="gd-po" style="height:5.600cqw' + (i ? ';color:var(--d-m);border-color:var(--gl);background:none' : '') + '">' + x + '</span>'; }).join(''), 'margin-top:1.900cqw') + '</div>'
      + kr(rw('<b class="gd-pl" style="font-size:3cqw">✓</b><span>Roster, scoring and opponent are loaded</span>'), 'margin-top:6.200cqw;padding:2.400cqw;border-color:rgba(52,211,153,.4)');
    if (k === 'ov') return kr(rw('<span class="gd-tx"><b style="font-size:2.700cqw">Tonight</b><span class="gd-dm" style="display:block;margin-top:.8cqw;font-size:1.600cqw">11 games · first puck 02:00</span></span><span class="gd-rw" style="align-items:flex-end;height:6.500cqw;gap:.9cqw">' + [40, 90, 6, 6, 6, 90, 60].map(function (h) { return '<i style="width:3.600cqw;height:' + h + '%;border-radius:.6cqw;background:' + (h < 70 && h > 10 ? 'var(--gv)' : 'var(--gp)') + '"></i>'; }).join('') + '</span>', 'height:10cqw;padding:0 2cqw'), '', g(0, 'l'))
      + '<div style="display:grid;grid-template-columns:1fr 1fr;gap:1.800cqw;margin-top:1.800cqw"' + g(1, 'l.3') + '>' + [['#22d3ee', '4.7 – 5.3', '44%', '7 – 3', '2 G · 3 A'], ['#a78bfa', '89.4 – 76.2', '76%', '31.2 – 24.6', '4.2 pts']].map(function (x) { return lkarte(x[0], rw(br(44) + '<b style="font-size:1.700cqw;color:color-mix(in srgb,' + x[0] + ' var(--gwp),var(--gwk))">Win ' + x[2] + '</b>', 'justify-content:space-between') + '<b style="display:block;margin:1.100cqw 0 .9cqw;font-size:3cqw">' + x[1] + '</b>' + br(60, .5) + '<div class="gd-rw" style="justify-content:space-between;height:4.200cqw;margin:1.300cqw -2cqw 0;padding:0 2cqw;border-top:1px solid var(--gl);background:rgba(2,4,46,.22);font-size:1.500cqw"' + g(2, 'l') + '><span class="gd-dm">LAST NIGHT</span><b>' + x[3] + '</b><b style="color:var(--go)">' + x[4] + '</b></div>', 'padding:1.500cqw 2cqw 0'); }).join('') + '</div>'
      + [['NOW', '#f87171', 'Start tonight: Jack Hughes', 'Fix lineup ›'], ['BEFORE PUCK', '#fbbf24', 'Add McAvoy, drop Cozens', 'Open ›'], ['THIS WEEK', 'var(--d-c)', 'Best move: add Hutson', 'Open ›']].map(function (x, i) { return '<div style="margin-top:' + (i ? .9 : 1.500) + 'cqw"' + g(3 + i, 'l') + '><span class="gd-ls" style="color:' + x[1] + '">● ' + x[0] + '</span>' + kr(rw('<span class="gd-tx">' + x[2] + '</span><span class="gd-rw"' + (i === 2 ? g(6, 'r') : '') + '>' + po(x[3], '', 'height:3.900cqw') + '<span class="gd-dm">×</span></span>', 'height:5.500cqw;padding:0 1.500cqw'), 'margin-top:.4cqw') + '</div>'; }).join('');
    if (k === 'mt') {
      var KL = 'flex:none;width:6.600cqw;text-align:center', PR = 'flex:none;width:6cqw;text-align:right', RI = [['y', 46, ['', 'c:NYR', '', 'c:BUF', 'c:BOS'], '7.7'], ['r', 38, ['', 'c:CBJ', '', 'c:TOR', 'o:DAL'], '6.5'], ['g', 52, ['', 'c:LAK', '', '', 'c:ANA'], '2.6']];
      return rw('<span class="gd-kr gd-rw" style="width:33cqw;height:7.200cqw;padding:0 1.500cqw;background:color-mix(in srgb,var(--d-c) 14%,var(--gc))"' + g(0, 'l') + '><span class="gd-ch" style="background:#d3203a;color:#fff">ESPN</span><span class="gd-tx">' + bt(70) + '</span><span class="gd-dm">▾</span></span><span style="flex:1"></span>' + sg(['This week', 'Next week'], 0, g(1, 'l')) + '<span class="gd-rw" style="gap:.8cqw"' + g(2, 'r') + '>' + ib('at') + ib('pu') + ib('ie') + '</span>')
        + '<div style="display:grid;grid-template-columns:1.950fr 1fr;gap:1.800cqw;margin-top:1.900cqw">' + kr('<div' + g(3, 'l') + '><div style="text-align:center"><b class="gd-pl" style="font-size:4.300cqw">89.4</b> <span class="gd-dm">vs</span> <b style="font-size:4.300cqw">76.2</b></div>' + rw(ch('c', '76% win chance', 'padding:0 1.100cqw') + ch('o', 'Open slots 8', 'padding:0 1.100cqw') + ch('p', 'Goalie starts 2', 'padding:0 1.100cqw'), 'justify-content:center;margin-top:1.200cqw;gap:.8cqw') + '</div><div class="gd-rw" style="margin-top:1.600cqw;gap:.7cqw"' + g(4, 'l') + '>' + DN.map(function (x, i) { var v = { 1: '26.0', 5: '30.0', 6: '25.8' }[i]; return '<span class="gd-kr" style="flex:1;min-width:0;border-radius:1cqw;padding:.9cqw 0;text-align:center;font-size:1.300cqw;' + (v ? '' : 'opacity:.45') + '"><span class="gd-dm">' + x + '</span><b style="display:block;margin-top:.4cqw;font-size:1.600cqw">' + (v || '–') + '</b></span>'; }).join('') + '</div>', 'padding:1.700cqw')
        + '<div' + g(5, 'r') + '><b style="font-size:2.200cqw">Action feed</b>' + [['#f87171', 'NOW', 84], ['#fbbf24', 'BEFORE PUCK', 72]].map(function (x) { return '<div class="gd-ls" style="color:' + x[0] + ';margin:1.100cqw 0 .6cqw">● ' + x[1] + '</div>' + kr('<div class="gd-tx">' + bt(x[2]) + '</div>', 'padding:1.500cqw 1.400cqw;border-radius:1.300cqw'); }).join('') + '</div></div>'
        + kr('<div class="gd-rw gd-dm" style="gap:0;height:3.800cqw;padding:0 1.600cqw;font-size:1.400cqw"><span class="gd-tx">Roster</span>' + ['Mon', 'Tue', 'Thu', 'Sat', 'Sun'].map(function (x) { return '<span style="' + KL + '">' + x + '</span>'; }).join('') + '<span style="' + PR + '">Proj</span></div>'
          + RI.map(function (x) { return '<div class="gd-rw gd-li" style="gap:0;height:5.700cqw">' + av(x[0]) + '<span class="gd-tx" style="margin-left:1.400cqw">' + bt(x[1]) + '</span>' + x[2].map(function (c) { return '<span style="' + KL + '">' + (c ? ch(c.charAt(0), c.slice(2)) : '<span class="gd-dm">·</span>') + '</span>'; }).join('') + '<b style="' + PR + '">' + x[3] + '</b></div>'; }).join('')
          + '<div class="gd-rw" style="gap:0;height:4.400cqw;padding:0 1.600cqw;border-top:1px solid var(--gl);background:rgba(251,191,36,.08);font-size:1.600cqw"' + g(7, 'l') + '><b class="gd-tx" style="color:var(--go)">Open slots</b>' + ['', '3', '', '1', '4'].map(function (x) { return '<span style="' + KL + '">' + (x ? ch('o', x, 'height:2.800cqw;min-width:2.800cqw') : '') + '</span>'; }).join('') + '<span style="' + PR + '"></span></div>', 'margin-top:1.900cqw;overflow:hidden', g(6, 'l.4'));
    }
    if (k === 'pk') return rw(sg(['Tonight', 'This week', 'Next week', 'Season'], 1, g(0, 'l')) + sg(['All', 'F', 'D', 'Goalies'], 0), 'justify-content:space-between')
      + kr(rw('<span class="gd-tx">Best 2 moves together <b class="gd-pl" style="font-size:2.500cqw">+7.3</b></span>' + av('y') + av('b') + po('Try all'), 'height:7cqw;padding:0 1.600cqw'), 'margin-top:1.800cqw;border-color:rgba(52,211,153,.38);background:color-mix(in srgb,var(--d-c) 8%,var(--gc))', g(1, 'l'))
      + '<div style="display:grid;grid-template-columns:1.720fr 1fr;gap:1.800cqw;margin-top:1.800cqw;height:38.600cqw"><div class="gd-kr" style="overflow:hidden;position:relative"' + g(2, 'l.5') + '><div class="gd-rw gd-dm" style="height:4.400cqw;padding:0 1.600cqw;font-size:1.450cqw"><span class="gd-tx">Free agent</span>' + ['Tue', 'Sat', 'Sun'].map(function (x) { return '<span style="width:4.600cqw;text-align:center">' + x + '</span>'; }).join('') + '<span style="' + SV + '">For you</span></div>'
      + [['y', 56, ['z:NYI', 'c:NYI', 'z:NJD'], '+4.9', 'on'], ['r', 44, ['z:CBJ', 'c:TOR', 'c:DAL'], '+4.2'], ['g', 52, ['z:MIN', 'n:·', 'z:BOS'], '+3.6'], ['b', 40, ['z:NYR', 'p:BUF', 'c:STL'], '+3.1'], ['v', 50, ['n:·', 'z:WSH', 'z:EDM'], '+2.8']].map(function (x) { return li(x[0], bt(x[1]), x[2].map(function (c) { return ch(c.charAt(0), c.slice(2)); }).join('') + '<b class="gd-pl" style="' + SV + '">' + x[3] + '</b>', x[4]); }).join('') + '<span style="position:absolute;right:.5cqw;top:0;bottom:0;width:7.400cqw"' + g(3, 'b') + '></span></div>'
      + kr(rw(av('y') + br(52)) + '<div class="gd-pl" style="font-size:5cqw;line-height:1.100;margin-top:1.200cqw">+4.9 <span class="gd-dm" style="font-size:1.600cqw;font-weight:600">points this week</span></div><div style="margin-top:1.500cqw"' + g(4, 'r') + '><div class="gd-ls gd-dm">WHO GOES</div>' + ['r', 'b', 'g'].map(function (x, i) { return '<div class="gd-rw" style="height:5.200cqw;padding:0 1cqw;margin-top:.8cqw;border-radius:1.200cqw;border:1px solid ' + (i ? 'var(--gl)' : 'rgba(251,133,133,.6)') + ';background:' + (i ? 'none' : 'rgba(251,133,133,.12)') + '">' + av(x, 3.400) + '<span class="gd-tx">' + br(74 - i * 12) + '</span><b class="gd-pl" style="font-size:1.700cqw">+' + ['4.9', '3.1', '1.4'][i] + '</b></div>'; }).join('') + '</div>' + po('Try in my lineup', 'f', 'width:100%;margin-top:1.500cqw', g(5, 'r')), 'padding:1.800cqw') + '</div>';
    if (k === 'tr') {
      var pus = function (n, k2, m, L, j) { return kr('<div class="gd-ls" style="padding:1.700cqw 1.500cqw 1.200cqw;color:' + k2 + '">' + n + '</div>' + L.map(function (x, i) { return li(x[0], bt(x[1]), '<b style="font-size:1.900cqw">' + x[2] + '</b><span class="gd-ib" style="width:3.200cqw;height:3.200cqw;border-radius:50%;' + (m[i] ? 'background:' + k2 + ';color:var(--gk);border:0' : '') + '">' + (m[i] ? ik('ok') : ik('pl')) + '</span>', m[i] ? j : ''); }).join(''), 'overflow:hidden', g(n === 'YOU GIVE' ? 1 : 2, 't')); };
      return '<div style="width:fit-content"' + g(0, 'l') + '>' + rw('<span class="gd-ls gd-dm">TRADE WITH</span>' + ['All teams', 'MMT', 'KTT', 'AAT'].map(function (x, i) { return '<span class="gd-po" style="border-radius:9cqw;' + (i === 2 ? '' : 'color:var(--d-m);border-color:var(--gl);background:none') + '">' + x + '</span>'; }).join('')) + '</div><div class="gd-tr2" style="display:grid;grid-template-columns:1fr 1.060fr 1fr;gap:1.500cqw;margin-top:2.800cqw;height:50.700cqw">'
        + pus('YOU GIVE', 'var(--gs)', [0, 1, 0, 1, 0, 0], [['y', 60, '145'], ['g', 50, '109'], ['r', 64, '102'], ['b', 46, '95'], ['v', 56, '94'], ['g', 48, '90']], 'w')
        + kr('<b class="gd-pl" style="display:block;font-size:2.800cqw;white-space:nowrap">Both teams win</b><div style="position:relative;height:1.300cqw;margin:4.600cqw 0 4cqw;border-radius:2cqw;background:linear-gradient(90deg,rgba(248,113,113,.5),var(--gp) 45% 55%,rgba(52,211,153,.55))"><i style="position:absolute;left:62%;top:-.7cqw;width:2.700cqw;height:2.700cqw;border-radius:50%;background:var(--d-v)"></i><i style="position:absolute;left:80%;top:-.7cqw;width:2.700cqw;height:2.700cqw;border-radius:50%;background:var(--d-c)"></i><b style="position:absolute;right:4%;top:-3.600cqw;font-size:1.700cqw;white-space:nowrap">You +44</b><b style="position:absolute;left:50%;top:2.600cqw;font-size:1.700cqw;white-space:nowrap">Them +11</b></div>'
          + '<div class="gd-ls" style="color:var(--gs);margin-bottom:.8cqw">YOU GIVE</div>' + rw(av('g', 3.600) + av('b', 3.600)) + '<div class="gd-ls" style="color:var(--gv);margin:1.800cqw 0 .8cqw">YOU GET</div>' + rw(av('r', 3.600)) + '<div style="margin-top:2.200cqw;font-size:1.700cqw;font-weight:700">Your lineup, week by week</div>' + ['Dec 28', 'Jan 4', 'Jan 11'].map(function (x, i) { return rw('<span class="gd-dm" style="width:7cqw;font-size:1.500cqw">' + x + '</span><span class="gd-tx" style="height:1.100cqw;border-radius:1cqw;background:var(--gp);position:relative"><i style="position:absolute;left:50%;top:0;height:100%;width:' + [14, 8, 26][i] + '%;border-radius:1cqw;background:var(--gv)"></i></span><b class="gd-pl" style="font-size:1.600cqw">+' + ['5.3', '2.6', '9.5'][i] + '</b>', 'margin-top:1.200cqw'); }).join('') + po('Copy offer', 'f', 'width:100%;margin-top:2cqw'), 'padding:2.300cqw 1.800cqw 1.800cqw', g(3, 't'))
        + pus('YOU GET', 'var(--gv)', [0, 0, 1, 0, 0, 0], [['v', 58, '127'], ['g', 64, '126'], ['r', 52, '124'], ['y', 48, '117'], ['b', 60, '111'], ['r', 44, '111']], 'on') + '</div>';
    }
    if (k === 'bs') return '<div style="display:grid;grid-template-columns:1fr 1fr;gap:2cqw;margin-top:4cqw">' + [['SELL HIGH', 'var(--go)', 'They score more than expected', '#fdba74', 0, [[58, 42, '+11.0'], [50, 50, '+10.1'], [66, 34, '+4.6'], [74, 26, '+4.3'], [80, 20, '+3.0']]], ['BUY LOW', 'var(--gv)', 'Unlucky – the goals should come', '', 1, [[72, 28, '−4.7'], [70, 30, '−2.9'], [68, 32, '−2.8'], [82, 18, '−2.4'], [78, 22, '−2.1']]]].map(function (x) { return kr('<div class="gd-bh" style="padding:2.200cqw 1.800cqw 1.600cqw 3cqw"><div class="gd-ls" style="color:' + x[1] + '">' + x[0] + '</div><b style="display:block;margin-top:.7cqw;font-size:1.900cqw">' + x[2] + '</b></div>' + x[5].map(function (y, i) { return '<div class="gd-rw gd-li" style="height:8.200cqw">' + av(['y', 'r', 'g', 'b', 'v'][i]) + '<span class="gd-tx">' + (x[4] === 0 && i === 0 ? '' : bt(80)) + '</span><span style="width:11cqw"' + (x[4] === 0 && i === 0 ? g(2, 'L') : '') + '><span style="display:flex;height:1.300cqw;border-radius:1cqw;overflow:hidden;background:var(--gp)"><i style="width:' + y[0] + '%"></i><i style="width:' + y[1] + '%;background:' + (x[3] || 'repeating-linear-gradient(135deg,var(--gv) 0 .4cqw,transparent .4cqw .8cqw)') + '"></i></span></span><b style="width:5.400cqw;text-align:right;color:' + x[1] + '">' + y[2] + '</b>' + (i < 5 ? po('Find offers', '', 'height:4.400cqw;padding:0 1cqw;font-size:1.450cqw', x[4] === 1 && i === 0 ? g(3, 'r') : '') : '') + '</div>'; }).join(''), 'overflow:hidden', g(x[4], 'L.078')); }).join('') + '</div>';
    if (k === 'sc') {
      var K = [['CBJ', ['p:PHI', 'n:MTL', 'n:WSH', 's:EDM'], '4', '2', '3'], ['STL', ['s:FLA', 'n:TBL', '', 'n:NYR'], '3', '2', '2'], ['MTL', ['', 'n:CBJ', 'z:TOR', 's:DAL'], '3', '1', '3', 4], ['NJD', ['', 'h:NYR', 'n:BUF', 'n:BOS'], '3', '1', '3', 1], ['VGK', ['s:CAR', 'z:ANA', 'z:SJS', ''], '3', '1', '2'], ['DAL', ['', 'z:CGY', '', 'n:MTL'], '2', '1', '2']];
      return rw(sg(['This week', 'Next week', 'In 2 weeks'], 0, g(0, 'l')) + sg(['For skaters', 'For goalies'], 0, g(4, 'r')), 'justify-content:space-between') + kr('<div class="gd-rw" style="height:10.400cqw;padding:0 1.600cqw;gap:1cqw"><span style="width:15cqw" class="gd-dm">32 teams</span><span class="gd-rw" style="flex:1;gap:1cqw"' + g(1, 'l') + '>' + [['21', 'Mon', '5 games', 'var(--gv)', 31], ['22', 'Tue', '11 games', 'var(--d-c)', 69], ['26', 'Sat', '11 games', 'var(--d-c)', 69], ['27', 'Sun', '7 games', 'var(--gv)', 44]].map(function (x) { return '<span class="gd-rw" style="flex:1;gap:.9cqw;justify-content:center"><span style="display:grid;place-items:center;width:5.400cqw;height:5.400cqw;border-radius:50%;background:radial-gradient(closest-side,var(--gc) 78%,transparent 80%),conic-gradient(' + x[3] + ' ' + x[4] + '%,var(--gp) 0);font-size:1.800cqw">' + x[0] + '</span><span style="font-size:1.350cqw;line-height:1.350"><span class="gd-dm">' + x[1] + '</span><br><b style="white-space:nowrap">' + x[2].replace(' games', '<span class="gd-mz"> games</span>') + '</b></span></span>'; }).join('') + '</span><span class="gd-rw gd-dm" style="width:15cqw;font-size:1.350cqw;gap:0;text-align:center"' + g(5, 'r.02') + '><i style="flex:1">GP</i><i style="flex:1">Light</i><i style="flex:1">Left</i></span></div>'
        + K.map(function (r, j) { return '<div class="gd-rw gd-li" style="gap:1cqw;height:7.100cqw"><span class="gd-rw" style="width:15cqw;gap:1cqw"><b>' + r[0] + '</b>' + (r[5] ? ch('v', '★ ' + r[5], 'height:2.700cqw;min-width:0').replace('<span ', '<span' + (j === 2 ? g(3, 'r') : '') + ' ') : '') + '</span><span class="gd-rw" style="flex:1;gap:1cqw"' + g(2, 'l.055') + '>' + r[1].map(function (c) { var q = c.charAt(0); return '<span style="flex:1;height:4.400cqw;display:grid;place-items:center;border-radius:1cqw;font-size:1.600cqw;' + (!c ? '' : q === 'z' ? 'background:rgba(52,211,153,.18);color:var(--gz)' : q === 's' ? 'background:rgba(248,113,113,.18);color:var(--gs)' : q === 'h' ? 'background:var(--d-seg);box-shadow:inset 0 0 0 1px #fbbf24' : 'background:rgba(148,163,184,.13)') + '">' + c.slice(2) + '</span>'; }).join('') + '</span><span class="gd-rw" style="width:15cqw;gap:0;text-align:center;font-size:1.700cqw"' + g(5) + '>' + [2, 3, 4].map(function (i) { return '<i style="flex:1">' + r[i] + '</i>'; }).join('') + '</span></div>'; }).join(''), 'margin-top:2cqw;overflow:hidden;position:relative');
    }
    if (k === 'fc') return '<div class="gd-kr gd-rw" style="height:6.400cqw;padding:0 2cqw"' + g(0, 'l') + '><span class="gd-dm" style="display:flex;align-items:center;gap:1.400cqw">' + ik('me').replace('<svg', '<svg style="width:2.400cqw;height:2.400cqw"') + 'Search any player…</span></div><div style="display:grid;grid-template-columns:2.150fr 1fr;gap:1.800cqw;margin-top:1.800cqw;height:50.600cqw">'
      + kr('<div class="gd-rw" style="gap:2.200cqw"><span style="flex:none;width:13cqw;height:13cqw;border-radius:2cqw;background:linear-gradient(160deg,#d3203a,#8a1525);position:relative;overflow:hidden"><i style="position:absolute;left:31%;top:20%;width:38%;height:42%;border-radius:50%;background:#f1d3ba"></i><i style="position:absolute;left:10%;top:68%;width:80%;height:60%;border-radius:50%;background:#fff"></i></span><span class="gd-tx"><b style="font-size:3.300cqw;font-weight:600">Juraj Slafkovský</b><span style="display:block;width:fit-content;margin-top:1cqw"' + g(1, 'r') + '><span style="display:flex;align-items:flex-end;gap:1.600cqw"><b style="font-size:6.400cqw;line-height:1">3.68</b><b class="gd-pl" style="font-size:1.900cqw">▲ 89%</b></span><span class="gd-dm" style="font-size:1.500cqw">FP/G · last 14 days</span></span></span></div><div style="display:grid;grid-template-columns:1fr 1fr;gap:2.400cqw;margin-top:2.600cqw;padding-top:2cqw;border-top:1px solid var(--gl)"><div' + g(2, 'l') + '><div class="gd-dm" style="font-size:1.500cqw">Last 10 games</div><div style="position:relative;display:flex;align-items:flex-end;gap:.7cqw;height:17cqw;margin-top:1.200cqw">' + [20, 58, 28, 22, 70, 84, 42, 96, 60, 24].map(function (h) { return '<i style="flex:1;height:' + h + '%;border-radius:.6cqw .6cqw 0 0;background:var(--d-c);' + (h < 36 ? 'opacity:.4' : '') + '"></i>'; }).join('') + '<i style="position:absolute;left:0;right:0;bottom:36%;border-top:.25cqw dashed var(--d-m)"></i></div></div><div style="height:fit-content"' + g(3, 'r') + '><div class="gd-dm" style="font-size:1.500cqw">This week</div><div class="gd-rw" style="gap:.6cqw;margin-top:1.200cqw">' + [['Tue', 'CBJ', ''], ['Thu', '–', ''], ['Sat', 'TOR', 'z'], ['Sun', 'DAL', 's']].map(function (x) { return '<span style="flex:1;padding:1.100cqw 0;border-radius:1.100cqw;text-align:center;font-size:1.300cqw;background:' + (x[2] === 'z' ? 'rgba(52,211,153,.16)' : x[2] === 's' ? 'rgba(248,113,113,.16)' : 'var(--d-seg)') + '"><span class="gd-dm">' + x[0] + '</span><b style="display:block;margin-top:.5cqw;font-size:1.550cqw;color:' + (x[2] === 'z' ? 'var(--gz)' : x[2] === 's' ? 'var(--gs)' : 'inherit') + '">' + x[1] + '</b></span>'; }).join('') + '</div></div></div>', 'padding:2.200cqw;background:linear-gradient(120deg,color-mix(in srgb,#d3203a 24%,var(--gc)),var(--gc) 62%)')
      + kr('<div style="padding:1.400cqw 1.400cqw .6cqw">' + sg(['My team', 'Hot', 'Rising', 'Free'], 0).replace('class="gd-sg"', 'class="gd-sg" style="display:flex;justify-content:space-between"').replace(/<i class="/g, '<i style="padding:.9cqw .7cqw;font-size:1.300cqw" class="') + '</div>' + [['r', 60, '3.68', '89%'], ['b', 50, '2.92', '64%'], ['g', 56, '3.38', '25%'], ['y', 44, '2.62', '17%'], ['v', 52, '2.72', '16%']].map(function (x, i) { return li(x[0], bt(x[1]), '<span style="text-align:right"><b style="font-size:1.800cqw">' + x[2] + '</b><b class="gd-pl" style="display:block;font-size:1.250cqw">▲ ' + x[3] + '</b></span>', i ? '' : 'on').replace('gd-li ', 'gd-li" style="height:8.300cqw'); }).join('').replace(/style="height:8\.300cqw(on)?"/g, function (_, o) { return 'style="height:8.300cqw' + (o ? ';background:color-mix(in srgb,var(--d-c) 14%,transparent)' : '') + '"'; }), 'overflow:hidden', g(4, 'r.075')) + '</div>';
    var ESPN = '<span class="gd-ch" style="background:#d3203a;color:#fff">ESPN</span>';
    if (k === 'se') return rw('<b class="gd-tx" style="font-size:2.700cqw">Team settings</b><span class="gd-rw" style="gap:1cqw"' + g(2, 'l') + '>' + pog('pl', 'Add another league') + pog('dz', 'Remove league', 1) + '</span>' + po('Done', 'f', 'height:5.200cqw', g(6, 'r')), 'margin-top:.6cqw')
      + rw(lkarte('#22d3ee', rw(ESPN + '<span class="gd-tx"><b style="font-size:2.200cqw">IceMath ESPN Points</b><span class="gd-dm" style="display:block;margin-top:.5cqw;font-size:1.450cqw;white-space:nowrap">Janis’s Scary Team · 4 teams · points league · F9 D5 G2</span></span>'), 'flex:1;padding:1.900cqw 2cqw', g(0, 'l')) + pog('ed', 'Edit', 0, g(1, 'r')), 'margin-top:2.900cqw')
      + '<div style="margin-top:3.300cqw">' + sg(['ESPN league', 'Enter roster by hand'], 0, g(3, 'l')) + '</div>'
      + '<div style="margin-top:3.500cqw;width:fit-content"' + g(4, 'l') + '><div class="gd-ls gd-dm" style="margin-bottom:1cqw">WHICH TEAM IS YOURS?</div>' + rw(['Janis’s Scary Team', 'Kalvis’s Top-Notch', 'Agris’s Astounding'].map(function (x, i) { return '<span class="gd-po" style="height:5.200cqw' + (i ? ';color:var(--d-m);border-color:var(--gl);background:none' : '') + '">' + x + '</span>'; }).join(''), 'gap:1cqw') + '</div>'
      + '<div style="margin-top:3.500cqw;width:fit-content"' + g(5, 'l') + '><div class="gd-ls gd-dm" style="margin-bottom:1cqw">PROJECTIONS USE FP/G FROM · ALL YOUR LEAGUES</div>' + sg(['Best estimate', 'Season', 'Last 30 days', 'Last 14 days'], 0) + '</div>'
      + '<div class="gd-dm" style="margin-top:1.400cqw;font-size:1.500cqw">Best estimate = the season with a little recent form. The most accurate in our tests.</div>';
    if (k === 'sk') { var KA = '#fbbf24+#f43f5e'; return lkarte(KA, rw(ESPN + '<span class="gd-tx"><b style="font-size:2.400cqw">My points league</b><span class="gd-dm" style="display:block;margin-top:.5cqw;font-size:1.500cqw">Scary Team</span></span>'), 'padding:2.100cqw 2cqw;margin-top:.6cqw')
      + kr(rw([['League name', 'My points league'], ['Team name', 'Scary Team']].map(function (x) { return '<span class="gd-tx"><span class="gd-dm" style="display:block;margin-bottom:.9cqw;font-size:1.550cqw">' + x[0] + '</span><span class="gd-kr" style="display:flex;align-items:center;height:6cqw;padding:0 1.600cqw;background:var(--gk)">' + x[1] + '</span></span>'; }).join(''), '', g(0, 'l.65'))
        + '<div class="gd-dm" style="margin:2.500cqw 0 1cqw;font-size:1.550cqw">Colour</div>' + rw(D.kr.filter(function (c) { return c.indexOf('+') < 0; }).map(function (c) { return kra(c); }).join(''), 'gap:1.150cqw;width:fit-content', g(1, 'l'))
        + rw(D.kr.filter(function (c) { return c.indexOf('+') > 0; }).map(function (c) { return kra(c, c === KA ? 'on' : ''); }).join(''), 'gap:1.150cqw;width:fit-content;margin-top:1.700cqw', g(2, 'l')).replace('gd-rw', 'gd-rw gd-k2')
        + '<div class="gd-dm" style="margin-top:1.900cqw;font-size:1.500cqw">ESPN name: “IceMath ESPN Points” · team “Janis’s Scary Team”. Changes apply after Save.</div>' + rw(po('Save', 'f', 'height:5.400cqw;padding:0 3cqw', g(3, 'l')) + po('Use original', '', 'height:5.400cqw;color:var(--d-m);border-color:var(--gl);background:none') + po('Cancel', '', 'height:5.400cqw;color:var(--d-m);border-color:var(--gl);background:none'), 'gap:1.200cqw;margin-top:2.200cqw'), 'margin-top:2cqw;padding:2.400cqw 2.200cqw'); }
    if (k === 'sg') { var RR = function (n, t, m, x) { return '<div class="gd-rw" style="justify-content:space-between;gap:3cqw;min-height:7.300cqw;border-top:1px solid var(--gl)"' + g(n, 'l') + '><span><b style="font-size:2cqw">' + t + '</b>' + (m ? '<span class="gd-dm" style="display:block;margin-top:.4cqw;font-size:1.450cqw">' + m + '</span>' : '') + '</span>' + x + '</div>'; };
      return rw('<span style="width:5cqw">' + D.app.r + '</span><b class="gd-tx" style="font-size:2.300cqw">NHL stats</b><span class="gd-rw gd-kr" style="gap:1cqw;height:5cqw;padding:0 1.400cqw;border-color:var(--d-c);color:var(--d-c)"><span style="width:2.600cqw;height:2.600cqw">' + ZOB + '</span><span class="gd-ch o" style="height:2.500cqw">PRO</span></span>', 'height:5.400cqw;margin-top:-.8cqw')
        + '<div style="position:relative;margin-top:1.200cqw"><div style="position:absolute;left:0;top:1cqw;width:22cqw;opacity:.55">' + br(80, 1, 'height:2.600cqw;margin-bottom:2.400cqw') + [70, 88, 60, 82, 74].map(function (p) { return br(p, .6, 'margin-bottom:2.200cqw'); }).join('') + '</div>'
        + kr('<div class="gd-rw" style="justify-content:space-between;height:5.600cqw"><b style="font-size:2.200cqw">Settings</b><span class="gd-dm">×</span></div>' + RR(0, 'Signed in', 'Plan: Pro', po('Log out', '', 'height:4.400cqw;color:var(--d-t);border-color:var(--gl);background:none')) + RR(1, 'Theme', '', sg(['Dark', 'Light'], 0)) + RR(2, 'Table swipe hint', 'Wide tables slide once on a phone', sl(1)) + RR(3, 'League card animation', 'The coloured corners move now and then', sl(1)) + RR(4, 'Goal light', 'The card flashes red when your team scores', sl(1)) + RR(5, 'Layout', 'Only on phones and tablets', sg(['Phone', 'Tablet', 'Desktop'], 0)), 'width:60cqw;margin-left:auto;padding:0 2.200cqw .6cqw;background:var(--gc);box-shadow:0 1cqw 3cqw rgba(0,0,0,.3)') + '</div>'; }
    if (k === 'ap') { var KO = ['#3b82f6', '#10b981', '#f59e0b', '#8b5cf6', '#ef4444', '#14b8a6', '#64748b', '#ec4899', '#22c55e', '#6366f1', '#f97316', '#0ea5e9'];
      return '<div style="display:flex;justify-content:center;gap:15cqw;margin-top:-.4cqw">' + tele('<div class="gd-dm" style="text-align:center;font-size:4.600cqw;font-weight:300;margin:3cqw 0 3.600cqw;color:#fff">9:41</div><div style="display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:2.100cqw 1.500cqw">' + KO.map(function (c) { return '<i style="aspect-ratio:1;border-radius:26%;background:' + c + ';opacity:.5"></i>'; }).join('') + '<span style="display:grid;justify-items:center"' + g(0, 'r.4') + '>' + appik(4.300) + '<span style="margin-top:.6cqw;font-size:1.100cqw;color:#fff;white-space:nowrap">NHL stats</span></span></div>')
        + tele('<div' + g(1, 'r.12') + '><div style="display:flex;justify-content:space-between;font-size:1.200cqw;color:#fff;padding:0 .4cqw"><span>9:41</span><span>●●●</span></div>' + rw('<span style="width:4.200cqw">' + D.app.r + '</span><b class="gd-tx" style="color:#fff;font-size:1.700cqw">NHL stats</b><span class="gd-dm" style="width:2cqw;height:2cqw">' + ZOB + '</span>', 'gap:.8cqw;margin-top:1.100cqw') + '</div><div style="margin-top:2.200cqw;color:#fff"' + g(2, 'r') + '><b style="font-size:2.100cqw;white-space:nowrap">Fantasy overview</b>'
          + lkarte('#22d3ee', '<b style="font-size:2.400cqw">89.4 – 76.2</b><div class="gd-dm" style="margin-top:.4cqw;font-size:1.200cqw">Win 76%</div>', 'margin-top:1.500cqw;padding:1.400cqw;border-radius:1.500cqw') + lkarte('#fbbf24+#f43f5e', '<b style="font-size:2.400cqw">4.7 – 5.3</b><div class="gd-dm" style="margin-top:.4cqw;font-size:1.200cqw">Win 44%</div>', 'margin-top:1.200cqw;padding:1.400cqw;border-radius:1.500cqw') + '<div class="gd-ls" style="margin-top:1.700cqw;color:#f87171;font-size:1.100cqw">● NOW</div><div style="margin-top:.7cqw;padding:1.300cqw;border-radius:1.200cqw;background:rgba(255,255,255,.07)">' + br(86, 1, 'background:rgba(255,255,255,.35)') + '</div></div>'
          + '<div style="position:absolute;left:1.200cqw;right:1.200cqw;bottom:1.300cqw;height:5.400cqw;border-radius:1.800cqw;background:rgba(255,255,255,.1);display:flex;align-items:center;justify-content:space-around;color:#cbd5e1"' + g(3, 'r') + '>' + ['ov', 'mt', 'pk', 'sc', 'dt'].map(function (x, i) { return '<span style="width:2.200cqw;height:2.200cqw' + (i ? '' : ';color:#22d3ee') + '">' + ikp(x) + '</span>'; }).join('') + '</div>', 'background:linear-gradient(180deg,#05084a,#02032c)') + '</div>'; }
    return '';
  }

  // ---------------- kustīgās darbības: slāņi l, kadri k = [slānis, kursora vieta (klase), klikšķis?, paraksts] ----------------
  function vi(t) { return '<div class="gd-vi">' + t + '</div>'; }
  function galds(L) { return kr(L, 'overflow:hidden'); }
  var VS = function (a, b, p, q) { return kr('<b class="' + (a > b ? 'gd-pl' : '') + '" style="font-size:7cqw">' + a.toFixed(1) + '</b> <span class="gd-dm">vs</span> <b style="font-size:7cqw">' + b.toFixed(1) + '</b><div class="gd-dm" style="font-size:2.600cqw;margin-top:1cqw">win chance ' + (q ? q + '% → ' : '') + '<b class="' + (p >= 50 ? 'gd-pl' : '') + '">' + p + '%</b></div>', 'margin-top:2.400cqw;padding:2.600cqw;text-align:center'); };
  function tj(h) { return '<div class="gd-kr" style="padding:2.200cqw 2.600cqw;border-color:color-mix(in srgb,var(--d-c) 50%,transparent);background:color-mix(in srgb,var(--d-c) 12%,var(--gc))"><span style="color:var(--d-c)" class="gd-ls">TRYING</span><div class="gd-rw" style="margin-top:1.200cqw">' + h + '</div></div>'; }
  function lg(k, n, r, a) { return '<div class="gd-kr gd-rw" style="padding:2.400cqw 2.600cqw;background:color-mix(in srgb,' + k + ' 16%,var(--gc));border-color:color-mix(in srgb,' + k + ' 55%,transparent)"' + (a || '') + '><span class="gd-ch" style="background:#d3203a;color:#fff">ESPN</span><span class="gd-tx"><b>' + n + '</b><br><small>' + r + '</small></span><span class="gd-dm">▾</span></div>'; }
  var ES = '<span class="gd-ch" style="background:#d3203a;color:#fff">ESPN</span>', AIN = null;
  function buve() { AIN = {                                 // pēc datu saņemšanas (vajag aplikācijas adresi un līgu krāsas)
    con: ['Connect an ESPN league', [
      '<div class="gd-kr" style="overflow:hidden"><div class="gd-rw" style="padding:2cqw 2.400cqw;border-bottom:1px solid var(--gl);gap:1.200cqw"><i class="gd-pu" style="background:#fb7185"></i><i class="gd-pu" style="background:#fbbf24"></i><i class="gd-pu" style="background:#34d399"></i><span class="gd-tx x1" style="margin-left:1cqw;padding:1.500cqw 2cqw;border-radius:5cqw;background:var(--d-seg);font-size:2.700cqw;white-space:nowrap;overflow:hidden"><mark style="padding:.5cqw 0">espn.com/hockey/league?leagueId=1204…</mark></span></div><div style="padding:3cqw 2.400cqw 3.400cqw"><b style="font-size:3.800cqw">Your league on ESPN</b><div class="gd-tx" style="margin-top:2cqw">' + br(64) + br(44) + '</div></div></div>',
      vi('My team') + kr('<span class="gd-dm x4">Paste league link or ID</span>', 'padding:3cqw') + po('Connect', 'f', 'margin-top:2.600cqw;width:100%'),
      vi('My team') + kr('<span>espn.com/hockey/league?leagueId=1204…</span>', 'padding:3cqw;border-color:var(--d-c)') + po('Connect', 'f x2', 'margin-top:2.600cqw;width:100%'),
      vi('Which team is yours?') + galds(kv('y', 'Magnus’s Magnificent', '') + kv('r', 'Janis’s Scary Team', '', 'x3') + kv('b', 'Kalvis’s Top-Notch', '')),
      '<div style="text-align:center"><b class="gd-pl" style="font-size:11cqw;line-height:1">✓</b><div style="font-size:4.400cqw;margin-top:1.400cqw">Your team is ready</div><small>roster · scoring · opponent</small></div>'],
      [[0, 'x1', 0, 'Copy the address of your ESPN league'], [0, 'x1', 1, 'Copy the address of your ESPN league'], [1, 'x4', 1, 'Paste it here'], [2, 'x2', 1, 'Press Connect'], [3, 'x3', 0, 'Tap your team'], [3, 'x3', 1, 'Tap your team'], [4, '', 0, 'Everything else loads by itself']]],
    han: ['Add a team by hand', [
      vi('Add your players') + kr('<span class="gd-dm x1">Type a name or a team</span>', 'padding:3cqw'),
      vi('Add your players') + kr('mcdav<span style="color:var(--d-c)">|</span>', 'padding:3cqw;border-color:var(--d-c)') + '<div style="margin-top:1.600cqw">' + galds(li('y', 'Connor McDavid', '<small>EDM · C</small>', 'x2')) + '</div>',
      vi('Your players') + galds(li('y', 'Connor McDavid', '<b class="gd-pl">✓</b>') + li('g', 'Cale Makar', '<b class="gd-pl">✓</b>') + li('r', 'Jack Hughes', '<b class="gd-pl">✓</b>'))],
      [[0, 'x1', 1, 'Type a player’s name'], [1, 'x2', 0, 'Tap him in the list'], [1, 'x2', 1, 'Tap him in the list'], [2, '', 0, 'Do the same for the whole team'], [2, '', 0, 'Or paste your whole team page at once']]],
    dar: ['Do a task', [
      '<span class="gd-ls" style="color:var(--go)">● BEFORE PUCK</span>' + kr(rw('<span class="gd-tx">Add McAvoy, drop Cozens<br><small>+4.9 projected points</small></span>' + po('Open ›', 'x1'), 'padding:2.800cqw'), 'margin-top:1.600cqw'),
      vi('Pickups') + galds(li('y', 'McAvoy', '<b class="gd-pl">+4.9</b>', 'on') + '<div class="gd-ls gd-dm" style="padding:2.200cqw 2.400cqw 1cqw">WHO GOES</div>' + li('r', 'Cozens', '', 'w')),
      '<div style="text-align:center;font-size:4.200cqw">Make this move in ESPN</div>' + kr(rw(av('y') + '<span class="gd-tx">Add McAvoy</span><b class="gd-pl">✓</b>', 'padding:2.200cqw 2.600cqw') + rw(av('r') + '<span class="gd-tx">Drop Cozens</span><b class="gd-pl">✓</b>', 'padding:2.200cqw 2.600cqw;border-top:1px solid var(--gl)'), 'margin-top:2.400cqw'),
      '<div style="text-align:center"><b class="gd-pl" style="font-size:11cqw;line-height:1">✓</b><div style="font-size:4.400cqw;margin-top:1.400cqw">The task is gone</div><small>after 2 minutes, or press Refresh</small></div>'],
      [[0, 'x1', 0, 'Press Open ›'], [0, 'x1', 1, 'Press Open ›'], [1, '', 0, 'The move is already picked'], [2, '', 0, 'Make it in ESPN'], [3, '', 0, 'The task disappears by itself']]],
    pas: ['Hide a task', [
      '<span class="gd-ls" style="color:var(--d-c)">● THIS WEEK</span>' + kr(rw('<span class="gd-tx">Best move: add Hutson</span>' + po('Open ›') + '<span class="gd-dm x1" style="font-size:4.400cqw">×</span>', 'padding:2.800cqw'), 'margin-top:1.600cqw'),
      '<span class="gd-ls" style="color:var(--d-c)">● THIS WEEK</span>' + kr(rw('<span class="gd-tx gd-dm">Hidden until next week</span><b class="x2" style="color:var(--d-c)">Undo</b>', 'padding:3.400cqw 2.800cqw'), 'margin-top:1.600cqw')],
      [[0, 'x1', 0, 'Tap × on the right'], [0, 'x1', 1, 'Tap × on the right'], [1, '', 0, 'It is hidden'], [1, 'x2', 0, 'Undo brings it back']]],
    nak: ['See last night', [
      kr('<div style="padding:2.600cqw 2.800cqw">' + rw(br(44) + '<b style="font-size:3cqw;color:var(--d-c)">Win 20%</b>', 'justify-content:space-between') + '<b style="display:block;margin-top:1.800cqw;font-size:5.400cqw">75.6 – 88.0</b></div><div class="gd-rw x1" style="justify-content:space-between;padding:2.200cqw 2.800cqw;border-top:1px solid var(--gl);background:var(--gp)"><span><small>LAST NIGHT</small><br><b style="font-size:4.200cqw">12.2 – 45.2</b></span><span style="text-align:right"><b style="color:var(--go)">10.7 pts</b><br><small>left on your bench</small></span></div>', 'overflow:hidden;margin-top:3cqw'),
      vi('Last night') + galds(li('r', 'Larkin', '<b>4.0</b>') + li('b', 'Nylander', '<b>2.0</b>') + '<div class="gd-ls gd-dm" style="padding:2cqw 2.400cqw .8cqw">ON YOUR BENCH</div>' + li('v', 'Dorofeyev', '<b class="x2" style="color:var(--go)">4.2</b>'))],
      [[0, '', 0, 'In the morning the card shows last night'], [0, 'x1', 1, 'Tap it'], [1, '', 0, 'Every player and his points'], [1, 'x2', 0, 'Orange – your lineup had room for him']]],
    sas: ['Fix your lineup', [
      vi('Roster') + galds(li('y', 'Jack Hughes', ch('s x1', 'BN') + ch('c', '@NYR'), 'w') + li('r', 'McDavid', ch('p', 'F') + '<span class="gd-dm">no game</span>')),
      '<div style="text-align:center;font-size:4.200cqw;margin-bottom:2.400cqw">In ESPN: swap them</div>' + galds(li('y', 'Jack Hughes', ch('z', 'F')) + li('r', 'McDavid', ch('p', 'BN'))),
      rw('<span class="gd-tx" style="font-size:4.400cqw;font-weight:700">My team</span>' + '<span class="gd-ib x2">' + ik('at') + '</span>', 'margin-bottom:2cqw') + galds(li('y', 'Jack Hughes', ch('s', 'BN') + ch('c', '@NYR'), 'w') + li('r', 'McDavid', ch('p', 'F') + '<span class="gd-dm">no game</span>')),
      vi('Roster') + galds(li('y', 'Jack Hughes', ch('p', 'F') + ch('c', '@NYR')) + li('r', 'McDavid', ch('p', 'BN') + '<span class="gd-dm">no game</span>'))],
      [[0, 'x1', 0, 'Highlighted – plays tonight, but on your bench'], [0, 'x1', 0, 'Highlighted – plays tonight, but on your bench'], [1, '', 0, 'Swap them in ESPN'], [2, 'x2', 1, 'Press Refresh'], [3, '', 0, 'Now he plays for you']]],
    lig: ['Switch league', [
      lg('var(--d-c)', 'Points league', 'this week 7.7 – 2.6'),
      lg('var(--d-c)', 'Points league', 'this week 7.7 – 2.6') + '<div style="margin-top:1.600cqw">' + galds(kv('b', 'Points league', '<b class="gd-pl">✓</b>') + kv('v', 'Category league', '', 'x2')) + '</div>',
      lg('var(--d-v)', 'Category league', 'this week 3-3-4') + kr('<div style="text-align:center">' + '<b style="font-size:6cqw">4.7 – 5.3</b><br><small>its matchup, tasks and roster</small></div>', 'margin-top:2cqw;padding:2.600cqw')],
      [[0, '*', 0, 'Tap the league card at the top'], [0, '*', 1, 'Tap the league card at the top'], [1, 'x2', 0, 'Pick another league'], [1, 'x2', 1, 'Pick another league'], [2, '', 0, 'Every page now shows this league']]],
    try1: ['Try a player', [
      galds('<div class="gd-dm" style="padding:2.200cqw 2.400cqw;font-size:2.600cqw">Free agents</div>' + li('y', 'McAvoy', '<b class="gd-pl">+4.9</b>', 'x1') + li('r', 'L. Hutson', '<b class="gd-pl">+4.2</b>') + li('g', 'Hofer', '<b class="gd-pl">+3.6</b>')).replace('gd-li:first-child', 'gd-li'),
      kr(rw(av('y') + '<span class="gd-tx" style="font-size:3.800cqw">McAvoy</span><b class="gd-pl" style="font-size:6.400cqw">+4.9</b>') + '<div class="gd-ls gd-dm" style="margin:2.200cqw 0 1.300cqw">WHO GOES</div><div class="gd-rw" style="height:9.600cqw;padding:0 2cqw;border:1px solid rgba(251,133,133,.6);background:rgba(251,133,133,.12);border-radius:2cqw">' + av('r', 6) + '<span class="gd-tx">Cozens</span><b class="gd-pl">+4.9</b></div>' + po('Try in my lineup', 'f x2', 'width:100%;margin-top:2.600cqw'), 'padding:3cqw'),
      vi('My team') + tj('<span class="gd-tx">McAvoy for Cozens</span><b class="gd-pl">+4.9</b><span class="x3" style="margin-left:1.500cqw">×</span>') + VS(94.3, 76.2, 83, 76)],
      [[0, 'x1', 0, 'Tap a free agent'], [0, 'x1', 1, 'Tap a free agent'], [1, 'x2', 0, 'See who goes for him'], [1, 'x2', 1, 'Press Try in my lineup'], [2, '', 0, 'This is your week with him'], [2, 'x3', 0, '× brings your real team back']]],
    all1: ['Use all your adds', [
      kr('<div style="font-size:3.600cqw">Best 2 moves together</div><b class="gd-pl" style="font-size:7cqw">+7.3</b><div class="gd-rw" style="margin-top:2cqw">' + av('y') + '<span>McAvoy<br><small>for Cozens</small></span><span style="width:1.500cqw"></span>' + av('b') + '<span>Hofer<br><small>for Murashov</small></span></div>' + po('Try all', 'x1', 'margin-top:3cqw;width:100%'), 'padding:3cqw;border-color:rgba(52,211,153,.4);background:color-mix(in srgb,var(--d-c) 9%,var(--gc))'),
      vi('My team') + tj(ch('c', 'McAvoy for Cozens') + ch('c', 'Hofer for Murashov')) + VS(96.7, 76.2, 86, 76)],
      [[0, 'x1', 0, 'The best set for the adds you have left'], [0, 'x1', 1, 'Press Try all'], [1, '', 0, 'Both moves are in your week'], [1, '', 0, 'Like it? Make them in ESPN']]],
    goa1: ['Check tonight’s goalies', [
      sg(['All', 'F', 'D', '#x1Goalies'], 0) + '<div style="margin-top:2.600cqw">' + galds(li('y', 'McAvoy', '<b class="gd-pl">+4.9</b>') + li('r', 'L. Hutson', '<b class="gd-pl">+4.2</b>') + li('g', 'Coyle', '<b class="gd-pl">+3.6</b>')) + '</div>',
      sg(['All', 'F', 'D', 'Goalies'], 3) + '<div style="margin-top:2.600cqw">' + galds(li('b', 'Hofer', ch('o', '98%')) + li('g', 'Greaves', ch('o', '97%'), 'x2') + li('r', 'Allen', ch('p', '33%'))) + '</div>',
      sg(['All', 'F', 'D', 'Goalies'], 3) + '<div style="margin-top:2.600cqw">' + galds(li('b', 'Hofer', ch('z', '✓')) + li('g', 'Greaves', ch('z', '✓'), 'x3') + li('r', 'Allen', ch('p', '0%'))) + '</div>'],
      [[0, 'x1', 0, 'Tap Goalies'], [0, 'x1', 1, 'Tap Goalies'], [1, 'x2', 0, '% – his chance to start tonight'], [1, 'x2', 0, '% – his chance to start tonight'], [2, 'x3', 0, '✓ – the team confirmed him'], [2, 'x3', 0, '✓ – the team confirmed him']]],
    pie: ['Take a ready offer', [
      '<div style="font-size:3.800cqw;margin-bottom:2cqw">Offers for you</div>' + galds(li('r', 'Draisaitl<br><small>for Boldy + Larkin</small>', '<b class="gd-pl">+44</b>', 'x1') + li('g', 'Robertson<br><small>for Cozens + Josi</small>', '<b class="gd-pl">+31</b>')),
      '<b class="gd-pl" style="font-size:5cqw">Both teams win</b><div style="position:relative;height:1.900cqw;margin:6cqw 0 5.400cqw;border-radius:2cqw;background:linear-gradient(90deg,rgba(248,113,113,.5),var(--gp) 45% 55%,rgba(52,211,153,.55))"><i style="position:absolute;left:62%;top:-1cqw;width:3.900cqw;height:3.900cqw;border-radius:50%;background:var(--d-v)"></i><i style="position:absolute;left:80%;top:-1cqw;width:3.900cqw;height:3.900cqw;border-radius:50%;background:var(--d-c)"></i><b style="position:absolute;left:74%;top:-5cqw;font-size:2.700cqw">You +44</b><b style="position:absolute;left:54%;top:3.400cqw;font-size:2.700cqw">Them +11</b></div>' + po('Copy offer', 'f x2', 'width:100%')],
      [[0, 'x1', 0, 'Tap an offer you like'], [0, 'x1', 1, 'Tap an offer you like'], [1, '', 0, 'Dots on the right – both teams gain'], [1, 'x2', 0, 'Copy it and send it'], [1, 'x2', 1, 'Copy it and send it']]],
    pas2: ['Check your own trade', [
      '<div style="display:grid;grid-template-columns:1fr 1fr;gap:2cqw"><div><div class="gd-ls gd-mi" style="margin-bottom:1.400cqw">YOU GIVE</div>' + galds(li('g', 'Boldy', '109', 'x1') + li('r', 'Nylander', '86')) + '</div><div><div class="gd-ls gd-pl" style="margin-bottom:1.400cqw">YOU GET</div>' + galds(li('y', 'Josi', '117', 'x2') + li('b', 'Suzuki', '111')) + '</div></div>',
      '<div style="display:grid;grid-template-columns:1fr 1fr;gap:2cqw"><div><div class="gd-ls gd-mi" style="margin-bottom:1.400cqw">YOU GIVE</div>' + galds(li('g', 'Boldy', '<b class="gd-mi">✓</b>', 'w') + li('r', 'Nylander', '86')) + '</div><div><div class="gd-ls gd-pl" style="margin-bottom:1.400cqw">YOU GET</div>' + galds(li('y', 'Josi', '117', 'x2') + li('b', 'Suzuki', '111')) + '</div></div>',
      '<b class="gd-pl" style="font-size:5cqw">You win</b><div class="gd-dm" style="margin:.6cqw 0 2.400cqw;font-size:2.900cqw">+8 for the rest of the season</div>' + kr(['This week|81.7|82.9', 'Dec 28|141.0|143.6', 'Jan 4|142.8|146.1'].map(function (x, i) { x = x.split('|'); return rw('<span class="gd-tx gd-dm">' + x[0] + '</span><span>' + x[1] + '</span><span class="gd-dm">→</span><b class="gd-pl">' + x[2] + '</b>', 'padding:1.900cqw 2.600cqw;' + (i ? 'border-top:1px solid var(--gl)' : '')); }).join(''))],
      [[0, 'x1', 0, 'Tap a player you give'], [0, 'x1', 1, 'Tap a player you give'], [1, 'x2', 0, 'Tap a player you get'], [1, 'x2', 1, 'Tap a player you get'], [2, '', 0, 'See who wins'], [2, '', 0, 'And your points week by week']]],
    die: ['Find teams for two days', (function () {
      var K = 'flex:1;min-width:0;text-align:center', gal = function (a, b) { return '<div class="gd-rw" style="gap:1.600cqw;margin-bottom:2.200cqw"><span style="width:12cqw"></span>' + [['Tue', '11', 0], ['Thu', '4', 0], ['Sat', '11', a, 'x1'], ['Sun', '7', b, 'x2']].map(function (x) { return '<span class="gd-kr ' + (x[3] || '') + '" style="' + K + ';padding:1.500cqw 0;border-radius:2cqw;' + (x[2] ? 'border-color:var(--d-c);background:color-mix(in srgb,var(--d-c) 18%,var(--gc))' : '') + '"><small>' + x[0] + '</small><br><b>' + x[1] + '</b></span>'; }).join('') + '</div>'; };
      var RI = { CBJ: ['@MTL', '', 'WSH', 'EDM'], TOR: ['', 'OTT', '@MTL', ''], MTL: ['CBJ', '', 'TOR', '@DAL'], COL: ['UTA', '', '', 'ANA'] }, r = function (L, a, b) { return galds(L.map(function (n) { return '<div class="gd-rw gd-li" style="gap:1.600cqw;padding:0;height:8.400cqw"><b style="width:12cqw;padding-left:2.400cqw">' + n + '</b>' + RI[n].map(function (x, i) { return '<span style="' + K + '">' + (x ? ch((i === 2 && a) || (i === 3 && b) ? 'c' : 'p', x, 'min-width:10.500cqw') : '') + '</span>'; }).join('') + '</div>'; }).join('')); };
      return [gal(0, 0) + r(['CBJ', 'TOR', 'MTL', 'COL']), gal(1, 0) + r(['CBJ', 'TOR', 'MTL'], 1), gal(1, 1) + r(['CBJ', 'MTL'], 1, 1)];
    })(), [[0, 'x1', 0, 'Tap a day'], [0, 'x1', 1, 'Tap a day'], [1, 'x2', 0, 'Tap one more'], [1, 'x2', 1, 'Tap one more'], [2, '', 0, 'These teams play on both days'], [2, '', 0, 'Their free agents give you 2 games']]],
    vsk: ['See easy games for goalies', (function () {
      var r = function (k) { return '<div style="margin-top:2.600cqw">' + galds([['CBJ', '@MTL', 'WSH', 'EDM'], ['BOS', 'OTT', '', '@BUF'], ['COL', 'UTA', '@CHI', 'ANA']].map(function (x, j) { return '<div class="gd-rw gd-li" style="gap:1.600cqw;height:9.600cqw"><b style="width:12cqw">' + x[0] + '</b>' + x.slice(1).map(function (y, i) { return '<span style="flex:1;text-align:center">' + (y ? ch(k[j * 3 + i], y, 'width:100%') : '') + '</span>'; }).join('') + '</div>'; }).join('')) + '</div>'; };
      return [sg(['For skaters', '#x1For goalies'], 0) + r(['z', 'p', 's', 'p', '', 'z', 'p', 's', 'z']), sg(['For skaters', 'For goalies'], 1) + r(['p', 's', 's', 'z', '', 'p', 'z', 'z', 'p'])];
    })(), [[0, '', 0, 'Green – easy games for your skaters'], [0, 'x1', 0, 'Tap For goalies'], [0, 'x1', 1, 'Tap For goalies'], [1, '', 0, 'Now green is easy for your goalies'], [1, '', 0, 'Now green is easy for your goalies']]],
    kar: ['Open any player', [
      vi('Any page') + galds(li('r', '<span class="x1" style="border-bottom:.4cqw solid var(--d-c)">Slafkovský</span>', '<b>7.0</b>') + li('y', 'Hughes', '<b>7.7</b>') + li('g', 'Makar', '<b>2.6</b>')),
      kr(rw(av('r', 13) + '<span class="gd-tx"><b style="font-size:4cqw">Slafkovský</b><br><b style="font-size:8cqw;line-height:1.200">3.68</b> <b class="gd-pl">▲ 89%</b><br><small>FP/G · last 14 days</small></span>') + '<div style="display:flex;align-items:flex-end;gap:1cqw;height:12cqw;margin-top:2.400cqw">' + [20, 58, 28, 70, 84, 42, 96, 60].map(function (h) { return '<i style="flex:1;height:' + h + '%;border-radius:.8cqw .8cqw 0 0;background:var(--d-c);' + (h < 36 ? 'opacity:.4' : '') + '"></i>'; }).join('') + '</div>', 'padding:3cqw')],
      [[0, 'x1', 0, 'Tap a name on any page'], [0, 'x1', 1, 'Tap a name on any page'], [1, '', 0, 'His card opens on top'], [1, '', 0, 'His card opens on top']]],
    mek: ['Find a player or a team', [
      kr('<span class="gd-dm x1">Search any player…</span>', 'padding:3cqw'),
      kr('rangers<span style="color:var(--d-c)">|</span>', 'padding:3cqw;border-color:var(--d-c)') + '<div style="margin-top:1.600cqw">' + galds(li('b', 'Lafrenière', '<small>NYR · LW</small>') + li('r', 'Zibanejad', '<small>NYR · C</small>', 'x2') + li('g', 'Fox', '<small>NYR · D</small>')) + '</div>',
      kr(rw(av('r', 13) + '<span class="gd-tx"><b style="font-size:4cqw">Zibanejad</b><br><b style="font-size:8cqw;line-height:1.200">2.41</b> <b class="gd-pl">▲ 12%</b><br><small>FP/G · last 14 days</small></span>'), 'padding:3cqw')],
      [[0, 'x1', 1, 'Type a name or a team'], [1, '', 0, 'A team shows its whole roster'], [1, 'x2', 0, 'Tap a player'], [1, 'x2', 1, 'Tap a player'], [2, '', 0, 'Here is his card']]],
    lab: ['Sell a lucky player', [
      '<div class="gd-ls" style="color:var(--go);margin-bottom:1.600cqw">SELL HIGH</div>' + galds(li('y', 'McDavid<br><small>26 goals · 15 expected</small>', '<b style="color:var(--go)">+11</b>') + '<div style="padding:0 2.400cqw 2.400cqw">' + po('Find offers', 'x1', 'width:100%') + '</div>'),
      '<div style="font-size:3.800cqw;margin-bottom:2cqw">What you can get for him</div>' + galds(li('r', 'Celebrini + Josi', '<b class="gd-pl">+38</b>') + li('b', 'Robertson + Suzuki', '<b class="gd-pl">+29</b>'))],
      [[0, '', 0, 'More goals than his chances are worth'], [0, 'x1', 0, 'Press Find offers'], [0, 'x1', 1, 'Press Find offers'], [1, '', 0, 'Offers just for him']]],
    pir: ['Get an unlucky player', [
      '<div class="gd-ls" style="color:var(--gv);margin-bottom:1.600cqw">FREE IN YOUR LEAGUE</div>' + galds(li('g', 'Coyle<br><small>6 goals · 9 expected</small>', po('Add', 'x1')) + li('b', 'Rossi<br><small>7 goals · 9 expected</small>', po('Add'))),
      vi('Pickups') + galds(li('g', 'Coyle', '<b class="gd-pl">+2.8</b>', 'on') + '<div class="gd-ls gd-dm" style="padding:2.200cqw 2.400cqw 1cqw">WHO GOES</div>' + li('r', 'Cozens', '', 'w'))],
      [[0, '', 0, 'Nobody has them, and the goals should come'], [0, 'x1', 0, 'Press Add'], [0, 'x1', 1, 'Press Add'], [1, '', 0, 'Pickups shows who to drop for him']]],
    iel: ['Paste your whole team at once', [
      kr('<div class="gd-rw" style="padding:2cqw 2.400cqw;border-bottom:1px solid var(--gl);gap:1.200cqw"><i class="gd-pu" style="background:#fb7185"></i><i class="gd-pu" style="background:#fbbf24"></i><i class="gd-pu" style="background:#34d399"></i><span class="gd-dm" style="margin-left:1cqw">Your team on Yahoo or Fantrax</span></div><div style="padding:2.400cqw">' + ['McDavid  C  EDM', 'Makar  D  COL', 'Hughes  C  NJD', 'Oettinger  G  DAL'].map(function (x) { return '<div style="margin-bottom:.6cqw"><mark style="padding:.4cqw .6cqw">' + x + '</mark></div>'; }).join('') + '</div>', 'overflow:hidden') + '<div style="text-align:center;margin-top:2cqw">' + ch('p', 'Ctrl + A', 'text-decoration:none') + ' ' + ch('p', 'Ctrl + C', 'text-decoration:none') + '</div>',
      vi('Paste from your league page') + kr('<span class="gd-dm">McDavid C EDM Makar D COL Hughes C NJD Oettinger G DAL…</span>', 'padding:2.600cqw;border-color:var(--d-c)') + po('Find players', 'f x1', 'margin-top:2.400cqw;width:100%'),
      '<b style="font-size:4.200cqw">18 players found</b><div class="gd-dm" style="margin:1.200cqw 0 2.600cqw">McDavid, Makar, Hughes, Oettinger, Nylander…</div>' + rw(po('Replace the list', 'f x2', 'flex:1') + po('Add to the list', '', 'flex:1')),
      vi('Your players') + galds(li('y', 'Connor McDavid', '<b class="gd-pl">✓</b>') + li('g', 'Cale Makar', '<b class="gd-pl">✓</b>') + li('r', 'Jack Hughes', '<b class="gd-pl">✓</b>'))],
      [[0, '', 0, 'Open your team page. Select all and copy'], [1, '', 0, 'Paste it here'], [1, 'x1', 1, 'Press Find players'], [2, 'x2', 0, 'Replace – only these. Add – these too'], [2, 'x2', 1, 'Replace – only these. Add – these too'], [3, '', 0, 'The whole team is in']]],
    ned: ['Plan next week', [
      rw('<b class="gd-tx" style="font-size:4.200cqw">My team</b>' + sg(['This week', '#x1Next week'], 0)) + VS(89.4, 76.2, 76),
      rw('<b class="gd-tx" style="font-size:4.200cqw">My team</b>' + sg(['This week', 'Next week'], 1)) + VS(131.8, 138.5, 41) + '<div class="gd-rw" style="justify-content:center;margin-top:2cqw">' + ch('o x2', 'Open slots 11') + '</div>'],
      [[0, 'x1', 0, 'Tap Next week'], [0, 'x1', 1, 'Tap Next week'], [1, '', 0, 'Your next opponent and your chance'], [1, 'x2', 0, 'Empty spots you can still fill']]],
    kee: ['Keep a player out of trades', [
      vi('Players you keep') + '<div class="gd-dm" style="margin-bottom:2.200cqw">Tap a name and he is never offered.</div>' + '<div style="display:flex;flex-wrap:wrap;gap:1.600cqw">' + ['McDavid', 'Makar', 'Hughes', 'Seider', 'Boldy', 'Larkin'].map(function (x, i) { return '<span class="gd-po' + (i ? '' : ' x1') + '" style="color:var(--d-m);border-color:var(--gl);background:none">' + x + '</span>'; }).join('') + '</div>',
      vi('Players you keep') + '<div class="gd-dm" style="margin-bottom:2.200cqw">Tap a name and he is never offered.</div>' + '<div style="display:flex;flex-wrap:wrap;gap:1.600cqw">' + ['McDavid', 'Makar', 'Hughes', 'Seider', 'Boldy', 'Larkin'].map(function (x, i) { return '<span class="gd-po' + (i ? '' : ' f') + '"' + (i ? ' style="color:var(--d-m);border-color:var(--gl);background:none"' : '') + '>' + x + (i ? '' : ' ✓') + '</span>'; }).join('') + '</div>',
      '<div style="font-size:3.800cqw;margin-bottom:2cqw">Offers for you</div>' + galds(li('r', 'Draisaitl<br><small>for Boldy + Larkin</small>', '<b class="gd-pl">+44</b>') + li('g', 'Bouchard<br><small>for Seider + Hughes</small>', '<b class="gd-pl">+42</b>'))],
      [[0, 'x1', 0, 'Under the offers: Players you keep'], [0, 'x1', 1, 'Tap the ones you never trade'], [1, '', 0, 'He is locked'], [2, '', 0, 'New offers – always without him']]],
    pie2: ['Add one more league', [
      rw('<b class="gd-tx" style="font-size:3.800cqw">Team settings</b>' + po('+ Add another league', 'x1')) + '<div style="margin-top:2.600cqw">' + lkarte('#22d3ee', rw(ES + '<b class="gd-tx">Points league</b>'), 'padding:2.800cqw;border-radius:2.600cqw') + '</div>',
      vi('Add a league') + kr('<span>espn.com/hockey/league?leagueId=1668…</span>', 'padding:3cqw;border-color:var(--d-c)') + po('Connect', 'f x2', 'margin-top:2.600cqw;width:100%'),
      vi('Which team is yours?') + galds(kv('y', 'Magnus’s Magnificent', '') + kv('r', 'Agris’s Astounding', '', 'x3') + kv('b', 'Kalvis’s Top-Notch', '')),
      '<div style="font-size:3.800cqw;margin-bottom:2.200cqw">Overview</div><div style="display:grid;grid-template-columns:1fr 1fr;gap:2cqw">' + lkarte('#22d3ee', '<b>Points league</b><b style="display:block;font-size:4.600cqw;margin-top:1.400cqw">89.4 – 76.2</b>', 'padding:2.600cqw;border-radius:2.600cqw') + lkarte('#a78bfa', '<b>Category league</b><b style="display:block;font-size:4.600cqw;margin-top:1.400cqw">4.7 – 5.3</b>', 'padding:2.600cqw;border-radius:2.600cqw') + '</div>'],
      [[0, 'x1', 0, 'My team → gear → Add another league'], [0, 'x1', 1, 'My team → gear → Add another league'], [1, 'x2', 1, 'Connect it like the first one'], [2, 'x3', 0, 'Tap your team – it is saved at once'], [2, 'x3', 1, 'Tap your team – it is saved at once'], [3, '', 0, 'Now you have both']]],
    kra: ['Give a league its own colour', [
      vi('Team settings') + rw(lkarte('#22d3ee', rw(ES + '<b class="gd-tx">Points league</b>'), 'flex:1;padding:2.800cqw;border-radius:2.600cqw') + po('Edit', 'x1')),
      '<div class="gd-dm" style="margin-bottom:1.800cqw">Colour</div><div style="display:flex;flex-wrap:wrap;gap:1.700cqw">' + ['#22d3ee', '#a78bfa', '#fbbf24', '#fb7185', '#a3e635', '#60a5fa', '#f472b6', '#34d399', '#34d399+#a78bfa', '#fbbf24+#f43f5e', '#22d3ee+#f472b6', '#ff4d4d+#60a5fa'].map(function (c, i) { return kra(c, i === 9 ? 'x2' : i ? '' : 'on', 7); }).join('') + '</div>' + rw(po('Save', 'f') + po('Cancel', '', 'color:var(--d-m);border-color:var(--gl);background:none'), 'margin-top:3cqw'),
      '<div class="gd-dm" style="margin-bottom:1.800cqw">Colour · Sunset</div><div style="display:flex;flex-wrap:wrap;gap:1.700cqw">' + ['#22d3ee', '#a78bfa', '#fbbf24', '#fb7185', '#a3e635', '#60a5fa', '#f472b6', '#34d399', '#34d399+#a78bfa', '#fbbf24+#f43f5e', '#22d3ee+#f472b6', '#ff4d4d+#60a5fa'].map(function (c, i) { return kra(c, i === 9 ? 'on' : '', 7); }).join('') + '</div>' + rw(po('Save', 'f x3') + po('Cancel', '', 'color:var(--d-m);border-color:var(--gl);background:none'), 'margin-top:3cqw'),
      lkarte('#fbbf24+#f43f5e', rw(ES + '<b class="gd-tx">Points league</b><b style="color:color-mix(in srgb,#fbbf24 var(--gwp),var(--gwk))">Win 76%</b>') + '<b style="display:block;margin-top:1.600cqw;font-size:5cqw">89.4 – 76.2</b>', 'padding:2.800cqw;border-radius:2.600cqw') + kr(rw('<span style="padding:.9cqw 2cqw;border-radius:3cqw;background:linear-gradient(90deg,#fbbf24,#f43f5e);color:#081028;font-size:2.400cqw;font-weight:800">Points league</span><span class="gd-tx">Add McAvoy</span>' + po('Open ›'), 'padding:1.800cqw 2.200cqw'), 'margin-top:2.200cqw')],
      [[0, 'x1', 0, 'My team → gear → Edit'], [0, 'x1', 1, 'My team → gear → Edit'], [1, 'x2', 0, 'Pick a colour or a pair'], [1, 'x2', 1, 'Pick a colour or a pair'], [2, 'x3', 0, 'Press Save'], [2, 'x3', 1, 'Press Save'], [3, '', 0, 'The card and its tasks have the new colour']]],
    prj: ['Choose what projections use', (function () {
      var r = function (k, L, a) { return '<div class="gd-ls gd-dm" style="margin-bottom:1.300cqw">PROJECTIONS USE FP/G FROM</div>' + sg(k ? ['#x2Best estimate', 'Season', '30 days', '14 days'] : ['Best estimate', 'Season', '30 days', '#x1' + '14 days'], k ? 3 : 0) + '<div style="margin-top:2.400cqw">' + galds(L.map(function (x) { return li(x[0], x[1], '<b class="' + (a ? x[3] : '') + '">' + x[2] + '</b>'); }).join('')) + '</div>'; };
      return [r(0, [['y', 'McDavid', '3.21'], ['r', 'J. Hughes', '2.58'], ['b', 'Slafkovský', '2.32']]), r(1, [['b', 'Slafkovský', '3.68 ▲', 'gd-pl'], ['y', 'McDavid', '2.71 ▼', 'gd-mi'], ['r', 'J. Hughes', '2.44 ▼', 'gd-mi']], 1)];
    })(), [[0, '', 0, 'FP/G – how good a player is per game'], [0, 'x1', 0, 'Tap another period'], [0, 'x1', 1, 'Tap another period'], [1, '', 0, 'All projected numbers change'], [1, 'x2', 0, 'Not sure? Take Best estimate'], [1, 'x2', 1, 'Not sure? Take Best estimate'], [0, '', 0, 'In all your leagues at once']]],
    gol: ['Goal light', [
      dzivak('Points league', '89.4 – 76.2')],
      [[0, '', 0, 'A real game is on'], [0, '', 0, 'Your player scores – the card lights up', 2700, 'lampa', ['+2.3 Tkachuk', '+2.3']], [0, '', 0, 'It says who it was and what you got', 2800]], 1],
    stu: ['Moving corners', [
      dzivak('Points league', '89.4 – 76.2')],
      [[0, '', 0, 'When you do nothing for a while…'], [0, '', 0, 'A puck goes from corner to corner', 2900, 'pass'], [0, '', 0, 'Or a spark runs around the card', 3000, 'comet'], [0, '', 0, 'Or ice flies', 2300, 'spray']], 1],
    tem: ['Dark or light', (function () {
      var r = function (t, a, b) { return rw('<b class="gd-tx" style="font-size:3.600cqw">Theme</b>' + sg(['Dark', (t ? '' : '#x1') + 'Light'], t)) + '<div style="margin-top:2.600cqw;padding:2.800cqw;border-radius:3cqw;border:1px solid ' + a[2] + ';background:' + a[0] + ';color:' + a[1] + '"><b style="font-size:3.800cqw">Fantasy overview</b><div style="display:grid;grid-template-columns:1fr 1fr;gap:2cqw;margin-top:2cqw">' + ['89.4 – 76.2', '4.7 – 5.3'].map(function (x) { return '<div style="padding:2cqw;border-radius:2cqw;background:' + a[3] + '"><b style="font-size:3.600cqw">' + x + '</b></div>'; }).join('') + '</div></div>'; };
      return [r(0, ['#04073f', '#eef2ff', 'rgba(255,255,255,.14)', 'rgba(34,211,238,.18)']), r(1, ['#f2f6fd', '#0b1f4a', 'rgba(11,31,74,.16)', '#ffffff'])];
    })(), [[0, '', 0, 'The gear at the very top right'], [0, 'x1', 0, 'Tap Light'], [0, 'x1', 1, 'Tap Light'], [1, '', 0, 'The whole site is light on this device']]],
    ios: ['iPhone and iPad', [
      '<div style="text-align:center;font-size:3.800cqw;margin-bottom:2.600cqw">Safari</div>' + kr('<div style="padding:3cqw">' + rw(appik(9) + '<span class="gd-tx"><b>NHL stats</b><br><small>the link from this page</small></span>') + '</div><div class="gd-rw" style="justify-content:space-around;height:10cqw;border-top:1px solid var(--gl);background:var(--d-seg);color:var(--d-c)"><span class="gd-dm" style="font-size:5cqw">‹</span><span class="gd-dm" style="font-size:5cqw">›</span><span class="x1" style="width:5.600cqw;height:5.600cqw">' + ik('sh') + '</span><span class="gd-dm" style="width:5cqw;height:5cqw">' + ik('va') + '</span></div>', 'overflow:hidden'),
      galds('<div class="gd-rw gd-li"><span class="gd-tx">Copy</span></div><div class="gd-rw gd-li"><span class="gd-tx">Add Bookmark</span></div><div class="gd-rw gd-li x2"><span class="gd-tx"><b>Add to Home Screen</b></span><span style="width:5cqw;height:5cqw;color:var(--d-c)">' + ik('pl') + '</span></div><div class="gd-rw gd-li"><span class="gd-tx">Find on Page</span></div>'),
      rw('<span class="gd-dm">Cancel</span><b class="gd-tx" style="text-align:center">Add to Home Screen</b><b class="x3" style="color:var(--d-c)">Add</b>', 'margin-bottom:2.400cqw') + kr(rw(appik(9) + '<span class="gd-tx">NHL stats</span>', 'padding:2.400cqw') + rw('<span class="gd-tx">Open as Web App</span>' + sl(1), 'padding:2.200cqw 2.400cqw;border-top:1px solid var(--gl)')),
      '<div style="display:grid;grid-template-columns:repeat(4,12cqw);gap:3cqw 5cqw;justify-content:center">' + ['#3b82f6', '#10b981', '#f59e0b', '#8b5cf6', '#ef4444', '#14b8a6'].map(function (c) { return '<i style="width:12cqw;height:12cqw;border-radius:26%;background:' + c + ';opacity:.45"></i>'; }).join('') + '<span class="x4" style="display:grid;justify-items:center;gap:1cqw">' + appik(12) + '<span style="font-size:2.300cqw;white-space:nowrap">NHL stats</span></span></div>'],
      [[0, '', 0, 'Open the link in Safari'], [0, 'x1', 0, 'Tap Share. Not there? Tap ⋯ first'], [0, 'x1', 1, 'Tap Share. Not there? Tap ⋯ first'], [1, 'x2', 0, 'Tap Add to Home Screen'], [1, 'x2', 1, 'Tap Add to Home Screen'], [2, 'x3', 0, 'Leave Open as Web App on. Tap Add'], [2, 'x3', 1, 'Leave Open as Web App on. Tap Add'], [3, 'x4', 0, 'Open it like any other app']]],
    and: ['Android', [
      '<div style="text-align:center;font-size:3.800cqw;margin-bottom:2.600cqw">Chrome</div>' + kr('<div class="gd-rw" style="padding:2.200cqw 2.400cqw;border-bottom:1px solid var(--gl)"><span class="gd-tx" style="padding:1.700cqw 2.400cqw;border-radius:5cqw;background:var(--d-seg);color:var(--d-m);white-space:nowrap;overflow:hidden">' + esc(D.app.t) + '</span><span class="x1" style="width:5.600cqw;height:5.600cqw;color:var(--d-c)">' + ik('dt') + '</span></div><div style="padding:3.400cqw 3cqw">' + rw(appik(11) + '<span class="gd-tx"><b style="font-size:3.800cqw">NHL stats</b><br><small>the link from this page</small></span>') + '</div>', 'overflow:hidden'),
      galds('<div class="gd-rw gd-li"><span class="gd-tx">New tab</span></div><div class="gd-rw gd-li"><span class="gd-tx">Bookmarks</span></div><div class="gd-rw gd-li x2"><span style="width:5cqw;height:5cqw;color:var(--d-c)">' + ik('ap') + '</span><span class="gd-tx"><b>Add to Home screen</b></span></div><div class="gd-rw gd-li"><span class="gd-tx">Settings</span></div>'),
      kr('<b style="font-size:3.800cqw">Install app</b>' + rw(appik(9) + '<span class="gd-tx"><b>NHL stats</b><br><small>' + esc(D.app.t.split('/')[0]) + '</small></span>', 'margin:2.600cqw 0') + rw('<span class="gd-tx"></span><span class="gd-dm">Cancel</span><b class="x3" style="color:var(--d-c);margin-left:3cqw">Install</b>'), 'padding:3.400cqw'),
      '<div style="display:grid;grid-template-columns:repeat(4,12cqw);gap:3cqw 5cqw;justify-content:center">' + ['#3b82f6', '#10b981', '#f59e0b', '#8b5cf6', '#ef4444', '#14b8a6'].map(function (c) { return '<i style="width:12cqw;height:12cqw;border-radius:50%;background:' + c + ';opacity:.45"></i>'; }).join('') + '<span class="x4" style="display:grid;justify-items:center;gap:1cqw">' + appik(12) + '<span style="font-size:2.300cqw;white-space:nowrap">NHL stats</span></span></div>'],
      [[0, '', 0, 'Open the link in Chrome'], [0, 'x1', 0, 'Tap ⋮ at the top right'], [0, 'x1', 1, 'Tap ⋮ at the top right'], [1, 'x2', 0, 'Tap Add to Home screen'], [1, 'x2', 1, 'Tap Add to Home screen'], [2, 'x3', 0, 'Tap Install'], [2, 'x3', 1, 'Tap Install'], [3, 'x4', 0, 'Open it like any other app']]]
  }; }
  var KURAS = { st: ['con', 'iel', 'han', 'pie2'], ov: ['dar', 'nak', 'pas'], mt: ['sas', 'ned', 'lig'], pk: ['try1', 'all1', 'goa1'], tr: ['pie', 'pas2', 'kee'], bs: ['lab', 'pir'], sc: ['die', 'vsk'], fc: ['kar', 'mek'], se: ['kra', 'prj', 'pie2', 'gol', 'stu', 'tem'], ap: ['ios', 'and'] };
  var KUR = '<div class="gd-ku"><svg viewBox="0 0 24 24"><path d="M5 2.500l14.500 9.300-6.500 1.300 3.700 6.900-3 1.600-3.700-7L5 19.200z" fill="#fff" stroke="#04122b" stroke-width="1.400" stroke-linejoin="round"/></svg></div>';
  function skatuve(id) { return AIN[id][1].map(function (x, i) { return '<div class="gd-sl' + (i ? '' : ' on') + '"><div>' + x + '</div></div>'; }).join(''); }
  function aina(id) { var a = AIN[id]; return '<figure data-ai="' + id + '"><div class="gd-b gd-l" role="button" tabindex="0" aria-label="' + esc(a[0]) + ' – example, play or stop"><div class="gd-sv">' + skatuve(id) + '</div>' + KUR + '<span class="gd-pz"><span></span></span></div><div class="gd-pr">' + a[2].map(function () { return '<i></i>'; }).join('') + '</div><figcaption><b>' + esc(a[0]) + '</b><span></span></figcaption></figure>'; }
  function aid(f) { return AIN[f.getAttribute('data-ai')]; }
  function merogs(f) {                                    // saturs aizņem skatuvi: mērogs vienāds visiem darbības kadriem (dzīvajai kartītei – 1:1)
    var b = f.querySelector('.gd-l'), L = f.querySelectorAll('.gd-sl > div'), H = b.clientHeight * .9, m = 1, i, h; if (!H) return; if (aid(f)[3]) { b.style.setProperty('--m', 1); return; }
    for (i = 0; i < 4; i++) { b.style.setProperty('--m', m.toFixed(3)); h = 0; L.forEach(function (x) { h = Math.max(h, x.offsetHeight); }); if (!i) m = Math.max(1, Math.min(1.360, H / h)); else if (h * m > H) m = Math.max(.8, Math.min(m * .96, H / h)); else break; }
  }
  function kadrs(f, n) {
    var k = aid(f)[2][n], b = f.querySelector('.gd-b'), L = f.querySelectorAll('.gd-sl'), ku = f.querySelector('.gd-ku'), iet = !!PL && PL.f === f, t, r, q; f.__n = n;
    L.forEach(function (x, i) { x.classList.toggle('on', i === k[0]); }); f.querySelector('figcaption span').textContent = k[3];
    f.querySelectorAll('.gd-pr i').forEach(function (x, i) { x.classList.toggle('on', iet ? i < n : !!f.__bija && !pele()); x.classList.toggle('ir', iet && i === n); if (iet && i === n) x.style.setProperty('--t', ilgums(f, n) + 'ms'); });
    f.querySelectorAll('.gd-hv').forEach(function (x) { x.classList.remove('gd-hv'); });
    t = !iet ? null : k[1] === '*' ? L[k[0]].querySelector('.gd-kr') : (k[1] ? L[k[0]].querySelector('.' + k[1]) : null);
    if (t) { r = t.getBoundingClientRect(); q = b.getBoundingClientRect(); if (r.width) { ku.style.transform = 'translate(' + Math.round(r.left - q.left + Math.min(r.width * .55, r.width - 6)) + 'px,' + Math.round(r.top - q.top + r.height * .55) + 'px)'; ku.style.opacity = 1; } if (t.classList.contains('gd-li')) t.classList.add('gd-hv'); } else ku.style.opacity = 0;
    ku.classList.remove('kl'); if (k[2] && t) { void ku.offsetWidth; ku.classList.add('kl'); }
    if (iet && k[5] && w.__nhlSturi && (t = L[k[0]].querySelector('.fn-kk'))) w.__nhlSturi.speleti(t, k[5], k[6]);
  }

  // ---------------- atskaņošana: vienlaikus darbojas tikai viens piemērs ----------------
  // Datorā – kamēr pele ir uz tā (citādi stāv pirmais kadrs ar uzrakstu "Hover to play"). Telefonā un planšetē – katrs redzamais vienreiz, viens pēc otra,
  // tad paliek "Replay"; ar pieskārienu ieslēgtais iet uz riņķi, līdz ieslēdz citu, ritinot parādās vēl neredzēts vai pats aiziet no ekrāna.
  var PL = null, plT = 0, plR = 0, plH = 0;
  function pele() { return w.matchMedia('(hover: hover) and (pointer: fine)').matches; }
  function mazak() { return w.matchMedia('(prefers-reduced-motion: reduce)').matches; }
  function ilgums(f, n) {                                 // cik ms rādīt kadru: lai paspēj izlasīt parakstu; ja paraksts tas pats (klikšķis) – īsāk
    var a = aid(f)[2], k = a[n]; if (k[4]) return k[4]; return (n && a[n - 1][3] === k[3] ? 1050 : Math.max(1500, Math.min(2900, 850 + 38 * k[3].length))) + (n === a.length - 1 ? 900 : 0);
  }
  function uzraksts(f) { var p = pele(), t = p ? (mazak() ? 'Click to play' : 'Hover to play') : (f.__bija ? 'Replay' : 'Play'); f.querySelector('.gd-pz span').innerHTML = ik(!p && f.__bija ? 'rp' : 'pz') + t; }
  function redzams(f) {                                   // vismaz 60 % bildes ir redzami zem pielipušajām joslām
    var b = f.querySelector('.gd-l').getBoundingClientRect(), m = R.querySelector('.gd-m').getBoundingClientRect(), a = Math.max(tbTop(), w.innerWidth <= 1000 ? m.bottom : 0), z = w.innerHeight - (w.innerWidth <= 640 ? 64 : 0);
    return b.height > 0 && Math.min(b.bottom, z) - Math.max(b.top, a) >= b.height * .6;
  }
  function speli(f, l) { if (PL) apturi('cits'); PL = { f: f, l: l }; f.classList.add('ir'); kadrs(f, 0); talak(); }
  function talak() {
    var p = PL, f = p.f, n = f.__n; w.clearTimeout(plT);
    plT = w.setTimeout(function solis() {
      if (PL !== p) return; if (!f.isConnected) { PL = null; return; } if (d.hidden) { plT = w.setTimeout(solis, 500); return; }
      if (n + 1 < aid(f)[2].length) kadrs(f, n + 1); else if (p.l) kadrs(f, 0); else { apturi('beigas'); plR = w.setTimeout(rinda, 450); return; }
      talak();
    }, ilgums(f, n));
  }
  function apturi(kapec) {                                // 'beigas' – līdz galam, 'cits' – ieslēdza citu, 'prom' – pele vai ekrāns aizgāja
    var p = PL, f, a; if (!p) return; PL = null; w.clearTimeout(plT); f = p.f; a = aid(f); f.classList.remove('ir'); if (kapec !== 'prom' || p.l) f.__bija = 1;
    if (a[3] && f.isConnected) f.querySelector('.gd-sv').innerHTML = skatuve(f.getAttribute('data-ai'));
    if (f.isConnected) { kadrs(f, pele() || !f.__bija ? 0 : a[2].length - 1); uzraksts(f); }
  }
  function rinda() {                                      // skāriena ekrāns: nākamais vēl neredzētais no tiem, kas ir ekrānā
    if (!R || !R.isConnected || pele() || mazak() || d.hidden) return; var L = T.filter(redzams), f = L.filter(function (x) { return !x.__bija; })[0];
    if (PL && L.indexOf(PL.f) < 0) apturi('prom'); if (f && (!PL || (PL.l && PL.f !== f))) speli(f, 0);
  }
  function velak(ms) { w.clearTimeout(plR); plR = w.setTimeout(rinda, ms); }

  // ---------------- saturs ----------------
  function sad(k) { for (var i = 0; i < D.s.length; i++) if (D.s[i][0] === k) return D.s[i]; return null; }
  function tx(t) { return esc(t).replace(/\[\[(\w+)\|([^\]]+)\]\]/g, '<button type="button" class="gd-sa" data-a="s:$1">$2</button>'); }                   // [[se|Settings]] – saite uz sadaļu
  function tirs(t) { return String(t).replace(/\[\[\w+\|([^\]]+)\]\]/g, '$1').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ').trim(); }
  function ac(id, nos, maz, sat) { return '<div class="gd-ac' + (S.at[id] ? ' at' : '') + '"><button type="button" data-a="ac:' + id + '" aria-expanded="' + !!S.at[id] + '"><span>' + esc(nos) + (maz ? '<small>' + maz + '</small>' : '') + '</span>' + ik('up') + '</button><div>' + sat + '</div></div>'; }
  function soli(gr) { return '<ol class="gd-so' + (gr[2] ? '' : ' pu') + '">' + gr[1].map(function (x, i) { return '<li data-i="' + i + '"><span class="gd-nr">' + (gr[2] ? i + 1 : '') + '</span><span><b>' + tx(x[0]) + '</b> ' + tx(x[1]) + '</span></li>'; }).join('') + '</ol>'; }
  function jaut(L) { return L.map(function (x) { var i = D.q.indexOf(x), id = 'q' + i; return '<div class="gd-q' + (S.at[id] ? ' at' : '') + '" data-qi="' + i + '"><button type="button" data-a="ac:' + id + '" aria-expanded="' + !!S.at[id] + '"><span>' + esc(x[1]) + '</span>' + ik('up') + '</button><p>' + tx(x[2]) + '</p></div>'; }).join(''); }
  function zimes(L) { return '<div class="gd-zl">' + L.map(function (x) { return '<div class="gd-z"><span>' + (x[1].charAt(0) === '~' ? '<i class="gd-zi">' + ik(x[1].slice(1)) + '</i>' : x[1]) + '</span><span>' + esc(x[2]) + '</span></div>'; }).join('') + '</div>'; }
  function grupas(L) { var o = []; L.forEach(function (x) { if (o.indexOf(x[0]) < 0) o.push(x[0]); }); return o; }
  function karte(k) {
    var L = D.d[k];
    return '<div class="gd-k"><div class="gd-b" data-bi="' + k + '"><div class="gd-in">' + bilde(k) + '</div></div><div class="gd-kl">' + L.map(function (x, i) { return '<button type="button" data-n="' + i + '"><span class="gd-nr">' + (i + 1) + '</span><span><b>' + esc(x[0]) + '</b><small>' + esc(x[1]) + '</small></span></button>'; }).join('') + '</div></div>';
  }
  function ainas(k) { var L = KURAS[k]; if (k === 'ap' && /Android/i.test(w.navigator.userAgent)) L = L.slice().reverse(); return '<div class="gd-da n' + L.length + '">' + L.map(aina).join('') + '</div>'; }
  function aplik() {                                      // Phone app: QR kods datoram, saite un "Copy link"
    var ir = false; try { ir = w.matchMedia('(display-mode: standalone)').matches || Array.prototype.indexOf.call(w.location.ancestorOrigins || [], new w.URL(D.app.u).origin) >= 0; } catch (e) {}
    return '<div class="gd-ap"><div class="gd-qr" role="img" aria-label="QR code with the link">' + D.app.q + '</div><div class="gd-at"><b>' + (ir ? '✓ You are using the app now' : 'Get the app') + '</b><p class="gd-dat">' + (ir ? 'Want it on another phone? Scan the code there.' : 'Point the phone camera at the code and open the link. Then do the steps below.') + '</p><p class="gd-tal">' + (ir ? 'Want it on another phone? Copy the link and send it.' : 'Open the link on this phone or tablet. Then do the steps below.') + '</p>'
      + '<div class="gd-apg"><a class="gd-po1" href="' + esc(D.app.u) + '" target="_blank" rel="noopener">Open the link ›</a><button type="button" class="gd-po2" data-a="ko">' + (kopets ? 'Copied ✓' : 'Copy link') + '</button></div><small>' + esc(D.app.t) + '</small></div></div>';
  }
  function sadala() {
    var k = S.s, x = sad(k), h, q, z, B = D.b[k];
    h = '<div class="gd-h"><span class="gd-hi">' + ik(k) + '</span><div><h3>' + esc(x[1]) + (D.p && D.pl.indexOf(k) >= 0 ? '<span class="gd-pro">Pro</span>' : '') + '</h3><p>' + esc(x[2]) + '</p></div>' + (x[3] && !(D.p && k === 'se') ? '<a class="nav-a gd-go" data-nav="u:' + x[3] + '" href="' + esc(x[4]) + '" target="_blank" rel="noopener">' + (k === 'st' ? 'Go to My team' : k === 'se' ? 'Open Team settings' : 'Open page') + ' ›</a>' : '') + '</div>';
    if (k === 'zi') return h + grupas(D.z).map(function (gr, i) { return '<span class="gd-gl"' + (i ? '' : ' style="margin-top:6px"') + '>' + esc(gr) + '</span>' + zimes(D.z.filter(function (y) { return y[0] === gr; })); }).join('');
    if (k === 'va') return h + D.v.map(function (gr, i) { return '<span class="gd-gl"' + (i ? '' : ' style="margin-top:6px"') + '>' + esc(gr[0]) + '</span><div class="gd-va">' + gr[1].map(function (y) { return '<div><b>' + esc(y[0]) + '</b><span>' + esc(y[1]) + '</span></div>'; }).join('') + '</div>'; }).join('');
    if (k === 'qu') return h + grupas(D.q).map(function (gr, i) { return '<h4 class="gd-vg"' + (i ? '' : ' style="margin-top:0!important"') + '>' + esc(gr) + '</h4>' + jaut(D.q.filter(function (y) { return y[0] === gr; })); }).join('');
    q = D.q.filter(function (y) { return y[3].indexOf(k) >= 0; }); z = D.z.filter(function (y) { return y[3].indexOf(k) >= 0; });
    B = B ? B.map(function (y) { return '<h4 class="gd-bt">' + esc(y[1]) + '<small>' + esc(y[2]) + '</small></h4>' + karte(y[0]); }).join('') : karte(k);
    return h + (k === 'ap' ? aplik() + '<span class="gd-gl">How to</span>' + ainas(k) + '<span class="gd-gl">What you get</span>' + B : B + '<span class="gd-gl">How to</span>' + ainas(k)) + (z.length ? '<span class="gd-gl">Signs on this page</span>' + zimes(z) : '')
      + '<span class="gd-gl">Step by step</span>' + D.o[k].map(function (gr, i) { return ac('o' + k + i, gr[0] || 'How it works', gr[2] ? gr[1].length + ' steps' : '', soli(gr)); }).join('') + (q.length ? ac('j' + k, 'Questions', q.length + (q.length === 1 ? ' answer' : ' answers'), jaut(q)) : '');
  }
  function iezime(t, V2) { var h = esc(t); V2.forEach(function (v) { var i = norm(t).indexOf(v); if (i >= 0 && norm(t).length === t.length && h === esc(t)) h = esc(t.slice(0, i)) + '<mark>' + esc(t.slice(i, i + v.length)) + '</mark>' + esc(t.slice(i + v.length)); }); return h; }
  function mekle() {
    var V2 = norm(S.q).split(/\s+/).filter(Boolean), o = [], DS = {};
    function sk(t, a) { var x = norm(tirs(t)), y = norm(tirs(a)), s = 0; for (var i = 0; i < V2.length; i++) { if (x.indexOf(V2[i]) >= 0) s += x.indexOf(V2[i]) === 0 ? 5 : 3; else if (y.indexOf(V2[i]) >= 0) s += 1; else return 0; } return s; }
    function pie(s, k, t, a, ko, em) { if (s) o.push([s, k, tirs(t), tirs(a), ko, em]); }
    Object.keys(D.b).forEach(function (k) { D.b[k].forEach(function (y) { DS[y[0]] = k; }); });
    D.s.forEach(function (x) { var s = sk(x[1], x[2] + ' ' + x[5]); pie(s && s + 3, x[0], x[1], x[2], '', ''); });
    D.q.forEach(function (x, i) { var s = sk(x[1], x[2]); pie(s && s + 1, 'qu', x[1], x[2], 'q' + i, 'Questions'); });
    Object.keys(D.d).forEach(function (k) { D.d[k].forEach(function (x) { pie(sk(x[0], x[1]), DS[k] || k, x[0], x[1], '', sad(DS[k] || k)[1]); }); });
    Object.keys(D.o).forEach(function (k) { D.o[k].forEach(function (gr, j) { gr[1].forEach(function (x, i) { pie(sk(x[0], x[1] + ' ' + (gr[0] || '')), k, x[0], x[1], 'o' + k + j + ':' + i, sad(k)[1] + (gr[0] ? ' › ' + gr[0] : '')); }); }); });
    Object.keys(KURAS).forEach(function (k) { KURAS[k].forEach(function (id) { var s = sk(AIN[id][0], ''); pie(s && s + 2, k, AIN[id][0], 'Watch how to do it', 'ai:' + id, sad(k)[1]); }); });
    D.v.forEach(function (gr) { gr[1].forEach(function (x) { var s = sk(x[0], x[1]); pie(s && s + (norm(x[0]) === norm(S.q).trim() ? 6 : 0), 'va', x[0], x[1], '', 'Words'); }); });
    D.z.forEach(function (x) { var t = tirs(x[1]).replace(/^~.*/, ''), s = sk(t, x[2]); pie(s, 'zi', t || x[2], t ? x[2] : '', '', 'Symbols'); });
    o.sort(function (a, b) { return b[0] - a[0]; });
    return o.length ? '<div class="gd-re">' + o.slice(0, 24).map(function (x) { return '<button type="button" data-a="re:' + x[1] + ':' + x[4] + '"><span class="gd-hi">' + ik(x[1]) + '</span><span><b>' + iezime(x[2], V2) + '</b>' + (x[3] ? '<small>' + iezime(x[3], V2) + '</small>' : '') + '</span><em>' + esc(x[5]) + '</em></button>'; }).join('') + '</div>' : '<div class="gd-tk">Nothing found. Try one word, for example <b>waivers</b>, <b>colour</b> or <b>goalie</b>.</div>';
  }

  // ---------------- zīmēšana, ritinājums un atcerēšanās ----------------
  function galva() { return d.querySelector('[data-testid="stMain"]'); }
  function tbTop() { return parseFloat(w.getComputedStyle(d.documentElement).getPropertyValue('--tb-top')) || 0; }
  function seit() { return !!(R && R.isConnected && /fantasy-guide/.test(w.location.pathname)); }                                                       // pamācība tiešām ir atvērta (pārejas brīdī vecā lapa vēl ir redzama)
  function saglabat() { try { w.sessionStorage.setItem('nhl_gd', JSON.stringify({ s: S.s, at: S.at, y: S.y, t: S.t })); } catch (e) {} }
  function atgriezt(y) {                                  // tā pati vieta lapā; ja pa to laiku ritina pats – netraucē
    var m = galva(), lauzt = false, b = function () { lauzt = true; }; fiks = Date.now() + 900; if (!m) return; ['wheel', 'touchstart', 'keydown', 'pointerdown'].forEach(function (n) { m.addEventListener(n, b, { once: true, passive: true }); });
    [0, 80, 250, 600].forEach(function (ms) { w.setTimeout(function () { if (!lauzt && seit() && S.y === y) m.scrollTop = y; }, ms); });
  }
  function zimet(jauna) {
    var v = d.querySelector('.gd-vieta'), h, nav; if (!v || !D) return; R = v.querySelector(':scope > .gd');
    if (!R) { nav = true; if (!svaigs(S)) S = tuksais();
      R = d.createElement('div'); R.className = 'gd'; R.innerHTML = '<nav class="gd-m" aria-label="Guide"></nav><div class="gd-s"><label class="gd-me">' + ik('me') + '<input type="search" placeholder="Search the guide" autocomplete="off" autocapitalize="off" spellcheck="false" enterkeyhint="search" aria-label="Search the guide"></label><div class="gd-c"></div></div>'; v.appendChild(R);
      R.addEventListener('click', klik); R.addEventListener('keydown', function (e) { if ((e.key === 'Enter' || e.key === ' ') && e.target.matches('.gd-l')) { e.preventDefault(); parsledz(e.target.parentNode); } }); R.addEventListener('mouseover', virs); R.addEventListener('mouseout', nost); R.querySelector('input').addEventListener('input', function (e) { S.q = e.target.value; saturs(); }); R.querySelector('input').addEventListener('keydown', function (e) { if (e.key === 'Escape' && S.q) { S.q = ''; e.target.value = ''; saturs(); } else if (e.key === 'Enter') { var b = R.querySelector('.gd-re button'); if (b) b.click(); } }); }
    if (!sad(S.s)) S.s = 'st';
    h = D.s.map(function (x) { return (D.l.indexOf(x[0]) >= 0 ? '<hr>' : '') + '<button type="button" data-a="s:' + x[0] + '" aria-pressed="' + (x[0] === S.s && !S.q.trim()) + '">' + ik(x[0]) + esc(x[1]) + '</button>'; }).join('');
    R.querySelector('.gd-m').innerHTML = h; if (R.querySelector('input').value !== S.q) R.querySelector('input').value = S.q; saturs(); v.classList.add('gat'); izvelne();
    if (nav && !jauna && S.y > 0) atgriezt(S.y); S.t = Date.now(); saglabat();
  }
  function izvelne() { var p = R.querySelector('.gd-m [aria-pressed="true"]'), m = R.querySelector('.gd-m'); if (p && m.scrollWidth > m.clientWidth) m.scrollLeft = p.offsetLeft - 60; }
  function saturs() {
    var c = R.querySelector('.gd-c'), q = S.q.trim(); w.clearTimeout(plT); w.clearTimeout(plR); w.clearTimeout(plH); PL = null;
    c.innerHTML = q ? mekle() : sadala(); R.querySelectorAll('.gd-m button').forEach(function (b) { b.setAttribute('aria-pressed', !q && b.getAttribute('data-a') === 's:' + S.s); });
    c.querySelectorAll('.gd-b[data-bi]').forEach(numuri); T = Array.prototype.slice.call(c.querySelectorAll('figure[data-ai]')); T.forEach(function (f) { merogs(f); kadrs(f, 0); uzraksts(f); }); velak(700);
  }
  // Numuri un rāmji – no bildes daļu īstajām vietām: numurs stāv tieši blakus savai daļai (sk. g), rāmis – cieši ap to.
  function numuri(b) {
    var q = b.getBoundingClientRect(), o = {}, W = q.width, H = q.height, rad = Math.max(10, W * .0195), c = W / 100, sp = function (x, a, z) { return Math.max(a, Math.min(z, x)); }; if (!W) return;
    var izc = b.querySelector('.gd-vt.on'); izc = izc && izc.getAttribute('data-n'); b.querySelectorAll('.gd-vt, .gd-dz').forEach(function (x) { x.remove(); });
    b.querySelectorAll('[data-g]').forEach(function (e) { var i = e.getAttribute('data-g'), r = e.getBoundingClientRect(), z = o[i], p = e.getAttribute('data-gr'); if (!z) o[i] = { l: r.left, t: r.top, r: r.right, b: r.bottom, p: p }; else { z.l = Math.min(z.l, r.left); z.t = Math.min(z.t, r.top); z.r = Math.max(z.r, r.right); z.b = Math.max(z.b, r.bottom); z.p = z.p || p; } });
    Object.keys(o).forEach(function (i) {
      var z = o[i], p = .9 * c, K = (z.p || 'l').charAt(0), dl = parseFloat((z.p || '').slice(1)), l = z.l - q.left, t = z.t - q.top, r = z.r - q.left, a = z.b - q.top, L = sp(l - p, 2, W), A = sp(t - p, 2, H), x, y, v = d.createElement('div'), n = d.createElement('button');
      v.className = 'gd-vt'; v.setAttribute('data-n', i); v.style.cssText = 'left:' + L / W * 100 + '%;top:' + A / H * 100 + '%;width:' + (sp(r + p, 0, W - 2) - L) / W * 100 + '%;height:' + (sp(a + p, 0, H - 2) - A) / H * 100 + '%';
      x = K === 'l' ? l - rad - .85 * c : K === 'r' ? r + rad + .85 * c : K === 'L' ? l : K === 'R' ? r : (l + r) / 2; y = K === 't' ? t - rad * .3 : K === 'b' ? a : t + (a - t) * (isNaN(dl) ? .5 : dl);
      n.type = 'button'; n.className = 'gd-dz'; n.setAttribute('data-n', i); n.setAttribute('aria-label', D.d[b.getAttribute('data-bi')][i][0]); n.textContent = +i + 1;
      n.style.cssText = 'left:' + sp(x, rad + 2, W - rad - 2) / W * 100 + '%;top:' + sp(y, rad + 2, H - rad - 2) / H * 100 + '%'; b.appendChild(v); b.appendChild(n);
    });
    if (izc) rada(b.closest('.gd-k'), izc);
  }
  function rada(k, n) { k.querySelectorAll('.gd-vt').forEach(function (x) { x.classList.toggle('on', x.getAttribute('data-n') === n); }); k.querySelectorAll('.gd-kl button, .gd-dz').forEach(function (x) { x.classList.toggle('on', x.getAttribute('data-n') === n); }); }
  function virs(e) {
    var t = e.target.closest ? e.target : null, b = t && t.closest('[data-n]'), k = b && b.closest('.gd-k'), f = t && t.closest('figure[data-ai]'); if (!t || !w.matchMedia('(hover: hover)').matches) return;
    if (k) rada(k, b.getAttribute('data-n'));
    if (f && pele() && !mazak() && (!PL || PL.f !== f) && !(e.relatedTarget && f.contains(e.relatedTarget))) { w.clearTimeout(plH); plH = w.setTimeout(function () { if (f.isConnected && (!PL || PL.f !== f)) speli(f, 1); }, 120); }
  }
  function nost(e) {
    var t = e.target.closest ? e.target : null, b = t && t.closest('[data-n]'), k = b && b.closest('.gd-k'), f = t && t.closest('figure[data-ai]'), uz = e.relatedTarget && e.relatedTarget.closest ? e.relatedTarget : null; if (!t || !w.matchMedia('(hover: hover)').matches) return;
    if (k && !(uz && uz.closest('[data-n]') === b)) rada(k, null);
    if (f && pele() && !(uz && f.contains(uz))) { w.clearTimeout(plH); if (PL && PL.f === f) apturi('prom'); }
  }
  function parsledz(f) { w.clearTimeout(plH); if (PL && PL.f === f) apturi('cits'); else speli(f, 1); }
  function augsa() { var m = galva(), t = R.getBoundingClientRect().top - (tbTop() || 70) - 12; if (m && t < 0) m.scrollBy({ top: t }); }
  var kopets = 0;
  function kopet(b) {
    function gat() { kopets = 1; b.textContent = 'Copied ✓'; w.setTimeout(function () { kopets = 0; if (b.isConnected) b.textContent = 'Copy link'; }, 2000); }
    function rok() { var a = d.createElement('textarea'); a.value = D.app.u; a.style.cssText = 'position:fixed;top:0;opacity:0'; d.body.appendChild(a); a.select(); try { d.execCommand('copy'); gat(); } catch (e) {} a.remove(); }
    try { w.navigator.clipboard.writeText(D.app.u).then(gat, rok); } catch (e) { rok(); }
  }
  function klik(e) {
    var b = e.target.closest('[data-n]'), k = b && b.closest('.gd-k'), f, a, el;
    if (k) { rada(k, b.classList.contains('on') && !w.matchMedia('(hover: hover)').matches ? null : b.getAttribute('data-n')); if (b.closest('.gd-kl') && w.matchMedia('(max-width: 860px)').matches) k.querySelector('.gd-b').scrollIntoView({ block: 'center', behavior: 'smooth' }); return; }
    f = e.target.closest('figure[data-ai] .gd-l'); if (f) { f = f.parentNode; if (pele() && !mazak()) speli(f, 1); else parsledz(f); return; }        // datorā klikšķis – no sākuma; telefonā – ieslēdz vai aptur
    b = e.target.closest('[data-a]'); if (!b) return; a = b.getAttribute('data-a').split(':');
    if (a[0] === 's') { S.s = a[1]; S.q = ''; S.y = 0; zimet(1); augsa(); }
    else if (a[0] === 'ac') { S.at[a[1]] = S.at[a[1]] ? 0 : 1; b.parentNode.classList.toggle('at', !!S.at[a[1]]); b.setAttribute('aria-expanded', !!S.at[a[1]]); velak(300); saglabat(); }
    else if (a[0] === 'ko') kopet(b);
    else if (a[0] === 're') {
      S.s = a[1]; S.q = ''; if (a[2] && a[2] !== 'ai') S.at[a[2]] = 1; zimet(1); el = a[2] === 'ai' ? R.querySelector('figure[data-ai="' + a[3] + '"]') : a[2] ? R.querySelector('[data-a="ac:' + a[2] + '"]') : null; if (el && a[3] && a[2] !== 'ai') el = el.parentNode.querySelector('li[data-i="' + a[3] + '"]') || el;
      if (el) { el.scrollIntoView({ block: 'center' }); if (el.tagName !== 'BUTTON') { el.classList.add('gd-fl'); w.setTimeout(function () { el.classList.remove('gd-fl'); }, 2400); } } else augsa();
    }
  }
  function ritina(e) {
    var m = galva(); if (!seit() || (e && e.target !== m && e.target !== d)) return; if (Date.now() > fiks && m) S.y = m.scrollTop;
    if (PL && !pele() && !redzams(PL.f)) apturi('prom'); velak(180);
  }
  function izmers() { if (seit()) { T.forEach(function (f) { merogs(f); if (!PL || PL.f !== f) uzraksts(f); }); R.querySelectorAll('.gd-b[data-bi]').forEach(numuri); velak(300); } }
  function dati(js) {
    if (js === JS0 && seit()) return; JS0 = js; D = JSON.parse(js); var jauna = false;
    if (D.iz && D.iz.n !== IZN) { IZN = D.iz.n; if (sad(D.iz.s)) { S = tuksais(); S.s = D.iz.s; S.t = Date.now(); jauna = true; } }                 // atvērta noteikta sadaļa (tūres beigas vai saite)
    if (!AIN) buve(); zimet(jauna);
  }
  if (d.fonts && d.fonts.ready) d.fonts.ready.then(function () { if (seit()) { T.forEach(merogs); R.querySelectorAll('.gd-b[data-bi]').forEach(numuri); } });
  var tS = 0, t2 = w.setInterval(function () {
    var v = d.querySelector('.gd-vieta'); if (v && D && (!v.querySelector(':scope > .gd') || !v.classList.contains('gat'))) zimet();
    if (seit() && !d.hidden) { S.t = Date.now(); if (S.t - tS > 3000) { tS = S.t; saglabat(); } }                                                       // 15 minūtes skaita no brīža, kad aiziet
  }, 400);
  d.addEventListener('scroll', ritina, { capture: true, passive: true }); w.addEventListener('resize', izmers); w.addEventListener('pagehide', saglabat);
  w.__nhlGd = { v: V, dati: dati, stav: function () { return S; }, izn: function () { return IZN; }, iet: function () { return PL ? { id: PL.f.getAttribute('data-ai'), n: PL.f.__n, l: !!PL.l } : null; }, ain: function () { return AIN; }, kuras: KURAS, skatuve: skatuve, beigt: function () { w.clearInterval(t2); [plT, plR, plH].forEach(function (x) { w.clearTimeout(x); }); d.removeEventListener('scroll', ritina, { capture: true }); w.removeEventListener('resize', izmers); w.removeEventListener('pagehide', saglabat); var r = d.querySelector('.gd-vieta > .gd'); if (r) r.remove(); w.__nhlGd = null; } };
}
"""
