from typing import TypedDict, List, Annotated, Optional
import operator
from langchain_core.messages import BaseMessage

class ReviewState(TypedDict):
    pr_url: str
    repo: str
    pr_number: int
    diff: str
    changed_files: List[str]
    messages: Annotated[List[BaseMessage], operator.add]
    issues: List[dict]
    summary: str
    posted: bool
    error: Optional[str]
