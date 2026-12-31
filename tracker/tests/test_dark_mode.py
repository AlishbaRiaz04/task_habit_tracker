
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class DarkModeViewTest(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="darkuser",
            password="testpass123",
        )
        self.client.force_login(self.user)
        self.url = reverse("toggle_dark_mode")

    def test_user_can_enable_dark_mode(self):
        response = self.client.post(
            self.url,
            {"next": "/tasks/"},
        )

        self.user.profile.refresh_from_db()

        self.assertTrue(self.user.profile.dark_mode)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, "/tasks/")

    def test_user_can_disable_dark_mode(self):
        self.user.profile.dark_mode = True
        self.user.profile.save()

        response = self.client.post(self.url)

        self.user.profile.refresh_from_db()

        self.assertFalse(self.user.profile.dark_mode)
        self.assertEqual(response.status_code, 302)

    def test_unauthenticated_user_cannot_toggle_dark_mode(self):
        self.client.logout()

        response = self.client.post(self.url)

        self.user.profile.refresh_from_db()

        self.assertEqual(response.status_code, 302)
        self.assertFalse(self.user.profile.dark_mode)

    def test_get_request_is_not_allowed(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 405)
