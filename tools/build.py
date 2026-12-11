#!/usr/bin/env python3
"""Build a course website from course.yml and the Markdown files in the repository.

The engine (this file, assets/style.css, assets/fonts/) is shared across courses;
everything course-specific lives in course.yml at the repository root.
Template and instructions: https://github.com/zworie/course-site-template

    pip install pypandoc_binary pyyaml   # once; provides pandoc and a YAML reader
    python3 tools/build.py

Converts every Markdown file listed under docs: in course.yml into a styled HTML page
beside it, and generates the hub pages (index, weeks, homework, resources).
Refuses to build if a file that looks like a solution, key or exam is present (FORBIDDEN).
"""

import html
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("PyYAML not found. Run: pip install pyyaml")

ROOT = Path(__file__).resolve().parent.parent
C = yaml.safe_load((ROOT / "course.yml").read_text(encoding="utf-8"))

REPO = C["repo"]
BRANCH = C.get("branch", "main")
REPO_URL = f"https://github.com/{REPO}"
COLAB_URL = f"https://colab.research.google.com/github/{REPO}/blob/{BRANCH}/"
SITE = C["site"]
SHORT = SITE["short"]

# Anything whose file name matches this must never be published.
# (Prep and study guides are allowed: "Midterm_Prep_Guide", "Final_Study_Guide".)
FORBIDDEN = re.compile(
    r"solution|answer|instructor|[_-]key([_.-]|$)|(midterm|final)(?![_-](prep|study))", re.I)

WEEKS = C.get("weeks") or []
HOMEWORK = {str(h["n"]): h for h in (C.get("homework") or [])}
RESOURCES = C.get("resources") or []
HUBS = {"index.html": True, "weeks.html": bool(WEEKS),
        "homework.html": bool(HOMEWORK), "resources.html": bool(RESOURCES)}

DOC_TITLES = {}  # filled in collect_titles(); used for page <title>s

esc = html.escape


def as_html(path: str) -> str:
    """Site page for a path: .md becomes .html, anything else unchanged."""
    return path[:-3] + ".html" if path.endswith(".md") else path


def fill(text: str) -> str:
    return text.replace("{repo_url}", REPO_URL).replace("{branch}", BRANCH)


NAV = [(label, as_html(path)) for label, path in C["nav"] if HUBS.get(path, True)]


# --------------------------------------------------------------------------
def pandoc_path():
    exe = shutil.which("pandoc")
    if exe:
        return exe
    try:
        import pypandoc
        return pypandoc.get_pandoc_path()
    except Exception:
        sys.exit("pandoc not found. Install it, or run: pip install pypandoc_binary")


def check_forbidden():
    files = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"],
                           cwd=ROOT, capture_output=True, text=True).stdout.split("\n")
    bad = [p for p in files if p and FORBIDDEN.search(Path(p).name) and not p.startswith("tools/")]
    if bad:
        sys.exit("Refusing to build: these files look like solutions, keys or exams:\n  " + "\n  ".join(bad))


def rel(from_page: str, target: str) -> str:
    return os.path.relpath(ROOT / target, (ROOT / from_page).parent).replace(os.sep, "/")


MENU_ICON = ('<svg aria-hidden="true" width="18" height="18" viewBox="0 0 24 24" fill="none" '
             'stroke="currentColor" stroke-width="2" stroke-linecap="round">'
             '<path d="M4 7h16M4 12h16M4 17h16"/></svg>')

MATHJAX = r"""<script>
window.MathJax = { tex: { inlineMath: [['\\(', '\\)']], displayMath: [['\\[', '\\]']] } };
</script>
<script defer src="https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-chtml.js"></script>"""

NAV_SCRIPT = """<script>
(() => {
  const header = document.querySelector('.site-header');
  const inner = header.querySelector('.header-inner');
  const menu = document.getElementById('site-menu');
  const setHeight = () => document.documentElement.style.setProperty('--header-h', header.offsetHeight + 'px');
  new ResizeObserver(setHeight).observe(header);
  if (!Object.hasOwn(HTMLElement.prototype, 'popover')) {
    menu.removeAttribute('popover');
    header.classList.add('is-wide', 'no-popover');
    return;
  }
  let lastWidth = 0;
  const layout = () => {
    const width = header.clientWidth;
    const wide = header.classList.contains('is-wide');
    if (!wide && width <= lastWidth) return;
    lastWidth = width;
    const wasOpen = menu.matches(':popover-open');
    header.classList.add('is-measuring', 'is-wide');
    menu.removeAttribute('popover');
    if (inner.scrollWidth > inner.clientWidth) {
      header.classList.remove('is-wide');
      menu.setAttribute('popover', 'auto');
      if (wasOpen) menu.showPopover();
    }
    requestAnimationFrame(() => header.classList.remove('is-measuring'));
  };
  const ro = new ResizeObserver(layout);
  ro.observe(header);
  ro.observe(menu);
})();
</script>"""


