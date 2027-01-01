import calendar
from collections import defaultdict
from datetime import date, timedelta

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Case, Count, IntegerField, Value, When
from django.db.models.functions import ExtractWeekDay, TruncDay
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import HabitForm, RegisterForm, TaskForm
from .models import Habit, HabitCompletion, Profile, Task
from .services import get_weekly_report_context
from .tasks import send_weekly_report_email_task


@login_required
def task_list(request):
    priority_order = Case(
        When(priority=Task.Priority.HIGH, then=Value(1)),
        When(priority=Task.Priority.MEDIUM, then=Value(2)),
        default=Value(3),
        output_field=IntegerField(),
    )

    tasks = (
        Task.objects.filter(user=request.user)
        .annotate(priority_order=priority_order)
        .order_by("is_completed", "due_date", "priority_order")
    )

    return render(request, "tracker/task_list.html", {"tasks": tasks})

def register(request):
    if request.user.is_authenticated:
        return redirect("task_list")

    if request.method == "POST":
        form = RegisterForm(request.POST)

        if form.is_valid():
            with transaction.atomic():
                user = form.save()

            login(request, user)
            return redirect("task_list")

    else:
        form = RegisterForm()

    return render(request, "registration/register.html", {"form": form})

@login_required
def create_task(request):
    if request.method=="POST":
        form=TaskForm(request.POST)

        if form.is_valid():
            task = form.save(commit=False)
            task.user = request.user
            task.save()
            return redirect("task_list")

    else:
        form=TaskForm()
    return render(request, "tracker/create_task.html", {"form": form})

@login_required
def update_task(request, pk):
    task = get_object_or_404(
        Task,
        pk=pk,
        user=request.user
    )

    if request.method == "POST":
        form = TaskForm(request.POST, instance=task)

        if form.is_valid():
            form.save()
            return redirect("task_list")

    else:
        form = TaskForm(instance=task)

    return render(request, "tracker/update_task.html", {"form": form})

@login_required
def delete_task(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)

    if request.method == "POST":
        task.delete()
        return redirect("task_list")

    return render(request, "tracker/delete_task.html", {"task": task})

@login_required
def toggle_task(request, pk):
    task = get_object_or_404(
        Task,
        pk=pk,
        user=request.user
    )

    if request.method == "POST":
        task.is_completed = not task.is_completed

        if task.is_completed:
            task.completed_at = timezone.localdate()
        else:
            task.completed_at = None
        task.save()

        if request.headers.get("HX-Request"):
            return render(request, "tracker/partials/task_item.html", {"task": task})

    return redirect("task_list")

@login_required
def habit_list(request):
    habits = Habit.objects.filter(
        user=request.user
    ).order_by("-created_at")

    return render(
        request,
        "tracker/habit_list.html",
        {"habits": habits}
    )

@login_required
def create_habit(request):
    if request.method == "POST":
        form = HabitForm(request.POST)

        if form.is_valid():
            habit = form.save(commit=False)
            habit.user = request.user
            habit.save()

            return redirect("habit_list")
    else:
        form = HabitForm()

    return render(
        request,
        "tracker/habit_form.html",
        {"form": form, "page_title": "Create Habit"}
    )


@login_required
def update_habit(request, pk):
    habit = get_object_or_404(
        Habit,
        pk=pk,
        user=request.user
    )

    if request.method == "POST":
        form = HabitForm(request.POST, instance=habit)

        if form.is_valid():
            form.save()
            return redirect("habit_list")
    else:
        form = HabitForm(instance=habit)

    return render(
        request,
        "tracker/habit_form.html",
        {"form": form, "page_title": "Update Habit"}
    )


@login_required
def delete_habit(request, pk):
    habit = get_object_or_404(
        Habit,
        pk=pk,
        user=request.user
    )

    if request.method == "POST":
        habit.delete()
        return redirect("habit_list")

    return render(
        request,
        "tracker/delete_habit.html",
        {"habit": habit}
    )

@login_required
def daily_habit_checklist(request):
    today = timezone.localdate()

    habits=Habit.objects.filter(
        user=request.user,
        is_active=True,
        start_date__lte=today,
    )
    if request.method == "POST":
        habit_id = request.POST.get("habit_id")

        habit = get_object_or_404(
            Habit,
            pk=habit_id,
            user=request.user,
            is_active=True,
            start_date__lte=today,
        )

        completion, created = HabitCompletion.objects.get_or_create(
            habit=habit,
            date=today,
            defaults={"completed": True}
        )

        if not created:
            completion.completed = not completion.completed
            completion.save()

        if request.headers.get("HX-Request"):
            habit.is_completed_today = completion.completed
            return render(
                request,
                "tracker/partials/habit_item.html",
                {"habit": habit},
            )

        return redirect("daily_habit_checklist")

    completions = {
        item.habit_id: item.completed
        for item in HabitCompletion.objects.filter(
            habit__in=habits,
            date=today
        )
    }

    for habit in habits:
        habit.is_completed_today = completions.get(habit.id, False)

    return render(
        request,
        "tracker/daily_habit_checklist.html",
        {
            "habits": habits,
            "completions": completions,
        }
    )

@login_required
def habit_history(request, habit_id):
    habit=get_object_or_404(Habit, user=request.user, pk=habit_id)

    completion_records=HabitCompletion.objects.filter(habit=habit).order_by("-date")
    return render(request, "tracker/habit_history.html", {"habit": habit, "completion_records": completion_records})

