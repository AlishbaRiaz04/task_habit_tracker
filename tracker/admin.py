from django.contrib import admin

from .models import Habit, HabitCompletion, Profile, Task

admin.site.register([Task, Habit, HabitCompletion, Profile])