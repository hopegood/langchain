
from localLLMConfiger import office_chat_model as llm
from metadataManager import MetadataManager
class QueryRewriter:
    """
    LLM查询重写器
    """
    
    def __init__(self,csvFilename: str):
        self.llm = llm
        # 初始化元数据管理器
        metadata_manager = MetadataManager(csvFilename)  # 替换为您的CSV文件路径   
        self.metadata_context = metadata_manager.generate_metadata_context()
    
    def rewrite_query(self, user_query: str) -> str:
        """使用LLM重写用户查询"""
        
        prompt = f"""
您是一个专业的数据库查询分析器。您的任务是将用户的自然语言问题转换为适合向量数据库检索的结构化查询描述。

# 数据库结构上下文（元数据）
{self.metadata_context}

# 任务指令
1. 仔细分析用户的问题，理解用户的真实意图
2. 根据提供的元数据，将问题中提到的概念映射到具体的字段属性（jsonprop）
3. 重写查询时，优先使用这些属性名：person.id, formid, exam.enrolled, status 等
4. 明确查询的操作类型：检索、筛选、计数、验证等
5. 保持重写后的查询简洁、准确

# 用户原始问题
"{user_query}"

# 重写后的查询（请直接输出查询文本，不要额外解释）：
"""
        
        try:
            response = self.llm.invoke(prompt)
            return response.content.strip()
        except Exception as e:
            print(f"查询重写失败: {e}")
            return user_query  # 失败时返回原查询
