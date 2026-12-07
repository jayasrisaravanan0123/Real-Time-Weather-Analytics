"""
weather_theme.py - Dynamic, weather-driven animated theme for Streamlit.

The theme is chosen ONLY from the real Open-Meteo response.
"""

import random
from string import Template
from urllib.parse import quote

import streamlit as st

# ---------------------------------------------------------------------------
# 1. Open-Meteo helpers
# ---------------------------------------------------------------------------

WMO_TEXT = {
    0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Fog", 48: "Rime fog",
    51: "Light drizzle", 53: "Drizzle", 55: "Dense drizzle",
    56: "Freezing drizzle", 57: "Heavy freezing drizzle",
    61: "Light rain", 63: "Rain", 65: "Heavy rain",
    66: "Freezing rain", 67: "Heavy freezing rain",
    71: "Light snow", 73: "Snow", 75: "Heavy snow", 77: "Snow grains",
    80: "Light showers", 81: "Showers", 82: "Violent showers",
    85: "Snow showers", 86: "Heavy snow showers",
    95: "Thunderstorm", 96: "Thunderstorm with hail",
    99: "Severe thunderstorm with hail",
}


def describe(code):
    return WMO_TEXT.get(code, "Weather unavailable") if code is not None else "Weather unavailable"


def extract_from_open_meteo(data: dict):
    cur = data.get("current") or {}

    if cur.get("weather_code") is not None:
        return int(cur["weather_code"]), int(cur.get("is_day", 1))

    cw = data.get("current_weather") or {}

    if cw.get("weathercode") is not None:
        return int(cw["weathercode"]), int(cw.get("is_day", 1))

    return None, 1


def theme_key(code, is_day=1):
    if code is None:
        return None

    if code in (95, 96, 99):
        return "storm"

    if code in (71, 73, 75, 77, 85, 86):
        return "snow"

    if code in (51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82):
        return "rain"

    if code in (45, 48):
        return "fog"

    if code == 3:
        return "cloudy"

    if code in (0, 1, 2):
        if not is_day:
            return "night"
        return "clear" if code == 0 else "sunny"

    return "cloudy"


# ---------------------------------------------------------------------------
# 2. Theme definitions
# ---------------------------------------------------------------------------

_HERO_NO_SUN = ".sky-hero::before,.sky-hero::after{display:none !important;}"

