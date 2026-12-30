"""
fantasy_zinas.py – ziņa telefonā, kad pirms spēlēm jāmaina fantasy sastāvs (kopš v1.1.187).

Palaiž darbplūsma goalies.yml (ik 30 minūtes 15:05–05:35 Rīgā) uzreiz pēc vārtsargu pārbaudes:
  python fantasy_zinas.py --vai-vajag     ātra pārbaude (tikai Python pamata bibliotēkas): vai kādam telefonam tagad vispār var būt ko sūtīt
  python fantasy_zinas.py --sutit         aprēķina un nosūta (vajag requirements.txt un Python 3.12+, jo izpilda lietotnes kodu)
  python fantasy_zinas.py --izmeginat     aprēķina un parāda skaitļus, neko nesūta

No kurienes ko ņem (viss – privātajā GitHub Gist, ko lietotne lieto fantasy iestatījumiem; vajag GitHub noslēpumu GIST_TOKEN):
  fantasy_iestatijumi.json        līgas un komandas (raksta lietotne)
  fantasy_zinas.json              telefoni, kas ieslēguši ziņas, un sūtītāja atslēgas (raksta lietotne, zvaniņš "Phone alerts")
  fantasy_zinas_stavoklis.json    kas šovakar katram telefonam jau nosūtīts (raksta šis skripts)
Ko darīt, izrēķina pati lietotne (lapas/fantasy/zinas.py fan_zin_saturs) – tie paši uzdevumi, kas Action feed grupās Now un Before puck.

Kad sūta (katram telefonam savs laiks un klusās stundas):
  1) pirmā ziņa – izvēlētās 2 / 4 / 6 stundas pirms šī vakara pirmās spēles, ja sastāvā ir ko mainīt;
  2) vēlāk – tikai tad, ja parādās kas jauns (piem., apstiprināts, ka tavs vārtsargs nesāks);
  3) viens atgādinājums apmēram stundu pirms spēles (vai pirms klusajām stundām), ja maiņas vēl nav izdarītas.
(v1.1.189) Kad ikonu no telefona noņem, pārlūks to nevienam nepasaka un ziņas nāktu bezgalīgi. Tāpēc, ja lietotne telefonā nav atvērta 2 nedēļas, ziņas sākumā ir jautājums
"atver un pieraksties, lai ziņas nāktu arī turpmāk"; ja 3 dienu laikā to neatver, telefons saņem pēdējo ziņu "alerts are off", vairs neko, un pazūd no saraksta lietotnē.
Ja sastāvā nekas nav jāmaina, ziņas nav; ieteikums pievienot spēlētāju tiek tikai pielikts klāt ziņai par sastāvu. Repozitorijs ir publisks, tāpēc žurnālā ir tikai skaitļi – bez līgām, spēlētājiem un telefonu adresēm.
"""
import csv
import datetime
import json
import os
import sys
import time
import types
import urllib.error
import urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)

APRAKSTS = "nhl-stats fantasy settings (Ice Math)"            # tas pats Gist, ko lieto lietotne (fantasy_kopigie.py FAN_GIST_APRAKSTS)
F_IEST, F_ZIN, F_STAV = "fantasy_iestatijumi.json", "fantasy_zinas.json", "fantasy_zinas_stavoklis.json"
ATGADINAT_PIRMS = 75 * 60                                     # atgādinājums – ne agrāk kā tik sekundes pirms termiņa
ATGADINAT_PEC = 60 * 60                                       # un ne ātrāk kā stundu pēc iepriekšējās ziņas
MAKS_RINDA = 4                                                # tik darbi vienai līgai ziņā; pārējie – "+2 more"
NELIETO, NELIETO_GAIDA = 14 * 86400, 3 * 86400                # neatvērta tik ilgi → jautā, vai ziņas vēl vajag; tik ilgi gaida atbildi (atvēršanu)


# ---------------------------------------------------------------- kad un ko sūtīt (bez tīkla un bez Streamlit)
def _zona(ier):
    import zoneinfo
    try:
        return zoneinfo.ZoneInfo(ier.get("tz") or "Europe/Riga")
    except Exception:                                         # noqa: BLE001
        return zoneinfo.ZoneInfo("Europe/Riga")


