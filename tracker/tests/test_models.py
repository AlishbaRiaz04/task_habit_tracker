from django.test import TestCase
from datetime import date
from django.contrib.auth import get_user_model
from tracker.models import Task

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