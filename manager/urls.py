from django.urls import path
from . import views

urlpatterns = [
    #Authentication
    path('', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # Team Head
    path('dashboard/head/', views.teamhead_dashboard, name='teamhead_dashboard'),

    # Team Member
    path('dashboard/member/', views.member_dashboard, name='member_dashboard'),

    # Projects
    path('projects/', views.projects, name='projects'),
    path('projects/create/', views.project_create, name='project_create'),
    path('projects/<str:pk>/', views.project_detail, name='project_detail'),
    path('projects/<str:pk>/edit/', views.project_edit, name='project_edit'),
    path('projects/<str:pk>/delete/', views.project_delete, name='project_delete'),

    # Team Members
    path('team/', views.team_members, name='team_members'),

    # Milestones
    path('milestones/', views.milestones, name='milestones'),
    path('milestones/create/', views.milestone_create, name='milestone_create'),
    path('milestones/<str:pk>/edit/', views.milestone_edit, name='milestone_edit'),
    path('milestones/<str:pk>/delete/', views.milestone_delete, name='milestone_delete'),
]