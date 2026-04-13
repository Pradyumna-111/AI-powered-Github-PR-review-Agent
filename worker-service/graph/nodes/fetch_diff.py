import logging
from graph.state import ReviewState
from tools.github_tool import GitHubTool

logger = logging.getLogger(__name__)

async def fetch_diff_node(state: ReviewState):
    logger.info("Running fetch_diff_node")
    if state.get("error"):
        return {}
        
    try:
        tool = GitHubTool()
        diff = tool.fetch_pr_diff(state["repo"], state["pr_number"])
        changed_files = tool.get_changed_files(state["repo"], state["pr_number"])
        return {"diff": diff, "changed_files": changed_files}
    except Exception as e:
        logger.error(f"Error fetching diff: {e}")
        return {"error": f"Failed to fetch diff: {str(e)}"}
