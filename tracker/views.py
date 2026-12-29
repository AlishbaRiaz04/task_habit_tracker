
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib.auth.forms import UserCreationForm
from django.db import transaction
from django.utils import timezone

from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST

from .models import Task, Profile, Habit, HabitCompletion
from .forms import TaskForm, HabitForm

@login_required
def task_list(request):
    tasks = Task.objects.filter(user=request.user)
    return render(request, "tracker/task_list.html", {"tasks": tasks})


def register(request):
    if request.user.is_authenticated:
        return redirect("task_list")

    if request.method == "POST":
        form = UserCreationForm(request.POST)

        if form.is_valid():
            with transaction.atomic():
                user = form.save()
                Profile.objects.create(user=user)

            login(request, user)
            return redirect("task_list")

    else:
        form = UserCreationForm()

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
            task.completed_at = timezone.now().date()
        else:
            task.completed_at = None

        task.save()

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
    habits = Habit.objects.filter(
        user=request.user,
        is_active=True
    )

    today = timezone.localdate()

    if request.method == "POST":
        habit_id = request.POST.get("habit_id")

        habit = get_object_or_404(
            Habit,
            pk=habit_id,
            user=request.user,
            is_active=True
        )

        completion, created = HabitCompletion.objects.get_or_create(
            habit=habit,
            date=today,
            defaults={"completed": True}
        )

        if not created:
            completion.completed = not completion.completed
            completion.save()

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