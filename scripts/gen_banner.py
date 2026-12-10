"""Gera assets/space-banner.svg — banner animado: aurora boreal, estrelas,
gestão de projetos e engenharia mecânica.

    python scripts/gen_banner.py assets/space-banner.svg "SEU NOME"

Easter eggs com física/engenharia de verdade:
  * o satélite laranja percorre a elipse de transferência no tempo dado pela
    equação de Kepler (rápido no perigeu, lento no apogeu);
  * os períodos dos três satélites obedecem à 3ª lei de Kepler (T ∝ a^1.5);
  * as engrenagens (z = 18 e z = 12, módulo 3) giram na razão i = 1,5 e
    os dentes engrenam de verdade;
  * o anel verde no polo norte da Terra é o oval auroral (~67° de latitude);
  * a constelação é o Cruzeiro do Sul, nas posições relativas reais.
"""
import math
import random
import sys

W, H = 1200, 400
CX, CY = 902, 204          # centro da Terra no banner
TILT = -8                  # rotação do plano orbital (graus)
K = 0.40                   # sin(elevação da câmera)
RE = 44
R1, R2 = 85, 225           # LEO e GEO (px, fora de escala)
A = (R1 + R2) / 2
E = (R2 - R1) / (R2 + R1)
B = math.sqrt(R1 * R2)
T_TRANSFER = 9.0
T_LEO = T_TRANSFER * (R1 / A) ** 1.5
T_GEO = T_TRANSFER * (R2 / A) ** 1.5

CYAN = "#38E1FF"
GREEN = "#3DFFA8"
TEAL = "#2DD4BF"
VIOLET = "#A78BFA"
ORANGE = "#FF8A3D"
TXT = "#EEF4FF"
MUTED = "#93ABD3"
DIM = "#53709A"
LINE = "#1E3557"

MONO = "'JetBrains Mono','SFMono-Regular',Menlo,Consolas,'DejaVu Sans Mono','Liberation Mono',monospace"
SANS = "'Segoe UI','Helvetica Neue',Helvetica,Arial,sans-serif"