@login_required
@require_POST
def toggle_habit_status(request, habit_id):
    habit = get_object_or_404(
        Habit,
        pk=habit_id,
        user=request.user,
    )

    habit.is_active = not habit.is_active
    habit.save(update_fields=["is_active"])

    return redirect("habit_list")

@login_required
def calendar_view(request):
    today = timezone.localdate()

    try:
        year = int(request.GET.get("year", today.year))
        month = int(request.GET.get("month", today.month))

        if not 1 <= month <= 12 or not 1 <= year <= 9999:
            raise ValueError

    except (ValueError, TypeError):
        year = today.year
        month = today.month

    start_date = date(year, month, 1)
    _, end_day = calendar.monthrange(year, month)
    end_date = date(year, month, end_day)

    tasks = Task.objects.filter(
        user=request.user,
        due_date__range=(start_date, end_date),
    )

    completions = HabitCompletion.objects.filter(
        habit__user=request.user,
        date__range=(start_date, end_date),
    ).select_related("habit")

    tasks_by_date = defaultdict(list)

    for task in tasks:
        tasks_by_date[task.due_date].append(task)

    completions_by_date = defaultdict(list)

    for completion in completions:
        completions_by_date[completion.date].append(completion)

    month_calendar = calendar.Calendar(
        firstweekday=calendar.MONDAY
    ).monthdatescalendar(year, month)

    calendar_weeks = []

    for week in month_calendar:
        week_days = []

        for current_date in week:
            week_days.append({
                "date": current_date,
                "in_month": current_date.month == month,
                "is_today": current_date == today,
                "tasks": tasks_by_date[current_date],
                "completions": completions_by_date[current_date],
            })

        calendar_weeks.append(week_days)

    if month == 1:
        previous_month = 12
        previous_year = year - 1
    else:
        previous_month = month - 1
        previous_year = year

    if month == 12:
        next_month = 1
        next_year = year + 1
    else:
        next_month = month + 1
        next_year = year

    return render(
        request,
        "tracker/calendar.html",
        {
            "calendar_weeks": calendar_weeks,
            "month_name": calendar.month_name[month],
            "year": year,
            "previous_month": previous_month,
            "previous_year": previous_year,
            "next_month": next_month,
            "next_year": next_year,
        },
    )

@login_required
def weekly_report(request):
    today = timezone.localdate()

    start_date = today - timedelta(days=today.weekday())
    end_date = start_date + timedelta(days=6)

    context = get_weekly_report_context(
        request.user,
        start_date,
        end_date
    )

    if request.method == "POST":
        if not request.user.email:
            messages.error(
                request,
                "Please add an email address to your account first."
            )
        else:
            email_context = {
                **context,
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),
            }

            send_weekly_report_email_task.delay(
                request.user.id,
                start_date.isoformat(),
                end_date.isoformat(),
            )

            messages.success(
                request,
                "Your weekly report email has been queued successfully!"
            )

        return redirect("weekly_report")

    return render(
        request,
        "tracker/weekly_report.html",
        context
    )

@login_required
@require_POST
def toggle_dark_mode(request):
    profile, created = Profile.objects.get_or_create(
        user=request.user
    )

    profile.dark_mode = not profile.dark_mode

    profile.save(update_fields=["dark_mode"])

    next_url = request.POST.get("next")

    if next_url and url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return redirect(next_url)

    return redirect("task_list")

@login_required
def task_chart(request):
    total_tasks = Task.objects.filter(
        user=request.user
    ).count()

    completed_tasks = Task.objects.filter(
        user=request.user,
        is_completed=True
    ).count()

    pending_tasks = Task.objects.filter(
        user=request.user,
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

    return render(request, "tracker/task_chart.html", context)


@login_required
def habit_chart(request):
    today = timezone.localdate()

    total_habits = Habit.objects.filter(
        user=request.user,
        is_active=True,
        start_date__lte=today,
    ).count()

    completed_habits = HabitCompletion.objects.filter(
        habit__user=request.user,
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

    return render(request, "tracker/habit_chart.html", context)


@login_required
def weekly_productivity_chart(request):
    today = timezone.localdate()

    start_date = today - timedelta(days=today.weekday())
    end_date = start_date + timedelta(days=6)

    task_counts = (
        Task.objects.filter(
            user=request.user,
            is_completed=True,
            completed_at__range=(start_date, end_date),
        )
        .annotate(day=TruncDay("completed_at"))
        .values("day")
        .annotate(total=Count("id"))
    )

    habit_counts = (
        HabitCompletion.objects.filter(
            habit__user=request.user,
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
        HabitCompletion.objects.filter(habit__user=request.user, completed=True)
        .annotate(weekday=ExtractWeekDay("date"))
        .values("weekday")
        .annotate(total=Count("id"))
        .order_by("-total", "weekday")
        .first()
    )
    day_names=["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
    best_day=day_names[best["weekday"]-1] if best else None
    context = {
        "start_date": start_date,
        "end_date": end_date,
        "chart_data": {
            "labels": weekly_labels,
            "tasks": weekly_tasks,
            "habits": weekly_habits,

        },
        "best_day": best_day,
    }

    return render(
        request,
        "tracker/weekly_productivity_chart.html",
        context,
    )

@login_required
def edit_title(request, pk):
    task = get_object_or_404(Task, pk=pk, user=request.user)

    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        if title and len(title) <= 100:
            task.title = title
            task.save(update_fields=["title"])
    elif "form" in request.GET:
        return render(request, "tracker/partials/title_form.html", {"task": task})

    if request.headers.get("HX-Request"):
        return render(request, "tracker/partials/task_item.html", {"task": task})

    return redirect("task_list")
