
from django.urls import path
from django.views.generic import RedirectView

from . import views

urlpatterns = [
    path("", RedirectView.as_view(pattern_name="dashboard"), name="home"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("tasks/", views.task_list, name="task_list"),
    path("register/", views.register, name="register"),
    path("create/", views.create_task, name="create_task"),
    path("tasks/<int:pk>/update/", views.update_task, name="update_task"),
    path("tasks/<int:pk>/delete/", views.delete_task, name="delete_task"),
    path("tasks/<int:pk>/toggle/", views.toggle_task, name="toggle_task"),
    path("habits/", views.habit_list, name="habit_list"),
    path("habits/create/", views.create_habit, name="habit_create"),
    path("habits/<int:pk>/update/", views.update_habit, name="habit_update"),
    path("habits/<int:pk>/delete/", views.delete_habit, name="habit_delete"),
    path(
        "habits/daily/",
        views.daily_habit_checklist,
        name="daily_habit_checklist",
    ),
    path(
        "habits/<int:habit_id>/history/",
        views.habit_history,
        name="habit_history",
    ),
    path(
        "habits/<int:habit_id>/toggle-status/",
        views.toggle_habit_status,
        name="toggle_habit_status",
    ),
    path(
        "calendar/",
        views.calendar_view,
        name="calendar",
    ),
    path(
        "weekly_report/",
        views.weekly_report,
        name="weekly_report",
    ),
    path(
        "toggle-dark-mode/",
        views.toggle_dark_mode,
        name="toggle_dark_mode",
    ),
    path("task-chart/", views.task_chart, name="task_chart"),
    path("habit-chart/", views.habit_chart, name="habit_chart"),
    path(
        "weekly-productivity-chart/",
        views.weekly_productivity_chart,
        name="weekly_productivity_chart",
    ),
    path("tasks/<int:pk>/title/", views.edit_title, name="edit_title"),
]
