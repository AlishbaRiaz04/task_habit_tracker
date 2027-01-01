from datetime import date
from smtplib import SMTPException

from celery import shared_task
from django.contrib.auth import get_user_model

from .services import get_previous_week_dates, get_weekly_report_context
from .utils import send_weekly_report_email


@shared_task(
    autoretry_for=(SMTPException, OSError),
    retry_backoff=60,
    max_retries=3,
)
def send_weekly_report_email_task(user_id, start_date, end_date):
    user = get_user_model().objects.get(pk=user_id)

    context = get_weekly_report_context(
        user,
        date.fromisoformat(start_date),
        date.fromisoformat(end_date),
    )
    context["start_date"] = start_date
    context["end_date"] = end_date

    return send_weekly_report_email(user, context)


@shared_task
def send_scheduled_weekly_reports():
    User = get_user_model()

    start_date, end_date = get_previous_week_dates()

    user_ids = User.objects.exclude(email="").values_list("id", flat=True)

    for user_id in user_ids.iterator():
        send_weekly_report_email_task.delay(
            user_id,
            start_date.isoformat(),
            end_date.isoformat(),
        )

    return "Scheduled weekly reports queued."