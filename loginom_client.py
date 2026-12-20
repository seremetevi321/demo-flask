import os
from pathlib import Path

import requests
from dotenv import load_dotenv


load_dotenv(Path(__file__).with_name('.env'))
LOGINOM_URL = os.getenv('LOGINOM_URL', '').strip().rstrip('/')
DEMO_MODE = os.getenv('INSTACART_DEMO') == '1'


class IntegrationError(RuntimeError):
    pass


def get_rows(method: str, user_id: int) -> list[dict]:
    if DEMO_MODE:
        from demo_data import get_demo_rows

        return get_demo_rows(method, user_id)

    if not LOGINOM_URL:
        raise IntegrationError('Укажите адрес пакета Loginom в LOGINOM_URL.')

    url = f'{LOGINOM_URL}/{method}'
    try:
        response = requests.post(url, json={'Variables': {'user_id': user_id}}, timeout=15)
        response.raise_for_status()
    except requests.RequestException as exc:
        raise IntegrationError(f'Вызов Loginom не удался ({method}).') from exc

    try:
        rows = response.json()['DataSet']['Rows']
    except (ValueError, KeyError, TypeError) as exc:
        raise IntegrationError(f'Loginom вернул неверный формат ответа ({method}).') from exc

    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise IntegrationError(f'Loginom вернул неверный формат ответа ({method}).')
    return rows


def check_user_id(user_id: int) -> bool:
    rows = get_rows('CheckUserId', user_id)
    if len(rows) == 1:
        row = rows[0]
        if 'user_id' in row and row['user_id'] != user_id:
            raise IntegrationError('Loginom вернул результат для другого клиента.')
        exists = row.get('user_exists')
        if type(exists) in (bool, int) and exists in (0, 1):
            return bool(exists)
    raise IntegrationError('Loginom вернул неверный формат ответа (CheckUserId).')
