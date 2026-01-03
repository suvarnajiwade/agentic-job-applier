from playwright.async_api import async_playwright
import abc

class BaseScraper(abc.ABC):
    def __init__(self, headless=True):
        self.headless = headless

    async def run(self):
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=self.headless)
            context = await browser.new_context()
            page = await context.new_page()
            
            try:
                await self.scrape(page)
            finally:
                await browser.close()

    @abc.abstractmethod
    async def scrape(self, page):
        pass

    async def login(self, page, username, password):
        raise NotImplementedError
