import logging
from graph.state import ReviewState
from tools.llm import get_llm
from langchain_core.messages import SystemMessage, HumanMessage

logger = logging.getLogger(__name__)

async def suggest_node(state: ReviewState):
    logger.info("Running suggest_node")
    if state.get("error"): return {}
    issues = state.get("issues", [])
    if not issues: return {}

    try:
        llm = get_llm()
        updated_issues = []
        for issue in issues:
            system_prompt = "You are an expert developer. Given a code issue description, provide a brief markdown code snippet as a suggestion to fix it."
            user_prompt = f"File: {issue.get('file')}\nLine: {issue.get('line')}\nDescription: {issue.get('description')}\nPlease provide ONLY the explanation and the recommended change snippet."
            
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ]
            
            response = await llm.ainvoke(messages)
            suggestion_text = response.content.strip()
            
            new_issue = dict(issue)
            new_issue["suggestion"] = suggestion_text
            updated_issues.append(new_issue)
            
        return {"issues": updated_issues}
    except Exception as e:
        logger.error(f"Error in suggest_node: {e}")
        return {"error": f"Suggestion generation failed: {str(e)}"}
