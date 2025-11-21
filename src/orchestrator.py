import asyncio
from typing import Optional, List
from .state import ScrapeState
from .agents import (
    ManagerAgent,
    CrawlerAgent,
    TextExtractionAgent,
    MergeAgent,
    VectorStoreAgent,
    MySQLAgent,
    QueryAgent,
)
from .agents.sqlite_agent import SQLiteAgent


async def run_agentic(
    url: Optional[str],
    user_query: Optional[str] = None,
    db_backends: Optional[List[str]] = None,
    text_model: str = "granite4:latest",
) -> ScrapeState:
    db_backends = db_backends or []
    state = ScrapeState(url=url, user_query=user_query, text_model=text_model)
    
    if url and user_query:
        state.user_task = f"Scrape {url} and answer: '{user_query}'. Save to: {db_backends}"
    elif url:
        state.user_task = f"Scrape {url} and store to: {db_backends}"
    elif user_query:
        state.user_task = f"Query existing foods: '{user_query}'"
    else:
        state.user_task = "No URL and no query provided."
    
    state.log("Orchestrator: Initializing manager...")
    manager = ManagerAgent(db_backends=db_backends)
    await manager.run(state)
    plan = state.manager_plan
    
    crawler = CrawlerAgent()
    text_agent = TextExtractionAgent()
    merge_agent = MergeAgent()
    vector_agent = VectorStoreAgent()
    mysql_agent = MySQLAgent()
    sqlite_agent = SQLiteAgent()
    query_agent = QueryAgent()
    
    if plan.get("run_crawler"):
        await crawler.run(state)
    if plan.get("run_text_extractor"):
        await text_agent.run(state)
    if plan.get("run_merge"):
        await merge_agent.run(state)
    if plan.get("run_vector_store"):
        await vector_agent.run(state)
    if plan.get("run_mysql"):
        await mysql_agent.run(state)
    if plan.get("run_sqlite"):
        await sqlite_agent.run(state)
    if plan.get("run_query_agent"):
        await query_agent.run(state)
    
    state.log("Orchestrator: ✅ Pipeline complete")
    return state


def run_agentic_pipeline(
    url: Optional[str],
    user_query: Optional[str] = None,
    db_backends: Optional[List[str]] = None,
    text_model: str = "granite4:latest",
) -> ScrapeState:
    return asyncio.run(run_agentic(url=url, user_query=user_query, db_backends=db_backends, text_model=text_model))
