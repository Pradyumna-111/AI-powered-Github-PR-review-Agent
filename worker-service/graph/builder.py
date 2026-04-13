from langgraph.graph import StateGraph, END
from graph.state import ReviewState
from graph.nodes.fetch_diff import fetch_diff_node
from graph.nodes.analyse import analyse_node
from graph.nodes.suggest import suggest_node
from graph.nodes.post_comment import post_comment_node
from graph.edges import route_after_analyse

def build_graph():
    builder = StateGraph(ReviewState)

    builder.add_node("fetch_diff", fetch_diff_node)
    builder.add_node("analyse", analyse_node)
    builder.add_node("suggest", suggest_node)
    builder.add_node("post_comment", post_comment_node)

    builder.set_entry_point("fetch_diff")
    builder.add_edge("fetch_diff", "analyse")
    builder.add_conditional_edges(
        "analyse", 
        route_after_analyse, 
        {"suggest": "suggest", "post_comment": "post_comment", "error": END}
    )
    builder.add_edge("suggest", "post_comment")
    builder.add_edge("post_comment", END)

    return builder.compile()
