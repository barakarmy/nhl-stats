# NHL stats – lapas/fantasy/zinas.py: ziņa telefonā, kad pirms spēlēm jāmaina sastāvs (Fantasy sadaļa) – kopš v1.1.187.
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.
#
# Kas kur notiek:
#   – zvaniņš "Phone alerts" pie Action feed virsraksta (fan_zin_html); nospiests Ice Math lietotnē telefonā, tas atver ikonas lapas (repozitorijs
#     nhl-ikona) paneli, kur ziņas ieslēdz – atļauju pārlūks dod tikai tai lapai, kas ir "augšā"; citur – paskaidrojums, kā to izdarīt;
#   – telefons (pārlūka ziņu adrese un atslēgas) tiek saglabāts privātajā Gist failā fantasy_zinas.json blakus fantasy iestatījumiem;
#   – pašas ziņas sūta fantasy_zinas.py (darbplūsma goalies.yml, ik 30 minūtes vakarā), šifrē push_zinas.py. Ko sūtīt, izlemj fan_zin_saturs –
#     tie paši uzdevumi, ko rāda Action feed grupās Now un Before puck.
# Pieejams tikai kontā (Pro / Admin ar GIST_TOKEN): bez konta serveris nezina, kura sastāvu pārbaudīt, kad lapa ir aizvērta.
try:
    import push_zinas
except ImportError:                                           # fails nav augšupielādēts – ziņu telefonā nav, pārējais strādā
    push_zinas = None

FAN_ZIN_STUNDAS = (2, 4, 6)                                   # pirmā ziņa – tik stundas pirms pirmās spēles
FAN_ZIN_KLUSS = ("", "23-8", "0-8")                           # klusais laiks (telefona laikā)
FAN_ZIN_MAX = 10                                              # telefoni vienam kontam


def fan_zin_ir():
    """Vai šim lietotājam ziņas telefonā ir pieejamas."""
    return bool(push_zinas is not None and push_zinas.GATAVS and fan_gist_profils() and not st.session_state.get("_fan_demo"))


def _fan_zin_ier(z=None):
    """Šī konta telefoni."""
    z = st.session_state.get("_fan_zin") if z is None else z
    s = ((z or {}).get("ier") or {}).get(fan_gist_profils() or "") or []
    return [x for x in s if isinstance(x, dict) and x.get("z") and x.get("e")]


def _fan_zin_mainit(fn):
    """Nolasa ziņu failu no konta, izmaina ar fn(z) un saglabā. Sūtītāja atslēgas pirmajā reizē izveido pati lietotne."""
    gid = _fan_gist_id(izveidot=True)
    z = _fan_gist_zinas(_fan_gist_api("GET", f"/gists/{gid}"))
    if not push_zinas.der_atslegas(z.get("vapid")):
        z["vapid"], z["ier"] = push_zinas.jaunas_atslegas(), {}      # telefoni ar vecajām atslēgām ziņas vairs nesaņemtu
    z.setdefault("ier", {})
    r = fn(z)
    _fan_gist_api("PATCH", f"/gists/{gid}", {"files": {FAN_ZIN_FAILS: {"content": json.dumps(z, ensure_ascii=False, indent=1)}}})
    st.session_state["_fan_zin"] = z
    return r


def _fan_zin_telefons(k):
    """Ikonas lapas atsūtītais telefons (base64url JSON) → pārbaudīts ieraksts vai None."""
    try:
        d = json.loads(push_zinas.no_b64(k).decode("utf-8"))
        x = {"e": str(d["e"]), "p": str(d["p"]), "a": str(d["a"])}
    except Exception:                                         # noqa: BLE001
        return None
    if not push_zinas.der_abonements(x):
        return None
    tz = str(d.get("tz") or "")
    try:
        import zoneinfo
        zoneinfo.ZoneInfo(tz)
    except Exception:                                         # noqa: BLE001
        tz = "Europe/Riga"
    kl = str(d.get("k") if d.get("k") is not None else "0-8")
    return {**x, "z": push_zinas.zime(x["e"]), "n": re.sub(r"[^\w .·+-]", "", str(d.get("n") or ""))[:40].strip() or "Phone", "tz": tz,
            "h": d["h"] if d.get("h") in FAN_ZIN_STUNDAS else 4, "k": kl if kl in FAN_ZIN_KLUSS else "0-8", "d": datetime.date.today().isoformat(), "l": int(time.time())}


