from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User

from tracker.models import Task


class TaskUpdateTests(TestCase):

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
            title="Original Task",
            description="Original description",
            priority=Task.Priority.LOW,
            due_date="2026-12-30",
        )

        self.client.login(
            username="testuser",
            password="testpassword123"
        )

        self.url = reverse("update_task", kwargs={"pk": self.task.pk})

    def test_update_task_page_loads(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "tracker/update_task.html")

    def test_existing_task_data_appears_in_form(self):
        response = self.client.get(self.url)

        self.assertEqual(
            response.context["form"].instance,
            self.task
        )

        self.assertEqual(
            response.context["form"]["title"].value(),
            "Original Task"
        )

    def test_user_can_update_own_task(self):
        response = self.client.post(self.url, {
            "title": "Updated Task",
            "description": "Updated description",
            "priority": Task.Priority.HIGH,
            "due_date": "2026-12-31",
        })

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse("task_list"))

        self.task.refresh_from_db()

        self.assertEqual(self.task.title, "Updated Task")
        self.assertEqual(
            self.task.description,
            "Updated description"
        )
        self.assertEqual(self.task.priority, Task.Priority.HIGH)

    def test_update_does_not_create_duplicate_task(self):
        self.client.post(self.url, {
            "title": "Updated Task",
            "description": "Updated description",
            "priority": Task.Priority.HIGH,
            "due_date": "2026-12-31",
        })

        self.assertEqual(Task.objects.count(), 1)

    def test_user_cannot_update_another_users_task(self):
        self.client.login(
            username="otheruser",
            password="testpassword123"
        )

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 404)

    def test_anonymous_user_cannot_update_task(self):
        self.client.logout()

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(
            response,
            f"{reverse('login')}?next={self.url}"
        )

    def test_invalid_update_does_not_modify_task(self):
        response = self.client.post(self.url, {
            "title": "",
            "description": "Invalid update",
            "priority": Task.Priority.HIGH,
            "due_date": "2026-12-31",
        })

        self.assertEqual(response.status_code, 200)

        self.task.refresh_from_db()

        self.assertEqual(self.task.title, "Original Task")
        self.assertEqual(
            self.task.description,
            "Original description"
        )
