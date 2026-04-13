from fastapi import APIRouter, Request, Depends, HTTPException
from validators.signature import verify_signature
from queue.producer import push_review_job
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

@router.post("/webhook", dependencies=[Depends(verify_signature)])
async def github_webhook(request: Request):
    try:
        event_type = request.headers.get("x-github-event")
        if event_type != "pull_request":
            return {"message": "Ignored non-PR event"}

        payload = await request.json()
        action = payload.get("action")
        
        # Only process on open, reopened, or synchronize (new commits)
        if action not in ["opened", "reopened", "synchronize"]:
            return {"message": f"Ignored action: {action}"}

        pr_info = payload.get("pull_request", {})
        repo_info = payload.get("repository", {})

        job_data = {
            "pr_url": pr_info.get("url"),
            "repo": repo_info.get("full_name"),
            "pr_number": pr_info.get("number")
        }

        if not all(job_data.values()):
            raise HTTPException(status_code=400, detail="Missing critical PR data in payload")

        await push_review_job(job_data)
        logger.info(f"Pushed review job for {job_data['repo']} PR #{job_data['pr_number']}")
        
        return {"message": "Job enqueued successfully"}
    except Exception as e:
        logger.error(f"Error processing webhook: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
