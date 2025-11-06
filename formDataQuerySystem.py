from typing import Dict,Any
class FormDataQuerySystem:
    """
    表单数据查询系统主类
    """
    
    def __init__(self,metadata_manager,milvus_manager,query_rewriter,graph):
        self.metadata_manager = metadata_manager
        self.milvus_manager = milvus_manager
        self.query_rewriter = query_rewriter
        self.graph = graph
    
    def query(self, user_query: str) -> Dict[str, Any]:
        """
        执行查询并返回结果
        """
        print(f"\n{'='*50}")
        print(f"处理查询: {user_query}")
        print(f"{'='*50}")
        
        # 准备初始状态
        initial_state = {
            "user_query": user_query,
            "metadata_context": self.metadata_manager.generate_metadata_context(),
            "rewritten_query": "",
            "retrieved_documents": [],
            "final_answer": "",
            "error": None
        }
        
        # 执行工作流
        try:
            final_state = self.graph.invoke(initial_state)
            
            return {
                "success": True,
                "original_query": user_query,
                "rewritten_query": final_state.get("rewritten_query", ""),
                "final_answer": final_state.get("final_answer", ""),
                "retrieved_count": len(final_state.get("retrieved_documents", [])),
                "error": final_state.get("error")
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": f"工作流执行失败: {str(e)}",
                "original_query": user_query,
                "final_answer": ""
            }
