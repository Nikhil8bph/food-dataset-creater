from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig, CacheMode
from .base import Agent
from ..state import ScrapeState


class CrawlerAgent(Agent):
    name = "CrawlerAgent"
    
    async def run(self, state: ScrapeState):
        if not state.url:
            state.log(f"{self.name}: ⚠️ No URL, skipping.")
            return
        
        state.log(f"{self.name}: Crawling {state.url}")
        
        browser_config = BrowserConfig(headless=True, verbose=True)
        run_config = CrawlerRunConfig(cache_mode=CacheMode.BYPASS, wait_for_images=True)
        
        async with AsyncWebCrawler(config=browser_config) as crawler:
            result = await crawler.arun(url=state.url, config=run_config)
        
        if not result.success:
            state.log(f"{self.name}: ❌ Crawl failed: {result.error_message}")
            return
        
        state.page_title = result.metadata.get("title")
        state.page_markdown = result.markdown.raw_markdown if getattr(result, "markdown", None) else ""
        state.images = result.media.get("images", []) if getattr(result, "media", None) else []
        
        state.log(f"{self.name}: ✅ Title: {state.page_title}")
        state.log(f"{self.name}: Markdown length: {len(state.page_markdown)}")
        state.log(f"{self.name}: Images found: {len(state.images)}")
