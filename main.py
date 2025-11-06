from formDataQuerySystem import FormDataQuerySystem
from graphState import GraphState
from langgraph.graph import StateGraph, END
from queryRewriter import QueryRewriter
from milvusManager import ChromaManager as MilvusManager
from localLLMConfiger import office_chat_model as llm
import config
from metadataManager import MetadataManager
import fiddlerConfiger
from localEmbeddings import embeddings 
from workFlow import Workflow
# 初始化工作流
def main():

    csvFileName = "d:\\test1.csv"
    # 初始化元数据管理器
    metadata_manager = MetadataManager(csvFileName)
    milvus_manager = MilvusManager()
    query_rewriter = QueryRewriter(csvFileName)

    graph = Workflow(csvFileName).create_workflow()    
    # 初始化系统
    query_system = FormDataQuerySystem(metadata_manager,milvus_manager,query_rewriter,graph)
    

    """主函数示例"""
    
    # 示例查询
    test_queries = [
        
        "显示状态为活跃的人员名单，并统计数量"
    ]
    
    for query in test_queries:
        result = query_system.query(query)
        
        print(f"\n📝 原始查询: {result['original_query']}")
        print(f"🔧 重写查询: {result['rewritten_query']}")
        print(f"📊 检索数量: {result['retrieved_count']}")
        print(f"🤖 最终答案: {result['final_answer']}")
        print(f"{'─'*60}")

if __name__ == "__main__":
    main()