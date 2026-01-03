from .base import BaseScraper
import asyncio
import os

class IndeedScraper(BaseScraper):
    def __init__(self, headless=True, storage_state="indeed_state.json"):
        super().__init__(headless)
        self.storage_state = storage_state
        self.base_url = "https://in.indeed.com/"

    async def run_search(self, keywords, location="India"):
        from playwright.async_api import async_playwright
        async with async_playwright() as p:
            # Launch browser
            browser = await p.chromium.launch(headless=self.headless)
            
            # Load context with storage state if exists
            if os.path.exists(self.storage_state):
                context = await browser.new_context(storage_state=self.storage_state)
                print("Loaded session state.")
            else:
                context = await browser.new_context()
                print("No session state found. Starting fresh.")

            page = await context.new_page()
            
            try:
                await self.search(page, keywords, location)
                # await self.save_state(context) # Save state if logged in during search
            except Exception as e:
                print(f"Error during search: {e}")
                # Take screenshot
                await page.screenshot(path="error_screenshot.png")
            finally:
                await browser.close()

    async def search(self, page, keywords, location):
        await page.goto(self.base_url)
        
        # Handle "Sign in with Google" popup if it appears/frames
        # This is complex, typically we proceed to search inputs
        
        # Fill Keyword
        await page.fill('input[name="q"]', keywords)
        
        # Fill Location
        await page.fill('input[name="l"]', location)
        
        # Search
        await page.click('button[type="submit"]')
        await page.wait_for_load_state('networkidle')

        # List jobs
        # Selectors change often on Indeed, checking for common classes
        job_cards = await page.query_selector_all('.job_seen_beacon')
        print(f"Found {len(job_cards)} jobs.")
        
        jobs_data = []
        for card in job_cards:
            try:
                title_el = await card.query_selector('h2.jobTitle span[title]')
                if not title_el:
                     title_el = await card.query_selector('h2.jobTitle')
                title = await title_el.inner_text() if title_el else "Unknown"
                
                company_el = await card.query_selector('[data-testid="company-name"]')
                company = await company_el.inner_text() if company_el else "Unknown"
                
                link_el = await card.query_selector('a.jcs-JobTitle')
                href = await link_el.get_attribute('href') if link_el else ""
                full_link = f"https://in.indeed.com{href}" if href else ""
                
                print(f"Job: {title} at {company}")
                jobs_data.append({
                    "title": title,
                    "company": company,
                    "url": full_link,
                    "source": "indeed"
                })
                
                # Send to backend
                backend_url = os.environ.get("BACKEND_URL", "http://localhost:8000")
                api_endpoint = f"{backend_url}/api/jobs/"
                try:
                    import requests
                    payload = {
                        "title": title,
                        "company": company,
                        "url": full_link,
                        "source": "indeed",
                        "location": location
                    }
                    response = requests.post(api_endpoint, json=payload)
                    if response.status_code == 201:
                        print(f"Saved job: {title}")
                    else:
                        print(f"Failed to save job ({response.status_code}): {response.text}")
                except Exception as req_err:
                    print(f"API Request failed: {req_err}")
            
            except Exception as e:
                print(f"Error processing card: {e}")
                
        return jobs_data

    async def scrape(self, page):
        """
        Abstract method implementation.
        For Indeed, we use search() directly, so this is a placeholder or can delegate.
        """
        pass
        
    async def login(self, username, password):
        """
        Interactive login to save session.
        Run this in headful mode mostly.
        """
        # Implementation of manual login flow
        pass