def fan_zin_izpildit():
    """Zvaniņa darbības (kodols/meklesana.py, "n:…"): "+" – ieslēgt šo telefonu vai mainīt tā laikus, "-" – izslēgt, "t" – nosūtīt izmēģinājuma ziņu,
    "s" (v1.1.189) – lietotne šajā telefonā ir atvērta (to atzīmē klusi; pēc 2 nedēļām bez atvēršanas sūtītājs ziņas pārtrauc).
    Sauc fan_kratuve_sinh, kad konts ir nolasīts. Rezultātu ikonas lapai nodod zvaniņa atribūts data-st (navigacija.py zinasDer)."""
    k = st.session_state.pop("_fan_zin_req", None)
    if not fan_zin_ir():
        return
    if st.session_state.get("_fan_gist_ok") and not (st.session_state.get("_fan_zin") or {}).get("vapid") and not st.session_state.get("_fan_zin_meg"):
        st.session_state["_fan_zin_meg"] = True               # pirmā reize: sūtītāja atslēgas (vienu mēģinājumu sesijā)
        try:
            _fan_zin_mainit(lambda z: None)
        except Exception:                                     # noqa: BLE001
            pass
    if not k:
        return
    prof, rez = fan_gist_profils(), "err"
    try:
        if k[0] == "+":
            x = _fan_zin_telefons(k[1:])
            if x is None:
                rez = "bad"
            else:
                def _pielikt(z):
                    z["ier"][prof] = ([y for y in _fan_zin_ier(z) if y["z"] != x["z"]] + [x])[-FAN_ZIN_MAX:]
                _fan_zin_mainit(_pielikt)
                rez = "ok"
        elif k[0] == "s":
            def _redzets(z):
                for y in _fan_zin_ier(z):
                    if y["z"] == k[1:]:
                        y["l"] = int(time.time())
            _fan_zin_mainit(_redzets)
            return
        elif k[0] == "-":
            _fan_zin_mainit(lambda z: z["ier"].__setitem__(prof, [y for y in _fan_zin_ier(z) if y["z"] != k[1:]]))
            rez = "ok"
        elif k[0] == "t":
            x = next((y for y in _fan_zin_ier() if y["z"] == k[1:]), None)
            if x is None:
                rez = "gone"
            else:
                r, _kods = push_zinas.sutit(x, {"t": "Ice Math alerts work", "b": "Before the games you get a message like this: Pastrnak in for Hagel (no game).",
                                                "p": "/fantasy", "k": "tests"}, st.session_state["_fan_zin"]["vapid"], ttl=600, tema="tests")
                rez = {"ok": "ok", "beidzies": "gone"}.get(r, "err")
                if r == "beidzies":                           # telefonā ziņas izslēgtas
                    _fan_zin_mainit(lambda z: z["ier"].__setitem__(prof, [y for y in _fan_zin_ier(z) if y["z"] != k[1:]]))
    except Exception:                                         # noqa: BLE001
        rez = "err"
    st.session_state["_fan_zin_st"] = f"{k[0]}:{rez}:{int(time.time() * 1000)}"


_FAN_ZIN_SVG = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
                '<path d="M6 9.500a6 6 0 0 1 12 0c0 5 2 6.500 2 6.500H4s2-1.500 2-6.500"/><path d="M10 19.500a2.200 2.200 0 0 0 4 0"/></svg>')


