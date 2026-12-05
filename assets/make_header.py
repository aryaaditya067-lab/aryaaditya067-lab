"""Builds the profile header (light and dark SVG) with text drawn as vector paths in Inter,
so it looks the same on every device. Run: python3 make_header.py"""
import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

FONT_DIR = '/usr/share/fonts/opentype/inter/'
W, H = 1200, 300

THEMES = {
    'light': dict(fg='#1f2328', muted='#59636e', faint='#818b98', line='#d1d9e0', accent='#1a7f37'),
    'dark': dict(fg='#f0f6fc', muted='#9198a1', faint='#6e7681', line='#3d444d', accent='#3fb950'),
}


class Face:
    def __init__(self, name):
        path = FONT_DIR + name
        self.tt = TTFont(path)
        self.gs = self.tt.getGlyphSet()
        self.upem = self.tt['head'].unitsPerEm
        blob = hb.Blob.from_file_path(path)
        self.hbf = hb.Font(hb.Face(blob))
        self.order = self.tt.getGlyphOrder()

    def shape(self, text):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hbf, buf, {'kern': True, 'liga': True})
        return buf.glyph_infos, buf.glyph_positions

    def width(self, text, size):
        _, pos = self.shape(text)
        return sum(p.x_advance for p in pos) * size / self.upem

    def path(self, text, size, x, y, tracking=0.0):
        infos, pos = self.shape(text)
        s = size / self.upem
        pen = SVGPathPen(self.gs, ntos=lambda v: ('%.1f' % v).rstrip('0').rstrip('.'))
        cx = 0.0
        for info, p in zip(infos, pos):
            name = self.order[info.codepoint]
            tp = TransformPen(pen, (s, 0, 0, -s, x + (cx + p.x_offset) * s, y - p.y_offset * s))
            self.gs[name].draw(tp)
            cx += p.x_advance + tracking * self.upem
        return pen.getCommands()


bold = Face('InterDisplay-Bold.otf')
medium = Face('InterDisplay-Medium.otf')
regular = Face('Inter-Regular.otf')

NAME = 'Aditya Arya'
ROLE = 'Android & Wear OS developer'
LEAD = 'I build '
PHRASES = ['3D games for my watch.', 'Android apps in Kotlin.', 'web apps in React.']