THEMES = {
    "sunny": dict(
        label="Sunny", icon="☀️", dark=False, spd=1.0,
        clouds=("255,255,255", .85, 4), sun="sun", rain=0, snow=0,
        bg="radial-gradient(1100px 560px at 86% -8%, rgba(255,238,196,.95), transparent 60%),"
           "radial-gradient(900px 500px at 4% 10%, rgba(201,189,242,.35), transparent 62%),"
           "linear-gradient(180deg,#3F95EA 0%,#79BEF4 34%,#B5E0FA 70%,#E6F4FD 100%)",
        hero="",
    ),

    "clear": dict(
        label="Clear", icon="🌤️", dark=False, spd=1.25,
        clouds=("255,255,255", .8, 3), sun="sun", rain=0, snow=0,
        bg="radial-gradient(900px 480px at 88% -6%, rgba(255,236,190,.8), transparent 60%),"
           "radial-gradient(900px 600px at 4% 14%, rgba(201,189,242,.3), transparent 62%),"
           "linear-gradient(180deg,#2C7BDC 0%,#5BAAF0 38%,#9AD3F8 72%,#D9F0FC 100%)",
        hero="",
    ),

    "cloudy": dict(
        label="Cloudy", icon="☁️", dark=False, spd=.8,
        clouds=("246,249,253", .95, 6), sun=None, rain=0, snow=0,
        strong=True,
        bg="radial-gradient(900px 500px at 80% -10%, rgba(201,189,242,.28), transparent 62%),"
           "linear-gradient(180deg,#7C93B3 0%,#A4B8D0 38%,#C7D6E4 72%,#E3EAF1 100%)",
        hero=".sky-hero{background:linear-gradient(180deg,#5F7798 0%,#8199B5 45%,#B2C3D6 80%,#D9E2EB 100%) !important;}" + _HERO_NO_SUN,
    ),

    "fog": dict(
        label="Fog", icon="🌫️", dark=False, spd=.6,
        clouds=("240,244,248", 1.0, 6), sun=None, rain=0, snow=0,
        strong=True,
        bg="linear-gradient(180deg,#A5B5C6 0%,#C4D0DB 45%,#E1E7EC 100%)",
        hero=".sky-hero{background:linear-gradient(180deg,#7F93A9 0%,#A7B6C6 55%,#D2DBE3 100%) !important;}" + _HERO_NO_SUN,
    ),

    "rain": dict(
        label="Rain", icon="🌧️", dark=False, spd=.7,
        clouds=("128,146,174", .9, 6), sun=None, rain=2, snow=0,
        strong=True,
        bg="radial-gradient(900px 420px at 50% 112%, rgba(150,205,255,.40), transparent 70%),"
           "radial-gradient(800px 500px at 90% -8%, rgba(201,189,242,.25), transparent 60%),"
           "linear-gradient(180deg,#5D7EA6 0%,#7F9DBF 34%,#A3B9D1 68%,#C9D6E4 100%)",
        hero=".sky-hero{background:radial-gradient(700px 360px at 50% 112%, rgba(150,205,255,.45), transparent 70%),"
             "linear-gradient(180deg,#3E5B83 0%,#5B7BA2 45%,#8CA5C2 80%,#B7C8DB 100%) !important;}" + _HERO_NO_SUN,
    ),

    "storm": dict(
        label="Thunderstorm", icon="⛈️", dark=True, spd=.6,
        clouds=("14,18,36", .75, 6), sun=None, rain=2, snow=0,
        flash=True,
        bg="radial-gradient(900px 420px at 50% 115%, rgba(120,150,230,.28), transparent 70%),"
           "linear-gradient(180deg,#1B2240 0%,#2E3A62 38%,#47567E 72%,#66759A 100%)",
        hero=".sky-hero{background:linear-gradient(180deg,#141A36 0%,#2A3560 48%,#45557F 82%,#64739A 100%) !important;}" + _HERO_NO_SUN,
    ),

    "snow": dict(
        label="Snow", icon="❄️", dark=False, spd=.7,
        clouds=("250,252,255", .95, 5), sun=None, rain=0, snow=2,
        strong=True,
        bg="linear-gradient(180deg,#8FA9C8 0%,#B9CDE2 40%,#DCE7F2 75%,#F1F5FA 100%)",
        hero=".sky-hero{background:linear-gradient(180deg,#6F8FB5 0%,#9DB8D6 50%,#CFDDEC 85%,#F0F5FA 100%) !important;}" + _HERO_NO_SUN,
    ),

    "night": dict(
        label="Clear night", icon="🌙", dark=True, spd=1.2,
        clouds=("160,170,225", .35, 3), sun="moon", rain=0, snow=0,
        stars=True,
        bg="radial-gradient(900px 500px at 90% -6%, rgba(170,190,255,.28), transparent 60%),"
           "linear-gradient(180deg,#121A3C 0%,#262C66 40%,#4A4A8C 74%,#7C6FB0 100%)",
        hero=".sky-hero{background:linear-gradient(180deg,#0E1432 0%,#232A62 46%,#4A4A8C 80%,#8A78B8 100%) !important;}"
             ".sky-hero::before{width:240px !important;height:240px !important;top:30px !important;bottom:auto !important;right:8% !important;"
             "background:radial-gradient(circle,#F7F9FF 0 26%,rgba(200,214,255,.55) 44%,rgba(160,180,255,0) 72%) !important;"
             "box-shadow:none !important;}.sky-hero::after{display:none !important;}",
    ),
}

_LIGHT = dict(
    ink="#16264A", ink_soft="#4A5B80", sky_deep="#2F6FC4",
    glass_bg="linear-gradient(145deg, rgba(255,255,255,.62), rgba(255,255,255,.28))",
    glass_bg_strong="linear-gradient(145deg, rgba(255,255,255,.72), rgba(255,255,255,.40))",
    glass_border="rgba(255,255,255,.65)",
    shadow="0 10px 40px rgba(47,111,196,.16), 0 2px 6px rgba(22,38,74,.06)",
    shadow_hover="0 18px 54px rgba(47,111,196,.26), 0 4px 10px rgba(22,38,74,.08)",
    side="linear-gradient(180deg, rgba(255,255,255,.55), rgba(220,238,252,.45) 60%, rgba(255,219,196,.35))",
    input="rgba(255,255,255,.55)", tab="rgba(255,255,255,.4)", tab_on="rgba(255,255,255,.9)",
    h1="#2F6FC4,#3D8FE0,#38B4DC,#8F7FE0",
    h1_glow="rgba(76,155,232,.38)", h1_rim="rgba(255,255,255,.7)",
    grid="rgba(47,111,196,.12)",
)

