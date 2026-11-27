"""Regenerate the profile SVGs in assets/ from live GitHub data.

Run: python scripts/build_profile.py   (needs the `gh` CLI, logged in)
"""

from __future__ import annotations

import base64
import json
import re
import subprocess
import textwrap
import time
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

USER = "itzzdev09"
ASSETS = Path(__file__).resolve().parent.parent / "assets"
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Noto Sans,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,monospace"

# Upstream repos featured as cards: (repo, what the work was).
MERGED = [
    ("usestrix/strix", "Hardened scan report exports against CSV formula injection."),
    ("mvanhorn/last30days-skill", "Reddit comment enrichment dropped results; now unpacks all three."),
    ("medusajs/medusa", "Builds no longer abort when the lint step reports problems."),
    ("topoteretes/cognee", "MCP server accepts X-Api-Key auth in API mode."),
    ("mlflow/mlflow", "Unblocked cachetools 8 in MLflow's package requirements."),
    ("spotify/luigi", "Opened Luigi to python-dateutil 3 and 4."),
    ("zhouxiaoka/autoclip", "Fixed SRT timestamp rounding and a redundant video download in subtitle retries."),
    ("mvt-project/mvt", "Hardened Amnesty's forensic parsers against truncated and malformed device logs."),
    ("data-privacy-stack/presidio", "Allowed huggingface_hub 2 in the analyzer's transformers extra."),
    ("sqlfluff/sqlfluff", "Oracle, Postgres 15-18 and Snowflake dialect support, plus an LT05 lint fix."),
    ("litestar-org/litestar", "Redis pub/sub channels now shut down with aclose() instead of the deprecated reset()."),
    ("fsspec/filesystem_spec", "The filesystem layer under pandas, Dask and xarray: ZIP, TAR, memory and HTTP fixes."),
]

# Repos where my commits were merged through a maintainer's PR: repo -> PR number.
CO_AUTHORED = {"usestrix/strix": 1203}

# Own projects featured as cards: (repo, language, summary, badge).
BUILT = [
    ("whichagent", "Python", "Replays your git history to show which coding agent actually fixes your repo.", "NEW"),
    ("PrismPrice", "Python", "Pricing decisions from demand elasticity and causal price response, with guardrails.", ""),
    ("PrepArsenal", "TypeScript", "Exam prep with a PYQ pipeline, RAG tutor, IRT adaptive tests and spaced repetition.", ""),
    ("XAI-PyTorch-IDS", "Python", "Explainable multi-class intrusion detection on imbalanced traffic, with SHAP.", ""),
]

LANG_COLOR = {"Python": "#3572A5", "TypeScript": "#3178c6", "JavaScript": "#f1e05a"}
GRAPH = ["#3fb950", "#58a6ff", "#d29922", "#f778ba", "#a371f7", "#39c5cf", "#ff7b72"]

THEMES = {
    "dark": dict(bg="#0d1117", card="#161b22", border="#30363d", fg="#e6edf3", muted="#8b949e",
                 accent="#a371f7", star="#e3b341", glow="#a371f7", line="#30363d"),
    "light": dict(bg="#ffffff", card="#f6f8fa", border="#d0d7de", fg="#1f2328", muted="#59636e",
                  accent="#8250df", star="#9a6700", glow="#c297ff", line="#d0d7de"),
}


def gh(path: str):
    for wait in (30, 60, 120, 240, 0):  # back off on GitHub's secondary rate limit
        r = subprocess.run(["gh", "api", path], capture_output=True)
        if r.returncode == 0:
            return json.loads(r.stdout)
        if wait:
            time.sleep(wait)
    raise RuntimeError(f"gh api {path} failed: {r.stdout[:300]!r}")


def short(n: int) -> str:
    if n >= 1_000_000:
        return f"{n / 1_000_000:.2f}M"
    return f"{n / 1000:.1f}k".replace(".0k", "k") if n >= 1000 else str(n)


def merged_prs(state: str = "+is:merged") -> dict[str, int]:
    counts: dict[str, int] = {}
    for page in range(1, 11):
        items = gh(f"search/issues?q=author:{USER}+type:pr{state}+-user:{USER}&per_page=100&page={page}")["items"]
        for it in items:
            repo = it["repository_url"].split("/repos/")[1]
            counts[repo] = counts.get(repo, 0) + 1
        if len(items) < 100:
            return counts
    return counts


