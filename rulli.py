"""
Komandu izvēle ar vertikāliem rullīšiem (kā datorspēlē NHL): abās pusēs ritinās komandu logotipi, pa vidu ir uzraksts "VS".
Izvēlēta ir tā komanda, kuras logotips ir vidū (lielākais, bez rāmjiem). Ritina ar peles ritenīti, ar pirkstu vai velkot ar peli; klikšķis uz
blakus logotipa to ieritina vidū; bultiņas augšup/lejup maina izvēli ar tastatūru.

Tas ir Streamlit pielāgots komponents, rakstīts kā vienkāršs HTML/JS (bez būvēšanas). HTML tiek ierakstīts pagaidu mapē izpildes laikā,
tāpēc papildu failu augšupielādēt nav jāpiegādā: pietiek ar šo moduli.
"""
import hashlib
import os
import tempfile

import streamlit.components.v1 as components

_HTML = r"""<!doctype html>
<html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
/* Viens kopīgs pulsa "pulkstenis" visam komponentam: --wave mainās uz :root, tāpēc abi logo pulsē tieši vienā fāzē.
   Katram logo ir tikai amplitūda --amp (0 = nepulsē, 1 = pulsē), kas ieslēdzas/izslēdzas pakāpeniski, tāpēc pulsācija sākas bez lēciena. */
@property --wave { syntax: '<number>'; inherits: true; initial-value: 0; }
@property --amp { syntax: '<number>'; inherits: true; initial-value: 0; }
@property --k { syntax: '<number>'; inherits: true; initial-value: 0; }
:root { --item: 120px; --pulse: 5.2s; animation: vilnis var(--pulse) ease-in-out infinite; }
@keyframes vilnis { 0%, 100% { --wave: 0; } 50% { --wave: 1; } }
* { box-sizing: border-box; margin: 0; padding: 0; }
html, body { background: transparent; font-family: Inter, system-ui, -apple-system, 'Segoe UI', sans-serif; overflow: hidden; color: #31333f; -webkit-user-select: none; user-select: none; }
.stage { display: flex; align-items: flex-start; justify-content: center; gap: clamp(8px, 3%, 30px); padding: 6px 4px 8px; }
.col { display: flex; flex-direction: column; align-items: center; gap: 8px; width: clamp(110px, 36%, 200px); }       /* platums kā agrākajai kastei (max 200 px) */
/* rullītis: bez rāmjiem un kastēm, tikai logotipi; izvēlētā logo platums = kolonnas platums */
.reel-box { position: relative; width: 100%; height: calc(var(--item) * 3); overflow: hidden; }
.reel { position: absolute; inset: 0; overflow-y: scroll; overflow-x: hidden; scroll-snap-type: y mandatory; scrollbar-width: none; -ms-overflow-style: none;
  overscroll-behavior: contain; touch-action: pan-y; cursor: grab; outline: none; }
.reel::-webkit-scrollbar { display: none; }
.reel.drag { cursor: grabbing; scroll-snap-type: none; }
.sp { height: var(--item); flex: none; }
.it { position: relative; height: var(--item); scroll-snap-align: center; scroll-snap-stop: always; }
/* .lg tiek mērogots ritināšanas laikā; img iekšpusē saņem blur un pulsāciju tikai tad, kad rullītis ir apstājies (.settled) */
.lg { position: absolute; left: 0; top: 50%; width: 100%; height: var(--logo); margin-top: calc(var(--logo) / -2); will-change: transform; transform-origin: 50% 50%; pointer-events: none; }
/* blur: --b = stiprums pēc attāluma līdz centram (jo tuvāk izvēlētajam, jo stiprāk), --k = 0..1 cik "apstājies" rullītis (ātri griežoties 0, apstājoties 1) */
.lg img { width: 100%; height: 100%; object-fit: contain; display: block; -webkit-user-drag: none;
  filter: blur(calc(var(--b, 0px) * var(--k))); transform: scale(calc(1 - .07 * var(--wave) * var(--amp))); transition: --amp .6s ease; }
.reel.settled .it.sel img { --amp: 1; }          /* pulsē tikai izvēlētais, kad rullītis ir pilnībā apstājies */
/* tumšajā motīvā (klasi "tumss" pieliek galvenās lapas skripts): ap logo viegla gaiša kontūra, lai tumšie logo būtu saskatāmi */
html.tumss .lg img { filter: blur(calc(var(--b, 0px) * var(--k))) drop-shadow(0 0 1px rgba(255,255,255,.55)) drop-shadow(0 0 3px rgba(255,255,255,.18)); }
@media (prefers-reduced-motion: reduce) { :root { animation: none; } }
.name { min-height: 2rem; max-width: 100%; text-align: center; font-weight: 700; font-size: .78rem; letter-spacing: .14em; text-transform: uppercase; opacity: .6; display: flex; align-items: center; justify-content: center; }
.vsbox { height: calc(var(--item) * 3); display: flex; align-items: center; }
.vs { font-family: 'Plus Jakarta Sans', Inter, system-ui, sans-serif; font-weight: 800; font-size: clamp(1.5rem, 6vw, 2.2rem); letter-spacing: .04em; opacity: .55; }
</style></head>
<body>
<div class="stage">
  <div class="col"><div class="reel-box"><div class="reel" id="ra" tabindex="0"></div></div><div class="name" id="na">Mājas</div></div>
  <div class="vsbox"><div class="vs">VS</div></div>
  <div class="col"><div class="reel-box"><div class="reel" id="rb" tabindex="0"></div></div><div class="name" id="nb">Viesi</div></div>
</div>
<script>
(function () {
  var COPIES = 7, MID = 3, STOP_MS = 140, SETTLE_MS = 700, ITEM = 120, LOGO = 120, teams = [], N = 0, reels = {}, lastSent = '', lastArgs = '', built = false, spinning = 0, lastH = 0;
  function send(type, data) { window.parent.postMessage(Object.assign({ isStreamlitMessage: true, type: type }, data), '*'); }
  function clamp(v, lo, hi) { return Math.max(lo, Math.min(hi, v)); }
  function frame() {
    var h = Math.ceil(document.querySelector('.stage').getBoundingClientRect().height) + 2;
    if (h !== lastH) { lastH = h; send('streamlit:setFrameHeight', { height: h }); }
  }
  function sizes() {                       // izvēlētā logo platums = kolonnas platums; rindas solis mazāks, lai kaimiņi (mazāki) neaizsegtu
    var w = reels.a.parentNode.getBoundingClientRect().width || 140;
    LOGO = Math.round(w); ITEM = Math.round(w * 0.78);
    document.documentElement.style.setProperty('--logo', LOGO + 'px');
    document.documentElement.style.setProperty('--item', ITEM + 'px');
  }
  function build(el, list) {               // katram rullītim savs saraksts: visas komandas, izņemot otrā rullītī izvēlēto
    el._list = list; el._n = list.length;
    el.innerHTML = '';
    var sp = function () { var d = document.createElement('div'); d.className = 'sp'; return d; };
    el.appendChild(sp());
    for (var c = 0; c < COPIES; c++) {
      list.forEach(function (t, i) {
        var it = document.createElement('div'); it.className = 'it'; it.dataset.g = c * el._n + i;
        var lg = document.createElement('div'); lg.className = 'lg';
        var img = document.createElement('img'); img.src = t.logo; img.alt = t.kods; img.draggable = false;
        lg.appendChild(img); it.appendChild(lg); el.appendChild(it);
      });
    }
    el.appendChild(sp());
  }
  function gidx(el) { return clamp(Math.round(el.scrollTop / ITEM), 0, COPIES * el._n - 1); }
  function team(el) { return el._list[gidx(el) % el._n]; }
  function otrs(el) { return el === reels.a ? reels.b : reels.a; }
  function bez(kods) { return teams.filter(function (t) { return t.kods !== kods; }); }
  function iezimet(el) {                   // izvēlētais vienums un tā kaimiņu izskats pēc pašreizējās pozīcijas
    var g = gidx(el), items = el.querySelectorAll('.it');
    for (var i = Math.max(0, g - 7); i < Math.min(items.length, g + 8); i++) items[i].classList.toggle('sel', i === g);
    paint(el);
  }
  // Kad viens rullītis apstājas uz komandas, otrā rullītī šī komanda vairs nav redzama (otru pārbūvē, saglabājot tā izvēli).
  // Ja otrs rullītis tobrīd kustas, pārbūve notiek, kad tas apstājas (tad tas pārbūvē šo).
  function sinhronizet(el) {
    var o = otrs(el); if (!o || !o._list) return;
    var izv = team(el).kods;
    if (o._list.length === N - 1 && !o._list.some(function (t) { return t.kods === izv; })) return;     // jau sakārtots
    if (o._kustas || o.classList.contains('drag')) return;
    var cur = team(o).kods;
    if (cur === izv) { var j = teams.findIndex(function (t) { return t.kods === izv; }); cur = teams[(j + 1) % N].kods; }   // drošībai
    var list = bez(izv), ti = list.findIndex(function (t) { return t.kods === cur; });
    o._skip = 1; o.style.scrollSnapType = 'none';
    build(o, list);
    o.scrollTop = (MID * o._n + Math.max(0, ti)) * ITEM; o.style.scrollSnapType = '';
    iezimet(o); setK(o, 1, 0); o.classList.add('settled');
  }
  function paint(el) {                     // mērogs, caurspīdīgums un blur stiprums (--b) pēc attāluma līdz centram
    var c = el.scrollTop / ITEM, items = el.querySelectorAll('.it');
    for (var i = Math.max(0, Math.floor(c) - 3); i < Math.min(items.length, Math.ceil(c) + 4); i++) {
      var d = Math.abs(i - c), it = items[i], lg = it.firstChild;
      lg.style.transform = 'scale(' + Math.max(.5, 1 - d * .32).toFixed(3) + ')';
      lg.style.opacity = Math.max(.35, 1 - d * .42).toFixed(3);
      var b = d < 1 ? d * 3.5 : 0.8 + 2.7 * Math.max(0, 1 - (d - 1) / 6);            // centrā 0, blakus esošajiem stiprākais
      it.style.setProperty('--b', b.toFixed(2) + 'px');
    }
  }
  function labels() {}                     // zem rullīšiem ir pastāvīgi apzīmējumi "Mājas" un "Viesi"
  function emit() {
    var v = { a: team(reels.a).kods, b: team(reels.b).kods }, s = JSON.stringify(v);
    if (s !== lastSent) { lastSent = s; send('streamlit:setComponentValue', { value: v, dataType: 'json' }); }
  }
  function setK(el, k, ms) { el.style.transition = '--k ' + ms + 'ms ' + (ms > 300 ? 'ease-out' : 'linear'); el.style.setProperty('--k', k.toFixed(3)); }
  function unsettle(el) { el.classList.remove('settled'); clearTimeout(el._t2); }
  // 1) ritināšana: blur ir vājš, un tas pieaug, rullītim palēninoties (atkarīgs no ātruma)
  // 2) apstājies (STOP_MS bez kustības): pārliek uz vidējo kopiju, blur pakāpeniski pieaug līdz pilnam SETTLE_MS laikā
  // 3) pēc tam komanda ir izvēlēta: izvēlētais logo sāk pulsēt (kopējā fāzē ar otru rullīti), vērtība tiek nosūtīta Python
  function stopped(el) {
    var n = el._n, g = gidx(el), ti = g % n, mid = MID * n + ti;
    el._kustas = false;
    if (g < n * 1.5 || g > n * (COPIES - 1.5)) { el._skip = 1; el.style.scrollSnapType = 'none'; el.scrollTop = mid * ITEM; el.style.scrollSnapType = ''; g = mid; }
    iezimet(el); setK(el, 1, SETTLE_MS);
    sinhronizet(el);
    clearTimeout(el._t2);
    el._t2 = setTimeout(function () { if (!spinning) { el.classList.add('settled'); emit(); } }, SETTLE_MS);
  }
  function onScroll(el) {
    if (el._skip) { el._skip = 0; paint(el); return; }          // pašu veikta pārlikšana uz vidējo kopiju: nav lietotāja kustība
    var now = performance.now(), dt = now - (el._lt || now), dy = Math.abs(el.scrollTop - (el._ly === undefined ? el.scrollTop : el._ly));
    el._lt = now; el._ly = el.scrollTop;
    var sp = dt > 0 ? dy / dt : 0; el._sp = el._sp === undefined ? sp : el._sp * .7 + sp * .3;
    paint(el); unsettle(el); el._kustas = true;
    setK(el, .55 * (1 - clamp(el._sp / 1.6, 0, 1)), 180);       // ātri griežoties ~0, palēninoties līdz 0.55
    clearTimeout(el._t); el._t = setTimeout(function () { el._sp = 0; stopped(el); }, STOP_MS);
  }
  function goTo(el, g, smooth) { el.scrollTo({ top: clamp(g, 0, COPIES * el._n - 1) * ITEM, behavior: smooth ? 'smooth' : 'auto' }); }

  // sākuma "griešanās": rullītis izripo pilnu apli līdz izvēlētajai komandai
  function spin(el, ti, ms) {
    var b = (MID * el._n + ti) * ITEM, a = b - (el._n + 9) * ITEM, t0 = null;
    el.style.scrollSnapType = 'none'; spinning++; unsettle(el); el._kustas = true; el.scrollTop = a;
    function step(ts) {
      if (t0 === null) t0 = ts;
      var k = clamp((ts - t0) / ms, 0, 1), e = 1 - Math.pow(1 - k, 3);
      el.scrollTop = a + (b - a) * e;
      if (k < 1) { requestAnimationFrame(step); }
      else { el.style.scrollSnapType = ''; el.scrollTop = b; spinning--; clearTimeout(el._t); el._t = setTimeout(function () { el._sp = 0; stopped(el); }, STOP_MS); }
    }
    requestAnimationFrame(step);
  }

  function attach(el) {
    el.addEventListener('scroll', function () { onScroll(el); }, { passive: true });
    el.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowUp' || e.key === 'ArrowDown') {
        e.preventDefault();
        var base = el._tgt === undefined ? gidx(el) : el._tgt;
        el._tgt = clamp(base + (e.key === 'ArrowDown' ? 1 : -1), 0, COPIES * el._n - 1);
        goTo(el, el._tgt, true);
      }
    });
    var y0 = 0, s0 = 0, down = false, moved = 0;
    el.addEventListener('pointerdown', function (e) {
      if (e.pointerType !== 'mouse' || e.button !== 0) return;
      down = true; moved = 0; y0 = e.clientY; s0 = el.scrollTop; el.classList.add('drag'); el.setPointerCapture(e.pointerId);
    });
    el.addEventListener('pointermove', function (e) { if (!down) return; moved = Math.max(moved, Math.abs(e.clientY - y0)); el.scrollTop = s0 - (e.clientY - y0); });
    function up(e) {
      if (!down) return; down = false; el.classList.remove('drag');
      try { el.releasePointerCapture(e.pointerId); } catch (x) {}
      goTo(el, Math.round(el.scrollTop / ITEM), true);
    }
    el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up);
    el.addEventListener('click', function (e) {
      if (moved > 5) return;
      var y = e.clientY - el.getBoundingClientRect().top;
      goTo(el, Math.round((y + el.scrollTop - ITEM * 1.5) / ITEM), true);
    });
  }

  function onRender(args, theme) {
    if (theme && theme.textColor) document.body.style.color = theme.textColor;
    if (args.etiketes) {                    // apzīmējumi zem rullīšiem lietotāja valodā (kopš v1.1.59)
      var na = document.getElementById('na'), nb = document.getElementById('nb');
      if (na && args.etiketes[0]) na.textContent = args.etiketes[0];
      if (nb && args.etiketes[1]) nb.textContent = args.etiketes[1];
    }
    var key = JSON.stringify(args.sakuma || []);
    if (!built) {
      teams = args.komandas || []; N = teams.length;
      reels.a = document.getElementById('ra'); reels.b = document.getElementById('rb');
      var s = (args.sakuma || []).slice();
      if (!s[0] || !teams.some(function (t) { return t.kods === s[0]; })) s[0] = teams[0].kods;
      if (!s[1] || s[1] === s[0] || !teams.some(function (t) { return t.kods === s[1]; })) s[1] = teams.find(function (t) { return t.kods !== s[0]; }).kods;
      sizes(); build(reels.a, bez(s[1])); build(reels.b, bez(s[0])); attach(reels.a); attach(reels.b);
      built = true; frame();
      var ix = function (el, k) { var i = el._list.findIndex(function (t) { return t.kods === k; }); return i < 0 ? 0 : i; };
      setTimeout(function () { sizes(); frame(); spin(reels.a, ix(reels.a, s[0]), 1000); spin(reels.b, ix(reels.b, s[1]), 1250); }, 60);
      lastArgs = key;
    } else if (key !== lastArgs) {              // Python nomainīja sākuma izvēli: pārliek bez griešanās
      lastArgs = key;
      var s2 = args.sakuma || [];
      if (s2[0] && s2[1] && s2[0] !== s2[1]) {
        [reels.a, reels.b].forEach(function (r, n) {
          var list = bez(s2[1 - n]), i = list.findIndex(function (t) { return t.kods === s2[n]; });
          if (i < 0) return;
          r._skip = 1; build(r, list); r.scrollTop = (MID * r._n + i) * ITEM; iezimet(r);
        });
        emit();
      }
    }
  }

  window.addEventListener('message', function (ev) {
    if (ev.data && ev.data.type === 'streamlit:render') { onRender(ev.data.args || {}, ev.data.theme); }
  });
  window.addEventListener('resize', function () {
    if (!built) return;
    var ga = gidx(reels.a), gb = gidx(reels.b); sizes(); reels.a.scrollTop = ga * ITEM; reels.b.scrollTop = gb * ITEM; frame();
  });
  send('streamlit:componentReady', { apiVersion: 1 });
})();
</script></body></html>
"""