def page(title, body, page_path, description="", active="", hero="", doc=False):
    r = lambda p: rel(page_path, p)
    cur = ' aria-current="page"'
    items = "".join(f'<li><a href="{r(h)}"{cur if n == active else ""}>{n}</a></li>' for n, h in NAV)
    cl, code = SITE.get("content_license"), SITE.get("code_license")
    licenses = ""
    if cl:
        licenses += f' · <a href="{r(as_html(cl["page"]))}">{esc(cl["label"])}</a>'
    if code:
        licenses += f' · <a href="{REPO_URL}/blob/{BRANCH}/{code["file"]}">{esc(code["label"])}</a>'
    tagline = f'<small>{esc(SITE["tagline"])}</small>' if SITE.get("tagline") else ""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description or SITE["title"])}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500&display=swap">
<link rel="preload" href="{r('assets/fonts/manrope-latin.woff2')}" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r('assets/style.css')}">
{MATHJAX if doc else ''}
</head>
<body{' class="doc"' if doc else ''}>
<a class="skip" href="#main">Skip to content</a>
{'<div class="progress" aria-hidden="true"></div>' if doc else ''}
<header class="site-header">
  <div class="header-inner">
    <a class="brand" href="{r('index.html')}"><span class="logo" aria-hidden="true">{esc(SITE["logo"])}</span><span class="brand-text"><b>{esc(SHORT)}</b>{tagline}</span></a>
    <nav class="site-nav" aria-label="Primary">
      <button class="menu-button" type="button" popovertarget="site-menu" aria-controls="site-menu">{MENU_ICON}<span>Menu</span></button>
      <ul id="site-menu" class="site-menu" popover="auto">{items}</ul>
    </nav>
  </div>
</header>
{f'<section class="hero">{hero}</section>' if hero else ''}
<main id="main" class="wrap">
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <span>{esc(SITE["footer"])}</span>
    <span><a href="{REPO_URL}">GitHub</a>{licenses}</span>
  </div>