def avatar(url: str) -> str:
    with urllib.request.urlopen(f"{url}&s=80", timeout=30) as r:
        return f"data:{r.headers.get_content_type()};base64," + base64.b64encode(r.read()).decode()


def frame(w: int, h: int, t: dict, body: str, label: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-label="{escape(label)}">'
            f'<style>text{{font-family:{FONT}}} .m{{font-family:{MONO}}}'
            '@keyframes up{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}'
            '@keyframes draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}'
            '.a{animation:up .6s ease-out both}'
            '@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>'
            f'<rect x="6" y="6" width="{w - 12}" height="{h - 12}" rx="14" fill="{t["card"]}" stroke="{t["border"]}"/>'
            f'{body}</svg>')


def wrap(text: str, width: int, x: int, y: int, t: dict, size: int = 13, gap: int = 19) -> str:
    lines = textwrap.wrap(text, width)[:2]
    return "".join(f'<text x="{x}" y="{y + i * gap}" font-size="{size}" fill="{t["muted"]}">{escape(s)}</text>'
                   for i, s in enumerate(lines))


MERGE_ICON = ('<g transform="translate({x},{y})" stroke="{c}" fill="none" stroke-width="1.6">'
              '<circle cx="3" cy="2.5" r="1.8"/><circle cx="3" cy="10.5" r="1.8"/><circle cx="10" cy="6.5" r="1.8"/>'
              '<path d="M3 4.3v4.4M3 4.6c0 1.9 1.6 1.9 5.2 1.9"/></g>')
STAR = '<text x="{x}" y="{y}" font-size="15" fill="{c}">★</text>'


def merged_card(repo: str, summary: str, stars: int, n: int, img: str, t: dict) -> str:
    owner, name = repo.split("/")
    # Work merged through a maintainer's PR (co-authored commits) has n == 0.
    prs = f"{n} PRs merged" if n > 1 else "1 PR merged" if n else "co-authored, merged"
    body = (
        f'<defs><clipPath id="c"><circle cx="48" cy="46" r="22"/></clipPath></defs>'
        f'<circle cx="48" cy="46" r="23" fill="{t["border"]}"/>'
        f'<image href="{img}" x="26" y="24" width="44" height="44" clip-path="url(#c)"/>'
        f'<text x="84" y="42" font-size="18" fill="{t["muted"]}">{escape(owner)}/<tspan fill="{t["fg"]}" font-weight="600">{escape(name)}</tspan></text>'
        + STAR.format(x=84, y=67, c=t["star"])
        + f'<text x="102" y="67" font-size="15" fill="{t["fg"]}">{short(stars)}</text>'
        + MERGE_ICON.format(x=156, y=55, c=t["accent"])
        + f'<text x="174" y="67" font-size="15" font-weight="600" fill="{t["accent"]}">{prs}</text>'
        + wrap(summary, 46, 26, 104, t, 15, 22)
    )
    return frame(440, 152, t, body, f"{repo}: {prs}. {summary}")


def built_card(name: str, lang: str, summary: str, badge: str, stars: int, t: dict) -> str:
    pill = ""
    if badge:
        pill = (f'<rect x="364" y="26" width="50" height="22" rx="11" fill="none" stroke="{t["accent"]}"/>'
                f'<text x="389" y="41" font-size="12" font-weight="700" text-anchor="middle" fill="{t["accent"]}">{badge}</text>')
    lang_w = 9 * len(lang)
    body = (
        f'<rect x="26" y="24" width="44" height="44" rx="11" fill="{t["accent"]}" opacity=".14"/>'
        f'<text x="48" y="53" font-size="21" font-weight="700" text-anchor="middle" fill="{t["accent"]}">{escape(name[0].upper())}</text>'
        f'<text x="84" y="42" font-size="18" font-weight="600" fill="{t["fg"]}">{escape(name)}</text>'
        f'<circle cx="90" cy="62" r="5.5" fill="{LANG_COLOR.get(lang, t["muted"])}"/>'
        f'<text x="102" y="67" font-size="15" fill="{t["muted"]}">{lang}</text>'
        + (STAR.format(x=114 + lang_w, y=67, c=t["star"])
           + f'<text x="{132 + lang_w}" y="67" font-size="15" fill="{t["muted"]}">{stars}</text>' if stars else "")
        + pill + wrap(summary, 46, 26, 104, t, 15, 22)
    )
    return frame(440, 152, t, body, f"{name}: {summary}")


