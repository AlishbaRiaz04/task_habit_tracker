from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from tracker.models import Task


class TaskListOrderTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("ali", password="pass12345")
        self.client.force_login(self.user)
        self.today = timezone.localdate()

    def add(self, title, days=0, priority=Task.Priority.MEDIUM, done=False):
        Task.objects.create(
            user=self.user,
            title=title,
            due_date=self.today + timedelta(days=days),
            priority=priority,
            is_completed=done,
        )
    def test_home_redirects_to_task_list(self):
        response = self.client.get("/")

        self.assertRedirects(response, reverse("task_list"))

    def test_tasks_are_sorted(self):
        self.add("done", days=-1, done=True)
        self.add("later", days=2, priority=Task.Priority.HIGH)
        self.add("low", priority=Task.Priority.LOW)
        self.add("high", priority=Task.Priority.HIGH)
        self.add("medium")

        response = self.client.get(reverse("task_list"))

        titles = [task.title for task in response.context["tasks"]]
        self.assertEqual(titles, ["high", "medium", "low", "later", "done"])