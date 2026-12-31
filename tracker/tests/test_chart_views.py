
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from tracker.models import Task, Habit, HabitCompletion

User = get_user_model()


class HabitChartViewTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="chartuser",
            password="testpass123",
        )
        self.client.force_login(self.user)
        self.url = reverse("habit_chart")
        self.today = timezone.localdate()

    def create_habit(self, title, is_active=True, start_date=None):
        return Habit.objects.create(
            user=self.user,
            title=title,
            start_date=start_date or self.today,
            is_active=is_active,
        )

    def test_chart_shows_correct_completion_counts(self):
        completed = self.create_habit("Reading")
        self.create_habit("Exercise")
        self.create_habit("Walking")

        HabitCompletion.objects.create(
            habit=completed,
            date=self.today,
            completed=True,
        )

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total_habits"], 3)
        self.assertEqual(response.context["completed_habits"], 1)
        self.assertEqual(response.context["pending_habits"], 2)

    def test_deactivated_habits_are_excluded(self):
        self.create_habit("Reading", is_active=True)
        self.create_habit("Exercise", is_active=False)

        response = self.client.get(self.url)

        self.assertEqual(response.context["total_habits"], 1)
        self.assertEqual(response.context["pending_habits"], 1)

    def test_future_habits_are_excluded(self):
        tomorrow = self.today + timezone.timedelta(days=1)
        self.create_habit("Future habit", start_date=tomorrow)

        response = self.client.get(self.url)

        self.assertEqual(response.context["total_habits"], 0)

    def test_empty_state_when_no_active_habits(self):
        self.create_habit("Reading", is_active=False)

        response = self.client.get(self.url)

        self.assertEqual(response.context["total_habits"], 0)
        self.assertContains(
            response,
            "No active habits available to display."
        )
        self.assertNotContains(response, '<canvas')

    def test_user_only_sees_own_habits(self):
        self.create_habit("My habit")

        other_user = User.objects.create_user(
            username="anotheruser",
            password="testpass123",
        )

        Habit.objects.create(
            user=other_user,
            title="Other user's habit",
            start_date=self.today,
            is_active=True,
        )

        response = self.client.get(self.url)

        self.assertEqual(response.context["total_habits"], 1)


from tracker.models import Task


class TaskChartViewTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="taskchartuser",
            password="testpass123",
        )
        self.client.force_login(self.user)
        self.url = reverse("task_chart")

    def create_task(self, title, is_completed=False):
        return Task.objects.create(
            user=self.user,
            title=title,
            due_date=timezone.localdate(),
            is_completed=is_completed,
        )

    def test_chart_shows_correct_task_counts(self):
        self.create_task("Task 1", is_completed=True)
        self.create_task("Task 2", is_completed=True)
        self.create_task("Task 3", is_completed=False)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total_tasks"], 3)
        self.assertEqual(response.context["completed_tasks"], 2)
        self.assertEqual(response.context["pending_tasks"], 1)

    def test_chart_handles_no_tasks(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["total_tasks"], 0)
        self.assertEqual(response.context["completed_tasks"], 0)
        self.assertEqual(response.context["pending_tasks"], 0)

    def test_user_only_sees_own_tasks(self):
        self.create_task("My task")

        other_user = User.objects.create_user(
            username="another_task_user",
            password="testpass123",
        )

        Task.objects.create(
            user=other_user,
            title="Other user's task",
            due_date=timezone.localdate(),
            is_completed=True,
        )

        response = self.client.get(self.url)

        self.assertEqual(response.context["total_tasks"], 1)
        self.assertEqual(response.context["pending_tasks"], 1)

    def test_chart_requires_login(self):
        self.client.logout()

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 302)