_DARK = dict(
    ink="#EAF1FF", ink_soft="#B3C2E6", sky_deep="#8DB8FF",
    glass_bg="linear-gradient(145deg, rgba(44,58,104,.62), rgba(22,30,62,.44))",
    glass_bg_strong="linear-gradient(145deg, rgba(44,58,104,.70), rgba(22,30,62,.52))",
    glass_border="rgba(170,190,255,.28)",
    shadow="0 10px 40px rgba(4,8,24,.45), 0 2px 6px rgba(4,8,24,.3)",
    shadow_hover="0 18px 54px rgba(4,8,24,.6), 0 4px 10px rgba(4,8,24,.4)",
    side="linear-gradient(180deg, rgba(30,40,76,.78), rgba(20,26,54,.70))",
    input="rgba(30,42,80,.62)", tab="rgba(30,42,80,.5)", tab_on="rgba(76,96,160,.75)",
    h1="#8EC5FF,#7FE0F5,#B8A8FF,#E4DCFF",
    h1_glow="rgba(130,170,255,.45)", h1_rim="rgba(255,255,255,0)",
    grid="rgba(170,190,255,.16)",
)

_MID_H1 = "#16306B,#1F55B0,#1F7FB8,#6A55C8"

BASE_ICONS = {
    "temp": "🌡️", "humidity": "💧", "wind": "🌬️",
    "pressure": "🧭", "hourly": "🕒", "daily": "📅",
    "sun": "🌅", "air": "🍃", "location": "📍", "data": "📊",
}


# ---------------------------------------------------------------------------
# 3. SVG helpers
# ---------------------------------------------------------------------------

def _uri(svg: str) -> str:
    return 'url("data:image/svg+xml,' + quote(svg, safe="") + '")'


def _tile(w, h, body, defs=""):
    return _uri(
        f"<svg xmlns='http://www.w3.org/2000/svg' width='{w}' height='{h}' "
        f"viewBox='0 0 {w} {h}'>{defs}{body}</svg>"
    )


def _rain_tile(w, h, n, lmin, lmax, width, seed):
    rnd = random.Random(seed)

    defs = (
        "<defs><linearGradient id='g' x1='0' y1='0' x2='0' y2='1'>"
        "<stop offset='0' stop-color='#DCEBFF' stop-opacity='0'/>"
        "<stop offset='1' stop-color='#EAF3FF' stop-opacity='.95'/>"
        "</linearGradient></defs>"
    )

    body = ""

    for _ in range(n):
        ln = rnd.uniform(lmin, lmax)
        body += (
            f"<rect x='{rnd.uniform(0, w - 2):.1f}' "
            f"y='{rnd.uniform(0, h - ln):.1f}' "
            f"width='{width}' height='{ln:.1f}' "
            f"rx='{width / 2}' fill='url(#g)'/>"
        )

    return _tile(w, h, body, defs)


def _dots_tile(w, h, n, rmin, rmax, seed, omin=.5, omax=.95):
    rnd = random.Random(seed)

    body = "".join(
        f"<circle cx='{rnd.uniform(4, w - 4):.1f}' "
        f"cy='{rnd.uniform(4, h - 4):.1f}' "
        f"r='{rnd.uniform(rmin, rmax):.2f}' "
        f"fill='white' fill-opacity='{rnd.uniform(omin, omax):.2f}'/>"
        for _ in range(n)
    )

    return _tile(w, h, body)


# ---------------------------------------------------------------------------
# 4. CSS template
# ---------------------------------------------------------------------------

