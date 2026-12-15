#!/usr/bin/env python3
"""Anteprima social del sito di revisione (issue #2).

Genera la card 1200x630 in italiano (site/og/it.png) dai dati di data/posts.json e inserisce i meta
Open Graph / Twitter in index.html, site/index.html, site/stampa.html e nelle schede site/a/*.html.
Idempotente: i meta sono racchiusi fra due commenti <!--og--> ... <!--/og--> e vengono sostituiti.

    python3 tools/og.py            # card + meta
    python3 tools/og.py --meta     # solo meta
Serve google-chrome (headless). Il logo è quello ufficiale di hermescenter.org (.github/logo-hermes@2x.png).
"""
from __future__ import annotations

import html, json, re, shutil, subprocess, sys, tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://hermescenter.github.io/hermescenter.org-restoration/"
CARD = ROOT / "site" / "og" / "it.png"
W, H = 1200, 630
NAVY, TEAL, PAPER, MUTED = "#1d2d46", "#24a6b8", "#f7f5f0", "#5b6678"
SITE_NAME = "Hermes Center · Archivio News & Press"
ALT = ("Hermes Center, Hacking for Human Rights: archivio News & Press 2008–2024, "
       "articoli e comunicati del vecchio hermescenter.org ricostruiti per la revisione")
DESC = ("Sedici anni di whistleblowing, privacy e diritti digitali: gli articoli News & Press del vecchio "
        "hermescenter.org (2008–2024), ricostruiti dal Wayback per la revisione e la ripubblicazione.")
# Tappe scelte fra i titoli dell'archivio: un tema per periodo.
MILESTONES = [("2008", "Tor2web porta i siti Tor sul web"),
              ("2011", "Nasce GlobaLeaks"),
              ("2013", "Datagate, IRPILEAKS e Publeaks"),
              ("2017", "Digital Whistleblowing Fund"),
              ("2019", "Contro l'articolo 13 sul copyright"),
              ("2021", "Riprenditi la Faccia"),
              ("2023", "AI Act e riconoscimento biometrico")]
e = html.escape


def card_html(posts: list[dict]) -> str:
    years = Counter(p["date_gmt"][:4] for p in posts)
    span = list(range(2008, 2025))
    top = max(years.values())
    bars = "".join(
        f'<div class="b"><i style="height:{max(3, round(58 * years.get(str(y), 0) / top))}px"></i>'
        f'<span>{"" if y % 4 else y}</span></div>' for y in span)
    steps = "".join(f'<li><b>{y}</b><span>{e(t)}</span></li>' for y, t in MILESTONES)
    return f"""<!doctype html><html lang="it"><head><meta charset="utf-8"><style>
html,body{{margin:0;width:{W}px;height:{H}px;overflow:hidden;background:{PAPER};font-family:"Noto Sans","DejaVu Sans",sans-serif;color:{NAVY}}}
.l{{position:absolute;left:64px;top:64px;width:560px}}
.l img{{width:430px;display:block;margin-left:-14px}}
.k{{margin:34px 0 0;font-size:19px;letter-spacing:3px;text-transform:uppercase;color:{TEAL};font-weight:700}}
h1{{margin:10px 0 0;font:700 52px/1.08 "Noto Serif","DejaVu Serif",serif;letter-spacing:-.5px}}
h1 em{{font-style:normal;color:{TEAL}}}
.s{{margin:18px 0 0;font-size:22px;line-height:1.4;color:{MUTED}}}
.r{{position:absolute;right:56px;top:64px;bottom:58px;width:470px;border-left:3px solid {TEAL};padding-left:26px}}
.r h2{{margin:0 0 14px;font-size:16px;letter-spacing:2.5px;text-transform:uppercase;color:{MUTED};font-weight:700}}
ol{{list-style:none;margin:0;padding:0}}
li{{display:flex;gap:16px;align-items:baseline;margin:0 0 13px;font-size:22px;line-height:1.25}}
li b{{color:{TEAL};font-size:21px;min-width:52px}}
.c{{position:absolute;left:26px;right:0;bottom:0;display:flex;align-items:flex-end;gap:4px;height:84px}}
.b{{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:100%}}
.b i{{display:block;width:100%;background:{NAVY};opacity:.85;border-radius:2px 2px 0 0}}
.b span{{font-size:12px;color:{MUTED};height:16px;margin-top:4px}}
.c::before{{content:"{len(posts)} articoli per anno";position:absolute;left:0;top:-24px;font-size:14px;letter-spacing:1.5px;text-transform:uppercase;color:{MUTED}}}
.band{{position:absolute;left:0;right:0;bottom:0;height:14px;background:{TEAL}}}
</style></head><body>
<div class="l"><img src="logo.png" alt=""><p class="k">Archivio 2008–2024</p>
<h1>News &amp; Press<br><em>del vecchio</em><br>hermescenter.org</h1>
<p class="s">Whistleblowing, privacy e diritti digitali:<br>ricostruiti per la revisione.</p></div>
<div class="r"><h2>Sedici anni di battaglie</h2><ol>{steps}</ol><div class="c">{bars}</div></div>
<div class="band"></div></body></html>"""


