# Agentic Job Bot - Setup & Usage

## Prerequisites
- Docker & Docker Compose installed.

## Setup
1. Open a terminal in this directory: `d:\extracted file\standalone_linledin_analyzer`
2. **Build and Start Services**:
   ```bash
   docker-compose up --build
   ```
   *Wait for services to start. Backend on port 8000, Agent on port 8001.*

3. **Initialize Database**:
   Open a new terminal and run:
   ```bash
   docker-compose exec backend python manage.py migrate
   ```

4. **Create Admin User**:
   ```bash
   docker-compose exec backend python manage.py createsuperuser
   ```
   Follow prompts to create user (e.g. admin/admin).

## Configuration
1. **Access Admin Panel**:
   Go to [http://localhost:8000/admin](http://localhost:8000/admin) and login.
2. **Upload Resume**:
   - Go to "Profiles".
   - Create a Profile, upload your resume file.
   - Note the email or ID (logic currently uses first found profile or needs updating).

## Running the Agent
1. **Trigger Search**:
   You can send a POST request to the agent to start searching.
   **PowerShell**:
   ```powershell
   Invoke-RestMethod -Uri "http://localhost:8001/search" -Method Post -ContentType "application/json" -Body '{"keywords": "Python Developer", "location": "Remote", "source": "indeed"}'
   ```
   **cURL**:
   ```bash
   curl -X POST http://localhost:8001/search -H "Content-Type: application/json" -d '{"keywords": "Python AI", "location": "Bangalore", "source": "indeed"}'
   ```

2. **View Results**:
   Refresh the Django Admin "Job listings" page to see scraped jobs.

## Development Notes
- The agent is currently set to `headless=True`. To see the browser, edit `agent_fastapi/main.py`.
- **Indeed Login**: The scraper detects `indeed_state.json`. To login, you may need to run the scraper locally (outside docker) once in headful mode to save the state, then copy the json to the docker folder.
