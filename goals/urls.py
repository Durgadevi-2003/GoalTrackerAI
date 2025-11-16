from django.urls import path
from . import views
from .views import voice_add_goal

urlpatterns = [
    path('', views.goal_home, name='goal_home'),  # New home switch page
    path('personal-goals/', views.personal_goals, name='personal_goals'),
    path('team-goals/', views.team_goals, name='team_goals'),  # Admin view only
    path('team/member/dashboard/', views.team_member_dashboard, name='team_member_dashboard'),
    path('team/goal/add/', views.add_team_goal, name='add_team_goal'),
    path('team/goal/<int:goal_id>/edit/', views.edit_team_goal, name='edit_team_goal'),
    path('team/goal/<int:goal_id>/delete/', views.delete_team_goal, name='delete_team_goal'),
    path('team-goal/<int:goal_id>/add-progress/', views.add_team_goal_progress, name='add_team_goal_progress'),
    path('signup/', views.signup, name='signup'),
    path('add_goal/', views.add_goal, name='add_goal'),
    path('edit_goal/<int:goal_id>/', views.edit_goal, name='edit_goal'),
    path('delete_goal/<int:goal_id>/', views.delete_goal, name='delete_goal'),
    path('add_progress/<int:goal_id>/', views.add_progress, name='add_progress'),
    path('api/voice-add-goal/', voice_add_goal, name='voice_add_goal'),
    path('export/completed_goals_pdf/', views.export_completed_goals_pdf, name='export_completed_goals_pdf'),
    path('goal/<int:goal_id>/delete_photo/', views.delete_goal_photo, name='delete_goal_photo'),
    path('goal/<int:goal_id>/upload-photo/', views.upload_goal_photo, name='upload_goal_photo'),
    path('view_goal_photo/<int:goal_id>/', views.view_goal_photo, name='view_goal_photo'),
    path('team-goals/', views.team_goals_list, name='team_goals_list'),
    

]

