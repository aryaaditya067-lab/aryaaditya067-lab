"""Profile pictures in the watch-face style. Run: python3 make_avatar.py, then rsvg-convert to PNG."""
import math
import os

from make_watch import (MINT, OLED_FG, OLED_MUTED, arc_text, centered, defs_common, disp_bold, num, semi, ticks)

S = 1000
C = S / 2


def base(uid):
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{S}" height="{S}" viewBox="0 0 {S} {S}" fill="none">']
    o.append(f'<defs>{defs_common(uid)}'
             f'<radialGradient id="halo{uid}" cx="50%" cy="50%" r="50%"><stop offset="0.55" stop-color="{MINT}" stop-opacity="0.18"/>'
             f'<stop offset="1" stop-color="{MINT}" stop-opacity="0"/></radialGradient>'
             f'<filter id="big{uid}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="14" result="b"/>'
             f'<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>')
    o.append(f'<rect width="{S}" height="{S}" fill="#000"/>')
    o.append(f'<circle cx="{C}" cy="{C}" r="498" fill="url(#bz{uid})"/>')
    o.append(f'<circle cx="{C}" cy="{C}" r="488" fill="#14181d"/>')
    o.append(f'<path d="{ticks(C, C, 480, 60, 5, 30, 14)}" stroke="#6b737d" stroke-width="5" stroke-linecap="round"/>')
    o.append(f'<circle cx="{C}" cy="{C}" r="425" fill="#0a0c0f"/>')
    o.append(f'<circle cx="{C}" cy="{C}" r="415" fill="url(#scr{uid})"/>')
    r = 392
    o.append(f'<circle cx="{C}" cy="{C}" r="{r}" stroke="#161b21" stroke-width="14"/>')
    circ = 2 * math.pi * r
    o.append(f'<circle cx="{C}" cy="{C}" r="{r}" stroke="{MINT}" stroke-width="14" stroke-linecap="round" '
             f'transform="rotate(-90 {C} {C})" stroke-dasharray="{num(circ * 0.74)} {num(circ)}" filter="url(#glow{uid})"/>')
    # end-of-arc dot
    a = 2 * math.pi * 0.74
    o.append(f'<circle cx="{num(C + r * math.sin(a))}" cy="{num(C - r * math.cos(a))}" r="15" fill="{OLED_FG}"/>')
    return o


def monogram():
    o = base('m')
    o.append(f'<circle cx="{C}" cy="{C}" r="300" fill="url(#halom)"/>')
    w1 = disp_bold.width('A', 330)
    gap = 10
    x = C - (2 * w1 + gap) / 2
    y = C + 118
    o.append(f'<path d="{disp_bold.path("A", 330, x, y)}" fill="{OLED_FG}"/>')
    o.append(f'<path d="{disp_bold.path("A", 330, x + w1 + gap, y)}" fill="{MINT}"/>')
    o.append(f'<path d="{arc_text(semi, "ADITYA  ARYA", 30, 330, C, C, 0, 0.28)}" fill="{OLED_MUTED}"/>')
    o.append(f'<path d="{centered(semi, "WEAR OS DEV", 26, C, C + 228, 0.3)}" fill="{OLED_MUTED}"/>')
    o.append('</svg>')
    return ''.join(o)


def orb():
    o = base('o')
    o.append(f'<circle cx="{C}" cy="{C}" r="330" fill="url(#haloo)"/>')
    g = []
    for k in range(3):
        a = math.radians(k * 120)
        x, y = C + 150 * math.sin(a), C - 150 * math.cos(a)
        bx, by = C + 70 * math.sin(a), C - 70 * math.cos(a)
        g.append(f'<path d="M{C} {C}L{num(bx)} {num(by)}" stroke="{MINT}" stroke-width="26" stroke-linecap="round"/>')
        g.append(f'<circle cx="{num(x)}" cy="{num(y)}" r="86" stroke="{MINT}" stroke-width="24"/>')
        g.append(f'<circle cx="{num(x)}" cy="{num(y)}" r="30" fill="{OLED_FG}"/>')
    g.append(f'<circle cx="{C}" cy="{C}" r="54" fill="{MINT}"/><circle cx="{C}" cy="{C}" r="20" fill="#000"/>')
    o.append(f'<g transform="rotate(12 {C} {C})" filter="url(#bigo)">{"".join(g)}</g>')
    o.append('</svg>')
    return ''.join(o)


if __name__ == '__main__':
    out = '/tmp/avatar'
    os.makedirs(out, exist_ok=True)
    for name, fn in (('avatar-monogram', monogram), ('avatar-orb', orb)):
        with open(os.path.join(out, name + '.svg'), 'w') as f:
            f.write(fn())
    print('ok')
