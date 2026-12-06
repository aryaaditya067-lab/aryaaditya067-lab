"""Watch-face theme for the profile README: hero watch (light/dark), round project tiles
and a status card. All text is drawn as Inter vector paths. Run: python3 make_watch.py"""
import math
import os

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

from make_header import Face

HERE = os.path.dirname(os.path.abspath(__file__))
MINT = '#FF7A1A'
OLED_FG = '#F5F7FA'
OLED_MUTED = '#8B949E'
OLED_FAINT = '#3A4048'

THEMES = {
    'light': dict(fg='#1f2328', muted='#59636e', faint='#818b98', accent='#c2410c'),
    'dark': dict(fg='#f0f6fc', muted='#9198a1', faint='#6e7681', accent=MINT),
}

disp_bold = Face('InterDisplay-Bold.otf')
disp_semi = Face('InterDisplay-SemiBold.otf')
disp_med = Face('InterDisplay-Medium.otf')
reg = Face('Inter-Regular.otf')
med = Face('Inter-Medium.otf')
semi = Face('Inter-SemiBold.otf')


def num(v):
    return ('%.2f' % v).rstrip('0').rstrip('.')


def centered(face, text, size, cx, y, tracking=0.0):
    w = face.width(text, size) + tracking * size * max(len(text) - 1, 0)
    return face.path(text, size, cx - w / 2, y, tracking=tracking)


def arc_text(face, text, size, r, cx, cy, center_deg=0.0, tracking=0.0):
    """Text along the inside top of a circle, centred on center_deg (0 = top, clockwise)."""
    infos, pos = face.shape(text)
    s = size / face.upem
    adv = [p.x_advance + tracking * face.upem for p in pos]
    total = sum(adv) * s
    start = math.radians(center_deg) - total / r / 2
    pen = SVGPathPen(face.gs, ntos=num)
    x = 0.0
    for info, a in zip(infos, adv):
        th = start + (x + a * s / 2) / r
        c, sn = math.cos(th), math.sin(th)
        px, py = cx + r * math.sin(th), cy - r * math.cos(th)
        ah = a / 2
        tp = TransformPen(pen, (s * c, s * sn, s * sn, -s * c, px - s * ah * c, py - s * ah * sn))
        face.gs[face.order[info.codepoint]].draw(tp)
        x += a * s
    return pen.getCommands()


def arc_path(cx, cy, r, a0, a1):
    """Clockwise arc from angle a0 to a1 in degrees (0 = top)."""
    p0 = (cx + r * math.sin(math.radians(a0)), cy - r * math.cos(math.radians(a0)))
    p1 = (cx + r * math.sin(math.radians(a1)), cy - r * math.cos(math.radians(a1)))
    large = 1 if (a1 - a0) % 360 > 180 else 0
    return f'M{num(p0[0])} {num(p0[1])}A{r} {r} 0 {large} 1 {num(p1[0])} {num(p1[1])}'


def ticks(cx, cy, r_out, n, long_every, long_len, short_len):
    d = []
    for k in range(n):
        a = k * 2 * math.pi / n
        ln = long_len if k % long_every == 0 else short_len
        r0 = r_out - ln
        d.append(f'M{num(cx + r0 * math.sin(a))} {num(cy - r0 * math.cos(a))}'
                 f'L{num(cx + r_out * math.sin(a))} {num(cy - r_out * math.cos(a))}')
    return ''.join(d)


def defs_common(uid):
    return (f'<radialGradient id="scr{uid}" cx="50%" cy="38%" r="70%">'
            f'<stop offset="0" stop-color="#0d1218"/><stop offset="1" stop-color="#000"/></radialGradient>'
            f'<linearGradient id="bz{uid}" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="#5b636d"/><stop offset="0.35" stop-color="#2a3038"/>'
            f'<stop offset="0.65" stop-color="#1a1e24"/><stop offset="1" stop-color="#4a525c"/></linearGradient>'
            f'<filter id="glow{uid}" x="-50%" y="-50%" width="200%" height="200%">'
            f'<feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/>'
            f'<feMergeNode in="SourceGraphic"/></feMerge></filter>')


