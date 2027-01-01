
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta

from tracker.models import Habit


class HabitCRUDTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="testpassword123"
        )

        self.other_user = User.objects.create_user(
            username="otheruser",
            password="testpassword123"
        )

        self.habit = Habit.objects.create(
            user=self.user,
            title="Read daily",
            description="Read Django documentation",
            start_date="2026-12-29"
        )

    # CREATE TESTS

    def test_habit_create_page_loads(self):
        self.client.login(
            username="testuser",
            password="testpassword123"
        )

        response = self.client.get(
            reverse("habit_create")
        )

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(
            response,
            "tracker/habit_form.html"
        )

    def test_user_can_create_habit(self):
        self.client.login(
            username="testuser",
            password="testpassword123"
        )

        response = self.client.post(
            reverse("habit_create"),
            {
                "title": "Exercise",
                "description": "Exercise every morning",
                "start_date": "2026-12-30",
            }
        )

        self.assertRedirects(
            response,
            reverse("habit_list")
        )

        self.assertTrue(
            Habit.objects.filter(
                user=self.user,
                title="Exercise"
            ).exists()
        )

    def test_created_habit_belongs_to_logged_in_user(self):
        self.client.login(
            username="testuser",
            password="testpassword123"
        )

        self.client.post(
            reverse("habit_create"),
            {
                "title": "Exercise",
                "description": "",
                "start_date": "2026-12-30",
            }
        )

        habit = Habit.objects.get(title="Exercise")

        self.assertEqual(habit.user, self.user)

    def test_invalid_habit_creation_does_not_save(self):
        self.client.login(
            username="testuser",
            password="testpassword123"
        )

        response = self.client.post(
            reverse("habit_create"),
            {
                "title": "",
                "description": "",
                "start_date": "2026-12-30",
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            Habit.objects.filter(user=self.user).count(),
            1
        )

    # LIST TESTS

    def test_user_can_view_their_habits(self):
        self.client.login(
            username="testuser",
            password="testpassword123"
        )

        response = self.client.get(
            reverse("habit_list")
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Read daily")

    def test_user_cannot_see_other_users_habits(self):
        Habit.objects.create(
            user=self.other_user,
            title="Private habit",
            start_date="2026-12-29"
        )

        self.client.login(
            username="testuser",
            password="testpassword123"
        )

        response = self.client.get(
            reverse("habit_list")
        )

        self.assertContains(response, "Read daily")
        self.assertNotContains(response, "Private habit")

    # UPDATE TESTS

    def test_user_can_update_their_habit(self):
        self.client.login(
            username="testuser",
            password="testpassword123"
        )

        response = self.client.post(
            reverse(
                "habit_update",
                kwargs={"pk": self.habit.pk}
            ),
            {
                "title": "Read and study daily",
                "description": "Updated description",
                "start_date": "2026-12-29",
            }
        )

        self.habit.refresh_from_db()

        self.assertRedirects(
            response,
            reverse("habit_list")
        )
        self.assertEqual(
            self.habit.title,
            "Read and study daily"
        )

    def test_user_cannot_update_another_users_habit(self):
        self.client.login(
            username="otheruser",
            password="testpassword123"
        )

        response = self.client.post(
            reverse(
                "habit_update",
                kwargs={"pk": self.habit.pk}
            ),
            {
                "title": "Changed habit",
                "description": "",
                "start_date": "2026-12-29",
            }
        )

        self.assertEqual(response.status_code, 404)

        self.habit.refresh_from_db()
        self.assertEqual(self.habit.title, "Read daily")

    # DELETE TESTS

    def test_delete_page_loads_without_deleting_habit(self):
        self.client.login(
            username="testuser",
            password="testpassword123"
        )

        response = self.client.get(
            reverse(
                "habit_delete",
                kwargs={"pk": self.habit.pk}
            )
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(
            Habit.objects.filter(pk=self.habit.pk).exists()
        )

    def test_user_can_delete_their_habit(self):
        self.client.login(
            username="testuser",
            password="testpassword123"
        )

        response = self.client.post(
            reverse(
                "habit_delete",
                kwargs={"pk": self.habit.pk}
            )
        )

        self.assertRedirects(
            response,
            reverse("habit_list")
        )

        self.assertFalse(
            Habit.objects.filter(pk=self.habit.pk).exists()
        )

    def test_user_cannot_delete_another_users_habit(self):
        self.client.login(
            username="otheruser",
            password="testpassword123"
        )

        response = self.client.post(
            reverse(
                "habit_delete",
                kwargs={"pk": self.habit.pk}
            )
        )

        self.assertEqual(response.status_code, 404)

        self.assertTrue(
            Habit.objects.filter(pk=self.habit.pk).exists()
        )

    # AUTHENTICATION TESTS

    def test_anonymous_user_cannot_access_habit_list(self):
        response = self.client.get(
            reverse("habit_list")
        )

        self.assertEqual(response.status_code, 302)

    def test_anonymous_user_cannot_create_habit(self):
        response = self.client.get(
            reverse("habit_create")
        )

        self.assertEqual(response.status_code, 302)

    def test_anonymous_user_cannot_update_habit(self):
        response = self.client.get(
            reverse(
                "habit_update",
                kwargs={"pk": self.habit.pk}
            )
        )

        self.assertEqual(response.status_code, 302)

    def test_anonymous_user_cannot_delete_habit(self):
        response = self.client.post(
            reverse(
                "habit_delete",
                kwargs={"pk": self.habit.pk}
            )
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(
            Habit.objects.filter(pk=self.habit.pk).exists()
        )

