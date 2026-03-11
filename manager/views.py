from django.shortcuts import render
from .models import Project, Milestone, TeamMember, Team
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate

# Create your views here.
def signin(request):
    if request.method == 'POST'