# ---------------------------------------------------------------- hero

def watch(cx, cy, uid):
    """Galaxy Watch Classic style: lugs, rotating bezel, two buttons, OLED face."""
    o = []
    # strap stubs fading out
    o.append(f'<linearGradient id="strapT{uid}" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#22272e"/>'
             f'<stop offset="1" stop-color="#22272e" stop-opacity="0"/></linearGradient>')
    o.append(f'<linearGradient id="strapB{uid}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#22272e"/>'
             f'<stop offset="1" stop-color="#22272e" stop-opacity="0"/></linearGradient>')
    o.append(f'<rect x="{cx - 92}" y="{cy - 238}" width="184" height="80" rx="10" fill="url(#strapT{uid})"/>')
    o.append(f'<rect x="{cx - 92}" y="{cy + 158}" width="184" height="80" rx="10" fill="url(#strapB{uid})"/>')
    for sx in (-1, 1):
        for sy in (-1, 1):
            x = cx + sx * 78 - (34 if sx < 0 else 0)
            y = cy + sy * 150 - (40 if sy < 0 else 0)
            o.append(f'<rect x="{x}" y="{y}" width="34" height="40" rx="10" fill="#2d333b"/>')
    # buttons
    o.append(f'<rect x="{cx + 184}" y="{cy - 66}" width="14" height="34" rx="5" fill="#3a414a"/>')
    o.append(f'<rect x="{cx + 184}" y="{cy + 32}" width="14" height="34" rx="5" fill="#3a414a"/>')
    # case and bezel
    o.append(f'<circle cx="{cx}" cy="{cy}" r="190" fill="url(#bz{uid})"/>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="186" fill="#14181d"/>')
    bez = [f'<path d="{ticks(cx, cy, 181, 60, 5, 0, 6)}" stroke="#7d8590" stroke-width="2" stroke-linecap="round"/>']
    for k in range(1, 12):
        a = k * 30
        lab = str(k * 5)
        bez.append(f'<path d="{arc_text(semi, lab, 14, 167, cx, cy, a)}" fill="#9aa3ad"/>')
    bez.append(f'<path d="M{cx - 7} {cy - 176}L{cx + 7} {cy - 176}L{cx} {cy - 163}Z" fill="{MINT}"/>')
    o.append(f'<g>{"".join(bez)}<animateTransform attributeName="transform" type="rotate" '
             f'values="0 {cx} {cy};-30 {cx} {cy};-30 {cx} {cy};0 {cx} {cy};0 {cx} {cy}" keyTimes="0;0.07;0.5;0.57;1" '
             f'dur="9s" repeatCount="indefinite" calcMode="spline" '
             f'keySplines="0.3 0 0.2 1;0 0 1 1;0.3 0 0.2 1;0 0 1 1"/></g>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="150" fill="#0a0c0f" stroke="#262c33" stroke-width="2"/>')
    # screen
    R = 146
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="url(#scr{uid})"/>')
    o.append(f'<path d="{ticks(cx, cy, R - 4, 60, 5, 7, 3)}" stroke="{OLED_FAINT}" stroke-width="1.6" stroke-linecap="round"/>')
    # seconds: a mint arc that sweeps once a minute
    o.append(f'<g><circle cx="{cx}" cy="{cy - R + 10}" r="4" fill="{MINT}" filter="url(#glow{uid})"/>'
             f'<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" '
             f'dur="60s" repeatCount="indefinite"/></g>')
    o.append(f'<path d="{arc_text(semi, "WEAR OS  ·  ANDROID  ·  WEB", 11, 120, cx, cy, 0, 0.14)}" fill="{OLED_MUTED}"/>')
    # time
    w21 = disp_semi.width('21', 66)
    w47 = disp_semi.width('47', 66)
    gap = 26
    tx = cx - (w21 + gap + w47) / 2
    ty = cy - 4
    o.append(f'<path d="{disp_semi.path("21", 66, tx, ty)}" fill="{OLED_FG}"/>')
    o.append(f'<path d="{disp_semi.path("47", 66, tx + w21 + gap, ty)}" fill="{OLED_FG}"/>')
    colx = tx + w21 + gap / 2
    o.append(f'<g fill="{MINT}"><circle cx="{num(colx)}" cy="{ty - 36}" r="4.5"/><circle cx="{num(colx)}" cy="{ty - 14}" r="4.5"/>'
             f'<animate attributeName="opacity" values="1;1;0.15;0.15" keyTimes="0;0.5;0.5;1" dur="2s" repeatCount="indefinite"/></g>')
    o.append(f'<path d="{centered(med, "BENGALURU", 12, cx, cy + 22, 0.22)}" fill="{OLED_MUTED}"/>')
    # complications: three rings
    comps = [(-62, '6', 'APPS', 0.75), (0, '3', 'LIVE', 0.5), (62, '10', 'GAMES', 1.0)]
    for i, (dx, val, lab, frac) in enumerate(comps):
        x, y, r = cx + dx, cy + 76, 25
        o.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="#1d242c" stroke-width="4"/>')
        circ = 2 * math.pi * r
        on = circ * frac
        o.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{MINT}" stroke-width="4" stroke-linecap="round" '
                 f'transform="rotate(-90 {x} {y})" stroke-dasharray="{num(on)} {num(circ)}">'
                 f'<animate attributeName="stroke-dasharray" dur="7s" repeatCount="indefinite" begin="{i * 0.25}s" '
                 f'values="0 {num(circ)};{num(on)} {num(circ)};{num(on)} {num(circ)};0 {num(circ)}" keyTimes="0;0.18;0.9;1" '
                 f'calcMode="spline" keySplines="0.2 0.7 0.3 1;0 0 1 1;0.5 0 1 1"/></circle>')
        o.append(f'<path d="{centered(disp_semi, val, 17, x, y + 6)}" fill="{OLED_FG}"/>')
        o.append(f'<path d="{centered(semi, lab, 8.5, x, y + r + 16, 0.16)}" fill="{OLED_MUTED}"/>')
    # glass sheen
    o.append(f'<path d="M{cx - 120} {cy - 70}A140 140 0 0 1 {cx + 60} {cy - 132}" stroke="#fff" stroke-opacity="0.05" '
             f'stroke-width="22" fill="none" stroke-linecap="round"/>')
    return ''.join(o)


