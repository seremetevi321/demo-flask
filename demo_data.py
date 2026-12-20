from contextlib import closing
from pathlib import Path
import sqlite3


ROOT = Path(__file__).resolve().parent
SCHEMA_AND_DATA = (ROOT / 'demo' / 'fixtures.sql').read_text(encoding='utf-8')
QUERIES = {
    method: (ROOT / 'loginom' / f'{method}.sql').read_text(encoding='utf-8')
    for method in ('CheckUserId', 'GetUserHistory')
}
DEMO_RECOMMENDATIONS = {
    1: (
        'В ваших заказах чаще всего встречаются греческий йогурт и бананы. '
        'Попробуйте добавить к ним овсяные хлопья или замороженные ягоды для завтрака.'
    ),
    2: (
        'Вы регулярно покупаете ржаной хлеб и томаты. '
        'Попробуйте добавить хумус к хлебу или сладкий перец к томатам.'
    ),
}


def get_demo_rows(method: str, user_id: int) -> list[dict]:
    with closing(sqlite3.connect(':memory:')) as db:
        db.row_factory = sqlite3.Row
        db.executescript(SCHEMA_AND_DATA)
        return [dict(row) for row in db.execute(QUERIES[method], {'user_id': user_id})]
