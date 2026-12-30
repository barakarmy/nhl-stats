# NHL stats – lapas/fantasy/loma.py: spēlētāja loma komandā – pirmā vairākuma vienība (PP1) un maiņa, un vai tā tikko mainījusies (kopš v1.1.187).
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.
#
# Dati: sezonas/lomas.csv (lomas.py – no NHL maiņu datiem, katru rītu). Kamēr faila nav, nekas netiek rādīts.
#   PP1 – ir laukumā vismaz pusi komandas vairākuma laika un ir viens no pieciem, kas tur ir visvairāk (pēdējās 2–4 spēles kopā); PP2 – vismaz 20 %.
#   Maiņa – ar ko kopā viņš spēlē 5 pret 5. Kārtas numuru nosaka pēc tā, cik daudz tās divi galvenie spēlētāji parasti spēlē (aizsargiem – pāra galvenais),
#   nevis pēc vienas spēles laika: citādi zvaigznes maiņa, kas vienu vakaru spēlējusi mazāk, izskatītos pēc trešās. 1.–2. maiņa ir "top six".
#   Izmaiņa – pēdējās spēles pret (līdz) 8 iepriekšējām tajā pašā komandā; jāmainās gan vienībai, gan laikam (vismaz FAN_LOMA_SOLIS), lai loma nemirgotu.
# Kur redzams: My team sastāvā un Pickups – birka tikai tad, kad loma mainījusies (Pickups arī "PP1"); Fantasy card – signāli "power play" un "Linemates".
FAN_LOMA_PP1, FAN_LOMA_PP2 = .5, .2             # daļa no komandas vairākuma laika
FAN_LOMA_SOLIS = .12                            # tik jāmainās daļai, lai teiktu "tikko uz PP1" vai "vairs nav PP1"
FAN_LOMA_PP_SEK = 240                           # tik sekundes komandas vairākuma vajag, lai daļai varētu ticēt


@st.cache_data(show_spinner=False, ttl=3600, max_entries=2)
def _fan_lomas(versija):
    """{playerId: {"pp": 1 | 2 | 0, "d": daļa tagad | None, "d0": daļa iepriekš | None, "n": cik pēdējās spēles, "pm": "up" | "dn" | "", "m": maiņa pēdējā spēlē
    (0 – nav), "m0": biežākā maiņa iepriekš, "mm": "up" | "dn" | "", "b": [biedru ID], "poz": "F" | "D", "kom": komanda}}."""
    df = da.ielasit_tabulu("lomas")
    if df is None or df.empty or not {"pp", "pp_kom", "l5", "biedri", "poz"} <= set(df.columns):
        return {}
    df = df.sort_values(["datums", "game_id"])
    R = [(int(r.playerId), str(r.team), str(r.datums), int(r.game_id), str(r.poz), int(r.pp), int(r.pp_kom), int(r.l5),
          tuple(int(x) for x in str(r.biedri).split("-") if x.isdigit()) if isinstance(r.biedri, str) else ()) for r in df.itertuples()]
    sp, kops = {}, {}
    for r in R:
        sp.setdefault(r[0], []).append(r)
        a = kops.setdefault(r[0], [0, 0])
        a[0], a[1] = a[0] + r[7], a[1] + 1
    parasti = {p: a[0] / a[1] for p, a in kops.items()}                                  # cik parasti spēlē 5 pret 5
    speles = {}
    for r in R:
        if r[8]:
            speles.setdefault((r[3], r[1], r[4]), set()).add(frozenset((r[0],) + r[8]))
    kartas = {}
    for (gid, kom, poz), L in speles.items():
        svars = lambda c, k=(2 if poz == "F" else 1): sum(sorted((parasti.get(p, 0) for p in c), reverse=True)[:k])      # noqa: E731
        for i, c in enumerate(sorted(L, key=svars, reverse=True), 1):
            kartas.update({(gid, p): i for p in c})
    beigas, out, tag_d, pir_d = pd.Timestamp(R[-1][2]), {}, {}, {}
    for pid, L in sp.items():
        L = [r for r in L if r[1] == L[-1][1]][-12:]                                     # tikai pašreizējā komanda
        if len(L) < 2 or (beigas - pd.Timestamp(L[-1][2])).days > 12:                    # sen nav spēlējis – loma nav zināma
            continue
        kom, poz, n, s = L[-1][1], L[-1][4], 0, 0
        while n < min(4, len(L)) and (n < 2 or s < FAN_LOMA_PP_SEK):
            n += 1
            s += L[-n][6]
        tag, pir = L[-n:], L[:-n][-8:]
        s0 = sum(r[6] for r in pir)
        d = sum(r[5] for r in tag) / s if s >= FAN_LOMA_PP_SEK / 2 else None
        d0 = sum(r[5] for r in pir) / s0 if len(pir) >= 3 and s0 >= FAN_LOMA_PP_SEK else None
        K = [kartas.get((r[3], pid), 0) for r in L]
        M, M0 = K[-2:], [x for x in K[:-2][-8:] if x]
        rob = 2 if poz == "F" else 1                                                     # "augša": uzbrucējiem 1.–2. maiņa, aizsargiem 1. pāris
        aug0 = sum(1 for x in M0 if x <= rob) / len(M0) if len(M0) >= 3 else None
        mm = "" if aug0 is None or not all(M) else "up" if max(M) <= rob and aug0 <= .25 else "dn" if min(M) > rob and aug0 >= .75 else ""
        out[pid] = {"pp": 0, "d": d, "d0": d0, "n": n, "pm": "", "m": K[-1], "m0": max(sorted(set(M0)), key=M0.count) if M0 else 0, "mm": mm, "kom": kom, "b": list(L[-1][8]), "poz": poz}
        for v, u in ((d, tag_d), (d0, pir_d)):
            if v is not None:
                u.setdefault(kom, []).append((v, pid, L[-1][3]))
    ped = {kom: sorted({r[3] for r in R if r[1] == kom})[-2:] for kom in tag_d}          # komandas pēdējās 2 spēles

    def pieci(u, kom, tagad=False):
        """Pirmā vienība: pieci ar lielāko daļu (un kas ar piekto ir līdzīgi) – tagad tikai tie, kas spēlējuši kādā no komandas pēdējām 2 spēlēm."""
        V = sorted(((v, p) for v, p, g in u.get(kom, []) if not tagad or g in ped[kom]), reverse=True)
        return {p for v, p in V if v >= max(FAN_LOMA_PP1, V[min(4, len(V) - 1)][0] - .03)}
    for kom in tag_d:
        P1, P0 = pieci(tag_d, kom, True), pieci(pir_d, kom)
        for d, pid, _g in tag_d[kom]:
            x = out[pid]
            x["pp"] = 1 if pid in P1 else 2 if d >= FAN_LOMA_PP2 else 0
            if x["d0"] is not None:
                x["pm"] = ("up" if pid in P1 and pid not in P0 and d - x["d0"] >= FAN_LOMA_SOLIS else "dn" if pid in P0 and pid not in P1 and x["d0"] - d >= FAN_LOMA_SOLIS else "")
    return out


