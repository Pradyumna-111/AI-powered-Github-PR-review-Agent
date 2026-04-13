import logging
from graph.state import ReviewState
from tools.github_tool import GitHubTool

logger = logging.getLogger(__name__)

SEVERITY_EMOJI = {
    "critical": "🔴",
    "high": "🟠",
    "medium": "🟡",
    "low": "🔵"
}

async def post_comment_node(state: ReviewState):
    logger.info("Running post_comment_node")
    if state.get("error"): return {}
    issues = state.get("issues", [])
    
    try:
        if not issues:
            body = "✅ AI Code Review completed. No significant issues found. Great job!"
        else:
            lines = ["## AI Code Review Results", ""]
            for issue in issues:
                emoji = SEVERITY_EMOJI.get(issue.get("severity", "low").lower(), "🔵")
                lines.append(f"### {emoji} {issue.get('severity', 'Low').upper()} - {issue.get('category', 'General')}")
                lines.append(f"**File:** `{issue.get('file')}` | **Line:** `{issue.get('line')}`")
                lines.append(f"**Description:** {issue.get('description')}")
                if "suggestion" in issue:
                    lines.append("<details><summary>Suggested Fix</summary>\n")
                    lines.append(issue["suggestion"])
                    lines.append("\n</details>")
                lines.append("---")
            body = "\n".join(lines)
            
        tool = GitHubTool()
        tool.create_pr_comment(state["repo"], state["pr_number"], body)
        
        return {"posted": True, "summary": body}
    except Exception as e:
        logger.error(f"Error posting comment: {e}")
        return {"error": f"Failed to post comment: {str(e)}"}