def klusums(ier, t):
    """Vai brīdī t (epoch) telefona īpašniekam ir klusais laiks ("0-8", "23-8" vai "" – nav)."""
    k = str(ier.get("k") or "")
    if not k:
        return False
    a, b = (int(x) for x in k.split("-"))
    h = datetime.datetime.fromtimestamp(t, _zona(ier)).hour
    return a <= h < b if a < b else h >= a or h < b


def _lidz_klusumam(ier, t):
    """Kad (epoch) pēc t sākas klusais laiks; None – tāda nav."""
    k = str(ier.get("k") or "")
    if not k:
        return None
    d = datetime.datetime.fromtimestamp(t, _zona(ier))
    s = d.replace(hour=int(k.split("-")[0]), minute=0, second=0, microsecond=0)
    return (s if s > d else s + datetime.timedelta(days=1)).timestamp()


def logs(ier, sakumi, t):
    """Vai tagad šim telefonam drīkst sūtīt: no izvēlētajām stundām pirms pirmās spēles līdz pēdējās spēles sākumam, ne klusajā laikā."""
    return bool(sakumi) and min(sakumi) - int(ier.get("h") or 4) * 3600 <= t < max(sakumi) and not klusums(ier, t)


def sedz(sutita, a):
    """Vai jau nosūtītais darbs attiecas arī uz a: tā pati līga un veids, un neviena jauna spēlētāja (kā lietotnē _fan_slept_sedz)."""
    x, y = sutita.split("."), a.split(".")
    return x[:2] == y[:2] and set(y[2].split("-")) - {""} <= set(x[2].split("-"))


def laiks_t(ier, t):
    """Pulksteņa laiks telefona zonā: 02:00, Amerikā – 7:00 PM."""
    d = datetime.datetime.fromtimestamp(t, _zona(ier))
    return d.strftime("%I:%M %p").lstrip("0") if str(ier.get("tz") or "").startswith(("America/", "US/")) else d.strftime("%H:%M")


def zina(ier, saturs, veids, jauni=None):
    """Darbi → ziņas teksts. veids: "pirma" | "jauns" (tikai jaunās maiņas; par iepriekšējām – cik vēl atvērtas) | "atg".
    Ieteikumi pievienot spēlētāju ("add") ir tikai papildinājums – to dēļ vien ziņu nesūta."""
    visi = [r for l in saturs["ligas"] for r in l["r"]]
    rindas = [r for r in visi if any(r is x for x in jauni)] if veids == "jauns" else visi
    sast = [r for r in rindas if r["v"] == "sast"]
    termins = min([r["l"] for r in sast if r.get("l")] or [min(saturs["sakumi"])])
    v = {"jauns": "New: ", "atg": "Still to do: "}.get(veids, "") + f'{len(sast)} lineup change{"s" if len(sast) != 1 else ""} before {laiks_t(ier, termins)}'
    b = []
    for l in saturs["ligas"]:
        R = sorted((r for r in l["r"] if any(r is x for x in rindas)), key=lambda r: r["v"] != "sast")
        if R:
            t = " · ".join(r["t"] for r in R[:MAKS_RINDA]) + (f" · +{len(R) - MAKS_RINDA} more" if len(R) > MAKS_RINDA else "")
            b.append(f'{l["nos"]}: {t}' if len(saturs["ligas"]) > 1 else t)
    vecas = sum(1 for r in visi if r["v"] == "sast") - len(sast)
    if vecas:
        b.append(f"{vecas} from before still open")
    return {"t": v, "b": "\n".join(b)[:900], "p": "/fantasy", "n": len(visi), "k": "sastavs"}


def beidzies(stav, x):
    """Vai telefons ziņas vairs nepieņem: pakalpojums tā atbildējis (404 / 410) pēc tam, kad ziņas te pēdējoreiz ieslēdza. Tādam vairs nesūta."""
    return ((stav.get(x["z"]) or {}).get("beidzies") or 0) > (x.get("l") or 0)


