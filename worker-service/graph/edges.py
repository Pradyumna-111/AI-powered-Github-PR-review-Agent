from graph.state import ReviewState

def route_after_analyse(state: ReviewState) -> str:
    if state.get("error"):
        return "error"
    if len(state.get("issues", [])) > 0:
        return "suggest"
    return "post_comment"
