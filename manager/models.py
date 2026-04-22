from django.db import models
from django.utils import timezone
from datetime import timedelta

# Create your models here.
class Team(models.Model):
    team_name = models.CharField(max_length=40)
    team_id = models.CharField(max_length=2, primary_key=True)

    def __str__(self):
        return self.team_name 
        

class TeamMember(models.Model):
    POSITION = [
        ("TH", "Team Head"),
        ("PM", "Project Manager"),
        ("TM", "Team Member")
    ]

    first_name = models.CharField(max_length=20)
    last_name = models.CharField(max_length=20)
    email = models.EmailField(max_length=60)
    phone_number = models.CharField(max_length=15)
    position = models.CharField(max_length=20, choices=POSITION, default="TM")
    role = models.CharField(max_length=20)
    staffID = models.CharField(max_length=10, primary_key=True)
    team = models.ForeignKey(Team, on_delete=models.CASCADE)
    login_password = models.CharField(max_length=20)

    def __str__(self):
        return self.first_name + " " + self.last_name

  

        

class Project(models.Model):
    STATUS = [
        ("Ongoing", "Ongoing"),
        ("Complete", "Complete"),
        ("On hold", "On hold"),
        ("Cancelled", "Cancelled")
    ]
    project_name = models.CharField(max_length=127)
    project_description = models.TextField()
    project_id = models.CharField(max_length=10, primary_key=True, editable=False, blank=True)
    status = models.CharField(max_length=10, choices=STATUS, default="Ongoing")
    status_comments = models.TextField(blank=True)
    collaborators = models.ManyToManyField(TeamMember)
    team = models.ForeignKey(Team, on_delete=models.CASCADE)

    def __str__(self):
        return self.project_name

    def save(self, *args, **kwargs):
        # Only generate an id if one doesn't exist
        if not self.project_id:
            # Extract data from another field to use as a prefix
            prefix = self.team.team_id.upper()

            # Find how many projects already exist in this team
            current_count = Project.objects.filter(team=self.team).count()
            new_number = current_count + 1

            # Format the id
            projectID = f"{prefix}{new_number}"

            # crosschecking that no other record in the database has the same ID
            while Project.objects.filter(project_id=projectID).exists():
                new_number += 1
                projectID = f"{prefix}{new_number}"

            self.project_id = projectID
        
        super().save(*args, **kwargs)

class Milestones(models.Model):
    STATUS = [
        ("Ns", "Not started"),
        ("Ongoing", "Ongoing"),
        ("Complete", "Complete"),
        ("On hold", "On hold"),
        ("Cancelled", "Cancelled"),
    ]
    project = models.ForeignKey(Project, on_delete=models.CASCADE)
    title = models.CharField(max_length=127)
    description = models.TextField()
    milestone_id = models.CharField(max_length=10, primary_key=True, editable=False, blank=True)

    status = models.CharField(max_length=10, choices=STATUS, default="Ns")
    status_comments = models.TextField(blank=True)

    deadline = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_on = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title
    
    def save(self, *args, **kwargs):
        #Only generate an id if one doesn't exist
        if not self.milestone_id:
            # Extract data from another field to use as a prefix
            prefix = self.project.project_id.upper()

            # Find out how many milestones already exist in this project
            current_count = Milestones.objects.filter(project=self.project).count()

            new_no = current_count + 1
            milestoneID = f"{prefix}-{new_no}"

            # Crosscheck that no id with the same value has milestoneID exists
            while Milestones.objects.filter(milestone_id=milestoneID).exists():
                new_no += 1
                milestoneID = f"{prefix}-{new_no}"

            self.milestone_id = milestoneID

        super().save(*args, **kwargs)

    @property
    def is_overdue(self):
        return self.deadline < timezone.now() and self.status != "Complete"

    @property
    def is_due_soon(self):
        return timezone.now() <= self.deadline <= timezone.now() + timedelta(days=3)
