import csv
from formDataQuerySystem import FormDataQuerySystem
from graphState import GraphState
from langgraph.graph import StateGraph, END
from queryRewriter import QueryRewriter
from milvusManager import ChromaManager as MilvusManager
from localLLMConfiger import office_chat_model as llm
import config
import fiddlerConfiger
from localEmbeddings import embeddings 

class Workflow:
    def __init__(self,csvFilename: str):
        self.csvFilename = csvFilename

    def _rewrite_query_node(self,state: GraphState) -> GraphState:
       """节点1: 使用LLM重写查询"""
       print("=== 执行查询重写节点 ===")
    
       try:
          user_query = state["user_query"]
          metadata_context = state["metadata_context"]
          # 初始化查询重写器
          query_rewriter = QueryRewriter(self.csvFilename)
          # 这里可以结合metadata_context进行更精细的重写
          rewritten_query = query_rewriter.rewrite_query(user_query)
        
          print(f"原始查询: {user_query}")
          print(f"重写后查询: {rewritten_query}")
        
          return {
            **state,
            "rewritten_query": rewritten_query,
            "error": None
          }
    
       except Exception as e:
         return {**state, "error": f"查询重写失败: {str(e)}"}

    def _retrieve_from_milvus_node(self,state: GraphState) -> GraphState:
       """节点2: 从Milvus检索相关文档"""
       print("=== 执行Milvus检索节点 ===")
    
       if state.get("error"):
          return state
    
       try:
          rewritten_query = state["rewritten_query"]
        
          # 这里需要将文本查询转换为向量
          # 简化处理：使用重写后的查询文本进行检索
          from langchain_openai import OpenAIEmbeddings
        
          #embeddings = OpenAIEmbeddings(openai_api_key=config.openai_api_key)
          #query_embedding = embeddings.embed_query(rewritten_query)
        
          # 从Milvus检索相似文档
          # 初始化Milvus管理器
          milvus_manager = MilvusManager()
          retrieved_docs = milvus_manager.search_similar(rewritten_query, limit=50)
        
          print(f"检索到 {len(retrieved_docs)} 个相关文档")
        
          return {
            **state,
            "retrieved_documents": retrieved_docs,
            "error": None
          }
    
       except Exception as e:
         return {**state, "error": f"检索失败: {str(e)}"}

    def _refine_with_llm_node(self,state: GraphState) -> GraphState:
       """节点3: 使用LLM精炼最终答案"""
       print("=== 执行LLM精炼节点 ===")
    
       if state.get("error"):
          return {**state, "final_answer": f"处理过程中出现错误: {state['error']}"}
    
       try:
          user_query = state["user_query"]
          rewritten_query = state["rewritten_query"]
          retrieved_docs = state["retrieved_documents"]
        
          # 准备检索到的文档内容
          docs_content = "\n\n".join([
            f"文档 {i+1}:\n"
            f"- 标签: {doc.metadata.get('label', 'N/A')}\n"
            f"- 属性: {doc.metadata.get('jsonprop', 'N/A')}\n" 
            f"- 值: {doc.page_content}\n"
            f"- JSON指针: {doc.metadata.get('jsonpointer', 'N/A')}"
            for i, doc in enumerate(retrieved_docs[:50])  # 限制文档数量
          ])
        

        
          prompt = f"""
基于以下信息回答用户的问题：

# 用户原始问题
{user_query}

# 重写后的查询（用于检索）
{rewritten_query}

# 检索到的相关数据
{docs_content}

# 回答要求
1. 直接、准确地回答用户的问题
2. 如果检索到的数据不足以回答问题，请如实说明
3. 如果涉及计数或统计，请基于数据给出具体数字
4. 保持回答简洁专业

请给出最终答案：
"""
        
          response = llm.invoke(prompt)
          final_answer = response.content.strip()
        
          print(f"最终答案: {final_answer}")
        
          return {
            **state,
            "final_answer": final_answer,
            "error": None
          }
    
       except Exception as e:
         return {**state, "final_answer": f"生成答案失败: {str(e)}"}

    def create_workflow(self) -> StateGraph:
       """创建LangGraph工作流"""
    
      # 创建工作流
       workflow = StateGraph(GraphState)
      
        # 添加节点
       workflow.add_node("rewrite_query", self._rewrite_query_node)
       workflow.add_node("retrieve_from_milvus", self._retrieve_from_milvus_node) 
       workflow.add_node("refine_with_llm", self._refine_with_llm_node)
    
       # 定义边
       workflow.set_entry_point("rewrite_query")
       workflow.add_edge("rewrite_query", "retrieve_from_milvus")
       workflow.add_edge("retrieve_from_milvus", "refine_with_llm")
       workflow.add_edge("refine_with_llm", END)
    
       return workflow.compile()
