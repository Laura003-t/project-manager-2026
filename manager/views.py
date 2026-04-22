from django.shortcuts import render, redirect, get_object_or_404
from .models import Project, Milestones, TeamMember, Team
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate
from django.contrib import messages

# Create your views here.
# Get the member signed in
def get_current_member(request):
    """Fetching active session"""
    staff_id = request.session.get("staff_id")
    if not staff_id:
        return None
    return get_object_or_404(TeamMember, staffID=staff_id)

# Authentication ------------------------------------------------------
def login_view(request):
    if request.session.get('staff_id'):
        return _redirect_by_position(request)

    if request.method == "POST":
        staff_id = request.POST.get('staffID', '').strip()
        password = request.POST.get('password', '').strip()

        try:
            member = TeamMember.objects.get(staffID=staff_id)
            if member.login_password == password:
                request.session['staff_id'] = member.staffID
                return _redirect_by_position(request, member)
            else:
                messages.error(request, 'Incorrect password. Please try again.')
        except TeamMember.DoesNotExist:
            messages.error(request, 'There is no user with that staff ID')
    return render(request, 'login.html')

def logout_view(request):
    request.session.flush()
    return redirect('login')

def _redirect_by_position(request, member=None):
    """Redirecting to the member's dashboard depending on the member's position"""
    if member is None:
        member = get_current_member(request)
    if member and member.position == 'TH':
        return redirect('teamhead_dashboard')
    return redirect('member_dashboard')

# Dashboards ------------------------------------------------------------------------
def teamhead_dashboard(request):
    member = get_current_member(request)
    if not member:
        return redirect('login')
    if member.position != 'TH':
        return redirect('member_dashboard')
    
    team = member.team
    projects = Project.objects.filter(team=team)

    context = {
        'user': member,
        'team': team,
        'projects': projects,
        'total_projects': projects.count(),
        'ongoing_count': projects.filter(status='Ongoing').count(),
        'completed_count': projects.filter(status='Complete').count(),
        'on_hold_count': projects.filter(status='On hold').count(),
    }
    return render(request, 'teamhead_dashboard.html', context)

def member_dashboard(request):
    """Displaying team members dashboard"""
    member = get_current_member(request)
    if not member:
        return redirect('login')
    
    assigned_projects = Project.objects.filter(collaborators=member)

    context = {
        'user': member,
        'member': member,
        'assigned_projects': assigned_projects,
        'ongoing_count': assigned_projects.filter(status='Ongoing').count(),
        'completed_count': assigned_projects.filter(status='Complete').count(),
    }
    return render(request, 'member_dashboard.html', context)

# Projects -----------------------------------------------------------

def projects(request):
    member = get_current_member(request)
    if not member:
        return redirect('login')

    if member.position != 'TH':
        return redirect('member_dashboard')

    team = member.team
    projects_qs = Project.objects.filter(team=team).prefetch_related('collaborators', 'milestones_set')

    context = {
        'user': member,
        'team': team,
        'projects': projects_qs,
    }

    return render(request, 'projects.html', context)

def project_detail(request, pk):
    """Showcasing the details of a particular project"""
    member = get_current_member(request)
    if not member:
        return redirect('login')

    project = get_object_or_404(Project, project_id=pk)
    milestones = Milestones.objects.filter(project=project)

    context = {
        'user': member,
        'project': project,
        'milestones': milestones,
    }
    return render(request, 'project_detail.html', context)


def project_create(request):
    """This page is to create a new project"""
    member = get_current_member(request)
    if not member:
        return redirect('login')
    if member.position != 'TH':
        return redirect('member_dashboard')

    team = member.team
    team_members = TeamMember.objects.filter(team=team)

    if request.method == 'POST':
        name        = request.POST.get('project_name', '').strip()
        description = request.POST.get('project_description', '').strip()
        status      = request.POST.get('status', 'Ongoing')
        comments    = request.POST.get('status_comments', '').strip()
        collab_ids  = request.POST.getlist('collaborators')

        if not name:
            messages.error(request, 'Project name is required')
        else:
            project = Project.objects.create(
                project_name=name,
                project_description=description,
                status=status,
                status_comments=comments,
                team=team,
            )
            if collab_ids:
                collaborators = TeamMember.objects.filter(staffID__in=collab_ids)
                project.collaborators.set(collaborators)

            messages.success(request, f'Project "{project.project_name}" created successfully!')
            return redirect('projects')

    context = {
        'user': member,
        'team': team,
        'team_members': team_members,
        'status_choices': Project.STATUS,
    }
    return render(request, 'project_create.html', context)

def project_edit(request, pk):
    """This page allows you to edit a project"""
    member = get_current_member(request)

    if not member:
        return redirect('login')

    if member.position != 'TH':
        return redirect('member_dashboard')

    project = get_object_or_404(Project, project_id=pk)
    team_members = TeamMember.objects.filter(team=member.team)

    if request.method == 'POST':
        project.project_name = request.POST.get('project_name', project.project_name).strip()
        project.project_description = request.POST.get('project_description', project.project_description).strip()
        project.status = request.POST.get('status', project.status)
        project.status_comments = request.POST.get('status_comments', '').strip()

        collab_ids = request.POST.getlist('collaborators')
        if collab_ids:
            collaborators = TeamMember.objects.filter(staffID__in=collab_ids)
            project.collaborators.set(collaborators)

        project.save()
        messages.success(request, f'Project "{project.project_name}" updated successfully.')
        return redirect('projects')

    context = {
        'user': member,
        'project': project,
        'team_members': team_members,
        'status_choices': Project.STATUS,
        'current_collabs': project.collaborators.values_list('staffID', flat=True),
    }

    return render(request, 'project_edit.html', context)

