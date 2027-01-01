from datetime import timedelta

from django.db.models import Count
from django.db.models.functions import ExtractWeekDay, TruncDay
from django.utils import timezone

from .models import Habit, HabitCompletion, Task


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

def get_task_progress(user):
    total_tasks = Task.objects.filter(
        user=user
    ).count()

    completed_tasks = Task.objects.filter(
        user=user,
        is_completed=True
    ).count()

    pending_tasks = Task.objects.filter(
        user=user,
        is_completed=False
    ).count()

    context = {
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "pending_tasks": pending_tasks,

        "chart_data": {
            "completed": completed_tasks,
            "pending": pending_tasks,
        },
    }

    return context


def get_habit_progress(user):
    today = timezone.localdate()

    total_habits = Habit.objects.filter(
        user=user,
        is_active=True,
        start_date__lte=today,
    ).count()

    completed_habits = HabitCompletion.objects.filter(
        habit__user=user,
        habit__is_active=True,
        habit__start_date__lte=today,
        date=today,
        completed=True,
    ).count()

    pending_habits = total_habits - completed_habits

    context = {
        "total_habits": total_habits,
        "completed_habits": completed_habits,
        "pending_habits": pending_habits,
        "chart_data": {
            "completed": completed_habits,
            "pending": pending_habits,
        },
    }

    return context


def get_weekly_productivity(user):
    today = timezone.localdate()

    start_date = today - timedelta(days=today.weekday())
    end_date = start_date + timedelta(days=6)

    task_counts = (
        Task.objects.filter(
            user=user,
            is_completed=True,
            completed_at__range=(start_date, end_date),
        )
        .annotate(day=TruncDay("completed_at"))
        .values("day")
        .annotate(total=Count("id"))
    )

    habit_counts = (
        HabitCompletion.objects.filter(
            habit__user=user,
            completed=True,
            date__range=(start_date, end_date),
        )
        .values("date")
        .annotate(total=Count("id"))
    )

    task_data = {
        item["day"]: item["total"]
        for item in task_counts
    }

    habit_data = {
        item["date"]: item["total"]
        for item in habit_counts
    }

    weekly_labels = []
    weekly_tasks = []
    weekly_habits = []

    for day_offset in range(7):
        current_date = start_date + timedelta(days=day_offset)

        weekly_labels.append(current_date.strftime("%A"))
        weekly_tasks.append(task_data.get(current_date, 0))
        weekly_habits.append(habit_data.get(current_date, 0))

    best = (
        HabitCompletion.objects.filter(habit__user=user, completed=True)
        .annotate(weekday=ExtractWeekDay("date"))
        .values("weekday")
        .annotate(total=Count("id"))
        .order_by("-total", "weekday")
        .first()
    )
    day_names=["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
    best_day=day_names[best["weekday"]-1] if best else None

    return {
        "start_date": start_date,
        "end_date": end_date,
        "chart_data": {
            "labels": weekly_labels,
            "tasks": weekly_tasks,
            "habits": weekly_habits,
        },
        "best_day": best_day,
    }