def hero(theme):
    c = THEMES[theme]
    W, H = 1200, 500
    uid = 'h' + theme[0]
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" fill="none" role="img" '
         f'aria-label="Aditya Arya, Android and Wear OS developer. I build 3D games for my watch, Android apps in Kotlin and web apps in React.">']
    o.append(f'<defs>{defs_common(uid)}</defs>')
    o.append(watch(260, 250, uid))

    x0 = 540
    o.append(f'<path d="{semi.path("HELLO, I AM", 15, x0 + 2, 150, tracking=0.22)}" fill="{c["accent"]}"/>')
    o.append(f'<path d="{disp_bold.path("Aditya Arya", 100, x0, 248)}" fill="{c["fg"]}"/>')
    o.append(f'<path d="{disp_med.path("Android & Wear OS developer", 32, x0 + 3, 302)}" fill="{c["muted"]}"/>')

    lead = 'I build '
    phrases = ['3D games for my watch.', 'Android apps in Kotlin.', 'web apps in React.']
    size, by = 27, 362
    lw = reg.width(lead, size)
    px = x0 + 3 + lw
    o.append(f'<path d="{reg.path(lead, size, x0 + 3, by)}" fill="{c["faint"]}"/>')
    kt = '0;0.09;0.28;0.333;0.423;0.613;0.666;0.756;0.946;1'
    defs = []
    for i, t in enumerate(phrases):
        w = reg.width(t, size)
        vals = ['0'] * 10
        vals[i * 3 + 1] = vals[i * 3 + 2] = num(w + 2)
        defs.append(f'<clipPath id="tc{uid}{i}"><rect x="{num(px)}" y="{by - 34}" height="46" width="0">'
                    f'<animate attributeName="width" dur="12s" repeatCount="indefinite" keyTimes="{kt}" values="{";".join(vals)}"/>'
                    f'</rect></clipPath>')
        o.append(f'<path d="{reg.path(t, size, px, by)}" fill="{c["fg"]}" clip-path="url(#tc{uid}{i})"/>')
    cur = []
    for i in range(10):
        seg = min(i // 3, 2)
        cur.append(num(px) if i == 9 or i % 3 == 0 else num(px + reg.width(phrases[seg], size) + 4))
    o.append(f'<rect y="{by - 25}" width="3" height="30" rx="1.5" fill="{c["accent"]}" x="{num(px)}">'
             f'<animate attributeName="x" dur="12s" repeatCount="indefinite" keyTimes="{kt}" values="{";".join(cur)}"/>'
             f'<animate attributeName="opacity" dur="1s" repeatCount="indefinite" values="1;1;0;0" keyTimes="0;0.5;0.5;1"/></rect>')
    o.insert(2, f'<defs>{"".join(defs)}</defs>')
    o.append('</svg>')
    return ''.join(o)


# ---------------------------------------------------------------- project tiles

def icon(kind, cx, cy):
    s = f'stroke="{MINT}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round" fill="none"'
    if kind == 'spinner':
        g = []
        for k in range(3):
            a = math.radians(k * 120)
            x, y = cx + 19 * math.sin(a), cy - 19 * math.cos(a)
            g.append(f'<circle cx="{num(x)}" cy="{num(y)}" r="11" {s}/><circle cx="{num(x)}" cy="{num(y)}" r="3.5" fill="{MINT}"/>')
        g.append(f'<circle cx="{cx}" cy="{cy}" r="6" fill="{MINT}"/>')
        return (f'<g>{"".join(g)}<animateTransform attributeName="transform" type="rotate" values="0 {cx} {cy};720 {cx} {cy};720 {cx} {cy}" '
                f'keyTimes="0;0.55;1" dur="5s" repeatCount="indefinite" calcMode="spline" keySplines="0.25 0.6 0.35 1;0 0 1 1"/></g>')
    if kind == 'pill':
        return (f'<g transform="rotate(-40 {cx} {cy})"><rect x="{cx - 14}" y="{cy - 32}" width="28" height="64" rx="14" {s}/>'
                f'<path d="M{cx - 14} {cy}H{cx + 14}" {s}/><rect x="{cx - 12.4}" y="{cy + 1.6}" width="24.8" height="28.8" rx="12.4" '
                f'fill="{MINT}" fill-opacity="0.7"/></g>'
                f'<g><circle cx="{cx + 26}" cy="{cy + 22}" r="12" fill="#000" stroke="{MINT}" stroke-width="3"/>'
                f'<path d="M{cx + 20.5} {cy + 22}l4 4l7 -8" stroke="{MINT}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;0.3;0.4;0.9;1" dur="4s" repeatCount="indefinite"/></g>')
    if kind == 'route':
        d = f'M{cx - 30} {cy + 28}C{cx - 30} {cy + 4} {cx + 4} {cy + 12} {cx + 4} {cy - 6}S{cx + 28} {cy - 16} {cx + 28} {cy - 24}'
        return (f'<path d="{d}" stroke="{OLED_FAINT}" stroke-width="3.2" stroke-linecap="round" fill="none"/>'
                f'<path d="{d}" {s} stroke-dasharray="7 7"><animate attributeName="stroke-dashoffset" from="28" to="0" dur="1.2s" '
                f'repeatCount="indefinite"/></path><circle cx="{cx - 30}" cy="{cy + 28}" r="4.5" fill="{MINT}"/>'
                f'<path d="M{cx + 28} {cy - 22}c-7 -8 -11 -12 -11 -18a11 11 0 0 1 22 0c0 6 -4 10 -11 18z" fill="{MINT}"/>'
                f'<circle cx="{cx + 28}" cy="{cy - 40}" r="4" fill="#000"/>')
    if kind == 'voice':
        g = []
        hs = [14, 30, 46, 30, 14]
        for k, h in enumerate(hs):
            x = cx - 28 + k * 14
            lo, hi = num(h * 0.45), num(h)
            g.append(f'<rect x="{x - 2.6}" width="5.2" rx="2.6" fill="{MINT}" y="{num(cy - h / 2)}" height="{h}">'
                     f'<animate attributeName="height" values="{hi};{lo};{hi}" dur="{0.9 + k * 0.13:.2f}s" repeatCount="indefinite"/>'
                     f'<animate attributeName="y" values="{num(cy - h / 2)};{num(cy - h * 0.225)};{num(cy - h / 2)}" '
                     f'dur="{0.9 + k * 0.13:.2f}s" repeatCount="indefinite"/></rect>')
        return ''.join(g)
    if kind == 'lyric':
        g = [f'<path d="M{cx - 6} {cy + 18}V{cy - 22}L{cx + 18} {cy - 28}V{cy + 10}" {s}/>'
             f'<ellipse cx="{cx - 13}" cy="{cy + 19}" rx="8.5" ry="6.5" fill="{MINT}"/>'
             f'<ellipse cx="{cx + 11}" cy="{cy + 11}" rx="8.5" ry="6.5" fill="{MINT}"/>']
        for k, (dx, dy, r) in enumerate([(-30, -22, 3.2), (32, -8, 2.6), (-26, 30, 2.2), (30, 30, 3)]):
            g.append(f'<circle cx="{cx + dx}" cy="{cy + dy}" r="{r}" fill="{MINT}">'
                     f'<animate attributeName="opacity" values="0.2;1;0.2" dur="{1.6 + k * 0.5:.1f}s" repeatCount="indefinite"/></circle>')
        return ''.join(g)
    if kind == 'drop':
        d = f'M{cx} {cy - 34}C{cx - 6} {cy - 22} {cx - 26} {cy - 4} {cx - 26} {cy + 10}a26 26 0 0 0 52 0C{cx + 26} {cy - 4} {cx + 6} {cy - 22} {cx} {cy - 34}Z'
        wave = ''.join(f'q5 -5 10 0t10 0' for _ in range(6))
        return (f'<clipPath id="dropc"><path d="{d}"/></clipPath>'
                f'<g clip-path="url(#dropc)"><path d="M{cx - 60} {cy + 8}{wave}V{cy + 40}H{cx - 60}Z" fill="{MINT}" fill-opacity="0.7">'
                f'<animateTransform attributeName="transform" type="translate" values="0 2;20 -4;0 2" dur="3s" repeatCount="indefinite"/></path></g>'
                f'<path d="{d}" {s}/>')
    return ''


TILES = [
    ('fidgetorb', 'Fidget Orb', 'WEAR OS', False, 'spinner', 'Ten games and a 3D zombie shooter for the watch', 'KOTLIN · COMPOSE'),
    ('rxguard', 'RxGuard', 'WEB', True, 'pill', 'Checks every antibiotic before a pharmacy bill', 'REACT · FIREBASE'),
    ('saferoute', 'SafeRoute', 'WEB', True, 'route', 'Picks the safest route, not just the fastest', 'NEXT.JS · SPRING'),
    ('mark', 'Mark', 'ANDROID', False, 'voice', 'An offline voice assistant for phone, watch and PC', 'KOTLIN · GROQ'),
    ('lyric', 'Lyric Constellation', 'WINDOWS', False, 'lyric', 'Live synced lyrics as your desktop wallpaper', 'WINDOWS'),
    ('drainsafe', 'DrainSafe', 'WEB', True, 'drop', 'Live drain sensors streamed from an ESP32', 'REACT · ESP32'),
]


def wrap(face, text, size, width):
    lines, cur = [], ''
    for word in text.split():
        t = (cur + ' ' + word).strip()
        if face.width(t, size) <= width or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = word
    lines.append(cur)
    return lines


def tile(i, slug, name, platform, live, kind, hook, stack):
    W = H = 400
    cx = cy = 200
    uid = 't%d' % i
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" fill="none" role="img" '
         f'aria-label="{name}. {hook}.">']
    o.append(f'<defs>{defs_common(uid)}</defs>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="194" fill="url(#bz{uid})"/>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="189" fill="#14181d"/>')
    o.append(f'<path d="{ticks(cx, cy, 186, 60, 5, 9, 4)}" stroke="#5d656f" stroke-width="2" stroke-linecap="round"/>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="170" fill="#0a0c0f"/>')
    R = 166
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="url(#scr{uid})"/>')
    # progress ring that draws itself in, staggered per tile
    r = R - 9
    circ = 2 * math.pi * r
    on = circ * (0.62 + 0.06 * i)
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke="#151b21" stroke-width="5"/>')
    o.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" stroke="{MINT}" stroke-width="5" stroke-linecap="round" '
             f'transform="rotate(-90 {cx} {cy})" stroke-dasharray="{num(on)} {num(circ)}">'
             f'<animate attributeName="stroke-dasharray" dur="8s" begin="{i * 0.35:.2f}s" repeatCount="indefinite" '
             f'values="0 {num(circ)};{num(on)} {num(circ)};{num(on)} {num(circ)};0 {num(circ)}" keyTimes="0;0.2;0.9;1" '
             f'calcMode="spline" keySplines="0.2 0.7 0.3 1;0 0 1 1;0.5 0 1 1"/></circle>')
    # top label: platform, plus a live dot
    label = platform + ('  ·  LIVE' if live else '')
    o.append(f'<path d="{arc_text(semi, label, 12.5, 132, cx, cy, 0, 0.16)}" fill="{MINT if live else OLED_MUTED}"/>')
    o.append(icon(kind, cx, cy - 58))
    size = 31 if disp_semi.width(name, 31) < 270 else 25
    o.append(f'<path d="{centered(disp_semi, name, size, cx, cy + 22)}" fill="{OLED_FG}"/>')
    for k, line in enumerate(wrap(reg, hook, 16.5, 236)[:2]):
        o.append(f'<path d="{centered(reg, line, 16.5, cx, cy + 54 + k * 22)}" fill="{OLED_MUTED}"/>')
    o.append(f'<path d="{centered(semi, stack, 11.5, cx, cy + 118, 0.16)}" fill="{MINT}"/>')
    o.append(f'<path d="M{cx - 110} {cy - 95}A150 150 0 0 1 {cx + 40} {cy - 150}" stroke="#fff" stroke-opacity="0.045" '
             f'stroke-width="20" stroke-linecap="round"/>')
    o.append('</svg>')
    return ''.join(o).replace('id="dropc"', f'id="dropc{uid}"').replace('url(#dropc)', f'url(#dropc{uid})')


