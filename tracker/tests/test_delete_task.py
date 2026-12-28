
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

from tracker.models import Task


class TaskDeleteTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="testpassword123"
        )
        self.other_user = User.objects.create_user(
            username="otheruser",
            password="testpassword123"
        )

        self.task = Task.objects.create(
            user=self.user,
            title="Test Task",
            priority=Task.Priority.MEDIUM,
            due_date="2026-12-30"
        )

        self.delete_url = reverse(
            "delete_task",
            kwargs={"pk": self.task.pk}
        )

    def test_delete_page_loads_without_deleting_task(self):
        self.client.login(
            username="testuser",
            password="testpassword123"
        )

        response = self.client.get(self.delete_url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "tracker/delete_task.html")
        self.assertTrue(Task.objects.filter(pk=self.task.pk).exists())

    def test_user_can_delete_their_own_task(self):
        self.client.login(
            username="testuser",
            password="testpassword123"
        )

        response = self.client.post(self.delete_url)

        self.assertRedirects(response, reverse("task_list"))
        self.assertFalse(Task.objects.filter(pk=self.task.pk).exists())

    def test_user_cannot_delete_another_users_task(self):
        self.client.login(
            username="otheruser",
            password="testpassword123"
        )

        response = self.client.post(self.delete_url)

        self.assertEqual(response.status_code, 404)
        self.assertTrue(Task.objects.filter(pk=self.task.pk).exists())

    def test_anonymous_user_cannot_access_delete_page(self):
        response = self.client.get(self.delete_url)

        self.assertRedirects(
            response,
            f"{reverse('login')}?next={self.delete_url}"
        )
        self.assertTrue(Task.objects.filter(pk=self.task.pk).exists())

    def test_nonexistent_task_returns_404(self):
        self.client.login(
            username="testuser",
            password="testpassword123"
        )

        url = reverse("delete_task", kwargs={"pk": 99999})
        response = self.client.post(url)

        self.assertEqual(response.status_code, 404)
