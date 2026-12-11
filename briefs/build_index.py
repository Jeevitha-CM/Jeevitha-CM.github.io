#!/usr/bin/env python3
"""Regenerate briefs/index.html from briefs/briefs.json.

Run after adding a new brief:  python3 briefs/build_index.py
Newest entries first. Never edits the site's bundled index.html.
"""
import html
import io
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))

HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Daily AI &times; biology brief | Jeevitha C M</title>
<meta name="description" content="A daily brief on what moved in AI for biology, genetics, genomics and biotech. Every item carries a dated source link, and preprints are labelled.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,500;6..72,700&amp;family=Inter:wght@400;500;600;700&amp;display=swap">
<style>
:root{color-scheme:light dark;--bg:light-dark(#ffffff,#111214);--ink:light-dark(#141414,#ecebe8);--mute:light-dark(#5b5b5b,#a9a7a2);--rule:light-dark(#dcdad6,#2f3034);--panel:light-dark(#f4f3f1,#1a1b1e);--mag:light-dark(#c3134f,#ff5a8c);--cob:light-dark(#1e44c8,#8fa8ff);--cover:light-dark(#141414,#0a0a0b);--onc:#f3f1ec}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 Inter,system-ui,sans-serif;overflow-x:clip}
a{color:var(--cob);text-underline-offset:2px}
h1,h2,h3{font-family:Newsreader,Georgia,serif;line-height:1.08;letter-spacing:-.02em;text-wrap:balance;margin:0}
p{margin:0 0 12px;max-width:72ch}
.band{padding:clamp(28px,4vw,56px) max(5vw,16px)}
.wrap{max-width:1240px;margin:0 auto}
.cover{background:var(--cover);color:var(--onc)}
.mast{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:baseline;gap:8px 24px;border-bottom:1px solid #4a4a4a;padding-bottom:12px;margin-bottom:24px}
.mast .kick{font-size:14px;letter-spacing:.14em;text-transform:uppercase;color:#cfccc5}
.mast a{color:#cfccc5;font-size:14px;text-decoration:none}
.mast a:hover{color:#fff}
.cover h1{font-size:clamp(32px,4.4vw,56px);color:#fff;max-width:900px}
.cover p{color:#dedbd4;margin-top:20px}
.list{display:grid;gap:0}
.item{display:grid;grid-template-columns:10em minmax(0,1fr);gap:6px 28px;padding:22px 0;border-top:1px solid var(--rule)}
.item:first-child{border-top:2px solid var(--ink)}
.item .d{font-size:14px;color:var(--mute);font-variant-numeric:tabular-nums}
.item h2{font-size:24px;margin-bottom:6px}
.item h2 a{text-decoration:none;color:var(--ink)}
.item h2 a:hover{color:var(--mag)}
.item p{font-size:15px;color:var(--mute);margin:0}
.tag{display:inline-block;font-size:12.5px;font-weight:600;padding:2px 8px;border-radius:999px;border:1px solid currentColor;color:var(--mag);margin-top:8px}
.empty{color:var(--mute);font-style:italic}
footer{padding:24px max(5vw,16px);font-size:13.5px;color:var(--mute);border-top:1px solid var(--rule)}
@media(max-width:600px){.item{grid-template-columns:minmax(0,1fr)}}
</style>
</head>
<body>

<header class="band cover">
<div class="wrap">
 <div class="mast">
  <span class="kick">Daily AI &times; biology brief</span>
  <a href="../#/writing">&larr; Back to writing</a>
 </div>
 <h1>What moved in AI for biology, genetics and biotech</h1>
 <p>A short brief, published daily. Five or six real developments, written so a non-specialist can follow them, with a dated source link for every claim. Preprints are labelled as preprints, because they have not been peer reviewed.</p>
</div>
</header>

<section class="band">
<div class="wrap">
 <div class="list">
"""

FOOT = """ </div>
</div>
</section>

<footer>Every figure in these briefs comes from the source linked in that brief. Illustrations are conceptual, not data.</footer>

</body>
</html>
"""


def esc(value):
    return html.escape(str(value), quote=True)


def main():
    manifest_path = os.path.join(HERE, "briefs.json")
    with io.open(manifest_path, encoding="utf-8") as fh:
        briefs = json.load(fh)

    briefs.sort(key=lambda b: b.get("date", ""), reverse=True)

    rows = []
    for brief in briefs:
        count = brief.get("items")
        tag = ""
        if count:
            label = "item" if count == 1 else "items"
            tag = '\n    <span class="tag">%s %s</span>' % (esc(count), label)
        rows.append(
            '  <article class="item">\n'
            '   <div class="d">%s</div>\n'
            "   <div>\n"
            '    <h2><a href="%s">%s</a></h2>\n'
            "    <p>%s</p>%s\n"
            "   </div>\n"
            "  </article>"
            % (
                esc(brief.get("display_date", brief.get("date", ""))),
                esc(brief["file"]),
                esc(brief.get("title", brief.get("date", "Brief"))),
                esc(brief.get("summary", "")),
                tag,
            )
        )

    if not rows:
        rows = ['  <p class="empty">No briefs published yet.</p>']

    out = HEAD + "\n".join(rows) + "\n" + FOOT
    with io.open(os.path.join(HERE, "index.html"), "w", encoding="utf-8") as fh:
        fh.write(out)
    print("wrote index.html with %d brief(s)" % len(briefs))


if __name__ == "__main__":
    main()
