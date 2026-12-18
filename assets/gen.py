"""Generate the profile README graphics.

banner-*.svg   Six animated panels (crack-tip fringes from the Williams series with T-stress, potential
               flow past a cylinder, an illustrative forecast, a patch-attention map, a pendulum, a small
               network) next to a physics-informed loss. eq.svg is eq.tex rendered with
               `latex eq.tex && dvisvgm --no-fonts --exact-bbox -o eq.svg eq.dvi`.
metrics-*.svg  Headline results.
flow-*.svg     Potential-flow streamlines past a cylinder.

Pure standard library: python3 gen.py
"""

import math
import random
import re
from pathlib import Path

OUT = Path(__file__).parent

THEMES = {
    "dark": {
        "bg": "#0b0f17", "edge": "#1f2733", "fg": "#e6edf3", "muted": "#8b96a5",
        "faint": "#1a2230", "panel": "#0f1520",
        "fringe": ["#2f5f9e", "#2f8fbf", "#39c5cf", "#7ee0b5", "#f0c05a", "#ff8a5c", "#ff5f6d"],
        "accent": "#39c5cf", "hot": "#ff8a5c",
    },
    "light": {
        "bg": "#fbfaf7", "edge": "#e4e0d8", "fg": "#1f2328", "muted": "#5b6470",
        "faint": "#eeeae2", "panel": "#ffffff",
        "fringe": ["#7b9cc4", "#3d7fb3", "#0f8b8d", "#2f9e6e", "#c99212", "#d2662f", "#c2413b"],
        "accent": "#0f8b8d", "hot": "#d2662f",
    },
}

SANS = "Inter, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'JetBrains Mono', Menlo, Consolas, monospace"

REDUCED_MOTION = "@media (prefers-reduced-motion: reduce) { * { animation: none !important; } }"


def lerp_hex(c1, c2, t):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


def ramp(stops, t):
    t = min(max(t, 0.0), 1.0) * (len(stops) - 1)
    i = min(int(t), len(stops) - 2)
    return lerp_hex(stops[i], stops[i + 1], t - i)


def fringe_radius(theta, level, t_half):
    """Radius where the max in-plane shear stress equals `level`.

    Williams K_I term (K / sqrt(2 pi) folded into the scale) plus a uniform T-stress:
      (sxx - syy) / 2 = a(theta) u + T/2,  txy = b(theta) u,  u = 1 / sqrt(r)
    Solve (a u + T/2)^2 + (b u)^2 = level^2 for the positive root u.
    """
    h = theta / 2
    a = -math.cos(h) * math.sin(h) * math.sin(3 * h)
    b = math.cos(h) * math.sin(h) * math.cos(3 * h)
    qa = a * a + b * b
    if qa < 1e-12:
        return 0.0
    qb = 2 * a * t_half
    qc = t_half * t_half - level * level
    u = (-qb + math.sqrt(qb * qb - 4 * qa * qc)) / (2 * qa)
    return 1.0 / (u * u)