_CSS = Template(r"""
<style>
.stApp {
  --ink: ${ink}; --ink-soft: ${ink_soft}; --sky-deep: ${sky_deep};
  --glass-bg: ${glass_bg}; --glass-border: ${glass_border};
  --glass-shadow: ${shadow}; --glass-shadow-hover: ${shadow_hover};
  --side-bg: ${side}; --input-bg: ${input}; --tab-bg: ${tab}; --tab-on: ${tab_on};
  --h1a: ${h1a}; --h1b: ${h1b}; --h1c: ${h1c}; --h1d: ${h1d};
  --h1-glow: ${h1_glow}; --h1-rim: ${h1_rim};
  --cl: ${cl}; --clo: ${clo}; --spd: ${spd};
  background: ${bg} !important;
  background-attachment: fixed !important;
}
.stApp::before { display: none !important; }

.wx-bg {
  position: fixed;
  inset: 0;
  z-index: -1;
  overflow: hidden;
  pointer-events: none;
  contain: strict;
}

[data-testid="stElementContainer"]:has(.wx-bg),
.element-container:has(.wx-bg) {
  height: 0 !important;
  min-height: 0 !important;
  margin: 0 0 -1rem !important;
  overflow: visible !important;
}

.wx-clouds { position: absolute; inset: 0; }

.wx-cloud {
  position: absolute;
  display: block;
  border-radius: 50%;
  filter: blur(28px);
  will-change: transform;
  background: radial-gradient(
    ellipse at 50% 55%,
    rgba(var(--cl), var(--clo)) 0%,
    rgba(var(--cl), 0) 70%
  );
  opacity: var(--o);
  animation: wx-drift calc(var(--d) * var(--spd)) ease-in-out infinite alternate;
}

.wx-cloud:nth-child(1) { top: 4%; left: -8%; width: 520px; height: 150px; --d: 85s; --o: .90; }
.wx-cloud:nth-child(2) { top: 20%; left: 55%; width: 620px; height: 170px; --d: 110s; --o: .70; }
.wx-cloud:nth-child(3) { top: 42%; left: 12%; width: 560px; height: 160px; --d: 95s; --o: .60; }
.wx-cloud:nth-child(4) { top: 62%; left: 62%; width: 640px; height: 180px; --d: 120s; --o: .55; }
.wx-cloud:nth-child(5) { top: 78%; left: -6%; width: 700px; height: 190px; --d: 100s; --o: .60; }
.wx-cloud:nth-child(6) { top: 10%; left: 30%; width: 480px; height: 130px; --d: 130s; --o: .50; }

@keyframes wx-drift {
  from { transform: translate3d(-10vw,0,0); }
  to { transform: translate3d(16vw,0,0); }
}

.wx-sun {
  position: absolute;
  top: -180px;
  right: -120px;
  width: 620px;
  height: 620px;
  border-radius: 50%;
  background: radial-gradient(
    circle,
    rgba(255,248,224,.95) 0 14%,
    rgba(255,226,170,.60) 30%,
    rgba(255,205,150,0) 68%
  );
  will-change: transform;
  animation: wx-pulse 10s ease-in-out infinite;
}

.wx-sun.moon {
  top: -60px;
  right: 6%;
  width: 380px;
  height: 380px;
  background: radial-gradient(
    circle,
    #F7F9FF 0 9%,
    rgba(206,218,255,.45) 24%,
    rgba(160,180,255,0) 62%
  );
}

@keyframes wx-pulse {
  0%,100% { transform: scale(1); opacity: .95; }
  50% { transform: scale(1.05); opacity: 1; }
}

.wx-stars {
  position: absolute;
  inset: 0;
  background: ${stars};
  background-size: 420px 420px;
  opacity: .8;
  animation: wx-twinkle 7s ease-in-out infinite alternate;
}

@keyframes wx-twinkle {
  from { opacity: .45; }
  to { opacity: .95; }
}

.wx-rain, .wx-snow {
  position: absolute;
  left: -25%;
  right: -25%;
  top: -25%;
  bottom: -25%;
}

.wx-rain { transform: rotate(14deg); }
.wx-snow { transform: rotate(-5deg); }

.wx-rain i, .wx-snow i {
  position: absolute;
  left: 0;
  right: 0;
  top: calc(var(--h) * -1);
  bottom: 0;
  will-change: transform;
  animation: wx-fall linear infinite;
}

@keyframes wx-fall {
  to { transform: translate3d(0, var(--h), 0); }
}

.wx-rain .l1 {
  --h: 420px;
  background-image: ${rain1};
  background-size: 300px 420px;
  animation-duration: .8s;
  opacity: .65;
}

.wx-rain .l2 {
  --h: 520px;
  background-image: ${rain2};
  background-size: 380px 520px;
  animation-duration: 1.15s;
  opacity: .30;
}

.wx-snow .l1 {
  --h: 500px;
  background-image: ${snow1};
  background-size: 360px 500px;
  animation-duration: 12s;
  opacity: .85;
}

.wx-snow .l2 {
  --h: 640px;
  background-image: ${snow2};
  background-size: 420px 640px;
  animation-duration: 19s;
  opacity: .55;
}

.wx-flash {
  position: absolute;
  inset: 0;
  opacity: 0;
  animation: wx-flash 11s linear infinite;
  background: radial-gradient(
    900px 500px at 70% 8%,
    rgba(214,226,255,.55),
    rgba(214,226,255,.10) 60%,
    transparent 80%
  );
}

@keyframes wx-flash {
  0%,88%,93%,100% { opacity: 0; }
  89% { opacity: .75; }
  90.5% { opacity: .10; }
  91.5% { opacity: .5; }
}

[data-testid="stSidebar"] > div:first-child {
  background: var(--side-bg) !important;
}

[data-baseweb="tab-list"] { background: var(--tab-bg) !important; }
[data-baseweb="tab"] { color: var(--ink-soft) !important; }
[data-baseweb="tab"][aria-selected="true"] {
  background: var(--tab-on) !important;
  color: var(--ink) !important;
}

.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stTextArea textarea,
[data-baseweb="select"] > div {
  background: var(--input-bg) !important;
  color: var(--ink) !important;
}

[data-baseweb="select"] div,
[data-baseweb="select"] span { color: var(--ink); }

[data-testid="stWidgetLabel"] *,
[data-testid="stRadio"] label *,
[data-testid="stCheckbox"] label *,
[data-testid="stSliderThumbValue"],
[data-testid^="stTick"],
[data-testid="stExpander"] summary * {
  color: var(--ink) !important;
}

[data-testid="stMetricLabel"] p { color: var(--ink-soft) !important; }

${strong_cards}

.glass-card .note { color: var(--sky-deep); }

h1,
[data-testid="stHeading"] h1,
[data-testid="stMarkdownContainer"] h1,
.page-title {
  background: linear-gradient(
    100deg,
    var(--h1a) 0%,
    var(--h1b) 34%,
    var(--h1c) 62%,
    var(--h1d) 100%
  ) !important;
  -webkit-background-clip: text !important;
  background-clip: text !important;
  filter: drop-shadow(0 4px 18px var(--h1-glow))
          drop-shadow(0 0 2px var(--h1-rim)) !important;
}

.wx-ico {
  display: inline-block;
  margin-right: .5rem;
  font-size: .8em;
  line-height: 1;
  vertical-align: .04em;
  -webkit-text-fill-color: initial;
  color: initial;
  filter: drop-shadow(0 3px 6px rgba(22,38,74,.22));
}

.section-title h3 .wx-ico { font-size: .85em; color: initial; }
.section-title h3 { display: flex; align-items: center; }

.sky-hero .cloud {
  background: radial-gradient(
    ellipse at 50% 60%,
    rgba(var(--cl), .92),
    rgba(var(--cl), 0) 72%
  ) !important;
}

${hero}

.wx-cloud:nth-child(n+${cloud_cut}) { display: none; }

@media (max-width: 768px) {
  .wx-sun { width: 380px; height: 380px; top: -110px; right: -100px; }
  .wx-sun.moon { width: 260px; height: 260px; top: -40px; right: 4%; }
  .wx-cloud:nth-child(n+4) { display: none; }
  .wx-rain .l2, .wx-snow .l2 { display: none; }
  .wx-cloud { filter: blur(20px); }
}

@media (prefers-reduced-motion: reduce) {
  .wx-cloud, .wx-sun, .wx-stars { animation: none !important; }
  .wx-rain, .wx-snow, .wx-flash { display: none !important; }
}
</style>
""")


