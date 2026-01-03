# Project Visualization

## 📂 Project Tree Structure

```text
standalone_linledin_analyzer/
├── agent_fastapi/              # AI Agent Layer (FastAPI)
│   ├── main.py                 # API Endpoints & Static File Serving
│   ├── graph.py                # LangGraph Agent Workflow
│   ├── tools.py                # Search & Application Tools
│   ├── db_handler.py           # Syncing data to Django Backend
│   ├── scrapers/               # Selenium Scraping Scripts
│   │   ├── naukri_scraper.py   # Naukri logic (Search + Filter + Apply)
│   │   └── indeed.py           # Indeed logic (Search)
│   └── static/                 # Frontend UI
│       └── index.html          # Web Dashboard
├── backend_django/             # Data Persistence Layer (Django)
│   ├── manage.py
│   ├── job_bot/                # Project Configuration
│   └── jobs/                   # Job Listings & Applications Apps
│       ├── models.py           # Database Schema (JobListing, Application)
│       └── serializers.py      # REST API Logic
├── README.md                   # Project Documentation
├── .gitignore                  # Git Exclusion Rules
├── .env                        # Environment Variables & Keys
└── docker-compose.yml          # Container Orchestration
```

---

## 📊 System Architecture Graph

```mermaid
graph TD
    %% Actors
    User((User))

    %% Frontend
    subgraph Client_Side [Frontend]
        UI[index.html / Tailwind CSS]
    end

    %% Agent Layer
    subgraph Agent_Layer [FastAPI Agent]
        API[FastAPI Router]
        LG[LangGraph Logic]
        Tools[Agent Tools]
        Scrap[Selenium Scrapers]
    end

    %% External Services
    subgraph External [External Services]
        LLM[Llama-3 LLM - Groq]
        Naukri[Naukri.com]
    end

    %% Data Layer
    subgraph Backend_Layer [Django Backend]
        DRF[Django REST API]
        DB[(SQLite Database)]
    end

    %% Connections
    User --> UI
    UI <--> API
    API <--> LG
    LG <--> Tools
    Tools <--> Scrap
    Scrap <--> Naukri
    Tools <--> LLM
    API <--> DRF
    DRF <--> DB

    %% Styling
    style LG fill:#f96,stroke:#333,stroke-width:2px
    style LLM fill:#bbf,stroke:#333,stroke-width:2px
    style DB fill:#9f9,stroke:#333,stroke-width:2px
```

## 🔄 Sequence Workflow
1. **Search**: User triggers search -> LangGraph Agent -> Scraper collects jobs -> Filter checks titles -> Save to Django.
2. **Review**: UI displays Dual-Table layout -> User selects jobs.
3. **Apply**: User triggers Apply -> Scraper logs in -> Clicks Apply -> LLM answers custom questions -> Status updated to 'Applied'.
