from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from tracker.models import Profile


class AuthenticationTests(TestCase):

    def setUp(self):
        self.register_url = reverse("register")
        self.login_url = reverse("login")
        self.logout_url = reverse("logout")
        self.task_list_url = reverse("task_list")
        self.dashboard_url = reverse("dashboard")

        self.user = User.objects.create_user(
            username="testuser",
            password="testpassword123"
        )

    # Registration tests

    def test_register_page_loads(self):
        response = self.client.get(self.register_url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            "registration/register.html"
        )

    def test_user_can_register_successfully(self):
        response = self.client.post(self.register_url, {
            "username": "newuser",
            "email": "test@gmail.com",
            "password1": "StrongPassword123!",
            "password2": "StrongPassword123!",
        })

        self.assertTrue(
            User.objects.filter(
                username="newuser", email="test@gmail.com"
            ).exists()
        )
        self.assertRedirects(response, self.dashboard_url)

    def test_profile_is_created_during_registration(self):
        self.client.post(self.register_url, {
            "username": "newuser",
            "email": "test@gmail.com",
            "password1": "StrongPassword123!",
            "password2": "StrongPassword123!",
        })

        new_user = User.objects.get(
            username="newuser", email="test@gmail.com"
        )

        self.assertTrue(
            Profile.objects.filter(user=new_user).exists()
        )

    def test_newly_registered_user_is_logged_in(self):
        self.client.post(self.register_url, {
            "username": "newuser",
            "email": "test@gmail.com",
            "password1": "StrongPassword123!",
            "password2": "StrongPassword123!",
        })

        self.assertTrue(
            self.client.session.get("_auth_user_id")
        )

    def test_invalid_registration_does_not_create_user(self):
        response = self.client.post(self.register_url, {
            "username": "newuser",
            "email": "test@gmail.com",
            "password1": "password123",
            "password2": "differentpassword123",
        })

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            User.objects.filter(username="newuser").exists()
        )

    def test_registration_requires_email(self):
        response = self.client.post(self.register_url, {
            "username": "noemail",
            "password1": "StrongPassword123!",
            "password2": "StrongPassword123!",
        })

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            User.objects.filter(username="noemail").exists()
        )

    # Login tests

    def test_login_page_loads(self):
        response = self.client.get(self.login_url)

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            "registration/login.html"
        )

    def test_user_can_login(self):
        response = self.client.post(self.login_url, {
            "username": "testuser",
            "password": "testpassword123",
        })

        self.assertRedirects(response, self.dashboard_url)

        self.assertTrue(
            self.client.session.get("_auth_user_id")
        )

    def test_invalid_login_is_rejected(self):
        response = self.client.post(self.login_url, {
            "username": "testuser",
            "password": "wrongpassword",
        })

        self.assertEqual(response.status_code, 200)
        self.assertFalse(
            self.client.session.get("_auth_user_id")
        )

    # Logout tests

    def test_user_can_logout(self):
        self.client.login(
            username="testuser",
            password="testpassword123"
        )

        response = self.client.post(self.logout_url)

        self.assertRedirects(response, self.login_url)

        self.assertFalse(
            self.client.session.get("_auth_user_id")
        )

    # Access protection tests

    def test_anonymous_user_cannot_access_task_list(self):
        response = self.client.get(self.task_list_url)

        self.assertRedirects(
            response,
            f"{self.login_url}?next={self.task_list_url}"
        )