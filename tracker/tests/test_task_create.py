from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from tracker.models import Task


class TaskCreateTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="testpassword123"
        )
        self.client.login(
            username="testuser",
            password="testpassword123"
        )
        self.url = reverse("create_task")

    def test_create_task_page_loads(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "tracker/create_task.html")

    def test_anonymous_user_cannot_access_create_task(self):
        self.client.logout()

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(
            response,
            f"{reverse('login')}?next={self.url}"
        )

    def test_user_can_create_task(self):
        response = self.client.post(self.url, {
            "title": "Learn Django Testing",
            "description": "Practice automated tests",
            "priority": Task.Priority.HIGH,
            "due_date": "2026-12-30",
        })

        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse("task_list"))

        self.assertTrue(
            Task.objects.filter(title="Learn Django Testing").exists()
        )

    def test_created_task_belongs_to_logged_in_user(self):
        self.client.post(self.url, {
            "title": "My Task",
            "description": "",
            "priority": Task.Priority.MEDIUM,
            "due_date": "2026-12-30",
        })

        task = Task.objects.get(title="My Task")

        self.assertEqual(task.user, self.user)

    def test_invalid_task_form_does_not_create_task(self):
        response = self.client.post(self.url, {
            "title": "",
            "description": "Missing title",
            "priority": Task.Priority.MEDIUM,
            "due_date": "2026-12-30",
        })

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            Task.objects.filter(description="Missing title").exists()
        )
        self.assertFormError(
            response.context["form"],
            "title",
            "This field is required."
        )