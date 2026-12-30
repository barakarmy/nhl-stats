# NHL stats – kodols/parole_navigacija.py: parole, pieteikšanās ekrāns, versija, lapu saraksts (NAV), navigācijas reģistrācija.
# Šo failu izpilda app.py (kopīgā vārdu telpā ar pārējiem failiem) – to nepalaiž atsevišķi.

# ============================================================================
# PAROLE (ieteicams: Streamlit Cloud → Settings → Secrets → APP_PASSWORD = "...")
# ============================================================================
def _parole():
    """Parole tiek ņemta tikai no Streamlit Secrets (kodā tās nav). Atgriež None, ja nav iestatīta."""
    try:
        v = str(st.secrets["APP_PASSWORD"])
        return v or None
    except Exception:
        return None


def _admin_parole():
    """(v1.1.87) Otrā parole – īpašniekam (plāns "admin": redz arī koeficientus, picks). Secrets: APP_PASSWORD_ADMIN. None – nav iestatīta."""
    try:
        v = str(st.secrets["APP_PASSWORD_ADMIN"])
        return v if v and v != _parole() else None
    except Exception:
        return None


def _free_parole():
    """(v1.1.89) Trešā parole – bezmaksas plāna pārbaudei (plāns "free"). Secrets: APP_PASSWORD_FREE. None – nav iestatīta."""
    try:
        v = str(st.secrets["APP_PASSWORD_FREE"])
        return v if v and v not in (_parole(), _admin_parole()) else None
    except Exception:
        return None


def _paroles_limeni(parole):
    """[(līmenis, parole)] – pārbaudes secībā; līmenis "user" = noklusējuma plāns."""
    return [(l_, p_) for l_, p_ in (("admin", _admin_parole()), ("free", _free_parole()), ("user", parole)) if p_]


def _zetona_limenis(zetons, parole):
    """Paraksta atslēga nosaka līmeni: admin / free / user; nederīgs → None."""
    for l_, p_ in _paroles_limeni(parole):
        if _auth_zetons_derigs(zetons, p_):
            return l_
    return None


def publisks():
    """(v1.1.95) Publiskais režīms: lapu var atvērt bez paroles (viesis = plāns Free), parole – tikai Pro / Admin ("Sign in").
    Ieslēdzas, ja Streamlit Secrets ir PUBLISKS = true vai ja APP_PASSWORD nav iestatīta (paroles noņemšana = publiska lapa).
    Tagad (nav ieslēgts): kā līdz šim – bez paroles lapu neredz."""
    try:
        v = str(st.secrets.get("PUBLISKS", "")).strip().lower()
    except Exception:
        v = ""
    return v in ("1", "true", "yes", "ja", "jā") or os.environ.get("NHL_PUBLISKS", "") == "1" or _parole() is None


def _viesis():
    """Publiskajā režīmā: neautorizēts apmeklētājs → plāns Free (anonīms)."""
    st.session_state["password_correct"] = True
    st.session_state["abonements"] = "free"
    st.session_state["viesis"] = True
    return True


def _limena_parole(limenis):
    return dict(_paroles_limeni(_parole() or "")).get(limenis) or _parole()


def _pieteikts(limenis):
    st.session_state["password_correct"] = True
    st.session_state.pop("viesis", None)
    try:
        del st.query_params["login"]                     # publiskajā režīmā: pēc "Sign in" adresē nepaliek ?login=1
    except Exception:
        pass
    if limenis in ("admin", "free"):
        st.session_state["abonements"] = limenis
    else:
        st.session_state.pop("abonements", None)


# Saites uz citām cilnēm: katra jauna cilne ir jauna sesija un prasītu paroli. Tāpēc saitēs, ko lietotne pati izveido (piem., burbuļos), tiek pievienots
# īslaicīgs paraksts t=... (HMAC no derīguma laika ar paroli kā atslēgu; pati parole tajā nav). Jaunā cilne to pārbauda un paraksts tiek noņemts no adreses.
SAITES_ZETONA_STUNDAS = 8


def _auth_zetons(parole, lidz):
    return f"{lidz}.{hmac.new(parole.encode(), f'nhl-saite:{lidz}'.encode(), hashlib.sha256).hexdigest()}"


def _auth_zetons_derigs(zetons, parole):
    try:
        lidz, paraksts = str(zetons).split(".", 1)
        if int(lidz) < time.time():
            return False
        return hmac.compare_digest(paraksts, _auth_zetons(parole, int(lidz)).split(".", 1)[1])
    except Exception:
        return False


