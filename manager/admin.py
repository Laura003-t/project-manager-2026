from django.contrib import admin
from .models import Team, TeamMember, Project, Milestones

# Register your models here.
admin.site.register([Team, TeamMember])