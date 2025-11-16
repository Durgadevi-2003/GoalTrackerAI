from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required,user_passes_test
from .models import Goal, Progress
from .forms import GoalForm, ProgressForm
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from goals.ai.predict_completion import predict_completion  
from goals.ai.recommendation import recommend_goals_for_user
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from django.contrib.auth.models import User
from django.http import HttpResponse
from django.template.loader import get_template
from xhtml2pdf import pisa
from .utils.quotes import get_random_quote
from django.http import HttpResponseNotFound, FileResponse
from .forms import TeamGoalForm,TeamAssignedGoalForm
from .models import TeamGoal, TeamGoalProgress,TeamAssignedGoal
from django.contrib import messages
from datetime import timezone
from datetime import datetime


@login_required
def goal_home(request):
    return render(request, 'goals/goal_home.html')

@login_required
def personal_goals(request):
    # Already implemented – likely showing personal goals
    return render(request, 'goals/personal_dashboard.html')
@login_required
def team_member_dashboard(request):
    user_goals = TeamAssignedGoal.objects.filter(assigned_to=request.user).order_by('-month')
    return render(request, 'goals/team_member_dashboard.html', {'goals': user_goals})
@login_required
def add_team_goal_progress(request, goal_id):
    goal = get_object_or_404(TeamGoal, id=goal_id, created_by=request.user)
    if request.method == "POST":
        progress_value = float(request.POST.get("collection", 0))
        note = request.POST.get("notes", "")
        goal.collection += progress_value
        if note:
            goal.notes += f"\n[{timezone.now().strftime('%Y-%m-%d')}] {note}"
        goal.save()
        messages.success(request, "Team goal progress updated.")
        return redirect('team_member_dashboard')  # or your custom dashboard view name
    return render(request, 'goals/add_team_goal_progress.html', {'goal': goal})

@login_required
def edit_team_goal(request, goal_id):
    goal = get_object_or_404(TeamAssignedGoal, id=goal_id, assigned_to=request.user)
    if request.method == 'POST':
        form = TeamAssignedGoalForm(request.POST, instance=goal)
        if form.is_valid():
            form.save()
            return redirect('team_member_dashboard')
    else:
        form = TeamAssignedGoalForm(instance=goal)
    return render(request, 'goals/edit_team_goal.html', {'form': form})

@login_required
def delete_team_goal(request, goal_id):
    goal = get_object_or_404(TeamAssignedGoal, id=goal_id, assigned_to=request.user)
    if request.method == 'POST':
        goal.delete()
        return redirect('team_member_dashboard')
    return render(request, 'goals/delete_team_goal_confirm.html', {'goal': goal})

# def is_admin(user):
#     return user.is_superuser

# @login_required
# @user_passes_test(is_admin)
# def team_goals(request):
#     team_goals = TeamGoal.objects.all().order_by('-month')
#     return render(request, 'goals/team_goals_admin.html', {'team_goals': team_goals})
def is_admin(user):
    return user.is_superuser
@login_required
@user_passes_test(is_admin)
def team_goals(request):
    team = request.GET.get('team')
    month = request.GET.get('month')

    team_goals = TeamAssignedGoal.objects.all()

    if team:
        team_goals = team_goals.filter(team=team)

    if month:
        try:
            month_dt = datetime.strptime(month, "%Y-%m")
            team_goals = team_goals.filter(month__year=month_dt.year, month__month=month_dt.month)
        except:
            pass

    return render(request, 'goals/team_goals_admin.html', {
        'team_goals': team_goals,
        'months': [
            {'value': '2025-06', 'label': 'June 2025'},
            {'value': '2025-07', 'label': 'July 2025'},
            # Add more months as needed
        ]
    })
def signup(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)  # Auto login after signup
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'goals/signup.html', {'form': form})

@login_required
def team_goals_list(request):
    team_goals = TeamGoal.objects.all().order_by('-month')
    return render(request, 'goals/team_goals_list.html', {'team_goals': team_goals})

@login_required
def add_team_goal(request):
    from .forms import TeamAssignedGoalForm

    if request.method == 'POST':
        form = TeamAssignedGoalForm(request.POST)
        if form.is_valid():
            goal = form.save(commit=False)
            goal.assigned_to = request.user
            goal.save()
            return redirect('team_member_dashboard')
    else:
        form = TeamAssignedGoalForm()
    return render(request, 'goals/add_team_goal.html', {'form': form})

