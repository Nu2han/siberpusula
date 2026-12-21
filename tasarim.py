"""SiberPusula görsel tasarımı: renkler, yazı tipleri, logo ve hareketli arka plan.

Bu dosya yalnızca görünümü değiştirir; model, sorular ve veritabanı mantığı app.py / core.py / db.py içindedir.
"""
import json

# Logo: kalkan + pusula yıldızı (kuzey ucu kırmızı)
LOGO_SVG = """<svg viewBox="0 0 64 72" width="{w}" height="{h}" role="img" aria-label="SiberPusula logosu">
<path d="M32 4 L55 12.5 Q57 13.3 57 15.5 V35 C57 51 46.5 61.5 33.2 67.6 Q32 68.2 30.8 67.6 C17.5 61.5 7 51 7 35 V15.5 Q7 13.3 9 12.5 Z"
 fill="none" stroke="#14403a" stroke-width="5" stroke-linejoin="round"/>
<circle cx="32" cy="37" r="13.5" fill="none" stroke="#14403a" stroke-width="3.2"/>
<path d="M32 15 L36 33 L32 37 L28 33 Z" fill="#e5484d"/>
<path d="M32 59 L35.2 41 L32 37 L28.8 41 Z M12 37 L28.5 33.6 L32 37 L28.5 40.4 Z M52 37 L35.5 33.6 L32 37 L35.5 40.4 Z" fill="#14403a"/>
</svg>"""


def logo(w=30, h=34):
    return LOGO_SVG.format(w=w, h=h)


CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,400;9..40,500;9..40,600;9..40,700&family=DM+Serif+Display&display=swap');
:root {--ink:#14403a; --red:#e5484d; --sage:#1d6b5a; --muted:#5b6669; --line:#f1cbd4;}

/* Arka plan: degrade gövdede, hareketli katman (#sp-bg) onun üstünde, uygulama en üstte */
html {background: transparent !important;}
body {background: linear-gradient(110deg,#fff3b0 0%,#ffd9cf 45%,#f7a8e6 100%) fixed !important;}
.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"], [data-testid="stHeader"],
[data-testid="stBottom"] > div {background: transparent !important;}
.stApp {color-scheme: light;}
.block-container {max-width: 880px; padding-top: 2.2rem; padding-bottom: 4rem;}

#sp-bg {position: fixed; inset: 0; z-index: -1; pointer-events: none; overflow: hidden; color: #8e7c84;}
#sp-bg canvas {position: absolute; inset: 0; width: 100%; height: 100%;}
#sp-bg .sp-it {position: absolute; will-change: transform;}
#sp-bg .sp-it > svg {width: 100%; height: 100%; display: block; opacity: .55;
  animation: sp-float var(--dur) ease-in-out var(--del) infinite alternate;}
#sp-bg .sp-radar > svg {opacity: .7;}
@keyframes sp-float {
  from {transform: translateY(-7px) rotate(calc(var(--rot) - 4deg));}
  to   {transform: translateY(8px)  rotate(calc(var(--rot) + 4deg));}
}
#sp-bg .sp-sweep {transform-origin: 100px 100px; animation: sp-spin 6s linear infinite;}
@keyframes sp-spin {to {transform: rotate(360deg);}}
#sp-bg .sp-blip {animation: sp-blip 2.4s ease-in-out infinite;}
@keyframes sp-blip {0%,100% {opacity: .2;} 50% {opacity: 1;}}
@media (prefers-reduced-motion: reduce) {#sp-bg * {animation: none !important;}}
@media (max-width: 760px) {#sp-bg .sp-sm {display: none;}}

/* Yazı tipleri */
.stApp, .stApp :is(p, li, label, input, button, textarea, td, th) {font-family: 'DM Sans', system-ui, sans-serif;}
.stApp h1, .stApp h2, .stApp h3, .sp-ctitle {font-family: 'DM Serif Display', Georgia, serif !important; font-weight: 400 !important;}
[data-testid="stHeaderActionElements"] {display: none;}

/* Metin rengi (Windows koyu temada da okunur kalsın) */
.stApp, .stApp p, .stApp span, .stApp label, .stApp li, .stApp h1, .stApp h2, .stApp h3, .stApp h4,
[data-testid="stMarkdownContainer"], [data-testid="stWidgetLabel"] *, [data-testid="stMetricValue"],
[data-testid="stMetricLabel"] *, [data-testid="stCaptionContainer"], [data-testid="stRadio"] *,
[data-testid="stCheckbox"] *, [role="tab"], [role="tab"] * {color: var(--ink) !important;}
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * {color: var(--muted) !important;}

/* Üst bar */
.sp-top {display: flex; align-items: center; justify-content: space-between; margin-bottom: .9rem;}
.sp-brand {display: flex; align-items: center; gap: .55rem; font-weight: 700; font-size: 1.08rem; color: var(--ink);}
.stApp .sp-proto {font-size: .74rem; color: var(--muted) !important; border: 1px solid #14403a30;
  border-radius: 999px; padding: .15rem .65rem;}

/* Sekmeler (yeni ve eski Streamlit sürümleri) */
div[data-baseweb="tab-list"], [role="tablist"] {gap: .2rem; border-bottom: 1.5px solid var(--ink); background: transparent;}
div[data-baseweb="tab-highlight"], div[data-baseweb="tab-border"], [role="tab"] .react-aria-SelectionIndicator {display: none !important;}
.stApp [role="tab"] {padding: .65rem 1.05rem !important; border-radius: 0; background: transparent !important; border: 0 !important;}
.stApp [role="tab"] p {font-size: 1rem !important; font-weight: 500;}
.stApp [role="tab"]:hover {background: #ffffff66 !important;}
.stApp [role="tab"][aria-selected="true"] {background: var(--ink) !important;}
.stApp [role="tab"][aria-selected="true"], .stApp [role="tab"][aria-selected="true"] * {color: #fff !important;}

/* Başlık alanı */
.stApp .sp-eyebrow {color: var(--red) !important; font-weight: 700; font-size: .78rem; letter-spacing: .16em; margin: 1.6rem 0 .3rem;}
.stApp .sp-h1 {font-size: clamp(2.5rem, 6.4vw, 4.2rem); line-height: 1.03; letter-spacing: -.01em; margin: 0 0 1rem; padding: 0;}
.stApp .sp-lead {color: var(--muted) !important; font-size: 1.08rem; line-height: 1.6; max-width: 600px; margin-bottom: 1.8rem;}

/* Kartlar */
[class*="st-key-card"] {background: #fff; border-radius: 22px; padding: 1.5rem 1.75rem 1.6rem;
  box-shadow: 0 12px 32px rgba(130, 60, 90, .09); margin-bottom: 1rem;}
.card {background: #fff; border-radius: 18px; padding: 1rem 1.2rem; box-shadow: 0 6px 20px rgba(130,60,90,.08); margin-bottom: 1rem;}
.stApp .sec {color: var(--sage) !important; font-weight: 700; font-size: .74rem; letter-spacing: .14em; text-transform: uppercase; margin: 0 0 .25rem;}
.stApp .sp-ctitle {font-size: 1.85rem; line-height: 1.2; margin: .1rem 0 .9rem;}
.stApp .sp-ctitle.sub {font-size: 1.55rem; margin-top: 1.4rem;}
.stApp .q {font-weight: 600; margin: .9rem 0 .45rem; padding-top: 1rem; border-top: 1px dashed var(--line);}

/* Seçenekler: hap (pill) düğmeler (yeni ve eski Streamlit sürümleri) */
[data-testid="stRadio"] [role="radiogroup"] {gap: .5rem !important; flex-wrap: wrap;}
[data-testid="stRadio"] :is(label[data-testid="stRadioOption"], label[data-baseweb="radio"]) {border: 1px solid #d5dcda;
  border-radius: 999px; background: #fff; padding: .42rem 1rem; margin: 0; cursor: pointer;
  transition: background .15s, border-color .15s, transform .15s;}
[data-testid="stRadio"] label[data-testid="stRadioOption"] > div > div:not([data-testid="stMarkdownContainer"]),
[data-testid="stRadio"] label[data-baseweb="radio"] > div:first-child {display: none !important;}
[data-testid="stRadio"] label[data-testid="stRadioOption"] > div {gap: 0 !important;}
[data-testid="stRadio"] :is(label[data-testid="stRadioOption"], label[data-baseweb="radio"]) p {font-size: .95rem; margin: 0;}
[data-testid="stRadio"] :is(label[data-testid="stRadioOption"], label[data-baseweb="radio"]):hover {border-color: var(--ink); transform: translateY(-1px);}
[data-testid="stRadio"] :is(label[data-testid="stRadioOption"], label[data-baseweb="radio"]):has(input:checked) {background: var(--ink); border-color: var(--ink);}
[data-testid="stRadio"] :is(label[data-testid="stRadioOption"], label[data-baseweb="radio"]):has(input:checked) * {color: #fff !important;}
[data-testid="stRadio"] :is(label[data-testid="stRadioOption"], label[data-baseweb="radio"]):has(input:focus-visible) {outline: 2px solid var(--red); outline-offset: 2px;}

/* Açılır listeler */
div[data-baseweb="select"] > div {background: #fff !important; border: 1px solid #cfd8d6 !important; border-radius: 10px !important; min-height: 2.8rem;}
div[data-baseweb="select"] * {color: var(--ink) !important;}
div[data-baseweb="popover"] ul, div[data-baseweb="popover"] li {background: #fff !important; color: var(--ink) !important;}
div[data-baseweb="popover"] li * {color: var(--ink) !important;}
[data-testid="stTextInput"] input {background: #fff !important; color: var(--ink) !important;}

/* Düğmeler */
div.stButton > button, div.stDownloadButton > button {border-radius: 999px; font-weight: 600; background: #fff;
  border: 1px solid #cfd6d4; padding: .55rem 1.2rem; transition: background .15s, transform .15s;}
div.stButton > button:hover, div.stDownloadButton > button:hover {border-color: var(--ink); background: #fff; transform: translateY(-1px);}
div.stButton > button[kind="primary"], button[data-testid="stBaseButton-primary"] {background: var(--red) !important;
  border: 0 !important; box-shadow: 0 8px 20px rgba(229, 72, 77, .32); padding: .75rem 1.6rem;}
div.stButton > button[kind="primary"] *, button[data-testid="stBaseButton-primary"] * {color: #fff !important;}
div.stButton > button[kind="primary"]:hover, button[data-testid="stBaseButton-primary"]:hover {background: #d23a40 !important;}
div.stButton > button[kind="primary"]:disabled, button[data-testid="stBaseButton-primary"]:disabled {background: #f1a9ab !important; box-shadow: none;}

/* Sonuç ve notlar */
.badge {display: inline-block; padding: .35rem .9rem; border-radius: 999px; font-weight: 700; font-size: 1.05rem;}
.badge-Düşük {background: #d1fae5;} .badge-Orta {background: #fef3c7;} .badge-Yüksek {background: #fee2e2;}
.note {background: #ffffffc9; border-radius: 14px; padding: .85rem 1.1rem; font-size: .86rem; margin-top: .4rem;}
</style>
"""

# --- Hareketli arka plan: ana sayfaya bir kez eklenir; fare hareketine göre canlanır.
_ICONS = {
    "lock": '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3M12 15v2"/>',
    "mail": '<rect x="3" y="6" width="18" height="12" rx="1.5"/><path d="M3 7l9 6 9-6"/>',
    "eye": '<path d="M2 12s3.6-6 10-6 10 6 10 6-3.6 6-10 6S2 12 2 12z"/><circle cx="12" cy="12" r="2.6"/>',
    "shield": '<path d="M12 3l7 3v5c0 4.6-3 8-7 10-4-2-7-5.4-7-10V6z"/><path d="M9 12l2 2 4-4"/>',
    "cloud": '<path d="M7 18h10a4 4 0 0 0 .5-7.97A6 6 0 0 0 6.2 9.4 4.3 4.3 0 0 0 7 18z"/>',
    "key": '<circle cx="7" cy="12" r="3.5"/><path d="M10.5 12H21M17 12v3M20 12v2"/>',
    "wifi": '<path d="M3 9.5a13 13 0 0 1 18 0M6 13a8 8 0 0 1 12 0M9 16.5a3.6 3.6 0 0 1 6 0"/><circle cx="12" cy="19.5" r=".8"/>',
}

_COMPASS = """<svg viewBox="0 0 100 100" fill="none" stroke="currentColor" stroke-width="1">
<circle cx="50" cy="50" r="47"/><circle cx="50" cy="50" r="38"/>
<g class="sp-needle" transform="rotate(35 50 50)" stroke="none">
<path d="M50 50 L44 46 L50 13 L56 46Z" fill="#ef8a7a"/><path d="M50 50 L44 54 L50 87 L56 54Z" fill="#b8c29a"/></g></svg>"""

_RADAR = """<svg viewBox="0 0 200 200" fill="none" stroke="currentColor" stroke-width=".8">
<defs><linearGradient id="spg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8e7c84" stop-opacity="0"/>
<stop offset="1" stop-color="#8e7c84" stop-opacity=".5"/></linearGradient></defs>
<circle cx="100" cy="100" r="98"/><circle cx="100" cy="100" r="72"/><circle cx="100" cy="100" r="46"/>
<circle cx="100" cy="100" r="20"/><path d="M100 2V198M2 100H198"/>
<g class="sp-sweep"><path d="M100 100 L100 2 A98 98 0 0 1 169.3 30.7 Z" fill="url(#spg)" stroke="none"/>
<path d="M100 100 L169.3 30.7" stroke-width="1.4"/></g>
<circle class="sp-blip" cx="131" cy="76" r="4" fill="#e5484d" stroke="none"/>
<circle class="sp-blip" cx="62" cy="60" r="3" fill="#e5484d" stroke="none" style="animation-delay:-1s"/>
<circle class="sp-blip" cx="148" cy="142" r="3.5" fill="#e5484d" stroke="none" style="animation-delay:-1.7s"/></svg>"""

# ad, sol %, üst %, boyut px, derinlik (fareye tepki), açı, sınıf
_LAYOUT = [
    ["compass", 3, 8, 140, 10, 0, "sp-sm"], ["eye", 65, 1, 56, 22, -12, ""], ["lock", 86, -1, 42, 30, 10, "sp-sm"],
    ["wifi", 87, 6, 62, 16, -8, ""], ["cloud", 41, 15, 46, 26, 0, "sp-sm"], ["lock", 54, 24, 54, 12, 6, ""],
    ["shield", 32, 33, 30, 28, -10, "sp-sm"], ["mail", 11, 41, 54, 20, 18, ""], ["eye", 11, 52, 30, 34, 0, "sp-sm"],
    ["key", 86, 39, 56, 16, 0, ""], ["shield", 92, 71, 56, 24, 14, "sp-sm"], ["mail", -1, 78, 54, 18, -14, ""],
    ["cloud", 1, 94, 56, 22, 0, "sp-sm"], ["lock", 47, 93, 24, 30, 8, "sp-sm"], ["radar", 78, 76, 300, 8, 0, "sp-radar"],
]

_BG_JS = r"""
(function () {
  if (window.__spBg) return; window.__spBg = 1;
  var d = document;
  function boot() {
    if (!d.body) return setTimeout(boot, 50);
    var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
    var L = d.createElement('div'); L.id = 'sp-bg'; L.setAttribute('aria-hidden', 'true');
    var cv = d.createElement('canvas'); L.appendChild(cv);
    function ico(n) {
      return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round">' + ICONS[n] + '</svg>';
    }
    var items = [];
    LAYOUT.forEach(function (s, i) {
      var el = d.createElement('div');
      el.className = 'sp-it ' + s[6];
      el.style.left = s[1] + '%'; el.style.top = s[2] + '%';
      el.style.width = el.style.height = s[3] + 'px';
      el.style.setProperty('--dur', (7 + (i * 1.7) % 6).toFixed(1) + 's');
      el.style.setProperty('--del', (-i * 1.3).toFixed(1) + 's');
      el.style.setProperty('--rot', s[5] + 'deg');
      el.innerHTML = s[0] === 'compass' ? COMPASS : (s[0] === 'radar' ? RADAR : ico(s[0]));
      L.appendChild(el);
      items.push({ el: el, depth: s[4], name: s[0] });
    });
    d.body.prepend(L);

    var ctx = cv.getContext('2d'), W = 0, H = 0, dots = [];
    function size() {
      var dpr = Math.min(2, window.devicePixelRatio || 1);
      W = innerWidth; H = innerHeight;
      cv.width = W * dpr; cv.height = H * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      var n = Math.round(Math.min(90, W * H / 16000));
      while (dots.length < n) dots.push({ x: Math.random() * W, y: Math.random() * H,
        vx: (Math.random() - .5) * .3, vy: (Math.random() - .5) * .3, r: Math.random() * 1.3 + .8 });
      dots.length = n;
    }
    size();
    addEventListener('resize', function () { size(); if (reduce) draw(); });

    var mx = 0, my = 0, has = false, energy = 0, cx = 0, cy = 0;
    addEventListener('pointermove', function (e) {
      if (has) energy = Math.min(1, energy + Math.hypot(e.clientX - mx, e.clientY - my) / 450);
      mx = e.clientX; my = e.clientY; has = true;
    }, { passive: true });
    d.addEventListener('pointerleave', function () { has = false; });

    function draw() {
      ctx.clearRect(0, 0, W, H);
      var sp = 1 + energy * 5, i, j, a, b, dx, dy, dist;
      for (i = 0; i < dots.length; i++) {
        a = dots[i];
        if (!reduce) {
          a.x += a.vx * sp; a.y += a.vy * sp;
          if (a.x < -10) a.x = W + 10; if (a.x > W + 10) a.x = -10;
          if (a.y < -10) a.y = H + 10; if (a.y > H + 10) a.y = -10;
          if (has) {
            dx = a.x - mx; dy = a.y - my; dist = Math.hypot(dx, dy);
            if (dist < 130 && dist > 0.1) { var f = (1 - dist / 130) * (0.6 + energy * 2.4); a.x += dx / dist * f; a.y += dy / dist * f; }
          }
        }
      }
      ctx.lineWidth = 1;
      for (i = 0; i < dots.length; i++) {
        a = dots[i];
        for (j = i + 1; j < dots.length; j++) {
          b = dots[j]; dx = a.x - b.x; dy = a.y - b.y; dist = dx * dx + dy * dy;
          if (dist < 17000) {
            ctx.strokeStyle = 'rgba(120,96,106,' + ((1 - Math.sqrt(dist) / 130) * .32).toFixed(3) + ')';
            ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
          }
        }
        if (has) {
          dist = Math.hypot(a.x - mx, a.y - my);
          if (dist < 190) {
            ctx.strokeStyle = 'rgba(229,72,77,' + ((1 - dist / 190) * (.22 + energy * .5)).toFixed(3) + ')';
            ctx.beginPath(); ctx.moveTo(a.x, a.y); ctx.lineTo(mx, my); ctx.stroke();
          }
        }
      }
      ctx.fillStyle = 'rgba(120,96,106,.55)';
      for (i = 0; i < dots.length; i++) { a = dots[i]; ctx.beginPath(); ctx.arc(a.x, a.y, a.r, 0, 6.2832); ctx.fill(); }
    }

    var needle = L.querySelector('.sp-needle'), compass = items[0].el, nAng = 35;
    function frame() {
      energy *= 0.95;
      var tx = has ? mx / W - .5 : 0, ty = has ? my / H - .5 : 0;
      cx += (tx - cx) * .06; cy += (ty - cy) * .06;
      var boost = 1 + energy * 1.6;
      for (var k = 0; k < items.length; k++) {
        var it = items[k], m = it.depth * 1.3 * boost;
        it.el.style.transform = 'translate3d(' + (-cx * m).toFixed(1) + 'px,' + (-cy * m).toFixed(1) + 'px,0)';
      }
      if (has && needle) {   // pusula iğnesi fareyi gösterir
        var r = compass.getBoundingClientRect();
        var target = Math.atan2(my - (r.top + r.height / 2), mx - (r.left + r.width / 2)) * 180 / Math.PI + 90;
        nAng += (((target - nAng) % 360 + 540) % 360 - 180) * .08;
        needle.setAttribute('transform', 'rotate(' + nAng.toFixed(1) + ' 50 50)');
      }
      draw();
      requestAnimationFrame(frame);
    }
    if (reduce) draw(); else requestAnimationFrame(frame);
  }
  boot();
})();
"""


def head_script() -> str:
    """Ana sayfaya eklenecek betik: çeviri kapatma + hareketli arka plan (iframe'den üst belgeye enjekte edilir)."""
    bg = (_BG_JS.replace("ICONS", json.dumps(_ICONS))
                .replace("LAYOUT", json.dumps(_LAYOUT))
                .replace("COMPASS", json.dumps(_COMPASS))
                .replace("RADAR", json.dumps(_RADAR)))
    return """<script>
const P = window.parent, pd = P.document, de = pd.documentElement;
// Tarayıcının otomatik çevirisini kapat (Streamlit sayfayı lang="en" gösterdiği için Türkçe metin bozuluyordu)
de.lang = "tr"; de.setAttribute("translate", "no"); de.classList.add("notranslate");
if (!P.__spBg) {
  const s = pd.createElement("script");
  s.textContent = %s;
  pd.head.appendChild(s);
}
</script>""" % json.dumps(bg)
