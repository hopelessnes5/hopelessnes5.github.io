"""Generate the static project catalogue. Run with Python 3.10+."""
import json
import re
from html import escape as h
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GITHUB = "https://github.com/hopelessnes5"


def page(path, title, description, body):
    target = ROOT / path
    target.parent.mkdir(exist_ok=True)
    prefix = "../" if "/" in path else "./"
    target.write_text(f"""<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{h(title)} · hopelessnes5</title>
<meta name="description" content="{h(description)}">
<link rel="stylesheet" href="{prefix}style.css">
</head>
<body>
<a class="skip" href="#main">К содержанию</a>
<header><a class="brand" href="{prefix}">hopelessnes5</a>
<nav><a href="{prefix}#projects">Проекты</a><a href="{GITHUB}">GitHub ↗</a></nav></header>
<main id="main">{body}</main>
<footer><span>© hopelessnes5</span><a href="#main">Наверх ↑</a></footer>
</body></html>
""", encoding="utf-8")


def card(p):
    name = h(p["name"])
    return f"""<a class="card" href="{name}/" data-group="{h(p['category'])}">
<div><h2>{name}</h2><span>{h(p['category'])} · {h(p['language'])}</span></div>
<p>{h(p['description'])}</p></a>"""


def project(i, p):
    name = p["name"]
    assert re.fullmatch(r"[a-zA-Z0-9_.-]+", name) and name not in (".", "..")
    repo = GITHUB + "/" + name
    repo = p.get("repository", repo)
    links = {"Репозиторий ↗": repo} if repo else {}
    links.update(p.get("links", {}))
    actions = "".join(f'<a href="{h(url)}">{h(label)}</a>' for label, url in links.items())
    details = "".join(f"<li>{h(line)}</li>" for line in p["details"])
    nxt = h(projects[(i+1) % len(projects)]["name"])
    page(name + "/index.html", name, p["description"], f"""
<a class="back" href="../#projects">← Все проекты</a>
<article>
<small>{h(p['category'])} · {h(p['language'])}</small>
<h1>{name}</h1><p>{h(p['description'])}</p>
<div class="actions">{actions}</div>
<h2>О проекте</h2><ul>{details}</ul>
<a class="next" href="../{nxt}/">Далее · {nxt} →</a></article>""")


def catalogue():
    groups = dict.fromkeys(p["category"] for p in projects)
    filters = "".join(f'<button aria-pressed="false">{h(g)}</button>' for g in groups)
    cards = "\n".join(card(p) for p in projects)
    page("index.html", "Проекты", "Каталог открытых проектов hopelessnes5", f"""
<div id="projects" class="heading"><h1>Проекты</h1>
<output aria-live="polite">Показано {len(projects)} из {len(projects)}</output></div>
<p><a href="progress/">Карты и история реконструкции →</a></p>
<div class="filters" role="group" aria-label="Категории проектов" hidden><button aria-pressed="true">Все</button>{filters}</div>
<div class="grid">{cards}</div>
<script>
const bar = document.querySelector('.filters');
bar.hidden = false;
bar.addEventListener('click', event => {{
  const selected = event.target.closest('button');
  if (!selected) return;
  for (const button of bar.children) button.setAttribute('aria-pressed', button === selected);
  const cards = document.querySelectorAll('.card');
  let count = 0;
  for (const card of cards) {{
    card.hidden = selected !== bar.firstElementChild && card.dataset.group !== selected.textContent;
    if (!card.hidden) count++;
  }}
  document.querySelector('output').textContent = `Показано ${{count}} из ${{cards.length}}`;
}});
</script>""")


SLUGS = ("openprototype", "hyperlinked", "bfv")
FILES = ("map.svg", "history.json", "history.html")


def load_coverage(paths):
    """Import only complete bundles from the three trusted local repositories."""
    bundles, tools = {}, None
    for root in paths:
        folder = root / "docs/coverage"
        shared = [(root / "tools/coverage" / name).read_text(encoding="utf-8")
                  for name in ("dashboard.py", "history.py", "reconstruction.py")]
        if tools is not None and tools != shared:
            raise ValueError(f"Different coverage generators in {root}")
        tools = shared
        files = {name: (folder / name).read_bytes() for name in FILES}
        data = json.loads(files["history.json"])
        slug = data["project"]
        if slug not in SLUGS or slug in bundles or data["schema"] != 1:
            raise ValueError(f"Unexpected coverage bundle at {root}")
        bundles[slug] = files
    if set(bundles) != set(SLUGS):
        raise ValueError("Provide one working copy of each project")
    for slug, files in bundles.items():
        dest = ROOT / "progress" / slug
        dest.mkdir(exist_ok=True, parents=True)
        for name, body in files.items():
            if name == "history.html":
                body = body.replace(b'https://hopelessnes5.github.io/progress/', b'../index.html')
            (dest / name).write_bytes(body)


def progress():
    sections = []
    for slug in SLUGS:
        folder = ROOT / "progress" / slug
        data = json.loads((folder / "history.json").read_bytes())
        if data.get("schema") != 1 or data.get("project") != slug:
            raise ValueError(f"Invalid progress data in {folder}")
        primary = data["metrics"][0]
        a, b = data["current"][primary["id"]]
        name = h(data["name"])
        sections.append(f"""<section class="coverage" id="{slug}">
<div class="heading"><h2><a href="{slug}/history.html">{name}</a></h2>
<strong>{a}/{b} · {100*a/b:.2f}%</strong></div>
<p>{h(primary['rule'])}</p>
<nav><a href="{slug}/history.html">История по дням →</a><a href="{slug}/history.html#map">Оставшиеся записи</a><a href="{slug}/map.svg">Карта SVG</a>
<a href="{slug}/history.json">Данные JSON</a><a href="{GITHUB}/{h(data['repo'])}">GitHub ↗</a></nav>
<a href="{slug}/map.svg"><img src="{slug}/map.svg" alt="{name} · {h(primary['name'])}" loading="lazy"></a></section>""")
    page("progress/index.html", "Прогресс реконструкции", "Карты и история трёх проектов", f"""
<h1>Прогресс реконструкции</h1>
<p>Во всех трёх проектах одна ячейка соответствует одной функции в конкретном образе. Зелёный цвет означает реализацию C++, жёлтый — частичную реализацию, синий — изученное поведение, серый — известный адрес. Процент показывает долю зелёных ячеек в реестре проекта.</p>
<nav><a href="#openprototype">OpenPrototype</a><a href="#hyperlinked">Hyperlinked</a><a href="#bfv">Battlefield Vietnam</a></nav>
{''.join(sections)}""")
    # Keep the original public bookmark usable, including on file://.
    (ROOT / "OpenPrototype/history.html").write_text(
        '<!doctype html><html lang="ru"><meta charset="utf-8">'
        '<meta http-equiv="refresh" content="0;url=../progress/openprototype/history.html">'
        '<title>OpenPrototype</title><a href="../progress/openprototype/history.html">'
        'История OpenPrototype</a></html>\n', encoding="utf-8")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sync", type=Path, nargs=3, metavar="REPO",
                        help="read coverage bundles from three trusted project roots")
    args = parser.parse_args()
    if args.sync:
        load_coverage(args.sync)
    projects = json.loads((ROOT / "projects.json").read_text(encoding="utf-8-sig"))
    catalogue()
    for index, item in enumerate(projects):
        project(index, item)
    progress()
