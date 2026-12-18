"""Generate the profile README graphics.

header-*.svg   Isochromatic fringes around a mode-I crack tip (Williams K_I term plus T-stress),
               the pattern a photoelastic plate shows under load.
metrics-*.svg  Headline results.
flow-*.svg     Potential-flow streamlines past a cylinder.

Pure standard library: python3 gen.py
"""

import math
import random
from pathlib import Path

OUT = Path(__file__).parent

THEMES = {
    "dark": {
        "bg": "#0b0f17", "edge": "#1f2733", "fg": "#e6edf3", "muted": "#8b96a5",
        "faint": "#1a2230", "speckle": "#9fb3c8",
        "fringe": ["#2f5f9e", "#2f8fbf", "#39c5cf", "#7ee0b5", "#f0c05a", "#ff8a5c", "#ff5f6d"],
        "accent": "#39c5cf", "hot": "#ff8a5c",
    },
    "light": {
        "bg": "#fbfaf7", "edge": "#e4e0d8", "fg": "#1f2328", "muted": "#5b6470",
        "faint": "#eeeae2", "speckle": "#4a5563",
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


def header(theme):
    c = THEMES[theme]
    w, h = 1280, 400
    cx, cy = 1000, 206
    levels = [1.2 + 0.3 * i for i in range(18)]
    paths = fringe_paths(cx, cy, scale=1150, levels=levels, t_half=-0.35)

    rng = random.Random(7)
    speckle = []
    for _ in range(340):
        x, y = rng.uniform(640, w - 20), rng.uniform(20, h - 20)
        speckle.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rng.uniform(0.7, 1.7):.2f}" '
                       f'opacity="{rng.uniform(0.10, 0.28):.2f}"/>')

    fringes = []
    n = len(paths)
    for i, d in enumerate(paths):
        t = i / (n - 1)
        fringes.append(
            f'<path class="f" d="{d}" stroke="{ramp(c["fringe"], t)}" stroke-width="{2.4 - 1.0 * t:.2f}" '
            f'pathLength="1" style="animation-delay:{0.15 + 0.07 * i:.2f}s,{2.6 + 0.22 * i:.2f}s"/>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="t d">
<title id="t">Shaurya Attreya</title>
<desc id="d">Photoelastic fringes around a loaded crack tip, computed from the Williams series.</desc>
<style>
.f {{ fill: none; stroke-linejoin: round; animation: draw 2.4s cubic-bezier(.2,.7,.2,1) both, glow 7s ease-in-out infinite; }}
@keyframes draw {{ from {{ stroke-dasharray: 1; stroke-dashoffset: 1; }} to {{ stroke-dasharray: 1; stroke-dashoffset: 0; }} }}
@keyframes glow {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: .35; }} }}
.up {{ animation: up 1s cubic-bezier(.2,.7,.2,1) both; }}
@keyframes up {{ from {{ opacity: 0; transform: translateY(10px); }} to {{ opacity: 1; transform: none; }} }}
.ring {{ transform-box: fill-box; transform-origin: center; animation: ring 2.8s ease-out 2.2s infinite both; }}
@keyframes ring {{ 0% {{ transform: scale(.4); opacity: .9; }} 100% {{ transform: scale(2.6); opacity: 0; }} }}
{REDUCED_MOTION}
</style>
<defs>
  <clipPath id="card"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="20"/></clipPath>
  <linearGradient id="fade" x1="0" x2="1" y1="0" y2="0">
    <stop offset="0.50" stop-color="#fff" stop-opacity="0"/>
    <stop offset="0.68" stop-color="#fff" stop-opacity="1"/>
  </linearGradient>
  <mask id="m"><rect width="{w}" height="{h}" fill="url(#fade)"/></mask>
  <radialGradient id="hot"><stop offset="0" stop-color="{c["hot"]}" stop-opacity=".35"/><stop offset="1" stop-color="{c["hot"]}" stop-opacity="0"/></radialGradient>
  <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse">
    <path d="M32 0H0V32" fill="none" stroke="{c["faint"]}" stroke-width="1"/>
  </pattern>
</defs>
<g clip-path="url(#card)">
  <rect width="{w}" height="{h}" fill="{c["bg"]}"/>
  <rect width="{w}" height="{h}" fill="url(#grid)"/>
  <circle cx="{cx}" cy="{cy}" r="70" fill="url(#hot)"/>
  <g mask="url(#m)">
    <g fill="{c["speckle"]}">{"".join(speckle)}</g>
    <g>{"".join(fringes)}</g>
    <line x1="{cx - 340}" y1="{cy}" x2="{cx}" y2="{cy}" stroke="{c["bg"]}" stroke-width="7" stroke-linecap="round"/>
    <line x1="{cx - 340}" y1="{cy}" x2="{cx}" y2="{cy}" stroke="{c["fg"]}" stroke-width="1.6" stroke-linecap="round" opacity=".85"/>
  </g>
  <circle class="ring" cx="{cx}" cy="{cy}" r="9" fill="none" stroke="{c["hot"]}" stroke-width="1.5"/>
  <g stroke="{c["fg"]}" stroke-width="1.4">
    <line x1="{cx - 16}" y1="{cy}" x2="{cx - 6}" y2="{cy}"/><line x1="{cx + 6}" y1="{cy}" x2="{cx + 16}" y2="{cy}"/>
    <line x1="{cx}" y1="{cy - 16}" x2="{cx}" y2="{cy - 6}"/><line x1="{cx}" y1="{cy + 6}" x2="{cx}" y2="{cy + 16}"/>
  </g>
  <line x1="{cx + 12}" y1="{cy + 12}" x2="{cx + 120}" y2="{cy + 120}" stroke="{c["muted"]}" stroke-width="1" opacity=".7"/>
  <text x="{cx + 126}" y="{cy + 135}" font-family="{MONO}" font-size="15" fill="{c["muted"]}">crack tip</text>

  <g font-family="{SANS}">
    <text class="up" x="72" y="118" font-family="{MONO}" font-size="17" letter-spacing="2.5" fill="{c["accent"]}">PHYSICS-INFORMED ML · FRACTURE · FLUIDS</text>
    <text class="up" style="animation-delay:.12s" x="68" y="196" font-size="74" font-weight="700" letter-spacing="-1.5" fill="{c["fg"]}">Shaurya Attreya</text>
    <text class="up" style="animation-delay:.24s" x="72" y="250" font-size="27" fill="{c["muted"]}">I teach neural networks some physics,</text>
    <text class="up" style="animation-delay:.32s" x="72" y="288" font-size="27" fill="{c["muted"]}">then try to catch them being wrong.</text>
    <text class="up" style="animation-delay:.44s" x="72" y="346" font-family="{MONO}" font-size="17" fill="{c["muted"]}" opacity=".8">σᵢⱼ = K_I / √(2πr) · fᵢⱼ(θ) + T δ₁ᵢδ₁ⱼ</text>
  </g>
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
        for name, fn in (("header", header), ("metrics", metrics), ("flow", flow)):
            (OUT / f"{name}-{theme}.svg").write_text(fn(theme), encoding="utf-8")
    print("wrote", sorted(p.name for p in OUT.glob("*.svg")))