_KOMP = None


def _komponents():
    """
    Izveido (vienreiz uz procesu) komponentu. Nosaukums un mape satur HTML satura jaucējkodu: mainoties dizainam, mainās arī adrese,
    tāpēc pārlūks (arī telefonā) nekad nerāda veco kešoto versiju.
    """
    global _KOMP
    if _KOMP is None:
        h = hashlib.md5(_HTML.encode("utf-8")).hexdigest()[:10]
        mape = os.path.join(tempfile.gettempdir(), f"nhl_rulli_{h}")
        os.makedirs(mape, exist_ok=True)
        fails = os.path.join(mape, "index.html")
        if not os.path.exists(fails):
            with open(fails, "w", encoding="utf-8") as f:
                f.write(_HTML)
        _KOMP = components.declare_component(f"nhl_rulli_{h}", path=mape)
    return _KOMP


def izvele(komandas, sakuma, key="rulli", etiketes=None):
    """
    Parāda divus rullīšus. komandas: [{"kods", "nos" (nosaukums), "logo" (adrese)}]; sakuma: (kods_kreisais, kods_labais).
    etiketes: (kreisais, labais) apzīmējums zem rullīšiem (noklusējums "Mājas", "Viesi"; app.py padod tulkotus).
    Atgriež (kreisās komandas kods, labās komandas kods): pašreizējā izvēle (pirms lietotājs ko mainījis, tā ir sākuma izvēle).
    """
    val = _komponents()(komandas=list(komandas), sakuma=list(sakuma), etiketes=list(etiketes or ("Mājas", "Viesi")), key=key,
                        default={"a": sakuma[0], "b": sakuma[1]})
    try:
        return val["a"], val["b"]
    except (TypeError, KeyError):
        return tuple(sakuma)
