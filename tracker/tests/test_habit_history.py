from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from tracker.models import Habit, HabitCompletion

User = get_user_model()


class HabitHistoryTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="historyuser",
            password="testpass123",
        )

        self.other_user = User.objects.create_user(
            username="otheruser",
            password="testpass123",
        )

        self.today = timezone.localdate()

        self.habit = Habit.objects.create(
            user=self.user,
            title="Read Django",
            start_date=self.today - timedelta(days=5),
        )

        self.other_habit = Habit.objects.create(
            user=self.other_user,
            title="Exercise",
            start_date=self.today - timedelta(days=5),
        )

        self.url = reverse(
            "habit_history",
            args=[self.habit.id],
        )

    def test_authenticated_user_can_view_own_habit_history(self):
        self.client.login(
            username="historyuser",
            password="testpass123",
        )

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            "tracker/habit_history.html",
        )
        self.assertEqual(response.context["habit"], self.habit)

    def test_history_shows_only_records_for_selected_habit(self):
        self.client.login(
            username="historyuser",
            password="testpass123",
        )

        completion = HabitCompletion.objects.create(
            habit=self.habit,
            date=self.today,
            completed=True,
        )

        HabitCompletion.objects.create(
            habit=self.other_habit,
            date=self.today,
            completed=True,
        )

        response = self.client.get(self.url)

        records = list(response.context["completion_records"])

        self.assertEqual(records, [completion])

    def test_history_records_are_ordered_newest_first(self):
        self.client.login(
            username="historyuser",
            password="testpass123",
        )

        older = HabitCompletion.objects.create(
            habit=self.habit,
            date=self.today - timedelta(days=2),
            completed=True,
        )

        newer = HabitCompletion.objects.create(
            habit=self.habit,
            date=self.today,
            completed=True,
        )

        response = self.client.get(self.url)

        records = list(response.context["completion_records"])

        self.assertEqual(records, [newer, older])

    def test_user_cannot_view_another_users_habit_history(self):
        self.client.login(
            username="historyuser",
            password="testpass123",
        )

        other_url = reverse(
            "habit_history",
            args=[self.other_habit.id],
        )

        response = self.client.get(other_url)

        self.assertEqual(response.status_code, 404)

    def test_anonymous_user_is_redirected_to_login(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(
            response,
            f"/accounts/login/?next={self.url}",
        )