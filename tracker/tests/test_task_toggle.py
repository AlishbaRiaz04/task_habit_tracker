
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from django.utils import timezone

from tracker.models import Task


class TaskToggleTests(TestCase):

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

        self.toggle_url = reverse(
            "toggle_task",
            kwargs={"pk": self.task.pk}
        )

    def test_user_can_complete_their_own_task(self):
        self.client.login(
            username="testuser",
            password="testpassword123"
        )

        response = self.client.post(self.toggle_url)

        self.task.refresh_from_db()

        self.assertRedirects(response, reverse("task_list"))
        self.assertTrue(self.task.is_completed)
        self.assertEqual(
            self.task.completed_at,
            timezone.localdate()
        )

    def test_user_can_undo_task_completion(self):
        self.task.is_completed = True
        self.task.completed_at = timezone.localdate()
        self.task.save()

        self.client.login(
            username="testuser",
            password="testpassword123"
        )

        response = self.client.post(self.toggle_url)

        self.task.refresh_from_db()

        self.assertRedirects(response, reverse("task_list"))
        self.assertFalse(self.task.is_completed)
        self.assertIsNone(self.task.completed_at)

    def test_user_cannot_toggle_another_users_task(self):
        self.client.login(
            username="otheruser",
            password="testpassword123"
        )

        response = self.client.post(self.toggle_url)

        self.task.refresh_from_db()

        self.assertEqual(response.status_code, 404)
        self.assertFalse(self.task.is_completed)
        self.assertIsNone(self.task.completed_at)

    def test_anonymous_user_cannot_toggle_task(self):
        response = self.client.post(self.toggle_url)

        self.task.refresh_from_db()

        self.assertRedirects(
            response,
            f"{reverse('login')}?next={self.toggle_url}"
        )
        self.assertFalse(self.task.is_completed)

    def test_get_request_does_not_toggle_task(self):
        self.client.login(
            username="testuser",
            password="testpassword123"
        )

        response = self.client.get(self.toggle_url)

        self.task.refresh_from_db()

        self.assertEqual(response.status_code, 302)
        self.assertFalse(self.task.is_completed)
        self.assertIsNone(self.task.completed_at)


    def test_htmx_toggle_returns_only_the_task(self):
        self.client.force_login(self.user)

        response = self.client.post(self.toggle_url, HTTP_HX_REQUEST="true")

        self.assertContains(response, "Undo")
        self.assertNotContains(response, "<html")