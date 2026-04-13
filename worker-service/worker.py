import asyncio
import logging
import json
from datetime import datetime, timezone
import redis.asyncio as redis
from pydantic_settings import BaseSettings
from graph.builder import build_graph
from db.session import async_session, engine
from db.models import Review, Suggestion, Base
from checkpointer.redis_cp import DummyRedisCheckpointer

class Settings(BaseSettings):
    redis_url: str = "redis://redis:6379"

settings = Settings()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)
logger = logging.getLogger(__name__)

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

async def process_job(redis_client, cp: DummyRedisCheckpointer, graph, job: dict):
    pr_url = job.get("pr_url")
    logger.info(f"Processing job for PR: {pr_url}")

    config = {"configurable": {"thread_id": pr_url}}
    
    state = await cp.get_state(pr_url)
    if not state:
        state = {
            "pr_url": pr_url,
            "repo": job.get("repo"),
            "pr_number": job.get("pr_number"),
            "diff": "",
            "changed_files": [],
            "messages": [],
            "issues": [],
            "summary": "",
            "posted": False,
            "error": None
        }

    try:
        # DB record
        async with async_session() as db:
            review = Review(
                repo=job.get("repo"),
                pr_number=job.get("pr_number"),
                pr_url=pr_url,
                status="pending"
            )
            db.add(review)
            await db.commit()
            review_id = review.id

        # Run langgraph
        final_state = await graph.ainvoke(state, config=config)
        await cp.save_state(pr_url, final_state)

        # Update DB
        async with async_session() as db:
            review = await db.get(Review, review_id)
            if review:
                if final_state.get("error"):
                    review.status = "error"
                else:
                    review.status = "completed"
                    review.completed_at = datetime.now(timezone.utc)
                    issues = final_state.get("issues", [])
                    review.issues_found = len(issues)
                    
                    for issue in issues:
                        suggestion = Suggestion(
                            review_id=review_id,
                            file_path=issue.get("file", ""),
                            line_number=issue.get("line"),
                            severity=issue.get("severity", "low"),
                            category=issue.get("category", "general"),
                            message=issue.get("description", ""),
                            suggestion=issue.get("suggestion", "")
                        )
                        db.add(suggestion)
                await db.commit()
        logger.info(f"Finished processing PR: {pr_url}")
    except Exception as e:
        logger.error(f"Job execution failed: {e}")

async def main():
    await init_db()
    redis_client = redis.from_url(settings.redis_url)
    cp = DummyRedisCheckpointer(settings.redis_url)
    graph = build_graph()
    
    logger.info("Worker started, polling for jobs...")
    while True:
        try:
            # blpop with timeout 0
            job_data = await redis_client.blpop("review_jobs", timeout=0)
            if job_data:
                _, job_bytes = job_data
                job = json.loads(job_bytes)
                asyncio.create_task(process_job(redis_client, cp, graph, job))
        except Exception as e:
            logger.error(f"Error polling redis: {e}")
            await asyncio.sleep(5)

if __name__ == "__main__":
    asyncio.run(main())
