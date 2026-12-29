from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from tracker.models import Habit, HabitCompletion

User = get_user_model()


class HabitStatusTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="statususer",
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
            start_date=self.today,
        )

        self.url = reverse(
            "toggle_habit_status",
            args=[self.habit.id],
        )

    def test_user_can_deactivate_habit(self):
        self.client.login(
            username="statususer",
            password="testpass123",
        )

        response = self.client.post(self.url)

        self.habit.refresh_from_db()

        self.assertFalse(self.habit.is_active)
        self.assertRedirects(response, reverse("habit_list"))

    def test_user_can_reactivate_habit(self):
        self.client.login(
            username="statususer",
            password="testpass123",
        )

        self.habit.is_active = False
        self.habit.save()

        response = self.client.post(self.url)

        self.habit.refresh_from_db()

        self.assertTrue(self.habit.is_active)
        self.assertRedirects(response, reverse("habit_list"))

    def test_deactivation_preserves_completion_history(self):
        self.client.login(
            username="statususer",
            password="testpass123",
        )

        completion = HabitCompletion.objects.create(
            habit=self.habit,
            date=self.today,
            completed=True,
        )

        self.client.post(self.url)

        self.assertTrue(
            HabitCompletion.objects.filter(pk=completion.pk).exists()
        )

    def test_user_cannot_toggle_another_users_habit(self):
        self.client.login(
            username="statususer",
            password="testpass123",
        )

        other_url = reverse(
            "toggle_habit_status",
            args=[self.other_habit.id],
        )

        response = self.client.post(other_url)

        self.other_habit.refresh_from_db()

        self.assertEqual(response.status_code, 404)
        self.assertTrue(self.other_habit.is_active)

    def test_anonymous_user_cannot_toggle_habit(self):
        response = self.client.post(self.url)

        self.habit.refresh_from_db()

        self.assertEqual(response.status_code, 302)
        self.assertTrue(self.habit.is_active)

    def test_get_request_is_not_allowed(self):
        self.client.login(
            username="statususer",
            password="testpass123",
        )

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 405)

        self.habit.refresh_from_db()
        self.assertTrue(self.habit.is_active)