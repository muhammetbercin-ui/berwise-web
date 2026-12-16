"""Berwise sitesini üretir: src/template.html + src/content.json -> site/index.html, site/en/index.html.

Kullanım:  python tools/build.py
İçerik değişikliği için yalnız src/content.json düzenlenir; iki dil aynı şablondan çıkar.
"""
import html
import json
import re
import shutil
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
SITE = ROOT / "site"

ICONS = {
    "analysis": '<circle cx="10.5" cy="10.5" r="6.5"/><path d="M20 20l-4.8-4.8"/><path d="M7.5 12l2-2.2 2 1.7 2-2.8"/>',
    "flow": '<rect x="3" y="3.5" width="7" height="5.5" rx="1.5"/><rect x="14" y="15" width="7" height="5.5" rx="1.5"/><path d="M6.5 9v3.6a2.2 2.2 0 0 0 2.2 2.2H14"/><circle cx="17.5" cy="6.25" r="1.6"/><path d="M10 6.25h5.9"/>',
    "form": '<rect x="4" y="3" width="16" height="18" rx="2.2"/><path d="M8 8h8M8 12h8M8 16h4.5"/>',
    "plug": '<path d="M9 7.5V3M15 7.5V3"/><path d="M6 7.5h12V11a6 6 0 0 1-12 0z"/><path d="M12 17v4"/>',
    "chart": '<path d="M3 20.5h18"/><path d="M6 17v-5M11 17V6.5M16 17v-8"/><circle cx="20" cy="5" r="1.6"/>',
    "support": '<path d="M4 13.5V12a8 8 0 0 1 16 0v1.5"/><rect x="3" y="13" width="4" height="6" rx="1.5"/><rect x="17" y="13" width="4" height="6" rx="1.5"/><path d="M19 19a3 3 0 0 1-3 3h-3"/>',
    "eye": '<path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    "shield": '<path d="M12 3l7 3v5.5c0 4.6-3 7.8-7 9.5-4-1.7-7-4.9-7-9.5V6z"/><path d="M8.6 12.2l2.4 2.4 4.4-4.8"/>',
    "loop": '<path d="M20 12a8 8 0 1 1-2.35-5.65"/><path d="M20 4v5h-5"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2.2"/><path d="M3.5 6.5l8.5 6.5 8.5-6.5"/>',
    "phone": '<path d="M6.6 3.5h2.6l1.5 4-2 1.3a11 11 0 0 0 6.5 6.5l1.3-2 4 1.5v2.6A2 2 0 0 1 18.4 19.5 15.5 15.5 0 0 1 4.5 5.6a2 2 0 0 1 2.1-2.1z"/>',
    "pin": '<path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
    "check": '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
}


def icon(name: str, cls: str = "icon") -> str:
    return (f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
            f'{ICONS[name]}</svg>')


def diagram(d: dict) -> str:
    e = {k: html.escape(v) for k, v in d.items()}
    return f'''<svg class="flow" viewBox="0 0 520 430" role="img" aria-labelledby="flow-title">
  <title id="flow-title">{e["alt"]}</title>
  <defs>
    <linearGradient id="fg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FF8F00"/><stop offset="1" stop-color="#FF5500"/></linearGradient>
    <pattern id="dots" width="18" height="18" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.2" fill="#EADCCF"/></pattern>
    <filter id="sh" x="-20%" y="-30%" width="140%" height="190%"><feDropShadow dx="0" dy="8" stdDeviation="9" flood-color="#9A3F10" flood-opacity=".14"/></filter>
  </defs>
  <rect x="1" y="1" width="518" height="428" rx="22" fill="#fff" stroke="#F1E3D7"/>
  <rect x="1" y="52" width="518" height="376" fill="url(#dots)"/>
  <path d="M1 52h518" stroke="#F1E3D7"/>
  <circle cx="28" cy="27" r="5" fill="#F4E4D6"/><circle cx="45" cy="27" r="5" fill="#F4E4D6"/><circle cx="62" cy="27" r="5" fill="#F4E4D6"/>
  <text x="84" y="32" class="f-title">{e["title"]}</text>

  <g class="f-line" fill="none">
    <path d="M90 140H140"/><path d="M300 140H347"/><path d="M375 168V236"/><path d="M375 292V330"/>
    <path d="M403 140H478V352H397"/>
  </g>
  <circle cx="478" cy="140" r="4.5" class="f-dot"/><circle cx="478" cy="352" r="4.5" class="f-dot"/>

  <circle cx="70" cy="140" r="20" fill="#FFF3E8" stroke="url(#fg)" stroke-width="3"/>
  <path d="M65 131.5l12 8.5-12 8.5z" fill="#FF6A00"/>
  <text x="70" y="184" class="f-label" text-anchor="middle">{e["start"]}</text>

  <g filter="url(#sh)">
    <rect x="140" y="112" width="160" height="56" rx="12" fill="#fff" stroke="#EEDFD2"/>
    <rect x="295" y="236" width="160" height="56" rx="12" fill="#fff" stroke="#EEDFD2"/>
  </g>
  <circle cx="158" cy="140" r="4" class="f-dot"/><circle cx="313" cy="264" r="4" class="f-dot"/>
  <text x="226" y="145" class="f-task" text-anchor="middle">{e["task1"]}</text>
  <text x="381" y="269" class="f-task" text-anchor="middle">{e["task2"]}</text>

  <path d="M375 112L403 140L375 168L347 140Z" fill="#FFF3E8" stroke="#FF6A00" stroke-width="2.5" stroke-linejoin="round"/>
  <path d="M367 132L383 148M383 132L367 148" stroke="#FF6A00" stroke-width="2.5" stroke-linecap="round"/>
  <text x="375" y="98" class="f-label" text-anchor="middle">{e["gateway"]}</text>
  <text x="385" y="207" class="f-branch">{e["yes"]}</text>
  <text x="440" y="130" class="f-branch" text-anchor="middle">{e["no"]}</text>

  <circle cx="375" cy="352" r="20" fill="#fff" stroke="#1B1C21" stroke-width="4.5"/>
  <text x="375" y="397" class="f-label" text-anchor="middle">{e["end"]}</text>

  <circle r="5" class="pulse" fill="#FF6A00"><animateMotion dur="5s" repeatCount="indefinite" path="M90 140H347L375 168V330"/></circle>

  <g transform="translate(34 252)">
    <rect width="220" height="74" rx="16" fill="#fff" stroke="#F1E3D7" filter="url(#sh)"/>
    <circle cx="36" cy="37" r="17" fill="url(#fg)"/>
    <path d="M28.5 37.5l5 5 9.5-10" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>
    <text x="64" y="33" class="f-chip">{e["chip_title"]}</text>
    <text x="64" y="52" class="f-sub">{e["chip_sub"]}</text>
  </g>
</svg>'''


