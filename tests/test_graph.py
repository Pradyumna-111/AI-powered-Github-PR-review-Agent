import pytest

def test_graph_edges_routing():
    from graph.edges import route_after_analyse
    
    # Test error routing
    assert route_after_analyse({"error": "some error", "issues": [], "diff": "", "pr_url": "", "repo": "", "pr_number": 0, "changed_files": [], "messages": [], "summary": "", "posted": False}) == "error"
    
    # Test suggest routing
    assert route_after_analyse({"error": None, "issues": [{"file": "x.py"}], "diff": "", "pr_url": "", "repo": "", "pr_number": 0, "changed_files": [], "messages": [], "summary": "", "posted": False}) == "suggest"
    
    # Test post_comment routing
    assert route_after_analyse({"error": None, "issues": [], "diff": "", "pr_url": "", "repo": "", "pr_number": 0, "changed_files": [], "messages": [], "summary": "", "posted": False}) == "post_comment"
