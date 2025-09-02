
from playwright.async_api import async_playwright, Playwright, Browser, BrowserContext
import asyncio

class BrowserManager:
    def __init__(self):
        self.playwright: Playwright | None = None
        self.browser: Browser | None = None

    async def start(self):
        if not self.playwright:
            self.playwright = await async_playwright().start()
        if not self.browser:
            self.browser = await self.playwright.chromium.launch(headless=True, args=[
                "--no-sandbox",
                "--disable-setuid-sandbox",
                "--disable-dev-shm-usage",
            ])

    async def stop(self):
        if self.browser:
            await self.browser.close()
            self.browser = None
        if self.playwright:
            await self.playwright.stop()
            self.playwright = None

    async def get_context(self) -> BrowserContext:
        if not self.browser:
            await self.start()
        return await self.browser.new_context()

browser_manager = BrowserManager()

async def get_browser_manager():
    await browser_manager.start()
    return browser_manager
