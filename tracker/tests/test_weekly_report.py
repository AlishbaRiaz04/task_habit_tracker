
from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from tracker.models import Habit, HabitCompletion, Task
from tracker.services import get_weekly_report_context

User = get_user_model()


class WeeklyReportTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="bob",
            password="testpass123"
        )
        self.client.force_login(self.user)

        today = timezone.localdate()
        self.start_date = today - timedelta(days=today.weekday())
        self.end_date = self.start_date + timedelta(days=6)

    def test_authenticated_user_can_access_weekly_report(self):
        response = self.client.get(reverse("weekly_report"))

        self.assertEqual(response.status_code, 200)

    def test_anonymous_user_cannot_access_weekly_report(self):
        self.client.logout()

        response = self.client.get(reverse("weekly_report"))

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(
            response,
            f"{reverse('login')}?next={reverse('weekly_report')}"
        )

    def test_task_statistics_are_correct(self):
        Task.objects.create(
            user=self.user,
            title="Completed task",
            due_date=self.start_date,
            is_completed=True
        )

        Task.objects.create(
            user=self.user,
            title="Pending task",
            due_date=self.end_date,
            is_completed=False
        )

        response = self.client.get(reverse("weekly_report"))

        self.assertEqual(response.context["total_tasks"], 2)
        self.assertEqual(response.context["completed_tasks"], 1)
        self.assertEqual(response.context["pending_tasks"], 1)
        self.assertEqual(response.context["task_percentage"], 50)

    def test_habit_statistics_are_correct(self):
        habit = Habit.objects.create(
            user=self.user,
            title="Exercise",
            start_date=self.start_date,
            is_active=True
        )

        HabitCompletion.objects.create(
            habit=habit,
            date=self.start_date,
            completed=True
        )

        HabitCompletion.objects.create(
            habit=habit,
            date=self.end_date,
            completed=False
        )

        response = self.client.get(reverse("weekly_report"))

        self.assertEqual(response.context["active_habits"], 1)
        days_so_far = timezone.localdate().weekday() + 1
        self.assertEqual(response.context["total_records"], days_so_far)
        self.assertEqual(response.context["completed_records"], 1)
        self.assertEqual(
            response.context["incomplete_records"], days_so_far - 1
        )
        self.assertAlmostEqual(
            response.context["habit_percentage"], 100 / days_so_far
        )

    def test_zero_records_do_not_cause_division_error(self):
        response = self.client.get(reverse("weekly_report"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total_tasks"], 0)
        self.assertEqual(response.context["task_percentage"], 0)
        self.assertEqual(response.context["total_records"], 0)
        self.assertEqual(response.context["habit_percentage"], 0)

    def test_other_users_data_is_not_included(self):
        other_user = User.objects.create_user(
            username="alice",
            password="testpass123"
        )

        Task.objects.create(
            user=other_user,
            title="Alice's task",
            due_date=self.start_date,
            is_completed=True
        )

        other_habit = Habit.objects.create(
            user=other_user,
            title="Alice's habit",
            start_date=self.start_date,
            is_active=True
        )

        HabitCompletion.objects.create(
            habit=other_habit,
            date=self.start_date,
            completed=True
        )

        response = self.client.get(reverse("weekly_report"))

        self.assertEqual(response.context["total_tasks"], 0)
        self.assertEqual(response.context["total_records"], 0)
        self.assertEqual(response.context["active_habits"], 0)

    @patch("tracker.views.send_weekly_report_email_task.delay")
    def test_post_queues_weekly_report_email(self, mock_delay):
        self.user.email = "bob@example.com"
        self.user.save()

        response = self.client.post(reverse("weekly_report"))

        self.assertEqual(response.status_code, 302)
        mock_delay.assert_called_once()

        args, kwargs = mock_delay.call_args

        self.assertEqual(args[0], self.user.id)
        self.assertEqual(
            args[1]["start_date"],
            self.start_date.isoformat()
        )
        self.assertEqual(
            args[1]["end_date"],
            self.end_date.isoformat()
        )

    def test_habit_percentage_uses_expected_days(self):
        today = timezone.localdate()
        week_ago = today - timedelta(days=6)
        habit = Habit.objects.create(
            user=self.user, title="Read", start_date=week_ago
        )
        HabitCompletion.objects.create(habit=habit, date=today, completed=True)

        context = get_weekly_report_context(self.user, week_ago, today)

        self.assertAlmostEqual(context["habit_percentage"], 14.29, places=2)