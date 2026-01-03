from django.db import models

class Profile(models.Model):
    """Stores user details and credentials for job sites."""
    name = models.CharField(max_length=255)
    resume = models.FileField(upload_to='resumes/', help_text="Upload your resume here")
    email = models.EmailField(help_text="Your contact email")
    
    # Credentials (stored simply for this local bot agent)
    indeed_email = models.EmailField(blank=True, null=True)
    indeed_password = models.CharField(max_length=255, blank=True, null=True)
    naukri_email = models.EmailField(blank=True, null=True)
    naukri_password = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return self.name

class JobListing(models.Model):
    """Represents a job found on a platform."""
    SOURCE_CHOICES = [
        ('indeed', 'Indeed'),
        ('naukri', 'Naukri'),
    ]
    
    title = models.CharField(max_length=255)
    company = models.CharField(max_length=255)
    location = models.CharField(max_length=255, blank=True, null=True)
    url = models.URLField(unique=True, max_length=500)
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES)
    description = models.TextField(blank=True, null=True)
    salary = models.CharField(max_length=100, blank=True, null=True)
    posted_date = models.CharField(max_length=100, blank=True, null=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.title} at {self.company} ({self.source})"

class Application(models.Model):
    """Tracks the application status for a job."""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('applied', 'Applied'),
        ('failed', 'Failed'),
        ('ignored', 'Ignored'),
    ]

    job = models.OneToOneField(JobListing, on_delete=models.CASCADE, related_name='application')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    applied_at = models.DateTimeField(blank=True, null=True)
    notes = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Application for {self.job.title}: {self.status}"
