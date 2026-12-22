"""Render public profile metrics using GitHub CLI and the standard library."""
import json
from pathlib import Path
from panther import render as render_panther
import subprocess
from datetime import date

USER = "MuzzyExtre"
QUERY = """
query($login:String!) {
  user(login:$login) {
    contributionsCollection {
      contributionCalendar { weeks { contributionDays { date contributionCount } } }
    }
  }
}
"""


def api(*args):
    return json.loads(subprocess.check_output(["gh", "api", *args]))


def render(repos, weeks):
    days = [d for week in weeks for d in week["contributionDays"]]
    total = sum(day["contributionCount"] for day in days)
    counts = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks]
    peak = max(1, max(counts))
    stars = sum(repo["stargazers_count"] for repo in repos)
    end = date.fromisoformat(days[-1]["date"]).strftime("%d.%m.%Y")
    start = date.fromisoformat(days[0]["date"]).strftime("%d.%m.%Y")
    svg = [f"""<svg xmlns="http://www.w3.org/2000/svg" width="416" height="274" viewBox="-5 -5 510 336" font-family="Arial, Helvetica, sans-serif">
<title>GitHub · Публичные репозитории — {len(repos)} · Звёзды — {stars} · Вклады с {start} по {end} — {total}</title>
<defs>
<radialGradient id="bg" cy=".1" cx=".8" r=".9"><stop stop-color="#30255c"/><stop offset="1" stop-color="#0b0c1a"/></radialGradient>
<linearGradient id="meter" x1="0" x2="0" y1="1" y2="0"><stop stop-color="#a78bfa"/><stop offset="1" stop-color="#83e5ff"/></linearGradient>
</defs>
<rect width="500" height="326" rx="22" fill="url(#bg)"/>
<text x="25" y="34" fill="#83e5ff" font-family="monospace" font-size="15" font-weight="600" letter-spacing="1.7">01   /   GITHUB</text>
<path d="M422 27h10l5 -9 8 19 8 -24 7 14h15" stroke="#b8a2ff" stroke-width="2.5" stroke-linejoin="round" fill="none"/>"""]
    for x, val, label, color in [(26, len(repos), "Репозитории", "#f6f7ff"),
                                   (219, stars, "Звёзды", "#b8a2ff"),
                                   (355, total, "Вклады за год", "#83e5ff")]:
        size = min(47, 186 // len(str(val)))
        svg.append(f'<text x="{x}" y="98" font-weight="700" font-size="{size}" fill="{color}">{val}</text>')
        svg.append(f'<text x="{x}" y="126" font-size="18" fill="#d0d5ed">{label}</text>')
    for y in (159, 190, 221, 252):
        svg.append(f'<path d="M25 {y}h450" stroke="#353459" stroke-dasharray="4 5"/>')
    step = 450 / len(counts)
    for i, count in enumerate(counts):
        h = max(4, count * 94 / peak)
        fill = "url(#meter)" if count else "#3c3960"
        svg.append(f'<rect x="{26+i*step:.2f}" y="{256-h:.2f}" width="{step-2:.2f}" height="{h:.2f}" rx="2" fill="{fill}"/>')
    svg.append(f"""<text x="25" y="296" fill="#d0d5ed" font-size="17">По неделям</text>
<text x="474" y="296" text-anchor="end" fill="#b8a2ff" font-family="monospace" font-size="16">{start} — {end}</text>
</svg>""")
    return "\n".join(svg)


if __name__ == "__main__":
    pages = api(f"users/{USER}/repos?type=owner&per_page=100", "--paginate", "--slurp")
    public = [r for page in pages for r in page if not r["private"] and r["owner"]["login"] == USER]
    data = api("graphql", "-f", f"query={QUERY}", "-f", f"login={USER}")
    calendar = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    for suffix, still in [("", False), ("-still", True)]:
        path = Path("dist") / f"panther-run{suffix}.svg"
        path.write_text(render_panther(calendar["weeks"], still), encoding="utf-8")
    print(render(public, calendar["weeks"]))
