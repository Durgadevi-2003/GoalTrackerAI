from django import forms
from .models import Goal, Progress
from .models import TeamGoal,TeamGoalProgress,TeamAssignedGoal


class GoalForm(forms.ModelForm):
    class Meta:
        model = Goal
        fields = ['title', 'description', 'progress_percent', 'priority', 'tags', 'deadline','photo']
        widgets = {
            'deadline': forms.DateInput(attrs={'type': 'date'}),
            'tags': forms.TextInput(attrs={'placeholder': 'e.g. work, health, personal'}),
        }
class ProgressForm(forms.ModelForm):
    class Meta:
        model = Progress
        fields = ['note', 'progress']
class TeamGoalForm(forms.ModelForm):
    class Meta:
        model = TeamGoal
        fields = ['team', 'month', 'leads', 'enquiries', 'followups', 'admissions', 'collection', 'expenses', 'daily_target', 'notes']
        widgets = {
            'month': forms.DateInput(attrs={'type': 'date'})
        }
class TeamGoalProgressForm(forms.ModelForm):
    class Meta:
        model = TeamGoalProgress
        fields = ['collection_added', 'notes']
        widgets = {
            'notes': forms.Textarea(attrs={'rows': 3}),
        }
class TeamAssignedGoalForm(forms.ModelForm):
    class Meta:
        model = TeamAssignedGoal
        fields = ['team', 'title', 'target_value', 'month']
        widgets = {
            'month': forms.DateInput(attrs={'type': 'month'}),
        }