def saites_zetons():
    """Derīgs 8-9 stundas (laiks noapaļots uz stundu, lai HTML nemainās katrā izpildē). None, ja parole nav iestatīta."""
    if st.session_state.get("viesis"):
        return None                                      # (v1.1.95) viesim paraksta nav – jaunā cilne arī būs viesis (Free)
    lim = st.session_state.get("abonements")
    p = _limena_parole(lim) if lim in ("admin", "free") else _parole()     # saite jaunā cilnē atver to pašu plānu
    return _auth_zetons(p, (int(time.time()) // 3600 + SAITES_ZETONA_STUNDAS + 1) * 3600) if p else None


# Pieteikšanās atcerēšanās pēc lapas atsvaidzināšanas: pēc paroles ievades pārlūka localStorage tiek saglabāts paraksts (HMAC no derīguma
# laika ar paroli kā atslēgu; pati parole tajā nav). Jaunā sesijā (refresh, jauna cilne) mazs komponents to nolasa un nodod Python, kas to pārbauda.
# localStorage nav atkarīgs no sīkdatnēm un Streamlit Cloud starpniekservera; paraksts nav redzams adresē. Paroles maiņa visus parakstus anulē.
ATCERETIES_DIENAS = 3          # pēc paroles ievades pārlūks to atceras 3 dienas (termiņš netiek pagarināts, lietojot lapu)
_AUTH_HTML = """<!doctype html><html><head><meta charset="utf-8"></head><body style="margin:0"><script>
(function () {
  var NOS = 'nhl_auth', atbildets = false;
  function send(t, d) { window.parent.postMessage(Object.assign({ isStreamlitMessage: true, type: t }, d), '*'); }
  window.addEventListener('message', function (ev) {
    if (!ev.data || ev.data.type !== 'streamlit:render') return;
    var a = ev.data.args || {};
    try { if (a.rakstit) localStorage.setItem(NOS, a.rakstit); } catch (e) {}
    if (a.lasit && !atbildets) {
      atbildets = true;
      var v = '';
      try { v = localStorage.getItem(NOS) || ''; } catch (e) {}
      send('streamlit:setComponentValue', { value: v, dataType: 'json' });
    }
    send('streamlit:setFrameHeight', { height: 0 });
  });
  send('streamlit:componentReady', { apiVersion: 1 });
})();
</script></body></html>"""


@st.cache_resource(show_spinner=False)
def _auth_komponents():
    """Komponents deklarēts vienreiz uz procesu; mapes nosaukums satur satura jaucējkodu (pārlūks neizmanto veco versiju)."""
    import streamlit.components.v1 as components
    h = hashlib.md5(_AUTH_HTML.encode("utf-8")).hexdigest()[:10]
    mape = os.path.join(tempfile.gettempdir(), f"nhl_auth_{h}")
    os.makedirs(mape, exist_ok=True)
    fails = os.path.join(mape, "index.html")
    if not os.path.exists(fails):
        with open(fails, "w", encoding="utf-8") as f:
            f.write(_AUTH_HTML)
    return _deklaret_komponentu(f"nhl_auth_{h}", path=mape)       # deklarē app.py (sk. tur)


# Pieteikšanās ekrāns (kopš 11.12.2026 – dizains "C2 · viss centrā"): zīmola zils fons ar režģi, centra aplis un sarkanā centra līnija,
# "ICE MATH / HOCKEY" (kopš v1.1.179) ar sadaļām, paroles lauks ar apakšlīniju (iedegas ciānā), acs poga (Streamlit iebūvētā "Show password",
# agrāk paslēpta), xG līkne apakšā. Lauks un kļūda – Streamlit elementi ar position: fixed; dekors – LOGIN_DEKORS (neklikšķināms).
LOGIN_CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400&display=swap');      /* pārējos biezumus ielādē ielādes ripa (IELADES_HTML) */
header[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"], footer { display: none !important; }
.stApp .stMainBlockContainer, .stApp [data-testid="stMainBlockContainer"] { padding: 0 !important; max-width: none !important; }
.stApp [data-testid="stTextInput"] { position: fixed !important; z-index: 1000; margin: 0 !important; }
.stApp [data-testid="stTextInput"] label, .stApp [data-testid="InputInstructions"],
.stApp [data-testid="stTextInput"] button[aria-label="Clear entry"] { display: none !important; }
/* iekšējie Streamlit slāņi caurspīdīgi – redzams tikai mūsu lauks */
.stApp [data-testid="stTextInput"] div, .stApp [data-testid="stTextInput"] input {
  background: transparent !important; background-color: transparent !important; border: none !important; box-shadow: none !important; outline: none !important; }
.stApp [data-testid="stTextInput"] input { text-align: center; padding-left: 2.7rem !important; padding-right: .3rem !important; }
/* acs: Streamlit poga "Show password" / "Hide password" */
.stApp [data-testid="stTextInput"] button[aria-label="Show password"], .stApp [data-testid="stTextInput"] button[aria-label="Hide password"] {
  display: flex !important; align-items: center; justify-content: center; width: 2.7rem; min-width: 2.7rem; height: 2.4rem; margin: 0 .2rem 0 0;
  background: transparent !important; border: 0 !important; border-radius: 10px; cursor: pointer; padding: 0 !important;
  transition: color .15s ease, background .15s ease, transform .15s ease; }
.stApp [data-testid="stTextInput"] button[aria-label="Show password"] *, .stApp [data-testid="stTextInput"] button[aria-label="Hide password"] * { color: inherit !important; }
.stApp [data-testid="stTextInput"] button[aria-label="Show password"] [data-testid="stIconMaterial"],
.stApp [data-testid="stTextInput"] button[aria-label="Hide password"] [data-testid="stIconMaterial"] { font-size: 1.3rem !important; }
.stApp [data-testid="stTextInput"] button[aria-label="Hide password"] { transform: scale(1.06); }
.login-dekors, .login-dekors * { pointer-events: none; box-sizing: border-box; }
.st-key-auth_lasit, .st-key-auth_krat { position: absolute !important; width: 0; height: 0; overflow: hidden; margin: 0 !important; }   /* pārlūka atmiņas komponents – neredzams */
.stApp:has(.login-err) .login-mez { visibility: hidden; }
@keyframes login-iebid { from { opacity: 0; transform: translate(-50%, calc(-50% + 14px)); } to { opacity: 1; transform: translate(-50%, -50%); } }

.stApp { background: radial-gradient(ellipse 60% 70% at 78% 50%, rgba(34,211,238,.10), transparent 65%),
  linear-gradient(135deg, #000066 0%, #000039 52%, #000024 100%) !important; }
.lc-rezgis { position: fixed; inset: 0; z-index: 1;
  background-image: linear-gradient(rgba(255,255,255,.045) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,.045) 1px, transparent 1px);
  background-size: 44px 44px; -webkit-mask-image: radial-gradient(ellipse 85% 75% at 50% 50%, #000 40%, transparent 100%);
  mask-image: radial-gradient(ellipse 85% 75% at 50% 50%, #000 40%, transparent 100%); }
.lc-likne { position: fixed; left: 0; right: 0; bottom: 0; height: 38vh; z-index: 2; opacity: .9; }
.lc-likne svg { width: 100%; height: 100%; }
.lc-zimols { position: fixed; top: 50%; left: 31%; transform: translate(-50%, -50%); z-index: 900; width: min(460px, 44vw);
  font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif; color: #fff; animation: login-iebid .55s cubic-bezier(.2,.8,.2,1) both; }
.lc-zimols .lc-mazs { font-size: clamp(1rem, 1.9vw, 1.5rem); line-height: 1; letter-spacing: .62em; text-indent: .62em; color: #67e8f9; font-weight: 700; text-transform: uppercase;
  margin-bottom: 1.15rem; }
.lc-zimols .lc-liels { font-size: clamp(3rem, 7.2vw, 5.6rem); line-height: .95; font-weight: 800; letter-spacing: -.03em; margin: 0 0 .75rem; white-space: nowrap; }
.lc-zimols .lc-cipi { display: flex; flex-wrap: wrap; gap: .45rem; }
.lc-zimols .lc-cipi span { font-size: .74rem; color: rgba(255,255,255,.78); border: 1px solid rgba(255,255,255,.18); border-radius: 999px;
  padding: .28rem .7rem; background: rgba(255,255,255,.04); }
.lc-forma { position: fixed; top: 50%; left: 72%; transform: translate(-50%, -50%); width: min(330px, 40vw); height: 190px; z-index: 900;
  font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif; animation: login-iebid .55s .06s cubic-bezier(.2,.8,.2,1) both; }
.lc-forma .lc-lbl { position: absolute; top: 34px; left: 0; font-size: .72rem; letter-spacing: .3em; color: #67e8f9; font-weight: 700; }
.lc-forma .lc-mez { position: absolute; bottom: 30px; left: 0; font-size: .76rem; color: rgba(255,255,255,.55); }
.lc-forma .lc-mez b { color: #fff; font-weight: 600; }
.stApp [data-testid="stTextInput"] { top: calc(50% + 2px); left: 72%; transform: translate(-50%, -50%); width: min(330px, 40vw) !important;
  border-bottom: 2px solid rgba(255,255,255,.32); transition: border-color .2s ease; animation: login-iebid .55s .1s cubic-bezier(.2,.8,.2,1) both; }
.stApp [data-testid="stTextInput"]::after { content: ""; position: absolute; left: 0; bottom: -2px; height: 2px; width: 0; background: #22d3ee;
  box-shadow: 0 0 12px rgba(34,211,238,.8); transition: width .3s ease; }
.stApp [data-testid="stTextInput"]:focus-within::after { width: 100%; }
.stApp [data-testid="stTextInput"] input { height: 3.1rem; text-align: left; padding-left: .1rem !important; color: #fff !important; -webkit-text-fill-color: #fff;
  caret-color: #22d3ee; font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif; font-size: 1.25rem; font-weight: 600; letter-spacing: .18em; }
.stApp [data-testid="stTextInput"] input::placeholder { color: rgba(255,255,255,.35) !important; -webkit-text-fill-color: rgba(255,255,255,.35);
  letter-spacing: .06em; font-weight: 400; }
.stApp [data-testid="stTextInput"] button[aria-label="Show password"], .stApp [data-testid="stTextInput"] button[aria-label="Hide password"] { color: rgba(255,255,255,.55) !important; }
.stApp [data-testid="stTextInput"] button[aria-label="Show password"]:hover, .stApp [data-testid="stTextInput"] button[aria-label="Hide password"] {
  color: #22d3ee !important; background: rgba(34,211,238,.10) !important; }
.login-err { position: fixed; top: calc(50% + 46px); left: 72%; transform: translateX(-50%); width: min(330px, 40vw); z-index: 1000;
  color: #fca5a5; font-family: 'Plus Jakarta Sans', 'Inter', system-ui, sans-serif; font-size: .8rem; font-weight: 600; letter-spacing: .03em; }
@media (max-width: 760px) {
  .lc-zimols { top: 27%; left: 50%; width: 86vw; text-align: center; }
  .lc-zimols .lc-cipi { justify-content: center; }
  .lc-forma { top: 64%; left: 50%; width: 82vw; }
  .stApp [data-testid="stTextInput"] { top: calc(64% + 2px); left: 50%; width: 82vw !important; }
  .login-err { top: calc(64% + 46px); left: 50%; width: 82vw; }
  .lc-likne { height: 20vh; opacity: .7; }
}

.lc2-aplis { position: fixed; top: 44%; left: 50%; width: min(560px, 92vw); aspect-ratio: 1; transform: translate(-50%, -50%); z-index: 3;
  border-radius: 50%; border: 2px solid rgba(103,232,249,.10); box-shadow: inset 0 0 80px rgba(34,211,238,.05); }
.lc2-aplis::after { content: ""; position: absolute; left: 50%; top: 50%; width: 10px; height: 10px; margin: -5px 0 0 -5px; border-radius: 50%;
  background: rgba(103,232,249,.35); box-shadow: 0 0 18px rgba(103,232,249,.6); }
.lc2-linija { position: fixed; left: 0; right: 0; top: 44%; height: 2px; z-index: 3;
  background: linear-gradient(90deg, transparent, rgba(239,68,68,.16) 25%, rgba(239,68,68,.16) 75%, transparent); }
.lc-zimols { top: 31.5%; left: 50%; width: min(620px, 90vw); text-align: center; }
.lc-zimols .lc-liels { font-size: clamp(3.2rem, 8vw, 6.4rem); }
.lc-zimols .lc-cipi { justify-content: center; }
.lc-forma { top: 63%; left: 50%; width: min(360px, 82vw); height: 170px; text-align: center; }
.lc-forma .lc-lbl { left: 0; right: 0; top: 26px; }
.lc-forma .lc-mez { left: 0; right: 0; bottom: 24px; }
.stApp [data-testid="stTextInput"] { top: calc(63% + 2px); left: 50%; width: min(360px, 82vw) !important; }
.stApp [data-testid="stTextInput"]::after { left: 50%; transform: translateX(-50%); }
.stApp [data-testid="stTextInput"] input { text-align: center; padding-left: 2.7rem !important; }
.login-err { top: calc(63% + 46px); left: 50%; width: min(360px, 82vw); text-align: center; }
@media (max-width: 760px) {
  .lc-zimols { top: 30%; }
  .lc-forma { top: 62%; left: 50%; width: 82vw; }
  .stApp [data-testid="stTextInput"] { top: calc(62% + 2px); left: 50%; width: 82vw !important; }
  .login-err { top: calc(62% + 46px); left: 50%; width: 82vw; }
  .lc2-aplis, .lc2-linija { top: 42%; }
}
@media (max-height: 520px) { .lc-zimols .lc-cipi { display: none; } }                      /* telefons guļus: vieta tikai logo un paroles laukam */
</style>"""
LOGIN_DEKORS = """<div class="login-dekors"><div class="lc-rezgis"></div><div class="lc2-linija"></div><div class="lc2-aplis"></div><div class="lc-likne"><svg viewBox="0 0 1200 300" preserveAspectRatio="none">
<defs><linearGradient id="lcg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#22d3ee" stop-opacity=".22"/><stop offset="1" stop-color="#22d3ee" stop-opacity="0"/></linearGradient></defs>
<path d="M0,230 C90,210 140,170 220,182 C300,194 340,120 430,128 C520,136 560,200 650,170 C740,140 780,70 880,86 C980,102 1030,40 1200,52 L1200,300 L0,300 Z" fill="url(#lcg)"/>
<path d="M0,230 C90,210 140,170 220,182 C300,194 340,120 430,128 C520,136 560,200 650,170 C740,140 780,70 880,86 C980,102 1030,40 1200,52" fill="none" stroke="#22d3ee" stroke-width="2.2" stroke-opacity=".75"/>
<path d="M0,260 C120,250 200,238 300,240 C420,242 500,214 600,220 C720,227 800,196 900,190 C1000,184 1100,170 1200,160" fill="none" stroke="#a78bfa" stroke-width="1.6" stroke-opacity=".45" stroke-dasharray="5 7"/>
<g fill="#22d3ee"><circle cx="220" cy="182" r="4"/><circle cx="430" cy="128" r="4"/><circle cx="650" cy="170" r="4"/><circle cx="880" cy="86" r="4"/></g></svg></div>
<div class="lc-zimols"><div class="lc-liels">ICE MATH</div><div class="lc-mazs">Hockey</div>
<div class="lc-cipi"><span>Stats</span><span>Fantasy</span><span>Picks</span></div></div>

<div class="lc-forma"><div class="lc-lbl">PASSWORD</div><div class="lc-mez login-mez">Press <b>Enter ↵</b> to sign in</div></div></div>"""


@st.cache_resource(show_spinner=False)
def _nepareizie():
    return []                                            # nepareizo paroļu laiki (kopīgi visām sesijām; tikai servera atmiņā)


def _nepareizo_pauze(tagad=None):
    """(v1.1.160) Cik sekundes gaidīt pēc nepareizas paroles: pirmās 5 reizes 15 minūtēs – 0,4 s, tad 1, 2, 4, 8 s (visām sesijām kopā).
    Pareizu paroli neaizkavē nekad."""
    t = time.time() if tagad is None else tagad
    r = _nepareizie()
    r[:] = [x for x in r if 0 <= t - x < 900][-200:] + [t]
    n = len(r)
    return 0.4 if n <= 5 else float(min(8, 2 ** (n - 6)))


def check_password():
    if st.session_state.get("password_correct"):
        if st.session_state.get("_auth_vieta"):
            st.container(key="auth_lasit")               # (v1.1.180) tukša vieta, kur bija komponents: citādi pirmajā pārejā visa josla pabīdās un tiek pārbūvēta
        return True
    parole = _parole() or ""                             # (v1.1.95) bez APP_PASSWORD – publiskais režīms (sk. publisks())
    pub = publisks()

    zet = st.query_params.get("t")                       # saite no citas cilnes (burbulis u.c.): derīgs paraksts aizstāj paroles ievadi
    lim = _zetona_limenis(zet, parole) if zet else None
    if lim:
        _pieteikts(lim)                                  # saite uz jaunu cilni: saglabāto pieteikšanos nepagarina
        try:
            del st.query_params["t"]                     # paraksts nepaliek adreses joslā
        except Exception:
            pass
        return True

    saglabats = None                                     # atcerētā pieteikšanās no pārlūka (localStorage); None = pārlūks vēl nav atbildējis
    try:
        st.session_state["_auth_vieta"] = True
        with st.container(key="auth_lasit"):
            saglabats = _auth_komponents()(lasit=True, key="nhl_auth_lasit", default=None)
    except Exception:
        saglabats = ""
    lim = _zetona_limenis(saglabats, parole) if isinstance(saglabats, str) and saglabats else None
    if lim:
        _pieteikts(lim)                                  # termiņš netiek pagarināts: parole jāievada vismaz reizi 3 dienās
        return True

    def entered():
        ievade = str(st.session_state.get("password", ""))
        if not ievade:                                   # (v1.1.180) lēnā atvērumā Streamlit to izsauc otrreiz jau pēc pareizas paroles (bez vērtības) – agrāk tas izrakstīja
            return
        lim, atsl = None, None
        for l_, p_ in _paroles_limeni(parole):           # admin / free / parastā parole
            if hmac.compare_digest(ievade.encode(), p_.encode()):
                lim, atsl = l_, p_
                break
        st.session_state["password_correct"] = lim is not None
        if lim:
            _pieteikts(lim)                              # atcerētā pieteikšanās parakstīta ar attiecīgo paroli (nosaka līmeni)
            st.session_state["_auth_zetons"] = _auth_zetons(atsl, int(time.time()) + ATCERETIES_DIENAS * 86400)
        else:
            time.sleep(_nepareizo_pauze())               # (v1.1.160) paroles minēšana ar programmu kļūst bezjēdzīgi lēna
        st.session_state.pop("password", None)

    if pub and st.query_params.get("login") != "1" and (saglabats is not None or st.query_params.get("viesis") == "1"):
        return _viesis()                                 # publiski: nav saglabātas pieteikšanās un nav prasīts "Sign in" → Free
    if saglabats is None and st.query_params.get("ievade") != "1" and st.query_params.get("login") != "1":
        # Pārlūks vēl nav atbildējis, vai pieteikšanās ir saglabāta: paroles lauks netiek veidots vispār
        # (citādi pēc atbildes tas uz mirkli paliek redzams, kamēr lapa pārzīmējas).
        # Tikmēr redzama ielādes ripa. Rezerve vienā elementā (pats sevi slēpj): ja atbilde nepienāk 4 s laikā, ripas vietā parādās saite uz paroles ievadi.
        st.html(ielades_zime("w"))
        with st.container(key="auth_sild", height=1, border=False):      # (v1.1.180) neredzams: pārlūks jau tagad ielādē saites, pogas un lauka programmu – citādi pirmajā kadrā to vietā būtu pelēki laukumi
            st.page_link(SAKUMS, label="Home")
            st.button("Go", key="_sild_p")
            st.text_input("Search", key="_sild", label_visibility="collapsed")
        st.markdown('<div style="visibility:hidden;animation:login-rezerve 0s linear 4s forwards;text-align:center;margin-top:35vh;font-size:.9rem">'
                    '<style>@keyframes login-rezerve { to { visibility: visible; } }</style>'
                    + ('<a href="?viesis=1" target="_self">Continue</a></div>' if pub else '<a href="?ievade=1" target="_top">Enter password</a></div>'),
                    unsafe_allow_html=True)
        return False
    st.markdown(LOGIN_CSS + LOGIN_DEKORS, unsafe_allow_html=True)
    st.text_input("Password", type="password", placeholder="Password", label_visibility="collapsed", on_change=entered, key="password")
    if st.session_state.get("password_correct") is False:
        st.markdown('<div class="login-err">Incorrect password</div>', unsafe_allow_html=True)
    if pub:                                              # publiski: var turpināt bez pieteikšanās (Free)
        st.markdown('<div class="login-viesis"><a href="?viesis=1" target="_self">‹ Continue without signing in</a></div>'
                    '<style>.login-viesis { text-align: center; margin-top: 14px; position: relative; z-index: 5; } '
                    '.login-viesis a { color: rgba(232,237,247,.75) !important; font-size: 14px; text-decoration: none; border-radius: 7px; } '
                    '.login-viesis a:hover { background: rgba(148,163,184,.17); box-shadow: 0 0 0 6px rgba(148,163,184,.17); }</style>', unsafe_allow_html=True)
    return False


APP_VERSIJA = "v1.1.187"   # formāts v1.1.N: N palielina par 1 ar katru izmaiņu      # palielini, kad augšupielādē jaunu app.py; redzama lapas apakšā
NAV_REZIMS = "pielagots"   # "pielagots" = augšējā josla ar hover izvēlnēm; "standarta" = Streamlit iebūvētā augšējā navigācija

NAV = [
    # STATISTIKAS sadaļas josla (kopš v1.1.73: sākumlapa ir pamatlapa "/", Predictions un Fantasy – atsevišķas sadaļas, sk. zemāk;
    # kopš v1.1.75 sadaļas sākums – /statistics, lapu faili – lapas/statistika/)
    {"lapa": ("lapa_karstie", "Karstākie spēlētāji", "hot-players", "local_fire_department")},
    # grupas ar izvēlni (funkcija, nosaukums, url, Material ikona)
    {"lapa": ("lapa_parskats", "Līgas pārskats", "standings", "leaderboard")},       # kopš v1.1.74 – atsevišķi joslā
    {"grupa": "Teams & Players", "lapas": [
        ("lapa_salidzinat", "Salīdzināt komandas", "compare", "compare_arrows"),
        ("lapa_komanda", "Komandas statistika", "team", "groups"),
        ("lapa_speletaji", "Player stats", "players", "person"),
    ]},
    {"grupa": "Statistika", "lapas": [
        ("lapa_periodi", "Periodi", "periods", "view_timeline"),
        ("lapa_forma", "Form & goals", "form", "trending_up"),
        ("lapa_xg", "xG", "xg", "scatter_plot"),
        ("lapa_over_under", "Over / Under", "over-under", "swap_vert"),
        ("lapa_powerplay", "Vairākums", "powerplay", "bolt"),
        ("lapa_mazakums", "Mazākums", "penalty-kill", "shield"),
        ("lapa_otso", "OT / SO", "ot-so", "timer"),
        ("lapa_noraidijumi", "Noraidījumi", "penalties", "gavel"),
        ("lapa_b2b", "Back to Back", "back-to-back", "event_repeat"),
        ("lapa_fakti", "Fakti", "facts", "lightbulb"),
    ]},
    {"lapa": ("lapa_tiesnesi", "Tiesneši", "referees", "sports")},                  # kopš v1.1.74 – atsevišķi joslā
    # beigās atsevišķas sadaļas: Kalendārs (priekšpēdējais), Rezultāti (pēdējais)
    {"lapa": ("lapa_kalendars", "Kalendārs", "schedule", "calendar_month")},
    {"lapa": ("lapa_rezultati", "Rezultāti", "results", "sports_score")},
]


# ===== IELĀDES EKRĀNS (v1.1.180; ripa kopš v1.1.99) =====
# Ripa ir pats pirmais lapas elements, tāpēc redzama no pirmā brīža: atverot, atsvaidzinot, pēc paroles un pārejot uz citu lapu. Saturs tikmēr ir paslēpts
# un parādās tajā pašā kadrā, kurā ripa pazūd. Serveris lapas sākumā ieliek zīmi (ielades_zime):
#   w = gaida, vai pārlūkā saglabāta pieteikšanās                    j = rēķina jaunu lapu
#   v = tā pati lapa rēķina no jauna (filtrs, poga)                  g = gatava
#   p = lapa gatava, bet vēl gaida pārlūkā glabātos Fantasy iestatījumus
# IELADES_SKRIPTS seko zīmei un ieliek <html data-ld="…">, CSS to izpilda: s = pirmā atvēršana (redzama tikai ripa), l = cita lapa (redzama arī josla),
# v = pārrēķins (vecais saturs paliek un kļūst blāvs, virs tā maza ripa), bez atribūta = viss redzams. (v1.1.182) Ripu rāda tikai tad, ja tiešām jāgaida:
# citai lapai pēc 1 s, pārrēķinam pēc 1,2 s (--ldd) – telefonā gandrīz katrs klikšķis aizņem 0,5–1,1 s, un agrāk tā uz mirkli iezibējās. Pie sekundes
# robežas tā nevis iezibas, bet tikai sāk iekrāsoties (0,35 s). Pogai ↻ (My team) tikmēr griežas pati ikona. Saturu nerāda, kamēr pārlūkā nav lapas
# izskata (.lp-css – joslas CSS bloka pēdējais stils, kodols/navigacija.py; agrāk uz mirkli bija redzams milzīgs, nenoformēts logo) un kamēr skripts nav
# uzzīmējis Pickups, Trade analyzer vai Fantasy guide saturu (.gat). Katrai gaidīšanai ir robeža (skriptā "lim"), pēc kuras saturs parādās tik un tā;
# ja skripts vispār nestrādā, nekas netiek slēpts. Stāvokli apzināti nenosaka ar CSS :has() – telefonā tas katru filtru palēnināja par ~0,4 s.
# Ripa ir 3D cilindrs (2 virsmas + 24 malas plāksnītes) bez fona kartītes; tumšā kontūra un mirdzums neļauj tai saplūst ar to, kas ir zem tās.
IELADES_CSS = """
.stApp { background: linear-gradient(135deg, #000066 0%, #000039 52%, #000024 100%) !important; } html.gaiss .stApp { background: #eef3fa !important; }
[data-testid="stElementContainer"]:has(> [data-testid="stHtml"] > :is(.nhl-ld, .lp-z)) { position: absolute !important; width: 0 !important; height: 0 !important;
  margin: 0 !important; overflow: visible !important; opacity: 1 !important; }
html:is([data-ld="s"], [data-ld="l"]) [data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] > * { opacity: 0; pointer-events: none; transition: none; }
html[data-ld="l"] [data-testid="stMainBlockContainer"] > [data-testid="stVerticalBlock"] > [data-testid="stLayoutWrapper"]:has(> .st-key-topbar) { opacity: 1; pointer-events: auto; }
html[data-ld="s"] .stApp::before, html[data-ld="s"] .stApp::after { visibility: hidden; }
html[data-ld="v"] [data-testid="stPopover"] { opacity: .33; transition: opacity 1s ease-in .5s; }
.st-key-auth_sild { display: none !important; }
.nhl-ld { display: none; position: fixed; inset: 0; z-index: 999; place-items: center; pointer-events: none; opacity: 0; animation: nhlLdN var(--ldt, .18s) ease-out var(--ldd, 0s) forwards;
  --ldf: drop-shadow(1.5px 0 0 #03083c) drop-shadow(-1.5px 0 0 #03083c) drop-shadow(0 1.5px 0 #03083c) drop-shadow(0 -1.5px 0 #03083c) drop-shadow(0 0 12px rgba(34,211,238,.4)); }
html.gaiss .nhl-ld { --ldf: drop-shadow(1.5px 0 0 #0b1f4a) drop-shadow(-1.5px 0 0 #0b1f4a) drop-shadow(0 1.5px 0 #0b1f4a) drop-shadow(0 -1.5px 0 #0b1f4a) drop-shadow(0 6px 14px rgba(11,31,74,.22)); }
html[data-ld] .nhl-ld { display: grid; } html[data-ld="l"] .nhl-ld { --ldd: 1s; --ldt: .35s; } html[data-ld="v"] .nhl-ld { --ldd: 1.2s; --ldt: .35s; --ldz: 68px; }
@keyframes nhlLdN { to { opacity: 1; } } @keyframes nhlGr { to { transform: rotate(360deg); } }
html[data-ld="v"] .st-key-fan_liga_atj button:focus [data-testid="stIconMaterial"] { animation: nhlGr .8s linear infinite; }
.nhl-ld .fn { position: absolute; opacity: 0; font: 16px Inter, sans-serif; } .nhl-ld .fn.pj { font-family: 'Plus Jakarta Sans', sans-serif; }
.nhl-ld .st{font-size:var(--ldz,92px);width:1em;height:1em;perspective:5.2em;filter:var(--ldf)}
.nhl-ld .cn{position:relative;width:1em;height:1em;transform-style:preserve-3d;animation:nhlRipa 2.6s linear var(--ldd,0s) infinite}
.nhl-ld .cn>span{position:absolute;inset:0;border-radius:50%;background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3ClinearGradient id='g' x1='0' y1='0' x2='1' y2='1'%3E%3Cstop stop-color='%23b9f6ff'/%3E%3Cstop offset='.5' stop-color='%2367e8f9'/%3E%3Cstop offset='1' stop-color='%2338cfe8'/%3E%3C/linearGradient%3E%3Ccircle cx='50' cy='50' r='50' fill='%23e6fdff'/%3E%3Ccircle cx='50' cy='50' r='47' fill='url(%23g)'/%3E%3Cpolygon points='27.6,20.0 72.4,20.0 72.4,33.2 46.9,33.2 61.2,47.6 61.2,52.4 46.4,66.8 73.0,66.8 73.0,80.0 26.0,80.0 26.0,67.4 45.4,50.0 27.6,33.2' fill='%2304123d'/%3E%3C/svg%3E") center/100% 100%;transform:translateZ(.1225em)}
.nhl-ld .cn>.p{transform:rotateY(180deg) translateZ(.1225em)}
.nhl-ld .cn>b{position:absolute;left:50%;top:50%;width:.1448em;height:.249em;margin:-.1245em 0 0 -.0724em;transform:rotate(var(--r)) translateY(-.4965em) rotateX(90deg);background:linear-gradient(var(--g),var(--g)),linear-gradient(#17b3d0 0 33%,#0b6f8c 33% 67%,#17b3d0 67%)}
@keyframes nhlRipa{0%{transform:translateY(0) rotateX(59.3deg) rotateY(0deg)}5%{transform:translateY(0) rotateX(59.3deg) rotateY(0deg)}
7.5%{transform:translateY(0) rotateX(59.2deg) rotateY(.4deg)}10%{transform:translateY(-.007em) rotateX(57deg) rotateY(7.3deg)}
12.5%{transform:translateY(-.022em) rotateX(52.2deg) rotateY(19.6deg)}15%{transform:translateY(-.043em) rotateX(45.4deg) rotateY(36.9deg)}
17.5%{transform:translateY(-.068em) rotateX(37.6deg) rotateY(59.1deg)}20%{transform:translateY(-.095em) rotateX(29.4deg) rotateY(86.1deg)}
22.5%{transform:translateY(-.123em) rotateX(21.5deg) rotateY(118deg)}25%{transform:translateY(-.149em) rotateX(14.6deg) rotateY(154.7deg)}
27.5%{transform:translateY(-.172em) rotateX(9.6deg) rotateY(196.2deg)}30%{transform:translateY(-.189em) rotateX(7.1deg) rotateY(242.1deg)}
32.5%{transform:translateY(-.199em) rotateX(7deg) rotateY(292deg)}35%{transform:translateY(-.2em) rotateX(7deg) rotateY(345.5deg)}
37.5%{transform:translateY(-.2em) rotateX(7deg) rotateY(401.7deg)}40%{transform:translateY(-.2em) rotateX(7deg) rotateY(460deg)}
42.5%{transform:translateY(-.2em) rotateX(7deg) rotateY(519.4deg)}45%{transform:translateY(-.2em) rotateX(7deg) rotateY(579deg)}
47.5%{transform:translateY(-.2em) rotateX(7deg) rotateY(637.7deg)}50%{transform:translateY(-.2em) rotateX(7deg) rotateY(694.8deg)}
52.5%{transform:translateY(-.2em) rotateX(7deg) rotateY(749.3deg)}55%{transform:translateY(-.197em) rotateX(7.1deg) rotateY(800.4deg)}
57.5%{transform:translateY(-.188em) rotateX(8.4deg) rotateY(847.7deg)}60%{transform:translateY(-.174em) rotateX(11.3deg) rotateY(890.7deg)}
62.5%{transform:translateY(-.155em) rotateX(15.5deg) rotateY(929deg)}65%{transform:translateY(-.134em) rotateX(20.7deg) rotateY(962.7deg)}
67.5%{transform:translateY(-.111em) rotateX(26.5deg) rotateY(991.6deg)}70%{transform:translateY(-.087em) rotateX(32.7deg) rotateY(1015.9deg)}
72.5%{transform:translateY(-.064em) rotateX(38.8deg) rotateY(1035.8deg)}75%{transform:translateY(-.043em) rotateX(44.7deg) rotateY(1051.6deg)}
77.5%{transform:translateY(-.025em) rotateX(50deg) rotateY(1063.6deg)}80%{transform:translateY(-.011em) rotateX(54.4deg) rotateY(1072deg)}
82.5%{transform:translateY(-.002em) rotateX(57.5deg) rotateY(1077.3deg)}85%{transform:translateY(0) rotateX(59.1deg) rotateY(1079.8deg)}
87.5%{transform:translateY(.006em) rotateX(62deg) rotateY(1080deg)}90%{transform:translateY(.001em) rotateX(59.8deg) rotateY(1080deg)}
92.5%{transform:translateY(-.001em) rotateX(58.9deg) rotateY(1080deg)}95%{transform:translateY(0) rotateX(59.3deg) rotateY(1080deg)}
100%{transform:translateY(0) rotateX(59.3deg) rotateY(1080deg)}}
@media (prefers-reduced-motion: reduce) { .nhl-ld .cn { animation-duration: 9s !important; } }
"""
IELADES_SKRIPTS = """
(function () {
  var w = window, d = document, h = d.documentElement, vecs = w.__nhlLd, bija = false, atkl = false, atsl = '', t0 = 0, tm = null, zinots = false, areja = false;
  if (vecs) { bija = vecs.bija(); vecs.beigt(); }
  try { if (w.localStorage.getItem('nhl_motivs') === 'gaiss') h.classList.add('gaiss'); } catch (e) {}
  // atvērta no telefona ikonas (nhl-ikona, cita vietne): ārējai lapai pasaka, ka lietotne ielādējas un kad saturs ir redzams – tad tā noņem savu ielādes ekrānu
  try { areja = w.top !== w && !w.top.document; } catch (e) { areja = true; }
  function zina(v) { if (areja) try { w.top.postMessage({ nhl: v }, '*'); } catch (e) {} }
  function liec(s) {
    if (s ? h.getAttribute('data-ld') !== s : h.hasAttribute('data-ld')) { if (s) h.setAttribute('data-ld', s); else h.removeAttribute('data-ld'); }
    if (!s && !zinots) { zinots = true; zina('gatavs'); }
  }
  function sk() {
    var z = d.querySelector('.lp-z'), k = z ? z.getAttribute('data-z') : '', a = d.querySelector('.stApp'), iet = !a || a.getAttribute('data-test-script-state') !== 'notRunning', css, vel, zk, lim;
    clearTimeout(tm);
    if (k === 'v') { liec('v'); return; }
    if (k === 'g' && atkl) { liec(''); return; }
    if (k !== 'g') atkl = false;
    if (!k && d.querySelector('.login-dekors')) { liec(''); return; }                                  // pieteikšanās lapa
    css = !!d.querySelector('.lp-css'); vel = k === 'g' && !!d.querySelector('.bp-vieta:not(.gat), .mn-vieta:not(.gat), .gd-vieta:not(.gat)');
    if (k === 'g' && css && !vel) { atkl = bija = true; liec(''); return; }
    zk = [k, iet, css, vel].join(); if (zk !== atsl) { atsl = zk; t0 = Date.now(); }
    lim = k === 'w' ? 4000 : k === 'p' ? 2500 : k === 'g' ? (css ? 4000 : 1500) : !iet ? 1500 : 15000;      // ms: ilgāk negaida – parāda to, kas ir
    if (Date.now() - t0 >= lim) { liec(iet && k !== 'g' ? 'v' : ''); return; }
    liec(bija ? 'l' : 's'); tm = setTimeout(sk, lim - (Date.now() - t0) + 20);
  }
  var mo = new MutationObserver(sk);
  mo.observe(d.body, { childList: true, subtree: true, attributes: true, attributeFilter: ['data-z', 'data-test-script-state', 'class'] });
  w.__nhlLd = { bija: function () { return bija; }, beigt: function () { mo.disconnect(); clearTimeout(tm); } };
  zina('dzivs'); sk();
})();
"""
# Rāda ar st.html (nevis st.markdown): pārlūkam tam vajag daudz mazāk programmas, tāpēc ripa parādās ātrāk. Fonti sāk ielādēties jau kopā ar ripu
# (neredzamais teksts .fn), lai saturs uzreiz parādītos īstajos burtos (tāpēc kodols/stils.py tos otrreiz vairs neprasa).
IELADES_HTML = ("<style>@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap');</style>"
                f'<style>{IELADES_CSS}</style><div class="nhl-ld" role="status" aria-label="Loading">'
                + "".join(f'<span class="fn{k_}" style="font-weight:{w_}" aria-hidden="true">Ice</span>' for k_, w_ in (("", 400), ("", 500), ("", 600), (" pj", 500), (" pj", 600), (" pj", 700), (" pj", 800)))
                + '<div class="st"><div class="cn"><span></span><span class="p"></span>'
                + "".join(f'<b style="--r:{15 * k_}deg;--g:rgba({"255,255,255" if g_ > 0 else "0,20,60"},{abs(g_) * (.2 if g_ > 0 else .26):.2f})"></b>'      # gaisma no augšas kreisās
                          for k_, g_ in ((k_, float(np.cos(np.radians(15 * k_ + 48)))) for k_ in range(24))) + '</div></div></div>'
                f'<script>{IELADES_SKRIPTS}</script>')


def ielades_zime(z):
    return f'<span class="lp-z" data-z="{z}"></span>'


def _aizturet_lapu():
    """(v1.1.180) Tās pašas lapas pārrēķinā (filtrs, poga) lapas elementus aiztur un nosūta reizē, kad lapa gatava: vecais saturs nomainās pret jauno vienā
    mirklī, un tieši tad pazūd ripa. Klikšķis pa vidu rēķinu pārtrauc tāpat kā līdz šim. Atgriež nosūtīšanas funkciju (pirms – ko nosūtīt pirms satura);
    None – ja Streamlit iekšiene ir mainījusies (tad elementi parādās pa vienam, kā agrāk)."""
    try:
        from streamlit.runtime.scriptrunner import get_script_run_ctx
        ctx = get_script_run_ctx()
        sutit = ctx._enqueue
        parbaudit = sutit.__self__._maybe_handle_execution_control_request         # vai lietotājs pa to laiku nav nospiedis ko citu
    except Exception:
        return None
    rinda = []

    def krat(zina):
        parbaudit()
        if len(zina.metadata.delta_path):                  # elementi ar vietu lapā; arī "ref_hash" – atsauce uz elementu, kas pārlūkā jau ir (secība jāsaglabā!)
            rinda.append(zina)
        else:
            sutit(zina)

    def izsutit(pirms=None):
        ctx._enqueue = sutit
        if pirms:
            pirms()
        for z_ in rinda:
            sutit(z_)
    ctx._enqueue = krat
    return izsutit


def lapas_kluda(ex, url):
    """(v1.1.162) Lapa nokrita: lietotājam – saprotama ziņa un poga (nevis koda fragments), admin – arī kļūdas teksts; pilns izsekojums – žurnālā."""
    import sys
    import traceback
    tb = "".join(traceback.format_exception(type(ex), ex, ex.__traceback__))
    print(f"LAPAS KĻŪDA /{url or ''}: {tb}", file=sys.stderr, flush=True)
    st.markdown('<div class="lapas-kl" role="alert" style="max-width:640px;margin:18px 0 10px;padding:18px 20px;border-radius:16px;border:1px solid var(--d-b);'
                'background:var(--d-kart);color:var(--d-t)"><b style="font-size:17px">This page hit a problem</b>'
                '<div style="margin-top:6px;font-size:14px;line-height:1.5;color:var(--d-m)">Try again in a moment – the data may be updating right now. '
                'The other pages still work.</div></div>', unsafe_allow_html=True)
    st.button("Try again", key="lapas_kl_velreiz", type="primary")
    if ir_funkcija("tirgus"):                                   # admin
        with st.expander(f"Error details (admin) · {type(ex).__name__}"):
            st.code(tb[-4000:], language=None)


def _lazy(funkcijas_nosaukums, sadala=None, url=None):
    """Lapas funkcija tiek atrasta pēc nosaukuma izpildes brīdī (funkcijas ir definētas citos failos; izpildās tikai pēc pieteikšanās).
    Kopš v1.1.75 pirms lapas – piekļuves pārbaude (kodols/sadalas.py: ir_piekluve); ja plāns sadaļu neiekļauj – abonementa_lapa()."""
    def _izsaukt():
        globals()["_TABULU_SKAITS"][0] = 0                # tabulu numerācija katrā lapas izpildē sākas no jauna (stabilas kārtošanas atslēgas)
        globals()["_TB_KONT"][0] = 0
        ta_pati = st.session_state.get("_ld_lapa") == url         # (v1.1.180) šī lapa jau ir ekrānā → tikai pārrēķins
        st.session_state["_ld_lapa"] = url if ta_pati else None        # ātri klikšķi: arī pārtraukta izpilde nepadara to par "jaunu"
        st.session_state["_ld_gaida"] = False
        zime = st.html(ielades_zime("v" if ta_pati else "j"))          # (v1.1.182) uzreiz ar zīmi, nevis caur st.empty(): citādi tā uz 20–130 ms pazuda un saturs iemirgojās
        izsutit = _aizturet_lapu() if ta_pati else None
        gatava = True
        try:
            if not ir_piekluve(sadala, url):
                abonementa_lapa(sadala)
            elif url in PRO_LAPAS and not ir_funkcija("pro"):     # (v1.1.89) Pro lapas free plānā
                pro_lapa(url)
            else:
                try:
                    globals()[funkcijas_nosaukums]()
                finally:
                    st.session_state["_lapa_iepr"] = url           # (v1.1.102) iepriekšējā lapa (Fantasy card atiestatās, ienākot no citas)
        except Exception as ex:                                # (v1.1.162) st.stop() / st.rerun() nav Exception – tie iet cauri kā līdz šim
            lapas_kluda(ex, url)
        except BaseException as ex:                            # st.rerun() / pāreja uz citu lapu: ripa paliek, kamēr nākamā izpilde pabeigs
            gatava = type(ex).__name__ != "RerunException"
            raise
        finally:
            gaida = gatava and not ta_pati and st.session_state.get("_ld_gaida") and not st.session_state.get("_ld_gaidits")
            if gaida:
                st.session_state["_ld_gaidits"] = True             # gaida tikai vienreiz sesijā
            st.session_state["_ld_lapa"] = url if (gatava or ta_pati) and not gaida else None
            def beigas():
                zime.html(ielades_zime("p" if gaida else "g"))
            if izsutit:                                        # (v1.1.182) zīme pirms satura: lielā lapā ripa vēl 0,1–0,2 s stāvēja virs jau jaunā satura
                izsutit(beigas if gatava else None)
            elif gatava:
                beigas()
    _izsaukt.__name__ = funkcijas_nosaukums
    return _izsaukt


LAPU_LV = {}                 # lapas url_path → latviskais lapas nosaukums (loģikai; redzamais nosaukums ir tulkots)
LAPU_SADALA = {}             # lapas url_path → sadaļa ("statistics" / "predictions" / "fantasy"; pamatlapai None)
LAPA_PEC_URL = {}            # (v1.1.86) paredzētā adrese (piem. "fantasy") → st.Page; noklusējuma lapai url_path ir "", tāpēc meklē šeit
# (v1.1.86) VPS režīms: ja lietotnē ieslēgta tikai viena sadaļa (NHL_SADALAS="fantasy", baseUrlPath=/fantasy), tās sākuma lapa ir
# noklusējuma lapa (/fantasy/), bet pamatlapa ar kartītēm – /fantasy/home (vai pāradresē uz NHL_SAKUMS_ADRESE, piem. "/").
VIENA_SADALA = AKTIVAS_SADALAS[0] if len(AKTIVAS_SADALAS) == 1 else None


def _lapa(rec, noklusejuma, sadala=None):
    f, nos, url, ikona = rec
    p = st.Page(_lazy(f, sadala, url), title=T(nos), icon=f":material/{ikona}:", url_path=url, default=noklusejuma)
    LAPA_PEC_URL[url] = p
    LAPU_LV[p.url_path] = nos                    # noklusējuma lapai p.url_path == ""
    LAPU_SADALA[p.url_path] = sadala
    return p


def lapa_pec_url(url):
    """st.Page pēc paredzētās adreses ("fantasy", "waivers" …) – darbojas arī tad, ja tā ir noklusējuma lapa."""
    return LAPA_PEC_URL.get(url)


def lapas_sadala(lapa):
    """Sadaļa, kurai pieder st.Page (pamatlapai – None)."""
    return LAPU_SADALA.get(getattr(lapa, "url_path", ""))


STATS_IR = "statistics" in AKTIVAS_SADALAS


STRUKTURA, _pirma = [], True            # [(tips, nosaukums, [(ieraksts, st.Page), ...]), ...]
ZIMOLA_LAPA = None
for _ier in (NAV if STATS_IR else []):                   # statistikas lapas – tikai, ja sadaļa ieslēgta
    if "zimols" in _ier:                                  # lapa zem zīmola (nav sākumlapa)
        ZIMOLA_LAPA = _lapa(_ier["zimols"], False, "statistics")
        continue
    _recs = _ier["lapas"] if "grupa" in _ier else [_ier["lapa"]]
    _lapas = []
    for _rec in _recs:
        _lapas.append((_rec, _lapa(_rec, False, "statistics")))
        _pirma = False
    STRUKTURA.append(("grupa", _ier["grupa"], _lapas) if "grupa" in _ier else ("lapa", _recs[0][1], _lapas))
# kopš v1.1.73: pamatlapa "/" (pieteikšanās → sadaļu kartītes); kopš v1.1.75 katrai sadaļai sava sākuma lapa: /statistics, /predictions, /fantasy
SAKUMS = _lapa(("lapa_sakums", "Home", "home", "home"), VIENA_SADALA is None)
PRICING_LAPA = _lapa(("lapa_pricing", "Pricing", "pricing", "sell"), False)          # (v1.1.94) Free pret Pro – redz visi pieteikušies
LAPA_STATS = (_lapa(("lapa_statistika_sakums", "Statistics", "statistics", "query_stats"), VIENA_SADALA == "statistics", "statistics")
              if STATS_IR else None)
LAPA_KARSTIE = STRUKTURA[0][2][0][1] if STRUKTURA else None          # statistikas joslas pirmā lapa – Hot players
PROGNOZES_LAPA = (_lapa(("lapa_prognozes", "Prognozes", "predictions", "insights"), VIENA_SADALA == "predictions", "predictions")
                  if "predictions" in AKTIVAS_SADALAS else None)
FANTASY_LAPA = (_lapa(("lapa_fantasy", "Fantasy", "fantasy", "emoji_events"), VIENA_SADALA == "fantasy", "fantasy")
                if "fantasy" in AKTIVAS_SADALAS else None)
SADALU_LAPAS = {"statistics": LAPA_STATS, "predictions": PROGNOZES_LAPA, "fantasy": FANTASY_LAPA}   # sadaļa → sākuma lapa (None = izslēgta)
# FANTASY sadaļas josla (kopš v1.1.78). Pirmais ieraksts – sadaļas sākums /fantasy (Overview = FANTASY_LAPA).
# Adreses vienā līmenī (Streamlit), bez "fantasy-" priekšā, lai uz VPS (baseUrlPath=/fantasy) būtu /fantasy/pickups utt.
NAV_FANTASY = [
    {"grupa": "My team", "lapas": [                                                   # kopš v1.1.79
        ("lapa_fan_komanda", "Roster optimizer", "my-team", "groups"),
        ("lapa_fan_karte", "Fantasy card", "fantasy-card", "badge"),
    ]},
    {"lapa": ("lapa_fan_pickups", "Pickups", "pickups", "person_add")},                                # (v1.1.169) agrāk Waiver wire, Streamers, Goalie streams
    {"grupa": "Trade", "lapas": [                                                     # kopš v1.1.80 – izvēlne
        ("lapa_fan_maina", "Trade analyzer", "trade-analyzer", "compare_arrows"),
        ("lapa_fan_tirgus", "Buy low · Sell high", "trade-targets", "swap_vert"),
    ]},
    {"lapa": ("lapa_fan_grafiks", "Schedule", "weekly-schedule", "calendar_month")},
    {"lapa": ("lapa_fan_celvedis", "Fantasy guide", "fantasy-guide", "menu_book")},                  # pamācība (v1.1.170; agrāk How to start /getting-started)
]
STRUKTURA_FANTASY = []
if FANTASY_LAPA is not None:
    STRUKTURA_FANTASY.append(("lapa", "Overview", [(("lapa_fantasy", "Overview", "fantasy", "dashboard"), FANTASY_LAPA)]))
    for _ier in NAV_FANTASY:
        _recs = _ier["lapas"] if "grupa" in _ier else [_ier["lapa"]]
        _lapas = [(_rec, _lapa(_rec, False, "fantasy")) for _rec in _recs]
        STRUKTURA_FANTASY.append(("grupa", _ier["grupa"], _lapas) if "grupa" in _ier else ("lapa", _recs[0][1], _lapas))
SADALU_STRUKTURA = {"statistics": STRUKTURA, "fantasy": STRUKTURA_FANTASY}     # sadaļas ar savu joslu (izvēlnēm)
VISAS_LAPAS = ([SAKUMS, PRICING_LAPA] + [p for _, _, saraksts in STRUKTURA for _, p in saraksts] + ([ZIMOLA_LAPA] if ZIMOLA_LAPA else [])
               + [p for p in SADALU_LAPAS.values() if p is not None]
               + [p for _, _, saraksts in STRUKTURA_FANTASY[1:] for _, p in saraksts])          # [0] = sākumlapa
# profilu lapas (kopš v1.1.67) – nav izvēlnē; atveras no meklētāja un tabulām: /player?id=8478402, /referee?n=Wes McCauley
PROFILS_SP = _lapa(("lapa_profils", "Player", "player", "person"), False, "statistics") if STATS_IR else None
PROFILS_TS = _lapa(("lapa_tiesnesis_profils", "Referee", "referee", "sports"), False, "statistics") if STATS_IR else None
_PROFILI = [p for p in (PROFILS_SP, PROFILS_TS) if p is not None]
# (v1.1.169) vecās Fantasy adreses – nav izvēlnē, pāradresē uz Pickups (saglabātās grāmatzīmes turpina strādāt)
_PROFILI += [_lapa(("lapa_fan_uz_pickups", "Pickups", u_, "person_add"), False, "fantasy") for u_ in (("waivers", "streamers", "goalie-streams") if FANTASY_LAPA is not None else ())]
_PROFILI += [_lapa(("lapa_fan_uz_celvedi", "Fantasy guide", "getting-started", "menu_book"), False, "fantasy")] if FANTASY_LAPA is not None else []      # (v1.1.170) vecā adrese → /fantasy-guide



# Navigācija tiek reģistrēta PIRMS paroles pārbaudes: tad adrese (piem., /rezultati?spele=...) tiek saglabāta arī tad, ja vispirms jāievada parole
if NAV_REZIMS == "pielagots":
    lapas = st.navigation(VISAS_LAPAS + _PROFILI, position="hidden")
else:
    lapas = st.navigation({**({"NHL stats": [ZIMOLA_LAPA]} if ZIMOLA_LAPA else {}), **{n: [p for _, p in s] for t, n, s in STRUKTURA}, "Profiles": _PROFILI, "Sections": [SAKUMS] + [p for p in SADALU_LAPAS.values() if p is not None]}, position="top")

try:
    st.html(IELADES_HTML, unsafe_allow_javascript=True)      # (v1.1.180) ielādes ripa – vienmēr pirmais elements un vienmēr tāds pats (citādi animācija sāktos no jauna)
except TypeError:                                            # vecāks Streamlit bez skripta atbalsta: ielādes ripas nav, viss pārējais strādā
    st.html(IELADES_HTML)
if st.session_state.get("_ld_url") != lapas.url_path:        # atvērta cita lapa: pārlūks iepriekšējās saturu jau ir izmetis → tā nav "tā pati lapa"
    st.session_state["_ld_url"], st.session_state["_ld_lapa"] = lapas.url_path, None

if not check_password():
    st.stop()

if st.session_state.get("_auth_zetons"):
    try:
        with st.container(key="auth_krat"):
            _auth_komponents()(rakstit=st.session_state["_auth_zetons"], key="nhl_auth_rakstit", default=None)
    except Exception:
        pass