def redzets(x):
    """Kad (epoch) lietotne šajā telefonā pēdējoreiz atvērta (l – atzīmē lietotne reizi 3 dienās); bez atzīmes – diena, kad ziņas ieslēgtas."""
    try:
        return x.get("l") or int(datetime.datetime.fromisoformat(f'{x.get("d")}T12:00:00+00:00').timestamp())
    except ValueError:
        return 0


def pamests(stav, x, tagad):
    """Vai telefonam jau jautāts, vai ziņas vēl vajag, un lietotne tajā tā arī nav atvērta."""
    j = (stav.get(x["z"]) or {}).get("jaut") or 0
    return j > redzets(x) and tagad - j > NELIETO_GAIDA


def izlemt(ier, saturs, stav, tagad):
    """→ (ziņa vai None, jaunais stāvoklis šim telefonam). stav = {"d": diena, "a": [nosūtīto darbu atslēgas], "t": pēdējās ziņas laiks, "atg": bija atgādinājums}."""
    st = dict(stav) if (stav or {}).get("d") == saturs["diena"] else {"d": saturs["diena"], "a": [], "t": 0, "atg": False, "jaut": (stav or {}).get("jaut") or 0}
    rindas = [r for l in saturs["ligas"] for r in l["r"] if r["v"] == "sast"]
    if not rindas or not logs(ier, saturs["sakumi"], tagad):
        return None, st
    jauni = [r for r in rindas if not any(sedz(x, r["a"]) for x in st["a"])]
    termins = min([r["l"] for r in rindas if r.get("l")] or [min(saturs["sakumi"])])
    kl = _lidz_klusumam(ier, tagad)
    beigas = min(termins, kl) if kl else termins
    if not st["a"]:
        veids = "pirma"
    elif jauni:
        veids = "jauns"
    elif not st["atg"] and beigas - ATGADINAT_PIRMS <= tagad < beigas and tagad - st["t"] >= ATGADINAT_PEC:
        veids = "atg"
    else:
        return None, st
    st.update(a=st["a"] + [r["a"] for r in jauni], t=int(tagad), atg=st["atg"] or veids == "atg")
    z, l = zina(ier, saturs, veids, jauni), redzets(ier)
    if tagad - l > NELIETO:                                   # sākumā, jo garas ziņas beigas telefons nogriež
        z["b"] = "Tap and sign in to keep these alerts – Ice Math was not opened here for 2 weeks.\n" + z["b"]
        if (st.get("jaut") or 0) <= l:
            st["jaut"] = int(tagad)
    return z, st


