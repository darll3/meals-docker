import json
from datetime import datetime
from pathlib import Path
from flask import Flask, request, redirect, url_for, render_template_string

app = Flask(__name__)
DATA_FILE = Path("data") / "meals.json"

TEMPLATE = """
<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <title>Учёт приёмов пищи</title>
</head>
<body>
  <h1>Учёт приёмов пищи</h1>
  <form method="POST">
    <input name="title" placeholder="Блюдо или перекус" required>
    <input name="kcal" type="number" min="1" placeholder="Ккал" required>
    <button type="submit">Добавить</button>
  </form>
  <p><strong>Всего калорий:</strong> {{ total_kcal }} ккал</p>
  {% if meals %}
    <ul>
      {% for m in meals %}
        <li>[{{ m.time }}] {{ m.title }} — {{ m.kcal }} ккал</li>
      {% endfor %}
    </ul>
  {% else %}
    <p>Записей пока нет.</p>
  {% endif %}
</body>
</html>
"""


def load_meals() -> list[dict]:
    if not DATA_FILE.exists():
        return []
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def save_meals(meals: list[dict]) -> None:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    DATA_FILE.write_text(
        json.dumps(meals, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        raw_kcal = request.form.get("kcal", "").strip()
        if title and raw_kcal.isdigit() and int(raw_kcal) > 0:
            meals = load_meals()
            meals.append({
                "title": title,
                "kcal": int(raw_kcal),
                "time": datetime.now().strftime("%Y-%m-%d %H:%M"),
            })
            save_meals(meals)
        return redirect(url_for("index"))

    meals = load_meals()
    total_kcal = sum(item.get("kcal", 0) for item in meals)
    return render_template_string(TEMPLATE, meals=meals, total_kcal=total_kcal)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)