def fringe_paths(cx, cy, scale, levels, t_half, samples=420):
    paths = []
    for level in levels:
        pts = []
        for k in range(samples + 1):
            theta = -math.pi + 1e-4 + (2 * math.pi - 2e-4) * k / samples
            r = scale * fringe_radius(theta, level, t_half)
            pts.append((cx + r * math.cos(theta), cy - r * math.sin(theta)))
        paths.append("M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + " Z")
    return paths


def latex_block(path, x, y, width, color, opacity):
    """Embed a dvisvgm render (glyphs as paths) at (x, y), scaled to `width`."""
    src = Path(path).read_text(encoding="utf-8")
    m = re.search(r"<svg[^>]*viewBox='([^']+)'[^>]*>(.*)</svg>", src, re.S)
    vb, inner = m.group(1), m.group(2)
    vw, vh = (float(v) for v in vb.split()[2:])
    height = width * vh / vw
    return (f'<g fill="{color}" opacity="{opacity}"><svg x="{x}" y="{y}" width="{width}" height="{height:.1f}" '
            f'viewBox="{vb}" xmlns:xlink="http://www.w3.org/1999/xlink">{inner}</svg></g>')


def panel_fracture(x, y, pw, ph, c):
    tx, ty = x + pw * 0.66, y + ph * 0.62
    levels = [1.2 + 0.3 * i for i in range(14)]
    out = []
    for i, d in enumerate(fringe_paths(tx, ty, 215, levels, -0.35, samples=240)):
        t = i / (len(levels) - 1)
        out.append(f'<path class="f" d="{d}" stroke="{ramp(c["fringe"], t)}" stroke-width="{1.7 - 0.8 * t:.2f}" '
                   f'pathLength="1" style="animation-delay:{0.3 + 0.06 * i:.2f}s,{2.8 + 0.2 * i:.2f}s"/>')
    out.append(f'<line x1="{x}" y1="{ty}" x2="{tx}" y2="{ty}" stroke="{c["panel"]}" stroke-width="5"/>')
    out.append(f'<line x1="{x}" y1="{ty}" x2="{tx}" y2="{ty}" stroke="{c["fg"]}" stroke-width="1.4" opacity=".8"/>')
    out.append(f'<circle class="ring" cx="{tx}" cy="{ty}" r="5" fill="none" stroke="{c["hot"]}" stroke-width="1.3"/>')
    return "".join(out)


def panel_fluids(x, y, pw, ph, c):
    cx, cy, a = x + pw / 2, y + ph * 0.6, 12
    out = []
    for j, psi in enumerate([3, 7, 12, 18, 25, 33, 42]):
        for sign in (1, -1):
            pts = []
            for k in range(81):
                px = x - 4 + (pw + 8) * k / 80
                pts.append((px, cy - sign * streamline_y(px - cx, psi, a)))
            d = "M" + " L".join(f"{p:.1f} {q:.1f}" for p, q in pts)
            op = 0.95 - 0.1 * j
            out.append(f'<path d="{d}" fill="none" stroke="{c["accent"]}" stroke-opacity="{op * 0.3:.2f}" stroke-width="1.2"/>')
            out.append(f'<path class="tr" d="{d}" stroke="{c["accent"]}" stroke-opacity="{op:.2f}" '
                       f'style="animation-delay:-{(j * 0.41 + (sign > 0) * 0.23) % 1.4:.2f}s"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="{a}" fill="{c["panel"]}" stroke="{c["muted"]}" stroke-width="1.4"/>')
    return "".join(out)


def panel_air(x, y, pw, ph, c):
    """Illustrative series: observed dots up to 'now', then a forecast line with a widening band."""
    left, right, top, bottom = x + 16, x + pw - 16, y + 46, y + ph - 18
    f = lambda t: 0.55 + 0.22 * math.sin(2 * math.pi * 1.6 * t) + 0.09 * math.sin(2 * math.pi * 5.3 * t + 1)
    X = lambda t: left + (right - left) * t
    Y = lambda v: bottom - (bottom - top) * v
    now = 0.62
    out = [f'<line x1="{left}" y1="{bottom}" x2="{right}" y2="{bottom}" stroke="{c["edge"]}" stroke-width="1.2"/>']
    for k in range(26):
        t = now * k / 25
        out.append(f'<circle cx="{X(t):.1f}" cy="{Y(f(t)):.1f}" r="1.9" fill="{c["muted"]}"/>')
    ts = [now + (1 - now) * k / 30 for k in range(31)]
    upper = [(X(t), Y(f(t) + 0.03 + 0.4 * (t - now))) for t in ts]
    lower = [(X(t), Y(f(t) - 0.03 - 0.4 * (t - now))) for t in reversed(ts)]
    band = "M" + " L".join(f"{p:.1f} {q:.1f}" for p, q in upper + lower) + " Z"
    line = "M" + " L".join(f"{X(t):.1f} {Y(f(t)):.1f}" for t in ts)
    out.append(f'<path class="band" d="{band}" fill="{c["hot"]}" fill-opacity=".18"/>')
    out.append(f'<path class="f" d="{line}" fill="none" stroke="{c["hot"]}" stroke-width="2" pathLength="1" '
               f'style="animation-delay:.6s,3s"/>')
    out.append(f'<line x1="{X(now):.1f}" y1="{top}" x2="{X(now):.1f}" y2="{bottom}" stroke="{c["muted"]}" '
               f'stroke-width="1" stroke-dasharray="3 3"/>')
    out.append(f'<text x="{X(now) - 5:.1f}" y="{bottom - 5}" text-anchor="end" font-family="{MONO}" font-size="12" '
               f'fill="{c["muted"]}">now</text>')
    return "".join(out)


def panel_imaging(x, y, pw, ph, c):
    """A scan slice under a patch grid; patch heat ripples out from one spot, like an attention map."""
    cx, cy, r = x + pw / 2, y + ph * 0.6, 50
    hx, hy = cx + 14, cy - 8
    cell, step = 9, 10.5
    out = [f'<ellipse cx="{cx}" cy="{cy}" rx="{r}" ry="{r * 0.92}" fill="none" stroke="{c["muted"]}" stroke-width="1.4"/>',
           f'<ellipse cx="{cx - 6}" cy="{cy + 4}" rx="{r * 0.45}" ry="{r * 0.36}" fill="none" stroke="{c["muted"]}" '
           f'stroke-width="1" opacity=".55"/>']
    for i in range(-5, 6):
        for j in range(-5, 6):
            px, py = cx + i * step, cy + j * step
            if (px - cx) ** 2 + ((py - cy) / 0.92) ** 2 > (r - 6) ** 2:
                continue
            dist = math.hypot(px - hx, py - hy)
            heat = math.exp(-(dist / 22) ** 2)
            out.append(f'<rect class="px" x="{px - cell / 2:.1f}" y="{py - cell / 2:.1f}" width="{cell}" height="{cell}" '
                       f'rx="1.5" fill="{ramp(c["fringe"][2:], heat)}" fill-opacity="{0.10 + 0.75 * heat:.2f}" '
                       f'style="animation-delay:{1 + dist / 40:.2f}s"/>')
    return "".join(out)


def panel_labs(x, y, pw, ph, c):
    px, py, length, amp = x + pw / 2, y + 44, 84, 30
    a0, a1 = math.radians(90 - amp), math.radians(90 + amp)
    arc = (f'M{px + length * math.cos(a0):.1f} {py + length * math.sin(a0):.1f} '
           f'A{length} {length} 0 0 1 {px + length * math.cos(a1):.1f} {py + length * math.sin(a1):.1f}')
    return (f'<path d="{arc}" fill="none" stroke="{c["muted"]}" stroke-width="1" stroke-dasharray="2 4"/>'
            f'<line x1="{px - 26}" y1="{py}" x2="{px + 26}" y2="{py}" stroke="{c["muted"]}" stroke-width="1.6"/>'
            f'<g class="swing" style="transform-origin:{px}px {py}px">'
            f'<line x1="{px}" y1="{py}" x2="{px}" y2="{py + length}" stroke="{c["fg"]}" stroke-width="1.6"/>'
            f'<circle cx="{px}" cy="{py + length}" r="9" fill="{c["accent"]}"/></g>'
            f'<circle cx="{px}" cy="{py}" r="2.6" fill="{c["fg"]}"/>')


def panel_network(x, y, pw, ph, c):
    layers = [3, 5, 5, 2]
    xs = [x + 30 + (pw - 60) * k / (len(layers) - 1) for k in range(len(layers))]
    top, bottom = y + 46, y + ph - 18
    nodes = [[(xs[k], top + (bottom - top) * (i + 0.5) / n) for i in range(n)] for k, n in enumerate(layers)]
    rng = random.Random(3)
    out = []
    for k in range(len(layers) - 1):
        for a in nodes[k]:
            for b in nodes[k + 1]:
                d = f"M{a[0]:.1f} {a[1]:.1f} L{b[0]:.1f} {b[1]:.1f}"
                out.append(f'<path d="{d}" stroke="{c["muted"]}" stroke-opacity=".22" stroke-width="1"/>')
                if rng.random() < 0.45:
                    out.append(f'<path class="pulse" d="{d}" stroke="{c["accent"]}" stroke-width="1.8" pathLength="1" '
                               f'style="animation-delay:{k * 0.45 + rng.random() * 0.4:.2f}s"/>')
    for k, layer in enumerate(nodes):
        col = ramp(c["fringe"][2:], k / (len(layers) - 1))
        for nx, ny in layer:
            out.append(f'<circle cx="{nx:.1f}" cy="{ny:.1f}" r="5" fill="{c["panel"]}" stroke="{col}" stroke-width="1.8"/>')
    return "".join(out)


PANELS = [
    ("fracture", panel_fracture), ("fluids", panel_fluids), ("air quality", panel_air),
    ("imaging", panel_imaging), ("physics labs", panel_labs), ("neural nets", panel_network),
]


def header(theme):
    c = THEMES[theme]
    w, h = 1280, 400
    gx, gy, gap, cols = 664, 28, 14, 3
    pw = (w - gx - 28 - gap * (cols - 1)) / cols
    ph = (h - 2 * gy - gap) / 2

    panels = []
    for n, (label, draw) in enumerate(PANELS):
        x = gx + (n % cols) * (pw + gap)
        y = gy + (n // cols) * (ph + gap)
        panels.append(f'''<g class="up" style="animation-delay:{0.25 + 0.08 * n:.2f}s">
  <clipPath id="p{n}"><rect x="{x:.1f}" y="{y:.1f}" width="{pw:.1f}" height="{ph:.1f}" rx="12"/></clipPath>
  <rect x="{x:.1f}" y="{y:.1f}" width="{pw:.1f}" height="{ph:.1f}" rx="12" fill="{c["panel"]}" stroke="{c["edge"]}" stroke-width="1.5"/>
  <g clip-path="url(#p{n})">{draw(x, y, pw, ph, c)}</g>
  <text x="{x + 14:.1f}" y="{y + 26:.1f}" font-family="{MONO}" font-size="15" fill="{c["muted"]}">{label}</text>
</g>''')

    equation = latex_block(OUT / "eq.svg", 72, 282, 470, c["fg"], 0.78)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="t d">
<title id="t">Shaurya Attreya</title>
<desc id="d">Six small animated panels: crack-tip stress fringes, flow past a cylinder, an air-quality forecast, a scan with an attention map, a swinging pendulum and a neural network. Beside them, a physics-informed loss written in LaTeX.</desc>
<style>
.f {{ fill: none; stroke-linejoin: round; animation: draw 2.4s cubic-bezier(.2,.7,.2,1) both, glow 7s ease-in-out infinite; }}
@keyframes draw {{ from {{ stroke-dasharray: 1; stroke-dashoffset: 1; }} to {{ stroke-dasharray: 1; stroke-dashoffset: 0; }} }}
@keyframes glow {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: .4; }} }}
.up {{ animation: up 1s cubic-bezier(.2,.7,.2,1) both; }}
@keyframes up {{ from {{ opacity: 0; transform: translateY(10px); }} to {{ opacity: 1; transform: none; }} }}
.ring {{ transform-box: fill-box; transform-origin: center; animation: ring 2.8s ease-out 2.2s infinite both; }}
@keyframes ring {{ 0% {{ transform: scale(.4); opacity: .9; }} 100% {{ transform: scale(2.8); opacity: 0; }} }}
.tr {{ fill: none; stroke-width: 3; stroke-linecap: round; stroke-dasharray: 2 30; animation: flow 1.4s linear infinite; }}
@keyframes flow {{ to {{ stroke-dashoffset: -32; }} }}
.band {{ animation: breathe 4s ease-in-out infinite; }}
@keyframes breathe {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: .45; }} }}
.px {{ animation: heat 3.2s ease-in-out infinite; }}
@keyframes heat {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: .3; }} }}
.swing {{ transform-box: view-box; animation: swing 1.8s ease-in-out infinite alternate; }}
@keyframes swing {{ from {{ transform: rotate(-30deg); }} to {{ transform: rotate(30deg); }} }}
.pulse {{ fill: none; stroke-linecap: round; stroke-dasharray: .14 .86; animation: pulse 1.8s linear infinite; }}
@keyframes pulse {{ from {{ stroke-dashoffset: 1; }} to {{ stroke-dashoffset: 0; }} }}
{REDUCED_MOTION}
</style>
<defs>
  <clipPath id="card"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="20"/></clipPath>
  <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse">
    <path d="M32 0H0V32" fill="none" stroke="{c["faint"]}" stroke-width="1"/>
  </pattern>
