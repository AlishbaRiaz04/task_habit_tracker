

from datetime import date, timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from tracker.models import Habit, HabitCompletion


class DailyHabitChecklistTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="testpassword123"
        )

        self.other_user = User.objects.create_user(
            username="otheruser",
            password="testpassword123"
        )

        self.habit = Habit.objects.create(
            user=self.user,
            title="Read Django documentation",
            start_date=date.today()
        )

        self.other_habit = Habit.objects.create(
            user=self.other_user,
            title="Exercise",
            start_date=date.today()
        )

        self.url = reverse("daily_habit_checklist")
        self.client.login(
            username="testuser",
            password="testpassword123"
        )

    def test_authenticated_user_can_access_checklist(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            "tracker/daily_habit_checklist.html"
        )

    def test_user_can_only_see_their_own_habits(self):
        response = self.client.get(self.url)

        self.assertContains(response, self.habit.title)
        self.assertNotContains(response, self.other_habit.title)

    def test_inactive_habits_are_not_displayed(self):
        self.habit.is_active = False
        self.habit.save()

        response = self.client.get(self.url)

        self.assertNotContains(response, self.habit.title)

    def test_user_can_mark_habit_completed(self):
        response = self.client.post(
            self.url,
            {"habit_id": self.habit.id}
        )

        self.assertRedirects(response, self.url)

        completion = HabitCompletion.objects.get(
            habit=self.habit,
            date=date.today()
        )

        self.assertTrue(completion.completed)

    def test_user_can_undo_habit_completion(self):
        HabitCompletion.objects.create(
            habit=self.habit,
            date=date.today(),
            completed=True
        )

        self.client.post(
            self.url,
            {"habit_id": self.habit.id}
        )

        completion = HabitCompletion.objects.get(
            habit=self.habit,
            date=date.today()
        )

        self.assertFalse(completion.completed)

    def test_repeated_toggle_does_not_create_duplicate_records(self):
        self.client.post(
            self.url,
            {"habit_id": self.habit.id}
        )

        self.client.post(
            self.url,
            {"habit_id": self.habit.id}
        )

        self.assertEqual(
            HabitCompletion.objects.filter(
                habit=self.habit,
                date=date.today()
            ).count(),
            1
        )

    def test_user_cannot_complete_another_users_habit(self):
        response = self.client.post(
            self.url,
            {"habit_id": self.other_habit.id}
        )

        self.assertEqual(response.status_code, 404)

        self.assertFalse(
            HabitCompletion.objects.filter(
                habit=self.other_habit
            ).exists()
        )

    def test_anonymous_user_cannot_access_checklist(self):
        self.client.logout()

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 302)

    def test_anonymous_user_cannot_toggle_habit(self):
        self.client.logout()

        response = self.client.post(
            self.url,
            {"habit_id": self.habit.id}
        )

        self.assertEqual(response.status_code, 302)

        self.assertFalse(
            HabitCompletion.objects.filter(
                habit=self.habit
            ).exists()
        )

    def test_future_habit_is_not_in_checklist(self):
        Habit.objects.create(
            user=self.user,
            title="Future habit",
            start_date=timezone.localdate() + timedelta(days=1),
        )

        response = self.client.get(self.url)

        self.assertNotContains(response, "Future habit")

    def test_htmx_toggle_returns_only_the_habit(self):
        response = self.client.post(
            self.url, {"habit_id": self.habit.pk}, HTTP_HX_REQUEST="true"
        )

        self.assertContains(response, "Undo Completion")
        self.assertNotContains(response, "<html")
