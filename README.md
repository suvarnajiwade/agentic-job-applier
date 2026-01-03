# Job Application AI Agent

A powerful, automated job search and application system that uses an AI Agent (LangGraph + Llama-3) to find jobs on Naukri.com, filter them intelligently, and apply automatically.

## 🌟 Features

*   **Intelligent Search**: Scrapes Naukri.com for jobs based on custom keywords, location, and experience.
*   **Smart Filtering**:
    *   **Server-Side**: Uses Naukri's URL parameters for location and experience.
    *   **Client-Side**: Strictly filters job titles against your specific keywords.
*   **Automated Applications**:
    *   Fills "Easy Apply" forms automatically.
    *   **AI-Powered Answers**: Uses Llama-3 (via Groq) to intelligently answer unexpected questions (e.g., "Why should we hire you?").
    *   Handles common fields like Experience, CTC, and Notice Period.
*   **Dual-View UI**: clear separation between "Easy Apply" candidates and "Company Website" jobs.
*   **Persistent Status**: Tracks job status (`pending`, `applied`, `failed`) in a Django database.

## 🏗 Architecture

The project consists of three main components:

```mermaid
graph TD
    User((User))
    UI[Frontend: HTML/JS/CSS]
    FastAPI[Agent: FastAPI/Uvicorn]
    LLM[Llama-3: ChatGroq]
    Scraper[Naukri Scraper: Selenium]
    Django[Backend: Django REST]
    DB[(SQLite/Application DB)]

    User <--> UI
    UI <--> FastAPI
    FastAPI <--> LLM
    FastAPI <--> Scraper
    FastAPI <--> Django
    Django <--> DB
    Scraper -- Extracts --> JobData[Job Data]
```

1.  **Agent (FastAPI)**:
    *   The core logic engine.
    *   Runs the LangGraph agent.
    *   Manages Selenium scrapers (`naukri_scraper.py`).
    *   Serves the frontend (`index.html`).
2.  **Backend (Django)**:
    *   Acts as the persistent data layer.
    *   Stores `JobListing` and `Application` records.
    *   Exposes a REST API (`/api/jobs/`).
3.  **Frontend (HTML/JS)**:
    *   A clean, dark-themed dashboard.
    *   Connects to the Agent API to trigger searches and applications.

## 🚀 Setup & Installation

### Prerequisites
*   Python 3.10+
*   Google Chrome (for Selenium)
*   Groq API Key (for LLM features)

### 1. Environment Variables
Create a `.env` file in the root:
```env
# Agent Configuration
GOOGLE_API_KEY=your_google_key (optional)
GROQ_API_KEY=your_groq_key (required for AI answers)

# Naukri Credentials
NAUKRI_EMAIL=your_email
NAUKRI_PASSWORD=your_password

# Backend
DJANGO_API_URL=http://localhost:8000/api/jobs/
```

### 2. Run the System
You can use the provided docker-compose or run manually.

**Manual Run:**
1.  **Start Django Backend**:
    ```bash
    cd backend_django
    python manage.py runserver 0.0.0.0:8000
    ```
2.  **Start Agent API**:
    ```bash
    cd agent_fastapi
    uvicorn main:app --host 0.0.0.0 --port 8001 --reload
    ```

### 3. Usage
1.  Open `http://localhost:8001` in your browser.
2.  Enter Job Title (e.g., "Python Developer") and Experience.
3.  Click **Search**.
4.  Review the "Easy Apply Candidates".
5.  Click **Apply Selected** to let the bot apply for you!

## 📂 Project Structure
*   `agent_fastapi/`: FastAPI app, LangGraph agent, Scrapers.
*   `backend_django/`: Django REST Framework API.
*   `selenium_data/`: Chrome user profile data (ignored by git).