def lookup(data: dict, key: str) -> str:
    cur = data
    for part in key.split("."):
        cur = cur[part]
    return cur


def render(lang: str, c: dict, version: str) -> str:
    tpl = (SRC / "template.html").read_text(encoding="utf-8")
    esc = html.escape

    if lang == "tr":
        lang_switch = ('<a href="./" aria-current="true" lang="tr">TR</a>'
                       '<a href="en/" lang="en" hreflang="en">EN</a>')
    else:
        lang_switch = ('<a href="../" lang="tr" hreflang="tr">TR</a>'
                       '<a href="./" aria-current="true" lang="en">EN</a>')

    extra = {
        "version": version,
        "home": "./",
        "lang_switch": lang_switch,
        "hero_points": "".join(f"<li>{icon('check')}{esc(p)}</li>" for p in c["hero"]["points"]),
        "diagram_svg": diagram(c["diagram"]),
        "service_cards": "".join(
            f'<article class="card"><span class="card-icon">{icon(s["icon"])}</span>'
            f'<h3>{esc(s["title"])}</h3><p>{esc(s["text"])}</p></article>'
            for s in c["services"]["items"]),
        "process_steps": "".join(
            f'<li class="step"><span class="step-node" aria-hidden="true"></span>'
            f'<span class="step-no">{i:02d}</span><h3>{esc(s["title"])}</h3><p>{esc(s["text"])}</p></li>'
            for i, s in enumerate(c["process"]["steps"], 1)),
        "sector_chips": "".join(f"<li>{esc(s)}</li>" for s in c["sectors"]["items"]),
        "sector_examples": "".join(f"<li>{esc(s)}</li>" for s in c["sectors"]["examples"]),
        "about_values": "".join(
            f'<li><span class="card-icon">{icon(v["icon"])}</span>'
            f'<div><h3>{esc(v["title"])}</h3><p>{esc(v["text"])}</p></div></li>'
            for v in c["about"]["values"]),
        "icon_mail": icon("mail", "icon-sm"),
        "icon_phone": icon("phone", "icon-sm"),
        "icon_pin": icon("pin", "icon-sm"),
    }
    raw_html_keys = {"hero.title"}  # bilinçli olarak HTML içeren metinler

    def sub(m: re.Match) -> str:
        key = m.group(1)
        if key in extra:
            return extra[key]
        val = lookup(c, key)
        return val if key in raw_html_keys else esc(val)

    out = re.sub(r"\{\{([a-z0-9_.]+)\}\}", sub, tpl)
    left = re.findall(r"\{\{.*?\}\}", out)
    if left:
        raise SystemExit(f"Doldurulmamış alan: {left}")
    return out


def main():
    content = json.loads((SRC / "content.json").read_text(encoding="utf-8"))
    version = time.strftime("%Y%m%d%H%M")
    (SITE / "index.html").write_text(render("tr", content["tr"], version), encoding="utf-8")
    (SITE / "en").mkdir(exist_ok=True)
    (SITE / "en" / "index.html").write_text(render("en", content["en"], version), encoding="utf-8")
    shutil.copyfile(SITE / "assets" / "img" / "mark.svg", SITE / "favicon.svg")
    print("ok", version)


if __name__ == "__main__":
    main()