def stats_card(tiles: list[tuple[str, str, str]], t: dict) -> str:
    w, h, n = 1100, 170, len(tiles)
    cw = (w - 12) / n
    body = "".join(
        (f'<line x1="{6 + i * cw:.0f}" y1="34" x2="{6 + i * cw:.0f}" y2="{h - 34}" stroke="{t["border"]}"/>' if i else "")
        + f'<g class="a" style="animation-delay:{i * .12}s">'
        f'<text x="{6 + (i + .5) * cw:.0f}" y="86" font-size="46" font-weight="700" text-anchor="middle" fill="{c}">{escape(v)}</text>'
        f'<text x="{6 + (i + .5) * cw:.0f}" y="118" font-size="16" text-anchor="middle" fill="{t["fg"]}">{escape(a)}</text>'
        f'<text x="{6 + (i + .5) * cw:.0f}" y="140" font-size="14" text-anchor="middle" fill="{t["muted"]}">{escape(b)}</text></g>'
        for i, (v, a, b) in enumerate(tiles)
        for c in [t["star"] if v.startswith("★") else t["fg"]])
    return frame(w, h, t, body, ". ".join(f"{v} {a} {b}" for v, a, b in tiles))


def hero(total: int, repos: int, combined: int, graph: list[tuple[str, int]], t: dict) -> str:
    w, h = 1100, 480
    stats = [(str(total), "PRs merged", "upstream"), (str(repos), "projects with", "1k+ stars"),
             (short(combined), "combined stars", "across them")]
    stat_svg = "".join(
        f'<g class="a" style="animation-delay:{.5 + i * .12}s">'
        f'<text x="{70 + i * 180}" y="398" font-size="48" font-weight="700" fill="{t["fg"]}">{v}</text>'
        f'<text x="{70 + i * 180}" y="424" font-size="16" fill="{t["muted"]}">{a}</text>'
        f'<text x="{70 + i * 180}" y="444" font-size="16" fill="{t["muted"]}">{b}</text></g>'
        for i, (v, a, b) in enumerate(stats))

    # git-log style graph: a main line with one branch merging in per project.
    x0, top, step = 650, 82, 52
    g = [f'<line x1="{x0}" y1="{top - 34}" x2="{x0}" y2="{top + step * len(graph) + 6}" stroke="{t["muted"]}" stroke-width="3" '
         f'stroke-linecap="round" pathLength="1" stroke-dasharray="1" style="animation:draw 1.4s ease-out both"/>']
    for i, (repo, stars) in enumerate(graph):
        y, c, d = top + i * step, GRAPH[i % len(GRAPH)], .4 + i * .14
        g.append(f'<path d="M{x0 + 34} {y + 32} C{x0 + 34} {y + 8} {x0 + 18} {y} {x0} {y}" fill="none" stroke="{c}" '
                 f'stroke-width="3" pathLength="1" stroke-dasharray="1" style="animation:draw .7s ease-out {d}s both"/>'
                 f'<g class="a" style="animation-delay:{d}s">'
                 f'<circle cx="{x0}" cy="{y}" r="7.5" fill="{t["bg"]}" stroke="{t["accent"]}" stroke-width="3.5"/>'
                 f'<circle cx="{x0 + 34}" cy="{y + 32}" r="4.5" fill="{c}"/>'
                 f'<text x="{x0 + 118}" y="{y + 6}" font-size="15" text-anchor="end" fill="{t["star"]}">★ {short(stars)}</text>'
                 f'<text x="{x0 + 132}" y="{y + 6}" font-size="17" fill="{t["fg"]}" class="m">{escape(repo)}</text></g>')
    g.append(f'<text x="{x0 - 16}" y="{top - 36}" font-size="13" text-anchor="end" fill="{t["muted"]}" class="m">main</text>')

    tagline = ["I fix the Python libraries", "other people depend on,", "and build ML systems on top."]
    body = (
        f'<defs><radialGradient id="g" cx="22%" cy="30%" r="60%"><stop offset="0" stop-color="{t["glow"]}" stop-opacity=".16"/>'
        f'<stop offset="1" stop-color="{t["glow"]}" stop-opacity="0"/></radialGradient></defs>'
        f'<rect x="6" y="6" width="{w - 12}" height="{h - 12}" rx="14" fill="{t["bg"]}" stroke="{t["border"]}"/>'
        f'<rect x="6" y="6" width="{w - 12}" height="{h - 12}" rx="14" fill="url(#g)"/>'
        f'<g class="a"><text x="70" y="86" font-size="16" fill="{t["accent"]}" class="m">$ git log --merges --author=itzzdev09</text>'
        f'<text x="66" y="168" font-size="84" font-weight="800" letter-spacing="-2" fill="{t["fg"]}">Devraj Pal</text></g>'
        f'<g class="a" style="animation-delay:.25s">'
        + "".join(f'<text x="70" y="{218 + i * 34}" font-size="27" fill="{t["fg"]}">{s}</text>' for i, s in enumerate(tagline))
        + f'<text x="70" y="{330}" font-size="17" fill="{t["muted"]}">Python · ML &amp; data systems · Hyderabad, India</text></g>'
        + stat_svg + "".join(g)
    )
    return frame(w, h, t, body, f"Devraj Pal. {total} pull requests merged into {repos} open-source projects with 1k+ stars.")