def _build(key: str, t: dict, light_rain: bool) -> str:
    pal = _DARK if t["dark"] else _LIGHT
    h1 = (_MID_H1 if t.get("strong") and not t["dark"] else pal["h1"]).split(",")

    strong = ""

    if t.get("strong") and not t["dark"]:
        strong = (
            '[data-testid="stMetric"], [data-testid="stExpander"], '
            '[data-testid="stPlotlyChart"], [data-testid="stDataFrame"], '
            '.glass-card, .hour-tile, .day-card'
            '{ background: ' + pal["glass_bg_strong"] + ' !important; }'
        )

    elif t["dark"]:
        strong = (
            ".hour-tile, .day-card, .sun-card { background: var(--glass-bg) !important; }"
            ".hour-tile.now { background: linear-gradient(160deg, rgba(110,130,210,.6), rgba(44,58,104,.5)) !important; }"
            ".day-card .lo, .hour-tile .t, .sun-card .head, .sun-card .times small { color: var(--ink-soft) !important; }"
            ".day-card .n, .hour-tile .d, .day-card .hi, .sun-card .times { color: var(--ink) !important; }"
        )

    css = _CSS.substitute(
        **{k: v for k, v in pal.items() if k not in ("h1", "grid")},
        h1a=h1[0], h1b=h1[1], h1c=h1[2], h1d=h1[3],
        cl=t["clouds"][0], clo=t["clouds"][1], spd=t["spd"],
        bg=t["bg"], strong_cards=strong, hero=t["hero"],
        cloud_cut=t["clouds"][2] + 1,
        stars=_dots_tile(420, 420, 42, .5, 1.3, 7, .4, .95) if t.get("stars") else "none",
        rain1=_rain_tile(300, 420, 24, 40, 70, 1.5, 11) if t["rain"] else "none",
        rain2=_rain_tile(380, 520, 22, 28, 48, 1.1, 23) if t["rain"] else "none",
        snow1=_dots_tile(360, 500, 26, 1.4, 3.4, 5) if t["snow"] else "none",
        snow2=_dots_tile(420, 640, 22, .9, 2.0, 9, .4, .8) if t["snow"] else "none",
    )

    parts = ['<div class="wx-bg" aria-hidden="true">']

    if t.get("stars"):
        parts.append('<div class="wx-stars"></div>')

    if t["sun"]:
        parts.append(
            f'<div class="wx-sun {"moon" if t["sun"] == "moon" else ""}"></div>'
        )

    parts.append(
        '<div class="wx-clouds">' +
        '<i class="wx-cloud"></i>' * 6 +
        '</div>'
    )

    if t["rain"]:
        parts.append(
            '<div class="wx-rain"><i class="l1"></i>' +
            ('' if light_rain else '<i class="l2"></i>') +
            '</div>'
        )

    if t["snow"]:
        parts.append(
            '<div class="wx-snow"><i class="l1"></i><i class="l2"></i></div>'
        )

    if t.get("flash"):
        parts.append('<div class="wx-flash"></div>')

    parts.append("</div>")

    return css + "".join(parts)


