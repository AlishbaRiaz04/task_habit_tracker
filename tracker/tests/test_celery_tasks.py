from datetime import date
from smtplib import SMTPException
from unittest.mock import call, patch

from django.contrib.auth import get_user_model
from django.test import TestCase

from tracker.tasks import send_scheduled_weekly_reports, send_weekly_report_email_task

User = get_user_model()


class WeeklyReportCeleryTaskTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="bob",
            password="testpass123",
            email="bob@example.com",
        )

    @patch("tracker.tasks.send_weekly_report_email")
    def test_task_builds_report_and_sends_email(self, mock_send_email):
        send_weekly_report_email_task.run(
            self.user.id, "2026-12-28", "2027-01-03"
        )

        user, context = mock_send_email.call_args.args
        self.assertEqual(user, self.user)
        self.assertEqual(context["start_date"], "2026-12-28")
        self.assertEqual(context["total_tasks"], 0)

    @patch("tracker.tasks.send_weekly_report_email_task.delay")
    @patch("tracker.tasks.get_previous_week_dates")
    def test_scheduled_task_queues_one_task_per_user(
        self, mock_get_dates, mock_delay
    ):
        mock_get_dates.return_value = (date(2026, 12, 28), date(2027, 1, 3))
        other_user = User.objects.create_user(
            username="alice",
            password="testpass123",
            email="alice@example.com",
        )

        send_scheduled_weekly_reports.run()

        self.assertEqual(mock_delay.call_count, 2)
        mock_delay.assert_has_calls([
            call(self.user.id, "2026-12-28", "2027-01-03"),
            call(other_user.id, "2026-12-28", "2027-01-03"),
        ], any_order=True)

    @patch("tracker.tasks.send_weekly_report_email_task.delay")
    def test_scheduled_task_skips_users_without_email(self, mock_delay):
        self.user.email = ""
        self.user.save()

        send_scheduled_weekly_reports.run()

        mock_delay.assert_not_called()

    def test_email_task_retries_email_errors(self):
        self.assertIn(SMTPException, send_weekly_report_email_task.autoretry_for)
        self.assertEqual(send_weekly_report_email_task.max_retries, 3)