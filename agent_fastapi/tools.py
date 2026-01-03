from langchain_core.tools import tool
from .scrapers.indeed import IndeedScraper

@tool
async def search_jobs(keywords: str, location: str = "India"):
    """
    Search for jobs on Indeed based on keywords and location.
    
    Args:
        keywords: The search query (e.g., "Python Developer")
        location: The location to search in (e.g., "Remote", "New York")
        
    Returns:
        List[dict]: A list of found jobs with title, company, and url.
    """
    print(f"[Tool] Searching for '{keywords}' in '{location}'")
    scraper = IndeedScraper(headless=True)
    results = await scraper.run_search(keywords, location)
    if not results:
        return "No jobs found."
    return results

from .scrapers.naukri_scraper import NaukriScraper

import os

@tool
async def search_naukri_jobs(keywords: str, location: str = "", experience: str = "", date_limit: str = "any", username: str = None, password: str = None):
    """
    Search for jobs on Naukri using Selenium.
    experience: e.g. "1 year", "fresher", "0", "2"
    date_limit: '24h', '3d', '7d', or 'any'.
    Returns a list of jobs with their titles, companies, and URLs.
    If username and password are provided (or found in env), it will attempt to login first.
    """
    
    # Fallback to env vars
    username = username or os.getenv("NAUKRI_EMAIL")
    password = password or os.getenv("NAUKRI_PASSWORD")
    print(f"[Tool] Searching Naukri for '{keywords}' in '{location}' exp='{experience}' limit='{date_limit}'")
    scraper = NaukriScraper(headless=True) # Run headless in agent
    
    # Login if credentials provided
    if username and password:
        # Note: Scraper methods are blocking, so we wrap them
        import asyncio
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, scraper.login, username, password)

    import asyncio
    loop = asyncio.get_event_loop()
    results = await loop.run_in_executor(None, scraper.run_search, keywords, location, experience, date_limit)
    if not results:
        return "No jobs found on Naukri."
    return results