# ---------------------------------------------------------------------------
# 5. Public functions
# ---------------------------------------------------------------------------

def apply_weather_theme(weather_code, is_day=1) -> dict:
    key = theme_key(weather_code, is_day)

    if key is None:
        return dict(
            key=None,
            label="Weather unavailable",
            icon="🌤️",
            dark=False,
            ink=_LIGHT["ink"],
            grid=_LIGHT["grid"],
            icons={**BASE_ICONS, "now": "🌤️"},
        )

    t = THEMES[key]
    light_rain = key == "rain" and weather_code in (51, 53, 55, 56, 57)

    st.markdown(_build(key, t, light_rain), unsafe_allow_html=True)

    pal = _DARK if t["dark"] else _LIGHT

    return dict(
        key=key,
        label=t["label"],
        icon=t["icon"],
        dark=t["dark"],
        ink=pal["ink"],
        grid=pal["grid"],
        icons={**BASE_ICONS, "now": t["icon"]},
    )


def main_title(text: str, wx: dict) -> None:
    st.markdown(
        f'<h1 class="page-title">'
        f'<span class="wx-ico">{wx["icon"]}</span>{text}</h1>',
        unsafe_allow_html=True,
    )


def section_title(text: str, icon: str = "", sub: str = "") -> None:
    ico = f'<span class="wx-ico">{icon}</span>' if icon else ""
    sub_html = f"<span>{sub}</span>" if sub else ""

    st.markdown(
        f'<div class="section-title"><h3>{ico}{text}</h3>{sub_html}</div>',
        unsafe_allow_html=True,
    )