# ---------------------------------------------------------------- status card

def status():
    W, H = 1200, 132
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" fill="none" role="img" '
         f'aria-label="Right now: learning data structures and algorithms in C++. Based in Bengaluru, India. Open to internships.">']
    o.append(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="66" fill="#05070a" stroke="#2a3139" stroke-width="2"/>')
    items = [('NOW LEARNING', 'DSA in C++', 'code'), ('BASED IN', 'Bengaluru, India', 'pin'), ('OPEN TO', 'Internships', 'spark')]
    colw = (W - 80) / 3
    for k, (lab, val, ic) in enumerate(items):
        x = 40 + k * colw
        icx, icy = x + 44, H / 2
        o.append(f'<circle cx="{num(icx)}" cy="{icy}" r="30" fill="#1f130a" stroke="{MINT}" stroke-opacity="0.35" stroke-width="2"/>')
        s = f'stroke="{MINT}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"'
        if ic == 'code':
            o.append(f'<path d="M{num(icx - 6)} {icy - 9}l-9 9l9 9M{num(icx + 6)} {icy - 9}l9 9l-9 9" {s}/>')
        elif ic == 'pin':
            o.append(f'<path d="M{num(icx)} {icy + 14}c-8 -9 -12 -14 -12 -20a12 12 0 0 1 24 0c0 6 -4 11 -12 20z" {s}/>'
                     f'<circle cx="{num(icx)}" cy="{icy - 6}" r="4" fill="{MINT}"/>')
        else:
            o.append(f'<circle cx="{num(icx)}" cy="{icy}" r="6" fill="{MINT}">'
                     f'<animate attributeName="r" values="6;8;6" dur="2s" repeatCount="indefinite"/></circle>'
                     f'<circle cx="{num(icx)}" cy="{icy}" r="6" stroke="{MINT}" stroke-width="2">'
                     f'<animate attributeName="r" values="7;22" dur="2s" repeatCount="indefinite"/>'
                     f'<animate attributeName="opacity" values="0.9;0" dur="2s" repeatCount="indefinite"/></circle>')
        o.append(f'<path d="{semi.path(lab, 12, x + 92, H / 2 - 8, tracking=0.18)}" fill="{OLED_MUTED}"/>')
        o.append(f'<path d="{disp_semi.path(val, 25, x + 91, H / 2 + 22)}" fill="{OLED_FG}"/>')
        if k < 2:
            o.append(f'<path d="M{num(x + colw - 6)} 38V{H - 38}" stroke="#20262d" stroke-width="2"/>')
    o.append('</svg>')
    return ''.join(o)


# ---------------------------------------------------------------- tools card

TOOL_ROWS = [
    ('WRIST & PHONE', ['Kotlin', 'Jetpack Compose', 'Wear OS', 'Android Studio', 'Firebase']),
    ('WEB', ['TypeScript', 'React', 'Next.js', 'Tailwind CSS']),
    ('BACKEND & MORE', ['Java', 'Spring Boot', 'MongoDB', 'C++', 'Python', 'Git']),
]


def tools():
    W, rowh, pad = 1200, 66, 34
    H = pad * 2 + rowh * len(TOOL_ROWS) - 14
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" fill="none" role="img" '
         f'aria-label="Tools: ' + '; '.join(', '.join(r[1]) for r in TOOL_ROWS) + '.">']
    o.append(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="34" fill="#05070a" stroke="#2a3139" stroke-width="2"/>')
    for k, (lab, items) in enumerate(TOOL_ROWS):
        y = pad + k * rowh
        o.append(f'<path d="{semi.path(lab, 12, 52, y + 30, tracking=0.18)}" fill="{OLED_MUTED}"/>')
        x = 250
        for j, t in enumerate(items):
            tw = med.width(t, 18) + 52
            o.append(f'<rect x="{num(x)}" y="{y + 4}" width="{num(tw)}" height="44" rx="22" fill="#11161c" stroke="#262d35" stroke-width="1.5"/>')
            o.append(f'<circle cx="{num(x + 22)}" cy="{y + 26}" r="5" fill="{MINT}">'
                     f'<animate attributeName="opacity" values="1;0.35;1" dur="3s" begin="{(k * 5 + j) * 0.25:.2f}s" repeatCount="indefinite"/></circle>')
            o.append(f'<path d="{med.path(t, 18, x + 36, y + 32)}" fill="{OLED_FG}"/>')
            x += tw + 12
    o.append('</svg>')
    return ''.join(o)


if __name__ == '__main__':
    for t in THEMES:
        with open(os.path.join(HERE, f'hero-{t}.svg'), 'w') as f:
            f.write(hero(t))
    os.makedirs(os.path.join(HERE, 'tiles'), exist_ok=True)
    for i, row in enumerate(TILES):
        with open(os.path.join(HERE, 'tiles', f'{row[0]}.svg'), 'w') as f:
            f.write(tile(i, *row))
    with open(os.path.join(HERE, 'status.svg'), 'w') as f:
        f.write(status())
    with open(os.path.join(HERE, 'tools.svg'), 'w') as f:
        f.write(tools())
    print('ok')
