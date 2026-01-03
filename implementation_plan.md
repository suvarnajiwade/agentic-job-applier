# Implementation Plan - Agentic Job Application Bot

## Goal Description
Build an automated agent that searches for and applies to jobs on Naukri.com and Indeed. The system will use "AI" and "1 year experience" as criteria. The architecture involves a Django backend for management, FastAPI for efficient agent execution, and Docker for containerization.

## Architecture & Tech Stack

### Core Components
1.  **Django Service (Manager)**
    -   **Role**: Main Application, User Interface (Admin), Database Source of Truth.
    -   **Responsibilities**:
        -   Store User Profiles (Credentials, Resume paths).
        -   Store Job Search Configs (Keywords, Filters).
        -   Store Application History (Status, Date).
        -   Provide Admin UI to view results.
2.  **FastAPI Service (Agent/Worker)**
    -   **Role**: Execution Engine.
    -   **Responsibilities**:
        -   Run browser automation tasks (Playwright/Selenium).
        -   Expose endpoints like `/run-search`, `/run-apply`.
        -   Process-heavy scraping logic.
3.  **Database**
    -   **PostgreSQL**: Shared database or accessed via Django ORM.
4.  **Docker**
    -   **Docker Compose**: Orchestrates all services.

### Automation Tooling
-   **Playwright (Python)**: Recommended over Selenium for better handling of modern dynamic sites (React/Angular) and anti-bot detection.
-   **Browser Storage**: Persist session cookies to avoid repeated 2FA/Captchas.

## Proposed Changes / File Structure

### [NEW] Project Root
-   `docker-compose.yml`: Defines services (web-django, agent-fastapi, db).
-   `.env`: Secrets.

### [NEW] `backend_django/`
-   Standard Django structure.
-   `jobs/` app: Models for `JobListing`, `ApplicationLog`.

### [NEW] `agent_fastapi/`
-   `main.py`: API Entry points.
-   `scrapers/`:
    -   `indeed.py`: Indeed specific logic.
    -   `naukri.py`: Naukri specific logic.
    -   `base.py`: Shared browser logic.

## Verification Plan

### Automated Tests
-   Unit tests for API endpoints.
-   Mocked browser tests (verify parsing logic without hitting live sites).

### Manual Verification
1.  **Login Test**: Verify agents can log in (or load session) to Naukri/Indeed.
2.  **Search Test**: Run a search for "AI" + "1 year" and check if results are saved to DB.
3.  **Apply Test**: **CRITICAL**: Dry run application flow (stop before final "Submit").

> [!IMPORTANT]
> **Anti-Bot Measures**: Indeed and Naukri have strict bot protections (Cloudflare, CAPTCHAs).
> The plan assumes we might need:
> 1.  **Stealth Plugin**: `playwright-stealth` or similar.
> 2.  **Human-in-the-loop**: Initial login might require manual intervention to save session state.