def fan_lomas():
    return _fan_vienreiz(("lomas",), lambda: _fan_lomas(_faila_v("lomas")))


def _fan_loma_vardi(ids):
    """Maiņas biedru uzvārdi: "McDavid and Hyman"."""
    v = _fan_vienreiz(("loma_v",), lambda: _fan_loma_vardnica(_faila_v("speletaji")))
    return " and ".join(v[i].split(" ", 1)[-1] for i in ids if i in v)


@st.cache_data(show_spinner=False, ttl=3600, max_entries=2)
def _fan_loma_vardnica(versija):
    sp = da.ielasit_tabulu("speletaji")
    return {} if sp is None or sp.empty else {int(p): str(n) for p, n in zip(sp["playerId"], sp["vards"])}


def _fan_loma_pp_teksts(x):
    """Teikums par vairākumu paskaidrojumam un signālam."""
    sp_ = f'in his last {x["n"]} games'
    if x["pm"] == "up":
        return f'On the first power play now: {x["d"]:.0%} of his team\'s power-play time {sp_}, {x["d0"]:.0%} before that.'
    if x["pm"] == "dn":
        return f'Lost his spot on the first power play: {x["d"]:.0%} of his team\'s power-play time {sp_}, {x["d0"]:.0%} before that.'
    return f'{"First" if x["pp"] == 1 else "Second"} power-play unit: {x["d"]:.0%} of his team\'s power-play time {sp_}.' if x["pp"] else ""


def _fan_loma_mainas_nos(x, n):
    return f"line {n}" if x["poz"] == "F" else f"pair {n}"


def _fan_loma_mainas_teksts(x):
    """Teikums par maiņu: "Moved up to line 2 with McDavid and Hyman in the last 2 games, mostly line 3 before that."."""
    if not x["m"]:
        return ""
    ar = _fan_loma_vardi(x["b"])
    ar = f" with {ar}" if ar else ""
    if x["mm"]:
        return (f'Moved {"up" if x["mm"] == "up" else "down"} to {_fan_loma_mainas_nos(x, x["m"])}{ar} in the last 2 games'
                + (f', mostly {_fan_loma_mainas_nos(x, x["m0"])} before that.' if x["m0"] else "."))
    return f'{_fan_loma_mainas_nos(x, x["m"]).capitalize()}{ar} at 5-on-5 in his last game.'


def fan_loma_zimes(pid, visas=False):
    """Birkas: [(teksts, "up" | "dn" | "", paskaidrojums)] – tikai izmaiņas; visas=True – arī tie, kas PP1 ir pastāvīgi."""
    x, out = fan_lomas().get(int(pid)), []
    if not x:
        return out
    if x["pm"]:
        out.append(("PP1", x["pm"], _fan_loma_pp_teksts(x)))
    elif visas and x["pp"] == 1:
        out.append(("PP1", "", _fan_loma_pp_teksts(x)))
    if x["mm"]:
        out.append((_fan_loma_mainas_nos(x, x["m"]).capitalize(), x["mm"], _fan_loma_mainas_teksts(x)))
    return out


def fan_loma_html(pid):
    """Birkas sastāva tabulai (My team): "PP1 ↑", "Line 3 ↓"."""
    return "".join(f'<span class="fn-lo {k}" title="{_html.escape(p)}">{t}<i>{"↑" if k == "up" else "↓"}</i></span>' for t, k, p in fan_loma_zimes(pid))


def fan_loma_signali(pid):
    """Fantasy card "Signals": loma, kas tikko mainījusies, un kāda tā ir tagad."""
    x, o = fan_lomas().get(int(pid)), []
    if not x:
        return o
    pp, ma = _fan_loma_pp_teksts(x), _fan_loma_mainas_teksts(x)
    if pp:
        a, _s, b = pp.partition(":")
        o.append(("up" if x["pm"] == "up" else "dn" if x["pm"] == "dn" else "ck", f"<b>{_html.escape(a)}:</b>{_html.escape(b)}"))
    if ma:
        o.append(("up" if x["mm"] == "up" else "dn" if x["mm"] == "dn" else "us", f'<b>{"New line" if x["mm"] else "Linemates"}:</b> {_html.escape(ma)}'))
    return o
