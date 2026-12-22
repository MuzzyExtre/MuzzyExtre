"""Turn the public GitHub calendar into a looping pixel-art music visualizer."""
from datetime import date
from math import ceil, sqrt, cos, sin, pi
from random import Random
from pathlib import Path

FONT = {
    'P': '65644', 'I': '72227', 'N': '9db99', 'K': '55655',
    'A': '25755', 'T': '72222', 'H': '55755', 'E': '74647', 'R': 'e9ea9',
}

def lettering():
    pixels, x = set(), 0
    for letter in 'PINK PANTHER':
        if letter == ' ':
            x += 2
            continue
        width = 4 if letter in "NR" else 3
        for y, row in enumerate(FONT[letter]):
            for dx in range(width):
                if int(row, 16) & (1 << (width - 1 - dx)):
                    pixels.add((x + dx, y + 1))
        x += width + 1
    return pixels, x - 1


def brand_mark():
    """Embed the original digtai.tech favicon so GitHub needs no remote assets."""
    icon = Path(__file__).resolve().parents[2] / "assets" / "digtai-mark.svg"
    svg = icon.read_text(encoding="utf-8").strip()
    return svg.replace('<svg ', '<svg x="-22" y="-20" width="44" height="40" ', 1)


def render(weeks, still=False):
    rng = Random(23)
    pixels, size = lettering()
    n = len(weeks)
    counts = [sum(d['contributionCount'] for d in w['contributionDays']) for w in weeks]
    peak = max(1, max(counts))
    total = sum(counts)
    offset = (n - size) // 2
    width = n * 18 + 96
    end = width - 48
    last = date.fromisoformat(weeks[-1]['contributionDays'][-1]['date'])
    title = f'Pink Panther · Вклады за год — {total} · {last:%d.%m.%Y}'
    css = ["""
    .runner{transform:translateX(120px)}
    .beam,.signature,.flash,.meter{opacity:0}
    @media (prefers-reduced-motion:no-preference){
    .burst{animation:explode 16s ease-out infinite}
    @keyframes explode{0%,68%{transform:scale(.06);opacity:0}69%{opacity:1}78%{transform:scale(1);opacity:0}100%{opacity:0}}
    @keyframes run{0%{transform:translateX(-44px)}68%,100%{transform:translateX(ENDpx)}}
    @keyframes title{0%,67%{opacity:0}73%,89%{opacity:1}97%,100%{opacity:0}}
    @keyframes beat{to{transform:scaleY(.62)}}
    @keyframes jump{to{transform:translateY(-3px)}}
    @keyframes scan{0%,56%{opacity:1}64%,100%{opacity:0}}
    @keyframes blink{to{opacity:.24}}
    .runner{animation:run 16s linear infinite}
    .badge{animation:jump .85s ease-in-out infinite alternate}
    .beam{animation:scan 16s linear infinite}
    .signature{animation:title 16s ease infinite}
    .star{animation:blink 1.8s ease-in-out infinite alternate}
    """.replace('END', str(width+124))]
    sky, grid, letters = [], [], []
    for i in range(88):
        x, y = rng.randrange(12,width-12), rng.randrange(5,105)
        sky.append(f'<circle cx="{x}" cy="{y}" r="{rng.choice([.65,1,1.3])}" fill="#b9c9ff" opacity=".58"/>')
    for x,y in [(125,83),(335,52),(569,75),(750,26),(870,79),(965,52)]:
        sky.append(f'<path class="star" style="animation-delay:-{x%17/10}s" fill="#abeaff" d="M{x} {y-6}l1 5 5 1-5 1-1 5-1-5-5-1 5-1Z"/>')
    for i, count in enumerate(counts):
        x = 48 + i * 18
        hit = (x + 51) * 68 / (width + 168)
        h = ceil(7 * sqrt(count / peak))
        css.append(f'@keyframes c{i}{{0%,{max(.01,hit-1):.2f}%,99%,100%{{opacity:1}}{hit:.2f}%,64%{{opacity:.24}}70%,92%{{opacity:0}}}}'
                   f'@keyframes m{i}{{0%,{max(.01,hit-.7):.2f}%,70%,100%{{opacity:0}}{hit+.5:.2f}%,65%{{opacity:1}}}}'
                   f'@keyframes f{i}{{0%,{max(.01,hit-1):.2f}%,{hit+2:.2f}%,100%{{opacity:0}}{hit:.2f}%{{opacity:.85}}}}'
                   f'.c{i}{{animation:c{i} 16s linear infinite}}.m{i}{{animation:m{i} 16s linear infinite}}'
                   f'.f{i}{{animation:f{i} 16s ease infinite}}')
        grid.append(f'<g transform="translate({x} 115)"><g class="c{i}">')
        for j in range(7):
            days = weeks[i]['contributionDays']
            value = days[j]['contributionCount'] if j < len(days) else 0
            color = '#222342' if not value else '#7666d6' if value==1 else '#af98ff' if value<5 else '#81eaff'
            grid.append(f'<rect y="{18*j}" width="14" height="14" rx="3" fill="{color}"/>')
            if (i-offset,j) in pixels:
                letters.append(f'<rect x="{x}" y="{115+j*18}" width="15" height="15" rx="3"/>')
        grid.append('</g>')
        grid.append(f'<g transform="translate(0 122)" class="meter m{i}">')
        if h:
            grid.append(f'<g style="transform-origin:0 0" class="beat{i}">')
            css.append(f'.beat{i}{{animation:beat {rng.uniform(.32,.68):.2f}s ease-in-out -{rng.random():.2f}s infinite alternate}}')
            for k in range(h):
                color = ['#7361c9','#9581ed','#ae9bff','#baa7ff','#95beff','#89dfff','#b3faff'][k]
                grid.append(f'<rect y="{-14-k*18}" width="14" height="14" rx="3" fill="{color}"/>')
            grid.append('</g>')
        else:
            grid.append('<rect y="-4" width="14" height="4" rx="2" fill="#514988"/>')
        grid.append(f'</g><rect class="flash f{i}" width="14" height="122" rx="4" fill="url(#light)"/></g>')
    sparks = []
    for j,(sx,sy) in enumerate([(135,76),(910,86),(373,215),(648,72),(763,224),(284,59)]):
        sparks.append(f'<g transform="translate({sx} {sy})"><g class="burst" style="animation-delay:{j*.37}s;opacity:0">')
        for k in range(12):
            angle = pi*k/6
            radius = rng.randint(27,58)
            dx,dy = cos(angle)*radius,sin(angle)*radius
            color = ['#9df4ff','#ccafff','#fff'][k%3]
            sparks.append(f'<path d="M{dx:.1f} {dy:.1f}l{dx*.2:.1f} {dy*.2:.1f}" stroke="{color}" stroke-width="3" stroke-linecap="round"/>')
        sparks.append('</g></g>')
    trail = []
    for k in range(32):
        x = -33 - k*5
        h = (1-k/33)*rng.uniform(4,22)
        trail.append(f'<path d="M{x} {-27-h:.1f}v{2*h:.1f}" stroke="#e18cfe" stroke-width="3" opacity="{.84-k/40:.2f}"/>')
    css.append('}')
    style = ''.join(css).split('@media')[0] if still else ''.join(css)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="302" viewBox="0 0 {width} 302" role="img" aria-labelledby="title">
