from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class DashboardTests(TestCase):
    def setUp(self):
        self.url = reverse("dashboard")

    def test_dashboard_requires_login(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 302)

    def test_dashboard_shows_all_three_sections(self):
        self.client.force_login(User.objects.create_user("ali"))

        response = self.client.get(self.url)

        self.assertContains(response, "Task progress")
        self.assertContains(response, "Habit progress")
        self.assertContains(response, "Weekly productivity")