def fan_zin_html():
    """Zvaniņš "Phone alerts" pie Action feed virsraksta. Kuri telefoni ir ieslēgti – atribūtā data-ier (bez adresēm un atslēgām)."""
    kl = ((st.session_state.get("_fan_zin") or {}).get("vapid") or {}).get("pub") if fan_zin_ir() else None
    if not kl:
        return ""
    def kops(d):                                             # "2026-12-30" → "Dec 30"
        try:
            d_ = datetime.date.fromisoformat(str(d))
            return f"{d_:%b} {d_.day}"
        except ValueError:
            return ""
    ier = [{**{a: x.get(a) for a in ("z", "n", "h", "k")}, "d": kops(x.get("d")), "s": int((time.time() - (x.get("l") or 0)) // 86400)} for x in _fan_zin_ier()]
    e = _html.escape
    return (f'<span class="fn-zin{" ir" if ier else ""}" role="button" tabindex="0" title="A message on your phone before the games when your lineup needs a change" '
            f'data-kl="{e(kl)}" data-ier="{e(json.dumps(ier, ensure_ascii=False))}" data-st="{e(str(st.session_state.get("_fan_zin_st") or ""))}">'
            f'{_FAN_ZIN_SVG}<span>Phone alerts</span></span>')


# ---------------------------------------------------------------- ko sūtīt (fantasy_zinas.py, bez atvērtas lapas)
def _fan_zin_pari_teksts(x):
    """Viena maiņa sastāvā: "Pastrnak in for Hagel (no game)" / "Fox in your empty D spot" / "Marner in for Nelson (injured), move Necas to RW"."""
    uz = lambda q: str(q["name"]).split(" ", 1)[-1]                       # noqa: E731
    o, caur = x["o"], x["caur"]
    kapec = {"out": " (injured)", "nav": " (no game)", "ns": " (not starting)"}.get(x["kapec"], "") if o is not None else ""
    t = f'{uz(x["r"])} in for {uz(o)}{kapec}' if o is not None else f'{uz(x["r"])} in' if caur else f'{uz(x["r"])} in your empty {x["k"]} spot'
    return t + ("".join(f", {uz(m)} to {k2}" for m, k2 in caur) if caur else "")


def _fan_zin_rindas(o, sk):
    """Vienas līgas darbi ziņai: [{"a": atslēga (līga.veids.spēlētājs – kā Action feed paslēpšanai), "t": teksts, "v": "sast" (maiņa sastāvā) | "add" (pievienot),
    "l": līdz kuram laikam (epoch) | None}]. Tikai tas, kas jāizdara pirms šovakara spēlēm un ko lietotājs nav paslēpis."""
    pari, out = o.get("sakt") or {}, []
    laiks = lambda *r: min((int(sk[q["team"]].timestamp()) for q in r if q is not None and q["team"] in sk), default=None)      # noqa: E731
    aizst = {x["o"]["pid"] for x in pari.values() if x["o"] is not None}      # kam vietā jau kāds nāk – par to atsevišķi nestāsta
    for x, a, lidz in o.get("visi") or []:
        if lidz or not a or _fan_af_grupa(x[0], x[1], x[2]) not in ("now", "puck"):
            continue
        lid, veids, ids = a.split(".")[0], a.split(".")[1], [int(i) for i in a.split(".")[2].split("-") if i]
        if veids in ("st", "gsx") and any(i in pari for i in ids):          # katra maiņa sava rinda – lai vēlāk var pateikt, kas ir jauns
            out += [{"a": f"{lid}.st.{i}", "t": _fan_zin_pari_teksts(pari[i]), "v": "sast", "l": laiks(pari[i]["r"], pari[i]["o"])} for i in pari if i in ids]
        elif veids in ("ns", "nsx"):
            if not set(ids) & aizst:
                out.append({"a": a, "t": _fan_uzd_teksts(x[4]).replace(" will not start tonight", " is not starting"), "v": "sast", "l": None})
        elif veids == "sit":                                  # (v1.1.187) vārtsargu šovakar labāk nelikt (sargā GAA / SV%)
            m_ = _re_af.search(r"\+\d+% win chance", x[4])
            out.append({"a": a, "t": _fan_uzd_teksts(x[4]).replace(" tonight", "") + (f" ({m_[0]})" if m_ else ""), "v": "sast", "l": None})
        elif veids in ("st", "gsx"):
            out.append({"a": a, "t": _fan_uzd_teksts(x[4]), "v": "sast", "l": None})
        elif "tadd=" in str(x[6]):                            # pievienot kādu (tukša vieta šovakar, trūkst vārtsarga startu)
            out.append({"a": a, "t": _fan_uzd_teksts(x[4]) + (f" – {_fan_uzd_teksts(x[5]).split(' · ')[0]}" if veids == "gmin" else ""), "v": "add", "l": None})
    return out


def fan_zin_saturs():
    """Visu līgu steidzamie darbi šim kontam: {"diena": ET datums, "sakumi": [spēļu sākumi šovakar, epoch], "ligas": [{"nos", "r": […]}], "kludas": n}."""
    sk = fan_sakumi_sovakar()
    out = {"diena": fan_sodien().isoformat(), "sakumi": sorted({int(t.timestamp()) for t in sk.values()}), "ligas": [], "kludas": 0}
    L, _i = fan_ligas()
    for k, sn in enumerate(L):
        if fan_liga_tuksa(sn):
            continue
        try:
            o = _fan_ligas_kopsavilkums(k, sn)
            out["ligas"].append({"nos": str(o["nos"]), "r": _fan_zin_rindas(o, sk)})
        except Exception:                                     # noqa: BLE001
            out["kludas"] += 1
    return out
