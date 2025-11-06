from pymilvus import connections, utility, Collection, FieldSchema, CollectionSchema, DataType
from langchain_core.documents import Document
from typing import List
import chromadb
class ChromaManager:
    """ChromaDB 管理类（替换原来的MilvusManager）"""
    
    def __init__(self, persist_directory: str = "./chroma_new_db1"):
        self.persist_directory = persist_directory
        self.client = chromadb.PersistentClient(path=persist_directory)
        self.collection = self.client.get_collection("form_data")
    
    def search_similar(self, query: str, limit: int = 50) -> List[Document]:
        """相似性搜索 - 返回LangChain Document格式"""
        try:
            results = self.collection.query(
                query_texts=[query],
                n_results=limit
            )
            
            documents = []
            if results['documents']:
                for i, (doc_text, metadata) in enumerate(zip(results['documents'][0], results['metadatas'][0])):
                    document = Document(
                        page_content=doc_text,
                        metadata=metadata
                    )
                    documents.append(document)
            
            return documents
            
        except Exception as e:
            print(f"Chroma搜索失败: {e}")
            return []