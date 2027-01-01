# Task & Habit Tracker

A Django web app to manage daily tasks and build habits. Each user sees only their own data.

## Features
- Dashboard with task, habit and weekly productivity charts
- Register, log in and log out
- Create, edit, delete and complete tasks with priorities and due dates
- Rename and complete tasks without reloading the page (HTMX)
- Habits with a daily checklist, history and current streak
- Calendar view
- Task, habit and weekly productivity charts, including your best habit day
- Weekly report by email, sent every Monday at 9:00 AM (Asia/Karachi)
- Dark mode

## Tech stack
- Django and PostgreSQL
- Celery, Celery Beat and Redis
- HTMX and Chart.js
- Django Compressor

## Setup

You need Python, PostgreSQL and Redis installed.

```
git clone https://github.com/AlishbaRiaz04/task_habit_tracker.git
cd task_habit_tracker
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Create a PostgreSQL database, fill in `.env`, then run:

```
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

- Register: http://127.0.0.1:8000/register/
- Log in: http://127.0.0.1:8000/accounts/login/
- Admin: http://127.0.0.1:8000/admin/

These commands are for Windows. On Linux or macOS, use `source venv/bin/activate` and `cp`.

## Weekly email

Start Redis, then run each command in a separate terminal:

```
celery -A config worker -l info --pool=solo
celery -A config beat -l info
```

## Running tests

```
python manage.py test --settings=config.settings_test
```

## Project structure
- `config/`: settings, URLs and Celery setup
- `tracker/`: models, views, forms, templates and tasks
- `tracker/tests/`: automated tests