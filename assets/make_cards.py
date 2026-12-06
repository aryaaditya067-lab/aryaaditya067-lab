"""Project cards for the profile README (light and dark SVG), text drawn as Inter paths.
Run: python3 make_cards.py"""
import os

from make_header import Face

THEMES = {
    'light': dict(fg='#1f2328', muted='#59636e', line='#d1d9e0', bg='#f6f8fa', pill='#eaeef2', live='#1a7f37'),
    'dark': dict(fg='#f0f6fc', muted='#9198a1', line='#3d444d', bg='#151b23', pill='#262c36', live='#3fb950'),
}
LANG = {'Kotlin': '#A97BFF', 'TypeScript': '#3178C6', 'JavaScript': '#F1E05A', 'Java': '#B07219', 'Windows': '#00A4EF'}

CARDS = [
    ('fidgetorb', 'Fidget Orb', 'Kotlin', False,
     'Fidget toys and ten games for the Galaxy Watch, including a first-person 3D zombie shooter drawn without a game engine.',
     ['Kotlin', 'Compose', 'Wear OS']),
    ('rxguard', 'RxGuard', 'JavaScript', True,
     'Locks a pharmacy bill until every antibiotic in it is verified, and turns sales data into an outbreak early warning.',
     ['React', 'Firebase', 'Tailwind']),
    ('saferoute', 'SafeRoute', 'Java', True,
     'Navigation that compares the fastest, balanced and safest routes, using recent crime news on the map.',
     ['Next.js', 'Spring Boot', 'MongoDB']),
    ('mark', 'Mark', 'Kotlin', False,
     'An offline-first AI assistant across Android, Wear OS and Windows, controlled by voice.',
     ['Kotlin', 'Compose', 'Firebase', 'Groq']),
    ('lyric', 'Lyric Constellation', 'Windows', False,
     'A live synced-lyrics wallpaper for Windows that follows whatever song is playing.',
     ['Windows', 'Gumroad']),
    ('drainsafe', 'DrainSafe', 'TypeScript', True,
     'A drain monitoring console for water level, gas and flow sensors, fed live by an ESP32 over Bluetooth.',
     ['React', 'TypeScript', 'ESP32']),
]

W, H = 420, 178
bold = Face('InterDisplay-SemiBold.otf')
reg = Face('Inter-Regular.otf')
med = Face('Inter-Medium.otf')


def wrap(text, size, width):
    lines, cur = [], ''
    for word in text.split():
        t = (cur + ' ' + word).strip()
        if reg.width(t, size) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = word
    lines.append(cur)
    return lines


def card(c, name, lang, live, desc, tags):
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{name}. {desc}">']
    o.append(f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="14" fill="{c["bg"]}" stroke="{c["line"]}"/>')
    o.append(f'<circle cx="28" cy="36" r="6" fill="{LANG[lang]}"/>')
    o.append(f'<path d="{bold.path(name, 21, 44, 43)}" fill="{c["fg"]}"/>')
    if live:
        lw = med.width('LIVE', 10.5) + 22
        x = W - 22 - lw
        o.append(f'<rect x="{x:.1f}" y="24" width="{lw:.1f}" height="22" rx="11" fill="none" stroke="{c["live"]}"/>')
        o.append(f'<circle cx="{x + 11:.1f}" cy="35" r="3" fill="{c["live"]}"><animate attributeName="opacity" values="1;0.25;1" dur="2s" repeatCount="indefinite"/></circle>')
        o.append(f'<path d="{med.path("LIVE", 10.5, x + 18, 39, tracking=0.06)}" fill="{c["live"]}"/>')
    for i, line in enumerate(wrap(desc, 14.5, W - 52)[:3]):
        o.append(f'<path d="{reg.path(line, 14.5, 28, 74 + i * 21)}" fill="{c["muted"]}"/>')
    x = 28
    for t in tags:
        tw = med.width(t, 11.5) + 20
        o.append(f'<rect x="{x:.1f}" y="{H - 38}" width="{tw:.1f}" height="22" rx="11" fill="{c["pill"]}"/>')
        o.append(f'<path d="{med.path(t, 11.5, x + 10, H - 23)}" fill="{c["fg"]}"/>')
        x += tw + 8
    o.append('</svg>')
    return ''.join(o)


if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(os.path.join(here, 'cards'), exist_ok=True)
    for slug, name, lang, live, desc, tags in CARDS:
        for t, c in THEMES.items():
            with open(os.path.join(here, 'cards', f'{slug}-{t}.svg'), 'w') as f:
                f.write(card(c, name, lang, live, desc, tags))
    print('ok')
