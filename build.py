"""Generate the static project catalogue. Run with Python 3.10+."""
import json
import math
import re
from html import escape as h
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GITHUB = "https://github.com/hopelessnes5"
colors = ["#90c6ff", "#ffbc8a"]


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
    if name == "OpenPrototype":
        links = {"История прогресса →": "history.html", **links,
                 "Карта функций ↗": repo + "/blob/master/docs/progress.svg"}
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


def history(source):
    from datetime import date
    raw = source.read_text(encoding="utf-8-sig")
    tables = re.findall(r"<tbody>(.*?)</tbody>", raw, re.S)
    if len(tables) != 2:
        raise ValueError("Expected registry and archive tables in OpenPrototype history")

    def parse(table, count):
        rows = []
        for tr in re.findall(r"<tr>(.*?)</tr>", table, re.S):
            cells = re.findall(r"<td>(.*?)</td>", tr)
            if len(cells) != count:
                raise ValueError(f"Unexpected columns: {tr}")
            day = date.fromisoformat(cells[0])
            commit = re.fullmatch(r"<code>([0-9a-f]+)</code>", cells[1]).group(1)
            done, total = map(int, cells[2].split("/"))
            rows.append((day, commit, done, total, int(cells[-1])))
        if not rows:
            raise ValueError("Missing history rows")
        return sorted(rows)

    current, archive = parse(tables[0], 6), parse(tables[1], 5)
    days = sorted({row[0] for row in current + archive})
    positions = {day: i for i, day in enumerate(days)}
    span = max(1, len(days) - 1)
    width = max(900, 120 + 86 * span)
    repo = GITHUB + "/OpenPrototype"
    graph = [f'<svg role="img" aria-label="Доля моделей C++ и прирост по датам" viewBox="0 0 {width} 506" style="min-width:{width * .84}px" fill="#c6ceda" font-size="15">']
    for tick in range(0, 101, 20):
        y = 260 - tick * 2
        graph.append(f'<path d="M66 {y}H{width-32}" stroke="#38404b"/><text x="12" y="{y+5}">{tick}%</text>')
    graph.append(f'<text x="20" y="337">Изменение числа моделей</text><path d="M66 421H{width-32}" stroke="#626d7d"/>')

    def x(day):
        return 88 + (width-148) * positions[day] / span

    def change(rows, i):
        return rows[i][2] - rows[i-1][2] if i else 0

    peak = max(1, *(abs(change(rows, i)) for rows in [archive, current] for i in range(len(rows))))
    for day in days:
        graph.append(f'<text x="{x(day)}" y="286" text-anchor="middle">{day:%d.%m.%y}</text>')
    for idx, rows in enumerate([archive, current]):
        color = colors[1-idx]
        points = [(x(d), 260-200*n/t) for d, _, n, t, _ in rows]
        line = " ".join(f"{a},{b}" for a,b in points)
        dash = "8 5" if idx == 0 else "none"
        graph.append(f'<polyline stroke-dasharray="{dash}" points="{line}" fill="none" stroke="{color}" stroke-width="3"/>')
        for i, (a,b) in enumerate(points):
            d, _, n, t, _ = rows[i]
            pct = f"{100*n/t:.1f}%".replace(".", ",")
            graph.append(f'<circle cx="{a}" cy="{b}" r="{8-idx*4}" fill="{color}"><title>{d} · {n}/{t} · {pct}</title></circle>')
            graph.append(f'<text x="{a}" y="{b+27-idx*42}" text-anchor="middle" fill="{color}">{pct}</text>')
            if i:
                delta = change(rows, i)
                height = math.copysign(max(2, abs(delta) * 43 / peak), delta) if delta else 0
                graph.append(f'<rect x="{a-26+idx*28}" y="{421-max(0,height)}" width="24" height="{abs(height)}" fill="{color}"/>')
                graph.append(f'<text x="{a-14+idx*28}" y="{411-height if delta>=0 else 438-height}" text-anchor="middle">{delta:+}</text>')
    graph.append("</svg>")

    compact = []
    by_date = {day: [] for day in days}
    for label, kind, rows in [("Архив", "archive", archive), ("Реестр", "registry", current)]:
        for i, (d, _, n, t, _) in enumerate(rows):
            delta = f"{change(rows, i):+}" if i else "—"
            percent = 100*n/t
            pct = f"{percent:.1f}%".replace(".", ",")
            by_date[d].append(f'<div class="measurement {kind}"><span>{label}</span><i style="width:{percent}%"></i>{pct}<b>{delta}</b></div>')
    for d, items in by_date.items():
        compact.append(f'<section><strong>{d:%d.%m.%Y}</strong>{"".join(items)}</section>')

    def table(rows, label):
        result = []
        for i in reversed(range(len(rows))):
            d, commit, n, t, covered = rows[i]
            delta = f"{change(rows,i):+}" if i else "—"
            pct = f"{100*n/t:.1f}%".replace(".", ",")
            result.append(f'<tr><td>{d}</td><td><a href="{repo}/commit/{commit}"><code>{commit}</code></a></td><td>{n}/{t}</td><td>{pct}</td><td>{delta}</td><td>{covered}</td></tr>')
        return f"""<div class="scroll" role="region" aria-label="{label}" tabindex="0"><table>
<thead><tr><th>Дата</th><th>Коммит</th><th>Модели / всего</th><th>Доля</th><th>Прирост</th><th>Покрыто</th></tr></thead>
<tbody>{''.join(result)}</tbody></table></div>"""

    day, _, done, total, _ = current[-1]
    description = "История моделей рендера OpenPrototype. Доля показывает состояние реестра функций, а не процент исследования всей игры."
    page("OpenPrototype/history.html", "История прогресса — OpenPrototype", description, f"""
<a href="./" class="back">← OpenPrototype</a>
<div><small>Данные на {day:%d.%m.%Y}</small></div>
<h1>История прогресса</h1>
<p>{description}</p>
<h2>{done} из {total} записей реестра имеют статус model</h2>
<p><strong style="color:{colors[1]}">┄ Архив · evidence</strong>　 <strong style="color:{colors[0]}">━ Реестр на дату коммита</strong></p>
<p>Доля моделей и изменение их числа с предыдущего замера. У двух рядов разные знаменатели, поэтому прирост рассчитан отдельно для каждого.</p>
<div class="scroll chart" role="region" tabindex="0" aria-label="График по датам замеров с равным шагом">{''.join(graph)}</div>
<div class="compact">{''.join(compact)}</div>
<div class="actions"><a href="{repo}/blob/master/docs/progress.svg">Карта функций ↗</a>
<a href="{repo}/blob/master/docs/history.json">Данные JSON ↗</a><a href="{repo}">Репозиторий ↗</a></div>
<h2>Реестр по дням</h2>
<p>Для каждого дня берётся последний коммит по цепочке первых родителей HEAD (UTC), содержащий <code>docs/progress/functions.json</code>. Доля равна числу записей со статусом <code>model</code>, делённому на размер реестра. «Покрыто» показывает число записей со статусом <code>covered</code>.</p>
{table(current,"Реестр по дням")}
<h2>Архив прежней метрики</h2>
<p>В знаменателе — уникальные адреса <code>entry=</code> из <code>research/renderer/evidence/*.txt</code> на дату коммита, ограниченные реестром из 70 адресов на момент публикации. Статусы взяты из того же реестра. Для каждой модели дополнительно проверялось наличие исходника на дату коммита.</p>
{table(archive,"Архив прежней метрики")}""")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--history-html", type=Path)
    args = parser.parse_args()
    if args.history_html:
        history(args.history_html)
    else:
        projects = json.loads((ROOT / "projects.json").read_text(encoding="utf-8-sig"))
        catalogue()
        for index, item in enumerate(projects):
            project(index, item)
