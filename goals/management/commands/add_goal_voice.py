from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from goals.models import Goal
from voice_assistant import get_voice_input, speak

class Command(BaseCommand):
    help = 'Add goal via voice input'

    def handle(self, *args, **kwargs):
        user = User.objects.first()  # Replace with appropriate user logic
        if not user:
            self.stdout.write(self.style.ERROR('No user found.'))
            return

        command = get_voice_input()
        if command:
            # Optional: You can use a smart parser here
            title = command
            deadline = None  # or parse date from command

            goal = Goal.objects.create(
                user=user,
                title=title,
                progress_percent=0,
                priority='medium',
                tags='voice',
                deadline=deadline
            )
            speak(f"Goal '{goal.title}' added successfully!")
            self.stdout.write(self.style.SUCCESS(f"Goal added: {goal.title}"))
