from datetime import timedelta

from django.utils import timezone

from .models import Task, Habit, HabitCompletion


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

    completion_records = HabitCompletion.objects.filter(
        habit__user=user,
        date__range=(start_date, end_date)
    )

    total_records = completion_records.count()
    completed_records = completion_records.filter(completed=True).count()
    incomplete_records = completion_records.filter(completed=False).count()

    habit_percentage = (
        (completed_records / total_records) * 100
        if total_records > 0 else 0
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
        "total_records": total_records,
        "completed_records": completed_records,
        "incomplete_records": incomplete_records,
        "habit_percentage": habit_percentage,
        "active_habits": active_habits,
    }


def get_previous_week_dates():
    today = timezone.localdate()

    this_monday = today - timedelta(days=today.weekday())
    previous_monday = this_monday - timedelta(days=7)
    previous_sunday = this_monday - timedelta(days=1)

    return previous_monday, previous_sunday