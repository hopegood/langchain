from typing import List, Dict, Any, Optional, TypedDict
from langchain_core.documents import Document
class GraphState(TypedDict):
    """
    LangGraph 状态定义
    """
    user_query: str
    rewritten_query: str
    metadata_context: str
    retrieved_documents: List[Document]
    final_answer: str
    error: Optional[str]