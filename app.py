import importlib.util
import os
import re
from pathlib import Path
from secrets import token_hex

from flask import Flask, jsonify, redirect, render_template, request, session, url_for

from loginom_client import DEMO_MODE, IntegrationError, check_user_id


BASE_DIR = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('business_rules', BASE_DIR / 'business-rules.py')
rules = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rules)

app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.getenv('SECRET_KEY') or token_hex(32),
    SESSION_COOKIE_SECURE=not DEMO_MODE and os.getenv('SESSION_COOKIE_SECURE') == 'true',
    SESSION_COOKIE_SAMESITE='Lax',
    MAX_CONTENT_LENGTH=16 * 1024,
)
app.json.ensure_ascii = False


def page(*, status=200, **context):
    return render_template('index.html', user_id=session.get('user_id'), demo_mode=DEMO_MODE, **context), status


@app.get('/')
def index():
    return page()


@app.post('/login')
def login():
    session.clear()
    value = request.form.get('user_id', '').strip()
    if not re.fullmatch(r'[0-9]{1,10}', value) or not 1 <= int(value) <= 2_147_483_647:
        return page(error='Введите целый user_id от 1 до 2 147 483 647.', status=400)

    user_id = int(value)
    try:
        if not check_user_id(user_id):
            return page(error=f'Клиент с user_id {user_id} не найден.', status=404)
    except IntegrationError as exc:
        return page(error=str(exc), status=502)

    session['user_id'] = user_id
    return redirect(url_for('index'), code=303)


@app.post('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'), code=303)


def analyse(user_id: int) -> tuple[dict, int]:
    result = {'products': [], 'prompt_text': None, 'recommendation': None}
    try:
        result['products'] = rules.get_user_history(user_id)
        if not result['products']:
            return {**result, 'error': 'У этого клиента пока нет истории покупок.'}, 404
        products_text = rules.build_products_text(result['products'])
        result['prompt_text'], result['recommendation'] = rules.ask_gigachat(user_id, products_text)
    except IntegrationError as exc:
        return {**result, 'error': str(exc)}, 502
    return result, 200


@app.post('/history')
def history():
    user_id = session.get('user_id')
    if user_id is None:
        return page(error='Сначала авторизуйтесь по user_id.', status=403)
    result, status = analyse(user_id)
    return page(status=status, **result)


@app.post('/api/history')
def api_history():
    user_id = session.get('user_id')
    if user_id is None:
        return jsonify(error='Сначала авторизуйтесь по user_id.'), 403
    result, status = analyse(user_id)
    if DEMO_MODE:
        result['demo_mode'] = True
    return jsonify(user_id=user_id, **result), status


if __name__ == '__main__':
    port = os.getenv('PORT')
    app.run(host='0.0.0.0' if port else '127.0.0.1', port=int(port or 5000))
