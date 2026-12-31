from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase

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
    