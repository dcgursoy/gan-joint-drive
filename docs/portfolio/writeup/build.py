# /// script
# requires-python = ">=3.10"
# dependencies = ["markdown>=3.5"]
# ///
"""Build index.html (the portfolio page) from index.md, beside it; images stay in images/.

Usage: uv run docs/portfolio/writeup/build.py
"""
from __future__ import annotations

import html
import re
from pathlib import Path

import markdown

HERE = Path(__file__).parent
md = (HERE / "index.md").read_text(encoding="utf-8")
hero_md, body_md = md.split("## At a glance", 1)
body_md = "## At a glance" + body_md

title = re.search(r"^# ([^\n]+)$", hero_md, re.M).group(1)
lede = re.search(r"^# [^\n]+\n\n(.+?)\n\n", hero_md, re.S | re.M).group(1).replace("\n", " ")
hero_img = re.search(r"!\[(.*?)\]\((.*?)\)\n\*(.+?)\*", hero_md, re.S)
hero_alt, hero_src, hero_cap = hero_img.group(1), hero_img.group(2), hero_img.group(3).replace("\n", " ")

body = markdown.markdown(body_md, extensions=["tables"])
# images with an italic caption line under them become figures
body = re.sub(r'<p><img alt="(.*?)" src="(.*?)" />\s*(?:</p>\s*<p>)?<em>(.*?)</em></p>',
              lambda m: f'<figure><img alt="{m.group(1)}" src="{m.group(2)}" loading="lazy">'
                        f'<figcaption>{m.group(3)}</figcaption></figure>', body, flags=re.S)
body = re.sub(r'<p><img alt="(.*?)" src="(.*?)" /></p>',
              lambda m: f'<figure><img alt="{m.group(1)}" src="{m.group(2)}" loading="lazy"></figure>', body)
body = body.replace("<table>", '<div class="scroll"><table class="stack">').replace("</table>", "</table></div>")
body = re.sub(r"<thead>\s*<tr>\s*<th></th>\s*<th></th>\s*</tr>\s*</thead>", "", body)

sections = []


def h2(m):
    text = re.sub("<.*?>", "", m.group(1))
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    sections.append((slug, text))
    return f'</section><section class="band" id="{slug}"><h2>{m.group(1)}</h2>'


body = re.sub(r"<h2>(.*?)</h2>", h2, body)
body = body.replace("</section>", "", 1) + "</section>"
nav = "".join(f'<a href="#{s}">{html.escape(t)}</a>' for s, t in sections)

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>GaN joint drive</title>
<meta name="claude:search" content="A portfolio write-up of a 48 V, 1 kW three-phase GaN motor drive for a robot joint, designed in Altium on a 74 mm round six-layer board. It reads like an engineering case study with board renders, schematics, layout figures and the reasoning behind each design decision. Also a project page, case study or hardware design portfolio entry.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;600;700&display=swap" rel="stylesheet">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#ffffff,#0d1611);--ink:light-dark(#14201a,#e6eee8);--muted:light-dark(#4a5a50,#a7b7ad);--rule:light-dark(#dde5df,#23342a);--mask:#163b26;--gold:#d6b04c;--link:light-dark(#1d6b40,#e2c46a)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
html{{scroll-padding-top:72px}}
body{{margin:0;background:var(--bg);color:var(--ink);font:17px/1.6 "IBM Plex Sans",system-ui,sans-serif;overflow-x:clip}}
.band{{padding-block:clamp(28px,4vw,56px);padding-left:max(5vw,16px,env(safe-area-inset-left,0px));padding-right:max(5vw,16px,env(safe-area-inset-right,0px))}}
.band>*{{max-width:1000px;margin-inline:auto}}
.band>figure,.band>.scroll{{max-width:1240px}}
header{{background:var(--mask);color:#eef5ef}}
header h1{{font-size:clamp(32px,5vw,52px);line-height:1.05;margin:0 0 18px;font-weight:700;max-width:22ch}}
header p{{max-width:68ch;color:#d3e2d8;margin:0 0 28px}}
header figure{{margin:0}}
header img{{width:100%;height:auto;display:block;border-radius:6px}}
header figcaption{{color:#b9cdbf}}
nav{{display:flex;gap:6px 18px;overflow-x:auto;padding:12px max(5vw,16px);border-bottom:1px solid var(--rule);font-size:15px;white-space:nowrap}}
nav a{{flex:none;color:var(--link);text-decoration:none;padding:10px 0}}
nav a:hover,nav a:focus-visible{{text-decoration:underline}}
h2{{font-size:clamp(26px,3.2vw,34px);line-height:1.1;margin:0 0 16px;font-weight:700}}
section+section{{border-top:1px solid var(--rule)}}
p,li{{max-width:70ch}}
strong{{font-weight:600}}
a{{color:var(--link)}}
figure{{margin:28px auto}}
figure img{{display:block;max-width:100%;height:auto;margin:0 auto;background:#fff;border-radius:6px;padding:8px;border:1px solid var(--rule)}}
figcaption{{font-size:14.5px;color:var(--muted);margin-top:10px;max-width:90ch}}
.scroll{{overflow-x:auto}}
table{{border-collapse:collapse;width:100%;font-size:15.5px}}
td{{padding:10px 12px;border-bottom:1px solid var(--rule);vertical-align:top}}
td:first-child{{font-weight:600;white-space:nowrap;color:var(--gold);width:13em}}
:root[data-theme=light] td:first-child{{color:#8a6a12}}
@media (prefers-color-scheme:light){{:root:not([data-theme=dark]) td:first-child{{color:#8a6a12}}}}
hr{{border:0;border-top:1px solid var(--rule);margin:32px auto}}
code{{font-size:.9em;overflow-wrap:anywhere}}
@media(max-width:600px){{table{{font-size:14px}}.stack tr{{display:grid;padding-block:10px;border-bottom:1px solid var(--rule)}}.stack td{{border:0;padding:2px 0;white-space:normal}}}}
</style>
</head>
<body>
<header class="band">
<h1>{html.escape(title)}</h1>
<p>{html.escape(lede)}</p>
<figure><img alt="{html.escape(hero_alt)}" src="{hero_src}"><figcaption>{html.escape(hero_cap)}</figcaption></figure>
</header>
<nav aria-label="Sections">{nav}</nav>
{body}
</body>
</html>
"""
(HERE / "index.html").write_text(page, encoding="utf-8", newline="\n")
print("wrote", HERE / "index.html", len(page), "bytes,", len(sections), "sections")