def build_card() -> None:
    posts = json.loads((ROOT / "data" / "posts.json").read_text("utf-8"))
    CARD.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        t = Path(td)
        shutil.copy(ROOT / ".github" / "logo-hermes@2x.png", t / "logo.png")
        (t / "card.html").write_text(card_html(posts), "utf-8")
        subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--hide-scrollbars", f"--window-size={W},{H}",
                        f"--screenshot={CARD}", (t / "card.html").as_uri()], check=True, capture_output=True)
    print("card:", CARD.relative_to(ROOT))


def meta(url: str, title: str, desc: str, otype: str = "website") -> str:
    img = BASE + "site/og/it.png"
    tags = [("property", "og:type", otype), ("property", "og:site_name", SITE_NAME), ("property", "og:locale", "it_IT"),
            ("property", "og:url", url), ("property", "og:title", title), ("property", "og:description", desc),
            ("property", "og:image", img), ("property", "og:image:type", "image/png"),
            ("property", "og:image:width", str(W)), ("property", "og:image:height", str(H)), ("property", "og:image:alt", ALT),
            ("name", "twitter:card", "summary_large_image"), ("name", "twitter:title", title),
            ("name", "twitter:description", desc), ("name", "twitter:image", img), ("name", "twitter:image:alt", ALT),
            ("name", "description", desc)]
    return "<!--og-->" + "".join(f'<meta {k}="{n}" content="{e(v)}">' for k, n, v in tags) + "<!--/og-->"


def inject(path: Path, block: str) -> None:
    s = path.read_text("utf-8")
    s = re.sub(r"<!--og-->.*?<!--/og-->", "", s, flags=re.S)
    s = s.replace("</head>", block + "</head>", 1)
    path.write_text(s, "utf-8")


def build_meta() -> None:
    title_index = "Archivio News & Press 2008–2024 di hermescenter.org"
    inject(ROOT / "index.html", meta(BASE, title_index, DESC))
    inject(ROOT / "site" / "index.html", meta(BASE + "site/index.html", title_index, DESC))
    inject(ROOT / "site" / "stampa.html", meta(BASE + "site/stampa.html", "News & Press 2008–2024: dossier per la stampa",
                                                 "Tutti gli articoli News & Press del vecchio hermescenter.org in un unico dossier stampabile."))
    posts = {p["id"]: p for p in json.loads((ROOT / "data" / "posts.json").read_text("utf-8"))}
    n = 0
    for f in sorted((ROOT / "site" / "a").glob("*.html")):
        p = posts.get(f.stem)
        title = p["title"] if p else re.sub(r"\s*·.*$", "", re.search(r"<title>(.*?)</title>", f.read_text("utf-8"), re.S).group(1))
        title = html.unescape(title).strip()
        year = f' ({p["date_gmt"][:4]})' if p else ""
        desc = f"Dall'archivio News & Press del vecchio hermescenter.org{year}: scheda ricostruita per la revisione."
        inject(f, meta(BASE + "site/a/" + f.name, title, desc, "article"))
        n += 1
    print("meta: index.html, site/index.html, site/stampa.html,", n, "schede")


if __name__ == "__main__":
    if "--meta" not in sys.argv:
        build_card()
    build_meta()
