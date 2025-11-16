from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
 
class Goal(models.Model):
    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    deadline = models.DateField(null=True, blank=True)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    tags = models.CharField(max_length=255, blank=True, help_text="Comma-separated tags like work, health, personal")
    progress_percent = models.PositiveIntegerField(default=0)
    photo = models.ImageField(upload_to='goal_photos/', blank=True, null=True)

    def __str__(self):
        return self.title

class Progress(models.Model):
    goal = models.ForeignKey(Goal, on_delete=models.CASCADE)
    note = models.TextField()
    progress = models.PositiveIntegerField(default=0)
    # date = models.DateTimeField(auto_now_add=True)
    date = models.DateTimeField(default=timezone.now)
    date_logged = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.goal.title} - {self.progress}%"
 
class TeamGoal(models.Model):
    TEAM_CHOICES = [
    ("Sales", "Sales"),
    ("Service", "Service"),
    ("Marketing", "Marketing"),
    ("Support", "Support"),
]
    team = models.CharField(max_length=50, choices=TEAM_CHOICES)
    month = models.DateField()
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    leads = models.PositiveIntegerField(default=0)
    enquiries = models.PositiveIntegerField(default=0)
    followups = models.PositiveIntegerField(default=0)
    admissions = models.FloatField(default=0)
    collection = models.FloatField(default=0)
    expenses = models.FloatField(default=0)
    daily_target = models.FloatField(default=0)
    notes = models.TextField(blank=True)

    def completion_percentage(self):
        if self.daily_target == 0:
            return 0
        return (self.collection / self.daily_target) * 100

class TeamGoalProgress(models.Model):
    team_goal = models.ForeignKey('TeamGoal', on_delete=models.CASCADE, related_name='progress_updates')
    added_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    added_on = models.DateTimeField(default=timezone.now)
    collection_added = models.FloatField(default=0)
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"{self.team_goal.team} - ₹{self.collection_added} on {self.added_on.strftime('%Y-%m-%d')}"

    class Meta:
        ordering = ['-added_on']

class TeamAssignedGoal(models.Model):
    team = models.CharField(max_length=50, choices=TeamGoal.TEAM_CHOICES)
    title = models.CharField(max_length=255)
    assigned_to = models.ForeignKey(User, on_delete=models.CASCADE)
    target_value = models.FloatField()
    achieved_value = models.FloatField(default=0)
    month = models.DateField()
    
    # def progress_percent(self):
    #     if self.target_value == 0:
    #         return 0
    #     return round((self.achieved_value / self.target_value) * 100, 2)

    # def __str__(self):
    #     return f"{self.title} - {self.assigned_to.username}"
    @property
    def progress_percent(self):
       if self.target_value == 0:
        return 0
       return round((self.achieved_value / self.target_value) * 100, 2)

