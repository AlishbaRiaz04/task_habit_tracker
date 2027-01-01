from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from tracker.models import Task


class TaskRenameTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("ali", password="pass12345")
        self.client.force_login(self.user)
        self.task = Task.objects.create(
            user=self.user, title="Old", due_date=timezone.localdate()
        )
        self.url = reverse("edit_title", args=[self.task.pk])

    def test_rename_shows_form(self):
        response = self.client.get(self.url + "?form=1")
        self.assertContains(response, 'name="title"')

    def test_rename_saves_title(self):
        self.client.post(self.url, {"title": "New"}, HTTP_HX_REQUEST="true")
        self.task.refresh_from_db()
        self.assertEqual(self.task.title, "New")

    def test_empty_title_is_ignored(self):
        self.client.post(self.url, {"title": "   "}, HTTP_HX_REQUEST="true")
        self.task.refresh_from_db()
        self.assertEqual(self.task.title, "Old")

    def test_cannot_rename_another_users_task(self):
        other = User.objects.create_user("sara", password="pass12345")
        self.client.force_login(other)
        response = self.client.post(self.url, {"title": "Hacked"})
        self.assertEqual(response.status_code, 404)