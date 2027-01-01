from django import forms

from .models import Habit, Task


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields=["title", "description", "priority", "due_date"]
        widgets = {
            "due_date": forms.DateInput(attrs={"type": "date"}),
        }


class HabitForm(forms.ModelForm):
    class Meta:
        model = Habit
        fields = ["title", "description", "start_date"]
        widgets = {
            "start_date": forms.DateInput(
                attrs={"type": "date"}
            ),
        }