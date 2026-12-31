from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from unittest.mock import patch, call

from tracker.tasks import send_scheduled_weekly_reports
from tracker.tasks import send_weekly_report_email_task

User = get_user_model()


class WeeklyReportCeleryTaskTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="bob",
            password="testpass123",
            email="bob@example.com"
        )

        self.context = {
            "start_date": "2026-12-28",
            "end_date": "2027-01-03",
            "total_tasks": 5,
            "completed_tasks": 3,
            "pending_tasks": 2,
            "task_percentage": 60,
            "active_habits": 2,
            "total_records": 10,
            "completed_records": 8,
            "incomplete_records": 2,
            "habit_percentage": 80,
        }

    @patch("tracker.tasks.send_weekly_report_email")
    def test_task_retrieves_user_and_sends_email(self, mock_send_email):

        send_weekly_report_email_task.run(
            self.user.id,
            self.context
        )

        mock_send_email.assert_called_once_with(
            self.user,
            self.context
        )

    @patch("tracker.tasks.send_weekly_report_email")
    @patch("tracker.tasks.get_weekly_report_context")
    @patch("tracker.tasks.get_previous_week_dates")
    def test_scheduled_task_sends_reports_to_users_with_emails(
            self,
            mock_get_dates,
            mock_get_context,
            mock_send_email
    ):
        from datetime import date

        start_date = date(2026, 12, 28)
        end_date = date(2027, 1, 3)

        mock_get_dates.return_value = (start_date, end_date)

        mock_get_context.return_value = {
            "total_tasks": 2,
            "completed_tasks": 1,
            "pending_tasks": 1,
            "task_percentage": 50,
        }

        other_user = User.objects.create_user(
            username="alice",
            password="testpass123",
            email="alice@example.com"
        )

        send_scheduled_weekly_reports.run()

        self.assertEqual(mock_send_email.call_count, 2)

        mock_send_email.assert_has_calls([
            call(
                self.user,
                {
                    "total_tasks": 2,
                    "completed_tasks": 1,
                    "pending_tasks": 1,
                    "task_percentage": 50,
                    "start_date": "2026-12-28",
                    "end_date": "2027-01-03",
                }
            ),
            call(
                other_user,
                {
                    "total_tasks": 2,
                    "completed_tasks": 1,
                    "pending_tasks": 1,
                    "task_percentage": 50,
                    "start_date": "2026-12-28",
                    "end_date": "2027-01-03",
                }
            ),
        ], any_order=True)

    @patch("tracker.tasks.send_weekly_report_email")
    def test_scheduled_task_skips_users_without_email(self, mock_send_email):
        self.user.email = ""
        self.user.save()

        send_scheduled_weekly_reports.run()

        mock_send_email.assert_not_called()