
from celery import shared_task
from django.contrib.auth import get_user_model

from .utils import send_weekly_report_email


@shared_task
def send_weekly_report_email_task(user_id, context):
    User = get_user_model()

    user = User.objects.get(pk=user_id)

    return send_weekly_report_email(user, context)
