from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from tracker.models import Habit, HabitCompletion

User = get_user_model()


class HabitStreakTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="streakuser",
            password="testpass123",
        )

        self.today = timezone.localdate()

        self.habit = Habit.objects.create(
            user=self.user,
            title="Read Django",
            start_date=self.today - timedelta(days=5),
        )

    def add_completion(self, date, completed=True):
        return HabitCompletion.objects.create(
            habit=self.habit,
            date=date,
            completed=completed,
        )

    def test_one_completed_day_returns_streak_of_one(self):
        self.add_completion(self.today)

        self.assertEqual(self.habit.current_streak, 1)

    def test_consecutive_completed_days_are_counted(self):
        for days_ago in range(3):
            self.add_completion(
                self.today - timedelta(days=days_ago)
            )

        self.assertEqual(self.habit.current_streak, 3)

    def test_missed_day_breaks_streak(self):
        self.add_completion(self.today - timedelta(days=3))
        self.add_completion(self.today - timedelta(days=2))
        self.add_completion(self.today)

        self.assertEqual(self.habit.current_streak, 1)

    def test_today_pending_does_not_break_streak(self):
        self.add_completion(self.today - timedelta(days=2))
        self.add_completion(self.today - timedelta(days=1))

        self.assertEqual(self.habit.current_streak, 2)