<title id="title">{title}</title>
<defs>
<linearGradient id="fur"><stop stop-color="#b58dff"/><stop offset="1" stop-color="#80edff"/></linearGradient>
<linearGradient id="light" x2="0" y2="1"><stop stop-color="#b7fbff"/><stop offset="1" stop-color="#987fff" stop-opacity=".12"/></linearGradient>
<radialGradient id="sky" cx=".7" cy=".35" r=".72"><stop stop-color="#422879"/><stop offset=".48" stop-color="#1b1840"/><stop offset="1" stop-color="#0b0c1a"/></radialGradient>
<clipPath id="frame"><rect width="{width}" height="302" rx="22"/></clipPath>
<radialGradient id="halo"><stop offset=".55" stop-color="#ff469a" stop-opacity=".64"/><stop offset="1" stop-color="#ff469a" stop-opacity="0"/></radialGradient>
<g id="mark">
<circle r="42" fill="url(#halo)"/>
<circle r="27" fill="#0b0c1a" stroke="url(#fur)" stroke-width="1.8"/>
{brand_mark()}
</g>
<style>{style}</style></defs>
<g clip-path="url(#frame)">
<rect width="{width}" height="302" fill="url(#sky)"/>
{''.join(sky)}
<circle cx="727" cy="99" r="67" fill="url(#light)"/>
<path d="M0 104L170 79 214 87 287 63 427 103 605 75 679 98 795 68 822 76 871 60 1050 104V249H0Z" fill="#26224f"/>
<path d="M0 105L142 94 273 105 387 85 515 105 617 92 735 106 897 82 1068 105V245H0Z" fill="#101128"/>
<path d="M48 105H{end}" stroke="url(#fur)" stroke-opacity=".6"/>
<g font-family="monospace" font-size="18" font-weight="bold" letter-spacing="2">
<text x="48" y="40" fill="#9eeaff">PANTHER / RUN</text>
<text x="{end}" y="40" text-anchor="end" fill="#d0c3ff">{total} CONTRIBUTIONS</text>
<text x="48" y="278" fill="#aea4df">WEEKLY ACTIVITY</text>
<text x="{end}" y="278" text-anchor="end" fill="#aea4df">{last:%d.%m.%Y}</text>
</g>
{''.join(grid)}
{''.join(sparks)}
<g class="signature" fill="url(#fur)">{''.join(letters)}<use x="{width/2}" y="73" href="#mark"/></g>
<g transform="translate(0 104)"><g class="runner">
<g class="beam">{''.join(trail)}
<path d="M0 1V139" stroke="#a5faff" stroke-width="2"/><circle r="4" fill="#eaffff"/></g>
<g transform="translate(0 -27)"><use class="badge" href="#mark"/></g></g></g></g></svg>"""