</defs>
<g clip-path="url(#card)">
  <rect width="{w}" height="{h}" fill="{c["bg"]}"/>
  <rect width="{w}" height="{h}" fill="url(#grid)"/>
  {"".join(panels)}
  <g font-family="{SANS}">
    <text class="up" x="72" y="96" font-family="{MONO}" font-size="17" letter-spacing="2.5" fill="{c["accent"]}">SCIENTIFIC ML · SIMULATION · OPEN SOURCE</text>
    <text class="up" style="animation-delay:.12s" x="68" y="170" font-size="72" font-weight="700" letter-spacing="-1.5" fill="{c["fg"]}">Shaurya Attreya</text>
    <text class="up" style="animation-delay:.24s" x="72" y="218" font-size="26" fill="{c["muted"]}">I teach neural networks some physics,</text>
    <text class="up" style="animation-delay:.32s" x="72" y="254" font-size="26" fill="{c["muted"]}">then try to catch them being wrong.</text>
  </g>
  <g class="up" style="animation-delay:.44s">{equation}</g>
</g>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="20" fill="none" stroke="{c["edge"]}" stroke-width="2"/>
</svg>
'''


METRICS = [
    ("333/334", "crack tips within 2 mm", "external DLR benchmark"),
    ("2.1 B", "lattice cell updates / s", "lattice Boltzmann on GPU"),
    ("0.5–0.6 %", "median K_I error", "down from 1.3–6.5 %"),
    ("0.8125", "knee MRI imaging AUC", "up from 0.7239"),
]


def metrics(theme):
    c = THEMES[theme]
    w, h = 1280, 190
    gap = 20
    tile_w = (w - gap * (len(METRICS) - 1)) / len(METRICS)
    tiles = []
    for i, (big, label, sub) in enumerate(METRICS):
        x = i * (tile_w + gap)
        col = ramp(c["fringe"][1:], i / (len(METRICS) - 1))
        tiles.append(f'''<g class="up" style="animation-delay:{0.1 + 0.12 * i:.2f}s">
  <rect x="{x + 1:.1f}" y="1" width="{tile_w - 2:.1f}" height="{h - 2}" rx="16" fill="{c["bg"]}" stroke="{c["edge"]}" stroke-width="2"/>
  <rect x="{x + 28:.1f}" y="30" width="36" height="4" rx="2" fill="{col}"/>
  <text x="{x + 28:.1f}" y="98" font-family="{SANS}" font-size="50" font-weight="700" letter-spacing="-1" fill="{c["fg"]}">{big}</text>
  <text x="{x + 28:.1f}" y="134" font-family="{SANS}" font-size="20" fill="{c["fg"]}" opacity=".9">{label}</text>
  <text x="{x + 28:.1f}" y="162" font-family="{MONO}" font-size="16" fill="{c["muted"]}">{sub}</text>