def build(theme):
    c = THEMES[theme]
    x0 = 4
    name_d = bold.path(NAME, 92, x0, 128)
    role_d = medium.path(ROLE, 34, x0 + 2, 184)
    lead_w = regular.width(LEAD, 29)
    lead_d = regular.path(LEAD, 29, x0 + 2, 248)
    px = x0 + 2 + lead_w
    phrase_d = [regular.path(t, 29, px, 248) for t in PHRASES]
    phrase_w = [regular.width(t, 29) for t in PHRASES]

    # typing loop: each phrase types in, holds, then is erased; 12 s for all three
    kt = '0;0.09;0.28;0.333;0.423;0.613;0.666;0.756;0.946;1'
    clips = []
    for i, w in enumerate(phrase_w):
        vals = ['0'] * 10
        a = i * 3
        vals[a + 1] = vals[a + 2] = '%.1f' % (w + 2)
        clips.append(';'.join(vals))
    cur = []
    for i in range(10):
        seg = min(i // 3, 2)
        within = i % 3
        if i == 9:
            cur.append('%.1f' % px)
        elif within == 0:
            cur.append('%.1f' % px)
        else:
            cur.append('%.1f' % (px + phrase_w[seg] + 4))
    cur_vals = ';'.join(cur)

    out = []
    out.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
               f'aria-label="Aditya Arya. Android and Wear OS developer. I build 3D games for my watch, Android apps in Kotlin and web apps in React.">')
    out.append('<defs>')
    for i, w in enumerate(phrase_w):
        out.append(f'<clipPath id="c{i}"><rect x="{px:.1f}" y="210" height="50" width="0">'
                   f'<animate attributeName="width" dur="12s" repeatCount="indefinite" keyTimes="{kt}" values="{clips[i]}"/>'
                   f'</rect></clipPath>')
    out.append('</defs>')
    out.append(f'<path d="{name_d}" fill="{c["fg"]}"/>')
    out.append(f'<path d="{role_d}" fill="{c["muted"]}"/>')
    out.append(f'<path d="{lead_d}" fill="{c["faint"]}"/>')
    for i, d in enumerate(phrase_d):
        out.append(f'<path d="{d}" fill="{c["fg"]}" clip-path="url(#c{i})"/>')
    out.append(f'<rect y="223" width="3" height="30" rx="1.5" fill="{c["accent"]}" x="{px:.1f}">'
               f'<animate attributeName="x" dur="12s" repeatCount="indefinite" keyTimes="{kt}" values="{cur_vals}"/>'
               f'<animate attributeName="opacity" dur="1s" repeatCount="indefinite" values="1;1;0;0" keyTimes="0;0.5;0.5;1"/>'
               f'</rect>')

    # a Galaxy Watch with a turning bezel and a fidget spinner on its face
    cx, cy = 1040, 150
    out.append(f'<g transform="translate({cx} {cy})" fill="none" stroke-linecap="round">')
    out.append(f'<rect x="113" y="-52" width="14" height="30" rx="6" fill="{c["line"]}"/>')
    out.append(f'<rect x="113" y="22" width="14" height="30" rx="6" fill="{c["line"]}"/>')
    out.append(f'<circle r="120" stroke="{c["fg"]}" stroke-width="3"/>')
    ticks = []
    for k in range(24):
        import math
        a = k * math.pi * 2 / 24
        r0, r1 = (103, 113) if k % 6 == 0 else (106, 112)
        ticks.append(f'M{r0 * math.cos(a):.1f} {r0 * math.sin(a):.1f}L{r1 * math.cos(a):.1f} {r1 * math.sin(a):.1f}')
    out.append(f'<g><path d="{"".join(ticks)}" stroke="{c["muted"]}" stroke-width="2.5"/>'
               f'<animateTransform attributeName="transform" type="rotate" values="0;15;15;0;0" keyTimes="0;0.08;0.5;0.58;1" '
               f'dur="8s" repeatCount="indefinite" calcMode="spline" keySplines="0.3 0 0.2 1;0 0 1 1;0.3 0 0.2 1;0 0 1 1"/></g>')
    out.append(f'<circle r="97" stroke="{c["line"]}" stroke-width="2"/>')
    arms = []
    for k in range(3):
        a = k * math.pi * 2 / 3 - math.pi / 2
        ax, ay = 44 * math.cos(a), 44 * math.sin(a)
        arms.append(f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="21" stroke="{c["fg"]}" stroke-width="3"/>'
                    f'<circle cx="{ax:.1f}" cy="{ay:.1f}" r="7" fill="{c["muted"]}"/>')
        bx, by = 22 * math.cos(a), 22 * math.sin(a)
        arms.append(f'<path d="M0 0L{bx:.1f} {by:.1f}" stroke="{c["fg"]}" stroke-width="3"/>')
    out.append(f'<g>{"".join(arms)}<circle r="16" fill="{c["accent"]}"/><circle r="6" fill="{c["fg"]}"/>'
               f'<animateTransform attributeName="transform" type="rotate" values="0;900;1080;1080" keyTimes="0;0.45;0.75;1" '
               f'dur="6s" repeatCount="indefinite" calcMode="spline" keySplines="0.2 0.7 0.4 1;0.3 0.5 0.4 1;0 0 1 1"/></g>')
    out.append('</g>')
    out.append('</svg>')
    return ''.join(out)


if __name__ == '__main__':
    import os
    here = os.path.dirname(os.path.abspath(__file__))
    for t in THEMES:
        with open(os.path.join(here, f'header-{t}.svg'), 'w') as f:
            f.write(build(t))
    print('ok')
