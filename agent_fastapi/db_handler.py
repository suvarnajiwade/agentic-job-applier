import requests
import json
import os

# Default to 8001 as we agreed (Agent is 8000)
DJANGO_API_URL = os.environ.get("DJANGO_API_URL", "http://localhost:8001/api/jobs/")

def save_job_to_db(job_data: dict):
    """
    Sends job data to the Django Backend API.
    Expected data format matches JobListingSerializer:
    {
        "title": "...",
        "company": "...",
        "url": "...",
        "source": "naukri",
        "location": "...",
        "description": "..." (optional)
    }
    """
    try:
        # Validate required fields
        if not job_data.get("url"):
            print("⚠️ [DB] Skipping job with no URL.")
            return False

        print(f"💾 [DB] Sending job to Django: {job_data.get('title')}")
        
        response = requests.post(
            DJANGO_API_URL, 
            json=job_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code in [200, 201]:
            print(f"✅ [DB] Successfully saved job: {job_data.get('title')}")
            return True
        else:
            print(f"❌ [DB] Failed to save job. Status: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ [DB] Connection error: {str(e)}")
        # Fallback: Save to local JSON if DB is down
        save_local_backup(job_data)
        return False

def save_local_backup(job_data):
    """Backup to a local file if DB is unreachable"""
    try:
        with open("scraped_jobs_backup.json", "a") as f:
            f.write(json.dumps(job_data) + "\n")
        print("   -> Saved to local backup file.")
    except:
        pass
