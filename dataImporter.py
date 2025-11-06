import chromadb
from chromadb.config import Settings
from localLLMConfiger import office_chat_model as llm
import pandas as pd
from localEmbeddings import embeddings
class DataImporter:
    """使用ChromaDB的数据导入工具"""
    
    def __init__(self, persist_directory: str = "./chroma_new_db1"):
        self.persist_directory = persist_directory
        # 初始化Chroma客户端
        self.client = chromadb.PersistentClient(path=persist_directory)
        # 创建或获取集合
        self.collection = self.client.get_or_create_collection(
            name="form_data",
            metadata={"description": "表单数据向量存储"}
        )
        self.embeddings = embeddings
    
    def import_csv_to_chroma(self, csv_file_path: str):
        """将CSV数据导入ChromaDB"""
        df = pd.read_csv(csv_file_path)
        
        documents = []
        metadatas = []
        ids = []
        
        print("正在生成嵌入向量并准备数据...")
        
        for i, row in df.iterrows():
            # 准备要向量化的文本内容
            text_content = f"{row['Label']} {row['jsonprop']} {row['jsonvalue']}"
            documents.append(text_content)
            
            # 准备元数据
            metadata = {
                "label": row['Label'],
                "jsonprop": row['jsonprop'],
                "jsonvalue": str(row['jsonvalue']),  # 确保是字符串
                "jsonpointer": row['jsonpointer'],
                "source": "form_data"
            }
            metadatas.append(metadata)
            ids.append(f"doc_{i}_{hash(text_content)}")
        
        # 批量添加到Chroma
        self.collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
        
        print(f"成功导入 {len(df)} 条数据到ChromaDB")
        print(f"数据保存在: {self.persist_directory}")
    
    def search_similar(self, query: str, n_results: int = 10):
        """在Chroma中搜索相似内容"""
        results = self.collection.query(
            query_texts=[query],
            n_results=n_results
        )
        return results
    def pring_all_documents(self):
        all_docs = self.collection.get()
        # 查看所有文档内容
        print("所有文档数量:", len(all_docs['documents']))
        for i, (doc, metadata) in enumerate(zip(all_docs['documents'], all_docs['metadatas'])):
            print(f"\n--- 文档 {i+1} ---")
            print("内容:", doc)
            print("元数据:", metadata)
            print("ID:", all_docs['ids'][i])
    
# 使用数据导入工具
importer = DataImporter()
#importer.import_csv_to_chroma("d:\\test1.csv")
#print(importer.search_similar("统计status字段值为 active的 formid的数量"))    
#print(importer.search_similar("统计多少个表单是活跃的"))  
print(importer.search_similar("检索条件：status = 'active'\n操作类型：筛选并计数\n返回字段：person.id, person.name, status\n计数字段：person.id"))
#importer.pring_all_documents()
    