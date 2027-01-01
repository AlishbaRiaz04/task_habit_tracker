
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta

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


class WeeklyProductivityChartTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="weeklychartuser",
            password="testpass123",
        )
        self.client.force_login(self.user)

        self.url = reverse("weekly_productivity_chart")

        self.today = timezone.localdate()
        self.start_date = self.today - timedelta(
            days=self.today.weekday()
        )
        self.end_date = self.start_date + timedelta(days=6)

    def create_task(self, title, completed_date=None):
        return Task.objects.create(
            user=self.user,
            title=title,
            due_date=self.today,
            is_completed=True,
            completed_at=completed_date or self.today,
        )

    def create_habit_completion(self, title, completion_date):
        habit = Habit.objects.create(
            user=self.user,
            title=title,
            start_date=self.start_date,
        )

        return HabitCompletion.objects.create(
            habit=habit,
            date=completion_date,
            completed=True,
        )

    def test_chart_shows_correct_daily_task_counts(self):
        monday = self.start_date
        tuesday = monday + timedelta(days=1)

        self.create_task("Task 1", monday)
        self.create_task("Task 2", monday)
        self.create_task("Task 3", tuesday)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.context["chart_data"]["tasks"],
            [2, 1, 0, 0, 0, 0, 0]
        )

    def test_chart_shows_correct_daily_habit_counts(self):
        monday = self.start_date
        wednesday = monday + timedelta(days=2)

        self.create_habit_completion("Reading", monday)
        self.create_habit_completion("Exercise", monday)
        self.create_habit_completion("Walking", wednesday)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.context["chart_data"]["habits"],
            [2, 0, 1, 0, 0, 0, 0]
        )

    def test_chart_includes_zeroes_for_days_without_completions(self):
        self.create_task("Monday task", self.start_date)

        response = self.client.get(self.url)

        self.assertEqual(
            response.context["chart_data"]["tasks"],
            [1, 0, 0, 0, 0, 0, 0]
        )

        self.assertEqual(
            response.context["chart_data"]["habits"],
            [0, 0, 0, 0, 0, 0, 0]
        )

    def test_chart_uses_monday_to_sunday_boundaries(self):
        monday = self.start_date
        sunday = self.end_date

        previous_sunday = monday - timedelta(days=1)
        next_monday = sunday + timedelta(days=1)

        self.create_task("Monday task", monday)
        self.create_task("Sunday task", sunday)
        self.create_task("Previous week task", previous_sunday)
        self.create_task("Next week task", next_monday)

        response = self.client.get(self.url)

        self.assertEqual(
            response.context["chart_data"]["tasks"],
            [1, 0, 0, 0, 0, 0, 1]
        )

        self.assertEqual(
            response.context["start_date"],
            monday
        )

        self.assertEqual(
            response.context["end_date"],
            sunday
        )

    def test_chart_only_shows_current_users_data(self):
        self.create_task("My task", self.start_date)

        other_user = User.objects.create_user(
            username="otherweeklyuser",
            password="testpass123",
        )

        Task.objects.create(
            user=other_user,
            title="Other user's task",
            due_date=self.today,
            is_completed=True,
            completed_at=self.start_date,
        )

        other_habit = Habit.objects.create(
            user=other_user,
            title="Other user's habit",
            start_date=self.start_date,
        )

        HabitCompletion.objects.create(
            habit=other_habit,
            date=self.start_date,
            completed=True,
        )

        response = self.client.get(self.url)

        self.assertEqual(
            response.context["chart_data"]["tasks"],
            [1, 0, 0, 0, 0, 0, 0]
        )

        self.assertEqual(
            response.context["chart_data"]["habits"],
            [0, 0, 0, 0, 0, 0, 0]
        )

    def test_chart_requires_login(self):
        self.client.logout()

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 302)

    def test_best_day_is_shown(self):
        self.client.force_login(self.user)
        today = timezone.localdate()
        habit = Habit.objects.create(
            user=self.user, title="Read", start_date=today
        )
        HabitCompletion.objects.create(habit=habit, date=today, completed=True)

        response = self.client.get(reverse("weekly_productivity_chart"))

        self.assertEqual(response.context["best_day"], today.strftime("%A"))