def main() -> None:
    counts = merged_prs()
    opened = merged_prs(state="")  # every PR I opened, merged or not
    info = {r: gh(f"repos/{r}") for r in {*opened, *counts, *CO_AUTHORED, *(r for r, _ in MERGED)}}
    every = {*opened, *CO_AUTHORED}
    tiles = [
        ("★ " + short(sum(info[r]["stargazers_count"] for r in every)), "total stars", "of every repo I've sent a PR to"),
        (str(len(every)), "projects", "contributed to, incl. co-authored"),
        (str(sum(opened.values())), "PRs opened", "merged, open or closed"),
        (str(sum(counts.values())), "PRs merged", "authored, any repo size"),
    ]
    big = {r: c for r, c in counts.items() if info[r]["stargazers_count"] >= 1000}
    total, combined = sum(big.values()), sum(info[r]["stargazers_count"] for r in big)
    top = sorted(big, key=lambda r: -info[r]["stargazers_count"])[:7]

    for d in ("merged", "built"):
        (ASSETS / d).mkdir(parents=True, exist_ok=True)
    avatars = {r: avatar(info[r]["owner"]["avatar_url"]) for r, _ in MERGED}
    own = {name: gh(f"repos/{USER}/{name}")["stargazers_count"] for name, *_ in BUILT}

    for mode, t in THEMES.items():
        (ASSETS / f"stats-{mode}.svg").write_text(stats_card(tiles, t), encoding="utf-8")
        (ASSETS / f"hero-{mode}.svg").write_text(
            hero(total, len(big), combined, [(r, info[r]["stargazers_count"]) for r in top], t), encoding="utf-8")
        for repo, summary in MERGED:
            svg = merged_card(repo, summary, info[repo]["stargazers_count"], counts.get(repo, 0), avatars[repo], t)
            (ASSETS / "merged" / f"{repo.replace('/', '__')}-{mode}.svg").write_text(svg, encoding="utf-8")
        for name, lang, summary, badge in BUILT:
            (ASSETS / "built" / f"{name}-{mode}.svg").write_text(
                built_card(name, lang, summary, badge, own[name], t), encoding="utf-8")

    readme = ASSETS.parent / "README.md"
    readme.write_text(re.sub(r"\d+ PRs merged into \d+ open-source projects",
                             f"{total} PRs merged into {len(big)} open-source projects",
                             readme.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
    print(f"{total} PRs into {len(big)} repos with 1k+ stars ({short(combined)} combined)")
    print("Also merged into:", ", ".join(sorted(set(big) - {r for r, _ in MERGED}, key=lambda r: -info[r]["stargazers_count"])))


if __name__ == "__main__":
    main()
