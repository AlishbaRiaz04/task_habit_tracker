from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from kombu.exceptions import OperationalError

from tracker.models import Habit, HabitCompletion


class EdgeCaseTest(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="edge", email="edge@example.com", password="testpass123"
        )
        self.client.force_login(self.user)

    @patch(
        "tracker.views.send_weekly_report_email_task.delay",
        side_effect=OperationalError,
    )
    def test_report_button_survives_broker_outage(self, mock_delay):
        response = self.client.post(reverse("weekly_report"), follow=True)

        self.assertContains(response, "could not be queued")

    def test_non_numeric_habit_id_returns_404(self):
        response = self.client.post(
            reverse("daily_habit_checklist"), {"habit_id": "abc"}
        )

        self.assertEqual(response.status_code, 404)

    def test_last_calendar_month_does_not_crash(self):
        response = self.client.get(reverse("calendar") + "?year=9999&month=12")

        self.assertEqual(response.status_code, 200)

    def test_streaks_use_prefetched_records(self):
        today = timezone.localdate()
        for number in range(3):
            habit = Habit.objects.create(
                user=self.user,
                title=f"Habit {number}",
                start_date=today - timedelta(days=2),
            )
            HabitCompletion.objects.create(
                habit=habit, date=today, completed=True
            )

        with self.assertNumQueries(2):
            habits = Habit.objects.prefetch_related("completion_records")
            streaks = [habit.current_streak for habit in habits]

        self.assertEqual(streaks, [1, 1, 1])
