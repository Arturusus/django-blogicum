# Блогикум. Часть 3. Формы

Проверено на Python 3.12.16 и Django 5.1.1: все 26 тестов прошли.
Команды `python blogicum/manage.py check` и `python blogicum/manage.py makemigrations --check --dry-run` прошли без замечаний.

Тесты, зависимости и заготовки шаблонов: [официальный репозиторий Практикума](https://gitlab.praktikum-devops.ru/practicum/django-sprint4), коммит aee922fdd4138620a6e6decaaa276988b8f1d666. Локальная реализация находится в `blogicum/`; папка `templates/` содержит исходные заготовки.

## Запуск в Windows (PowerShell)

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe blogicum\manage.py migrate
.\.venv\Scripts\python.exe blogicum\manage.py runserver
```

Сайт откроется по адресу http://127.0.0.1:8000/. Для автотестов: `.\.venv\Scripts\python.exe -m pytest`. В Linux/macOS используйте `python3.12 -m venv .venv` и `.venv/bin/python`. В архиве нет базы данных; команда `migrate` создаст её. Письма восстановления пароля сохраняются локально, а не отправляются.
