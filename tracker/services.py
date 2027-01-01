from datetime import timedelta

from django.utils import timezone

from .models import Habit, Task


def get_weekly_report_context(user, start_date, end_date):

    tasks = Task.objects.filter(
        user=user,
        due_date__range=(start_date, end_date)
    )

    total_tasks = tasks.count()
    completed_tasks = tasks.filter(is_completed=True).count()
    pending_tasks = tasks.filter(is_completed=False).count()

    task_percentage = (
        (completed_tasks / total_tasks) * 100
        if total_tasks > 0 else 0
    )

    last_day = min(end_date, timezone.localdate())

    habits = Habit.objects.filter(
        user=user,
        is_active=True,
        start_date__lte=last_day,
    )

    expected_days = 0
    completed_days = 0

    for habit in habits:
        first_day = max(habit.start_date, start_date)
        expected_days += (last_day - first_day).days + 1
        completed_days += habit.completion_records.filter(
            completed=True,
            date__range=(first_day, last_day),
        ).count()

    habit_percentage = (
        (completed_days / expected_days) * 100
        if expected_days > 0 else 0
    )

    active_habits = Habit.objects.filter(
        user=user,
        is_active=True
    ).count()

    return {
        "start_date": start_date,
        "end_date": end_date,
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "pending_tasks": pending_tasks,
        "task_percentage": task_percentage,
        "total_records": expected_days,
        "completed_records": completed_days,
        "incomplete_records": expected_days - completed_days,
        "habit_percentage": habit_percentage,
        "active_habits": active_habits,
    }


def get_previous_week_dates():
    today = timezone.localdate()

    this_monday = today - timedelta(days=today.weekday())
    previous_monday = this_monday - timedelta(days=7)
    previous_sunday = this_monday - timedelta(days=1)

    return previous_monday, previous_sunday