def project_delete(request, pk):
    member = get_current_member(request)

    if not member:
        return redirect('login')
    if member.position != 'TH':
        return redirect('member_dashboard')

    project = get_object_or_404(Project, project_id=pk)

    if request.method == 'POST':
        name = project.project_name
        project.delete()
        messages.success(request, f'Project "{ name }" has been deleted.')
        return redirect('projects')

    context = {
        'user': member,
        'project': project,
    }
    return render(request, 'delete_project_confirmation', context)



# Team members -----------------------------------------------------
def team_members(request):
    member = get_current_member(request)
    if not member:
        return redirect('login')

    team = member.team
    members = TeamMember.objects.filter(team=team).order_by('position', 'first_name')

    context = {
        'user': member,
        'current_member': member,
        'team': team,
        'members': members,
    }
    return render(request, 'team_members.html', context)


# Milestones -------------------------------------------------------

def milestones(request):
    member = get_current_member(request)

    if not member:
        return redirect('login')
    if member.position != 'TH':
        return redirect('member_dashboard')
    
    team_projects = Project.objects.filter(team=member.team)
    all_milestones = Milestones.objects.filter(project__in=team_projects).select_related('project')

    context = {
        'user': member,
        'milestones': all_milestones,
        'ongoing_count':   Milestones.objects.filter(status='Ongoing').count(),
        'completed_count': Milestones.objects.filter(status='Complete').count(),
        'onhold_count':   Milestones.objects.filter(status='On hold').count(),
        'ns_count':        Milestones.objects.filter(status='Ns').count(),
        'status_choices': Milestones.STATUS,
    }

    return render(request, 'milestones.html', context)

def milestone_create(request):
    member = get_current_member(request)
    if not member:
        return redirect('login')

    if member.position != 'TH':
        return redirect('member_dashboard')

    projects = Project.objects.filter(team=member.team)

    if request.method == 'POST':
        project_id = request.POST.get('project', '').strip()
        title = request.POST.get('title', '').strip()
        description = request.POST.get('description', '').strip()
        status = request.POST.get('status', 'Ns')
        status_comments = request.POST.get('status_comments', '').strip()
        deadline = request.POST.get('deadline', '').strip()

        if not project_id:
            messages.error(request, 'Please select a project')
        elif not title:
            messages.error(request, 'The milestone needs a title')
        elif not deadline:
            messages.error(request, 'Please set a deadline')
        else:
            project = get_object_or_404(Project, project_id=project_id)
            Milestones.objects.create(
                project = project,
                title = title,
                description = description,
                status = status,
                status_comments = status_comments,
                deadline = deadline,
            )
            messages.success(request, f'Milestone "{ title }" created successfully.')
            return redirect('milestones')

        context = {
            'user': member,
            'projects': projects,
            'status_choices': Milestones.STATUS,
            'form_data': request.POST,
        }
        return render(request, 'milestone_create.html', context)

    context = {
        'user': member,
        'projects': projects,
        'status_choices': Milestones.STATUS,
    }
    return render(request, 'milestone_create.html', context)

def milestone_edit(request, pk):
    member = get_current_member(request)
    if not member:
        return redirect('login')
    if member.position != 'TH':
        return redirect('member_dashboard')

    milestone = get_object_or_404(Milestones, milestone_id=pk)

    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        description = request.POST.get('description', '').strip()
        status = request.POST.get('status', milestone.status)
        status_comments = request.POST.get('status_comments', '').strip()
        deadline = request.POST.get('deadline', '').strip()

        if not title:
            messages.error(request, 'Title is required')
        elif not deadline:
            messages.error(request, 'You must set a deadline')
        else:
            milestone.title           = title
            milestone.description     = description
            milestone.status          = status
            milestone.status_comments = status_comments
            milestone.deadline        = deadline
            milestone.save()
            messages.success(request, f'Milestone "{title}" has been edited.')
            return redirect('milestones')

    context = {
        'user': member,
        'milestone': milestone,
        'status_choices': Milestones.STATUS,
    }
    return render(request, 'milestone_edit.html', context)

def milestone_delete(request, pk):
    member = get_current_member(request)
    if not member:
        return redirect('login')
    if member.position != 'TH':
        return redirect('member_dashboard')
    
    milestone = get_object_or_404(Milestones, milestone_id=pk)

    if request.method == 'POST':
        title = milestone.title
        milestone.delete()
        messages.success(request, f'Milestone "{title}" has been deleted successfully.')
        return redirect('milestones')
    
    context = {
        'user': member,
        'milestone': milestone,
    }
    return render(request, 'milestone_delete.html', context)