</g>''')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Headline results: 333 of 334 crack tips within 2 mm; 2.1 billion lattice cell updates per second; median K_I error 0.5 to 0.6 percent; knee MRI imaging AUC 0.8125">
<style>
.up {{ animation: up .9s cubic-bezier(.2,.7,.2,1) both; }}
@keyframes up {{ from {{ opacity: 0; transform: translateY(12px); }} to {{ opacity: 1; transform: none; }} }}
{REDUCED_MOTION}
</style>
{"".join(tiles)}
</svg>
'''


def streamline_y(dx, psi, a):
    """Upper-half y where psi = y (1 - a^2 / (dx^2 + y^2)); increasing in y outside the cylinder."""
    lo = math.sqrt(max(a * a - dx * dx, 0.0)) + 1e-9
    hi = 400.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if mid * (1 - a * a / (dx * dx + mid * mid)) < psi:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def flow(theme):
    c = THEMES[theme]
    w, h = 1280, 120
    cx, cy, a = 640, 60, 20
    lines = []
    for j, psi in enumerate([4, 10, 18, 28, 40, 54]):
        for sign in (1, -1):
            pts = []
            for k in range(241):
                x = -10 + (w + 20) * k / 240
                pts.append((x, cy - sign * streamline_y(x - cx, psi, a)))
            d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
            op = 0.95 - 0.12 * j
            lines.append(f'<path d="{d}" stroke="{c["accent"]}" stroke-opacity="{op * 0.35:.2f}" stroke-width="2.2"/>')
            lines.append(f'<path class="s" d="{d}" stroke="{c["accent"]}" stroke-opacity="{op:.2f}" '
                         f'style="animation-delay:-{(j * 0.53 + (sign > 0) * 0.29) % 1.8:.2f}s"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Streamlines of flow past a cylinder">
<style>
path {{ fill: none; }}
.s {{ stroke-width: 4.5; stroke-linecap: round; stroke-dasharray: 3 51; animation: flow 1.8s linear infinite; }}
@keyframes flow {{ to {{ stroke-dashoffset: -54; }} }}
{REDUCED_MOTION}
</style>
<defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".15" stop-color="#fff"/><stop offset=".85" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<mask id="m"><rect width="{w}" height="{h}" fill="url(#g)"/></mask></defs>
<g mask="url(#m)">{"".join(lines)}</g>
<circle cx="{cx}" cy="{cy}" r="{a}" fill="{c["bg"]}" stroke="{c["muted"]}" stroke-width="2.4"/>
</svg>
'''


if __name__ == "__main__":
    for theme in THEMES:
        for name, fn in (("banner", header), ("metrics", metrics), ("flow", flow)):
            (OUT / f"{name}-{theme}.svg").write_text(fn(theme), encoding="utf-8")
    print("wrote", sorted(p.name for p in OUT.glob("*.svg")))