def sakumi_no_kalendara(tagad, fails=None):
    """Šīs NHL dienas (ET) spēļu sākumi (epoch) no sezonas/nhl_kalendars.csv – ātrajai pārbaudei. Pēc pusnakts ET vēl skaitās iepriekšējais vakars."""
    import zoneinfo
    et = datetime.datetime.fromtimestamp(tagad, zoneinfo.ZoneInfo("America/New_York")) - datetime.timedelta(hours=2)
    out = []
    try:
        with open(fails or os.path.join(BASE, "sezonas", "nhl_kalendars.csv"), encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                if r.get("datums") == et.date().isoformat() and r.get("sakuma_laiks_utc"):
                    out.append(int(datetime.datetime.fromisoformat(r["sakuma_laiks_utc"].replace("Z", "+00:00")).timestamp()))
    except (OSError, ValueError):
        pass
    return sorted(out)


# ---------------------------------------------------------------- privātais Gist
def _api(metode, cels, dati=None):
    fk = os.environ.get("NHL_GIST_TEST_FAILS")                # tikai lokāliem testiem
    if fk:
        g = json.load(open(fk, encoding="utf-8")) if os.path.exists(fk) else None
        if metode == "PATCH":
            g["files"].update(dati["files"])
            json.dump(g, open(fk, "w", encoding="utf-8"))
        return ([g] if g else []) if cels.startswith("/gists?") else g
    rq = urllib.request.Request("https://api.github.com" + cels, method=metode, data=json.dumps(dati).encode("utf-8") if dati is not None else None,
                                headers={"Authorization": f'Bearer {os.environ["GIST_TOKEN"].strip()}', "Accept": "application/vnd.github+json",
                                         "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "nhl-stats"})
    with urllib.request.urlopen(rq, timeout=20) as r:
        return json.loads(r.read().decode("utf-8") or "null")


def gist():
    """(Gist ID, {fails: saturs}) vai (None, {})."""
    gid = os.environ.get("GIST_ID", "").strip()
    if not gid:
        gid = next((g["id"] for g in _api("GET", "/gists?per_page=100") or [] if g.get("description") == APRAKSTS and F_IEST in (g.get("files") or {})), None)
    if not gid:
        return None, {}
    out = {}
    for nos, f in ((_api("GET", f"/gists/{gid}") or {}).get("files") or {}).items():
        try:
            out[nos] = json.loads(f.get("content") or "{}")
        except ValueError:
            out[nos] = {}
    return gid, out


# ---------------------------------------------------------------- lietotnes aprēķins bez atvērtas lapas
SKRIPTS = """
import nhl_zinas_reg as _r, os
_c = os.environ["NHL_SAKNE"]
globals()["__file__"] = _c + "/app.py"
NHL_UZDEVUMS = _r.uzdevums
exec(compile(open(_c + "/app.py", encoding="utf-8").read(), _c + "/app.py", "exec"), globals())
"""


def saturs(profils, iest):
    """Izpilda lietotnes kodu ar šī konta iestatījumiem (bez pārlūka) un atgriež fan_zin_saturs() vai None."""
    import contextlib
    import logging
    import tempfile
    import warnings
    warnings.filterwarnings("ignore")
    logging.disable(logging.CRITICAL)
    from streamlit.testing.v1 import AppTest
    reg = types.ModuleType("nhl_zinas_reg")
    reg.r = None

    def _uzdevums(g):
        reg.r = g["fan_zin_saturs"]()
    reg.uzdevums = _uzdevums
    sys.modules["nhl_zinas_reg"] = reg
    os.environ["NHL_SAKNE"] = BASE
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as f:
        f.write(SKRIPTS)
    at = AppTest.from_file(f.name, default_timeout=240)
    at.session_state["password_correct"] = True
    at.session_state["abonements"] = profils
    at.session_state["fan_iest"] = json.loads(json.dumps(iest))
    at.session_state["_fan_kr_ok"] = True                     # iestatījumi jau ir – pārlūka atmiņu negaida
    with open(os.devnull, "w", encoding="utf-8") as nul, contextlib.redirect_stderr(nul), contextlib.redirect_stdout(nul):
        at.run()                                              # žurnāls ir publisks, bet lietotnes kļūdu tekstos var būt līga vai spēlētājs – tos nerāda
    if reg.r is None and at.exception:
        print("Aprēķins neizdevās:", ", ".join(sorted({str(getattr(x.proto, "type", "") or "kļūda") for x in at.exception})))      # tikai kļūdas veids
    return reg.r


def main(args):
    vai, izmeginat = "--vai-vajag" in args, "--izmeginat" in args
    if not vai and not izmeginat and "--sutit" not in args:
        print(__doc__)
        return 0

    def _atbilde(v, teksts):
        print(teksts)
        if vai and os.environ.get("GITHUB_OUTPUT"):
            with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
                f.write(f'vajag={"true" if v else "false"}\n')
        return 0
    if not os.environ.get("GIST_TOKEN", "").strip():
        return _atbilde(False, "Nav GIST_TOKEN – ziņas telefonā netiek sūtītas (GitHub: Settings → Secrets and variables → Actions)")
    try:
        gid, F = gist()
    except urllib.error.HTTPError as ex:                      # "::warning" – GitHub to parāda palaidiena kopsavilkumā
        der = " – check the repository secret GIST_TOKEN (the same token as in Streamlit Secrets)" if ex.code in (401, 403, 404) else ""
        return _atbilde(False, f"::warning title=Phone alerts::GitHub Gist answered {ex.code}{der}")
    except Exception as ex:                                   # noqa: BLE001
        return _atbilde(False, f"::warning title=Phone alerts::GitHub Gist cannot be reached ({type(ex).__name__})")
    if not gid:
        return _atbilde(False, "::warning title=Phone alerts::No Ice Math settings found with this GIST_TOKEN – is it the same token as in Streamlit Secrets?")
    zin, iest, stav = F.get(F_ZIN) or {}, F.get(F_IEST) or {}, F.get(F_STAV) or {}
    telefoni = {p: [x for x in L or [] if isinstance(x, dict) and x.get("e") and x.get("z") and not beidzies(stav, x)] for p, L in (zin.get("ier") or {}).items()}
    telefoni = {p: L for p, L in telefoni.items() if L and iest.get(p)}
    tagad = time.time()
    if not telefoni:
        return _atbilde(False, "Neviens telefons ziņas nav ieslēdzis")
    pamesti = [x for L in telefoni.values() for x in L if pamests(stav, x, tagad) and not klusums(x, tagad)]      # 2 nedēļas neatvērts, uz jautājumu neatbildēja
    telefoni = {p: [x for x in L if x not in pamesti] for p, L in telefoni.items()}
    sak = sakumi_no_kalendara(tagad)
    rezerve = lambda x: logs(x, sak, tagad) or logs(x, [s + 1800 for s in sak], tagad)      # noqa: E731 – spēle var aizkavēties
    aktivi = {p: [x for x in L if rezerve(x)] for p, L in telefoni.items()}
    aktivi = {p: L for p, L in aktivi.items() if L}
    n = sum(len(L) for L in telefoni.values())
    if vai:
        return _atbilde(bool(aktivi or pamesti), f"Telefoni: {n}, tagad jāpārbauda: {sum(len(L) for L in aktivi.values())}, šovakar spēles: {len(sak)}"
                        + (f", neizmantoti (izslēdz): {len(pamesti)}" if pamesti else ""))
    import push_zinas
    if izmeginat:
        aktivi, pamesti = {p: L for p, L in telefoni.items() if L}, []
    jauns, nosut, kl = {}, 0, 0
    for x in pamesti:                                         # pēdējā ziņa, lai neviens negaida ziņas, kas vairs nenāks
        r, kods = push_zinas.sutit(x, {"t": "Ice Math alerts are off on this phone", "b": "You have not opened Ice Math here for 2 weeks. To turn them on again: Overview → Phone alerts.",
                                       "p": "/fantasy", "k": "sastavs", "nb": 1}, zin.get("vapid") or {}, ttl=86400, tema="sastavs")
        jauns[x["z"]] = {**(stav.get(x["z"]) or {}), "beidzies": int(tagad)}
        print(f"Neizmantots telefons izslēgts: {r} ({kods})")
    for p, L in aktivi.items():
        s = saturs(p, iest[p])
        if s is None:
            kl += 1
            continue
        print(f'Līgas: {len(s["ligas"])}, darbi pirms spēlēm: {sum(len(x["r"]) for x in s["ligas"])}, neizdevās: {s["kludas"]}')
        for x in L:
            z, st = izlemt(x, s, stav.get(x["z"]), tagad)
            if z is None or izmeginat:
                continue
            ttl = max(600, (min(s["sakumi"]) if tagad < min(s["sakumi"]) else max(s["sakumi"])) - tagad)
            r, kods = push_zinas.sutit(x, z, zin.get("vapid") or {}, ttl=ttl, tema="sastavs")
            print(f"Ziņa: {r} ({kods})")
            if r == "ok":
                nosut += 1
                jauns[x["z"]] = st
            elif r == "beidzies":                             # ziņas telefonā izslēgtas: vairs nesūta, un lietotnē tas pazūd no saraksta
                jauns[x["z"]] = {**(stav.get(x["z"]) or {}), "beidzies": int(tagad)}
            else:
                kl += 1
    if jauns:
        zinami = {x.get("z") for L in (zin.get("ier") or {}).values() for x in L or [] if isinstance(x, dict)}
        _api("PATCH", f"/gists/{gid}", {"files": {F_STAV: {"content": json.dumps({k: v for k, v in {**stav, **jauns}.items() if k in zinami}, indent=1)}}})
    print(f"Nosūtīts: {nosut}, kļūdas: {kl}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
