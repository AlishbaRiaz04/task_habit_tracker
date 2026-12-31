
from celery import shared_task
from django.contrib.auth import get_user_model

from .utils import send_weekly_report_email


@shared_task
def send_weekly_report_email_task(user_id, context):
    User = get_user_model()

    user = User.objects.get(pk=user_id)

    return send_weekly_report_email(user, context)

from celery import shared_task
from django.contrib.auth import get_user_model

from .utils import send_weekly_report_email
from .services import (
    get_weekly_report_context,
    get_previous_week_dates,
)


@shared_task
def send_scheduled_weekly_reports():
    User = get_user_model()

    start_date, end_date = get_previous_week_dates()

    users = User.objects.exclude(email="").iterator()

    for user in users:
        context = get_weekly_report_context(
            user,
            start_date,
            end_date
        )

        email_context = {
            **context,
            "start_date": start_date.isoformat(),
            "end_date": end_date.isoformat(),
        }

        send_weekly_report_email(user, email_context)

    return "Scheduled weekly reports processed."