from datetime import timedelta

from django.conf import settings
from django.db import models
from django.utils import timezone


class Task(models.Model):
    class Priority(models.TextChoices):
        LOW = "low", "Low"
        HIGH = "high", "High"
        MEDIUM = "medium", "Medium"
    user=models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="tasks"
    )
    title=models.CharField(max_length=100)
    description=models.TextField(blank=True)
    priority=models.CharField(
        max_length=20,
        choices=Priority.choices,
        default=Priority.MEDIUM,

    )
    due_date=models.DateField()
    is_completed=models.BooleanField(default=False)
    created_at=models.DateField(auto_now_add=True)
    completed_at=models.DateField(null=True, blank=True)

    def __str__(self):
        return self.title

class Habit(models.Model):
    title=models.CharField(max_length=100)
    description=models.TextField(blank=True)
    user=models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="habits",
    )
    created_at=models.DateTimeField(auto_now_add=True)
    start_date=models.DateField()
    is_active=models.BooleanField(default=True)

    def __str__(self):
        return self.title

    @property
    def current_streak(self):
        today = timezone.localdate()

        # Filter in Python so that prefetched records are reused
        completed_dates = {
            record.date
            for record in self.completion_records.all()
            if record.completed and self.start_date <= record.date <= today
        }

        current_date = (
            today if today in completed_dates
            else today - timedelta(days=1)
        )

        streak = 0

        while (
                current_date >= self.start_date
                and current_date in completed_dates
        ):
            streak += 1
            current_date -= timedelta(days=1)

        return streak


class HabitCompletion(models.Model):
    habit = models.ForeignKey(
        "Habit",
        on_delete=models.CASCADE,
        related_name="completion_records"
    )
    date = models.DateField()

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["habit", "date"],
                name="unique_habit_completion_per_day"
            )
        ]

    completed = models.BooleanField()

    def __str__(self):
        status="Completed" if self.completed else "Not Completed"
        return f"{self.habit} - {self.date} - {status}"

class Profile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    dark_mode=models.BooleanField(default=False)

    def __str__(self):
        return self.user.get_username()


