"""Turn the public GitHub calendar into a looping pixel-art music visualizer."""
from datetime import date
from math import ceil, sqrt, cos, sin, pi
from random import Random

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


def cat():
    # Four poses with the head fixed and the spine, feet and tail in motion.
    frames = [
        ('M41 24H30V20H21V15H9V18H3', 'M43 32L29 37 10 34M53 32L47 42H54M75 31L89 36 105 31M67 32L73 42H81'),
        ('M41 23H30V18H18V10H8V12H3', 'M43 32L33 41H21M52 32L60 42H67M76 31L86 42H95M68 32L62 40H70'),
        ('M41 24H25V16H15V8H5', 'M44 32L53 42H62M51 31L63 36 73 36M77 31L65 43H74M70 31L59 38H52'),
        ('M41 23H26V20H14V13H4', 'M42 32L32 42H25M50 32L56 40H64M76 31L90 39H99M69 32L73 43H80'),
    ]
    parts = ['<g transform="translate(-90 -46)">']
    for i, (tail, legs) in enumerate(frames):
        parts.append(f'<g class="pose p{i}"><path d="{tail}" stroke="#aa94fc" stroke-width="5"/>'
                     f'<path d="{legs}" stroke="#a594ff" stroke-width="7" stroke-linejoin="bevel"/></g>')
    parts.append("""<path fill="url(#fur)" d="M36 21h6v-4h14v2h16v-4h6V6h4l5 5h6l6-6v15h5v6h-5v4H86v4H72v-3H57v4H40v-4h-4Z"/>
<path fill="#29204f" d="M80 10l5 5h-5Zm16 1v5h-5ZM85 19h11v5h-8Z"/>
<path fill="#ecffff" d="M89 20h6v3h-6Z"/><path fill="#29204f" d="M101 20h4v3h-4Z"/></g>""")
    return ''.join(parts)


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
    .pose{fill:none;opacity:0}.p0{opacity:1}.runner{transform:translateX(120px)}
    .beam,.signature,.flash,.meter{opacity:0}
    @media (prefers-reduced-motion:no-preference){
    .burst{animation:explode 16s ease-out infinite}
    @keyframes explode{0%,68%{transform:scale(.06);opacity:0}69%{opacity:1}78%{transform:scale(1);opacity:0}100%{opacity:0}}
    @keyframes run{0%{transform:translateX(-22px)}68%,100%{transform:translateX(ENDpx)}}
    @keyframes pose{0%,24.99%{opacity:1}25%,100%{opacity:0}}
    @keyframes title{0%,67%{opacity:0}73%,89%{opacity:1}97%,100%{opacity:0}}
    @keyframes beat{to{transform:scaleY(.62)}}
    @keyframes jump{to{transform:translateY(-3px)}}
    @keyframes scan{0%,56%{opacity:1}64%,100%{opacity:0}}
    @keyframes blink{to{opacity:.24}}
    .runner{animation:run 16s linear infinite}
    .pose{animation:pose .44s steps(1) infinite}
    .p1{animation-delay:-.33s}.p2{animation-delay:-.22s}.p3{animation-delay:-.11s}
    .cat{animation:jump .22s ease-in-out infinite alternate}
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
        hit = (x + 29) * 68 / (width + 146)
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
        x = -76 - k*5
        h = (1-k/33)*rng.uniform(4,22)
        trail.append(f'<path d="M{x} {-16-h:.1f}v{2*h:.1f}" stroke="#b09bff" stroke-width="3" opacity="{.84-k/40:.2f}"/>')
    css.append('}')
    style = ''.join(css).split('@media')[0] if still else ''.join(css)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="302" viewBox="0 0 {width} 302" role="img" aria-labelledby="title">
<title id="title">{title}</title>
<defs>
<linearGradient id="fur"><stop stop-color="#b58dff"/><stop offset="1" stop-color="#80edff"/></linearGradient>
<linearGradient id="light" x2="0" y2="1"><stop stop-color="#b7fbff"/><stop offset="1" stop-color="#987fff" stop-opacity=".12"/></linearGradient>
<radialGradient id="sky" cx=".7" cy=".35" r=".72"><stop stop-color="#422879"/><stop offset=".48" stop-color="#1b1840"/><stop offset="1" stop-color="#0b0c1a"/></radialGradient>
<clipPath id="frame"><rect width="{width}" height="302" rx="22"/></clipPath>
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
<g class="signature" fill="url(#fur)">{''.join(letters)}</g>
<g transform="translate(0 104)"><g class="runner">
<g class="beam">{''.join(trail)}
<path d="M0 1V139" stroke="#a5faff" stroke-width="2"/><circle r="4" fill="#eaffff"/></g>
<g class="cat">{cat()}</g></g></g></g></svg>"""
