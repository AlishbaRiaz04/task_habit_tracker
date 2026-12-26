from django.db.models import Model
from django.test import TestCase
from datetime import date
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

from tracker.models import Task, Habit

User=get_user_model()
class TaskModelTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="testpassword"
        )

        self.task = Task.objects.create(
            user=self.user,
            title="Read Django documentation",
            description="Study Django models",
            priority=Task.Priority.MEDIUM,
            due_date=date(2026, 12, 30),
        )

    def test_task_creation(self):
        self.assertIsNotNone(self.task.pk)
        self.assertTrue(Task.objects.filter(pk=self.task.pk).exists())
        self.assertEqual(self.task.user, self.user)
        self.assertEqual(self.task.title, "Read Django documentation")

    def test_default_priority_is_medium(self):
        task=Task.objects.create(
            title="Test Task",
            user=self.user,
            description="Testing priority is Medium",
            due_date=date(2026, 12, 30),
        )
        self.assertEqual(task.priority, Task.Priority.MEDIUM)

    def test_task_is_incomplete_by_default(self):
        self.assertFalse(self.task.is_completed)

    def test_completed_at_is_none_by_default(self):
        self.assertIsNone(self.task.completed_at)

    def test_user_can_access_their_tasks(self):
        self.assertIn(self.task, self.user.tasks.all())
        self.assertEqual(self.user.tasks.count(), 1)

    def test_string_representation_returns_title(self):
        self.assertEqual(str(self.task), "Read Django documentation")

class HabitModelTest(TestCase):
    def setUp(self):
        self.user=User.objects.create_user(
            username="testuser",
            password="test123pass",
        )
        self.habit=Habit.objects.create(
            title="Reading",
            user=self.user,
            start_date=date(2026, 12, 30),
        )

    def test_habit_creation(self):
        self.assertIsNotNone(self.habit.pk)
        self.assertTrue(
            Habit.objects.filter(pk=self.habit.pk).exists()
        )
    
    def test_habit_belong_to_its_user(self):
        self.assertIn(self.habit, self.habit.user.habits.all())

    def test_habit_is_active_by_default(self):
        self.assertTrue(self.habit.is_active)

    def test_created_at_is_automatically_populated(self):
        self.assertIsNotNone(self.habit.created_at)


    def test_start_date_is_required(self):
        habit = Habit(
            title="Exercise",
            user=self.user,
        )

        with self.assertRaises(ValidationError):
            habit.full_clean()

    def test_habit_string_representation_return_title(self):
        self.assertEqual(str(self.habit), "Reading")
