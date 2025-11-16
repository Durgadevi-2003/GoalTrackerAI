from django.contrib import admin
from .models import Goal, Progress,TeamGoal,TeamGoalProgress

admin.site.register(TeamGoal)
admin.site.register(Goal)
admin.site.register(Progress)
admin.site.register(TeamGoalProgress)
