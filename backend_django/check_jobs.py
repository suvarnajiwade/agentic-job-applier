import os
import django
import sys

# Setup Django Environment
# 'job_bot' matches the directory name found in backend_django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'job_bot.settings') 
django.setup()

from jobs.models import JobListing

def view_saved_jobs():
    count = JobListing.objects.count()
    print(f"\n📊 Total Jobs in Database: {count}")
    print("-" * 50)
    
    jobs = JobListing.objects.all().order_by('-created_at')[:20]
    
    if not jobs:
        print("No jobs found yet.")
        return

    for job in jobs:
        print(f"🔹 {job.title}")
        print(f"   🏢 {job.company}")
        print(f"   📍 {job.location}")
        print(f"   🔗 {job.url}")
        print("-" * 50)

if __name__ == "__main__":
    view_saved_jobs()
