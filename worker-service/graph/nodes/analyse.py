import logging
import json
from graph.state import ReviewState
from tools.llm import get_llm
from langchain_core.messages import SystemMessage, HumanMessage

logger = logging.getLogger(__name__)

async def analyse_node(state: ReviewState):
    logger.info("Running analyse_node")
    if state.get("error"): return {}
    if not state.get("diff"): return {"issues": []}

    try:
        llm = get_llm()
        system_prompt = """You are an expert code reviewer.
Analyze the provided code diff and return ONLY a JSON array of issues.
Each issue must have the following keys:
- file: string
- line: integer or string
- severity: 'critical', 'high', 'medium', or 'low'
- category: 'bug', 'security', 'performance', 'style', or 'error-handling'
- description: string

If there are no issues, return []. Do not output markdown code blocks (e.g., ```json), just the plain JSON array.
"""
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Diff to analyze:\n\n{state['diff']}")
        ]
        
        response = await llm.ainvoke(messages)
        content = response.content.strip()
        
        # safely parse
        if content.startswith("```json"): content = content[7:]
        if content.startswith("```"): content = content[3:]
        if content.endswith("```"): content = content[:-3]
        
        issues = json.loads(content.strip())
        if not isinstance(issues, list):
            issues = []
            
        return {"issues": issues}
    except Exception as e:
        logger.error(f"Error in analyse_node: {e}")
        return {"error": f"LLM analysis failed: {str(e)}"}
