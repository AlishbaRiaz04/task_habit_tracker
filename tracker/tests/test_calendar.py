
from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from tracker.models import Task, Habit, HabitCompletion


User = get_user_model()


class CalendarAccessTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="testpassword123",
        )

    def test_logged_in_user_can_access_calendar(self):
        self.client.login(
            username="testuser",
            password="testpassword123",
        )

        response = self.client.get(reverse("calendar"))

        self.assertEqual(response.status_code, 200)

    def test_anonymous_user_is_redirected_to_login(self):
        response = self.client.get(reverse("calendar"))

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(
            response,
            f"{reverse('login')}?next={reverse('calendar')}",
        )

    def test_next_month_navigation(self):
        self.client.login(
            username="testuser",
            password="testpassword123",
        )

        response = self.client.get(
            reverse("calendar"),
            {"year": 2026, "month": 12},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "?month=1&year=2027")

    def test_previous_month_navigation(self):
        self.client.login(
            username="testuser",
            password="testpassword123",
        )

        response = self.client.get(
            reverse("calendar"),
            {"year": 2027, "month": 1},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "?month=12&year=2026")


class CalendarDataTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="calendaruser",
            password="testpassword123",
        )

        self.other_user = User.objects.create_user(
            username="otheruser",
            password="testpassword123",
        )

        self.client.login(
            username="calendaruser",
            password="testpassword123",
        )

    def test_calendar_displays_own_tasks(self):
        task = Task.objects.create(
            user=self.user,
            title="My calendar task",
            due_date=date(2026, 12, 15),
        )

        response = self.client.get(
            reverse("calendar"),
            {"year": 2026, "month": 12},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, task.title)

    def test_calendar_does_not_display_other_users_tasks(self):
        Task.objects.create(
            user=self.other_user,
            title="Private task",
            due_date=date(2026, 12, 15),
        )

        response = self.client.get(
            reverse("calendar"),
            {"year": 2026, "month": 12},
        )

        self.assertNotContains(response, "Private task")

    def test_calendar_displays_own_habit_completions(self):
        habit = Habit.objects.create(
            user=self.user,
            title="Daily Reading",
            start_date=date(2026, 12, 1),
        )

        HabitCompletion.objects.create(
            habit=habit,
            date=date(2026, 12, 15),
            completed=True,
        )

        response = self.client.get(
            reverse("calendar"),
            {"year": 2026, "month": 12},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Daily Reading")
        self.assertContains(response, "Completed")

    def test_calendar_does_not_display_other_users_habit_completions(self):
        habit = Habit.objects.create(
            user=self.other_user,
            title="Private Habit",
            start_date=date(2026, 12, 1),
        )

        HabitCompletion.objects.create(
            habit=habit,
            date=date(2026, 12, 15),
            completed=True,
        )

        response = self.client.get(
            reverse("calendar"),
            {"year": 2026, "month": 12},
        )

        self.assertNotContains(response, "Private Habit")
