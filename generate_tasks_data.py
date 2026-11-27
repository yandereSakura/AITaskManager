"""Генерация имитационных данных для AITaskManager.
ID, Название, Описание, Статус, Дата создания
"""
import csv
import random
from datetime import datetime, timedelta

random.seed(42)  # воспроизводимость: одинаковый результат при каждом запуске

TITLES = [
    ("Подготовить отчёт", "Собрать данные и оформить отчёт по итогам недели"),
    ("Исправить баг в API", "Ошибка 500 при создании задачи без описания"),
    ("Обновить документацию", "Добавить описание эндпоинтов /auth и /metrics"),
    ("Настроить CI/CD", "Добавить запуск тестов в GitHub Actions"),
    ("Code review", "Проверить pull request коллеги"),
    ("Настроить мониторинг", "Добавить дашборд Grafana для метрик Prometheus"),
    ("Резервное копирование БД", "Проверить расписание бэкапа PostgreSQL"),
    ("Написать unit-тесты", "Покрыть тестами маршруты /tasks"),
    ("Обновить зависимости", "Проверить npm audit и обновить пакеты"),
    ("Встреча с командой", "Планирование спринта и распределение задач"),
]
# Вес статусов: большая часть старых задач завершена
STATUS_WEIGHTS = {"done": 0.55, "in_progress": 0.25, "new": 0.20}

start = datetime(2026, 10, 26)  # 30 дней: 26.10 – 24.11
rows, task_id = [], 1
for day in range(30):
    d = start + timedelta(days=day)
    # в будни задач больше, чем в выходные
    n = random.randint(2, 4) if d.weekday() >= 5 else random.randint(8, 14)
    for _ in range(n):
        title, desc = random.choice(TITLES)
        created = d.replace(hour=random.randint(8, 18), minute=random.randint(0, 59), second=random.randint(0, 59))
        age = (datetime(2026, 11, 25) - created).days
        # свежие задачи чаще "new", старые — "done"
        w = dict(STATUS_WEIGHTS)
        if age <= 3:
            w = {"done": 0.15, "in_progress": 0.35, "new": 0.50}
        status = random.choices(list(w), weights=list(w.values()))[0]
        rows.append([task_id, title, desc, status, created.strftime("%Y-%m-%d %H:%M:%S")])
        task_id += 1

rows.sort(key=lambda r: r[4])
for i, r in enumerate(rows, 1):
    r[0] = i

with open("tasks_data.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["ID", "Название", "Описание", "Статус", "Дата создания"])
    w.writerows(rows)

print(f"CSV-файл tasks_data.csv успешно сгенерирован. Задач: {len(rows)}")