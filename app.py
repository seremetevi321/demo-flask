import importlib.util
import os
from pathlib import Path

import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request, session

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")
app = Flask(__name__)
app.secret_key = os.environ["SECRET_KEY"]
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")
CHECK_URL = os.environ["LOGINOM_BASE_URL"].rstrip("/") + "/CheckUserId"


def load_business_rules():
    spec = importlib.util.spec_from_file_location("business_rules", BASE_DIR / "business-rules.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def page(error=None, products=None, prompt_text=None, recommendation=None):
    return render_template(
        "index.html", user_id=session.get("user_id"), error=error,
        products=products, prompt_text=prompt_text, recommendation=recommendation,
    )


@app.get("/")
def index():
    return page()


@app.post("/login")
def login():
    session.clear()
    text = request.form.get("user_id", "").strip()
    if not text.isascii() or not text.isdigit() or len(text) > 10 or int(text) < 1:
        return page("Введите положительный целый user_id"), 400
    user_id = int(text)
    try:
        response = requests.post(CHECK_URL, json={"Variables": {"user_id": user_id}}, timeout=30)
        response.raise_for_status()
        row = response.json()["DataSet"]["Rows"][0]
        if int(row["user_id"]) != user_id or row["user_exists"] not in (0, 1):
            raise ValueError("Неверный ответ проверки")
        if not row["user_exists"]:
            return page("Клиент не найден"), 404
    except (requests.RequestException, ValueError, KeyError, IndexError, TypeError):
        return page("Не удалось проверить клиента в Loginom. Повторите запрос позже."), 502
    session["user_id"] = user_id
    return page()


@app.post("/logout")
def logout():
    session.clear()
    return page()


@app.post("/history")
@app.post("/api/history")
def history():
    api = request.path.startswith("/api/")
    user_id = session.get("user_id")
    if not user_id:
        message = "Сначала авторизуйтесь по user_id"
        return (jsonify(error=message) if api else page(message)), 403
    rows = []
    prompt = None
    answer = None
    error = None
    status = 200
    try:
        rules = load_business_rules()
        rows = rules.get_user_history(user_id)
        if rows:
            prompt, answer = rules.ask_gigachat(user_id, rules.build_products_text(rows))
        else:
            error = "У клиента пока нет истории покупок"
    except Exception:
        status = 502
        app.logger.error("Ошибка обработки истории клиента")
        error = "Не удалось получить данные или рекомендацию. Повторите запрос позже."
    if api:
        return jsonify(user_id=user_id, products=rows, prompt_text=prompt, recommendation=answer, error=error), status
    return page(error, rows, prompt, answer), status


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))