def f(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def rot(x, y, deg=TILT):
    t = math.radians(deg)
    return (x * math.cos(t) - y * math.sin(t), x * math.sin(t) + y * math.cos(t))


def to_canvas(x, y):
    rx, ry = rot(x, y)
    return CX + rx, CY + ry


# ------------------------------------------------------------------ órbitas
def kepler_E(M, e):
    Ek = M if e < 0.8 else math.pi
    for _ in range(50):
        Ek -= (Ek - e * math.sin(Ek) - M) / (1 - e * math.cos(Ek))
    return Ek


def orbit_samples(a, e, n=120):
    pts = []
    for i in range(n + 1):
        M = 2 * math.pi * i / n
        Ek = kepler_E(M, e)
        nu = 2 * math.atan2(math.sqrt(1 + e) * math.sin(Ek / 2), math.sqrt(1 - e) * math.cos(Ek / 2))
        r = a * (1 - e * math.cos(Ek))
        pts.append((-r * math.cos(nu), r * math.sin(nu) * K))
    return pts


def motion(pts, dur):
    d = [0.0]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        d.append(d[-1] + math.hypot(x1 - x0, y1 - y0))
    kp = ";".join(f"{v / d[-1]:.4f}" for v in d)
    kt = ";".join(f"{i / (len(pts) - 1):.4f}" for i in range(len(pts)))
    path = "M" + " L".join(f"{f(x)} {f(y)}" for x, y in pts)
    return (f'<animateMotion dur="{dur:.3f}s" repeatCount="indefinite" calcMode="linear" '
            f'keyPoints="{kp}" keyTimes="{kt}" path="{path}"/>')


# ------------------------------------------------------------------ Terra
def sphere_proj(lat, lon, R=RE):
    alpha = math.asin(K)
    px = R * math.cos(lat) * math.sin(lon)
    py = R * math.cos(lat) * math.cos(lon)
    h = R * math.sin(lat)
    vis = py * math.cos(alpha) + h * math.sin(alpha) > 0
    return px, py * math.sin(alpha) - h * math.cos(alpha), vis


def polyline_visible(samples):
    segs, cur = [], []
    for x, y, v in samples:
        if v:
            cur.append((x, y))
        elif cur:
            segs.append(cur)
            cur = []
    if cur:
        segs.append(cur)
    return ["M" + " L".join(f"{f(x)} {f(y)}" for x, y in s) for s in segs if len(s) > 1]


def globe_lines():
    out = []
    for lat_deg in (-60, -30, 0, 30, 60):
        lat = math.radians(lat_deg)
        out += polyline_visible([sphere_proj(lat, math.radians(t)) for t in range(0, 361, 6)])
    for lon_deg in range(0, 180, 30):
        lon = math.radians(lon_deg + 15)
        out += polyline_visible([sphere_proj(math.radians(t), lon) for t in range(-90, 271, 6)])
    return out


def aurora_oval():
    lat = math.radians(67)
    return polyline_visible([sphere_proj(lat, math.radians(t)) for t in range(0, 361, 4)])


# ------------------------------------------------------------------ aurora
def aurora_curtain(seed, base0, base1, height, amp, n=48):
    """3 quadros-chave de uma cortina de aurora (mesma estrutura de path -> morph)."""
    rnd = random.Random(seed)
    waves = [(rnd.uniform(260, 520), rnd.uniform(0, 6.28)), (rnd.uniform(120, 220), rnd.uniform(0, 6.28))]
    frames = []
    for k in range(3):
        shift = k * 2.1
        bottom, top = [], []
        for i in range(n + 1):
            x = -60 + (W + 120) * i / n
            t = x / W
            base = base0 + (base1 - base0) * t - 38 * math.sin(math.pi * t)
            y = base + amp * math.sin(2 * math.pi * x / waves[0][0] + waves[0][1] + shift) \
                + amp * 0.45 * math.sin(2 * math.pi * x / waves[1][0] + waves[1][1] - shift * 1.3)
            h = height * (0.75 + 0.35 * math.sin(2 * math.pi * x / 380 + shift * 0.8 + seed))
            bottom.append((x, y))
            top.append((x, y - h))
        edge = "M" + " L".join(f"{f(x)} {f(y)}" for x, y in bottom)
        body = edge + " L" + " L".join(f"{f(x)} {f(y)}" for x, y in reversed(top)) + "Z"
        frames.append((body, edge))
    return frames


def aurora_svg():
    layers = [
        # seed, base esq, base dir, altura, amplitude, opacidade, duração
        (3, 158, 100, 125, 14, 0.55, 23),
        (11, 136, 78, 110, 12, 0.85, 17),
        (7, 114, 60, 90, 9, 0.65, 13),
    ]
    out = []
    for i, (seed, b0, b1, hgt, amp, op, dur) in enumerate(layers):
        fr = aurora_curtain(seed, b0, b1, hgt, amp)
        body_vals = ";".join([fr[0][0], fr[1][0], fr[2][0], fr[0][0]])
        edge_vals = ";".join([fr[0][1], fr[1][1], fr[2][1], fr[0][1]])
        spl = 'calcMode="spline" keyTimes="0;0.33;0.66;1" keySplines=".45 0 .55 1;.45 0 .55 1;.45 0 .55 1"'
        out.append(
            f'<g opacity="{op}" class="breath" style="animation-duration:{dur * 0.6:.1f}s">'
            f'<path d="{fr[0][0]}" fill="url(#aur{i % 2})"><animate attributeName="d" dur="{dur}s" repeatCount="indefinite" {spl} values="{body_vals}"/></path>'
            f'<path d="{fr[0][1]}" fill="none" stroke="{GREEN}" stroke-width="{3 - i * 0.6:.1f}" stroke-opacity=".9">'
            f'<animate attributeName="d" dur="{dur}s" repeatCount="indefinite" {spl} values="{edge_vals}"/></path>'
            f'</g>'
        )
    return "\n".join(out)


# ------------------------------------------------------------------ estrelas
def stars():
    rnd = random.Random(42)
    s = []
    for i in range(150):
        x, y = rnd.uniform(20, W - 20), rnd.uniform(20, H - 50)
        r = rnd.choice([0.5, 0.6, 0.7, 0.8, 0.9, 1.1, 1.3])
        o = rnd.uniform(0.25, 0.9)
        extra = ""
        if i % 6 == 0:
            extra = (f' class="tw" style="animation-duration:{rnd.uniform(2.2, 5.5):.1f}s;'
                     f'animation-delay:-{rnd.uniform(0, 5):.1f}s"')
        s.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{r}" fill="#E8F3FF" opacity="{o:.2f}"{extra}/>')
    for x, y, c in [(468, 54, CYAN), (1100, 312, VIOLET), (782, 46, "#fff"), (360, 186, TEAL), (1040, 92, "#fff")]:
        s.append(f'<g class="tw" style="animation-duration:3.4s"><path d="M{x} {y - 6}V{y + 6}M{x - 6} {y}H{x + 6}" '
                 f'stroke="{c}" stroke-width=".8"/><circle cx="{x}" cy="{y}" r="1.4" fill="#fff"/></g>')
    return "\n".join(s)


def crux(cx, cy, scale=9.5):
    """Cruzeiro do Sul — posições relativas reais (AR/Dec J2000), leste à esquerda."""
    stars_ = {  # nome: (AR horas, Dec graus, magnitude)
        "α": (12.4433, -63.099, 0.8), "β": (12.7953, -59.689, 1.25), "γ": (12.5194, -57.113, 1.6),
        "δ": (12.2524, -58.749, 2.8), "ε": (12.3563, -60.401, 3.6),
    }
    ra0, dec0 = 12.50, -60.2
    pos = {}
    for k, (ra, dec, mag) in stars_.items():
        x = -(ra - ra0) * 15 * math.cos(math.radians(dec)) * scale
        y = -(dec - dec0) * scale
        pos[k] = (cx + x, cy + y, mag)
    line = lambda a, b: f'M{f(pos[a][0])} {f(pos[a][1])}L{f(pos[b][0])} {f(pos[b][1])}'
    out = [f'<path d="{line("γ", "α")}{line("β", "δ")}" stroke="{MUTED}" stroke-width=".8" stroke-opacity=".6" stroke-dasharray="2 3"/>']
    for k, (x, y, mag) in pos.items():
        r = max(1.0, 3.1 - 0.55 * mag)
        out.append(f'<circle cx="{f(x)}" cy="{f(y)}" r="{r + 3:.1f}" fill="#BFE9FF" opacity=".18" filter="url(#halo)"/>'
                   f'<circle cx="{f(x)}" cy="{f(y)}" r="{r:.1f}" fill="#fff" class="tw" '
                   f'style="animation-duration:{2.6 + mag:.1f}s;animation-delay:-{mag:.1f}s"/>')
    lx, ly = cx + 26, cy + 36
    out.append(f'<text x="{f(lx)}" y="{f(ly)}" font-family="{MONO}" font-size="8.5" letter-spacing="1.5" fill="{DIM}">CRUX</text>')
    return "\n".join(out)


# ------------------------------------------------------------------ engrenagens
def gear_path(z, m, hole):
    r = m * z / 2
    ra, rf = r + m, r - 1.25 * m
    p = 2 * math.pi / z
    pts = []
    for i in range(z):
        a0 = i * p
        for frac, rad in ((0.00, rf), (0.14, rf), (0.225, ra), (0.395, ra), (0.48, rf), (1.0, rf)):
            if frac == 1.0:
                continue
            a = a0 + frac * p
            pts.append((rad * math.cos(a), rad * math.sin(a)))
    d = "M" + " L".join(f"{f(x)} {f(y)}" for x, y in pts) + "Z"
    d += f"M{hole} 0A{hole} {hole} 0 1 0 {-hole} 0A{hole} {hole} 0 1 0 {hole} 0Z"
    return d, r


def gears(cx, cy, ang_deg=-42):
    m, z1, z2 = 3, 18, 12
    d1, r1 = gear_path(z1, m, 6)
    d2, r2 = gear_path(z2, m, 4.5)
    a = m * (z1 + z2) / 2 + 0.6              # distância entre centros = 45 mm (+ folga)
    t = math.radians(ang_deg)
    c2 = (cx + a * math.cos(t), cy + a * math.sin(t))
    # fase: dente da roda 1 na linha de centros, vão da roda 2 de frente pra ele
    ph1 = math.degrees(t) - 0.31 * 360 / z1
    ph2 = math.degrees(t) + 180 - 0.31 * 360 / z2 + 180 / z2
    T1 = 18.0
    T2 = T1 * z2 / z1
    g = []
    for (x, y), dd, r, ph, T, sgn, col in (((cx, cy), d1, r1, ph1, T1, 1, CYAN), (c2, d2, r2, ph2, T2, -1, VIOLET)):
        g.append(
            f'<g transform="translate({f(x)} {f(y)})">'
            f'<circle r="{r}" fill="none" stroke="{col}" stroke-opacity=".5" stroke-width=".7" stroke-dasharray="3 3"/>'
            f'<g><path d="{dd}" fill="{col}" fill-opacity=".07" fill-rule="evenodd" stroke="{col}" stroke-width="1.1" stroke-opacity=".85"/>'
            f'<path d="M-3 0H3M0 -3V3" stroke="{col}" stroke-width=".8"/>'
            f'<animateTransform attributeName="transform" type="rotate" from="{f(ph)}" to="{f(ph + sgn * 360)}" dur="{T}s" repeatCount="indefinite"/></g></g>'
        )
    g.append(f'<path d="M{f(cx)} {f(cy)}L{f(c2[0])} {f(c2[1])}" stroke="{MUTED}" stroke-width=".6" stroke-dasharray="1 2" opacity=".6"/>')
    return "\n".join(g), c2


def sub_t(base, s, size=8, dy=3):
    return f'{base}<tspan dy="{dy}" font-size="{size}">{s}</tspan><tspan dy="-{dy}">'


# ------------------------------------------------------------------ gantt
def gantt():
    PX0, PX1, NC = 232, 540, 8
    cw = (PX1 - PX0) / NC
    rows = [
        ("Requisitos", 0.0, 2.2, GREEN),
        ("Projeto mecânico", 1.6, 4.6, CYAN),
        ("Site &amp; app", 3.4, 6.6, VIOLET),
        ("Testes &amp; integração", 5.6, 7.3, TEAL),
    ]
    ys = [248, 267, 286, 305]
    out = []
    # cabeçalho de sprints + grade
    for c in range(NC):
        x = PX0 + (c + 0.5) * cw
        out.append(f'<text x="{f(x)}" y="230" text-anchor="middle" font-family="{MONO}" font-size="8.5" fill="{DIM}">S{c + 1}</text>')
    grid = "".join(f"M{f(PX0 + c * cw)} 235V328" for c in range(NC + 1))
    out.append(f'<path d="{grid}" stroke="{LINE}" stroke-width=".8" stroke-dasharray="1 3"/>')
    bars_bg, bars_fg = [], []
    for (lab, s, e, col), y in zip(rows, ys):
        x0, x1 = PX0 + s * cw, PX0 + e * cw
        out.append(f'<text x="72" y="{y + 4}" font-family="{MONO}" font-size="11" fill="{MUTED}">{lab}</text>')
        bars_bg.append(f'<rect x="{f(x0)}" y="{y - 4.5}" width="{f(x1 - x0)}" height="9" rx="4.5" fill="{col}" fill-opacity=".12" stroke="{col}" stroke-opacity=".7"/>')
        bars_fg.append(f'<rect x="{f(x0)}" y="{y - 4.5}" width="{f(x1 - x0)}" height="9" rx="4.5" fill="{col}" fill-opacity=".85"/>')
    # marco de lançamento
    my = 324
    mx = PX0 + 7.7 * cw
    out.append(f'<text x="72" y="{my + 4}" font-family="{MONO}" font-size="11" fill="{ORANGE}">Lançamento</text>')
    out.append(f'<path d="M{f(mx)} {my - 6}L{f(mx + 6)} {my}L{f(mx)} {my + 6}L{f(mx - 6)} {my}Z" fill="{ORANGE}"/>')
    out.append(f'<circle cx="{f(mx)}" cy="{my}" r="6" fill="none" stroke="{ORANGE}" class="ping"/>')
    out.append(f'<text x="{f(mx - 12)}" y="{my + 4}" text-anchor="end" font-family="{MONO}" font-size="9" fill="{ORANGE}">T-0</text>')
    out += bars_bg
    dur = 24
    out.append(f'<clipPath id="prog"><rect x="{PX0}" y="230" width="0" height="100">'
               f'<animate attributeName="width" from="0" to="{PX1 - PX0}" dur="{dur}s" repeatCount="indefinite"/></rect></clipPath>')
    out.append(f'<g clip-path="url(#prog)">{"".join(bars_fg)}</g>')
    # linha HOJE
    out.append(
        f'<g><path d="M0 236V330" stroke="{ORANGE}" stroke-width="1.3"/><path d="M-4 233H4L0 238Z" fill="{ORANGE}"/>'
        f'<text x="5" y="241" font-family="{MONO}" font-size="8" letter-spacing="1" fill="{ORANGE}">HOJE</text>'
        f'<animateTransform attributeName="transform" type="translate" from="{PX0} 0" to="{PX1} 0" dur="{dur}s" repeatCount="indefinite"/></g>'
    )
    return "\n".join(out)


def build(name="SEU NOME"):
    title_size = min(62, round(445 / (0.78 * len(name)), 1))
    leo = orbit_samples(R1, 0.0)
    geo = orbit_samples(R2, 0.0)
    trn = orbit_samples(A, E)
    globe = "\n".join(f'<path d="{d}"/>' for d in globe_lines())
    oval = "".join(f'<path d="{d}"/>' for d in aurora_oval())
    gear_svg, _ = gears(600, 312, -36)

    tick_items = [
        ("SPRINT", "12/16"), ("SPI", "1,05"), ("CPI", "1,07"), ("MARCO", "LANÇAMENTO T-14 d"),
        ("σ = F/A", "150 MPa"), ("i = z₁/z₂", "1,5"), ("ÍNDICE Kp", "6 · AURORA VISÍVEL"),
        ("ALT", "408 km"), ("V", "7,67 km/s"), ("Δv LEO→GEO", "3,85 km/s"), ("STATUS", "NOMINAL"),
    ]
    tick = "".join(f'<tspan fill="{DIM}">{k} </tspan><tspan fill="{GREEN if i % 3 == 0 else CYAN if i % 3 == 1 else VIOLET}">{v}</tspan>'
                   f'<tspan fill="{ORANGE}">  ▸  </tspan>' for i, (k, v) in enumerate(tick_items))
    TL = 1300

    leo_pt = (-R1 * math.cos(math.radians(55)), R1 * math.sin(math.radians(55)) * K)
    geo_pt = (-R2 * math.cos(math.radians(-38)), -R2 * math.sin(math.radians(38)) * K)
    lx, ly = to_canvas(*leo_pt)
    gx, gy = to_canvas(*geo_pt)

    zones, ticks = [], []
    for i in range(6):
        x = 16 + (i + 0.5) * (W - 32) / 6
        zones.append(f'<text x="{f(x)}" y="11.5" text-anchor="middle">{i + 1}</text>')
        zones.append(f'<text x="{f(x)}" y="{H - 4}" text-anchor="middle">{i + 1}</text>')
    for j, ch in enumerate("ABC"):
        y = 16 + (j + 0.5) * (H - 32) / 3 + 3
        zones.append(f'<text x="8" y="{f(y)}" text-anchor="middle">{ch}</text>')
        zones.append(f'<text x="{W - 8}" y="{f(y)}" text-anchor="middle">{ch}</text>')
    for x in range(16, W - 15, 20):
        L = 6 if (x - 16) % 100 == 0 else 3
        ticks.append(f"M{x} 16v{L}M{x} {H - 16}v-{L}")
    for y in range(16, H - 15, 20):
        L = 6 if (y - 16) % 100 == 0 else 3
        ticks.append(f"M16 {y}h{L}M{W - 16} {y}h-{L}")

    small_gear, _ = gear_path(10, 1.4, 2.2)
    dim_y = 106
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">
<title id="t">{name} — gestão de projetos, engenharia mecânica, web e espaço</title>
<desc id="d">Banner animado em estilo de desenho técnico sob uma aurora boreal: céu estrelado com o Cruzeiro do Sul, um plano de missão em formato de Gantt com a linha de hoje avançando, engrenagens engrenando e um diagrama de transferência de Hohmann da LEO para a GEO com o oval auroral no polo norte da Terra.</desc>
<defs>
<style>
.tw{{animation:tw 4s ease-in-out infinite alternate}}
@keyframes tw{{from{{opacity:.15}}to{{opacity:1}}}}
.breath{{animation:br 9s ease-in-out infinite alternate}}
@keyframes br{{from{{opacity:.35}}to{{opacity:.9}}}}
.tick{{animation:tk 52s linear infinite}}
@keyframes tk{{from{{transform:translateX(0)}}to{{transform:translateX(-{TL}px)}}}}
.ping{{animation:pg 2.4s ease-out infinite;transform-box:fill-box;transform-origin:center}}
@keyframes pg{{from{{transform:scale(.5);opacity:.9}}to{{transform:scale(2.4);opacity:0}}}}
.glow{{animation:gl 3.2s ease-in-out infinite alternate}}
@keyframes gl{{from{{opacity:.45}}to{{opacity:1}}}}
@media (prefers-reduced-motion:reduce){{.tw,.breath,.tick,.ping,.glow{{animation:none}}}}
</style>
<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#060A1C"/><stop offset=".6" stop-color="#050916"/><stop offset="1" stop-color="#070C1A"/></linearGradient>
<radialGradient id="neb1" cx=".75" cy=".52" r=".42"><stop offset="0" stop-color="#1373A8" stop-opacity=".22"/><stop offset="1" stop-color="#1373A8" stop-opacity="0"/></radialGradient>
<radialGradient id="neb2" cx=".1" cy=".05" r=".55"><stop offset="0" stop-color="#5B3FC4" stop-opacity=".22"/><stop offset="1" stop-color="#5B3FC4" stop-opacity="0"/></radialGradient>
<linearGradient id="aur0" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{VIOLET}" stop-opacity="0"/><stop offset=".45" stop-color="{VIOLET}" stop-opacity=".30"/><stop offset=".78" stop-color="{TEAL}" stop-opacity=".45"/><stop offset="1" stop-color="{GREEN}" stop-opacity=".85"/></linearGradient>
<linearGradient id="aur1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E879F9" stop-opacity="0"/><stop offset=".5" stop-color="{VIOLET}" stop-opacity=".22"/><stop offset=".85" stop-color="{GREEN}" stop-opacity=".55"/><stop offset="1" stop-color="{GREEN}" stop-opacity=".95"/></linearGradient>
<pattern id="rays" width="53" height="{H}" patternUnits="userSpaceOnUse">
  <rect width="53" height="{H}" fill="#fff" opacity=".5"/>
  <rect x="3" width="4" height="{H}" fill="#fff"/><rect x="11" width="2" height="{H}" fill="#fff" opacity=".7"/>
  <rect x="21" width="7" height="{H}" fill="#fff" opacity=".85"/><rect x="34" width="3" height="{H}" fill="#fff"/>
  <rect x="44" width="5" height="{H}" fill="#fff" opacity=".6"/>
  <animateTransform attributeName="patternTransform" type="translate" from="0 0" to="53 0" dur="11s" repeatCount="indefinite"/>
</pattern>
<filter id="rayblur" x="-5%" y="0" width="110%" height="100%"><feGaussianBlur stdDeviation="2.6 0"/></filter>
<mask id="raymask"><rect x="-80" y="-20" width="{W + 160}" height="{H + 40}" fill="url(#rays)" filter="url(#rayblur)"/></mask>
<filter id="soft" x="-10%" y="-40%" width="120%" height="180%"><feGaussianBlur stdDeviation="5"/></filter>
<filter id="softer" x="-10%" y="-40%" width="120%" height="180%"><feGaussianBlur stdDeviation="14"/></filter>
<filter id="halo" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.2"/></filter>
<pattern id="g1" width="20" height="20" patternUnits="userSpaceOnUse"><path d="M20 0H0V20" fill="none" stroke="#12233F" stroke-width=".6"/></pattern>
<pattern id="g2" width="100" height="100" patternUnits="userSpaceOnUse" x="16" y="16"><path d="M100 0H0V100" fill="none" stroke="#1A3156" stroke-width=".9"/></pattern>
<linearGradient id="gfade" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity=".3"/><stop offset=".55" stop-color="#fff" stop-opacity=".8"/><stop offset="1" stop-color="#fff" stop-opacity=".55"/></linearGradient>
<mask id="gm"><rect width="{W}" height="{H}" fill="url(#gfade)"/></mask>
<radialGradient id="earth" cx=".36" cy=".32" r=".8"><stop offset="0" stop-color="#1D6A9E"/><stop offset=".55" stop-color="#0C2E4D"/><stop offset="1" stop-color="#05111F"/></radialGradient>
<radialGradient id="atm" r=".5"><stop offset=".80" stop-color="{CYAN}" stop-opacity="0"/><stop offset=".88" stop-color="{CYAN}" stop-opacity=".35"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>
<marker id="arO" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{ORANGE}"/></marker>
<marker id="arD" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 1.5L9 5L0 8.5" fill="none" stroke="{MUTED}" stroke-width="1.4"/></marker>
<clipPath id="card"><rect width="{W}" height="{H}" rx="16"/></clipPath>
<clipPath id="front"><rect x="-400" y="0" width="800" height="300"/></clipPath>
<clipPath id="tclip"><rect x="17" y="352" width="{W - 34}" height="31"/></clipPath>
<g id="orbits" fill="none">
  <path d="M{-R2} 0H{R2}" stroke="{LINE}" stroke-width="1" stroke-dasharray="2 4"/>
  <ellipse rx="{R2}" ry="{f(R2 * K)}" stroke="{VIOLET}" stroke-width="1.1" stroke-dasharray="6 5"/>
  <ellipse rx="{R1}" ry="{f(R1 * K)}" stroke="{CYAN}" stroke-width="1.5"/>
  <ellipse cx="{f((R2 - R1) / 2)}" rx="{f(A)}" ry="{f(B * K)}" stroke="{ORANGE}" stroke-width="1.6" stroke-dasharray="7 4"/>
</g>
<g id="sats">
  <g><circle r="3" fill="{CYAN}"/>{motion(leo, T_LEO)}</g>
  <g><rect x="-3" y="-3" width="6" height="6" fill="{VIOLET}" transform="rotate(45)"/>{motion(geo, T_GEO)}</g>
  <g><circle r="9" fill="{ORANGE}" opacity=".18"/><circle r="3.6" fill="{ORANGE}"/><path d="M-9 0H9" stroke="{ORANGE}" stroke-width="1.4"/>{motion(trn, T_TRANSFER)}</g>
</g>
</defs>

<g clip-path="url(#card)">
<rect width="{W}" height="{H}" fill="url(#bg)"/>
<rect width="{W}" height="{H}" fill="url(#neb1)"/>
<rect width="{W}" height="{H}" fill="url(#neb2)"/>

<!-- aurora boreal -->
<g filter="url(#softer)" opacity=".7">{aurora_svg()}</g>
<g filter="url(#soft)" mask="url(#raymask)">{aurora_svg()}</g>

<g mask="url(#gm)" opacity=".85"><rect width="{W}" height="{H}" fill="url(#g1)"/><rect width="{W}" height="{H}" fill="url(#g2)"/></g>
<g>{stars()}</g>
<g>{crux(752, 74)}</g>

<!-- moldura de desenho técnico -->
<rect x="16" y="16" width="{W - 32}" height="{H - 32}" fill="none" stroke="{LINE}"/>
<path d="{''.join(ticks)}" stroke="#2A4A73" stroke-width="1"/>
<g font-family="{MONO}" font-size="8" fill="#3C5C82">{''.join(zones)}</g>
<path d="M16 40V16H40M{W - 40} 16H{W - 16}V40M{W - 16} {H - 40}V{H - 16}H{W - 40}M40 {H - 16}H16V{H - 40}" fill="none" stroke="{GREEN}" stroke-width="2"/>

<!-- carimbo -->
<g font-family="{MONO}" font-size="9.5" fill="{MUTED}">
  <rect x="{W - 236}" y="28" width="208" height="38" fill="#071022" fill-opacity=".85" stroke="{LINE}"/>
  <path d="M{W - 236} 47H{W - 28}M{W - 132} 28V66" stroke="{LINE}"/>
  <text x="{W - 228}" y="41">PROJETO ENG-001</text><text x="{W - 124}" y="41">REV. B</text>
  <text x="{W - 228}" y="60">SEM ESCALA</text><text x="{W - 124}" y="60" fill="{GREEN}">✓ APROVADO</text>
</g>

<!-- identificação -->
<g transform="translate(62 66)"><path d="{small_gear}" fill="{GREEN}" fill-rule="evenodd"><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="8s" repeatCount="indefinite"/></path></g>
<text x="78" y="70.5" font-family="{MONO}" font-size="12.5" letter-spacing="2.4" fill="{GREEN}">MISSION CONTROL <tspan fill="{DIM}">//</tspan> <tspan fill="{CYAN}">GESTÃO · ENGENHARIA · CÓDIGO</tspan></text>
<text x="54" y="140" font-family="{SANS}" font-size="{title_size}" font-weight="800" letter-spacing="5" fill="{TXT}">{name}</text>
<path d="M56 156H176" stroke="{GREEN}" stroke-width="2.5"/><path d="M180 156H232" stroke="{CYAN}" stroke-width="2.5"/><path d="M236 156H262" stroke="{VIOLET}" stroke-width="2.5"/>
<text x="56" y="184" font-family="{SANS}" font-size="17.5" fill="#B9CCEB" paint-order="stroke" stroke="#050916" stroke-width="4" stroke-linejoin="round">Gerente de projetos · Engenheira mecânica · Sites &amp; apps</text>

<!-- plano de missão -->
<rect x="56" y="206" width="500" height="130" rx="6" fill="#081224" fill-opacity=".86" stroke="{LINE}"/>
<rect x="70" y="199" width="130" height="14" fill="#060B18"/>
<text x="76" y="209.5" font-family="{MONO}" font-size="10" letter-spacing="2" fill="{ORANGE}">PLANO DE MISSÃO</text>
<rect x="404" y="199" width="140" height="14" fill="#060B18"/>
<text x="538" y="209.5" text-anchor="end" font-family="{MONO}" font-size="9.5" fill="{MUTED}">SPI <tspan fill="{GREEN}">1,05</tspan> · CPI <tspan fill="{GREEN}">1,07</tspan></text>
{gantt()}

<!-- engrenagens -->
<g>{gear_svg}</g>
<g font-family="{MONO}" font-size="9" fill="{MUTED}" opacity=".85"><text x="570" y="232">m=3 · z=18/12</text>
<text x="570" y="245">i = z<tspan dy="2" font-size="7">1</tspan><tspan dy="-2">/z</tspan><tspan dy="2" font-size="7">2</tspan><tspan dy="-2"> = 1,5</tspan></text></g>

<!-- diagrama orbital -->
<g transform="translate({CX} {CY}) rotate({TILT})">
  <g opacity=".45"><use href="#orbits"/><use href="#sats"/></g>
  <circle r="{RE + 7}" fill="url(#atm)"/>
  <circle r="{RE}" fill="url(#earth)"/>
  <g fill="none" stroke="{CYAN}" stroke-width=".7" opacity=".35">{globe}</g>
  <g fill="none" stroke="{GREEN}" class="glow"><g stroke-width="5" opacity=".7" filter="url(#halo)">{oval}</g><g stroke-width="1.4">{oval}</g></g>
  <circle r="{RE}" fill="none" stroke="{CYAN}" stroke-opacity=".55" stroke-width="1"/>
  <g clip-path="url(#front)"><use href="#orbits"/><use href="#sats"/></g>
  <circle cx="{-R1}" r="4" fill="none" stroke="{ORANGE}" class="ping"/>
  <circle cx="{R2}" r="4" fill="none" stroke="{ORANGE}" class="ping" style="animation-delay:-1.2s"/>
  <path d="M{-R1 - 9} -2V24" stroke="{ORANGE}" stroke-width="1.6" marker-end="url(#arO)"/>
  <path d="M{R2 + 9} 2V-24" stroke="{ORANGE}" stroke-width="1.6" marker-end="url(#arO)"/>
  <g font-family="{MONO}" fill="{ORANGE}" font-size="13">
    <text x="{-R1 - 46}" y="20">Δv<tspan dy="4" font-size="9.5">1</tspan></text>
    <text x="{R2 + 16}" y="-12">Δv<tspan dy="4" font-size="9.5">2</tspan></text>
  </g>
  <g font-family="{MONO}" font-size="11" fill="{MUTED}">
    <text x="{-R1 + 8}" y="-5">r<tspan dy="3" font-size="8">1</tspan></text>
    <text x="{(RE + R2) / 2 - 6}" y="-5">r<tspan dy="3" font-size="8">2</tspan></text>
  </g>
  <text x="{f((R2 - R1) / 2)}" y="{f(-B * K - 8)}" text-anchor="middle" font-family="{MONO}" font-size="9.5" letter-spacing="1.2" fill="{ORANGE}" opacity=".9">HOHMANN · Δv = 3,85 km/s</text>
  <g stroke="{MUTED}" stroke-width=".8" fill="none" opacity=".75">
    <path d="M{-R1} 6V{dim_y + 6}M{R2} 6V{dim_y + 6}" stroke-dasharray="1 3"/>
    <path d="M{-R1 + 2} {dim_y}H{R2 - 2}" marker-start="url(#arD)" marker-end="url(#arD)"/>
  </g>
  <rect x="{f((R2 - R1) / 2 - 62)}" y="{dim_y - 9}" width="124" height="16" fill="#050913"/>
  <text x="{f((R2 - R1) / 2)}" y="{dim_y + 4}" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{MUTED}">2a = r<tspan dy="3" font-size="8">1</tspan><tspan dy="-3"> + r</tspan><tspan dy="3" font-size="8">2</tspan></text>
</g>

<!-- chamadas com cálculo -->
<g font-family="{MONO}" font-size="10.5" letter-spacing=".8" paint-order="stroke" stroke="#050916" stroke-width="3.5" stroke-linejoin="round">
  <circle cx="{f(lx)}" cy="{f(ly)}" r="2.2" fill="{CYAN}" stroke="none"/>
  <path d="M{f(lx)} {f(ly)}L{f(lx - 32)} {f(ly + 46)}H{f(lx - 158)}" fill="none" stroke="{CYAN}" stroke-width="1" stroke-opacity=".6"/>
  <text x="{f(lx - 158)}" y="{f(ly + 27)}" fill="{CYAN}">LEO · 408 km</text>
  <text x="{f(lx - 158)}" y="{f(ly + 41)}" fill="{MUTED}" font-size="9.5">v = √(μ/r) = 7,67 km/s</text>
  <circle cx="{f(gx)}" cy="{f(gy)}" r="2.2" fill="{VIOLET}" stroke="none"/>
  <path d="M{f(gx)} {f(gy)}L{f(gx - 26)} {f(gy - 24)}H{f(gx - 150)}" fill="none" stroke="{VIOLET}" stroke-width="1" stroke-opacity=".7"/>
  <text x="{f(gx - 150)}" y="{f(gy - 43)}" fill="{VIOLET}">GEO · 35 786 km</text>
  <text x="{f(gx - 150)}" y="{f(gy - 29)}" fill="{MUTED}" font-size="9.5">T = 2π√(a³/μ) = 23,93 h</text>
</g>

<!-- telemetria -->
<path d="M16 352H{W - 16}" stroke="{LINE}"/>
<g clip-path="url(#tclip)">
  <g class="tick" font-family="{MONO}" font-size="12" letter-spacing=".5">
    <text x="24" y="372" textLength="{TL - 8}" lengthAdjust="spacing">{tick}</text>
    <text x="{24 + TL}" y="372" textLength="{TL - 8}" lengthAdjust="spacing">{tick}</text>
  </g>
</g>
</g>
</svg>
'''


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "assets/space-banner.svg"
    name = sys.argv[2] if len(sys.argv) > 2 else "SEU NOME"
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(build(name))
    print(f"ok -> {out}")
