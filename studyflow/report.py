"""Render a portable HTML report and machine-readable outputs."""

import csv
import hashlib
import json
from html import escape
from pathlib import Path


FILES = ("plan.json", "schedule.csv", "report.html")


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_json(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                          encoding="utf-8")


def render_html(plan):
    s = plan["summary"]
    cards = "".join(f'<div class="metric"><small>{label}</small><b>{value}</b></div>'
                    for label, value in [("Заданий", s["tasks"]), ("Под риском", s["at_risk"]),
                                         ("Запланировано, мин", s["scheduled"]),
                                         ("Не хватает, мин", s["remaining"])])
    names = {t["id"]: escape(t["title"]) for t in plan["tasks"]}
    task_rows = []
    for t in plan["tasks"]:
        state = '<span class="risk">Риск</span>' if t["remaining"] else '<span class="ok">В плане</span>'
        task_rows.append(f'<tr><td>{escape(t["title"])}</td><td>{t["deadline"]}</td>'
                         f'<td>{t["priority"]}</td><td>{t["scheduled"]} / {t["required"]}</td>'
                         f'<td>{t["remaining"]}</td><td>{state}</td></tr>')
    days = []
    for d in plan["days"]:
        pct = round(d["used"] / d["capacity"] * 100) if d["capacity"] else 0
        days.append(f'<tr><td>{d["date"]}</td><td><div class="track"><div class="bar" '
                    f'style="width:{pct}%"></div></div>{pct}%</td><td>{d["used"]} / '
                    f'{d["capacity"]}</td><td>{d["free"]}</td></tr>')
    allocations = "".join(f'<tr><td>{a["date"]}</td><td>{names[a["task_id"]]}</td>'
                          f'<td>{a["minutes"]}</td></tr>' for a in plan["allocations"])
    return f'''<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>StudyFlow — учебный план</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:#f3f6fa;color:#17283c;font:16px/1.5 system-ui,sans-serif}}main{{max-width:1080px;margin:auto;padding:36px 20px}}h1{{font-size:38px;margin:0}}h2{{margin:32px 0 12px}}.eyebrow{{font-size:12px;letter-spacing:2px;color:#336a78;font-weight:bold}}.muted{{color:#506275}}.metrics{{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px;margin:24px 0}}.metric{{background:white;border:1px solid #dce5eb;border-radius:12px;padding:18px}}.metric b{{display:block;font-size:30px}}.metric small{{color:#506275}}.table{{overflow:auto;background:white;border:1px solid #dce5eb;border-radius:12px}}table{{width:100%;border-collapse:collapse;white-space:nowrap}}th,td{{padding:12px 15px;text-align:left;border-bottom:1px solid #e8edf2}}th{{background:#e8f0f3;font-size:13px}}.risk,.ok{{font-weight:bold;border-radius:6px;padding:4px 8px}}.risk{{background:#ffeadc;color:#9b380e}}.ok{{background:#e3f3eb;color:#16644a}}.track{{width:110px;height:7px;background:#dce5eb;border-radius:5px;display:inline-block;margin-right:8px;overflow:hidden}}.bar{{height:100%;background:#33868b}}footer{{margin-top:32px;color:#506275;font-size:13px}}
</style></head><body><main><div class="eyebrow">STUDYFLOW / ПЛАНИРОВЩИК</div><h1>Учебная нагрузка</h1>
<p class="muted">Распределение времени до дедлайнов. Все значения времени — в минутах.</p>
<div class="metrics">{cards}</div><h2>Задания и риски</h2><div class="table"><table><thead><tr><th>Задание</th><th>Дедлайн</th><th>Приоритет</th><th>План / нужно</th><th>Остаток</th><th>Статус</th></tr></thead><tbody>{''.join(task_rows)}</tbody></table></div>
<h2>Нагрузка по дням</h2><div class="table"><table><thead><tr><th>Дата</th><th>Загрузка</th><th>План / лимит</th><th>Свободно</th></tr></thead><tbody>{''.join(days)}</tbody></table></div>
<h2>Расписание</h2><div class="table"><table><thead><tr><th>Дата</th><th>Задание</th><th>Минуты</th></tr></thead><tbody>{allocations}</tbody></table></div>
<footer>Риск означает, что в заданном календаре не удалось выделить всё требуемое время до срока сдачи. Это план, а не подтверждение выполнения.</footer></main></body></html>'''


def save_report(plan, tasks_path, capacity_path, output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    write_json(output / "plan.json", plan)
    with (output / "schedule.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=["date", "task_id", "minutes"], lineterminator="\n")
        writer.writeheader()
        writer.writerows(plan["allocations"])
    (output / "report.html").write_text(render_html(plan), encoding="utf-8")
    write_json(output / "manifest.json", {"project": "StudyFlow",
               "inputs": {"tasks": digest(tasks_path), "capacity": digest(capacity_path)},
               "files": {name: digest(output / name) for name in FILES}})
