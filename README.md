# Weather Analytics Platform

Учебный проект: генератор синтетических метеонаблюдений, ClickHouse и аналитика. База и генератор разработаны в отдельном этапе коллегой; аналитика дополняет их без замены исходного кода.

## Вариант 2 — аналитика и визуализация

| Требование | Реализация |
|---|---|
| Изучение структуры базы | [Описание схемы](analytics/README.md) |
| Jupyter + ClickHouse | [Notebook](analytics/notebooks/weather_analysis.ipynb), clickhouse-connect |
| Минимум 3 SQL-запроса | [SQL](analytics/sql): температура, сравнение станций, качество, выборка для детектора |
| Минимум 2 графика | Почасовая температура, сравнение станций, баллы аномальности |
| Аномалии и выводы | [Детектор](analytics/anomalies.py), [выводы](analytics/FINDINGS.md) |
| Superset + ClickHouse | [Настройка Superset](superset/README.md), единый docker-compose.yml |
| 7 визуализаций и общий фильтр | Температура, структура погоды, метки генератора, число наблюдений, станции на связи, частота сильного ветра и поток данных по часам; фильтр города |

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
