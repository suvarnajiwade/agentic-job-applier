from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import uuid
from .graph import graph

import sys
import asyncio

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

app = FastAPI()

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static files
app.mount("/static", StaticFiles(directory=os.path.join(os.path.dirname(__file__), "static")), name="static")

class SearchRequest(BaseModel):
    keywords: str
    location: str
    experience: str = "1 year"
    date_limit: str = "any"
    source: str = "both"
    # Credentials (Optional)
    naukri_username: str = None
    naukri_password: str = None

@app.get("/")
def read_root():
    # Redirect to index.html or serve it
    from fastapi.responses import FileResponse
    return FileResponse(os.path.join(os.path.dirname(__file__), "static", "index.html"))

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/search")
async def trigger_search(request: SearchRequest):
    print(f"📥 [API] Received search request: {request}")
    
    # Generate a unique thread ID for state persistence
    thread_id = str(uuid.uuid4())
    print(f"🧵 [API] Created thread ID: {thread_id}")
    config = {"configurable": {"thread_id": thread_id}}
    
    user_input = (
        f"Find {request.keywords} jobs in {request.location}. "
        f"I have {request.experience} experience. "
        f"Only show jobs posted in the last {request.date_limit}. "
    )
    
    if request.naukri_username and request.naukri_password:
        user_input += f" Use these Naukri credentials to login: Username: {request.naukri_username}, Password: {request.naukri_password}."
    
    user_input += (
        " You MUST return the results in pure JSON format."
        " Do NOT use Markdown tables anymore."
        " Return a JSON object with two keys: 'easy_apply_candidates' and 'other_jobs'."
        " Each list should contain objects with keys: title, company, experience, location, package, posted_date, url."
        " IMPORTANT: The scraper returns an 'apply_method' field."
        " - If apply_method is 'easy_apply', put it in 'easy_apply_candidates'."
        " - If apply_method is 'company_website' or 'unknown', put it in 'other_jobs'."
        " Do NOT include any text outside the JSON block."
    )
    
    inputs = {"messages": [("user", user_input)]}
    
    # Run agent
    try:
        print(f"🤖 [Agent] Starting execution for thread {thread_id}...")
        result = await graph.ainvoke(inputs, config=config)
        last_message = result["messages"][-1].content
        print(f"✅ [Agent] Execution complete for thread {thread_id}")
    except Exception as e:
        print(f"❌ [Agent] Execution failed: {e}")
        last_message = f"Agent execution failed: {str(e)}"
    
    return {
        "status": "Search executed", 
        "thread_id": thread_id,
        "agent_response": last_message
    }

class ApplyRequest(BaseModel):
    jobs: list
    naukri_username: str = None
    naukri_password: str = None
    user_answers: dict = {} # New field for questions

@app.post("/apply")
async def trigger_apply(request: ApplyRequest):
    print(f"📥 [API] Received Apply request for {len(request.jobs)} jobs.")
    
    # Use environment variables if not provided in request
    username = request.naukri_username or os.getenv("NAUKRI_EMAIL")
    password = request.naukri_password or os.getenv("NAUKRI_PASSWORD")
    
    if not username or not password:
        raise HTTPException(status_code=400, detail="Missing Naukri credentials")

    from .scrapers.naukri_scraper import NaukriScraper
    
    # Run in executor to avoid blocking main thread
    scraper = NaukriScraper(headless=False) # Must be headful effectively to show browser if possible, or headless=False requested by user ("visible browser window")
    
    loop = asyncio.get_event_loop()
    result = await loop.run_in_executor(None, scraper.perform_applications, request.jobs, username, password, request.user_answers)
    
    return result
