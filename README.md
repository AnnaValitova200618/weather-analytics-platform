# Weather Analytics Platform

Учебный проект: генератор синтетических метеонаблюдений, ClickHouse и аналитика. База и генератор разработаны в отдельном этапе коллегой; аналитика дополняет их без замены исходного кода.

## Структура проекта

```text
weather-analytics-platform/
├── analytics/                      # Аналитика и визуализация данных
│   ├── notebooks/
│   │   └── weather_analysis.ipynb   # Аналитический Jupyter Notebook
│   ├── sql/                         # SQL-запросы и представления
│   │   ├── 01_hourly_temperature.sql
│   │   ├── 02_station_comparison.sql
│   │   ├── 03_quality_anomalies.sql
│   │   ├── 04_recent_readings.sql
│   │   └── 05_superset_views.sql
│   ├── tests/                       # Тесты детектора аномалий
│   ├── results/                     # Результаты выполнения анализа
│   ├── anomalies.py                 # Независимый детектор аномалий
│   ├── demo.py                      # Демонстрация данных и агрегатов
│   ├── run_notebook.py              # Автоматический запуск Notebook
│   ├── setup_views.py               # Подготовка аналитических представлений
│   ├── verify_superset.py           # Проверка настройки Superset
│   ├── requirements.txt
│   ├── Dockerfile
│   ├── README.md
│   └── FINDINGS.md                  # Результаты и ограничения анализа
│
├── clickhouse/
│   └── init/
│       ├── 01_schema.sql            # Схема БД, таблицы и Materialized View
│       └── 02_seed_stations.sql     # Начальные данные метеостанций
│
├── generator/                       # Генератор синтетических метеоданных
│   ├── src/
│   │   ├── config.py                # Конфигурация и параметры генерации
│   │   ├── database.py              # Подключение и запись в ClickHouse
│   │   ├── weather.py               # Генерация погодных показателей
│   │   ├── anomalies.py              # Генерация аномальных значений
│   │   ├── generator.py              # Формирование метеонаблюдений
│   │   ├── main.py                   # Основной цикл генератора
│   │   └── __init__.py
│   ├── requirements.txt
│   └── Dockerfile
│
├── superset/                        # Конфигурация Apache Superset
│   ├── bootstrap.py                 # Первоначальная настройка Superset
│   ├── init.sh                      # Скрипт инициализации
│   ├── superset_config.py           # Конфигурация Superset
│   ├── Dockerfile
│   └── README.md
│
├── ops/
│   └── run_generator.py             # Скрипт запуска генератора в Compose
│
├── docs/
│   ├── images/                      # Скриншоты дашборда и графиков
│   └── acceptance.md                # Проверка требований и план приёмки
│
├── docker-compose.yml               # Запуск и взаимодействие сервисов
├── .env.example                     # Пример переменных окружения
├── .gitignore
├── .gitattributes
└── README.md
```

Основные компоненты проекта:

- **ClickHouse** — хранение исходных метеонаблюдений и почасовых агрегатов.
- **Generator** — создание и пакетная отправка синтетических погодных данных.
- **JupyterLab** — исследовательский анализ данных и построение графиков.
- **Apache Superset** — интерактивный дашборд и визуализация показателей.
- **PostgreSQL** — хранение метаданных Superset.
- **Redis** — кэширование результатов запросов Superset.

## Архитектура

```mermaid
flowchart LR
  Generator[Генератор] --> CH[(ClickHouse)]
  CH --> MV[Почасовые агрегаты]
  MV --> BI[Superset]
  CH --> BI
  CH --> JL[JupyterLab]
  BI --> PG[(PostgreSQL: дашборды и пользователи)]
  BI --> Cache[(Redis: кэш на 10 секунд)]
```

## Первый запуск

Скопируйте .env.example в .env, если этого файла ещё нет. Замените примеры паролей и токена своими значениями. Выполните `docker compose up -d --build` в корне проекта. Все сервисы описаны в docker-compose.yml. Служба bi-views завершится после подготовки витрин.

| Сервис | Адрес или порт | Доступ |
|---|---|---|
| Superset | http://localhost:8088/superset/dashboard/meteopulse/ | admin, пароль SUPERSET_ADMIN_PASSWORD |
| JupyterLab | http://localhost:8888/lab | JUPYTER_TOKEN |
| ClickHouse | 8123 HTTP, 9000 native | weather_user, CLICKHOUSE_PASSWORD |
| PostgreSQL / Redis | 5432 / 6379 внутри Compose | пароль PostgreSQL — POSTGRES_PASSWORD |

Откройте notebooks/weather_analysis.ipynb в JupyterLab и выполните Run All. Для автоматического прогона используйте `docker compose exec -T jupyter python analytics/run_notebook.py`. Выходной файл появится в analytics/results.

PostgreSQL сохраняет метаданные в отдельном томе. При переходе со старого локального SQLite проектный дашборд создаётся заново; пользовательские правки в старой метабазе автоматически не переносятся. Старый том сохраняется. Кэш результатов Redis обновляется через 10 секунд. Для проверки фильтра выберите город и нажмите Apply filters.

## Дашборд Superset

![Дашборд с фильтром города и визуализациями](docs/images/dashboard.png)

## Графики из выполненного Notebook

![Средняя температура по станциям](docs/images/stations.png)

![Независимая оценка аномальности](docs/images/anomalies.png)

## Границы интерпретации

Данные синтетические. Метки генератора и результаты независимого детектора — разные показатели. Для временных выводов нужна накопленная история, а не один час работы. Текущее качество анализа и ограничения описаны в выводах; успешный запуск не доказывает точность детектора.

![Частоты типов погоды](docs/images/weather-types.png)

![Ошибки обнаружения аномалий](docs/images/detection-errors.png)

Результаты сверки с заданием и планом приёмки приведены в [docs/acceptance.md](docs/acceptance.md).


## Команды демонстрации в PowerShell

```powershell
docker compose up -d --build
docker compose ps
docker compose logs --tail=20 generator
docker compose exec -T jupyter python analytics/demo.py
docker compose exec -T jupyter python analytics/run_notebook.py
docker compose exec -T jupyter python analytics/verify_superset.py
docker compose exec redis redis-cli ping
```

Команда demo.py показывает число наблюдений и состояния почасовых агрегатов. Повторите её через несколько секунд, чтобы показать рост потока.
