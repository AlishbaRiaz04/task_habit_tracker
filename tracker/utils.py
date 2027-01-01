
from django.conf import settings
from django.core.mail import send_mail


def send_weekly_report_email(user, context):
    subject = "Your Weekly Productivity Report"

    message = "\n".join([
        "Your Weekly Productivity Report",
        "",
        f"Reporting Period: {context['start_date']} - {context['end_date']}",
        "",
        "TASKS DUE THIS PERIOD",
        f"Total Due: {context['total_tasks']}",
        f"Completed Tasks: {context['completed_tasks']}",
        f"Pending Tasks: {context['pending_tasks']}",
        f"Task Completion: {context['task_percentage']:.1f}%",
        "",
        "HABIT SUMMARY",
        f"Active Habits: {context['active_habits']}",
        f"Total Check-ins: {context['total_records']}",
        f"Completed Check-ins: {context['completed_records']}",
        f"Incomplete Check-ins: {context['incomplete_records']}",
        f"Habit Completion: {context['habit_percentage']:.1f}%",
        "",
        "Keep up the good work!"
    ])

    return send_mail(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,
        [user.email],
        fail_silently=False,
    )