@login_required
def dashboard(request):
    goals = Goal.objects.filter(user=request.user)
    predictions = {goal.id: predict_completion(goal) for goal in goals}
    # Filter Goals by Tag in Your View
    tag_query = request.GET.get('tag')
    
    if tag_query:
        goals = goals.filter(tags__icontains=tag_query)

    # Sample data for recommendations (safe version)
    user1, _ = User.objects.get_or_create(username="Dhanush")
    user2, _ = User.objects.get_or_create(username='user2')

    if not Goal.objects.filter(user=user1).exists():
        Goal.objects.create(user=user1, title='Lose weight', priority='high', tags='health,fitness', progress_percent=30)
        Goal.objects.create(user=user1, title='Read books', priority='medium', tags='reading,personal', progress_percent=60)

    if not Goal.objects.filter(user=user2).exists():
        Goal.objects.create(user=user2, title='Sleep early', priority='low', tags='health,routine', progress_percent=10)
        Goal.objects.create(user=user2, title='Yoga practice', priority='medium', tags='fitness,personal', progress_percent=50)

    recommendations = recommend_goals_for_user(request.user)
    print(recommendations)
    quote = get_random_quote()
    return render(request, 'goals/dashboard.html', {'goals': goals,'predictions': predictions,'recommendations': recommendations,'quote': quote,})

@login_required
def add_goal(request):
    if request.method == 'POST':
        form = GoalForm(request.POST)
        if form.is_valid():
            goal = form.save(commit=False)
            goal.user = request.user
            goal.save()
            return redirect('dashboard')
    else:
        form = GoalForm()
    return render(request, 'goals/add_goal.html', {'form': form})

@login_required
def add_progress(request, goal_id):
    goal = get_object_or_404(Goal, id=goal_id, user=request.user)
    if request.method == 'POST':
        form = ProgressForm(request.POST)
        if form.is_valid():
            progress = form.save(commit=False)
            progress.goal = goal
            progress.save()
            return redirect('dashboard')
    else:
        form = ProgressForm()
    return render(request, 'goals/add_progress.html', {'form': form, 'goal': goal})
def edit_goal(request, goal_id):
    goal = get_object_or_404(Goal, id=goal_id)
    if request.method == 'POST':
        form = GoalForm(request.POST, instance=goal)
        if form.is_valid():
            form.save()
            return redirect('dashboard')
    else:
        form = GoalForm(instance=goal)
    return render(request, 'goals/edit_goal.html', {'form': form, 'goal': goal})

def delete_goal(request, goal_id):
    goal = get_object_or_404(Goal, id=goal_id)
    if request.method == 'POST':
        goal.delete()
        return redirect('dashboard')
    return render(request, 'goals/delete_goal.html', {'goal': goal})

#voice of ai
@csrf_exempt
def voice_add_goal(request):
    if request.method == 'POST':
        data = request.POST
        try:
            # You can replace this with logged-in user logic
            user = User.objects.first()  # Temporary default user

            Goal.objects.create(
                user=user,
                title=data.get('title'),
                description=data.get('description', ''),
                priority=data.get('priority', 'medium'),
                tags=data.get('tags', ''),
                deadline=data.get('deadline'),
                progress_percent=int(data.get('progress_percent', 0)),
            )
            return JsonResponse({"status": "success"}, status=201)
        except Exception as e:
            return JsonResponse({"error": str(e)}, status=400)
    return JsonResponse({"error": "Invalid request"}, status=405)

#export pdf
def export_completed_goals_pdf(request):
    goals = Goal.objects.filter(progress_percent=100, user=request.user)
    template_path = 'goals/completed_goals_pdf.html'
    context = {'goals': goals}
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="completed_goals.pdf"'
    template = get_template(template_path)
    html = template.render(context)
    pisa.CreatePDF(html, dest=response)
    return response
#Photo delete
@login_required
def delete_goal_photo(request, goal_id):
    goal = get_object_or_404(Goal, id=goal_id, user=request.user)
    if goal.photo:
        goal.photo.delete()
        goal.save()
    return redirect('dashboard')

def upload_goal_photo(request, goal_id):
    goal = get_object_or_404(Goal, pk=goal_id, user=request.user)

    if request.method == 'POST':
        form = GoalForm(request.POST, request.FILES, instance=goal)
        if form.is_valid():
            form.save()
            print("FILES:", request.FILES)
            return redirect('dashboard')
    else:
        form = GoalForm(instance=goal)

    return render(request, 'goals/upload_photo.html', {'form': form, 'goal': goal})
def view_goal_photo(request, goal_id):
    goal = get_object_or_404(Goal, pk=goal_id)
    if goal.photo:
        return FileResponse(goal.photo.open(), content_type='image/jpeg')
    else:
        return HttpResponseNotFound("Photo not found.")
 