</footer>
{NAV_SCRIPT}
</body>
</html>
"""


def section_of(md_rel: str):
    return C["docs"].get("sections", {}).get(md_rel.split("/")[0], "Home")


def render_doc(pandoc, md_path: Path):
    html_path = md_path.with_suffix(".html")
    page_rel = html_path.relative_to(ROOT).as_posix()
    md_rel = md_path.relative_to(ROOT).as_posix()
    frag = subprocess.run(
        [pandoc, str(md_path), "-f",
         "markdown+tex_math_dollars+pipe_tables+raw_html-implicit_figures-yaml_metadata_block",
         "-t", "html5", "--mathjax", "--wrap=none"],
        capture_output=True, text=True, check=True).stdout
    # Links between Markdown files point at their HTML pages on the site.
    frag = re.sub(r'href="(?!https?:)([^"#]+)\.md(#[^"]*)?"', r'href="\1.html\2"', frag)
    # Links to notebooks open in Colab.
    def colab(m):
        target = os.path.normpath(os.path.join(md_path.parent.relative_to(ROOT).as_posix(), m.group(1)))
        return f'href="{COLAB_URL}{target}" target="_blank" rel="noopener"'
    frag = re.sub(r'href="(?!https?:)([^"#]+\.ipynb)"', colab, frag)
    # Wide tables scroll inside their own box instead of the page.
    # Pandoc writes <table style="width:100%;"> for tables with long rows, so match any attributes.
    frag = re.sub(r"<table(\s[^>]*)?>", r'<div class="table-scroll" tabindex="0"><table\1>', frag).replace("</table>", "</table></div>")
    m = re.search(r"<h1[^>]*>(.*?)</h1>", frag, re.S)
    h1 = re.sub(r"<[^>]+>", "", m.group(1)).strip() if m else md_path.stem
    title = DOC_TITLES.get(md_rel, h1)
    section = section_of(md_rel)
    nav = dict(NAV)
    # Back link: to the section's hub page; documents that are themselves nav pages go Home.
    if section in nav and nav[section] in HUBS and section != "Home":
        back, back_label = nav[section], section
    else:
        back, back_label = "index.html", "Home"
    dl = [f'<a class="pill" href="{md_path.name}" download>Markdown</a>']
    pdf = md_path.with_suffix(".pdf")
    if pdf.exists():
        dl.insert(0, f'<a class="pill" href="{pdf.name}" download>PDF</a>')
    body = (f'<div class="docbar"><a class="back" href="{rel(page_rel, back)}">← {back_label}</a>'
            f'<span class="dl">{" ".join(dl)}</span></div>\n<article class="prose">\n{frag}\n</article>')
    html_path.write_text(page(f"{title} – {SHORT}", body, page_rel, active=section, doc=True),
                         encoding="utf-8")


def href(path: str, page_path: str):
    """Where a material links: HTML page for Markdown, Colab for notebooks, else the file."""
    q = ROOT / path
    if not q.exists():
        sys.exit(f"Missing file referenced in course.yml: {path}")
    if q.suffix == ".md":
        return rel(page_path, path[:-3] + ".html"), False
    if q.suffix == ".ipynb":
        return COLAB_URL + path, True
    return rel(page_path, path), False


def link(target: str):
    """Link from the site root for course.yml 'link' fields (files are checked; page#anchor is not)."""
    if target.endswith((".md", ".ipynb", ".pdf", ".csv")):
        h, ext = href(target, "index.html")
        return h, ext
    return target, False


def ext_attr(external):
    return ' target="_blank" rel="noopener"' if external else ""


def write(name, title, body, active, description="", hero=""):
    (ROOT / name).write_text(page(title, body, name, description, active, hero), encoding="utf-8")


def band(title, intro):
    return f'<div class="wrap"><h1>{esc(title)}</h1><p>{intro}</p></div>'


def anchor(w):
    return "w" + str(w["n"]).split("–")[0]


def build_index():
    H = C["home"]
    btns = "".join(f'<a class="btn {b.get("style", "primary")}" href="{link(b["link"])[0]}">{esc(b["label"])}</a>'
                   for b in H.get("buttons", []))
    steps = "".join(f'<li><a href="{link(s["link"])[0]}"><b>{esc(s["title"])}</b><span>{esc(s["text"])}</span></a></li>'
                    for s in H.get("start", []))
    start = f'\n  <ol class="start" aria-label="Start here">\n    ' + steps.replace("</li><li>", "</li>\n    <li>") + "\n  </ol>" if steps else ""
    hero = f"""<div class="wrap hero-grid">
  <div>
    <p class="kicker">{esc(H["kicker"])}</p>
    <h1>{H["title_html"]}</h1>
    <p class="basis">{esc(H["based_on"])}</p>
    <p class="lede">{esc(H["lede"])}</p>
    <p class="actions">{btns}</p>
  </div>{start}
</div>"""

    def track(part, label):
        chips = "".join(
            f'<li><a href="weeks.html#{anchor(w)}"><span class="num">{w["n"]}</span>{esc(w["title"])}</a></li>'
            for w in WEEKS if w["part"] == part)
        return f'<section class="track"><h3>{label}</h3><ol>{chips}</ol></section>'

    labels = {p["id"]: p.get("label", "") for p in C.get("parts", [])}
    sections = []
    if H.get("about"):         # one full-width card between the hero and "How to use these materials"
        a = H["about"]
        sections.append(f'<div class="audience about">\n  <article>\n    <h3>{esc(a["title"])}</h3>\n'
                        f'    <p>{fill(a["html"])}</p>\n  </article>\n</div>')
    if H.get("audience"):
        cards = "\n".join(f'  <article>\n    <h3>{esc(a["title"])}</h3>\n    <p>{fill(a["html"])}</p>\n  </article>'
                          for a in H["audience"])
        sections.append(f'<h2 class="section-title">How to use these materials</h2>\n<div class="audience">\n{cards}\n</div>')
    if H.get("timeline"):
        rows = []
        for t in H["timeline"]:
            if "part" in t:
                rows.append("  " + track(t["part"], labels.get(t["part"], "")))
            else:
                rows.append(f'  <a class="milestone" href="{link(t["link"])[0]}"><span class="num">{esc(str(t["badge"]))}</span>'
                            f'<b>{esc(t["milestone"])}</b><small>{esc(t.get("note", ""))}</small></a>')
        sections.append(f'<h2 class="section-title">{esc(H.get("timeline_title", "At a glance"))}</h2>\n'
                        f'<div class="tracks">\n' + "\n".join(rows) + "\n</div>")
    if H.get("tiles"):
        tiles = "\n".join(f'  <a class="tile" href="{link(t["link"])[0]}"><b>{esc(t["title"])}</b><small>{esc(t["text"])}</small></a>'
                          for t in H["tiles"])
        sections.append(f'<h2 class="section-title">Jump in</h2>\n<div class="tiles">\n{tiles}\n</div>')
    if H.get("fineprint"):
        notes = "\n".join(f"  <p>{fill(n)}</p>" for n in H["fineprint"])
        sections.append(f'<div class="fineprint">\n{notes}\n</div>')
    body = "\n" + "\n\n".join(sections) + "\n"
    write("index.html", SITE["title"], body, "Home", SITE.get("description", ""), hero)


def week_card(w, page_path="weeks.html"):
    links = []
    for kind, label, path in w.get("items", []):
        h, ext = href(path, page_path)
        sr = '<span class="sr"> (opens in Colab)</span>' if ext else ""
        links.append(f'<a class="chip {kind}" href="{h}"{ext_attr(ext)}>{esc(label)}{sr}</a>')
    for n in w.get("hw", []):
        links.append(f'<a class="chip hw" href="{as_html(HOMEWORK[str(n)]["file"])}">HW {n}</a>')
    footer = f'<footer>{"".join(links)}</footer>' if links else ""
    return f"""<article class="week {w['part']}" id="{anchor(w)}">
  <header><span class="badge" aria-hidden="true">{w['n']}</span><hgroup><p class="eyebrow">Week {w['n']}</p><h2>{esc(w['title'])}</h2></hgroup></header>
  <p>{esc(w['summary'])}</p>
  {footer}
</article>"""


def build_weeks():
    out = []
    for part in C.get("parts", []):
        cards = "".join(week_card(w) for w in WEEKS if w["part"] == part["id"])
        if part.get("label"):
            out.append(f'<h2 class="section-title {part["id"]}">{part["label"]}</h2>')
        out.append(f'<div class="cards">{cards}</div>')
    legend = ('<p class="legend"><span class="chip notes">Notes</span><span class="chip lab">Lab · Colab</span>'
              '<span class="chip hw">Homework</span><span class="chip extra">Extra</span></p>')
    write("weeks.html", f"Weeks – {SHORT}", legend + "".join(out), "Weeks",
          hero=band("Weeks", C.get("weeks_intro", "")))


def build_homework():
    cards = []
    for n, h in HOMEWORK.items():
        page_h = as_html(h["file"])
        btns = [f'<a class="chip notes" href="{page_h}">Read<span class="sr"> Homework {n}</span></a>']
        pdf = h["file"][:-3] + ".pdf"
        if (ROOT / pdf).exists():
            btns.append(f'<a class="chip extra" href="{pdf}" download>PDF<span class="sr"> of Homework {n}</span></a>')
        if h.get("starter"):
            href(h["starter"], "homework.html")  # existence check
            btns.append(f'<a class="chip lab" href="{COLAB_URL}{h["starter"]}" target="_blank" rel="noopener">Starter<span class="sr"> for Homework {n} (opens in Colab)</span></a>')
        cards.append(f"""<article class="week {h.get('part', '')}">
  <header><span class="badge" aria-hidden="true">{n}</span><hgroup><p class="eyebrow">{h['week']}</p><h2>Homework {n}</h2></hgroup></header>
  <p>{esc(h['topic'])}</p>
  <footer>{"".join(btns)}</footer>
</article>""")
    write("homework.html", f"Homework – {SHORT}", f'<div class="cards">{"".join(cards)}</div>', "Homework",
          hero=band("Homework", C.get("homework_intro", "")))


def build_resources():
    blocks = []
    for res in RESOURCES:
        lis = []
        for t, p in res["items"]:
            h, ext = href(p, "resources.html")
            tag = '<span class="tag">Colab</span>' if ext else ""
            lis.append(f'<li><a href="{h}"{ext_attr(ext)}>{esc(t)}</a>{tag}</li>')
        blocks.append(f'<article class="res"><h2>{esc(res["title"])}</h2><p>{esc(res.get("intro", ""))}</p><ul>{"".join(lis)}</ul></article>')
    write("resources.html", f"Resources – {SHORT}", f'<div class="res-grid">{"".join(blocks)}</div>',
          "Resources", hero=band("Resources", C.get("resources_intro", "")))


def collect_titles():
    for w in WEEKS:
        for kind, label, p in w.get("items", []):
            if p.endswith(".md"):
                DOC_TITLES[p] = f'Week {w["n"]}: {w["title"]}' if kind == "notes" else f'Week {w["n"]} {label}'
    for n, h in HOMEWORK.items():
        DOC_TITLES[h["file"]] = f"Homework {n}: {h['topic']}"
    for res in RESOURCES:
        for t, p in res["items"]:
            DOC_TITLES[p] = t
    DOC_TITLES.update(C["docs"].get("titles") or {})


def main():
    check_forbidden()
    pandoc = pandoc_path()
    collect_titles()
    docs_cfg = C["docs"]
    docs = [ROOT / p for p in docs_cfg.get("root", []) if (ROOT / p).exists()] + sorted(
        p for d in docs_cfg.get("dirs", []) for p in (ROOT / d).rglob("*.md"))
    for md in docs:
        render_doc(pandoc, md)
    build_index()
    hubs = 1
    if WEEKS:
        build_weeks(); hubs += 1
    if HOMEWORK:
        build_homework(); hubs += 1
    if RESOURCES:
        build_resources(); hubs += 1
    (ROOT / ".nojekyll").touch()
    print(f"Built {hubs} hub pages and {len(docs)} document pages.")


if __name__ == "__main__":
    main()
