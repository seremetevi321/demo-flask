# Практическая работа 4 — Flask, Loginom и GigaChat

Шереметьев Илья, ИСТ-05. Пользователь вводит `user_id`. Flask проверяет его методом `CheckUserId`, запрашивает до десяти частых покупок через `GetUserHistory` и передаёт их в GigaChat. На странице показаны таблица, текст запроса и рекомендация. Тот же результат доступен через `POST /api/history` с cookie сессии.

На macOS приложение обращается к Loginom по REST API. Пакет `instacart_ws_sheremetev.lgp` опубликован из папки `ICT05/Sheremetev_Ilya`. SQL-запросы обоих методов лежат в `loginom/`. Для этой папки путь к базе Instacart в настройках подключения пакета указан как `../../datasets/instacart_db.sqlite`. В `.env.example` и Amvera используется один базовый адрес `https://edu.loginom.dev/lgi/rest/instacart_ws_sheremetev`. [Методы пакета Loginom](https://edu.loginom.dev/lgi/rest/instacart_ws_sheremetev/help)

## Проверка на Mac без аккаунтов

Нужен Python 3.12. Если его нет, установите `brew install python@3.12`. В папке проекта выполните:

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python run_demo.py
```

Откройте `http://127.0.0.1:5000`. Деморежим использует локальную SQLite с вымышленными покупками и подготовленные примеры рекомендаций. Он проверяет интерфейс и логику без Loginom и GigaChat.

| `user_id` | Результат |
| --- | --- |
| `1` | 10 товаров и пример рекомендации |
| `2` | Другая история покупок |
| `3` | Клиент существует, история пуста |
| `2147483647` | Клиент не найден |

## Запуск с Loginom и GigaChat

Скопируйте `.env.example` в `.env`, задайте `GIGA_KEY` и постоянный случайный `SECRET_KEY`. Адрес `LOGINOM_URL` уже указан в образце. Не отправляйте `.env` в GitHub.

```bash
cp .env.example .env
.venv/bin/python app.py
```

Откройте `http://127.0.0.1:5000`. Для проверки введите `1`, нажмите «Авторизоваться», затем «Запустить анализ». Для проверки отсутствующего клиента используйте `2147483647`. Без `GIGA_KEY` приложение покажет ошибку при анализе, но вход и получение истории через Loginom можно проверить отдельно.

Оба метода Loginom принимают `POST` с телом `{"Variables":{"user_id":1}}` и возвращают строки в `DataSet.Rows`. Проверка клиента принимает ответ с `user_exists` (в некоторых пакетах также есть `user_id`). При сбое внешнего сервиса приложение возвращает ошибку, а не подменяет реальные данные демоданными.

В `demo_rest_api.ipynb` сохранены результаты прямых вызовов Loginom и GigaChat. Для повторного запуска выполните `.venv/bin/python -m pip install -r requirements-notebook.txt` и откройте ноутбук в Jupyter или PyCharm.

## Публикация в Amvera

Приложение развёрнуто в регионе `Moscow-1`. 20 декабря 2026 года по HTTPS проверены вход для `user_id=1`, вывод десяти товаров и ответ GigaChat, отказ для `user_id=999999999` и выход из сессии. Этот прогон использовал учебный пакет `instacart_ws_maksimov`. После публикации `instacart_ws_sheremetev` оба метода нового пакета проверены напрямую, и `LOGINOM_URL` в Amvera обновлён. [Адрес приложения](https://demo-flask-ilya55.msk1.amvera.tech/) · [Панель проекта](https://cloud.amvera.ru/projects/applications/msk1/~/ilya55/demo-flask)

Конфигурация `amvera.yml` устанавливает зависимости и запускает Gunicorn на порту 8000. `LOGINOM_URL` и `SESSION_COOKIE_SECURE=true` заданы в переменных запуска, а `GIGA_KEY` и `SECRET_KEY` сохранены в секретах Amvera. При публикации из этого репозитория сохраните папки `templates`, `certs`, `demo` и `loginom`. В проверенной облачной сборке пути в трёх модулях адаптированы к загрузке файлов в корень через интерфейс Amvera.

[Репозиторий проекта](https://github.com/seremetevi321/demo-flask)
